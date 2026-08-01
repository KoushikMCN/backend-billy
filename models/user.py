from typing import TYPE_CHECKING
from uuid import UUID
from uuid6 import uuid7

from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infra.database.postgres import Base

if TYPE_CHECKING:
    from models.room_members import RoomMembers
    from models.allocations import Allocation
    from models.balances import Balance
    

class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid7,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    room_members: Mapped[list["RoomMembers"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )

    allocations: Mapped[list["Allocation"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )

    balances: Mapped[list["Balance"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )