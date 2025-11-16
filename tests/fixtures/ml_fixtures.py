"""ML and categorization test fixtures."""

import pytest


@pytest.fixture
def categorization_test_data():
    """Test data for ML categorization."""
    return [
        {"description": "McDonald's lunch", "expected_category": "food"},
        {"description": "Shell gas station", "expected_category": "transport"},
        {"description": "Netflix subscription", "expected_category": "entertainment"},
        {"description": "Walmart groceries", "expected_category": "food"},
        {"description": "Uber ride", "expected_category": "transport"},
        {"description": "Amazon purchase", "expected_category": "shopping"},
        {"description": "Electric bill payment", "expected_category": "utilities"},
    ]


@pytest.fixture
def ml_training_data():
    """Sample training data for ML models."""
    return [
        {"description": "Starbucks coffee", "category": "food"},
        {"description": "Subway sandwich", "category": "food"},
        {"description": "Gas station fill up", "category": "transport"},
        {"description": "Bus ticket", "category": "transport"},
        {"description": "Movie theater", "category": "entertainment"},
        {"description": "Spotify premium", "category": "entertainment"},
        {"description": "Target shopping", "category": "shopping"},
        {"description": "Best Buy electronics", "category": "shopping"},
        {"description": "Water bill", "category": "utilities"},
        {"description": "Internet service", "category": "utilities"},
    ]


@pytest.fixture
def confidence_test_cases():
    """Test cases for confidence scoring."""
    return [
        {"description": "McDonald's", "min_confidence": 0.8},
        {"description": "Random text xyz", "max_confidence": 0.3},
        {"description": "Starbucks coffee", "min_confidence": 0.7},
        {"description": "Ambiguous store", "max_confidence": 0.5},
    ]


@pytest.fixture
def feedback_data():
    """ML feedback test data."""
    return [
        {
            "description": "Coffee shop",
            "predicted_category": "shopping",
            "actual_category": "food",
            "feedback_type": "correction",
        },
        {
            "description": "Gas station",
            "predicted_category": "transport",
            "actual_category": "transport",
            "feedback_type": "confirmation",
        },
    ]


@pytest.fixture
def model_versions_data():
    """Model version test data."""
    return [
        {
            "version": "v1.0.0",
            "accuracy": 0.85,
            "created_at": "2024-01-01T00:00:00Z",
            "is_active": False,
        },
        {
            "version": "v1.1.0",
            "accuracy": 0.87,
            "created_at": "2024-02-01T00:00:00Z",
            "is_active": True,
        },
    ]


@pytest.fixture
def ab_test_config():
    """A/B test configuration data."""
    return {
        "name": "model_comparison_test",
        "model_a_version": "v1.0.0",
        "model_b_version": "v1.1.0",
        "traffic_split": 0.5,
        "start_date": "2024-03-01T00:00:00Z",
        "end_date": "2024-03-31T23:59:59Z",
    }


@pytest.fixture
def categorization_request_data():
    """Request data for categorization API."""
    return {
        "description": "Test transaction description",
        "amount": 25.50,
        "merchant": "Test Merchant",
    }


@pytest.fixture
def batch_categorization_data():
    """Batch categorization test data."""
    return [
        {"description": "McDonald's Big Mac", "amount": 8.99},
        {"description": "Shell Gas Station", "amount": 45.00},
        {"description": "Netflix Monthly", "amount": 15.99},
        {"description": "Walmart Groceries", "amount": 67.43},
        {"description": "Uber Ride Downtown", "amount": 12.50},
    ]
