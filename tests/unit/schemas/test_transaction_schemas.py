"""Unit tests for transaction schemas."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.transaction import Transaction, TransactionCreate, TransactionUpdate


class TestTransactionSchemas:
    """Test transaction Pydantic schemas."""

    def test_transaction_create_valid(self):
        """Test valid transaction creation schema."""
        transaction_data = {
            "description": "Coffee purchase",
            "amount": 4.50,
            "type": "expense",
            "category": "food",
        }

        transaction = TransactionCreate(**transaction_data)
        assert transaction.description == "Coffee purchase"
        assert transaction.amount == Decimal("4.50")
        assert transaction.type == "expense"
        assert transaction.category == "food"

    def test_transaction_create_invalid_type(self):
        """Test transaction creation with invalid type."""
        transaction_data = {
            "description": "Test transaction",
            "amount": 100.00,
            "type": "invalid_type",
            "category": "food",
        }

        with pytest.raises(ValidationError) as exc_info:
            TransactionCreate(**transaction_data)

        assert "type" in str(exc_info.value)

    def test_transaction_create_negative_amount(self):
        """Test transaction creation with negative amount (should be allowed)."""
        transaction_data = {
            "description": "Test transaction",
            "amount": -50.00,
            "type": "expense",
            "category": "food",
        }

        # Negative amounts should be allowed
        transaction = TransactionCreate(**transaction_data)
        assert transaction.amount == -50.00

    def test_transaction_create_zero_amount(self):
        """Test transaction creation with zero amount."""
        transaction_data = {
            "description": "Test transaction",
            "amount": 0.00,
            "type": "expense",
            "category": "food",
        }

        with pytest.raises(ValidationError) as exc_info:
            TransactionCreate(**transaction_data)

        assert "amount" in str(exc_info.value)

    def test_transaction_update_partial(self):
        """Test partial transaction update schema."""
        update_data = {"description": "Updated description"}

        transaction_update = TransactionUpdate(**update_data)
        assert transaction_update.description == "Updated description"
        assert transaction_update.amount is None
        assert transaction_update.type is None
        assert transaction_update.category is None

    def test_transaction_update_invalid_type(self):
        """Test transaction update with invalid type."""
        update_data = {"type": "invalid_type"}

        with pytest.raises(ValidationError):
            TransactionUpdate(**update_data)

    def test_transaction_response_schema(self):
        """Test transaction response schema."""
        transaction_data = {
            "id": 1,
            "description": "Coffee purchase",
            "amount": 4.50,
            "type": "expense",
            "category": "food",
            "user_id": 1,
            "date": "2023-01-01T00:00:00",
            "created_at": "2023-01-01T00:00:00",
        }

        transaction_response = Transaction(**transaction_data)
        assert transaction_response.id == 1
        assert transaction_response.description == "Coffee purchase"
        assert transaction_response.amount == Decimal("4.50")
        assert transaction_response.type == "expense"
        assert transaction_response.category == "food"
        assert transaction_response.user_id == 1
