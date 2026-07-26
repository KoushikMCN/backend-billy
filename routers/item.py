from fastapi import APIRouter, Depends
from services.item.service import ItemService
from sqlalchemy.ext.asyncio import AsyncSession
from infra.database.postgres import get_db
from schemas.bill import ParsedBill
from schemas.item import ItemInput, ItemResponse

router = APIRouter(
    prefix="/items",
    tags=["items"],
    responses={404: {"description": "Not found"}},
)

@router.get("/", response_model=ItemResponse)
async def read_bill(room_id: str, db: AsyncSession = Depends(get_db)):
    item_service = ItemService()
    response = await item_service.get_items(room_id=room_id, db=db)
    return response

@router.post("/", response_model=ItemResponse)
async def add_items(
    room_id: str,
    payload: ItemInput | list[ItemInput],
    db: AsyncSession=Depends(get_db)
):
    item_service = ItemService()
    response = await item_service.add_items(room_id=room_id, payload=payload, db=db)
    return response

@router.post("/approve", response_model=ItemResponse)
async def approve_parsed_bill(room_id: str, payload: ParsedBill, db: AsyncSession=Depends(get_db)):
    item_service = ItemService()
    response = await item_service.approve_parsed_bill(room_id=room_id, payload=payload, db=db)
    return response
