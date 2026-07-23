from fastapi import APIRouter, WebSocket, Form, UploadFile, File, Depends
from services.bill.service import BillService
from sqlalchemy.ext.asyncio import AsyncSession
from infra.database.postgres import get_db
from uuid import UUID

router = APIRouter(
    prefix="/rooms",
    tags=["rooms", "bills"],
    responses={404: {"description": "Not found"}},
)

@router.get("/{id}")
async def read_bill(id: UUID, db: AsyncSession = Depends(get_db)):
    bill_service = BillService()
    response = await bill_service.get_details(id, db)
    return response

@router.post("/")
async def create_bill(bill: UploadFile = File(...), name: str = Form(default="Room"), db: AsyncSession = Depends(get_db)):
    bill_service = BillService()
    response = await bill_service.create_bill(bill, name, db)
    return response

@router.websocket("/status/{room_id}")
async def bill_status(
    websocket: WebSocket,
    room_id: UUID
):

    bill_service = BillService()
    await bill_service.ws_get_status(room_id, websocket)
    