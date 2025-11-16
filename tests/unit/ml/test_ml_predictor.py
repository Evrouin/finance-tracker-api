"""Unit tests for enhanced ML predictor with versioning."""

from unittest.mock import Mock, patch

import numpy as np
import pytest

from app.ml.predictor import MLCategorizer


class TestMLCategorizer:
    """Test enhanced MLCategorizer with versioning support."""

    @pytest.fixture
    def ml_categorizer(self):
        """Create MLCategorizer instance."""
        with patch("app.ml.predictor.model_manager"):
            return MLCategorizer()

    @patch("joblib.load")
    @patch("pathlib.Path.exists")
    def test_fallback_model_loading(self, mock_exists, mock_joblib_load):
        """Test fallback model loading."""
        mock_exists.return_value = True
        mock_model = Mock()
        mock_joblib_load.return_value = mock_model

        categorizer = MLCategorizer()

        assert categorizer.fallback_model == mock_model
        mock_joblib_load.assert_called_once()

    @patch("joblib.load")
    @patch("pathlib.Path.exists")
    def test_fallback_model_not_exists(self, mock_exists, mock_joblib_load):
        """Test fallback model when file doesn't exist."""
        mock_exists.return_value = False

        categorizer = MLCategorizer()

        assert categorizer.fallback_model is None
        mock_joblib_load.assert_not_called()

    @patch("app.ml.predictor.model_manager")
    def test_is_available_with_versioned_model(
        self, mock_model_manager, ml_categorizer
    ):
        """Test availability check with versioned model."""
        mock_model_manager.get_active_model.return_value = Mock()

        assert ml_categorizer.is_available() is True

    @patch("app.ml.predictor.model_manager")
    def test_is_available_with_fallback_only(self, mock_model_manager, ml_categorizer):
        """Test availability check with fallback model only."""
        mock_model_manager.get_active_model.return_value = None
        ml_categorizer.fallback_model = Mock()

        assert ml_categorizer.is_available() is True

    @patch("app.ml.predictor.model_manager")
    def test_is_available_no_models(self, mock_model_manager, ml_categorizer):
        """Test availability check with no models."""
        mock_model_manager.get_active_model.return_value = None
        ml_categorizer.fallback_model = None

        assert ml_categorizer.is_available() is False

    @patch("app.ml.predictor.model_manager")
    def test_predict_category_with_versioned_model(
        self, mock_model_manager, ml_categorizer
    ):
        """Test prediction using versioned model."""
        # Setup versioned model
        mock_version = Mock()
        mock_model = Mock()
        mock_model.predict.return_value = ["food"]
        mock_model.predict_proba.return_value = np.array([[0.1, 0.8, 0.1]])
        mock_version.model = mock_model

        mock_model_manager.get_model_for_prediction.return_value = mock_version

        result = ml_categorizer.predict_category("McDonald's burger", user_id=1)

        assert result == "food"
        mock_model_manager.get_model_for_prediction.assert_called_once_with(1)

    @patch("app.ml.predictor.model_manager")
    def test_predict_category_with_fallback_model(
        self, mock_model_manager, ml_categorizer
    ):
        """Test prediction using fallback model."""
        # No versioned model available
        mock_model_manager.get_model_for_prediction.return_value = None
        mock_model_manager.get_active_model.return_value = None

        # Setup fallback model
        mock_model = Mock()
        mock_model.predict.return_value = ["transport"]
        mock_model.predict_proba.return_value = np.array([[0.1, 0.1, 0.8]])
        ml_categorizer.fallback_model = mock_model

        result = ml_categorizer.predict_category("Uber ride", user_id=1)

        assert result == "transport"

    @patch("app.ml.predictor.model_manager")
    def test_predict_category_low_confidence(self, mock_model_manager, ml_categorizer):
        """Test prediction with low confidence."""
        mock_version = Mock()
        mock_model = Mock()
        mock_model.predict.return_value = ["food"]
        mock_model.predict_proba.return_value = np.array(
            [[0.6, 0.3, 0.1]]
        )  # Max confidence 0.6 > 0.5
        mock_version.model = mock_model

        mock_model_manager.get_model_for_prediction.return_value = mock_version

        result = ml_categorizer.predict_category("ambiguous description", user_id=1)

        assert result == "food"  # Should return since 0.6 > 0.5 threshold

    @patch("app.ml.predictor.model_manager")
    def test_predict_category_very_low_confidence(
        self, mock_model_manager, ml_categorizer
    ):
        """Test prediction with very low confidence."""
        mock_version = Mock()
        mock_model = Mock()
        mock_model.predict.return_value = ["food"]
        mock_model.predict_proba.return_value = np.array(
            [[0.4, 0.3, 0.3]]
        )  # Max confidence 0.4 < 0.5
        mock_version.model = mock_model

        mock_model_manager.get_model_for_prediction.return_value = mock_version

        result = ml_categorizer.predict_category("very ambiguous", user_id=1)

        assert result is None  # Should return None since 0.4 < 0.5 threshold

    @patch("app.ml.predictor.model_manager")
    def test_predict_with_confidence(self, mock_model_manager, ml_categorizer):
        """Test prediction with confidence score."""
        mock_version = Mock()
        mock_model = Mock()
        mock_model.predict.return_value = ["entertainment"]
        mock_model.predict_proba.return_value = np.array([[0.1, 0.2, 0.7]])
        mock_version.model = mock_model

        mock_model_manager.get_model_for_prediction.return_value = mock_version

        category, confidence = ml_categorizer.predict_with_confidence(
            "Netflix subscription", user_id=1
        )

        assert category == "entertainment"
        assert confidence == 0.7

    @patch("app.ml.predictor.model_manager")
    def test_predict_with_confidence_low_confidence(
        self, mock_model_manager, ml_categorizer
    ):
        """Test prediction with confidence when confidence is low."""
        mock_version = Mock()
        mock_model = Mock()
        mock_model.predict.return_value = ["food"]
        mock_model.predict_proba.return_value = np.array([[0.4, 0.3, 0.3]])
        mock_version.model = mock_model

        mock_model_manager.get_model_for_prediction.return_value = mock_version

        category, confidence = ml_categorizer.predict_with_confidence(
            "ambiguous", user_id=1
        )

        assert category is None
        assert confidence == 0.4

    def test_predict_empty_description(self, ml_categorizer):
        """Test prediction with empty description."""
        result = ml_categorizer.predict_category("", user_id=1)
        assert result is None

        category, confidence = ml_categorizer.predict_with_confidence("   ", user_id=1)
        assert category is None
        assert confidence == 0.0

    @patch("app.ml.predictor.model_manager")
    def test_predict_without_user_id(self, mock_model_manager, ml_categorizer):
        """Test prediction without user ID (no A/B testing)."""
        mock_version = Mock()
        mock_model = Mock()
        mock_model.predict.return_value = ["food"]
        mock_model.predict_proba.return_value = np.array([[0.1, 0.8, 0.1]])
        mock_version.model = mock_model

        mock_model_manager.get_active_model.return_value = mock_version

        result = ml_categorizer.predict_category("McDonald's burger")

        assert result == "food"
        mock_model_manager.get_active_model.assert_called_once()

    @patch("app.ml.predictor.model_manager")
    def test_get_model_info_with_versioning(self, mock_model_manager, ml_categorizer):
        """Test model info with versioning enabled."""
        mock_version = Mock()
        mock_version.version = "v1.0.0"
        mock_version.metrics = {"accuracy": 0.85}
        mock_version.created_at.isoformat.return_value = "2023-01-01T00:00:00"
        mock_version.model_path.exists.return_value = True
        mock_version.model_path.stat.return_value.st_size = 1024 * 1024  # 1MB

        mock_model_manager.get_active_model.return_value = mock_version
        mock_model_manager.list_versions.return_value = [{"version": "v1.0.0"}]
        mock_model_manager.get_ab_test_results.return_value = {"test": "data"}

        info = ml_categorizer.get_model_info()

        assert info["available"] is True
        assert info["active_version"] == "v1.0.0"
        assert info["accuracy"] == 0.85
        assert info["versioning_enabled"] is True
        assert info["ab_test_active"] is True
        assert info["total_versions"] == 1

    @patch("app.ml.predictor.model_manager")
    def test_get_model_info_fallback_mode(self, mock_model_manager, ml_categorizer):
        """Test model info in fallback mode."""
        mock_model_manager.get_active_model.return_value = None
        ml_categorizer.fallback_model = Mock()

        info = ml_categorizer.get_model_info()

        assert info["available"] is True
        assert info["active_version"] == "fallback"
        assert info["versioning_enabled"] is False
        assert info["fallback_mode"] is True

    @patch("app.ml.predictor.model_manager")
    def test_get_model_info_no_models(self, mock_model_manager, ml_categorizer):
        """Test model info when no models available."""
        mock_model_manager.get_active_model.return_value = None
        ml_categorizer.fallback_model = None

        info = ml_categorizer.get_model_info()

        assert info["available"] is False
        assert info["versioning_enabled"] is False

    @patch("app.ml.predictor.model_manager")
    def test_model_loading_on_demand(self, mock_model_manager, ml_categorizer):
        """Test that models are loaded on demand."""
        mock_version = Mock()
        mock_version.model = None  # Not loaded initially
        mock_model = Mock()
        mock_model.predict.return_value = ["food"]
        mock_model.predict_proba.return_value = np.array([[0.1, 0.8, 0.1]])

        def load_model_side_effect():
            mock_version.model = mock_model
            return True

        mock_version.load_model.side_effect = load_model_side_effect
        mock_model_manager.get_model_for_prediction.return_value = mock_version

        result = ml_categorizer.predict_category("test", user_id=1)

        assert result == "food"
        mock_version.load_model.assert_called_once()

    @patch("app.ml.predictor.model_manager")
    def test_prediction_error_handling(self, mock_model_manager, ml_categorizer):
        """Test error handling during prediction."""
        mock_version = Mock()
        mock_model = Mock()
        mock_model.predict.side_effect = Exception("Model error")
        mock_version.model = mock_model

        mock_model_manager.get_model_for_prediction.return_value = mock_version

        result = ml_categorizer.predict_category("test", user_id=1)

        assert result is None  # Should handle error gracefully
