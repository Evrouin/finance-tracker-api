from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.crud import TransactionCRUD
from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.log_context import LogContext
from app.core.logger import log_error, log_success, log_warning
from app.core.responses import (
    ResponseMessages,
    StatusCodes,
    create_error_response,
    create_success_response,
)
from app.core.status_codes import StatusCode
from app.models.user import User
from app.schemas.transaction import Transaction, TransactionCreate, TransactionUpdate

router = APIRouter()


@router.get("/", response_model=List[Transaction])
async def get_transactions(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(
        100, ge=1, le=1000, description="Maximum number of records to return"
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get user's transactions with pagination."""
    try:
        transactions = TransactionCRUD.get_multi(
            db=db, user_id=current_user.id, skip=skip, limit=limit
        )

        log_success(
            StatusCode.SUCCESS_OPERATION,
            f"Retrieved {len(transactions)} transactions",
            LogContext(
                user_id=current_user.id,
                extra={"skip": skip, "limit": limit, "count": len(transactions)},
            ),
        )

        return transactions
    except Exception:
        log_error(
            StatusCode.TRANSACTION_FETCH_ERROR,
            "Failed to retrieve transactions",
            LogContext(user_id=current_user.id, extra={"skip": skip, "limit": limit}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve transactions",
                error_code=str(StatusCode.TRANSACTION_FETCH_ERROR),
            ),
        )


@router.get("/{transaction_id}", response_model=Transaction)
async def get_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get a specific transaction by ID."""
    transaction = TransactionCRUD.get(
        db=db, transaction_id=transaction_id, user_id=current_user.id
    )
    if not transaction:
        log_warning(
            StatusCode.TRANSACTION_NOT_FOUND,
            "Transaction not found",
            LogContext(
                user_id=current_user.id, extra={"transaction_id": transaction_id}
            ),
        )
        raise HTTPException(
            status_code=StatusCodes.NOT_FOUND,
            detail=create_error_response(
                message=ResponseMessages.TRANSACTION_ERROR_NOT_FOUND,
                error_code=str(StatusCode.TRANSACTION_NOT_FOUND),
                details={"transaction_id": transaction_id},
            ),
        )

    log_success(
        StatusCode.SUCCESS_OPERATION,
        "Transaction retrieved successfully",
        LogContext(user_id=current_user.id, extra={"transaction_id": transaction_id}),
    )

    return transaction


@router.post("/", response_model=Transaction)
async def create_transaction(
    transaction: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new transaction."""
    try:
        db_transaction = TransactionCRUD.create(
            db=db, transaction=transaction, user_id=current_user.id
        )

        log_success(
            StatusCode.TRANSACTION_CREATED_SUCCESS,
            "Transaction created successfully",
            LogContext(
                user_id=current_user.id,
                extra={
                    "transaction_id": db_transaction.id,
                    "amount": float(db_transaction.amount),
                    "category": db_transaction.category,
                    "type": db_transaction.type,
                },
            ),
        )

        return db_transaction
    except ValueError as e:
        log_warning(
            StatusCode.VALIDATION_ERROR,
            f"Transaction validation failed: {str(e)}",
            LogContext(user_id=current_user.id, extra={"error": str(e)}),
        )
        raise HTTPException(
            status_code=StatusCodes.UNPROCESSABLE_ENTITY,
            detail=create_error_response(
                message=str(e), error_code=str(StatusCode.VALIDATION_ERROR)
            ),
        )
    except Exception:
        log_error(
            StatusCode.TRANSACTION_CREATION_FAILED,
            "Failed to create transaction",
            LogContext(
                user_id=current_user.id,
                extra={"amount": float(transaction.amount), "type": transaction.type},
            ),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message=ResponseMessages.TRANSACTION_ERROR_CREATION_FAILED,
                error_code=str(StatusCode.TRANSACTION_CREATION_FAILED),
            ),
        )


@router.put("/{transaction_id}", response_model=Transaction)
async def update_transaction(
    transaction_id: int,
    transaction_update: TransactionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update an existing transaction."""
    try:
        db_transaction = TransactionCRUD.update(
            db=db,
            transaction_id=transaction_id,
            transaction=transaction_update,
            user_id=current_user.id,
        )
        if not db_transaction:
            log_warning(
                StatusCode.TRANSACTION_NOT_FOUND,
                "Transaction not found for update",
                LogContext(
                    user_id=current_user.id, extra={"transaction_id": transaction_id}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.NOT_FOUND,
                detail=create_error_response(
                    message=ResponseMessages.TRANSACTION_ERROR_NOT_FOUND,
                    error_code=str(StatusCode.TRANSACTION_NOT_FOUND),
                    details={"transaction_id": transaction_id},
                ),
            )

        log_success(
            StatusCode.TRANSACTION_UPDATED_SUCCESS,
            "Transaction updated successfully",
            LogContext(
                user_id=current_user.id,
                extra={
                    "transaction_id": transaction_id,
                    "updated_fields": transaction_update.dict(exclude_unset=True),
                },
            ),
        )

        return db_transaction
    except ValueError as e:
        log_warning(
            StatusCode.VALIDATION_ERROR,
            f"Transaction update validation failed: {str(e)}",
            LogContext(
                user_id=current_user.id,
                extra={"transaction_id": transaction_id, "error": str(e)},
            ),
        )
        raise HTTPException(
            status_code=StatusCodes.UNPROCESSABLE_ENTITY,
            detail=create_error_response(
                message=str(e), error_code=str(StatusCode.VALIDATION_ERROR)
            ),
        )
    except Exception as e:
        if not isinstance(e, HTTPException):
            log_error(
                StatusCode.TRANSACTION_UPDATE_FAILED,
                "Failed to update transaction",
                LogContext(
                    user_id=current_user.id, extra={"transaction_id": transaction_id}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.INTERNAL_SERVER_ERROR,
                detail=create_error_response(
                    message="Failed to update transaction",
                    error_code=str(StatusCode.TRANSACTION_UPDATE_FAILED),
                ),
            )
        raise e


@router.delete("/{transaction_id}")
async def delete_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a transaction."""
    try:
        success = TransactionCRUD.delete(
            db=db, transaction_id=transaction_id, user_id=current_user.id
        )
        if not success:
            log_warning(
                StatusCode.TRANSACTION_NOT_FOUND,
                "Transaction not found for deletion",
                LogContext(
                    user_id=current_user.id, extra={"transaction_id": transaction_id}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.NOT_FOUND,
                detail=create_error_response(
                    message=ResponseMessages.TRANSACTION_ERROR_NOT_FOUND,
                    error_code=str(StatusCode.TRANSACTION_NOT_FOUND),
                    details={"transaction_id": transaction_id},
                ),
            )

        log_success(
            StatusCode.TRANSACTION_DELETED_SUCCESS,
            "Transaction deleted successfully",
            LogContext(
                user_id=current_user.id, extra={"transaction_id": transaction_id}
            ),
        )

        return create_success_response(
            message=ResponseMessages.TRANSACTION_SUCCESS_DELETED,
            data={"deleted_transaction_id": transaction_id},
        )
    except Exception as e:
        if not isinstance(e, HTTPException):
            log_error(
                StatusCode.TRANSACTION_DELETION_FAILED,
                "Failed to delete transaction",
                LogContext(
                    user_id=current_user.id, extra={"transaction_id": transaction_id}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.INTERNAL_SERVER_ERROR,
                detail=create_error_response(
                    message="Failed to delete transaction",
                    error_code=str(StatusCode.TRANSACTION_DELETION_FAILED),
                ),
            )
        raise e
