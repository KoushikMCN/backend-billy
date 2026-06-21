from pydantic import BaseModel
from decimal import Decimal

class Tax(BaseModel):
    tax_name: str
    percentage: Decimal | None = None
    amount: Decimal | None = None