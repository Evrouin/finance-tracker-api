import traceback
from datetime import datetime

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import BaseAPIException
from app.core.log_context import LogContext
from app.core.logger import logger


async def base_api_exception_handler(
    request: Request, exc: BaseAPIException
) -> JSONResponse:
    context = LogContext.from_request(request)

    logger.error(exc.error_code, exc.detail["message"], context, error=str(exc))

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail["message"],
            "error_code": exc.error_code,
            "details": exc.details,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    context = LogContext.from_request(request)

    errors = []
    for error in exc.errors():
        field_path = " -> ".join(str(loc) for loc in error["loc"])
        errors.append(
            {
                "field": field_path,
                "message": error["msg"],
                "type": error["type"],
                "input": error.get("input"),
            }
        )

    logger.warning(
        "VALIDATION_ERROR",
        f"Request validation failed: {len(errors)} errors",
        context,
        extra={"validation_errors": errors},
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "message": "The provided data is invalid. Please check the highlighted fields and try again.",
            "error_code": "VALIDATION_ERROR",
            "errors": errors,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


async def integrity_error_handler(
    request: Request, exc: IntegrityError
) -> JSONResponse:
    context = LogContext.from_request(request)

    error_message = "A database constraint was violated."
    error_code = "INTEGRITY_ERROR"

    if "unique constraint" in str(exc.orig).lower():
        error_message = "This record already exists. Please check for duplicates."
        error_code = "DUPLICATE_RECORD"
    elif "foreign key constraint" in str(exc.orig).lower():
        error_message = "Referenced record does not exist."
        error_code = "INVALID_REFERENCE"
    elif "not null constraint" in str(exc.orig).lower():
        error_message = "Required field is missing."
        error_code = "MISSING_REQUIRED_FIELD"

    logger.error(error_code, error_message, context, error=str(exc.orig))

    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "success": False,
            "message": error_message,
            "error_code": error_code,
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


async def sqlalchemy_error_handler(
    request: Request, exc: SQLAlchemyError
) -> JSONResponse:
    context = LogContext.from_request(request)

    logger.error("DATABASE_ERROR", "Database operation failed", context, error=str(exc))

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "A database error occurred. Please try again later.",
            "error_code": "DATABASE_ERROR",
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    context = LogContext.from_request(request)

    error_traceback = traceback.format_exc()

    logger.error(
        "INTERNAL_SERVER_ERROR",
        "An unexpected error occurred",
        context,
        error=str(exc),
        extra={"traceback": error_traceback},
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "An unexpected error occurred. Our team has been notified and will investigate.",
            "error_code": "INTERNAL_SERVER_ERROR",
            "timestamp": datetime.utcnow().isoformat(),
        },
    )


def register_exception_handlers(app):
    app.add_exception_handler(BaseAPIException, base_api_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
    app.add_exception_handler(Exception, general_exception_handler)
