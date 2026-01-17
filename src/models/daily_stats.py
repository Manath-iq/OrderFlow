from datetime import date, datetime, timezone
from sqlalchemy import Column, Integer, Float, Date, DateTime
from src.db.base import Base


def utc_now():
    return datetime.now(timezone.utc)


class DailyStats(Base):
    id: int = Column(Integer, primary_key=True, index=True)
    date: date = Column(Date, unique=True, index=True, nullable=False)
    total_orders: int = Column(Integer, default=0, nullable=False)
    total_revenue: float = Column(Float, default=0.0, nullable=False)
    created_at: datetime = Column(DateTime(timezone=True), default=utc_now)
    updated_at: datetime = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now)
