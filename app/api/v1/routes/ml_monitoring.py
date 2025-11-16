"""ML monitoring and management API endpoints.

Provides endpoints for model performance monitoring, version management,
A/B testing, and online learning statistics.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.deps import get_current_user
from app.core.log_context import LogContext
from app.core.logger import log_error, log_success, log_warning
from app.core.responses import (
    StatusCodes,
    create_error_response,
    create_success_response,
)
from app.core.status_codes import StatusCode
from app.ml.model_manager import model_manager
from app.ml.online_learning import feedback_collector
from app.models.user import User

router = APIRouter()


class FeedbackRequest(BaseModel):
    """Request model for user feedback."""

    description: str
    predicted_category: str
    actual_category: str
    confidence: float


class ABTestRequest(BaseModel):
    """Request model for A/B test setup."""

    version_a: str
    version_b: str
    traffic_split: float = 0.5


@router.get("/models/versions")
async def list_model_versions(current_user: User = Depends(get_current_user)):
    """List all available model versions with metadata."""
    try:
        versions = model_manager.list_versions()

        log_success(
            StatusCode.SUCCESS_OPERATION,
            f"Retrieved {len(versions)} model versions",
            LogContext(user_id=current_user.id, extra={"version_count": len(versions)}),
        )

        return create_success_response(
            data={"versions": versions, "count": len(versions)},
            message=f"Retrieved {len(versions)} model versions",
        )

    except Exception as e:
        log_error(
            StatusCode.ML_MODEL_VERSION_ERROR,
            f"Failed to list model versions: {str(e)}",
            LogContext(user_id=current_user.id, extra={"error": str(e)}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve model versions",
                error_code=str(StatusCode.ML_MODEL_VERSION_ERROR),
            ),
        )


@router.post("/models/{version}/activate")
async def activate_model_version(
    version: str, current_user: User = Depends(get_current_user)
):
    """Activate a specific model version."""
    try:
        success = model_manager.activate_version(version)
        if not success:
            log_warning(
                StatusCode.ML_MODEL_NOT_FOUND,
                f"Model version not found: {version}",
                LogContext(user_id=current_user.id, extra={"version": version}),
            )
            raise HTTPException(
                status_code=StatusCodes.NOT_FOUND,
                detail=create_error_response(
                    message=f"Model version '{version}' not found",
                    error_code=str(StatusCode.ML_MODEL_NOT_FOUND),
                ),
            )

        log_success(
            StatusCode.SUCCESS_OPERATION,
            f"Model version activated: {version}",
            LogContext(user_id=current_user.id, extra={"activated_version": version}),
        )

        return create_success_response(
            data={"activated_version": version},
            message=f"Model version '{version}' activated successfully",
        )

    except Exception as e:
        log_error(
            StatusCode.ML_MODEL_ACTIVATION_FAILED,
            f"Failed to activate model version {version}: {str(e)}",
            LogContext(
                user_id=current_user.id, extra={"version": version, "error": str(e)}
            ),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message=f"Failed to activate model version '{version}'",
                error_code=str(StatusCode.ML_MODEL_ACTIVATION_FAILED),
            ),
        )


@router.post("/ab-test/setup")
async def setup_ab_test(
    request: ABTestRequest, current_user: User = Depends(get_current_user)
):
    """Setup A/B test between two model versions."""
    try:
        test_id = model_manager.setup_ab_test(
            version_a=request.version_a,
            version_b=request.version_b,
            traffic_split=request.traffic_split,
        )

        if not test_id:
            log_warning(
                StatusCode.ML_AB_TEST_CREATION_FAILED,
                "A/B test setup failed - invalid versions",
                LogContext(
                    user_id=current_user.id,
                    extra={
                        "version_a": request.version_a,
                        "version_b": request.version_b,
                        "traffic_split": request.traffic_split,
                    },
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.BAD_REQUEST,
                detail=create_error_response(
                    message="Invalid model versions for A/B test",
                    error_code=str(StatusCode.ML_AB_TEST_CREATION_FAILED),
                ),
            )

        log_success(
            StatusCode.SUCCESS_CREATED,
            f"A/B test created: {test_id}",
            LogContext(
                user_id=current_user.id,
                extra={
                    "test_id": test_id,
                    "version_a": request.version_a,
                    "version_b": request.version_b,
                    "traffic_split": request.traffic_split,
                },
            ),
        )

        return create_success_response(
            data={
                "test_id": test_id,
                "version_a": request.version_a,
                "version_b": request.version_b,
                "traffic_split": request.traffic_split,
            },
            message="A/B test setup successfully",
        )

    except Exception as e:
        log_error(
            StatusCode.ML_AB_TEST_CREATION_FAILED,
            f"Failed to setup A/B test: {str(e)}",
            LogContext(user_id=current_user.id, extra={"error": str(e)}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to setup A/B test",
                error_code=str(StatusCode.ML_AB_TEST_CREATION_FAILED),
            ),
        )


@router.post("/feedback")
async def submit_feedback(
    feedback: FeedbackRequest, current_user: User = Depends(get_current_user)
):
    """Submit user feedback for model improvement."""
    try:
        feedback_collector.add_feedback(
            description=feedback.description,
            predicted_category=feedback.predicted_category,
            actual_category=feedback.actual_category,
            confidence=feedback.confidence,
            user_id=current_user.id,
        )

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "User feedback submitted successfully",
            LogContext(
                user_id=current_user.id,
                extra={
                    "predicted_category": feedback.predicted_category,
                    "actual_category": feedback.actual_category,
                    "confidence": feedback.confidence,
                },
            ),
        )

        return create_success_response(
            data={"feedback_id": f"fb_{current_user.id}_{hash(feedback.description)}"},
            message="Feedback submitted successfully",
        )

    except Exception as e:
        log_error(
            StatusCode.ML_FEEDBACK_SUBMISSION_FAILED,
            f"Failed to submit feedback: {str(e)}",
            LogContext(user_id=current_user.id, extra={"error": str(e)}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to submit feedback",
                error_code=str(StatusCode.ML_FEEDBACK_SUBMISSION_FAILED),
            ),
        )


@router.get("/metrics/performance")
async def get_performance_metrics(current_user: User = Depends(get_current_user)):
    """Get model performance metrics and statistics."""
    try:
        metrics = model_manager.get_performance_metrics()
        learning_stats = feedback_collector.get_learning_stats()

        combined_metrics = {
            "model_metrics": metrics,
            "learning_stats": learning_stats,
            "timestamp": "now",
        }

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Performance metrics retrieved",
            LogContext(user_id=current_user.id, extra={"metrics_count": len(metrics)}),
        )

        return create_success_response(
            data=combined_metrics, message="Performance metrics retrieved successfully"
        )

    except Exception as e:
        log_error(
            StatusCode.ML_METRICS_FETCH_ERROR,
            f"Failed to retrieve performance metrics: {str(e)}",
            LogContext(user_id=current_user.id, extra={"error": str(e)}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve performance metrics",
                error_code=str(StatusCode.ML_METRICS_FETCH_ERROR),
            ),
        )


@router.get("/dashboard")
async def get_ml_dashboard(current_user: User = Depends(get_current_user)):
    """Get comprehensive ML monitoring dashboard data."""
    try:
        dashboard_data = {
            "active_version": model_manager.get_active_version(),
            "available_versions": model_manager.list_versions(),
            "performance_metrics": model_manager.get_performance_metrics(),
            "ab_tests": model_manager.get_active_ab_tests(),
            "learning_stats": feedback_collector.get_learning_stats(),
            "recent_feedback": feedback_collector.get_recent_feedback(limit=10),
        }

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "ML dashboard data retrieved",
            LogContext(
                user_id=current_user.id,
                extra={
                    "active_version": dashboard_data["active_version"],
                    "version_count": len(dashboard_data["available_versions"]),
                    "ab_test_count": len(dashboard_data["ab_tests"]),
                },
            ),
        )

        return create_success_response(
            data=dashboard_data,
            message="ML monitoring dashboard retrieved successfully",
        )

    except Exception as e:
        log_error(
            StatusCode.ML_METRICS_FETCH_ERROR,
            f"Failed to retrieve ML dashboard: {str(e)}",
            LogContext(user_id=current_user.id, extra={"error": str(e)}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve ML dashboard",
                error_code=str(StatusCode.ML_METRICS_FETCH_ERROR),
            ),
        )
