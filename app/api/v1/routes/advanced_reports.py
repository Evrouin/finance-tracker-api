import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.responses import create_success_response
from app.models.user import User
from app.services.advanced_reporting import advanced_reporting

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/monthly/{year}/{month}")
async def get_monthly_report(
    year: int,
    month: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logger.info(f"Generating monthly report for user {current_user.id}: {year}-{month}")

    try:
        report_data = advanced_reporting.generate_monthly_report(
            db=db, user_id=current_user.id, year=year, month=month
        )

        return create_success_response(
            message=f"Monthly report generated for {year}-{month:02d}", data=report_data
        )

    except Exception as e:
        logger.error(f"Monthly report generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {str(e)}",
        )


@router.get("/monthly/{year}/{month}/export")
async def export_monthly_report(
    year: int,
    month: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logger.info(f"Exporting monthly report for user {current_user.id}: {year}-{month}")

    try:
        report_data = advanced_reporting.generate_monthly_report(
            db=db, user_id=current_user.id, year=year, month=month
        )

        excel_buffer = advanced_reporting.export_to_excel(
            report_data, "monthly_summary"
        )

        filename = f"monthly_report_{year}_{month:02d}.xlsx"

        return StreamingResponse(
            excel_buffer,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )

    except Exception as e:
        logger.error(f"Monthly report export failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {str(e)}",
        )


@router.get("/yearly/{year}")
async def get_yearly_report(
    year: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logger.info(f"Generating yearly report for user {current_user.id}: {year}")

    try:
        report_data = advanced_reporting.generate_yearly_report(
            db=db, user_id=current_user.id, year=year
        )

        return create_success_response(
            message=f"Yearly report generated for {year}", data=report_data
        )

    except Exception as e:
        logger.error(f"Yearly report generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {str(e)}",
        )


@router.get("/yearly/{year}/export")
async def export_yearly_report(
    year: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logger.info(f"Exporting yearly report for user {current_user.id}: {year}")

    try:
        report_data = advanced_reporting.generate_yearly_report(
            db=db, user_id=current_user.id, year=year
        )

        excel_buffer = advanced_reporting.export_to_excel(report_data, "yearly_summary")

        filename = f"yearly_report_{year}.xlsx"

        return StreamingResponse(
            excel_buffer,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )

    except Exception as e:
        logger.error(f"Yearly report export failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {str(e)}",
        )


@router.get("/budget-performance")
async def get_budget_performance_report(
    months: int = Query(6, ge=1, le=24, description="Number of months to analyze"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Generate budget performance analysis report.

    Analyzes budget vs actual spending over specified period.
    Shows overspending, remaining budget, and trends.
    """
    logger.info(
        f"Generating budget performance report for user {current_user.id}: {months} months"
    )

    try:
        report_data = advanced_reporting.generate_budget_performance_report(
            db=db, user_id=current_user.id, months=months
        )

        return create_success_response(
            message=f"Budget performance report generated for {months} months",
            data=report_data,
        )

    except Exception as e:
        logger.error(f"Budget performance report failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {str(e)}",
        )


@router.get("/budget-performance/export")
async def export_budget_performance_report(
    months: int = Query(6, ge=1, le=24, description="Number of months to analyze"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logger.info(
        f"Exporting budget performance report for user {current_user.id}: {months} months"
    )

    try:
        report_data = advanced_reporting.generate_budget_performance_report(
            db=db, user_id=current_user.id, months=months
        )

        excel_buffer = advanced_reporting.export_to_excel(
            report_data, "budget_performance"
        )

        filename = f"budget_performance_{months}months.xlsx"

        return StreamingResponse(
            excel_buffer,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )

    except Exception as e:
        logger.error(f"Budget performance export failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {str(e)}",
        )


@router.get("/complete/{year}/{month}")
async def get_complete_financial_report(
    year: int,
    month: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Generate complete financial report combining all insights.

    Includes monthly report, budget analysis, and trends.
    """
    logger.info(
        f"Generating complete report for user {current_user.id}: {year}-{month}"
    )

    try:
        monthly_data = advanced_reporting.generate_monthly_report(
            db=db, user_id=current_user.id, year=year, month=month
        )

        budget_data = advanced_reporting.generate_budget_performance_report(
            db=db, user_id=current_user.id, months=3
        )

        complete_report = {
            "monthly_summary": monthly_data["summary"],
            "category_breakdown": monthly_data["category_breakdown"],
            "budget_analysis": monthly_data["budget_analysis"],
            "budget_performance": budget_data["budget_performance"],
            "transactions": monthly_data["transactions"][:50],  # Limit to 50 recent
        }

        return create_success_response(
            message=f"Complete financial report generated for {year}-{month:02d}",
            data=complete_report,
        )

    except Exception as e:
        logger.error(f"Complete report generation failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {str(e)}",
        )


@router.get("/complete/{year}/{month}/export")
async def export_complete_financial_report(
    year: int,
    month: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logger.info(f"Exporting complete report for user {current_user.id}: {year}-{month}")

    try:
        monthly_data = advanced_reporting.generate_monthly_report(
            db=db, user_id=current_user.id, year=year, month=month
        )

        budget_data = advanced_reporting.generate_budget_performance_report(
            db=db, user_id=current_user.id, months=3
        )

        complete_report = {
            "Summary": monthly_data["summary"],
            "Categories": monthly_data["category_breakdown"],
            "Budget Analysis": monthly_data["budget_analysis"],
            "Budget Performance": budget_data["budget_performance"],
            "Transactions": monthly_data["transactions"],
        }

        excel_buffer = advanced_reporting.export_to_excel(
            complete_report, "complete_financial_report"
        )

        filename = f"complete_financial_report_{year}_{month:02d}.xlsx"

        return StreamingResponse(
            excel_buffer,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )

    except Exception as e:
        logger.error(f"Complete report export failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Export failed: {str(e)}",
        )
