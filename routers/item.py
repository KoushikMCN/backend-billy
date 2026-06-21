from fastapi import APIRouter, Depends
from services.item.service import ItemService
from sqlalchemy.ext.asyncio import AsyncSession
from infra.database.postgres import get_db
from schemas.bill import ParsedBill
from schemas.item import ItemResponse

router = APIRouter(
    prefix="/item",
    tags=["bill"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
def read_bill():
    return {"message": "This is the bill endpoint!"}

@router.post("/", response_model=ItemResponse)
async def add_items(room_id: str, payload: ParsedBill, db: AsyncSession=Depends(get_db)):
    item_service = ItemService()
    response = await item_service.add_items(room_id=room_id, payload=payload, db=db)
    return response