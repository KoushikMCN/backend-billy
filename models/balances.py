from typing import TYPE_CHECKING

from decimal import Decimal
from uuid import UUID

from sqlalchemy import ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infra.database.postgres import Base

if TYPE_CHECKING:
    from models.room import Room
    from models.user import User


class Balance(Base):
    __tablename__ = "balances"

    room_id: Mapped[UUID] = mapped_column(
        ForeignKey("rooms.id", ondelete="CASCADE"),
        primary_key=True,
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )

    balance: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    room: Mapped["Room"] = relationship(
        back_populates="balances",
    )

    user: Mapped["User"] = relationship(
        back_populates="balances",
    )