"""User model for authentication and user management.

This module defines the User SQLAlchemy model representing registered users
in the finance tracker application with relationships to transactions and budgets.
"""

from sqlalchemy import Boolean, Column, DateTime, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.config import settings
from app.core.database import Base


class User(Base):
    """User model representing registered application users.

    Stores user authentication information and provides relationships
    to user-owned financial data (transactions and budgets).

    Attributes:
        id: Primary key identifier
        email: Unique user email address (indexed)
        hashed_password: Bcrypt hashed password for authentication
        is_active: Account status flag for soft deletion
        created_at: Account creation timestamp
        updated_at: Last modification timestamp
        transactions: Relationship to user's transactions
        budgets: Relationship to user's budgets

    Table Configuration:
        - Schema-aware table placement
        - Unique email constraint with indexing
        - Automatic timestamp management
    """

    __tablename__ = "users"
    __table_args__ = {"schema": settings.DATABASE_SCHEMA}

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    transactions = relationship("Transaction", back_populates="owner")
    budgets = relationship("Budget", back_populates="user")
