"""
Utility to issue JWT using PyJWT
"""
import jwt
from datetime import datetime, timedelta
from app.config import JWT_KEY, JWT_ALGORITHM, JWT_ISSUER, JWT_AUDIENCE

def issue_jwt(user):
    """
    Generate JWT token for a user (compatible with ASP.NET)

    Args:
        user: SQLModel User object

    Returns:
        str: JWT token
    """
    payload = {
        "sub": user.id,
        "email": user.email,
        "iss": JWT_ISSUER,
        "aud": JWT_AUDIENCE,
        "exp": datetime.utcnow() + timedelta(hours=1)
    }
    token = jwt.encode(payload, JWT_KEY, algorithm=JWT_ALGORITHM)
    return token
