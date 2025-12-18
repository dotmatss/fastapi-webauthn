"""
Configuration loader using environment variables.
"""
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

JWT_KEY = os.getenv("JWT_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")
JWT_ISSUER = os.getenv("JWT_ISSUER")
JWT_AUDIENCE = os.getenv("JWT_AUDIENCE")

RP_ID = os.getenv("RP_ID")
RP_NAME = os.getenv("RP_NAME")
ORIGIN = os.getenv("ORIGIN")
