from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.log_context import LogContext
from app.core.logger import log_error, log_success, log_warning
from app.core.responses import (
    ResponseMessages,
    StatusCodes,
    create_error_response,
    create_success_response,
)
from app.core.status_codes import StatusCode
from app.models.user import User
from app.schemas.insights import DashboardResponse
from app.services import insights_service

router = APIRouter()


@router.get("/monthly/{year}/{month}")
async def get_monthly_summary(
    year: int,
    month: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get monthly spending summary."""
    try:
        if not (1 <= month <= 12) or year < 2000 or year > 2100:
            raise HTTPException(
                status_code=StatusCodes.UNPROCESSABLE_ENTITY,
                detail=create_error_response(
                    message="Invalid date parameters",
                    error_code=str(StatusCode.VALIDATION_ERROR),
                ),
            )

        monthly_summary = insights_service.get_monthly_summary(
            db, current_user.id, year, month
        )

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Monthly summary retrieved",
            LogContext(user_id=current_user.id, extra={"month": month, "year": year}),
        )

        return create_success_response(
            message="Monthly summary retrieved successfully", data=monthly_summary
        )

    except Exception as e:
        log_error(
            StatusCode.INSIGHTS_GENERATION_FAILED,
            f"Failed to get monthly summary: {str(e)}",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve monthly summary",
                error_code=str(StatusCode.INSIGHTS_GENERATION_FAILED),
            ),
        )


@router.get("/categories/{year}/{month}")
async def get_category_breakdown(
    year: int,
    month: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get category breakdown for a specific month."""
    try:
        if not (1 <= month <= 12) or year < 2000 or year > 2100:
            raise HTTPException(
                status_code=StatusCodes.UNPROCESSABLE_ENTITY,
                detail=create_error_response(
                    message="Invalid date parameters",
                    error_code=str(StatusCode.VALIDATION_ERROR),
                ),
            )

        category_breakdown = insights_service.get_category_breakdown(
            db, current_user.id, year, month
        )

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Category breakdown retrieved",
            LogContext(user_id=current_user.id, extra={"month": month, "year": year}),
        )

        return create_success_response(
            message="Category breakdown retrieved successfully",
            data={"categories": category_breakdown, "period": f"{year}-{month:02d}"},
        )

    except Exception as e:
        log_error(
            StatusCode.INSIGHTS_GENERATION_FAILED,
            f"Failed to get category breakdown: {str(e)}",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve category breakdown",
                error_code=str(StatusCode.INSIGHTS_GENERATION_FAILED),
            ),
        )


@router.get("/trends")
async def get_spending_trends(
    months: int = Query(6, ge=1, le=24, description="Number of months to analyze"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get spending trends over specified months."""
    try:
        trends = insights_service.get_spending_trends(db, current_user.id, months)

        log_success(
            StatusCode.SUCCESS_OPERATION,
            f"Spending trends retrieved for {months} months",
            LogContext(user_id=current_user.id, extra={"months": months}),
        )

        return create_success_response(
            message=f"Spending trends for {months} months retrieved successfully",
            data={"trends": trends, "period_months": months},
        )

    except Exception as e:
        log_error(
            StatusCode.INSIGHTS_GENERATION_FAILED,
            f"Failed to get spending trends: {str(e)}",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve spending trends",
                error_code=str(StatusCode.INSIGHTS_GENERATION_FAILED),
            ),
        )


@router.get("/budget-vs-actual/{year}/{month}")
async def get_budget_vs_actual(
    year: int,
    month: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get budget vs actual spending comparison."""
    try:
        if not (1 <= month <= 12) or year < 2000 or year > 2100:
            raise HTTPException(
                status_code=StatusCodes.UNPROCESSABLE_ENTITY,
                detail=create_error_response(
                    message="Invalid date parameters",
                    error_code=str(StatusCode.VALIDATION_ERROR),
                ),
            )

        try:
            budget_comparison = insights_service.get_budget_vs_actual(
                db, current_user.id, year, month
            )
        except Exception:
            budget_comparison = []

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Budget vs actual comparison retrieved",
            LogContext(
                user_id=current_user.id,
                extra={
                    "month": month,
                    "year": year,
                    "budget_count": len(budget_comparison),
                },
            ),
        )

        return create_success_response(
            message="Budget vs actual comparison retrieved successfully",
            data={
                "comparison": budget_comparison,
                "period": f"{year}-{month:02d}",
                "has_budgets": len(budget_comparison) > 0,
            },
        )

    except Exception as e:
        log_error(
            StatusCode.INSIGHTS_GENERATION_FAILED,
            f"Failed to get budget comparison: {str(e)}",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve budget comparison",
                error_code=str(StatusCode.INSIGHTS_GENERATION_FAILED),
            ),
        )


@router.get("/top-merchants/{year}/{month}")
async def get_top_merchants(
    year: int,
    month: int,
    limit: int = Query(
        10, ge=1, le=50, description="Number of top merchants to return"
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get top merchants by spending for a specific month."""
    try:
        if not (1 <= month <= 12) or year < 2000 or year > 2100:
            raise HTTPException(
                status_code=StatusCodes.UNPROCESSABLE_ENTITY,
                detail=create_error_response(
                    message="Invalid date parameters",
                    error_code=str(StatusCode.VALIDATION_ERROR),
                ),
            )

        top_merchants = insights_service.get_top_merchants(
            db, current_user.id, year, month, limit
        )

        log_success(
            StatusCode.SUCCESS_OPERATION,
            f"Top {limit} merchants retrieved",
            LogContext(
                user_id=current_user.id,
                extra={"month": month, "year": year, "limit": limit},
            ),
        )

        return create_success_response(
            message=f"Top {limit} merchants retrieved successfully",
            data={
                "merchants": top_merchants,
                "period": f"{year}-{month:02d}",
                "limit": limit,
            },
        )

    except Exception as e:
        log_error(
            StatusCode.INSIGHTS_GENERATION_FAILED,
            f"Failed to get top merchants: {str(e)}",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve top merchants",
                error_code=str(StatusCode.INSIGHTS_GENERATION_FAILED),
            ),
        )


@router.get("/daily-pattern/{year}/{month}")
async def get_daily_pattern(
    year: int,
    month: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get daily spending pattern for a specific month."""
    try:
        if not (1 <= month <= 12) or year < 2000 or year > 2100:
            raise HTTPException(
                status_code=StatusCodes.UNPROCESSABLE_ENTITY,
                detail=create_error_response(
                    message="Invalid date parameters",
                    error_code=str(StatusCode.VALIDATION_ERROR),
                ),
            )

        daily_pattern = insights_service.get_daily_spending_pattern(
            db, current_user.id, year, month
        )

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Daily spending pattern retrieved",
            LogContext(user_id=current_user.id, extra={"month": month, "year": year}),
        )

        return create_success_response(
            message="Daily spending pattern retrieved successfully",
            data={"daily_pattern": daily_pattern, "period": f"{year}-{month:02d}"},
        )

    except Exception as e:
        log_error(
            StatusCode.INSIGHTS_GENERATION_FAILED,
            f"Failed to get daily pattern: {str(e)}",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve daily spending pattern",
                error_code=str(StatusCode.INSIGHTS_GENERATION_FAILED),
            ),
        )


@router.get("/current-month")
async def get_current_month_insights(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Get insights for the current month."""
    try:
        now = datetime.now()
        year, month = now.year, now.month

        monthly_summary = insights_service.get_monthly_summary(
            db, current_user.id, year, month
        )
        category_breakdown = insights_service.get_category_breakdown(
            db, current_user.id, year, month
        )

        current_insights = {
            "monthly_summary": monthly_summary,
            "category_breakdown": category_breakdown,
            "period": f"{year}-{month:02d}",
            "is_current_month": True,
        }

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Current month insights retrieved",
            LogContext(user_id=current_user.id, extra={"month": month, "year": year}),
        )

        return create_success_response(
            message="Current month insights retrieved successfully",
            data=current_insights,
        )

    except Exception as e:
        log_error(
            StatusCode.INSIGHTS_GENERATION_FAILED,
            f"Failed to get current month insights: {str(e)}",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve current month insights",
                error_code=str(StatusCode.INSIGHTS_GENERATION_FAILED),
            ),
        )


@router.get("/dashboard/{year}/{month}", response_model=DashboardResponse)
async def get_dashboard_insights(
    year: int,
    month: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get comprehensive financial insights for a specific month."""
    try:
        if not (1 <= month <= 12):
            log_warning(
                StatusCode.VALIDATION_ERROR,
                "Invalid month parameter",
                LogContext(
                    user_id=current_user.id, extra={"month": month, "year": year}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.UNPROCESSABLE_ENTITY,
                detail=create_error_response(
                    message=ResponseMessages.INSIGHTS_ERROR_INVALID_PERIOD,
                    error_code=str(StatusCode.VALIDATION_ERROR),
                    details={"valid_months": "1-12"},
                ),
            )

        if year < 2000 or year > 2100:
            log_warning(
                StatusCode.VALIDATION_ERROR,
                "Invalid year parameter",
                LogContext(
                    user_id=current_user.id, extra={"month": month, "year": year}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.UNPROCESSABLE_ENTITY,
                detail=create_error_response(
                    message=ResponseMessages.INSIGHTS_ERROR_INVALID_PERIOD,
                    error_code=str(StatusCode.VALIDATION_ERROR),
                    details={"valid_years": "2000-2100"},
                ),
            )

        monthly_summary = insights_service.get_monthly_summary(
            db, current_user.id, year, month
        )
        category_breakdown = insights_service.get_category_breakdown(
            db, current_user.id, year, month
        )

        try:
            budget_comparison = insights_service.get_budget_vs_actual(
                db, current_user.id, year, month
            )
        except Exception:
            budget_comparison = []

        dashboard_data = {
            "monthly_summary": monthly_summary,
            "category_breakdown": category_breakdown,
            "budget_comparison": budget_comparison,
            "period": f"{year}-{month:02d}",
            "has_budgets": len(budget_comparison) > 0,
        }

        if not monthly_summary.get("transaction_count", 0):
            log_warning(
                StatusCode.INSIGHTS_NO_DATA,
                "No transaction data available for insights",
                LogContext(
                    user_id=current_user.id, extra={"month": month, "year": year}
                ),
            )

            return create_success_response(
                message=ResponseMessages.INSIGHTS_ERROR_NO_DATA,
                data=dashboard_data,
                meta={"has_data": False},
            )

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Dashboard insights generated successfully",
            LogContext(
                user_id=current_user.id,
                extra={
                    "month": month,
                    "year": year,
                    "transaction_count": monthly_summary.get("transaction_count", 0),
                    "total_income": float(monthly_summary.get("total_income", 0)),
                    "total_expenses": float(monthly_summary.get("total_expenses", 0)),
                },
            ),
        )

        return create_success_response(
            message=ResponseMessages.INSIGHTS_SUCCESS_RETRIEVED,
            data=dashboard_data,
            meta={"period": f"{year}-{month:02d}", "has_data": True},
        )

    except ValueError as e:
        log_warning(
            StatusCode.VALIDATION_ERROR,
            f"Invalid parameters for insights: {str(e)}",
            LogContext(
                user_id=current_user.id,
                extra={"month": month, "year": year, "error": str(e)},
            ),
        )
        raise HTTPException(
            status_code=StatusCodes.UNPROCESSABLE_ENTITY,
            detail=create_error_response(
                message=str(e), error_code=str(StatusCode.VALIDATION_ERROR)
            ),
        )
    except Exception as e:
        log_error(
            StatusCode.INSIGHTS_GENERATION_FAILED,
            f"Failed to generate insights: {str(e)}",
            LogContext(
                user_id=current_user.id,
                extra={"month": month, "year": year, "error": str(e)},
            ),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to generate financial insights",
                error_code=str(StatusCode.INSIGHTS_GENERATION_FAILED),
            ),
        )
