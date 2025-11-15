"""Standardized API response models for consistent client communication.

This module defines Pydantic models for API responses, error handling,
and validation feedback to ensure consistent response structure across
all endpoints.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from fastapi import status
from pydantic import BaseModel


class ErrorDetail(BaseModel):
    """Detailed error information for API responses.

    Attributes:
        code: Error code identifier
        message: Human-readable error message
        field: Field name for validation errors (optional)
        context: Additional error context data (optional)
    """

    code: str
    message: str
    field: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class APIResponse(BaseModel):
    """Standard API response wrapper for all endpoints.

    Provides consistent response structure with success status,
    data payload, error details, and metadata.

    Attributes:
        success: Operation success status
        message: Response message
        data: Response payload data (optional)
        errors: List of error details (optional)
        meta: Additional metadata (optional)
        timestamp: Response generation timestamp
    """

    success: bool
    message: str
    data: Optional[Any] = None
    errors: Optional[List[ErrorDetail]] = None
    meta: Optional[Dict[str, Any]] = None
    timestamp: datetime = datetime.utcnow()


class ValidationErrorResponse(BaseModel):
    """Specialized response for validation errors.

    Used when request data fails validation checks,
    providing detailed field-level error information.

    Attributes:
        success: Always False for validation errors
        message: Standard validation error message
        errors: List of validation error details
        timestamp: Error occurrence timestamp
    """

    success: bool = False
    message: str = "Validation failed"
    errors: List[ErrorDetail]
    timestamp: datetime = datetime.utcnow()


class SuccessResponse(BaseModel):
    success: bool = True
    message: str
    data: Any
    meta: Optional[Dict[str, Any]] = None
    timestamp: datetime = datetime.utcnow()


class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    error_code: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = datetime.utcnow()


class ResponseMessages:
    AUTH_SUCCESS_LOGIN = "Authentication successful. Welcome back!"
    AUTH_SUCCESS_REGISTER = "Account created successfully. Welcome to Finance Tracker!"
    AUTH_SUCCESS_LOGOUT = "Successfully logged out. See you soon!"
    AUTH_ERROR_INVALID_CREDENTIALS = (
        "Invalid email or password. Please check your credentials and try again."
    )
    AUTH_ERROR_USER_EXISTS = "An account with this email already exists. Please use a different email or try logging in."
    AUTH_ERROR_USER_NOT_FOUND = "No account found with this email address."
    AUTH_ERROR_ACCOUNT_INACTIVE = (
        "Your account has been deactivated. Please contact support for assistance."
    )
    AUTH_ERROR_TOKEN_EXPIRED = (
        "Your session has expired. Please log in again to continue."
    )
    AUTH_ERROR_TOKEN_INVALID = "Invalid authentication token. Please log in again."
    TRANSACTION_SUCCESS_CREATED = (
        "Transaction created successfully and automatically categorized."
    )
    TRANSACTION_SUCCESS_UPDATED = "Transaction updated successfully."
    TRANSACTION_SUCCESS_DELETED = "Transaction deleted successfully."
    TRANSACTION_SUCCESS_RETRIEVED = "Transaction retrieved successfully."
    TRANSACTION_SUCCESS_LIST = "Transactions retrieved successfully."

    TRANSACTION_ERROR_NOT_FOUND = "Transaction not found. It may have been deleted or you don't have permission to access it."
    TRANSACTION_ERROR_INVALID_AMOUNT = (
        "Invalid transaction amount. Amount must be a valid number."
    )
    TRANSACTION_ERROR_INVALID_DATE = (
        "Invalid transaction date. Please provide a valid date."
    )
    TRANSACTION_ERROR_CREATION_FAILED = (
        "Failed to create transaction. Please try again."
    )

    # Budgets
    BUDGET_SUCCESS_CREATED = (
        "Budget created successfully. Start tracking your spending!"
    )
    BUDGET_SUCCESS_UPDATED = "Budget updated successfully."
    BUDGET_SUCCESS_DELETED = "Budget deleted successfully."
    BUDGET_SUCCESS_RETRIEVED = "Budget retrieved successfully."
    BUDGET_SUCCESS_LIST = "Budgets retrieved successfully."

    BUDGET_ERROR_NOT_FOUND = "Budget not found. It may have been deleted or you don't have permission to access it."
    BUDGET_ERROR_DUPLICATE_CATEGORY = "A budget for this category and period already exists. Please update the existing budget instead."
    BUDGET_ERROR_INVALID_AMOUNT = (
        "Invalid budget amount. Amount must be greater than zero."
    )
    BUDGET_ERROR_INVALID_PERIOD = (
        "Invalid budget period. Please select a valid period (weekly, monthly, yearly)."
    )
    CATEGORIZATION_SUCCESS = (
        "Transaction categorized successfully with high confidence."
    )
    CATEGORIZATION_SUCCESS_LOW_CONFIDENCE = "Transaction categorized with moderate confidence. You may want to review the category."
    CATEGORIZATION_ERROR_FAILED = (
        "Failed to categorize transaction. Please try again or set category manually."
    )
    INSIGHTS_SUCCESS_RETRIEVED = "Financial insights generated successfully."
    INSIGHTS_ERROR_NO_DATA = "No transaction data available for the selected period."
    INSIGHTS_ERROR_INVALID_PERIOD = (
        "Invalid time period specified. Please provide a valid date range."
    )

    # General
    SUCCESS_OPERATION = "Operation completed successfully."
    ERROR_INTERNAL = (
        "An unexpected error occurred. Our team has been notified and will investigate."
    )
    ERROR_VALIDATION = "The provided data is invalid. Please check the highlighted fields and try again."
    ERROR_PERMISSION_DENIED = "You don't have permission to perform this action."
    ERROR_RATE_LIMIT = "Too many requests. Please wait a moment before trying again."
    ERROR_SERVICE_UNAVAILABLE = (
        "Service temporarily unavailable. Please try again in a few minutes."
    )


class StatusCodes:
    # Success
    OK = status.HTTP_200_OK
    CREATED = status.HTTP_201_CREATED
    ACCEPTED = status.HTTP_202_ACCEPTED
    NO_CONTENT = status.HTTP_204_NO_CONTENT

    # Client Errors
    BAD_REQUEST = status.HTTP_400_BAD_REQUEST
    UNAUTHORIZED = status.HTTP_401_UNAUTHORIZED
    FORBIDDEN = status.HTTP_403_FORBIDDEN
    NOT_FOUND = status.HTTP_404_NOT_FOUND
    METHOD_NOT_ALLOWED = status.HTTP_405_METHOD_NOT_ALLOWED
    CONFLICT = status.HTTP_409_CONFLICT
    UNPROCESSABLE_ENTITY = status.HTTP_422_UNPROCESSABLE_ENTITY
    TOO_MANY_REQUESTS = status.HTTP_429_TOO_MANY_REQUESTS

    # Server Errors
    INTERNAL_SERVER_ERROR = status.HTTP_500_INTERNAL_SERVER_ERROR
    BAD_GATEWAY = status.HTTP_502_BAD_GATEWAY
    SERVICE_UNAVAILABLE = status.HTTP_503_SERVICE_UNAVAILABLE


def create_success_response(
    message: str,
    data: Any = None,
    meta: Optional[Dict[str, Any]] = None,
    status_code: int = StatusCodes.OK,
) -> Dict[str, Any]:
    response = {
        "success": True,
        "message": message,
        "data": data,
        "timestamp": datetime.utcnow().isoformat(),
    }

    if meta:
        response["meta"] = meta

    return response


def create_error_response(
    message: str,
    error_code: str,
    details: Optional[Dict[str, Any]] = None,
    status_code: int = StatusCodes.BAD_REQUEST,
) -> Dict[str, Any]:
    response = {
        "success": False,
        "message": message,
        "error_code": error_code,
        "timestamp": datetime.utcnow().isoformat(),
    }

    if details:
        response["details"] = details

    return response


def create_validation_error_response(
    errors: List[Dict[str, Any]],
) -> Dict[str, Any]:
    return {
        "success": False,
        "message": ResponseMessages.ERROR_VALIDATION,
        "errors": errors,
        "timestamp": datetime.utcnow().isoformat(),
    }
