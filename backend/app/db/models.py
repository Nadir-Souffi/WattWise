from datetime import date, datetime
from sqlalchemy import JSON, ForeignKey, String, Text, func
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String, Text
from app.db.database import Base


class BillModel(Base):
    __tablename__ = "bills"

    id: Mapped[int] = mapped_column(primary_key=True)
    invoice_number: Mapped[str | None] = mapped_column(String(50), default=None)
    year: Mapped[int]
    quarter: Mapped[int]
    invoice_date: Mapped[date | None] = mapped_column(default=None)
    due_date: Mapped[date | None] = mapped_column(default=None)
    old_index: Mapped[float]
    new_index: Mapped[float]
    kwh: Mapped[float]
    energy_amount_ht: Mapped[float]
    total_payable: Mapped[float]
    cost_per_kwh: Mapped[float]

    tranches: Mapped[list["TrancheModel"]] = relationship(
        back_populates="bill",
        cascade="all, delete-orphan",
        order_by="TrancheModel.tranche_number",
    )

class TrancheModel(Base):
    __tablename__ = "tranches"

    id: Mapped[int] = mapped_column(primary_key=True)
    bill_id: Mapped[int] = mapped_column(ForeignKey("bills.id"))
    tranche_number: Mapped[int]
    kwh: Mapped[float]
    unit_price: Mapped[float]

    bill: Mapped["BillModel"] = relationship(back_populates="tranches")
class ChatMessageModel(Base):
    __tablename__ = "chat_messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    bill_id: Mapped[int | None] = mapped_column(ForeignKey("bills.id"), index=True, default=None)
    role: Mapped[str] = mapped_column(String(10))        # "user" or "assistant"
    text: Mapped[str] = mapped_column(Text)
    sources: Mapped[list | None] = mapped_column(JSON, default=None)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

class InsightCacheModel(Base):
    __tablename__ = "insight_cache"

    id: Mapped[int] = mapped_column(primary_key=True)
    prompt_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    explanation: Mapped[str] = mapped_column(Text)

    