from decimal import Decimal
from models.room import BillStatus, Room
from schemas.bill import ParsedBill
from schemas.item import Item as ItemSchema, ItemInput, ItemResponse
from models.item import Item
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update


class ItemService:
    
    async def approve_parsed_bill(self, room_id, payload: ParsedBill, db: AsyncSession) -> ItemResponse:
        items_after_tax = self._apply_taxes(payload.model_dump())
        items = [
            Item(
                room_id=room_id,
                name=item["name"],
                quantity=item["quantity"],
                rate=item["rate"],
                amount=item["amount"]
            )
            for item in items_after_tax
        ]
        db.add_all(items)
        
        await db.execute(
            update(Room)
            .where(Room.id == room_id)
            .values(parsed_bill=None, status=BillStatus.APPROVED)
        )

        await db.commit()
        response = ItemResponse(
            message="Successfully added items",
            items=[
                ItemSchema(
                    id=item.id,
                    room_id=item.room_id,
                    name=item.name,
                    quantity=item.quantity,
                    rate=item.rate,
                    amount=item.amount,
                    allocations=[],
                )
                for item in items
            ],
        )
        return response

    async def add_items(self, room_id, payload: ItemInput | list[ItemInput], db: AsyncSession) -> ItemResponse:
        item_inputs = payload if isinstance(payload, list) else [payload]
        items = [
            Item(
                room_id=room_id,
                name=item.name,
                quantity=item.quantity,
                rate=item.rate,
                amount=item.amount
            )
            for item in item_inputs
        ]
        db.add_all(items)
        await db.commit()
        response = ItemResponse(
            message="Successfully added items",
            items=[ItemSchema.model_validate(item) for item in items]
        )
        return response
    
    async def get_items(self, room_id, db: AsyncSession) -> ItemResponse:
        result = await db.execute(
            select(Item).where(Item.room_id == room_id)
        )
        db_items = result.scalars().all()
        items = [
            ItemSchema.model_validate(item)
            for item in db_items
        ]
        resp = ItemResponse(message="Here are the items in your room!", items=items)
        return resp

    # ==============================================
    # PRIVATE HELPERs
    # ==============================================

    def _apply_taxes(self, bill_data: dict) -> list[dict]:
        items = bill_data["items"]

        # =====================================================
        # CASE 1: ITEM LEVEL TAXES
        # =====================================================

        for item in items:
            quantity = Decimal(str(item.get("quantity") or 1))
            rate = Decimal(str(item.get("rate") or 0))
            amount = Decimal(str(item.get("amount") or 0))

            taxes = item.get("tax")

            if taxes:
                for tax in taxes:
                    percentage = tax.get("percentage")
                    tax_amount = tax.get("amount")

                    # Tax given as percentage
                    if percentage is not None:
                        percentage = Decimal(str(percentage))

                        tax_per_unit = rate * percentage / Decimal("100")
                        total_tax = amount * percentage / Decimal("100")

                        rate += tax_per_unit
                        amount += total_tax

                    # Tax given as absolute amount
                    elif tax_amount is not None:
                        tax_amount = Decimal(str(tax_amount))

                        tax_per_unit = tax_amount / quantity

                        rate += tax_per_unit
                        amount += tax_amount

            item["rate"] = float(round(rate, 2))
            item["amount"] = float(round(amount, 2))

        # =====================================================
        # CASE 2: BILL LEVEL TAXES
        # =====================================================

        bill_taxes = bill_data.get("bill_tax")

        if bill_taxes:
            subtotal = sum(
                Decimal(str(item.get("amount") or 0))
                for item in items
            )

            if subtotal > 0:
                for item in items:
                    quantity = Decimal(str(item.get("quantity") or 1))
                    amount = Decimal(str(item.get("amount") or 0))
                    rate = Decimal(str(item.get("rate") or 0))

                    proportion = amount / subtotal

                    item_tax_total = Decimal("0")

                    for tax in bill_taxes:
                        percentage = tax.get("percentage")
                        tax_amount = tax.get("amount")

                        # Tax expressed as percentage
                        if percentage is not None:
                            percentage = Decimal(str(percentage))
                            item_tax_total += (
                                amount * percentage / Decimal("100")
                            )

                        # Tax expressed as bill-level amount
                        elif tax_amount is not None:
                            tax_amount = Decimal(str(tax_amount))
                            item_tax_total += (
                                tax_amount * proportion
                            )

                    rate += item_tax_total / quantity
                    amount += item_tax_total

                    item["rate"] = float(round(rate, 2))
                    item["amount"] = float(round(amount, 2))

        return items
