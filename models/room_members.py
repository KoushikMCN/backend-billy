from typing import TYPE_CHECKING
from uuid import UUID
from uuid6 import uuid7

from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infra.database.postgres import Base

if TYPE_CHECKING:
    from models.room import Room
    from models.user import User


class RoomMembers(Base):
    __tablename__ = "room_members"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )

    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
    )

    room_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("rooms.id"),
        nullable=False,
    )

    room: Mapped["Room"] = relationship(
        back_populates="members"
    )

    user: Mapped["User"] = relationship(
        back_populates="room_members"
    )
