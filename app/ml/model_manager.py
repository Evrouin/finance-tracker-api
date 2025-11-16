"""ML model versioning and management system.

Handles model versions, A/B testing, and performance monitoring
for the transaction categorization system.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import joblib
import numpy as np

logger = logging.getLogger(__name__)


class ModelVersion:
    """Represents a versioned ML model with metadata."""

    def __init__(
        self, version: str, model_path: str, metrics: Dict, created_at: datetime
    ):
        """Initialize model version.

        Args:
            version: Model version identifier (e.g., "v1.0.0")
            model_path: Path to the serialized model file
            metrics: Performance metrics dictionary
            created_at: Model creation timestamp
        """
        self.version = version
        self.model_path = Path(model_path)
        self.metrics = metrics
        self.created_at = created_at
        self.model = None

    def load_model(self):
        """Load the model from disk."""
        if self.model_path.exists():
            self.model = joblib.load(self.model_path)
            return True
        return False

    def predict(self, descriptions: List[str]) -> List[str]:
        """Make predictions using this model version."""
        if not self.model:
            self.load_model()
        return self.model.predict(descriptions)

    def predict_proba(self, descriptions: List[str]) -> np.ndarray:
        """Get prediction probabilities."""
        if not self.model:
            self.load_model()
        return self.model.predict_proba(descriptions)


class ModelManager:
    """Manages multiple model versions and A/B testing."""

    def __init__(self, models_dir: str = "app/ml/models"):
        """Initialize model manager.

        Args:
            models_dir: Directory containing model files
        """
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.versions: Dict[str, ModelVersion] = {}
        self.active_version = None
        self.ab_test_config = None
        self.load_existing_models()

    def load_existing_models(self):
        """Load all existing model versions."""
        registry_path = self.models_dir / "model_registry.json"
        if registry_path.exists():
            with open(registry_path, "r") as f:
                registry = json.load(f)

            for version_info in registry.get("versions", []):
                version = ModelVersion(
                    version=version_info["version"],
                    model_path=version_info["model_path"],
                    metrics=version_info["metrics"],
                    created_at=datetime.fromisoformat(version_info["created_at"]),
                )
                self.versions[version.version] = version

            self.active_version = registry.get("active_version")
            self.ab_test_config = registry.get("ab_test_config")

    def save_registry(self):
        """Save model registry to disk."""
        registry = {
            "versions": [
                {
                    "version": v.version,
                    "model_path": str(v.model_path),
                    "metrics": v.metrics,
                    "created_at": v.created_at.isoformat(),
                }
                for v in self.versions.values()
            ],
            "active_version": self.active_version,
            "ab_test_config": self.ab_test_config,
            "updated_at": datetime.utcnow().isoformat(),
        }

        registry_path = self.models_dir / "model_registry.json"
        with open(registry_path, "w") as f:
            json.dump(registry, f, indent=2)

    def register_model(self, version: str, model_path: str, metrics: Dict) -> bool:
        """Register a new model version.

        Args:
            version: Version identifier
            model_path: Path to model file
            metrics: Performance metrics

        Returns:
            True if registration successful
        """
        try:
            model_version = ModelVersion(
                version=version,
                model_path=model_path,
                metrics=metrics,
                created_at=datetime.utcnow(),
            )

            self.versions[version] = model_version

            # Set as active if it's the first model or has better accuracy
            if not self.active_version or self._is_better_model(version):
                self.active_version = version

            self.save_registry()
            logger.info(f"Registered model version {version}")
            return True

        except Exception as e:
            logger.error(f"Failed to register model {version}: {e}")
            return False

    def _is_better_model(self, version: str) -> bool:
        """Check if new model is better than current active."""
        if not self.active_version:
            return True

        current_accuracy = self.versions[self.active_version].metrics.get("accuracy", 0)
        new_accuracy = self.versions[version].metrics.get("accuracy", 0)

        return new_accuracy > current_accuracy

    def get_active_model(self) -> Optional[ModelVersion]:
        """Get the currently active model version."""
        if self.active_version and self.active_version in self.versions:
            return self.versions[self.active_version]
        return None

    def set_active_version(self, version: str) -> bool:
        """Set a specific version as active.

        Args:
            version: Version to activate

        Returns:
            True if successful
        """
        if version in self.versions:
            self.active_version = version
            self.save_registry()
            logger.info(f"Set active model version to {version}")
            return True
        return False

    def setup_ab_test(self, version_a: str, version_b: str, traffic_split: float = 0.5):
        """Setup A/B test between two model versions.

        Args:
            version_a: First model version
            version_b: Second model version
            traffic_split: Fraction of traffic for version_a (0.0-1.0)
        """
        if version_a in self.versions and version_b in self.versions:
            self.ab_test_config = {
                "version_a": version_a,
                "version_b": version_b,
                "traffic_split": traffic_split,
                "started_at": datetime.utcnow().isoformat(),
                "metrics": {"version_a": [], "version_b": []},
            }
            self.save_registry()
            logger.info(f"Started A/B test: {version_a} vs {version_b}")

    def get_model_for_prediction(self, user_id: int) -> ModelVersion:
        """Get model version for prediction (handles A/B testing).

        Args:
            user_id: User ID for consistent A/B assignment

        Returns:
            Model version to use for prediction
        """
        if self.ab_test_config:
            # Use user_id hash for consistent assignment
            hash_value = hash(str(user_id)) % 100 / 100.0

            if hash_value < self.ab_test_config["traffic_split"]:
                version = self.ab_test_config["version_a"]
            else:
                version = self.ab_test_config["version_b"]

            return self.versions[version]

        return self.get_active_model()

    def record_prediction_feedback(self, version: str, predicted: str, actual: str):
        """Record prediction feedback for model evaluation.

        Args:
            version: Model version used
            predicted: Predicted category
            actual: Actual category
        """
        if self.ab_test_config and version in [
            self.ab_test_config["version_a"],
            self.ab_test_config["version_b"],
        ]:
            # Record A/B test metrics
            version_key = (
                "version_a"
                if version == self.ab_test_config["version_a"]
                else "version_b"
            )
            self.ab_test_config["metrics"][version_key].append(
                {
                    "predicted": predicted,
                    "actual": actual,
                    "correct": predicted == actual,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            )
            self.save_registry()

    def get_ab_test_results(self) -> Optional[Dict]:
        """Get A/B test performance comparison.

        Returns:
            Dictionary with A/B test results or None
        """
        if not self.ab_test_config:
            return None

        results = {}
        for version_key in ["version_a", "version_b"]:
            metrics = self.ab_test_config["metrics"][version_key]
            if metrics:
                correct = sum(1 for m in metrics if m["correct"])
                total = len(metrics)
                accuracy = correct / total if total > 0 else 0

                results[version_key] = {
                    "version": self.ab_test_config[version_key],
                    "predictions": total,
                    "accuracy": accuracy,
                    "correct": correct,
                }

        return results

    def list_versions(self) -> List[Dict]:
        """List all model versions with metadata.

        Returns:
            List of version information dictionaries
        """
        return [
            {
                "version": v.version,
                "accuracy": v.metrics.get("accuracy", 0),
                "created_at": v.created_at.isoformat(),
                "is_active": v.version == self.active_version,
                "model_size_mb": (
                    v.model_path.stat().st_size / (1024 * 1024)
                    if v.model_path.exists()
                    else 0
                ),
            }
            for v in sorted(
                self.versions.values(), key=lambda x: x.created_at, reverse=True
            )
        ]


# Global model manager instance
model_manager = ModelManager()
