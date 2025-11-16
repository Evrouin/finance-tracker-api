"""Database and performance test fixtures."""

from datetime import datetime, timedelta

import pytest


@pytest.fixture
def database_test_data():
    """Large dataset for database performance testing."""
    base_date = datetime.now() - timedelta(days=365)

    # Generate 1000 transactions over a year
    transactions = []
    for i in range(1000):
        date = base_date + timedelta(days=i % 365)
        transactions.append(
            {
                "amount": round(10.00 + (i % 100), 2),
                "description": f"Transaction {i}",
                "type": "expense" if i % 4 != 0 else "income",
                "category": ["food", "transport", "shopping", "entertainment"][i % 4],
                "date": date.isoformat(),
            }
        )

    return transactions


@pytest.fixture
def performance_test_config():
    """Performance testing configuration."""
    return {
        "concurrent_users": [1, 5, 10, 20],
        "request_counts": [10, 50, 100, 500],
        "timeout_seconds": 30,
        "acceptable_response_time_ms": 200,
        "acceptable_error_rate": 0.01,  # 1%
    }


@pytest.fixture
def cache_test_scenarios():
    """Cache testing scenarios."""
    return {
        "cache_hit_scenarios": [
            {
                "endpoint": "/api/v1/insights/dashboard/2024/1",
                "cache_key": "dashboard_2024_1",
            },
            {"endpoint": "/api/v1/transactions/", "cache_key": "transactions_list"},
        ],
        "cache_invalidation_scenarios": [
            {
                "action": "create_transaction",
                "invalidates": ["transactions_list", "dashboard"],
            },
            {"action": "update_budget", "invalidates": ["budget_list", "dashboard"]},
        ],
    }


@pytest.fixture
def database_migration_test_data():
    """Test data for database migration testing."""
    return {
        "pre_migration_data": [
            {"table": "users", "count": 10},
            {"table": "transactions", "count": 100},
            {"table": "budgets", "count": 20},
        ],
        "migration_scripts": [
            "001_initial_schema.sql",
            "002_add_categories.sql",
            "003_add_ml_features.sql",
        ],
    }


@pytest.fixture
def backup_restore_test_data():
    """Test data for backup and restore operations."""
    return {
        "backup_scenarios": [
            {
                "type": "full_backup",
                "expected_tables": ["users", "transactions", "budgets"],
            },
            {"type": "incremental_backup", "since": "2024-01-01"},
        ],
        "restore_scenarios": [
            {"backup_file": "test_backup.sql", "expected_records": 100},
        ],
    }


@pytest.fixture
def connection_pool_test_config():
    """Database connection pool testing configuration."""
    return {
        "pool_sizes": [5, 10, 20, 50],
        "concurrent_connections": [1, 5, 10, 25, 50],
        "connection_timeout": 30,
        "query_timeout": 10,
    }


@pytest.fixture
def transaction_isolation_test_data():
    """Test data for database transaction isolation."""
    return {
        "concurrent_operations": [
            {"operation": "create", "table": "transactions", "data": {"amount": 100}},
            {
                "operation": "update",
                "table": "transactions",
                "id": 1,
                "data": {"amount": 200},
            },
            {"operation": "delete", "table": "transactions", "id": 2},
        ],
        "isolation_levels": ["READ_COMMITTED", "REPEATABLE_READ", "SERIALIZABLE"],
    }


@pytest.fixture
def data_consistency_checks():
    """Data consistency validation checks."""
    return {
        "referential_integrity": [
            {
                "table": "transactions",
                "foreign_key": "user_id",
                "references": "users.id",
            },
            {"table": "budgets", "foreign_key": "user_id", "references": "users.id"},
        ],
        "data_validation": [
            {"table": "transactions", "field": "amount", "constraint": "NOT NULL"},
            {"table": "users", "field": "email", "constraint": "UNIQUE"},
            {
                "table": "budgets",
                "field": "period",
                "constraint": "IN ('weekly', 'monthly', 'yearly')",
            },
        ],
    }
