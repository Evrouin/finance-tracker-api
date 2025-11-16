from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.auth import create_access_token
from app.core.crud import UserCRUD
from app.core.database import get_db
from app.core.log_context import LogContext
from app.core.logger import log_error, log_success, log_warning
from app.core.responses import (
    ResponseMessages,
    StatusCodes,
    create_error_response,
    create_success_response,
)
from app.core.status_codes import StatusCode
from app.schemas.user import UserCreate, UserLogin
from app.services.security_service import SecurityService

router = APIRouter()


@router.post("/register")
async def register(user: UserCreate, request: Request, db: Session = Depends(get_db)):
    """Register a new user account."""
    client_ip = request.client.host

    try:
        # Check if user already exists
        existing_user = UserCRUD.get_by_email(db, email=user.email)
        if existing_user:
            log_warning(
                StatusCode.USER_ALREADY_EXISTS,
                "Registration attempt with existing email",
                LogContext(ip_address=client_ip, extra={"email": user.email}),
            )
            raise HTTPException(
                status_code=StatusCodes.CONFLICT,
                detail=create_error_response(
                    message=ResponseMessages.AUTH_ERROR_USER_EXISTS,
                    error_code=str(StatusCode.USER_ALREADY_EXISTS),
                    details={"field": "email"},
                ),
            )

        # Create new user
        db_user = UserCRUD.create(db, user=user)

        # Record successful registration attempt
        SecurityService.record_login_attempt(db, user.email, client_ip, True)

        # Log successful registration
        log_success(
            StatusCode.USER_REGISTRATION_SUCCESS,
            "User registered successfully",
            LogContext(
                ip_address=client_ip, user_id=db_user.id, extra={"email": db_user.email}
            ),
        )

        return create_success_response(
            message=ResponseMessages.AUTH_SUCCESS_REGISTER,
            data={
                "user_id": db_user.id,
                "email": db_user.email,
                "is_active": db_user.is_active,
                "created_at": db_user.created_at.isoformat(),
            },
        )

    except ValidationError as e:
        log_warning(
            StatusCode.VALIDATION_ERROR,
            "Registration validation failed",
            LogContext(
                ip_address=client_ip, extra={"email": user.email, "errors": e.errors()}
            ),
        )
        raise HTTPException(
            status_code=StatusCodes.UNPROCESSABLE_ENTITY,
            detail=create_error_response(
                message=ResponseMessages.ERROR_VALIDATION,
                error_code=str(StatusCode.VALIDATION_ERROR),
                details={"validation_errors": e.errors()},
            ),
        )
    except IntegrityError:
        db.rollback()
        log_error(
            StatusCode.DATABASE_CONSTRAINT_ERROR,
            "Database constraint error during registration",
            LogContext(ip_address=client_ip, extra={"email": user.email}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to create user account due to database constraint",
                error_code=str(StatusCode.DATABASE_CONSTRAINT_ERROR),
            ),
        )
    except Exception:
        db.rollback()
        log_error(
            StatusCode.INTERNAL_SERVER_ERROR,
            "Unexpected error during registration",
            LogContext(ip_address=client_ip, extra={"email": user.email}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message=ResponseMessages.ERROR_INTERNAL,
                error_code=str(StatusCode.INTERNAL_SERVER_ERROR),
            ),
        )


@router.post("/login")
async def login(
    user_credentials: UserLogin, request: Request, db: Session = Depends(get_db)
):
    """Authenticate user and return access token."""
    client_ip = request.client.host

    try:
        if SecurityService.is_rate_limited(db, client_ip):
            log_warning(
                StatusCode.AUTH_RATE_LIMITED,
                "Rate limit exceeded for login attempt",
                LogContext(
                    ip_address=client_ip, extra={"email": user_credentials.email}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.TOO_MANY_REQUESTS,
                detail=create_error_response(
                    message=ResponseMessages.ERROR_RATE_LIMIT,
                    error_code=str(StatusCode.AUTH_RATE_LIMITED),
                    details={"retry_after": 60},
                ),
            )

        if SecurityService.is_account_locked(db, user_credentials.email):
            log_warning(
                StatusCode.AUTH_ACCOUNT_LOCKED,
                "Login attempt on locked account",
                LogContext(
                    ip_address=client_ip, extra={"email": user_credentials.email}
                ),
            )
            raise HTTPException(
                status_code=423,
                detail=create_error_response(
                    message=f"Account is temporarily locked due to {SecurityService.MAX_LOGIN_ATTEMPTS} failed login attempts. Please try again in {SecurityService.LOCKOUT_DURATION_MINUTES} minutes.",
                    error_code=str(StatusCode.AUTH_ACCOUNT_LOCKED),
                    details={
                        "lockout_duration": SecurityService.LOCKOUT_DURATION_MINUTES
                    },
                ),
            )

        user = UserCRUD.authenticate(
            db, user_credentials.email, user_credentials.password
        )
        if not user:
            SecurityService.record_login_attempt(
                db, user_credentials.email, client_ip, False
            )
            SecurityService.handle_failed_login(db, user_credentials.email)

            log_warning(
                StatusCode.AUTH_INVALID_CREDENTIALS,
                "Login failed - invalid credentials",
                LogContext(
                    ip_address=client_ip, extra={"email": user_credentials.email}
                ),
            )

            raise HTTPException(
                status_code=StatusCodes.UNAUTHORIZED,
                detail=create_error_response(
                    message=ResponseMessages.AUTH_ERROR_INVALID_CREDENTIALS,
                    error_code=str(StatusCode.AUTH_INVALID_CREDENTIALS),
                ),
            )

        if not user.is_active:
            log_warning(
                StatusCode.AUTH_ACCOUNT_INACTIVE,
                "Login attempt on inactive account",
                LogContext(
                    ip_address=client_ip, user_id=user.id, extra={"email": user.email}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.FORBIDDEN,
                detail=create_error_response(
                    message=ResponseMessages.AUTH_ERROR_ACCOUNT_INACTIVE,
                    error_code=str(StatusCode.AUTH_ACCOUNT_INACTIVE),
                ),
            )

        SecurityService.record_login_attempt(
            db, user_credentials.email, client_ip, True
        )
        SecurityService.handle_successful_login(db, user_credentials.email)

        access_token = create_access_token(data={"sub": user.email})

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "User login successful",
            LogContext(
                ip_address=client_ip, user_id=user.id, extra={"email": user.email}
            ),
        )

        return create_success_response(
            message=ResponseMessages.AUTH_SUCCESS_LOGIN,
            data={
                "access_token": access_token,
                "token_type": "bearer",
                "user_id": user.id,
                "email": user.email,
                "expires_in": 3600,
            },
        )

    except ValidationError as e:
        log_warning(
            StatusCode.VALIDATION_ERROR,
            "Login validation failed",
            LogContext(
                ip_address=client_ip,
                extra={"email": user_credentials.email, "errors": e.errors()},
            ),
        )
        raise HTTPException(
            status_code=StatusCodes.UNPROCESSABLE_ENTITY,
            detail=create_error_response(
                message=ResponseMessages.ERROR_VALIDATION,
                error_code=str(StatusCode.VALIDATION_ERROR),
                details={"validation_errors": e.errors()},
            ),
        )
    except Exception as e:
        if not isinstance(e, HTTPException):
            log_error(
                StatusCode.INTERNAL_SERVER_ERROR,
                "Unexpected error during login",
                LogContext(
                    ip_address=client_ip, extra={"email": user_credentials.email}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.INTERNAL_SERVER_ERROR,
                detail=create_error_response(
                    message=ResponseMessages.ERROR_INTERNAL,
                    error_code=str(StatusCode.INTERNAL_SERVER_ERROR),
                ),
            )
        raise e
