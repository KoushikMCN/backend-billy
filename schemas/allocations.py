from pydantic import BaseModel
from schemas.item import Item

class Allocations(BaseModel):
    item: str
    user: list[str]

class AllocationsRequest(BaseModel):
    allocations: list[Allocations]