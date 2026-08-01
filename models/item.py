from typing import TYPE_CHECKING
from uuid import UUID
from uuid6 import uuid7
from decimal import Decimal
from sqlalchemy import String, Integer, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infra.database.postgres import Base
# from models.room import Room

if TYPE_CHECKING:
    from models.room import Room
    from models.allocations import Allocation

class Item(Base):
    __tablename__ = "items"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )

    room_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("rooms.id"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    quantity: Mapped[int | None] = mapped_column(Integer)

    rate: Mapped[Decimal] = mapped_column(
        Numeric(10,2)
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(10,2)
    )

    room: Mapped["Room"] = relationship(
        back_populates="items"
    )

    allocations: Mapped[list["Allocation"]] = relationship(
        back_populates="item",
        cascade="all, delete-orphan",
    )