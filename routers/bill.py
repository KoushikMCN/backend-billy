from fastapi import APIRouter, Form, UploadFile, File, Depends
from services.bill.service import BillService
from sqlalchemy.ext.asyncio import AsyncSession
from infra.database.postgres import get_db

router = APIRouter(
    prefix="/rooms",
    tags=["rooms", "bills"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
def read_bill():
    return {"message": "This is the bill endpoint!"}

@router.post("/")
async def create_bill(bill: UploadFile = File(...), name: str = Form(default="Room"), db: AsyncSession = Depends(get_db)):
    bill_service = BillService()
    response = await bill_service.create_bill(bill, name, db)
    return response