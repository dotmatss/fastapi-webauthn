from sqlmodel import SQLModel, Field
from sqlalchemy import Column, String, LargeBinary
from typing import Optional

class User(SQLModel, table=True):
    __tablename__ = "users"
    id: int = Field(default=None, primary_key=True)
    email: str = Field(sa_column=Column("email", String(255)))
    password: str = Field(sa_column=Column("passwordhash", String(255)))

class Passkey(SQLModel, table=True):
    __tablename__ = "passkeycredential"
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(sa_column=Column("email", String(255)))

    credential_id: bytes = Field(
        sa_column=Column("credentialid", LargeBinary(512), nullable=False, unique=True)
    )

    public_key: bytes = Field(
        sa_column=Column("publickey", LargeBinary(512), nullable=False)
    )

    sign_count: int = Field(
        sa_column=Column("signcount", nullable=False)
    )
