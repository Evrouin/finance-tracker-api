from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, validator


class TransactionBase(BaseModel):
    amount: Decimal
    description: str
    category: Optional[str] = "Uncategorized"
    type: str

    @validator("type")
    def validate_type(cls, v):
        if v not in ["income", "expense"]:
            raise ValueError("Type must be 'income' or 'expense'")
        return v

    @validator("amount")
    def validate_amount(cls, v):
        if v == 0:
            raise ValueError("Amount cannot be zero")
        return v


class TransactionCreate(TransactionBase):
    pass


class TransactionUpdate(BaseModel):
    amount: Optional[Decimal] = None
    description: Optional[str] = None
    category: Optional[str] = None
    type: Optional[str] = None

    @validator("type")
    def validate_type(cls, v):
        if v is not None and v not in ["income", "expense"]:
            raise ValueError("Type must be 'income' or 'expense'")
        return v


class Transaction(TransactionBase):
    id: int
    user_id: int
    date: datetime
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
