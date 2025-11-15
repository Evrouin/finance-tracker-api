"""Authentication and password management utilities.

This module provides secure password hashing, JWT token creation/verification,
and bcrypt password handling with proper truncation for security.
"""

from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def truncate_password(password: str) -> str:
    """Safely truncate password to bcrypt's 72-byte limit.

    Bcrypt has a maximum input length of 72 bytes. This function
    truncates passwords while preserving UTF-8 character boundaries.

    Args:
        password: Raw password string

    Returns:
        Truncated password safe for bcrypt hashing
    """
    password_bytes = password.encode("utf-8")
    if len(password_bytes) <= 72:
        return password

    truncated_bytes = password_bytes[:72]

    try:
        return truncated_bytes.decode("utf-8")
    except UnicodeDecodeError:
        for i in range(71, 68, -1):
            try:
                return password_bytes[:i].decode("utf-8")
            except UnicodeDecodeError:
                continue
        return password[:72]


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against its bcrypt hash.

    Args:
        plain_password: User-provided password
        hashed_password: Stored bcrypt hash

    Returns:
        True if password matches hash, False otherwise
    """
    truncated_password = truncate_password(plain_password)
    return pwd_context.verify(truncated_password, hashed_password)


def get_password_hash(password: str) -> str:
    truncated_password = truncate_password(password)
    return pwd_context.hash(truncated_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token with expiration.

    Args:
        data: Payload data to encode in token
        expires_delta: Custom expiration time (uses default if None)

    Returns:
        Encoded JWT token string
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def verify_token(token: str) -> Optional[str]:
    """Verify and decode JWT token to extract user email.

    Args:
        token: JWT token string to verify

    Returns:
        User email from token payload or None if invalid
    """
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        email: str = payload.get("sub")
        if email is None:
            return None
        return email
    except JWTError:
        return None
