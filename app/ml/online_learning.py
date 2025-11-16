"""Online learning system for continuous model improvement.

Enables incremental model updates based on user feedback
and new transaction data without full retraining.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.pipeline import Pipeline
from sqlalchemy.orm import Session

from app.ml.model_manager import ModelVersion, model_manager

logger = logging.getLogger(__name__)


class OnlineLearner:
    """Handles online learning and incremental model updates."""

    def __init__(self):
        """Initialize online learner."""
        self.feedback_buffer: List[Dict] = []
        self.buffer_size = 100
        self.min_feedback_for_update = 50
        self.learning_rate = 0.01

    def record_feedback(
        self,
        description: str,
        predicted_category: str,
        actual_category: str,
        user_id: int,
        confidence: float,
    ):
        """Record user feedback for model improvement.

        Args:
            description: Transaction description
            predicted_category: Model's prediction
            actual_category: User's correction/confirmation
            user_id: User who provided feedback
            confidence: Model's confidence in prediction
        """
        feedback = {
            "description": description,
            "predicted": predicted_category,
            "actual": actual_category,
            "user_id": user_id,
            "confidence": confidence,
            "timestamp": datetime.utcnow(),
            "is_correction": predicted_category != actual_category,
        }

        self.feedback_buffer.append(feedback)
        logger.info(f"Recorded feedback: {predicted_category} -> {actual_category}")

        # Trigger update if buffer is full
        if len(self.feedback_buffer) >= self.buffer_size:
            self._process_feedback_batch()

    def _process_feedback_batch(self):
        """Process accumulated feedback and update model if needed."""
        if len(self.feedback_buffer) < self.min_feedback_for_update:
            return

        corrections = [f for f in self.feedback_buffer if f["is_correction"]]
        correction_rate = len(corrections) / len(self.feedback_buffer)

        logger.info(
            f"Processing {len(self.feedback_buffer)} feedback items, "
            f"correction rate: {correction_rate:.2%}"
        )

        # Update model if correction rate is significant
        if correction_rate > 0.1:  # 10% correction threshold
            self._incremental_update()

        # Clear buffer after processing
        self.feedback_buffer.clear()

    def _incremental_update(self):
        """Perform incremental model update using SGD."""
        try:
            # Get current active model
            active_model = model_manager.get_active_model()
            if not active_model:
                logger.warning("No active model for incremental update")
                return

            # Prepare training data from feedback
            descriptions = [f["description"] for f in self.feedback_buffer]
            categories = [f["actual"] for f in self.feedback_buffer]

            # Create incremental version of current model
            incremental_model = self._create_incremental_model(active_model)

            # Partial fit with new data
            incremental_model.partial_fit(descriptions, categories)

            # Evaluate performance
            accuracy = self._evaluate_incremental_model(incremental_model)

            # Register as new version if performance is good
            if (
                accuracy > active_model.metrics.get("accuracy", 0) - 0.02
            ):  # Allow 2% tolerance
                new_version = f"{active_model.version}_inc_{datetime.now().strftime('%Y%m%d_%H%M')}"
                model_path = f"app/ml/models/categorizer_{new_version}.pkl"

                # Save incremental model
                import joblib

                joblib.dump(incremental_model, model_path)

                # Register new version
                metrics = {"accuracy": accuracy, "type": "incremental"}
                model_manager.register_model(new_version, model_path, metrics)

                logger.info(
                    f"Created incremental model version {new_version} with accuracy {accuracy:.3f}"
                )

        except Exception as e:
            logger.error(f"Incremental update failed: {e}")

    def _create_incremental_model(self, base_model: "ModelVersion") -> Pipeline:
        """Create SGD-based incremental version of existing model."""
        # Load base model to get vocabulary
        base_model.load_model()
        base_pipeline = base_model.model

        # Extract TF-IDF vocabulary
        tfidf = base_pipeline.named_steps["tfidf"]
        vocabulary = tfidf.vocabulary_

        # Create incremental pipeline
        incremental_pipeline = Pipeline(
            [
                (
                    "tfidf",
                    TfidfVectorizer(
                        vocabulary=vocabulary,
                        stop_words="english",
                        lowercase=True,
                        strip_accents="ascii",
                    ),
                ),
                (
                    "clf",
                    SGDClassifier(
                        loss="log_loss",
                        learning_rate="adaptive",
                        eta0=self.learning_rate,
                        random_state=42,
                    ),
                ),
            ]
        )

        return incremental_pipeline

    def _evaluate_incremental_model(self, model: Pipeline) -> float:
        """Evaluate incremental model performance."""
        # Use recent feedback for evaluation
        if len(self.feedback_buffer) < 10:
            return 0.0

        descriptions = [f["description"] for f in self.feedback_buffer[-20:]]
        actual_categories = [f["actual"] for f in self.feedback_buffer[-20:]]

        try:
            predictions = model.predict(descriptions)
            accuracy = sum(
                p == a for p, a in zip(predictions, actual_categories)
            ) / len(predictions)
            return accuracy
        except Exception:
            return 0.0

    def get_learning_stats(self) -> Dict:
        """Get online learning statistics.

        Returns:
            Dictionary with learning metrics
        """
        if not self.feedback_buffer:
            return {"feedback_count": 0}

        corrections = [f for f in self.feedback_buffer if f["is_correction"]]

        return {
            "feedback_count": len(self.feedback_buffer),
            "corrections": len(corrections),
            "correction_rate": len(corrections) / len(self.feedback_buffer),
            "avg_confidence": np.mean([f["confidence"] for f in self.feedback_buffer]),
            "buffer_size": self.buffer_size,
            "ready_for_update": len(self.feedback_buffer)
            >= self.min_feedback_for_update,
        }


class FeedbackCollector:
    """Collects and manages user feedback for model improvement."""

    def __init__(self):
        """Initialize feedback collector."""
        self.online_learner = OnlineLearner()

    def collect_implicit_feedback(self, db: Session, user_id: int):
        """Collect implicit feedback from user transaction edits.

        Args:
            db: Database session
            user_id: User ID to collect feedback for
        """
        # Query recent transactions where category was manually changed
        from app.models.transaction import Transaction

        recent_transactions = (
            db.query(Transaction)
            .filter(
                Transaction.user_id == user_id,
                Transaction.updated_at > Transaction.created_at,
                Transaction.updated_at > datetime.utcnow() - timedelta(days=7),
            )
            .all()
        )

        for transaction in recent_transactions:
            # Assume original category was ML prediction, current is user correction
            self.online_learner.record_feedback(
                description=transaction.description,
                predicted_category="unknown",  # Would need to store original prediction
                actual_category=transaction.category,
                user_id=user_id,
                confidence=0.5,  # Default confidence for implicit feedback
            )

    def collect_explicit_feedback(
        self,
        description: str,
        predicted: str,
        actual: str,
        user_id: int,
        confidence: float,
    ):
        """Collect explicit user feedback.

        Args:
            description: Transaction description
            predicted: Model's prediction
            actual: User's correction
            user_id: User providing feedback
            confidence: Model's confidence
        """
        self.online_learner.record_feedback(
            description=description,
            predicted_category=predicted,
            actual_category=actual,
            user_id=user_id,
            confidence=confidence,
        )

    def get_feedback_stats(self) -> Dict:
        """Get feedback collection statistics."""
        return self.online_learner.get_learning_stats()


# Global feedback collector instance
feedback_collector = FeedbackCollector()
