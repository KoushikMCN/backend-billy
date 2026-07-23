from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from infra.database.postgres import get_db

from schemas.user import UserCreate, UserIdsRequest
from services.user.service import UserService

router = APIRouter(
    prefix="/users",
    tags=["users", "members"],
    responses={404: {"description": "Not found"}},
)

# @router.get("/")
# async def read_user(id: UUID, db: AsyncSession = Depends(get_db)):
#     bill_service = BillService()
#     response = await bill_service.get_user_details(id, db)
#     return response

@router.get("/")
def respond():
    return {"message": "User route!"}

@router.post("/")
async def create_user(user: UserCreate, db: AsyncSession = Depends(get_db)):
    user_service = UserService()
    response = await user_service.create_user(name=user.name, db=db)
    return response

@router.get("/{user_id}")
async def read_user(user_id: str, db: AsyncSession = Depends(get_db)):
    user_service = UserService()
    response = await user_service.get_user_by_id(user_id, db)
    return response

@router.post("/get-bulk")
async def read_users_by_ids(user_ids_request: UserIdsRequest, db: AsyncSession = Depends(get_db)):
    user_service = UserService()
    response = await user_service.get_users_by_ids(user_ids_request.user_ids, db)
    return response