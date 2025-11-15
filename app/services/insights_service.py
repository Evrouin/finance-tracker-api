"""Financial insights and analytics service with caching optimization.

This module provides comprehensive financial analysis functions including
monthly summaries, spending trends, budget comparisons, and merchant analytics.
All functions are optimized with Redis caching for improved performance.
"""

from datetime import datetime, timedelta
from decimal import Decimal
from typing import Dict, List

from sqlalchemy import and_, extract, func
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.decorators import cached_response
from app.models.budget import Budget
from app.models.transaction import Transaction


@cached_response("monthly_summary", settings.CACHE_TTL_INSIGHTS)
def get_monthly_summary(db: Session, user_id: int, year: int, month: int) -> Dict:
    """Generate comprehensive monthly financial summary.

    Calculates total income, expenses, net income, and transaction count
    for a specific month. Results are cached for improved performance.

    Args:
        db: Database session
        user_id: User identifier for data isolation
        year: Target year (e.g., 2024)
        month: Target month (1-12)

    Returns:
        Dictionary containing:
        - year: Requested year
        - month: Requested month
        - total_income: Sum of positive transactions
        - total_expenses: Sum of negative transactions (absolute value)
        - net_income: Income minus expenses
        - transaction_count: Total number of transactions

    Cache:
        TTL configured via CACHE_TTL_INSIGHTS setting
        Key pattern: "monthly_summary:{user_id}:{hash}"
    """
    transactions = (
        db.query(Transaction)
        .filter(
            and_(
                Transaction.user_id == user_id,
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
        )
        .all()
    )

    total_income = sum(tx.amount for tx in transactions if tx.amount > 0)
    total_expenses = abs(sum(tx.amount for tx in transactions if tx.amount < 0))
    net_income = total_income - total_expenses
    transaction_count = len(transactions)

    return {
        "year": year,
        "month": month,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_income": net_income,
        "transaction_count": transaction_count,
    }


def get_category_breakdown(
    db: Session, user_id: int, year: int, month: int
) -> List[Dict]:
    """Analyze spending breakdown by category for a specific month.

    Groups expense transactions by category and calculates spending amounts,
    transaction counts, and percentage distribution.

    Args:
        db: Database session
        user_id: User identifier for data isolation
        year: Target year
        month: Target month

    Returns:
        List of dictionaries sorted by spending amount (highest first):
        - category: Category name
        - amount: Total spending amount (positive value)
        - transaction_count: Number of transactions in category
        - percentage: Percentage of total monthly expenses

    Note:
        Only includes expense transactions (negative amounts)
        Percentages are rounded to 2 decimal places
    """
    category_spending = (
        db.query(
            Transaction.category,
            func.sum(Transaction.amount).label("total_amount"),
            func.count(Transaction.id).label("transaction_count"),
        )
        .filter(
            and_(
                Transaction.user_id == user_id,
                Transaction.amount < 0,  # Only expenses
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
        )
        .group_by(Transaction.category)
        .all()
    )

    total_expenses = sum(abs(row.total_amount) for row in category_spending)

    breakdown = []
    for row in category_spending:
        amount = abs(row.total_amount)
        percentage = (amount / total_expenses * 100) if total_expenses > 0 else 0

        breakdown.append(
            {
                "category": row.category,
                "amount": amount,
                "transaction_count": row.transaction_count,
                "percentage": round(percentage, 2),
            }
        )

    return sorted(breakdown, key=lambda x: x["amount"], reverse=True)


def get_spending_trends(db: Session, user_id: int, months: int = 6) -> List[Dict]:
    """Generate spending trends over multiple months.

    Retrieves monthly summaries for the specified number of past months
    to show spending patterns and trends over time.

    Args:
        db: Database session
        user_id: User identifier for data isolation
        months: Number of months to include (default: 6)

    Returns:
        List of monthly summaries in chronological order (oldest first)
        Each entry contains the same structure as get_monthly_summary()

    Performance:
        Leverages cached monthly summaries for efficiency
        Each month's data is cached independently
    """
    trends = []
    current_date = datetime.now()

    for i in range(months):
        target_date = current_date - timedelta(days=30 * i)
        year = target_date.year
        month = target_date.month

        summary = get_monthly_summary(db, user_id, year, month)
        trends.append(summary)

    # Reverse to get chronological order (oldest first)
    return list(reversed(trends))


def get_budget_vs_actual(
    db: Session, user_id: int, year: int, month: int
) -> List[Dict]:
    """Compare actual spending against budget limits by category.

    Analyzes budget performance by comparing actual monthly spending
    with user-defined budget limits for each category.

    Args:
        db: Database session
        user_id: User identifier for data isolation
        year: Target year
        month: Target month

    Returns:
        List of budget comparison dictionaries:
        - category: Budget category name
        - budget_amount: Allocated budget limit
        - actual_amount: Actual spending amount
        - remaining_amount: Budget remaining (can be negative)
        - percentage_used: Percentage of budget consumed
        - over_budget: Boolean flag for budget overruns

    Note:
        Only includes active monthly budgets
        Percentage calculations handle zero budget amounts safely
    """
    budgets = (
        db.query(Budget)
        .filter(
            and_(
                Budget.user_id == user_id,
                Budget.is_active.is_(True),
                Budget.period == "monthly",  # Only monthly budgets for now
            )
        )
        .all()
    )

    actual_spending = (
        db.query(
            Transaction.category,
            func.sum(Transaction.amount).label("total_amount"),
        )
        .filter(
            and_(
                Transaction.user_id == user_id,
                Transaction.amount < 0,  # Only expenses
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
        )
        .group_by(Transaction.category)
        .all()
    )

    spending_lookup = {row.category: abs(row.total_amount) for row in actual_spending}

    comparison = []
    for budget in budgets:
        actual = spending_lookup.get(budget.category, Decimal("0"))
        remaining = budget.amount - actual
        percentage_used = (actual / budget.amount * 100) if budget.amount > 0 else 0

        comparison.append(
            {
                "category": budget.category,
                "budget_amount": budget.amount,
                "actual_amount": actual,
                "remaining_amount": remaining,
                "percentage_used": round(percentage_used, 2),
                "over_budget": actual > budget.amount,
            }
        )

    return comparison


def get_top_merchants(
    db: Session, user_id: int, year: int, month: int, limit: int = 10
) -> List[Dict]:
    """Identify top merchants by spending amount for a specific month.

    Analyzes expense transactions to find merchants with highest spending,
    useful for identifying major expense sources and spending patterns.

    Args:
        db: Database session
        user_id: User identifier for data isolation
        year: Target year
        month: Target month
        limit: Maximum number of merchants to return (default: 10)

    Returns:
        List of merchant spending data sorted by amount (highest first):
        - merchant: Merchant name (transaction description)
        - amount: Total spending amount (positive value)
        - transaction_count: Number of transactions with merchant

    Note:
        Only includes expense transactions (negative amounts)
        Groups by exact transaction description
    """
    merchant_spending = (
        db.query(
            Transaction.description,
            func.sum(Transaction.amount).label("total_amount"),
            func.count(Transaction.id).label("transaction_count"),
        )
        .filter(
            and_(
                Transaction.user_id == user_id,
                Transaction.amount < 0,  # Only expenses
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
        )
        .group_by(Transaction.description)
        .order_by(
            func.sum(Transaction.amount).asc()  # Most negative (highest spending) first
        )
        .limit(limit)
        .all()
    )

    return [
        {
            "merchant": row.description,
            "amount": abs(row.total_amount),
            "transaction_count": row.transaction_count,
        }
        for row in merchant_spending
    ]


def get_daily_spending_pattern(
    db: Session, user_id: int, year: int, month: int
) -> List[Dict]:
    """Analyze daily spending patterns within a specific month.

    Aggregates expense transactions by date to show daily spending
    patterns and identify high-spending days.

    Args:
        db: Database session
        user_id: User identifier for data isolation
        year: Target year
        month: Target month

    Returns:
        List of daily spending data sorted by date:
        - date: Date in ISO format (YYYY-MM-DD)
        - amount: Total spending amount for the day (positive value)

    Note:
        Only includes expense transactions (negative amounts)
        Days with no expenses are not included in results
    """
    daily_spending = (
        db.query(
            func.date(Transaction.date).label("date"),
            func.sum(Transaction.amount).label("total_amount"),
        )
        .filter(
            and_(
                Transaction.user_id == user_id,
                Transaction.amount < 0,  # Only expenses
                extract("year", Transaction.date) == year,
                extract("month", Transaction.date) == month,
            )
        )
        .group_by(func.date(Transaction.date))
        .order_by("date")
        .all()
    )

    return [
        {"date": row.date.isoformat(), "amount": abs(row.total_amount)}
        for row in daily_spending
    ]
