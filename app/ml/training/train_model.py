#!/usr/bin/env python3
"""Machine learning model training for transaction categorization.

This module trains a scikit-learn pipeline using TF-IDF vectorization and
logistic regression to automatically categorize transaction descriptions
based on existing labeled data from the database.
"""

import logging
from pathlib import Path
from typing import Tuple

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from app.core.database import get_db

logger = logging.getLogger(__name__)


class TransactionCategorizerTrainer:
    """Trainer for transaction categorization ML model.

    Builds and trains a scikit-learn pipeline using existing transaction
    data to create a model for automatic transaction categorization.

    Attributes:
        model_path: Path where trained model will be saved
        min_samples: Minimum number of samples required for training
        test_size: Fraction of data used for testing
        random_state: Random seed for reproducible results
    """

    def __init__(self, model_path: str = "app/ml/models/transaction_categorizer.pkl"):
        """Initialize trainer with model configuration.

        Args:
            model_path: Path to save the trained model file
        """
        self.model_path = Path(model_path)
        self.min_samples = 50
        self.test_size = 0.2
        self.random_state = 42

    def prepare_training_data(self) -> pd.DataFrame:
        """Load and prepare training data from database.

        Fetches categorized transactions from the database, filtering out
        uncategorized and empty entries.

        Returns:
            DataFrame with description and category columns

        Raises:
            ValueError: If insufficient training data available
        """
        logger.info("Preparing training data from database...")

        db = next(get_db())
        try:
            query = """
            SELECT description, category
            FROM dev.transactions
            WHERE category IS NOT NULL
            AND category != 'uncategorized'
            AND description IS NOT NULL
            AND description != ''
            """

            data = pd.read_sql(query, db.bind)
            logger.info(f"Loaded {len(data)} transactions for training")

            if len(data) < self.min_samples:
                raise ValueError(
                    f"Insufficient training data: {len(data)} < {self.min_samples}"
                )

            return data

        except Exception as e:
            logger.error(f"Failed to load training data: {e}")
            raise
        finally:
            db.close()

    def create_pipeline(self) -> Pipeline:
        """Create scikit-learn pipeline for text classification.

        Builds a pipeline with TF-IDF vectorization and logistic regression
        optimized for transaction description categorization.

        Returns:
            Configured scikit-learn Pipeline
        """
        return Pipeline(
            [
                (
                    "tfidf",
                    TfidfVectorizer(
                        stop_words="english",
                        max_features=1000,
                        ngram_range=(1, 2),
                        lowercase=True,
                        strip_accents="ascii",
                    ),
                ),
                (
                    "clf",
                    LogisticRegression(
                        max_iter=200,
                        random_state=self.random_state,
                        class_weight="balanced",
                    ),
                ),
            ]
        )

    def train_model(self) -> Tuple[Pipeline, dict]:
        """Train the categorization model on prepared data.

        Loads training data, creates pipeline, performs train/test split,
        trains the model, and evaluates performance.

        Returns:
            Tuple of (trained_pipeline, performance_metrics)
        """
        logger.info("Starting model training...")

        data = self.prepare_training_data()

        pipeline = self.create_pipeline()

        X_train, X_test, y_train, y_test = train_test_split(
            data["description"],
            data["category"],
            test_size=self.test_size,
            random_state=self.random_state,
            stratify=data["category"],
        )

        logger.info(
            f"Training on {len(X_train)} samples, testing on {len(X_test)} samples"
        )

        pipeline.fit(X_train, y_train)

        y_pred = pipeline.predict(X_test)
        report = classification_report(y_test, y_pred, output_dict=True)

        # Log results
        logger.info("Model training completed")
        logger.info(f"Accuracy: {report['accuracy']:.3f}")
        logger.info(f"Macro F1: {report['macro avg']['f1-score']:.3f}")

        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))

        return pipeline, report

    def save_model(self, pipeline: Pipeline, metrics: dict) -> None:
        """Save trained model and metrics to disk.

        Args:
            pipeline: Trained scikit-learn pipeline
            metrics: Performance metrics dictionary
        """
        self.model_path.parent.mkdir(parents=True, exist_ok=True)

        joblib.dump(pipeline, self.model_path)
        logger.info(f"Model saved to {self.model_path}")

        metrics_path = self.model_path.with_suffix(".metrics.json")
        import json

        with open(metrics_path, "w") as f:
            json.dump(metrics, f, indent=2)
        logger.info(f"Metrics saved to {metrics_path}")

    def run_training(self) -> None:
        """Execute complete training pipeline.

        Runs the full training process including data preparation,
        model training, evaluation, and saving results.

        Raises:
            Exception: If training process fails at any step
        """
        try:
            pipeline, metrics = self.train_model()
            self.save_model(pipeline, metrics)

            print("\n✅ Training completed successfully!")
            print(f"Model saved to: {self.model_path}")
            print(f"Accuracy: {metrics['accuracy']:.3f}")

        except Exception as e:
            logger.error(f"Training failed: {e}")
            print(f"❌ Training failed: {e}")
            raise


def main():
    """Main entry point for model training script."""
    logging.basicConfig(level=logging.INFO)

    trainer = TransactionCategorizerTrainer()
    trainer.run_training()


if __name__ == "__main__":
    main()
