from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.log_context import LogContext
from app.core.logger import log_error, log_success, log_warning
from app.core.responses import (
    ResponseMessages,
    StatusCodes,
    create_error_response,
    create_success_response,
)
from app.core.status_codes import StatusCode
from app.ml.predictor import MLCategorizer
from app.models.user import User
from app.schemas.categorization import CategorizationRequest, CategorizationResponse

router = APIRouter()


@router.get("/categories")
async def get_categories(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Get all available categories."""
    try:
        categories = [
            {"name": "income", "display_name": "Income", "type": "income"},
            {"name": "fast_food", "display_name": "Fast Food", "type": "expense"},
            {"name": "groceries", "display_name": "Groceries", "type": "expense"},
            {"name": "gas", "display_name": "Gas & Fuel", "type": "expense"},
            {"name": "coffee", "display_name": "Coffee", "type": "expense"},
            {"name": "rideshare", "display_name": "Rideshare", "type": "expense"},
            {"name": "transport", "display_name": "Transportation", "type": "expense"},
            {"name": "dining", "display_name": "Dining", "type": "expense"},
            {
                "name": "entertainment",
                "display_name": "Entertainment",
                "type": "expense",
            },
            {
                "name": "streaming",
                "display_name": "Streaming Services",
                "type": "expense",
            },
            {"name": "utilities", "display_name": "Utilities", "type": "expense"},
            {
                "name": "subscriptions",
                "display_name": "Subscriptions",
                "type": "expense",
            },
            {"name": "healthcare", "display_name": "Healthcare", "type": "expense"},
            {"name": "shopping", "display_name": "Shopping", "type": "expense"},
            {
                "name": "personal_care",
                "display_name": "Personal Care",
                "type": "expense",
            },
            {"name": "bills", "display_name": "Bills", "type": "expense"},
            {"name": "parking", "display_name": "Parking", "type": "expense"},
            {"name": "movies", "display_name": "Movies", "type": "expense"},
            {"name": "books", "display_name": "Books", "type": "expense"},
            {"name": "games", "display_name": "Games", "type": "expense"},
        ]

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Categories list retrieved",
            LogContext(
                user_id=current_user.id, extra={"category_count": len(categories)}
            ),
        )

        return create_success_response(
            message="Categories retrieved successfully",
            data={"categories": categories, "total_count": len(categories)},
        )

    except Exception as e:
        log_error(
            StatusCode.CATEGORIZATION_FAILED,
            f"Failed to get categories: {str(e)}",
            LogContext(user_id=current_user.id, extra={"error": str(e)}),
        )

        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve categories",
                error_code=str(StatusCode.CATEGORIZATION_FAILED),
            ),
        )


@router.get("/stats")
async def get_categorization_stats(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Get categorization statistics for the user."""
    try:
        from sqlalchemy import text

        result = db.execute(
            text(
                """
            SELECT
                category,
                COUNT(*) as transaction_count,
                SUM(CASE WHEN amount < 0 THEN ABS(amount) ELSE 0 END) as total_expenses,
                SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as total_income
            FROM dev.transactions
        WHERE user_id = :user_id
            GROUP BY category
            ORDER BY transaction_count DESC
        """
            ),
            {"user_id": current_user.id},
        )

        stats = []
        total_transactions = 0
        total_expenses = 0
        total_income = 0

        for row in result:
            category_stat = {
                "category": row.category,
                "transaction_count": row.transaction_count,
                "total_expenses": float(row.total_expenses or 0),
                "total_income": float(row.total_income or 0),
            }
            stats.append(category_stat)
            total_transactions += row.transaction_count
            total_expenses += float(row.total_expenses or 0)
            total_income += float(row.total_income or 0)

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Categorization stats retrieved",
            LogContext(
                user_id=current_user.id,
                extra={"total_transactions": total_transactions},
            ),
        )

        return create_success_response(
            message="Categorization statistics retrieved successfully",
            data={
                "category_stats": stats,
                "summary": {
                    "total_transactions": total_transactions,
                    "total_expenses": total_expenses,
                    "total_income": total_income,
                    "categories_used": len(stats),
                },
            },
        )

    except Exception as e:
        log_error(
            StatusCode.CATEGORIZATION_FAILED,
            f"Failed to get categorization stats: {str(e)}",
            LogContext(user_id=current_user.id, extra={"error": str(e)}),
        )

        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve categorization statistics",
                error_code=str(StatusCode.CATEGORIZATION_FAILED),
            ),
        )


@router.get("/suggest")
async def suggest_categories(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Get suggested categories with ML keywords based on user's transaction history."""
    try:
        from sqlalchemy import text

        result = db.execute(
            text(
                """
            SELECT category, COUNT(*) as count
            FROM dev.transactions
            WHERE user_id = :user_id
            AND category != 'Uncategorized'
            GROUP BY category
            ORDER BY count DESC
            LIMIT 10
        """
            ),
            {"user_id": current_user.id},
        )

        user_categories = [
            {"category": row.category, "usage_count": row.count} for row in result
        ]

        category_keywords = {
            "fast_food": [
                "McDonald's",
                "Burger King",
                "KFC",
                "Taco Bell",
                "Subway",
                "Wendy's",
                "Chipotle",
                "drive thru",
            ],
            "groceries": [
                "Walmart",
                "Target",
                "Safeway",
                "Kroger",
                "Whole Foods",
                "Costco",
                "grocery store",
                "supermarket",
            ],
            "gas": [
                "Shell",
                "Exxon",
                "BP",
                "Chevron",
                "Texaco",
                "gas station",
                "fuel",
                "gasoline",
            ],
            "coffee": [
                "Starbucks",
                "Dunkin",
                "Peet's",
                "coffee shop",
                "latte",
                "cappuccino",
                "espresso",
            ],
            "rideshare": ["Uber", "Lyft", "rideshare", "ride sharing", "car service"],
            "utilities": [
                "PG&E",
                "electric bill",
                "gas bill",
                "water bill",
                "internet",
                "phone bill",
                "Verizon",
                "AT&T",
            ],
            "streaming": [
                "Netflix",
                "Spotify",
                "Hulu",
                "Disney+",
                "Amazon Prime",
                "HBO Max",
                "Apple Music",
            ],
            "shopping": [
                "Amazon",
                "Best Buy",
                "Apple Store",
                "Macy's",
                "online shopping",
                "retail",
            ],
            "healthcare": [
                "CVS",
                "Walgreens",
                "doctor",
                "pharmacy",
                "medical",
                "dentist",
                "hospital",
            ],
            "income": [
                "salary",
                "paycheck",
                "direct deposit",
                "wages",
                "freelance",
                "bonus",
            ],
            "dining": ["restaurant", "dinner", "lunch", "takeout", "food delivery"],
            "entertainment": [
                "movie",
                "concert",
                "theater",
                "amusement park",
                "tickets",
            ],
            "transport": ["bus", "train", "subway", "taxi", "parking", "toll"],
            "subscriptions": ["gym", "membership", "magazine", "software subscription"],
            "personal_care": ["salon", "spa", "haircut", "cosmetics", "beauty"],
        }

        enhanced_categories = []
        for category, keywords in category_keywords.items():
            enhanced_categories.append(
                {
                    "category": category,
                    "display_name": category.replace("_", " ").title(),
                    "keywords": keywords[:5],
                    "example_descriptions": keywords[:3],
                }
            )

        enhanced_user_categories = []
        for user_cat in user_categories:
            cat_name = user_cat["category"]
            enhanced_user_categories.append(
                {
                    **user_cat,
                    "keywords": category_keywords.get(cat_name, []),
                    "example_descriptions": category_keywords.get(cat_name, [])[:3],
                }
            )

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Enhanced category suggestions retrieved",
            LogContext(
                user_id=current_user.id,
                extra={
                    "user_categories": len(user_categories),
                    "total_keywords": sum(
                        len(keywords) for keywords in category_keywords.values()
                    ),
                },
            ),
        )

        return create_success_response(
            message="Category suggestions with ML keywords retrieved successfully",
            data={
                "user_categories": enhanced_user_categories,
                "common_categories": enhanced_categories,
                "total_suggestions": len(enhanced_user_categories)
                + len(enhanced_categories),
                "ml_keywords_included": True,
            },
        )

    except Exception as e:
        log_error(
            StatusCode.CATEGORIZATION_FAILED,
            f"Failed to get category suggestions: {str(e)}",
            LogContext(user_id=current_user.id, extra={"error": str(e)}),
        )

        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to retrieve category suggestions",
                error_code=str(StatusCode.CATEGORIZATION_FAILED),
            ),
        )


@router.post("/categorize", response_model=CategorizationResponse)
async def categorize_transaction(
    request: CategorizationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Categorize a transaction using ML and keyword matching."""
    try:
        categorizer = MLCategorizer()

        category, confidence = categorizer.predict_with_confidence(
            description=request.description, user_id=current_user.id
        )

        model_info = categorizer.get_model_info()

        result = {
            "category": category or "Uncategorized",
            "confidence": confidence,
            "method": "ml" if category else "fallback",
            "model_version": model_info.get("active_version"),
        }

        if result["category"] == "Uncategorized":
            log_warning(
                StatusCode.CATEGORIZATION_FAILED,
                "Transaction categorization returned uncategorized",
                LogContext(
                    user_id=current_user.id,
                    extra={
                        "description": request.description,
                        "confidence": result["confidence"],
                    },
                ),
            )

            return create_success_response(
                message=ResponseMessages.CATEGORIZATION_SUCCESS_LOW_CONFIDENCE,
                data={
                    "category": result["category"],
                    "confidence": result["confidence"],
                    "method": result["method"],
                    "model_version": result.get("model_version"),
                    "suggestion": "Consider reviewing and manually setting the category",
                },
            )

        log_success(
            StatusCode.CATEGORIZATION_SUCCESS,
            "Transaction categorized successfully",
            LogContext(
                user_id=current_user.id,
                extra={
                    "description": request.description,
                    "category": result["category"],
                    "confidence": result["confidence"],
                    "method": result["method"],
                },
            ),
        )

        message = (
            ResponseMessages.CATEGORIZATION_SUCCESS
            if result["confidence"] > 0.7
            else ResponseMessages.CATEGORIZATION_SUCCESS_LOW_CONFIDENCE
        )

        return create_success_response(
            message=message,
            data={
                "category": result["category"],
                "confidence": result["confidence"],
                "method": result["method"],
                "model_version": result.get("model_version"),
            },
        )

    except Exception as e:
        log_error(
            StatusCode.CATEGORIZATION_FAILED,
            f"Categorization failed: {str(e)}",
            LogContext(
                user_id=current_user.id,
                extra={"description": request.description, "error": str(e)},
            ),
        )

        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message=ResponseMessages.CATEGORIZATION_ERROR_FAILED,
                error_code=str(StatusCode.CATEGORIZATION_FAILED),
                details={"fallback_category": "Uncategorized"},
            ),
        )
