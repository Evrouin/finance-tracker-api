"""Transaction model for financial transaction management.

This module defines the Transaction SQLAlchemy model representing individual
financial transactions (income/expenses) with automatic categorization support.
"""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.config import settings
from app.core.database import Base


class Transaction(Base):
    """Transaction model representing individual financial entries.

    Stores detailed information about income and expense transactions
    with automatic categorization and user ownership tracking.

    Attributes:
        id: Primary key identifier
        amount: Transaction amount (Decimal for precision)
        description: Transaction description/memo
        category: Auto-assigned or manual category
        type: Transaction type ("income" or "expense")
        date: Transaction occurrence date
        created_at: Record creation timestamp
        updated_at: Last modification timestamp
        user_id: Foreign key to owning user
        owner: Relationship to User model

    Table Configuration:
        - Schema-aware table placement
        - Foreign key constraint to users table
        - Decimal precision for financial amounts (10,2)
        - Automatic timestamp management

    Business Rules:
        - Positive amounts for income, negative for expenses
        - Categories assigned via automatic categorization service
        - User isolation enforced via foreign key relationship
    """

    __tablename__ = "transactions"
    __table_args__ = {"schema": settings.DATABASE_SCHEMA}

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Numeric(10, 2), nullable=False)
    description = Column(String, nullable=False)
    category = Column(String, default="Uncategorized")
    type = Column(String, nullable=False)  # "income" or "expense"
    date = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Foreign key and relationship
    user_id = Column(
        Integer,
        ForeignKey(f"{settings.DATABASE_SCHEMA}.users.id"),
        nullable=False,
    )
    owner = relationship("User", back_populates="transactions")
