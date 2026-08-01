from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.balances import Balance
from models.item import Item
from models.allocations import Allocation
from models.room_members import RoomMembers
from fastapi import HTTPException

class AllocationService:

    async def allocate(self, room_id, allocations, db: AsyncSession):
        items = await self._validate_items(room_id, allocations, db)
        await self._validate_users(room_id, allocations, db)
        items_allocations = []

        for allocation in allocations:
            for user_id in allocation.user_id:
                items_allocations.append(
                    Allocation(
                        item_id=allocation.item_id,
                        user_id=user_id,
                    )
                )
        db.add_all(items_allocations)

        await db.commit()

        items_by_id = {
            item.id: item
            for item in items
        }

        print(items_by_id)

        items_with_users = []
        for allocation in allocations:
            item = items_by_id[UUID(allocation.item_id)]

            items_with_users.append({
                "item_id": item.id,
                "amount": item.amount,
                "users": allocation.user_id
            })

        balances = self._divide(items_with_users)

        db_balances = [
            Balance(
                room_id=UUID(room_id),
                user_id=UUID(balance["user_id"]),
                balance=balance["balance"],
            )
            for balance in balances
        ]

        db.add_all(db_balances)
        await db.commit()

        return {"message": "Succesfully allocated!", "balances": db_balances}
    
    async def _validate_items(self, room_id, allocations, db):
        item_ids = [
            allocation.item_id
            for allocation in allocations
        ]
        result = await db.execute(
            select(Item)
            .where(
                Item.room_id == room_id,
                Item.id.in_(item_ids)
            )
        )

        items = result.scalars().all()

        if len(items) != len(item_ids):
            raise HTTPException(
                status_code=400,
                detail="One or more items do not belong to this room"
            )
        else:
            return items
        
    async def _validate_users(self, room_id, allocations, db):
        user_ids = set([
            uid
            for allocation in allocations
            for uid in allocation.user_id
        ])
        user_ids = list(user_ids)
        print(user_ids)
        result = await db.execute(
            select(RoomMembers)
            .where(
                RoomMembers.room_id == room_id,
                RoomMembers.user_id.in_(user_ids)
            )
        )

        items = result.scalars().all()

        print([item.user_id for item in items])

        if len(items) != len(user_ids):
            raise HTTPException(
                status_code=400,
                detail="One or more users do not belong to this room"
            )
        else:
            return True
    
    def _divide(self, allocations):
        balances = {}

        for item in allocations:
            share = item["amount"] / len(item["users"])

            for user in item["users"]:
                balances[user] = balances.get(user, 0) + share

        return [
            {
                "user_id": user_id,
                "balance": balance,
            }
            for user_id, balance in balances.items()
        ]