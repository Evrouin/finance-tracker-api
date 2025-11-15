"""Security models for authentication tracking and account protection.

This module defines SQLAlchemy models for security-related functionality
including login attempt tracking, account lockout management, and password history.
"""

from sqlalchemy import Boolean, Column, DateTime, Integer, String
from sqlalchemy.sql import func

from app.core.config import settings
from app.core.database import Base


class LoginAttempt(Base):
    """Model for tracking user login attempts and security events.

    Records all login attempts (successful and failed) for security
    monitoring and rate limiting purposes.

    Attributes:
        id: Primary key identifier
        email: Email address used in login attempt
        ip_address: Source IP address of attempt (indexed for queries)
        success: Whether the login attempt succeeded
        attempted_at: Timestamp of login attempt

    Table Configuration:
        - Development schema placement
        - Indexed email and IP address for efficient queries
        - Automatic timestamp on creation

    Security Features:
        - Rate limiting based on IP and email
        - Failed attempt tracking for account lockout
        - Audit trail for security analysis
    """

    __tablename__ = "login_attempts"
    __table_args__ = {"schema": settings.DATABASE_SCHEMA}

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    ip_address = Column(String, index=True)
    success = Column(Boolean, default=False)
    attempted_at = Column(DateTime(timezone=True), server_default=func.now())


class AccountLockout(Base):
    """Model for managing account lockout state and failed attempt tracking.

    Tracks failed login attempts per email and manages temporary
    account lockouts to prevent brute force attacks.

    Attributes:
        id: Primary key identifier
        email: Unique email address (indexed)
        failed_attempts: Count of consecutive failed attempts
        locked_until: Lockout expiration timestamp (null if not locked)
        last_attempt: Timestamp of most recent login attempt

    Table Configuration:
        - Development schema placement
        - Unique email constraint for one record per user
        - Indexed email for efficient lookups

    Security Logic:
        - Increments failed_attempts on each failed login
        - Sets locked_until timestamp when threshold exceeded
        - Resets counters on successful authentication
        - Automatic unlock when locked_until expires
    """

    __tablename__ = "account_lockouts"
    __table_args__ = {"schema": settings.DATABASE_SCHEMA}

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    failed_attempts = Column(Integer, default=0)
    locked_until = Column(DateTime(timezone=True), nullable=True)
    last_attempt = Column(DateTime(timezone=True), server_default=func.now())


class PasswordHistory(Base):
    """Model for tracking user password history to prevent reuse.

    Stores hashed passwords to enforce password history policies
    and prevent users from reusing recent passwords.

    Attributes:
        id: Primary key identifier
        user_id: Reference to user (indexed for queries)
        password_hash: Bcrypt hash of previous password
        created_at: Timestamp when password was set

    Table Configuration:
        - Development schema placement
        - Indexed user_id for efficient user queries
        - Automatic timestamp on creation

    Security Policy:
        - Stores configurable number of previous passwords
        - Prevents password reuse within policy window
        - Automatic cleanup of old password history
        - Secure hash storage (never plain text)
    """

    __tablename__ = "password_history"
    __table_args__ = {"schema": settings.DATABASE_SCHEMA}

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    password_hash = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
