from pydantic import BaseModel


class CategorizationRequest(BaseModel):
    """Request model for transaction categorization."""

    description: str


class CategorizationResponse(BaseModel):
    """Response model for transaction categorization."""

    success: bool
    message: str
    data: dict
    timestamp: str
