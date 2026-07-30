import asyncio
import os
from dotenv import load_dotenv
from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from models import Room
from models.room import BillStatus
from models.room_members import RoomMembers
from schemas.item import Item
from schemas.room import RoomResponse, CreateRoomResponse
from schemas.bill import ParsedBill
from infra.backblaze.b2 import B2Service
from infra.database.postgres import SessionLocal
from workers.task import process_bill
from uuid import UUID
from schemas.member import MemberListResponse, MemberResponse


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
            select(Room)
            .options(
                selectinload(Room.items),
                selectinload(Room.members).selectinload(RoomMembers.user),
            )
            .where(Room.id == room_id)
        )

        room = result.scalar_one_or_none()
        if not room:
            raise ValueError("Room not found")

        return RoomResponse(
            id=room.id,
            name=room.name,
            bill_image_key=room.bill_image_key,
            parsed_bill=(
                ParsedBill.model_validate(room.parsed_bill)
                if room.parsed_bill is not None
                else None
            ),
            items=[
                Item.model_validate(item)
                for item in room.items
            ],
            status=room.status,
            members=[
                    MemberResponse(
                        user_id=str(member.user_id),
                        name=member.user.name,
                    )
                    for member in room.members
            ],
        )

    async def get_status(self, room_id: UUID, db: AsyncSession):
        result = await db.execute(
            select(Room).where(Room.id == room_id)
        )
        room = result.scalar_one_or_none()
        if not room:
            raise ValueError("Room not found")
        return room.status

    async def ws_get_status(self, room_id: UUID, websocket: WebSocket):
        await websocket.accept()
        try:
            while True:
                async with SessionLocal() as db:
                    room_status = await self.get_status(room_id, db)
    
                    await websocket.send_json({
                        "status": room_status
                    })
    
                    if room_status in (
                        BillStatus.COMPLETED,
                        BillStatus.FAILED,
                    ):
                        break
    
                await asyncio.sleep(1)
    
        except WebSocketDisconnect:
            pass
    
        finally:
            await websocket.close()
