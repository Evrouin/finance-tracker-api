from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, validator

from app.services.categorization_service import get_all_categories


class BudgetBase(BaseModel):
    category: str = Field(..., min_length=1, max_length=50)
    amount: Decimal = Field(..., gt=0)
    period: str = Field(default="monthly")
    is_active: bool = Field(default=True)

    @validator("category")
    def validate_category(cls, v):
        valid_categories = get_all_categories()
        if v.lower() not in [cat.lower() for cat in valid_categories]:
            raise ValueError(f"Category must be one of: {valid_categories}")
        return v.lower()

    @validator("period")
    def validate_period(cls, v):
        allowed_periods = ["weekly", "monthly", "yearly"]
        if v not in allowed_periods:
            raise ValueError(f"Period must be one of: {allowed_periods}")
        return v


class BudgetCreate(BudgetBase):
    pass


class BudgetUpdate(BaseModel):
    amount: Optional[Decimal] = Field(None, gt=0)
    period: Optional[str] = None
    is_active: Optional[bool] = None

    @validator("period")
    def validate_period(cls, v):
        if v is not None:
            allowed_periods = ["weekly", "monthly", "yearly"]
            if v not in allowed_periods:
                raise ValueError(f"Period must be one of: {allowed_periods}")
        return v


class BudgetResponse(BudgetBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class BudgetWithSpending(BudgetResponse):
    spent_amount: Decimal
    remaining_amount: Decimal
    percentage_used: float
