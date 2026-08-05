from uuid import UUID

from pydantic import BaseModel, ConfigDict
from schemas.item import Item
from schemas.bill import ParsedBill
from schemas.member import MemberResponse
from schemas.balance import Balance

from common.enums import BillStatus


class RoomCreate(BaseModel):
    name: str


class RoomUpdate(BaseModel):
    name: str | None = None
    bill_url: str | None = None


class RoomResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    bill_image_key: str | None
    parsed_bill: ParsedBill | None
    items: list[Item] | None
    status: BillStatus
    members: list[MemberResponse] | None
    balances: list[Balance] | None = None


class CreateRoomResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    message: str
    key: str
    room_id: str
