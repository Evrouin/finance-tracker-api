from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.insights import (
    BudgetComparison,
    CategoryBreakdown,
    DailySpending,
    InsightsResponse,
    MonthlySummary,
    SpendingTrends,
    TopMerchant,
)
from app.services.insights_service import (
    get_budget_vs_actual,
    get_category_breakdown,
    get_daily_spending_pattern,
    get_monthly_summary,
    get_spending_trends,
    get_top_merchants,
)

router = APIRouter()


@router.get("/monthly/{year}/{month}", response_model=MonthlySummary)
def get_monthly_insights(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_monthly_summary(db, current_user.id, year, month)


@router.get("/categories/{year}/{month}", response_model=List[CategoryBreakdown])
def get_category_insights(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_category_breakdown(db, current_user.id, year, month)


@router.get("/trends", response_model=SpendingTrends)
def get_spending_trend_insights(
    months: int = Query(default=6, ge=1, le=24),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    trends = get_spending_trends(db, current_user.id, months)
    return SpendingTrends(trends=trends)


@router.get("/budget-vs-actual/{year}/{month}", response_model=List[BudgetComparison])
def get_budget_comparison(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_budget_vs_actual(db, current_user.id, year, month)


@router.get("/top-merchants/{year}/{month}", response_model=List[TopMerchant])
def get_top_merchant_insights(
    year: int,
    month: int,
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_top_merchants(db, current_user.id, year, month, limit)


@router.get("/daily-pattern/{year}/{month}", response_model=List[DailySpending])
def get_daily_spending_insights(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_daily_spending_pattern(db, current_user.id, year, month)


@router.get("/dashboard/{year}/{month}", response_model=InsightsResponse)
def get_dashboard_insights(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return InsightsResponse(
        monthly_summary=get_monthly_summary(db, current_user.id, year, month),
        category_breakdown=get_category_breakdown(db, current_user.id, year, month),
        budget_comparison=get_budget_vs_actual(db, current_user.id, year, month),
        top_merchants=get_top_merchants(db, current_user.id, year, month, 5),
        daily_pattern=get_daily_spending_pattern(db, current_user.id, year, month),
    )


@router.get("/current-month", response_model=InsightsResponse)
def get_current_month_insights(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    now = datetime.now()
    return InsightsResponse(
        monthly_summary=get_monthly_summary(db, current_user.id, now.year, now.month),
        category_breakdown=get_category_breakdown(
            db, current_user.id, now.year, now.month
        ),
        budget_comparison=get_budget_vs_actual(
            db, current_user.id, now.year, now.month
        ),
        top_merchants=get_top_merchants(db, current_user.id, now.year, now.month, 5),
        daily_pattern=get_daily_spending_pattern(
            db, current_user.id, now.year, now.month
        ),
    )
