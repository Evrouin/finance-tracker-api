"""Budget model for financial budget management and tracking.

This module defines the Budget SQLAlchemy model representing user-defined
spending limits by category with period-based tracking (weekly/monthly/yearly).
"""

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.config import settings
from app.core.database import Base


class Budget(Base):
    """Budget model representing spending limits by category.

    Stores user-defined budget limits for specific spending categories
    with configurable time periods and spending analysis capabilities.

    Attributes:
        id: Primary key identifier
        user_id: Foreign key to owning user
        category: Spending category name (max 50 chars)
        amount: Budget limit amount (Decimal for precision)
        period: Budget period ("weekly", "monthly", "yearly")
        is_active: Budget status flag for soft deletion
        created_at: Budget creation timestamp
        updated_at: Last modification timestamp
        user: Relationship to User model

    Table Configuration:
        - Schema-aware table placement
        - Foreign key constraint to users table
        - Decimal precision for budget amounts (10,2)
        - Automatic timestamp management

    Business Rules:
        - One budget per category per user (enforced at application level)
        - Default period is "monthly"
        - Spending analysis calculated against transaction history
        - Soft deletion via is_active flag

    Usage Example:
        budget = Budget(
            user_id=1,
            category="Food",
            amount=Decimal("500.00"),
            period="monthly"
        )
    """

    __tablename__ = "budgets"
    __table_args__ = {"schema": settings.DATABASE_SCHEMA}

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey(f"{settings.DATABASE_SCHEMA}.users.id"),
        nullable=False,
    )
    category = Column(String(50), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    period = Column(
        String(20), nullable=False, default="monthly"
    )  # monthly, weekly, yearly
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationship
    user = relationship("User", back_populates="budgets")

    def __repr__(self):
        """String representation of Budget instance.

        Returns:
            Formatted string showing key budget attributes
        """
        return f"<Budget(category={self.category}, amount={self.amount}, period={self.period})>"
