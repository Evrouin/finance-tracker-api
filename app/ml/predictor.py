"""Machine learning transaction categorization predictor.

This module provides ML-based transaction categorization using a trained
scikit-learn model with confidence scoring and fallback handling.
"""

import logging
from pathlib import Path
from typing import Optional, Tuple

import joblib
import numpy as np

logger = logging.getLogger(__name__)


class MLCategorizer:
    """Machine learning categorizer for transaction descriptions.

    Uses a trained scikit-learn pipeline to predict transaction categories
    with confidence scoring and minimum threshold filtering.

    Attributes:
        model: Loaded scikit-learn model pipeline
        model_path: Path to the serialized model file
        min_confidence: Minimum confidence threshold for predictions
    """

    def __init__(self, model_path: str = "app/ml/models/transaction_categorizer.pkl"):
        """Initialize ML categorizer with model path.

        Args:
            model_path: Path to the trained model file
        """
        self.model = None
        self.model_path = Path(model_path)
        self.min_confidence = 0.5
        self.load_model()

    def load_model(self) -> bool:
        """Load the trained ML model from disk.

        Returns:
            True if model loaded successfully, False otherwise
        """
        try:
            if self.model_path.exists():
                self.model = joblib.load(self.model_path)
                logger.info("ML categorization model loaded successfully")
                return True
            else:
                logger.warning(f"No trained model found at {self.model_path}")
                return False
        except Exception as e:
            logger.error(f"Failed to load ML model: {e}")
            self.model = None
            return False

    def is_available(self) -> bool:
        """Check if ML model is loaded and available.

        Returns:
            True if model is available for predictions
        """
        return self.model is not None

    def predict_category(self, description: str) -> Optional[str]:
        """Predict transaction category from description.

        Args:
            description: Transaction description text

        Returns:
            Predicted category if confidence meets threshold, None otherwise
        """
        if not self.model or not description.strip():
            return None

        try:
            prediction = self.model.predict([description])[0]
            probabilities = self.model.predict_proba([description])[0]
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

    def predict_with_confidence(self, description: str) -> Tuple[Optional[str], float]:
        """Predict category with confidence score.

        Args:
            description: Transaction description text

        Returns:
            Tuple of (predicted_category, confidence_score)
            Category is None if confidence below threshold
        """
        if not self.model or not description.strip():
            return None, 0.0

        try:
            prediction = self.model.predict([description])[0]
            probabilities = self.model.predict_proba([description])[0]
            confidence = np.max(probabilities)

            if confidence >= self.min_confidence:
                return prediction, confidence
            else:
                return None, confidence

        except Exception as e:
            logger.error(f"ML prediction failed for '{description}': {e}")
            return None, 0.0

    def get_model_info(self) -> dict:
        """Get information about the loaded model.

        Returns:
            Dictionary containing model metadata including categories,
            file size, modification time, and availability status
        """
        if not self.model:
            return {"available": False}

        try:
            classes = self.model.named_steps["clf"].classes_.tolist()

            model_stats = self.model_path.stat()

            return {
                "available": True,
                "model_path": str(self.model_path),
                "categories": classes,
                "num_categories": len(classes),
                "min_confidence": self.min_confidence,
                "model_size_mb": round(model_stats.st_size / (1024 * 1024), 2),
                "last_modified": model_stats.st_mtime,
            }
        except Exception as e:
            logger.error(f"Failed to get model info: {e}")
            return {"available": True, "error": str(e)}


ml_categorizer = MLCategorizer()
