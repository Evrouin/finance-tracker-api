"""Unit tests for ML model manager."""

import json
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, mock_open, patch

import pytest

from app.ml.model_manager import ModelManager, ModelVersion


class TestModelVersion:
    """Test ModelVersion class functionality."""

    def test_model_version_creation(self):
        """Test ModelVersion initialization."""
        version = ModelVersion(
            version="v1.0.0",
            model_path="test/path/model.pkl",
            metrics={"accuracy": 0.85},
            created_at=datetime.now(),
        )

        assert version.version == "v1.0.0"
        assert str(version.model_path) == "test/path/model.pkl"
        assert version.metrics["accuracy"] == 0.85
        assert version.model is None

    @patch("joblib.load")
    def test_load_model_success(self, mock_joblib_load):
        """Test successful model loading."""
        mock_model = Mock()
        mock_joblib_load.return_value = mock_model

        version = ModelVersion(
            version="v1.0.0",
            model_path="test/path/model.pkl",
            metrics={"accuracy": 0.85},
            created_at=datetime.now(),
        )

        with patch("pathlib.Path.exists", return_value=True):
            result = version.load_model()

        assert result is True
        assert version.model == mock_model
        mock_joblib_load.assert_called_once()

    def test_load_model_file_not_exists(self):
        """Test model loading when file doesn't exist."""
        version = ModelVersion(
            version="v1.0.0",
            model_path="nonexistent/model.pkl",
            metrics={"accuracy": 0.85},
            created_at=datetime.now(),
        )

        with patch("pathlib.Path.exists", return_value=False):
            result = version.load_model()

        assert result is False
        assert version.model is None

    def test_predict_methods(self):
        """Test prediction methods."""
        mock_model = Mock()
        mock_model.predict.return_value = ["food"]
        mock_model.predict_proba.return_value = [[0.1, 0.8, 0.1]]

        version = ModelVersion(
            version="v1.0.0",
            model_path="test/path/model.pkl",
            metrics={"accuracy": 0.85},
            created_at=datetime.now(),
        )
        version.model = mock_model

        # Test predict
        result = version.predict(["test description"])
        assert result == ["food"]

        # Test predict_proba
        proba_result = version.predict_proba(["test description"])
        assert proba_result == [[0.1, 0.8, 0.1]]


class TestModelManager:
    """Test ModelManager class functionality."""

    @pytest.fixture
    def temp_models_dir(self, tmp_path):
        """Create temporary models directory."""
        models_dir = tmp_path / "models"
        models_dir.mkdir()
        return str(models_dir)

    @pytest.fixture
    def model_manager(self, temp_models_dir):
        """Create ModelManager instance with temp directory."""
        return ModelManager(temp_models_dir)

    def test_model_manager_initialization(self, model_manager):
        """Test ModelManager initialization."""
        assert len(model_manager.versions) == 0
        assert model_manager.active_version is None
        assert model_manager.ab_test_config is None

    def test_register_model_success(self, model_manager):
        """Test successful model registration."""
        metrics = {"accuracy": 0.85, "f1_score": 0.82}

        with patch("joblib.dump"), patch.object(Path, "exists", return_value=True):
            result = model_manager.register_model("v1.0.0", "test/model.pkl", metrics)

        assert result is True
        assert "v1.0.0" in model_manager.versions
        assert model_manager.active_version == "v1.0.0"
        assert model_manager.versions["v1.0.0"].metrics == metrics

    def test_register_better_model(self, model_manager):
        """Test registering a better model becomes active."""
        # Register first model
        with patch("joblib.dump"), patch.object(Path, "exists", return_value=True):
            model_manager.register_model(
                "v1.0.0", "test/model1.pkl", {"accuracy": 0.80}
            )
            model_manager.register_model(
                "v1.1.0", "test/model2.pkl", {"accuracy": 0.85}
            )

        assert model_manager.active_version == "v1.1.0"

    def test_set_active_version(self, model_manager):
        """Test setting active version."""
        with patch("joblib.dump"), patch.object(Path, "exists", return_value=True):
            model_manager.register_model("v1.0.0", "test/model.pkl", {"accuracy": 0.80})
            model_manager.register_model("v1.1.0", "test/model.pkl", {"accuracy": 0.85})

        result = model_manager.set_active_version("v1.0.0")
        assert result is True
        assert model_manager.active_version == "v1.0.0"

        # Test invalid version
        result = model_manager.set_active_version("v2.0.0")
        assert result is False

    def test_setup_ab_test(self, model_manager):
        """Test A/B test setup."""
        with patch("joblib.dump"), patch.object(Path, "exists", return_value=True):
            model_manager.register_model(
                "v1.0.0", "test/model1.pkl", {"accuracy": 0.80}
            )
            model_manager.register_model(
                "v1.1.0", "test/model2.pkl", {"accuracy": 0.85}
            )

        model_manager.setup_ab_test("v1.0.0", "v1.1.0", 0.6)

        assert model_manager.ab_test_config is not None
        assert model_manager.ab_test_config["version_a"] == "v1.0.0"
        assert model_manager.ab_test_config["version_b"] == "v1.1.0"
        assert model_manager.ab_test_config["traffic_split"] == 0.6

    def test_get_model_for_prediction_ab_test(self, model_manager):
        """Test model selection during A/B test."""
        with patch("joblib.dump"), patch.object(Path, "exists", return_value=True):
            model_manager.register_model(
                "v1.0.0", "test/model1.pkl", {"accuracy": 0.80}
            )
            model_manager.register_model(
                "v1.1.0", "test/model2.pkl", {"accuracy": 0.85}
            )

        model_manager.setup_ab_test("v1.0.0", "v1.1.0", 0.5)

        # Test consistent assignment
        model1 = model_manager.get_model_for_prediction(1)
        model2 = model_manager.get_model_for_prediction(1)
        assert model1.version == model2.version

        # Test different users get different models (probabilistically)
        models = [model_manager.get_model_for_prediction(i).version for i in range(100)]
        assert "v1.0.0" in models and "v1.1.0" in models

    def test_record_prediction_feedback(self, model_manager):
        """Test recording prediction feedback."""
        with patch("joblib.dump"), patch.object(Path, "exists", return_value=True):
            model_manager.register_model(
                "v1.0.0", "test/model1.pkl", {"accuracy": 0.80}
            )
            model_manager.register_model(
                "v1.1.0", "test/model2.pkl", {"accuracy": 0.85}
            )

        model_manager.setup_ab_test("v1.0.0", "v1.1.0", 0.5)

        model_manager.record_prediction_feedback("v1.0.0", "food", "food")
        model_manager.record_prediction_feedback("v1.0.0", "transport", "food")

        metrics = model_manager.ab_test_config["metrics"]["version_a"]
        assert len(metrics) == 2
        assert metrics[0]["correct"] is True
        assert metrics[1]["correct"] is False

    def test_get_ab_test_results(self, model_manager):
        """Test A/B test results calculation."""
        with patch("joblib.dump"), patch.object(Path, "exists", return_value=True):
            model_manager.register_model(
                "v1.0.0", "test/model1.pkl", {"accuracy": 0.80}
            )
            model_manager.register_model(
                "v1.1.0", "test/model2.pkl", {"accuracy": 0.85}
            )

        model_manager.setup_ab_test("v1.0.0", "v1.1.0", 0.5)

        # Add some feedback
        model_manager.record_prediction_feedback("v1.0.0", "food", "food")
        model_manager.record_prediction_feedback("v1.0.0", "transport", "food")
        model_manager.record_prediction_feedback("v1.1.0", "food", "food")

        results = model_manager.get_ab_test_results()

        assert results is not None
        assert "version_a" in results
        assert "version_b" in results
        assert results["version_a"]["accuracy"] == 0.5  # 1 correct out of 2
        assert results["version_b"]["accuracy"] == 1.0  # 1 correct out of 1

    def test_list_versions(self, model_manager):
        """Test listing model versions."""
        with (
            patch("joblib.dump"),
            patch.object(Path, "exists", return_value=True),
            patch.object(Path, "stat") as mock_stat,
        ):
            mock_stat.return_value.st_size = 1024 * 1024  # 1MB

            model_manager.register_model(
                "v1.0.0", "test/model1.pkl", {"accuracy": 0.80}
            )
            model_manager.register_model(
                "v1.1.0", "test/model2.pkl", {"accuracy": 0.85}
            )

        versions = model_manager.list_versions()

        assert len(versions) == 2
        assert (
            versions[0]["version"] == "v1.1.0"
        )  # Should be sorted by creation time (newest first)
        assert versions[0]["is_active"] is True
        assert versions[1]["version"] == "v1.0.0"
        assert versions[1]["is_active"] is False

    def test_save_and_load_registry(self, model_manager, tmp_path):
        """Test registry persistence."""
        registry_data = {
            "versions": [
                {
                    "version": "v1.0.0",
                    "model_path": "test/model.pkl",
                    "metrics": {"accuracy": 0.85},
                    "created_at": "2023-01-01T00:00:00",
                }
            ],
            "active_version": "v1.0.0",
            "ab_test_config": None,
        }

        with patch("builtins.open", mock_open(read_data=json.dumps(registry_data))):
            with patch.object(Path, "exists", return_value=True):
                manager = ModelManager(str(tmp_path))

        assert len(manager.versions) == 1
        assert "v1.0.0" in manager.versions
        assert manager.active_version == "v1.0.0"
