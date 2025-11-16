from fastapi import APIRouter

from app.api.v1.routes import (
    advanced_reports,
    auth,
    budgets,
    categorization,
    file_upload,
    insights,
    transactions,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(
    transactions.router, prefix="/transactions", tags=["transactions"]
)
api_router.include_router(budgets.router, prefix="/budgets", tags=["budgets"])
api_router.include_router(
    categorization.router, prefix="/categorization", tags=["categorization"]
)
api_router.include_router(insights.router, prefix="/insights", tags=["insights"])
api_router.include_router(advanced_reports.router, prefix="/reports", tags=["reports"])
api_router.include_router(file_upload.router, prefix="/files", tags=["file-processing"])

# NOTE: For futher development
# api_router.include_router(
#     ml_monitoring.router,
#     prefix="/ml",
#     tags=["ml-monitoring"]
# )
