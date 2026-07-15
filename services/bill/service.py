import os
from dotenv import load_dotenv
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from models import Room
from schemas.room import RoomResponse, CreateRoomResponse
from schemas.bill import ParsedBill
from infra.backblaze.b2 import B2Service
from workers.task import process_bill
from uuid import UUID


load_dotenv()

class BillService:

    async def create_bill(self, bill, name, db: AsyncSession):
        contents = await bill.read()
        await bill.seek(0)
        key = B2Service().upload_file(bill, os.getenv("B2_BUCKET_NAME"))
        room = Room(
            bill_image_key = key,
            name = name
        )
        db.add(room)
        await db.commit()
        await db.refresh(room)
        celery_id = process_bill.delay(str(room.id))
        print(f"Celery task id: {celery_id}")
        response = CreateRoomResponse(
            message="Room Created Successfully",
            key=key,
            room_id=str(room.id)
        )
        return response

    async def get_details(self, room_id: UUID, db: AsyncSession):
        result = await db.execute(
            select(Room).where(Room.id == room_id)
        )
        room = result.scalar_one_or_none()
        if not room:
            raise ValueError("Room not found")
        response = RoomResponse(
            id=room.id,
            name=room.name,
            bill_image_key=room.bill_image_key,
            parsed_bill=(
                ParsedBill.model_validate(room.parsed_bill)
                if room.parsed_bill is not None
                else None
            ),
        )
        return response
