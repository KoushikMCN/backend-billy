from pydantic import BaseModel, ConfigDict
from uuid import UUID

class Allocations(BaseModel):
    item_id: str
    user_id: list[str]

class AllocationsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    item_id: UUID
    user_id: UUID

class AllocationsRequest(BaseModel):
    allocations: list[Allocations]