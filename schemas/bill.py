from decimal import Decimal
from pydantic import BaseModel
from schemas.item import ItemInput
from schemas.tax import Tax


class ParsedBill(BaseModel):
    restaurant_name: str | None = None
    items: list[ItemInput]

    bill_tax: list[Tax] | None = None

    service_charge: Decimal | None = None
    total_amount: Decimal | None = None