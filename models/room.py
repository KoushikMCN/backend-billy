from typing import TYPE_CHECKING
from uuid import UUID
from uuid6 import uuid7
from sqlalchemy import Enum as SQLEnum
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID as PGUUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infra.database.postgres import Base
from models.item import Item

from common.enums import BillStatus

if TYPE_CHECKING:
    from models.room_members import RoomMembers
    from models.balances import Balance

class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    bill_image_key: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    status: Mapped[BillStatus] = mapped_column(
        SQLEnum(BillStatus, name="bill_status"),
        nullable=False,
        default=BillStatus.PROCESSING,
    )

    parsed_bill: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    items: Mapped[list["Item"]] = relationship(
        back_populates="room"
    )

    members: Mapped[list["RoomMembers"]] = relationship(
        back_populates="room",
        cascade="all, delete-orphan",
    )

    balances: Mapped[list["Balance"]] = relationship(
        back_populates="room",
        cascade="all, delete-orphan",
    )
