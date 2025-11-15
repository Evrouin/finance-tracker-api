from fastapi import APIRouter

router = APIRouter()


@router.get("/")
async def get_transactions():
    return {"message": "Get transactions endpoint - to be implemented"}


@router.post("/")
async def create_transaction():
    return {"message": "Create transaction endpoint - to be implemented"}
