"""Budget-related test fixtures."""

import pytest


@pytest.fixture
def budget_data():
    """Basic budget data."""
    return {"category": "food", "amount": 500.00, "period": "monthly"}


@pytest.fixture
def multiple_budgets_data():
    """Multiple budgets for different categories."""
    return [
        {"category": "food", "amount": 500.00, "period": "monthly"},
        {"category": "transport", "amount": 200.00, "period": "monthly"},
        {"category": "entertainment", "amount": 150.00, "period": "monthly"},
        {"category": "shopping", "amount": 300.00, "period": "monthly"},
        {"category": "utilities", "amount": 250.00, "period": "monthly"},
    ]


@pytest.fixture
def weekly_budget_data():
    """Weekly budget data."""
    return {"category": "groceries", "amount": 125.00, "period": "weekly"}


@pytest.fixture
def yearly_budget_data():
    """Yearly budget data."""
    return {"category": "vacation", "amount": 5000.00, "period": "yearly"}


@pytest.fixture
def invalid_budget_data():
    """Invalid budget data for testing validation."""
    return [
        {"category": "", "amount": 500.00, "period": "monthly"},
        {"category": "food", "amount": -100.00, "period": "monthly"},
        {"category": "food", "amount": 500.00, "period": "invalid"},
        {"amount": 500.00, "period": "monthly"},  # Missing category
        {"category": "food", "period": "monthly"},  # Missing amount
    ]


@pytest.fixture
def budget_periods():
    """Valid budget periods."""
    return ["weekly", "monthly", "yearly"]


@pytest.fixture
def created_budget(client, authenticated_user, budget_data):
    """Create a budget and return the response."""
    if not authenticated_user:
        return None

    response = client.post(
        "/api/v1/budgets/", json=budget_data, headers=authenticated_user["headers"]
    )

    if response.status_code == 201:
        return response.json()
    return None


@pytest.fixture
def multiple_created_budgets(client, authenticated_user, multiple_budgets_data):
    """Create multiple budgets for testing."""
    if not authenticated_user:
        return []

    created_budgets = []
    for budget_data in multiple_budgets_data:
        response = client.post(
            "/api/v1/budgets/", json=budget_data, headers=authenticated_user["headers"]
        )

        if response.status_code == 201:
            created_budgets.append(response.json())

    return created_budgets


@pytest.fixture
def budget_with_transactions(client, authenticated_user, budget_data):
    """Create a budget with related transactions."""
    if not authenticated_user:
        return None

    # Create budget
    budget_response = client.post(
        "/api/v1/budgets/", json=budget_data, headers=authenticated_user["headers"]
    )

    if budget_response.status_code != 201:
        return None

    budget = budget_response.json()

    # Create transactions in same category
    transactions = []
    transaction_amounts = [50.00, 75.00, 30.00, 45.00]

    for amount in transaction_amounts:
        transaction_data = {
            "amount": amount,
            "description": f"Expense ${amount}",
            "type": "expense",
            "category": budget_data["category"],
        }

        trans_response = client.post(
            "/api/v1/transactions/",
            json=transaction_data,
            headers=authenticated_user["headers"],
        )

        if trans_response.status_code == 201:
            transactions.append(trans_response.json())

    return {
        "budget": budget,
        "transactions": transactions,
        "total_spent": sum(transaction_amounts),
    }
