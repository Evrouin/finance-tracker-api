from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.crud import BudgetCRUD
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
from app.schemas.budget import (
    BudgetCreate,
    BudgetResponse,
    BudgetUpdate,
    BudgetWithSpending,
)

router = APIRouter()


@router.post("/", response_model=BudgetResponse)
def create_budget(
    budget: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new budget."""
    try:
        db_budget = BudgetCRUD.create(db=db, budget=budget, user_id=current_user.id)

        log_success(
            StatusCode.SUCCESS_CREATED,
            "Budget created successfully",
            LogContext(
                user_id=current_user.id,
                extra={
                    "budget_id": db_budget.id,
                    "category": db_budget.category,
                    "amount": float(db_budget.amount),
                    "period": db_budget.period,
                },
            ),
        )

        return create_success_response(
            message=ResponseMessages.BUDGET_SUCCESS_CREATED, data={"budget": db_budget}
        )

    except ValueError as e:
        if "already exists" in str(e):
            log_warning(
                StatusCode.BUDGET_DUPLICATE,
                "Duplicate budget creation attempt",
                LogContext(
                    user_id=current_user.id, extra={"category": budget.category}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.CONFLICT,
                detail=create_error_response(
                    message=ResponseMessages.BUDGET_ERROR_DUPLICATE_CATEGORY,
                    error_code=str(StatusCode.BUDGET_DUPLICATE),
                ),
            )
        else:
            log_warning(
                StatusCode.VALIDATION_ERROR,
                f"Budget validation failed: {str(e)}",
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
            StatusCode.BUDGET_CREATION_FAILED,
            "Failed to create budget",
            LogContext(user_id=current_user.id, extra={"category": budget.category}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to create budget",
                error_code=str(StatusCode.BUDGET_CREATION_FAILED),
            ),
        )


@router.get("/", response_model=List[BudgetWithSpending])
def get_budgets(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get user's budgets with spending analysis."""
    try:
        budgets = BudgetCRUD.get_multi(
            db=db, user_id=current_user.id, skip=skip, limit=limit
        )
        budgets_with_spending = []

        for budget in budgets:
            spending_analysis = BudgetCRUD.get_spending_analysis(db, budget)
            budget_data = BudgetWithSpending(
                **budget.__dict__,
                spent_amount=spending_analysis["spent_amount"],
                remaining_amount=spending_analysis["remaining_amount"],
                percentage_used=spending_analysis["percentage_used"],
            )
            budgets_with_spending.append(budget_data)

        log_success(
            StatusCode.SUCCESS_OPERATION,
            f"Retrieved {len(budgets)} budgets",
            LogContext(user_id=current_user.id, extra={"count": len(budgets)}),
        )

        return budgets_with_spending

    except Exception:
        log_error(
            StatusCode.BUDGET_FETCH_ERROR,
            "Failed to retrieve budgets",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve budgets",
                error_code=str(StatusCode.BUDGET_FETCH_ERROR),
            ),
        )


@router.get("/{budget_id}", response_model=BudgetWithSpending)
def get_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific budget with spending analysis."""
    budget = BudgetCRUD.get(db=db, budget_id=budget_id, user_id=current_user.id)
    if not budget:
        log_warning(
            StatusCode.BUDGET_NOT_FOUND,
            "Budget not found",
            LogContext(user_id=current_user.id, extra={"budget_id": budget_id}),
        )
        raise HTTPException(
            status_code=StatusCodes.NOT_FOUND,
            detail=create_error_response(
                message=ResponseMessages.BUDGET_ERROR_NOT_FOUND,
                error_code=str(StatusCode.BUDGET_NOT_FOUND),
            ),
        )

    spending_analysis = BudgetCRUD.get_spending_analysis(db, budget)
    budget_with_spending = BudgetWithSpending(
        **budget.__dict__,
        spent_amount=spending_analysis["spent_amount"],
        remaining_amount=spending_analysis["remaining_amount"],
        percentage_used=spending_analysis["percentage_used"],
    )

    log_success(
        StatusCode.SUCCESS_OPERATION,
        "Budget retrieved successfully",
        LogContext(user_id=current_user.id, extra={"budget_id": budget_id}),
    )

    return budget_with_spending


@router.put("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    budget_update: BudgetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an existing budget."""
    try:
        db_budget = BudgetCRUD.update(
            db=db,
            budget_id=budget_id,
            budget_update=budget_update,
            user_id=current_user.id,
        )
        if not db_budget:
            log_warning(
                StatusCode.BUDGET_NOT_FOUND,
                "Budget not found for update",
                LogContext(user_id=current_user.id, extra={"budget_id": budget_id}),
            )
            raise HTTPException(
                status_code=StatusCodes.NOT_FOUND,
                detail=create_error_response(
                    message=ResponseMessages.BUDGET_ERROR_NOT_FOUND,
                    error_code=str(StatusCode.BUDGET_NOT_FOUND),
                ),
            )

        log_success(
            StatusCode.SUCCESS_UPDATED,
            "Budget updated successfully",
            LogContext(
                user_id=current_user.id,
                extra={
                    "budget_id": budget_id,
                    "updated_fields": budget_update.dict(exclude_unset=True),
                },
            ),
        )

        return create_success_response(
            message=ResponseMessages.BUDGET_SUCCESS_UPDATED, data={"budget": db_budget}
        )

    except Exception:
        log_error(
            StatusCode.BUDGET_UPDATE_FAILED,
            "Failed to update budget",
            LogContext(user_id=current_user.id, extra={"budget_id": budget_id}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to update budget",
                error_code=str(StatusCode.BUDGET_UPDATE_FAILED),
            ),
        )


@router.get("/{budget_id}/spending")
def get_budget_spending(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get spending analysis for a specific budget."""
    budget = BudgetCRUD.get(db=db, budget_id=budget_id, user_id=current_user.id)
    if not budget:
        log_warning(
            StatusCode.BUDGET_NOT_FOUND,
            "Budget not found for spending analysis",
            LogContext(user_id=current_user.id, extra={"budget_id": budget_id}),
        )
        raise HTTPException(
            status_code=StatusCodes.NOT_FOUND,
            detail=create_error_response(
                message=ResponseMessages.BUDGET_ERROR_NOT_FOUND,
                error_code=str(StatusCode.BUDGET_NOT_FOUND),
            ),
        )

    spending_analysis = BudgetCRUD.get_spending_analysis(db, budget)

    log_success(
        StatusCode.SUCCESS_OPERATION,
        "Budget spending analysis retrieved",
        LogContext(
            user_id=current_user.id,
            extra={
                "budget_id": budget_id,
                "spent_amount": float(spending_analysis["spent_amount"]),
                "percentage_used": spending_analysis["percentage_used"],
            },
        ),
    )

    return create_success_response(
        message="Budget spending analysis retrieved successfully",
        data={
            "budget_id": budget_id,
            "category": budget.category,
            "budget_amount": budget.amount,
            "spent_amount": spending_analysis["spent_amount"],
            "remaining_amount": spending_analysis["remaining_amount"],
            "percentage_used": spending_analysis["percentage_used"],
            "period": budget.period,
        },
    )


@router.delete("/{budget_id}")
def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a budget."""
    try:
        success = BudgetCRUD.delete(db=db, budget_id=budget_id, user_id=current_user.id)
        if not success:
            log_warning(
                StatusCode.BUDGET_NOT_FOUND,
                "Budget not found for deletion",
                LogContext(user_id=current_user.id, extra={"budget_id": budget_id}),
            )
            raise HTTPException(
                status_code=StatusCodes.NOT_FOUND,
                detail=create_error_response(
                    message=ResponseMessages.BUDGET_ERROR_NOT_FOUND,
                    error_code=str(StatusCode.BUDGET_NOT_FOUND),
                ),
            )

        log_success(
            StatusCode.SUCCESS_DELETED,
            "Budget deleted successfully",
            LogContext(user_id=current_user.id, extra={"budget_id": budget_id}),
        )

        return create_success_response(
            message=ResponseMessages.BUDGET_SUCCESS_DELETED,
            data={"deleted_budget_id": budget_id},
        )

    except Exception:
        log_error(
            StatusCode.BUDGET_DELETION_FAILED,
            "Failed to delete budget",
            LogContext(user_id=current_user.id, extra={"budget_id": budget_id}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to delete budget",
                error_code=str(StatusCode.BUDGET_DELETION_FAILED),
            ),
        )
