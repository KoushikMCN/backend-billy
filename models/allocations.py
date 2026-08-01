from typing import TYPE_CHECKING

from uuid import UUID
from uuid6 import uuid7

from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infra.database.postgres import Base

if TYPE_CHECKING:
    from models.item import Item
    from models.user import User


class Allocation(Base):
    __tablename__ = "allocations"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )

    item_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("items.id", ondelete="CASCADE"),
        nullable=False,
    )

    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    weight: Mapped[int] = mapped_column(
        default=1,
        nullable=False,
    )

    item: Mapped["Item"] = relationship(
        back_populates="allocations",
    )

    user: Mapped["User"] = relationship(
        back_populates="allocations",
    )