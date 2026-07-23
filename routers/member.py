from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from infra.database.postgres import get_db
from schemas.member import MemberAssign
from services.user.member_service import MemberService

# from schemas.user import UserCreate, UserIdsRequest
# from services.user.service import UserService

router = APIRouter(
    prefix="/members",
    tags=["users", "members"],
    responses={404: {"description": "Not found"}},
)

@router.get("/")
def respond():
    return {"message": "Member route!"}

@router.post("/assign")
async def assign_member(room_id: str, user: MemberAssign, db: AsyncSession = Depends(get_db)):
    member_service = MemberService()
    response = await member_service.assign_member(room_id=room_id, user_id=user.user_id, db=db)
    return response

@router.post("/bulk-assign")
async def bulk_assign_members(room_id: str, users: list[MemberAssign], db: AsyncSession = Depends(get_db)):
    member_service = MemberService()
    response = await member_service.assign_members(room_id=room_id, user_ids=[user.user_id for user in users], db=db)
    return response