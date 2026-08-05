from decimal import Decimal
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from schemas.tax import Tax
from schemas.allocations import AllocationsResponse

class ItemInput(BaseModel):
    name: str
    quantity: Decimal | None = None
    rate: Decimal | None = None
    amount: Decimal | None = None
    tax: list[Tax] | None = None


class Item(BaseModel):
    id: UUID
    room_id: UUID
    name: str
    quantity: Decimal | None = None
    rate: Decimal | None = None
    amount: Decimal | None = None
    allocations: list[AllocationsResponse] | None = None

    model_config = ConfigDict(
        from_attributes=True
    )


class ItemResponse(BaseModel):
    message: str | None
    items: list[Item]