"""Transaction-related test fixtures."""

from datetime import datetime, timedelta

import pytest


@pytest.fixture
def transaction_data():
    """Basic transaction data."""
    return {
        "amount": 25.50,
        "description": "Coffee shop",
        "type": "expense",
        "category": "food",
    }


@pytest.fixture
def income_transaction_data():
    """Income transaction data."""
    return {
        "amount": 2500.00,
        "description": "Salary payment",
        "type": "income",
        "category": "income",
    }


@pytest.fixture
def multiple_transactions_data():
    """Multiple transactions for testing."""
    return [
        {
            "amount": 15.99,
            "description": "Lunch",
            "type": "expense",
            "category": "food",
        },
        {
            "amount": 45.00,
            "description": "Gas",
            "type": "expense",
            "category": "transport",
        },
        {
            "amount": 120.00,
            "description": "Groceries",
            "type": "expense",
            "category": "food",
        },
        {
            "amount": 3000.00,
            "description": "Salary",
            "type": "income",
            "category": "income",
        },
        {
            "amount": 89.99,
            "description": "Shopping",
            "type": "expense",
            "category": "shopping",
        },
    ]


@pytest.fixture
def invalid_transaction_data():
    """Invalid transaction data for testing validation."""
    return [
        {"amount": -25.50, "description": "", "type": "expense", "category": "food"},
        {"amount": 0, "description": "Test", "type": "invalid", "category": "food"},
        {
            "amount": "invalid",
            "description": "Test",
            "type": "expense",
            "category": "food",
        },
        {"description": "Missing amount", "type": "expense", "category": "food"},
    ]


@pytest.fixture
def transaction_categories():
    """Common transaction categories."""
    return [
        "food",
        "transport",
        "shopping",
        "entertainment",
        "utilities",
        "healthcare",
        "income",
        "other",
    ]


@pytest.fixture
def monthly_transactions_data():
    """Transactions spread across a month for analytics testing."""
    base_date = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    transactions = []
    for day in range(1, 31):
        date = base_date + timedelta(days=day - 1)
        transactions.extend(
            [
                {
                    "amount": 12.50 + day,
                    "description": f"Daily expense {day}",
                    "type": "expense",
                    "category": "food",
                    "date": date.isoformat(),
                },
                {
                    "amount": 25.00 + (day * 2),
                    "description": f"Transport {day}",
                    "type": "expense",
                    "category": "transport",
                    "date": date.isoformat(),
                },
            ]
        )

    return transactions


@pytest.fixture
def created_transaction(client, authenticated_user, transaction_data):
    """Create a transaction and return the response."""
    if not authenticated_user:
        return None

    response = client.post(
        "/api/v1/transactions/",
        json=transaction_data,
        headers=authenticated_user["headers"],
    )

    if response.status_code == 201:
        return response.json()
    return None


@pytest.fixture
def multiple_created_transactions(
    client, authenticated_user, multiple_transactions_data
):
    """Create multiple transactions for testing."""
    if not authenticated_user:
        return []

    created_transactions = []
    for transaction_data in multiple_transactions_data:
        response = client.post(
            "/api/v1/transactions/",
            json=transaction_data,
            headers=authenticated_user["headers"],
        )

        if response.status_code == 201:
            created_transactions.append(response.json())

    return created_transactions
