from base64 import urlsafe_b64encode

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select
from webauthn import (
    generate_registration_options,
    verify_registration_response,
    generate_authentication_options,
    verify_authentication_response
)
from webauthn.helpers import options_to_json_dict, parse_registration_credential_json
from webauthn.helpers.structs import RegistrationCredential, AuthenticationCredential, AuthenticatorAttachment, \
    ResidentKeyRequirement, UserVerificationRequirement, AuthenticatorSelectionCriteria
from app.models import User, Passkey
from app.config import RP_ID, RP_NAME, ORIGIN
from app.jwt_utils import issue_jwt
from app.security import get_current_user
from app.db import get_session

router = APIRouter()

challenges = {}

class LoginRequest(BaseModel):
    email: str

@router.post("/register/options")
def register_options(user=Depends(get_current_user), db: Session = Depends(get_session)):

   # Use filter_by because email is not the Primary Key (id is)
    db_user = db.query(User).filter_by(email=user["email"]).first()

    if not db_user:
        # Create user if they don't exist
        db_user = User(email=user["email"])
        db.add(db_user)
        db.commit()
        db.refresh(db_user)


    user_id_bytes = str(db_user.id).encode("utf-8")

    options = generate_registration_options(
        rp_id="localhost",
        rp_name="Passkey Demo",
        user_id=user_id_bytes,  # <--- MUST BE BYTES
        user_name=db_user.email,
        user_display_name=db_user.email,
        authenticator_selection=AuthenticatorSelectionCriteria(
            authenticator_attachment=AuthenticatorAttachment.CROSS_PLATFORM,
            resident_key=ResidentKeyRequirement.DISCOURAGED,
            user_verification=UserVerificationRequirement.DISCOURAGED,
        ),
    )

    # Store the challenge using a string key for the dictionary
    challenges[str(db_user.id)] = options.challenge

    return options_to_json_dict(options)


@router.post("/register/verify")
def register_verify(data: dict, user=Depends(get_current_user), db: Session = Depends(get_session)):
    try:
        # 1. Parse the credential
        cred = parse_registration_credential_json(data)
        user_id_str = user.get("id")

        if not user_id_str:
            raise HTTPException(400, "User ID not found in token")

        # 3. Retrieve the challenge
        challenge = challenges.get(user_id_str)
        if not challenge:
            raise HTTPException(400, "Challenge not found. Try refreshing.")

        # 4. Verify the response
        verification = verify_registration_response(
            credential=cred,
            expected_challenge=challenge,
            expected_rp_id=RP_ID,
            expected_origin=ORIGIN
        )

        user_email = user.get("email")

        # 2. Save to database
        new_passkey = Passkey(
            email=user_email,  # <--- Fix: Add this to satisfy the "NOT NULL" constraint
            credential_id=verification.credential_id,
            public_key=verification.credential_public_key,
            sign_count=verification.sign_count,
        )

        db.add(new_passkey)
        db.commit()

        return {"status": "success"}

    except Exception as e:
        print(f"Verification Error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login/options")
def login_options(body: LoginRequest, db: Session = Depends(get_session)):
    # Fetch user
    statement = select(User).where(User.email == body.email)
    user = db.exec(statement).first()
    if not user:
        raise HTTPException(404, "User not found")

    # Generate WebAuthn options
    options = generate_authentication_options(rp_id=RP_ID)
    challenges[user.id] = options.challenge

    # Manually build JSON-serializable dict
    response = {
        "challenge": urlsafe_b64encode(options.challenge).decode("utf-8"),
        "timeout": options.timeout,
        "rpId": options.rp_id,
        "allowCredentials": [
            {
                "type": cred.type,
                "id": urlsafe_b64encode(cred.id).decode("utf-8"),
                "transports": cred.transports,
            }
            for cred in options.allow_credentials
        ],
        "userVerification": options.user_verification,
    }

    return response

@router.post("/login/verify")
def login_verify(data: dict, db: Session = Depends(get_session)):
    cred = AuthenticationCredential.parse_obj(data)
    statement = select(Passkey).where(Passkey.credential_id == cred.raw_id)
    passkey = db.exec(statement).first()
    if not passkey:
        raise HTTPException(400, "Invalid credential")

    challenge = challenges.get(passkey.user_id)
    verification = verify_authentication_response(
        credential=cred,
        expected_challenge=challenge,
        expected_rp_id=RP_ID,
        expected_origin=ORIGIN,
        credential_public_key=passkey.public_key,
        credential_current_sign_count=passkey.sign_count
    )

    passkey.sign_count = verification.new_sign_count
    db.add(passkey)
    db.commit()

    user = db.get(User, passkey.user_id)
    token = issue_jwt(user)
    return {"token": token}


@router.get("/passkeys")
def get_passkeys(user=Depends(get_current_user), db: Session = Depends(get_session)):

    print(f"Fetching passkeys for user ID: {user}")

    statement = select(Passkey).where(Passkey.email == user["email"])
    passkeys = db.exec(statement).all()
    return passkeys
