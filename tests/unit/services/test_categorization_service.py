from app.services.categorization_service import (
    categorize_transaction,
    get_all_categories,
    get_category_keywords,
    suggest_category,
)


class TestCategorizationService:
    """Unit tests for categorization service"""

    def test_categorize_food_transactions(self):
        """Test food category detection"""
        assert categorize_transaction("McDonald's Restaurant") == "food"
        assert categorize_transaction("GROCERY STORE PURCHASE") == "food"
        assert categorize_transaction("Starbucks Coffee") == "food"
        assert categorize_transaction("Pizza Hut Order") == "food"

    def test_categorize_transport_transactions(self):
        """Test transport category detection"""
        assert categorize_transaction("Uber ride to airport") == "transport"
        assert categorize_transaction("Shell Gas Station") == "transport"
        assert categorize_transaction("Parking meter downtown") == "transport"
        assert categorize_transaction("United Airlines flight") == "transport"

    def test_categorize_entertainment_transactions(self):
        """Test entertainment category detection"""
        assert categorize_transaction("Netflix subscription") == "entertainment"
        assert categorize_transaction("Movie theater tickets") == "entertainment"
        assert categorize_transaction("Spotify Premium") == "entertainment"
        assert categorize_transaction("Steam game purchase") == "entertainment"

    def test_categorize_utilities_transactions(self):
        """Test utilities category detection"""
        assert categorize_transaction("PG&E Electric Bill") == "utilities"
        assert categorize_transaction("Comcast Internet Service") == "utilities"
        assert categorize_transaction("Verizon Phone Bill") == "utilities"
        assert categorize_transaction("Water utility payment") == "utilities"

    def test_categorize_shopping_transactions(self):
        """Test shopping category detection"""
        assert categorize_transaction("Amazon purchase") == "shopping"
        assert categorize_transaction("Target store purchase") == "shopping"
        assert categorize_transaction("Best Buy electronics") == "shopping"
        assert categorize_transaction("Clothing store purchase") == "shopping"

    def test_categorize_income_transactions(self):
        """Test income category detection"""
        assert categorize_transaction("Salary deposit from employer") == "income"
        assert categorize_transaction("Bonus payment received") == "income"
        assert categorize_transaction("Tax refund deposit") == "income"
        assert categorize_transaction("Dividend payment") == "income"

    def test_uncategorized_transactions(self):
        """Test uncategorized fallback"""
        assert categorize_transaction("Random unknown merchant") == "uncategorized"
        assert categorize_transaction("XYZ123 UNKNOWN") == "uncategorized"
        assert categorize_transaction("") == "uncategorized"
        assert categorize_transaction(None) == "uncategorized"

    def test_case_insensitive_matching(self):
        """Test that categorization is case insensitive"""
        assert categorize_transaction("MCDONALD'S") == "food"
        assert categorize_transaction("mcdonald's") == "food"
        assert categorize_transaction("McDonald's") == "food"

    def test_get_all_categories(self):
        """Test getting all available categories"""
        categories = get_all_categories()
        expected_categories = [
            "food",
            "transport",
            "entertainment",
            "utilities",
            "shopping",
            "healthcare",
            "income",
            "bills",
        ]

        for category in expected_categories:
            assert category in categories

    def test_get_category_keywords(self):
        """Test getting keywords for specific categories"""
        food_keywords = get_category_keywords("food")
        assert "restaurant" in food_keywords
        assert "grocery" in food_keywords

        transport_keywords = get_category_keywords("transport")
        assert "uber" in transport_keywords
        assert "gas" in transport_keywords

        # Test non-existent category
        assert get_category_keywords("nonexistent") == []

    def test_suggest_category(self):
        """Test category suggestion with confidence"""
        # Should suggest with good match
        suggestion = suggest_category("McDonald's Restaurant")
        assert suggestion == "food"

        # Should return None for poor match
        suggestion = suggest_category("Random unknown text")
        assert suggestion is None
