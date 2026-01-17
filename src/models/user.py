from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Integer, String
from src.db.base import Base


def utc_now():
    return datetime.now(timezone.utc)


class User(Base):
    id: int = Column(Integer, primary_key=True, index=True)
    email: str = Column(String, unique=True, index=True, nullable=False)
    hashed_password: str = Column(String, nullable=False)
    role: str = Column(String, default="manager")
    is_active: bool = Column(Boolean, default=True)
    created_at: datetime = Column(DateTime(timezone=True), default=utc_now)
