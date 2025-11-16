from decimal import Decimal
from typing import List

from pydantic import BaseModel


class MonthlySummary(BaseModel):
    year: int
    month: int
    total_income: Decimal
    total_expenses: Decimal
    net_income: Decimal
    transaction_count: int


class CategoryBreakdown(BaseModel):
    category: str
    amount: Decimal
    transaction_count: int
    percentage: float


class BudgetComparison(BaseModel):
    category: str
    budget_amount: Decimal
    actual_amount: Decimal
    remaining_amount: Decimal
    percentage_used: float
    over_budget: bool


class TopMerchant(BaseModel):
    merchant: str
    amount: Decimal
    transaction_count: int


class DailySpending(BaseModel):
    date: str
    amount: Decimal


class SpendingTrends(BaseModel):
    trends: List[MonthlySummary]


class InsightsResponse(BaseModel):
    monthly_summary: MonthlySummary
    category_breakdown: List[CategoryBreakdown]
    budget_comparison: List[BudgetComparison]
    top_merchants: List[TopMerchant]
    daily_pattern: List[DailySpending]


class DashboardResponse(BaseModel):
    """Response model for dashboard insights."""

    success: bool
    message: str
    data: dict
    timestamp: str
