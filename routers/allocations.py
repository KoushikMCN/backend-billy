from fastapi import APIRouter, Depends
from schemas.allocations import AllocationsRequest
from sqlalchemy.ext.asyncio import AsyncSession
from infra.database.postgres import get_db

router = APIRouter(
    prefix="/items",
    tags=["items"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
def allocations_home():
    return {"message": "Allocations router!"}

@router.post("/")
async def allocate(allocations: AllocationsRequest, db: AsyncSession = Depends(get_db)):

    return {"message": "Post allocations"}