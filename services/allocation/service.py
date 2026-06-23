from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from models.item import Item
from models.allocations import Allocation
from fastapi import HTTPException

class AllocationService:

    async def allocate(self, room_id, allocations, db: AsyncSession):
        items = await self._validate_items(room_id, allocations, db)
        # validate_users()
        items_allocations = []

        for allocation in allocations:
            for user_id in allocation.user_ids:
                items_allocations.append(
                    Allocation(
                        item_id=allocation.item_id,
                        user_id=user_id,
                    )
                )
        db.add_all(allocations)

        await db.commit()

        items_by_id = {
            item.id: item
            for item in items
        }

        items_with_users = []
        for allocation in allocations:
            item = items_by_id[allocation.item_id]

            items_with_users.append({
                "item_id": item.id,
                "amount": item.amount,
                "users": allocation.user_ids
            })

        self._divide(items_with_users)
        return {"message": "Succesfully allocated!"}
    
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
        # TODO: Check users to ensure enrollment exists in "room_members" table
        # item_ids = [
        #     allocation.item_id
        #     for allocation in allocations
        # ]
        # result = await db.execute(
        #     select(Item)
        #     .where(
        #         Item.room_id == room_id,
        #         Item.id.in_(item_ids)
        #     )
        # )

        # items = result.scalars().all()

        # if len(items) != len(item_ids):
        #     raise HTTPException(
        #         status_code=400,
        #         detail="One or more users do not belong to this room"
        #     )
        # else:
            return True
    
    def _divide(self, allocations):
        balances = {}

        for item in allocations:
            share = item["amount"] / len(item["users"])

            for user in item["users"]:
                balances[user["name"]] = (balances.get(user["name"], 0)+ share)