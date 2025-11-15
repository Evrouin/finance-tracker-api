"""Security service for authentication protection and account management.

This module provides comprehensive security features including rate limiting,
account lockout protection, login attempt tracking, and password history
management to prevent brute force attacks and enforce security policies.
"""

from datetime import datetime, timedelta

from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.core.auth import verify_password
from app.models.security import AccountLockout, LoginAttempt, PasswordHistory


class SecurityService:
    """Centralized security service for authentication protection.

    Provides methods for tracking login attempts, managing account lockouts,
    rate limiting, and password history enforcement to enhance application security.

    Class Constants:
        MAX_LOGIN_ATTEMPTS: Maximum failed attempts before lockout (5)
        LOCKOUT_DURATION_MINUTES: Account lockout duration (15 minutes)
        PASSWORD_HISTORY_COUNT: Number of previous passwords to track (5)
    """

    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION_MINUTES = 15
    PASSWORD_HISTORY_COUNT = 5

    @staticmethod
    def record_login_attempt(db: Session, email: str, ip_address: str, success: bool):
        """Record login attempt for security auditing and analysis.

        Creates a permanent record of all login attempts (successful and failed)
        for security monitoring and forensic analysis.

        Args:
            db: Database session
            email: Email address used in login attempt
            ip_address: Source IP address of the attempt
            success: Whether the login attempt succeeded

        Note:
            All attempts are recorded regardless of success status
            Used for rate limiting and security analysis
        """
        attempt = LoginAttempt(email=email, ip_address=ip_address, success=success)
        db.add(attempt)
        db.commit()

    @staticmethod
    def is_rate_limited(db: Session, ip_address: str) -> bool:
        """Check if IP address is rate limited based on recent attempts.

        Implements rate limiting by counting login attempts from the same
        IP address within a 1-minute window to prevent brute force attacks.

        Args:
            db: Database session
            ip_address: IP address to check for rate limiting

        Returns:
            True if IP is rate limited (>=10 attempts in 1 minute), False otherwise

        Configuration:
            Rate limiting can be disabled via DISABLE_RATE_LIMITING setting
            Useful for development and testing environments
        """
        from app.core.config import settings

        if settings.DISABLE_RATE_LIMITING:
            return False

        one_minute_ago = datetime.utcnow() - timedelta(minutes=1)

        recent_attempts = (
            db.query(LoginAttempt)
            .filter(
                and_(
                    LoginAttempt.ip_address == ip_address,
                    LoginAttempt.attempted_at >= one_minute_ago,
                )
            )
            .count()
        )

        return recent_attempts >= 10

    @staticmethod
    def is_account_locked(db: Session, email: str) -> bool:
        """Check if user account is currently locked due to failed attempts.

        Verifies account lockout status by checking if the lockout
        expiration time is still in the future.

        Args:
            db: Database session
            email: Email address to check for lockout status

        Returns:
            True if account is currently locked, False otherwise

        Logic:
            - Returns False if no lockout record exists
            - Returns True if locked_until timestamp is in the future
            - Automatically unlocks if lockout period has expired
        """
        lockout = db.query(AccountLockout).filter(AccountLockout.email == email).first()

        if not lockout:
            return False

        if lockout.locked_until and lockout.locked_until > datetime.utcnow():
            return True

        return False

    @staticmethod
    def handle_failed_login(db: Session, email: str):
        """Process failed login attempt and apply lockout if threshold exceeded.

        Increments failed attempt counter and applies account lockout
        when the maximum attempt threshold is reached.

        Args:
            db: Database session
            email: Email address of failed login attempt

        Behavior:
            - Creates new lockout record if none exists
            - Increments failed_attempts counter
            - Updates last_attempt timestamp
            - Applies lockout when MAX_LOGIN_ATTEMPTS reached
            - Lockout duration set to LOCKOUT_DURATION_MINUTES
        """
        lockout = db.query(AccountLockout).filter(AccountLockout.email == email).first()

        if not lockout:
            lockout = AccountLockout(email=email, failed_attempts=1)
            db.add(lockout)
        else:
            lockout.failed_attempts += 1
            lockout.last_attempt = datetime.utcnow()

        if lockout.failed_attempts >= SecurityService.MAX_LOGIN_ATTEMPTS:
            lockout.locked_until = datetime.utcnow() + timedelta(
                minutes=SecurityService.LOCKOUT_DURATION_MINUTES
            )

        db.commit()

    @staticmethod
    def handle_successful_login(db: Session, email: str):
        """Reset account lockout state after successful authentication.

        Clears failed attempt counter and removes lockout status
        when user successfully authenticates.

        Args:
            db: Database session
            email: Email address of successful login

        Actions:
            - Resets failed_attempts to 0
            - Clears locked_until timestamp
            - Allows normal authentication to resume
        """
        lockout = db.query(AccountLockout).filter(AccountLockout.email == email).first()
        if lockout:
            lockout.failed_attempts = 0
            lockout.locked_until = None
            db.commit()

    @staticmethod
    def check_password_history(db: Session, user_id: int, new_password: str) -> bool:
        """Check if new password matches any recent passwords.

        Enforces password history policy by preventing reuse of
        recently used passwords to enhance security.

        Args:
            db: Database session
            user_id: User identifier
            new_password: Plain text password to check

        Returns:
            True if password matches recent history (should be rejected)
            False if password is acceptable for use

        Policy:
            - Checks against PASSWORD_HISTORY_COUNT recent passwords
            - Uses secure password verification (bcrypt)
            - Prevents password reuse within policy window
        """
        recent_passwords = (
            db.query(PasswordHistory)
            .filter(PasswordHistory.user_id == user_id)
            .order_by(PasswordHistory.created_at.desc())
            .limit(SecurityService.PASSWORD_HISTORY_COUNT)
            .all()
        )

        for history in recent_passwords:
            if verify_password(new_password, history.password_hash):
                return True

        return False

    @staticmethod
    def save_password_history(db: Session, user_id: int, password_hash: str):
        """Save password hash to history and maintain policy limits.

        Stores new password hash in history and automatically removes
        old entries beyond the policy limit to maintain storage efficiency.

        Args:
            db: Database session
            user_id: User identifier
            password_hash: Bcrypt hash of the new password

        Maintenance:
            - Adds new password hash to history
            - Removes entries beyond PASSWORD_HISTORY_COUNT limit
            - Maintains chronological order (newest first)
            - Automatic cleanup of old password history
        """
        history = PasswordHistory(user_id=user_id, password_hash=password_hash)
        db.add(history)

        old_passwords = (
            db.query(PasswordHistory)
            .filter(PasswordHistory.user_id == user_id)
            .order_by(PasswordHistory.created_at.desc())
            .offset(SecurityService.PASSWORD_HISTORY_COUNT)
            .all()
        )

        for old_password in old_passwords:
            db.delete(old_password)

        db.commit()
