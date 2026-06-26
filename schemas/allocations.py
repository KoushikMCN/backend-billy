from pydantic import BaseModel
from schemas.item import Item

class Allocations(BaseModel):
    item_id: str
    user_id: list[str]

class AllocationsRequest(BaseModel):
    allocations: list[Allocations]