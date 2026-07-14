import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession
from models import Room
from schemas.room import RoomResponse, CreateRoomResponse
from schemas.bill import ParsedBill
from infra.backblaze.b2 import B2Service
from workers.task import process_bill


load_dotenv()

class BillService:

    async def create_bill(self, bill, name, db: AsyncSession):
        contents = await bill.read()
        await bill.seek(0)
        key = B2Service().upload_file(bill, os.getenv("B2_BUCKET_NAME"))
        room = Room(
            bill_image_key = key,
            name= name
        )
        db.add(room)
        await db.commit()
        await db.refresh(room)
        celery_id = process_bill.delay(str(room.id))
        print(f"Celery task id: {celery_id}")
        response = CreateRoomResponse(
            message="Room Created Successfully",
            key=key
        )
        return response

