from uuid import UUID
from models.room_members import RoomMembers
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

class MemberService:

    async def assign_member(self, room_id: str, user_id: str, db: AsyncSession):
        # Check if the user is already assigned to the room
        query = select(RoomMembers).where(RoomMembers.room_id == room_id, RoomMembers.user_id == user_id)
        result = await db.execute(query)
        existing_member = result.scalar_one_or_none()

        if existing_member:
            return {"message": f"User {user_id} is already assigned to room {room_id}."}

        # Assign the user to the room
        new_member = RoomMembers(room_id=room_id, user_id=user_id)
        db.add(new_member)
        await db.commit()
        return {"message": f"User {user_id} has been assigned to room {room_id}."}

    async def assign_members(self, room_id: UUID | str, user_ids: list[UUID] | list[str], db: AsyncSession):
        # Get users already assigned to the room
        result = await db.execute(
            select(RoomMembers.user_id).where(
                RoomMembers.room_id == room_id,
                RoomMembers.user_id.in_(user_ids),
            )
        )

        existing_user_ids = set(result.scalars().all())

        # Create entries only for new users
        new_members = [
            RoomMembers(room_id=room_id, user_id=user_id)
            for user_id in user_ids
            if user_id not in existing_user_ids
        ]

        if new_members:
            db.add_all(new_members)
            await db.commit()

        return {
            "added": new_members,
            "already_present": list(existing_user_ids),
        }