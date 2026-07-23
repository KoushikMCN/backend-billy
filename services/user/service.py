from uuid import UUID
from models.user import User
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

class UserService:

    # def get_user_by_id(self, user_id: UUID):
    #     return self.db.query(User).filter(User.id == user_id).first()

    async def create_user(self, name: str, db: AsyncSession):
        new_user = User(name=name)
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        return new_user

    async def get_user_by_id(self, user_id: str, db: AsyncSession):
        return await db.get(User, user_id)

    async def get_users_by_ids(self, user_ids: list[UUID] | list[str], db: AsyncSession) -> list[User]:
        result = await db.execute(
            select(User).where(User.id.in_(user_ids))
        )

        return list(result.scalars().all())