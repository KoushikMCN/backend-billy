from uuid import UUID

from pydantic import BaseModel, ConfigDict

class Balance(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    user_id: UUID
    room_id: UUID
    balance: float