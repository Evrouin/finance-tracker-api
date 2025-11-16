"""ML monitoring and management API endpoints.

Provides endpoints for model performance monitoring, version management,
A/B testing, and online learning statistics.
"""

import logging

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.core.deps import get_current_user
from app.core.responses import create_success_response
from app.ml.model_manager import model_manager
from app.ml.online_learning import feedback_collector
from app.models.user import User

router = APIRouter()
logger = logging.getLogger(__name__)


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

        return create_success_response(
            data=versions, message=f"Retrieved {len(versions)} model versions"
        )

    except Exception as e:
        logger.error(f"Failed to list model versions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve model versions",
        )


@router.get("/models/active")
async def get_active_model(current_user: User = Depends(get_current_user)):
    """Get information about the currently active model."""
    try:
        active_model = model_manager.get_active_model()

        if not active_model:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="No active model found"
            )

        model_info = {
            "version": active_model.version,
            "metrics": active_model.metrics,
            "created_at": active_model.created_at.isoformat(),
            "model_path": str(active_model.model_path),
        }

        return create_success_response(
            data=model_info, message="Retrieved active model information"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get active model: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve active model",
        )


@router.post("/models/activate/{version}")
async def activate_model_version(
    version: str, current_user: User = Depends(get_current_user)
):
    """Activate a specific model version."""
    try:
        success = model_manager.set_active_version(version)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Model version {version} not found",
            )

        return create_success_response(
            data={"active_version": version},
            message=f"Activated model version {version}",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to activate model version {version}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to activate model version",
        )


@router.post("/ab-test/setup")
async def setup_ab_test(
    request: ABTestRequest, current_user: User = Depends(get_current_user)
):
    """Setup A/B test between two model versions."""
    try:
        model_manager.setup_ab_test(
            version_a=request.version_a,
            version_b=request.version_b,
            traffic_split=request.traffic_split,
        )

        return create_success_response(
            data={
                "version_a": request.version_a,
                "version_b": request.version_b,
                "traffic_split": request.traffic_split,
            },
            message="A/B test setup successfully",
        )

    except Exception as e:
        logger.error(f"Failed to setup A/B test: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to setup A/B test",
        )


@router.get("/ab-test/results")
async def get_ab_test_results(current_user: User = Depends(get_current_user)):
    """Get A/B test performance results."""
    try:
        results = model_manager.get_ab_test_results()

        if not results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="No active A/B test found"
            )

        return create_success_response(
            data=results, message="Retrieved A/B test results"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get A/B test results: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve A/B test results",
        )


@router.post("/feedback")
async def submit_feedback(
    request: FeedbackRequest, current_user: User = Depends(get_current_user)
):
    """Submit user feedback for model improvement."""
    try:
        feedback_collector.collect_explicit_feedback(
            description=request.description,
            predicted=request.predicted_category,
            actual=request.actual_category,
            user_id=current_user.id,
            confidence=request.confidence,
        )

        return create_success_response(
            data={"feedback_recorded": True},
            message="Feedback recorded for model improvement",
        )

    except Exception as e:
        logger.error(f"Failed to record feedback: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to record feedback",
        )


@router.get("/feedback/stats")
async def get_feedback_stats(current_user: User = Depends(get_current_user)):
    """Get feedback collection and online learning statistics."""
    try:
        stats = feedback_collector.get_feedback_stats()

        return create_success_response(
            data=stats, message="Retrieved feedback statistics"
        )

    except Exception as e:
        logger.error(f"Failed to get feedback stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve feedback statistics",
        )


@router.get("/performance/dashboard")
async def get_performance_dashboard(current_user: User = Depends(get_current_user)):
    """Get comprehensive ML performance dashboard data."""
    try:
        # Get model versions
        versions = model_manager.list_versions()

        # Get active model info
        active_model = model_manager.get_active_model()

        # Get A/B test results if available
        ab_results = model_manager.get_ab_test_results()

        # Get feedback stats
        feedback_stats = feedback_collector.get_feedback_stats()

        dashboard_data = {
            "model_versions": versions,
            "active_model": {
                "version": active_model.version if active_model else None,
                "accuracy": active_model.metrics.get("accuracy", 0)
                if active_model
                else 0,
                "created_at": active_model.created_at.isoformat()
                if active_model
                else None,
            },
            "ab_test": ab_results,
            "feedback": feedback_stats,
            "summary": {
                "total_versions": len(versions),
                "has_ab_test": ab_results is not None,
                "feedback_ready_for_update": feedback_stats.get(
                    "ready_for_update", False
                ),
            },
        }

        return create_success_response(
            data=dashboard_data, message="Retrieved ML performance dashboard"
        )

    except Exception as e:
        logger.error(f"Failed to get performance dashboard: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve performance dashboard",
        )


@router.get("/performance/metrics/{version}")
async def get_model_metrics(
    version: str, current_user: User = Depends(get_current_user)
):
    """Get detailed metrics for a specific model version."""
    try:
        if version not in model_manager.versions:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Model version {version} not found",
            )

        model_version = model_manager.versions[version]

        detailed_metrics = {
            "version": model_version.version,
            "metrics": model_version.metrics,
            "created_at": model_version.created_at.isoformat(),
            "model_size_mb": model_version.model_path.stat().st_size / (1024 * 1024)
            if model_version.model_path.exists()
            else 0,
            "is_active": version == model_manager.active_version,
        }

        return create_success_response(
            data=detailed_metrics,
            message=f"Retrieved metrics for model version {version}",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get model metrics for {version}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve model metrics",
        )
