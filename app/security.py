from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
import jwt
from jwt import PyJWTError
from app.config import JWT_KEY, JWT_ALGORITHM, JWT_ISSUER, JWT_AUDIENCE

security = HTTPBearer()

def get_current_user(token=Depends(security)):
    """
    Extract user info from JWT
    """
    try:
        payload = jwt.decode(
            token.credentials,
            JWT_KEY,
            algorithms=[JWT_ALGORITHM],
            audience=JWT_AUDIENCE,
            issuer=JWT_ISSUER
        )
        return payload
    except PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
