"""CRUD operations organized by entity classes.

This module provides database operations for all entities using
class-based organization for better maintainability and testing.
"""

from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Optional

from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from app.core.auth import get_password_hash, verify_password
from app.models.budget import Budget
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.budget import BudgetCreate, BudgetUpdate
from app.schemas.transaction import TransactionCreate, TransactionUpdate
from app.schemas.user import UserCreate


class UserCRUD:
    """CRUD operations for User entity."""

    @staticmethod
    def get(db: Session, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        """Get user by email address."""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def create(db: Session, user: UserCreate) -> User:
        """Create new user with hashed password."""
        hashed_password = get_password_hash(user.password)
        db_user = User(email=user.email, hashed_password=hashed_password)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    @staticmethod
    def authenticate(db: Session, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password."""
        user = UserCRUD.get_by_email(db, email)
        if not user or not verify_password(password, user.hashed_password):
            return None
        return user


class TransactionCRUD:
    """CRUD operations for Transaction entity."""

    @staticmethod
    def get_multi(
        db: Session, user_id: int, skip: int = 0, limit: int = 100
    ) -> List[Transaction]:
        """Get multiple transactions for user with pagination."""
        return (
            db.query(Transaction)
            .filter(Transaction.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def get(db: Session, transaction_id: int, user_id: int) -> Optional[Transaction]:
        """Get single transaction by ID for user."""
        return (
            db.query(Transaction)
            .filter(Transaction.id == transaction_id, Transaction.user_id == user_id)
            .first()
        )

    @staticmethod
    def create(
        db: Session, transaction: TransactionCreate, user_id: int
    ) -> Transaction:
        """Create new transaction for user."""
        db_transaction = Transaction(**transaction.dict(), user_id=user_id)
        db.add(db_transaction)
        db.commit()
        db.refresh(db_transaction)
        return db_transaction

    @staticmethod
    def update(
        db: Session, transaction_id: int, transaction: TransactionUpdate, user_id: int
    ) -> Optional[Transaction]:
        """Update existing transaction for user."""
        db_transaction = TransactionCRUD.get(db, transaction_id, user_id)
        if not db_transaction:
            return None

        update_data = transaction.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_transaction, field, value)

        db.commit()
        db.refresh(db_transaction)
        return db_transaction

    @staticmethod
    def delete(db: Session, transaction_id: int, user_id: int) -> bool:
        """Delete transaction for user."""
        db_transaction = TransactionCRUD.get(db, transaction_id, user_id)
        if not db_transaction:
            return False

        db.delete(db_transaction)
        db.commit()
        return True


class BudgetCRUD:
    """CRUD operations for Budget entity."""

    @staticmethod
    def get_by_category(db: Session, category: str, user_id: int) -> Optional[Budget]:
        """Get budget by category for user."""
        return (
            db.query(Budget)
            .filter(and_(Budget.category == category, Budget.user_id == user_id))
            .first()
        )

    @staticmethod
    def create(db: Session, budget: BudgetCreate, user_id: int) -> Budget:
        """Create new budget for user."""
        existing_budget = BudgetCRUD.get_by_category(db, budget.category, user_id)
        if existing_budget:
            raise ValueError(f"Budget for category '{budget.category}' already exists")

        db_budget = Budget(**budget.dict(), user_id=user_id)
        db.add(db_budget)
        db.commit()
        db.refresh(db_budget)
        return db_budget

    @staticmethod
    def get(db: Session, budget_id: int, user_id: int) -> Optional[Budget]:
        """Get budget by ID for user."""
        return (
            db.query(Budget)
            .filter(and_(Budget.id == budget_id, Budget.user_id == user_id))
            .first()
        )

    @staticmethod
    def get_multi(
        db: Session, user_id: int, skip: int = 0, limit: int = 100
    ) -> List[Budget]:
        """Get multiple budgets for user with pagination."""
        return (
            db.query(Budget)
            .filter(Budget.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    @staticmethod
    def update(
        db: Session, budget_id: int, budget_update: BudgetUpdate, user_id: int
    ) -> Optional[Budget]:
        """Update existing budget for user."""
        db_budget = BudgetCRUD.get(db, budget_id, user_id)
        if not db_budget:
            return None

        update_data = budget_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_budget, field, value)

        db.commit()
        db.refresh(db_budget)
        return db_budget

    @staticmethod
    def delete(db: Session, budget_id: int, user_id: int) -> bool:
        """Delete budget for user."""
        db_budget = BudgetCRUD.get(db, budget_id, user_id)
        if not db_budget:
            return False

        db.delete(db_budget)
        db.commit()
        return True

    @staticmethod
    def get_spending_analysis(db: Session, budget: Budget) -> dict:
        """Calculate spending analysis for budget period."""
        now = datetime.now()

        if budget.period == "weekly":
            period_start = now - timedelta(days=now.weekday())
        elif budget.period == "monthly":
            period_start = now.replace(day=1)
        elif budget.period == "yearly":
            period_start = now.replace(month=1, day=1)
        else:
            period_start = now.replace(day=1)  # Default to monthly

        spent_amount = db.query(func.sum(Transaction.amount)).filter(
            and_(
                Transaction.user_id == budget.user_id,
                Transaction.category == budget.category,
                Transaction.amount < 0,  # Only expenses
                Transaction.created_at >= period_start,
            )
        ).scalar() or Decimal("0")

        spent_amount = abs(spent_amount)
        remaining_amount = budget.amount - spent_amount
        percentage_used = (
            float((spent_amount / budget.amount) * 100) if budget.amount > 0 else 0
        )

        return {
            "spent_amount": spent_amount,
            "remaining_amount": remaining_amount,
            "percentage_used": round(percentage_used, 2),
        }


user_crud = UserCRUD()
transaction_crud = TransactionCRUD()
budget_crud = BudgetCRUD()

# Backward compatibility
get_user = UserCRUD.get
get_user_by_email = UserCRUD.get_by_email
create_user = UserCRUD.create
authenticate_user = UserCRUD.authenticate

get_transactions = TransactionCRUD.get_multi
get_transaction = TransactionCRUD.get
create_transaction = TransactionCRUD.create
update_transaction = TransactionCRUD.update
delete_transaction = TransactionCRUD.delete

get_budget_by_category = BudgetCRUD.get_by_category
create_budget = BudgetCRUD.create
get_budget = BudgetCRUD.get
get_budgets = BudgetCRUD.get_multi
update_budget = BudgetCRUD.update
delete_budget = BudgetCRUD.delete
get_budget_spending = BudgetCRUD.get_spending_analysis
