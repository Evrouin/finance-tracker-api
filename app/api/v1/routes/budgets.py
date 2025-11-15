import logging
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.crud import BudgetCRUD
from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.responses import ResponseMessages, create_success_response
from app.models.user import User
from app.schemas.budget import (
    BudgetCreate,
    BudgetResponse,
    BudgetUpdate,
    BudgetWithSpending,
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED)
def create_budget(
    budget: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        logger.info(f"Creating budget for user {current_user.id}")
        result = BudgetCRUD.create(db=db, budget=budget, user_id=current_user.id)
        logger.info(f"Budget created successfully: {result.id}")
        return result
    except ValueError as e:
        logger.warning(f"Budget creation failed: {str(e)}")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))


@router.get("/", response_model=List[BudgetResponse])
def list_budgets(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"Retrieving budgets for user {current_user.id}")
    budgets = BudgetCRUD.get_multi(
        db=db, user_id=current_user.id, skip=skip, limit=limit
    )
    logger.info(f"Retrieved {len(budgets)} budgets")
    return budgets


@router.get("/{budget_id}", response_model=BudgetResponse)
def get_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"Retrieving budget {budget_id} for user {current_user.id}")
    budget = BudgetCRUD.get(db=db, budget_id=budget_id, user_id=current_user.id)
    if not budget:
        logger.warning(f"Budget {budget_id} not found for user {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ResponseMessages.BUDGET_ERROR_NOT_FOUND,
        )
    return budget


@router.get("/{budget_id}/spending", response_model=BudgetWithSpending)
def get_budget_with_spending(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(
        f"Retrieving budget {budget_id} with spending for user {current_user.id}"
    )
    budget = BudgetCRUD.get(db=db, budget_id=budget_id, user_id=current_user.id)
    if not budget:
        logger.warning(f"Budget {budget_id} not found for user {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ResponseMessages.BUDGET_ERROR_NOT_FOUND,
        )

    spending_data = BudgetCRUD.get_spending_analysis(db=db, budget=budget)
    logger.info(f"Retrieved spending data for budget {budget_id}")

    return BudgetWithSpending(**budget.__dict__, **spending_data)


@router.put("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    budget_update: BudgetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"Updating budget {budget_id} for user {current_user.id}")
    budget = BudgetCRUD.update(
        db=db,
        budget_id=budget_id,
        budget_update=budget_update,
        user_id=current_user.id,
    )
    if not budget:
        logger.warning(f"Budget {budget_id} not found for user {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ResponseMessages.BUDGET_ERROR_NOT_FOUND,
        )
    logger.info(f"Budget {budget_id} updated successfully")
    return budget


@router.delete("/{budget_id}")
def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    logger.info(f"Deleting budget {budget_id} for user {current_user.id}")
    success = BudgetCRUD.delete(db=db, budget_id=budget_id, user_id=current_user.id)
    if not success:
        logger.warning(f"Budget {budget_id} not found for user {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=ResponseMessages.BUDGET_ERROR_NOT_FOUND,
        )

    logger.info(f"Budget {budget_id} deleted successfully")
    return create_success_response(
        message=ResponseMessages.BUDGET_SUCCESS_DELETED,
        data={"budget_id": budget_id, "deleted": True},
    )
