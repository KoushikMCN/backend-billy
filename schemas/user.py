from uuid import UUID

from pydantic import BaseModel, ConfigDict

class User(BaseModel):
    id: UUID
    name: str

    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    name: str

class UserIdsRequest(BaseModel):
    user_ids: list[str]
