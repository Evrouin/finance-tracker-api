"""Machine learning transaction categorization predictor.

This module provides ML-based transaction categorization using versioned
scikit-learn models with A/B testing, confidence scoring and fallback handling.
"""

import logging
from pathlib import Path
from typing import Optional, Tuple

import joblib
import numpy as np

from app.ml.model_manager import model_manager

logger = logging.getLogger(__name__)


class MLCategorizer:
    """Machine learning categorizer for transaction descriptions.

    Uses versioned scikit-learn models with A/B testing support to predict
    transaction categories with confidence scoring and minimum threshold filtering.

    Attributes:
        min_confidence: Minimum confidence threshold for predictions
        fallback_model_path: Path to fallback model if versioning fails
    """

    def __init__(self, model_path: str = "app/ml/models/transaction_categorizer.pkl"):
        """Initialize ML categorizer with model versioning support.

        Args:
            model_path: Path to fallback model file
        """
        self.min_confidence = 0.5
        self.fallback_model_path = Path(model_path)
        self.fallback_model = None
        self._load_fallback_model()

    def _load_fallback_model(self):
        """Load fallback model for when versioning system is unavailable."""
        try:
            if self.fallback_model_path.exists():
                self.fallback_model = joblib.load(self.fallback_model_path)
                logger.info("Fallback ML model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load fallback ML model: {e}")
            self.fallback_model = None

    def is_available(self) -> bool:
        """Check if ML model is available for predictions.

        Returns:
            True if either versioned or fallback model is available
        """
        active_model = model_manager.get_active_model()
        return active_model is not None or self.fallback_model is not None

    def predict_category(
        self, description: str, user_id: Optional[int] = None
    ) -> Optional[str]:
        """Predict transaction category from description.

        Args:
            description: Transaction description text
            user_id: User ID for A/B testing (optional)

        Returns:
            Predicted category if confidence meets threshold, None otherwise
        """
        if not description.strip():
            return None

        try:
            # Get appropriate model (handles A/B testing)
            model_version = None
            if user_id:
                model_version = model_manager.get_model_for_prediction(user_id)
            else:
                model_version = model_manager.get_active_model()

            # Use versioned model if available, otherwise fallback
            if model_version:
                if not model_version.model:
                    model_version.load_model()
                model = model_version.model
            elif self.fallback_model:
                model = self.fallback_model
            else:
                logger.warning("No ML model available for prediction")
                return None

            prediction = model.predict([description])[0]
            probabilities = model.predict_proba([description])[0]
            confidence = np.max(probabilities)

            # Only return prediction if confidence is high enough
            if confidence >= self.min_confidence:
                logger.debug(
                    f"ML prediction: {prediction} (confidence: {confidence:.3f})"
                )
                return prediction
            else:
                logger.debug(
                    f"ML prediction confidence too low: {confidence:.3f} < {self.min_confidence}"
                )
                return None

        except Exception as e:
            logger.error(f"ML prediction failed for '{description}': {e}")
            return None

    def predict_with_confidence(
        self, description: str, user_id: Optional[int] = None
    ) -> Tuple[Optional[str], float]:
        """Predict category with confidence score.

        Args:
            description: Transaction description text
            user_id: User ID for A/B testing (optional)

        Returns:
            Tuple of (predicted_category, confidence_score)
            Category is None if confidence below threshold
        """
        if not description.strip():
            return None, 0.0

        try:
            # Get appropriate model (handles A/B testing)
            model_version = None
            if user_id:
                model_version = model_manager.get_model_for_prediction(user_id)
            else:
                model_version = model_manager.get_active_model()

            # Use versioned model if available, otherwise fallback
            if model_version:
                if not model_version.model:
                    model_version.load_model()
                model = model_version.model
            elif self.fallback_model:
                model = self.fallback_model
            else:
                return None, 0.0

            prediction = model.predict([description])[0]
            probabilities = model.predict_proba([description])[0]
            confidence = np.max(probabilities)

            if confidence >= self.min_confidence:
                return prediction, confidence
            else:
                return None, confidence

        except Exception as e:
            logger.error(f"ML prediction failed for '{description}': {e}")
            return None, 0.0

    def get_model_info(self) -> dict:
        """Get information about available models.

        Returns:
            Dictionary containing model metadata including versions,
            A/B testing status, and availability information
        """
        try:
            active_model = model_manager.get_active_model()
            versions = model_manager.list_versions()
            ab_test = model_manager.get_ab_test_results()

            if active_model:
                model_stats = (
                    active_model.model_path.stat()
                    if active_model.model_path.exists()
                    else None
                )

                return {
                    "available": True,
                    "active_version": active_model.version,
                    "model_path": str(active_model.model_path),
                    "accuracy": active_model.metrics.get("accuracy", 0),
                    "min_confidence": self.min_confidence,
                    "model_size_mb": (
                        round(model_stats.st_size / (1024 * 1024), 2)
                        if model_stats
                        else 0
                    ),
                    "created_at": active_model.created_at.isoformat(),
                    "total_versions": len(versions),
                    "ab_test_active": ab_test is not None,
                    "versioning_enabled": True,
                }
            elif self.fallback_model:
                model_stats = (
                    self.fallback_model_path.stat()
                    if self.fallback_model_path.exists()
                    else None
                )

                return {
                    "available": True,
                    "active_version": "fallback",
                    "model_path": str(self.fallback_model_path),
                    "min_confidence": self.min_confidence,
                    "model_size_mb": (
                        round(model_stats.st_size / (1024 * 1024), 2)
                        if model_stats
                        else 0
                    ),
                    "versioning_enabled": False,
                    "fallback_mode": True,
                }
            else:
                return {"available": False, "versioning_enabled": False}

        except Exception as e:
            logger.error(f"Failed to get model info: {e}")
            return {"available": False, "error": str(e)}


ml_categorizer = MLCategorizer()
