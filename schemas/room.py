from uuid import UUID

from pydantic import BaseModel, ConfigDict
from schemas.bill import ParsedBill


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


class CreateRoomResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    message: str
    room: RoomResponse
    parsed_bill: ParsedBill