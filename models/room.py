from uuid import UUID
from uuid6 import uuid7
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID as PGUUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from infra.database.postgres import Base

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

    parsed_bill: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )