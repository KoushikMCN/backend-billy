from pydantic import BaseModel
from schemas.item import Item

class Allocations(BaseModel):
    item: Item
    user: list[str]

class AllocationsRequest(BaseModel):
    allocations: list[Allocations]