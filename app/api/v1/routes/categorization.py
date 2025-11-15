from typing import List

from fastapi import APIRouter
from pydantic import BaseModel

from app.services.categorization_service import (
    categorize_transaction,
    get_all_categories,
    get_category_keywords,
    suggest_category,
)

router = APIRouter()


class CategoryRequest(BaseModel):
    description: str


class CategoryResponse(BaseModel):
    category: str
    confidence: float = 1.0


class CategorySuggestionResponse(BaseModel):
    suggested_category: str = "uncategorized"
    confidence: float = 0.0


@router.post("/categorize", response_model=CategoryResponse)
def categorize_description(request: CategoryRequest):
    category = categorize_transaction(request.description)
    return CategoryResponse(
        category=category,
        confidence=1.0 if category != "uncategorized" else 0.0,
    )


@router.post("/suggest", response_model=CategorySuggestionResponse)
def suggest_category_for_description(request: CategoryRequest):
    suggestion = suggest_category(request.description)
    return CategorySuggestionResponse(
        suggested_category=suggestion or "uncategorized",
        confidence=0.5 if suggestion else 0.0,
    )


@router.get("/categories", response_model=List[str])
def list_categories():
    return get_all_categories()


@router.get("/categories/{category}/keywords", response_model=List[str])
def get_keywords_for_category(category: str):
    return get_category_keywords(category)
