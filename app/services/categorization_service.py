"""Transaction categorization service with keyword and ML-based classification.

This module provides automatic transaction categorization using a hybrid approach:
1. Keyword-based matching for high-confidence categorization
2. ML model fallback for complex descriptions
3. Confidence scoring and detailed categorization metadata

The service supports 8 predefined categories with 100+ keywords for accurate
financial transaction classification.
"""

from typing import List, Optional

CATEGORY_KEYWORDS = {
    "food": [
        "restaurant",
        "grocery",
        "food",
        "cafe",
        "dining",
        "pizza",
        "burger",
        "starbucks",
        "mcdonald",
        "subway",
        "kfc",
        "domino",
        "uber eats",
        "doordash",
        "grubhub",
        "supermarket",
        "walmart",
        "safeway",
        "whole foods",
    ],
    "transport": [
        "uber",
        "lyft",
        "taxi",
        "gas",
        "fuel",
        "parking",
        "metro",
        "bus",
        "train",
        "airline",
        "flight",
        "car rental",
        "hertz",
        "avis",
        "shell",
        "chevron",
        "exxon",
        "bp",
        "mobil",
    ],
    "entertainment": [
        "movie",
        "netflix",
        "spotify",
        "hulu",
        "disney",
        "amazon prime",
        "youtube",
        "game",
        "steam",
        "playstation",
        "xbox",
        "cinema",
        "theater",
        "concert",
        "gym",
        "fitness",
        "sports",
    ],
    "utilities": [
        "electric",
        "electricity",
        "water",
        "internet",
        "phone",
        "cable",
        "wifi",
        "verizon",
        "att",
        "comcast",
        "spectrum",
        "tmobile",
        "sprint",
        "pg&e",
        "utility",
        "bill",
    ],
    "shopping": [
        "amazon",
        "ebay",
        "store",
        "mall",
        "purchase",
        "buy",
        "shop",
        "retail",
        "clothing",
        "shoes",
        "electronics",
        "best buy",
        "costco",
        "home depot",
        "lowes",
        "ikea",
        "target",
    ],
    "healthcare": [
        "doctor",
        "hospital",
        "pharmacy",
        "medical",
        "dentist",
        "clinic",
        "cvs",
        "walgreens",
        "rite aid",
        "health",
        "medicine",
        "prescription",
    ],
    "income": [
        "salary",
        "payroll",
        "wage",
        "bonus",
        "refund",
        "cashback",
        "dividend",
        "interest",
        "deposit",
        "transfer in",
        "payment received",
    ],
    "bills": [
        "mortgage",
        "rent",
        "loan",
        "credit card",
        "insurance",
        "subscription",
        "membership",
        "fee",
        "charge",
        "payment",
        "autopay",
    ],
}


def categorize_transaction(description: str) -> str:
    """Categorize transaction using hybrid keyword + ML approach.

    Uses a two-step process:
    1. Keyword matching for high-confidence categorization
    2. ML model fallback for complex descriptions

    Args:
        description: Transaction description/memo text

    Returns:
        Category name or "uncategorized" if no match found

    Example:
        >>> categorize_transaction("Starbucks Coffee")
        "food"
        >>> categorize_transaction("Unknown merchant")
        "uncategorized"
    """
    if not description:
        return "uncategorized"

    description_lower = description.lower().strip()

    # Step 1: Keyword-based Categorization
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword.lower() in description_lower for keyword in keywords):
            return category

    # Step 2: ML Prediction
    try:
        from app.ml.predictor import ml_categorizer

        ml_prediction = ml_categorizer.predict_category(description)
        if ml_prediction:
            return ml_prediction
    except Exception as e:
        import logging

        logger = logging.getLogger(__name__)
        logger.warning(f"ML categorization failed: {e}")

    # Step 3: Default fallback
    return "uncategorized"


def categorize_transaction_with_details(description: str) -> dict:
    """Categorize transaction with detailed metadata and confidence scoring.

    Provides comprehensive categorization information including method used,
    confidence score, matched keywords, and ML model availability.

    Args:
        description: Transaction description/memo text

    Returns:
        Dictionary containing:
        - category: Predicted category name
        - method: Classification method ("keyword", "ml", "default")
        - confidence: Confidence score (0.0-1.0)
        - keyword_matched: Matched keyword (if keyword method)
        - ml_available: Whether ML model is available

    Example:
        >>> categorize_transaction_with_details("McDonald's #123")
        {
            "category": "food",
            "method": "keyword",
            "confidence": 1.0,
            "keyword_matched": "mcdonald",
            "ml_available": True
        }
    """
    if not description:
        return {
            "category": "uncategorized",
            "method": "default",
            "confidence": 0.0,
            "keyword_matched": None,
            "ml_available": False,
        }

    description_lower = description.lower().strip()

    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in description_lower:
                return {
                    "category": category,
                    "method": "keyword",
                    "confidence": 1.0,
                    "keyword_matched": keyword,
                    "ml_available": True,
                }

    try:
        from app.ml.predictor import ml_categorizer

        if ml_categorizer.is_available():
            ml_category, ml_confidence = ml_categorizer.predict_with_confidence(
                description
            )
            if ml_category:
                return {
                    "category": ml_category,
                    "method": "ml",
                    "confidence": ml_confidence,
                    "keyword_matched": None,
                    "ml_available": True,
                }
            else:
                return {
                    "category": "uncategorized",
                    "method": "ml_low_confidence",
                    "confidence": ml_confidence,
                    "keyword_matched": None,
                    "ml_available": True,
                }
        else:
            return {
                "category": "uncategorized",
                "method": "no_ml_model",
                "confidence": 0.0,
                "keyword_matched": None,
                "ml_available": False,
            }
    except Exception as e:
        import logging

        logger = logging.getLogger(__name__)
        logger.warning(f"ML categorization failed: {e}")

        return {
            "category": "uncategorized",
            "method": "ml_error",
            "confidence": 0.0,
            "keyword_matched": None,
            "ml_available": False,
        }


def get_category_keywords(category: str) -> List[str]:
    """Get all keywords for a specific category.

    Args:
        category: Category name to retrieve keywords for

    Returns:
        List of keywords for the category, empty list if category not found
    """
    return CATEGORY_KEYWORDS.get(category, [])


def get_all_categories() -> List[str]:
    """Get list of all available categories.

    Returns:
        List of all category names supported by the system
    """
    return list(CATEGORY_KEYWORDS.keys())


def add_category_keyword(category: str, keyword: str) -> bool:
    """Add new keyword to existing category.

    Args:
        category: Existing category name
        keyword: New keyword to add (case-insensitive)

    Returns:
        True if keyword was added, False if category doesn't exist or keyword already exists
    """
    if category in CATEGORY_KEYWORDS:
        if keyword.lower() not in [k.lower() for k in CATEGORY_KEYWORDS[category]]:
            CATEGORY_KEYWORDS[category].append(keyword)
            return True
    return False


def suggest_category(
    description: str, confidence_threshold: float = 0.1
) -> Optional[str]:
    """Suggest category with confidence-based filtering.

    Returns category only if confidence score exceeds the threshold.
    Uses keyword match count as confidence metric.

    Args:
        description: Transaction description to analyze
        confidence_threshold: Minimum confidence required (0.0-1.0)

    Returns:
        Category name if confidence exceeds threshold, None otherwise

    Example:
        >>> suggest_category("Starbucks Coffee Shop", 0.5)
        "food"
        >>> suggest_category("Unknown", 0.5)
        None
    """
    if not description:
        return None

    description_lower = description.lower().strip()
    category_scores = {}

    for category, keywords in CATEGORY_KEYWORDS.items():
        matches = sum(1 for keyword in keywords if keyword.lower() in description_lower)
        if matches > 0:
            # Simple confidence: number of matches (higher is better)
            category_scores[category] = matches

    if not category_scores:
        return None

    best_category = max(category_scores.items(), key=lambda x: x[1])[0]
    best_score = category_scores[best_category]

    confidence = min(best_score / 3.0, 1.0)  # Cap at 1.0

    return best_category if confidence >= confidence_threshold else None
