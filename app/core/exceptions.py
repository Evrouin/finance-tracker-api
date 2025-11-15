from typing import Any, Dict, Optional

from fastapi import HTTPException, status


class BaseAPIException(HTTPException):
    def __init__(
        self,
        status_code: int,
        message: str,
        error_code: str,
        details: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        self.error_code = error_code
        self.details = details or {}

        detail = {
            "success": False,
            "message": message,
            "error_code": error_code,
            "details": self.details,
        }

        super().__init__(status_code=status_code, detail=detail, headers=headers)


class AuthenticationError(BaseAPIException):
    def __init__(
        self,
        message: str,
        error_code: str = "AUTH_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            message=message,
            error_code=error_code,
            details=details,
            headers={"WWW-Authenticate": "Bearer"},
        )


class AuthorizationError(BaseAPIException):
    def __init__(
        self,
        message: str,
        error_code: str = "AUTHORIZATION_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            message=message,
            error_code=error_code,
            details=details,
        )


class ValidationError(BaseAPIException):
    def __init__(
        self,
        message: str,
        error_code: str = "VALIDATION_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            message=message,
            error_code=error_code,
            details=details,
        )


class NotFoundError(BaseAPIException):
    def __init__(
        self,
        message: str,
        error_code: str = "NOT_FOUND",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            message=message,
            error_code=error_code,
            details=details,
        )


class ConflictError(BaseAPIException):
    def __init__(
        self,
        message: str,
        error_code: str = "CONFLICT",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            message=message,
            error_code=error_code,
            details=details,
        )


class InternalServerError(BaseAPIException):
    def __init__(
        self,
        message: str,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message=message,
            error_code=error_code,
            details=details,
        )


class BusinessLogicError(BaseAPIException):
    def __init__(
        self,
        message: str,
        error_code: str = "BUSINESS_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            message=message,
            error_code=error_code,
            details=details,
        )


class TransactionNotFoundError(NotFoundError):
    def __init__(self, transaction_id: int):
        super().__init__(
            message=f"Transaction with ID {transaction_id} not found. It may have been deleted or you don't have permission to access it.",
            error_code="TRANSACTION_NOT_FOUND",
            details={"transaction_id": transaction_id},
        )


class BudgetNotFoundError(NotFoundError):
    def __init__(self, budget_id: int):
        super().__init__(
            message=f"Budget with ID {budget_id} not found. It may have been deleted or you don't have permission to access it.",
            error_code="BUDGET_NOT_FOUND",
            details={"budget_id": budget_id},
        )


class DuplicateBudgetError(ConflictError):
    def __init__(self, category: str, period: str):
        super().__init__(
            message=f"A budget for category '{category}' with period '{period}' already exists. Please update the existing budget instead.",
            error_code="DUPLICATE_BUDGET",
            details={"category": category, "period": period},
        )


class InvalidCredentialsError(AuthenticationError):
    def __init__(self):
        super().__init__(
            message="Invalid email or password. Please check your credentials and try again.",
            error_code="INVALID_CREDENTIALS",
        )


class UserAlreadyExistsError(ConflictError):
    def __init__(self, email: str):
        super().__init__(
            message="An account with this email already exists. Please use a different email or try logging in.",
            error_code="USER_ALREADY_EXISTS",
            details={"email": email},
        )


class AccountInactiveError(AuthenticationError):
    def __init__(self):
        super().__init__(
            message="Your account has been deactivated. Please contact support for assistance.",
            error_code="ACCOUNT_INACTIVE",
        )


class TokenExpiredError(AuthenticationError):
    def __init__(self):
        super().__init__(
            message="Your session has expired. Please log in again to continue.",
            error_code="TOKEN_EXPIRED",
        )


class InvalidTokenError(AuthenticationError):
    def __init__(self):
        super().__init__(
            message="Invalid authentication token. Please log in again.",
            error_code="INVALID_TOKEN",
        )


class CategorizationError(BusinessLogicError):
    def __init__(self, description: str):
        super().__init__(
            message="Failed to categorize transaction. Please try again or set category manually.",
            error_code="CATEGORIZATION_FAILED",
            details={"description": description},
        )


class InsufficientDataError(BusinessLogicError):
    def __init__(self, period: str):
        super().__init__(
            message=f"No transaction data available for the selected period: {period}.",
            error_code="INSUFFICIENT_DATA",
            details={"period": period},
        )
