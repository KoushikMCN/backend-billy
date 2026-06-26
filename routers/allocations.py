from fastapi import APIRouter, Depends
from schemas.allocations import Allocations
from services.allocation.service import AllocationService
from sqlalchemy.ext.asyncio import AsyncSession
from infra.database.postgres import get_db

router = APIRouter(
    prefix="/allocations",
    tags=["allocations"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
def allocations_home():
    return {"message": "Allocations router!"}

@router.post("/")
async def allocate(room_id: str, allocations: list[Allocations], db: AsyncSession = Depends(get_db)):
    allocation_service = AllocationService()
    resp = await allocation_service.allocate(room_id=room_id, allocations=allocations, db=db)
    return resp