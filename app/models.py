from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Depot(Base):
    __tablename__ = "depots"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    region: Mapped[str] = mapped_column(String(50), index=True)
    latitude: Mapped[float]
    longitude: Mapped[float]
    capacity: Mapped[int]

    stock: Mapped[list["StockItem"]] = relationship(
        back_populates="depot",
        cascade="all, delete-orphan"
    )


class StockItem(Base):
    __tablename__ = "stock_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    depot_id: Mapped[int] = mapped_column(
        ForeignKey("depots.id"),
        index=True
    )
    item: Mapped[str] = mapped_column(String(50))
    quantity: Mapped[int]
    unit: Mapped[str] = mapped_column(String(20))

    depot: Mapped[Depot] = relationship(
        back_populates="stock"
    )


class Incident(Base):
    __tablename__ = "incidents"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150))
    region: Mapped[str] = mapped_column(String(50), index=True)
    severity: Mapped[int]
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="open")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utcnow
    )