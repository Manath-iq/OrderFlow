from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from src.db.base import Base
import enum


def utc_now():
    return datetime.now(timezone.utc)


class OrderStatus(str, enum.Enum):
    NEW = "NEW"
    PAID = "PAID"
    SHIPPED = "SHIPPED"
    DONE = "DONE"
    CANCELED = "CANCELED"


class Order(Base):
    id: int = Column(Integer, primary_key=True, index=True)
    user_id: int = Column(Integer, ForeignKey("users.id"), nullable=False)
    status: OrderStatus = Column(Enum(OrderStatus), default=OrderStatus.NEW, nullable=False)
    total_amount: float = Column(Float, nullable=False)
    created_at: datetime = Column(DateTime(timezone=True), default=utc_now)

    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    id: int = Column(Integer, primary_key=True, index=True)
    order_id: int = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id: int = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity: int = Column(Integer, nullable=False)
    price_at_moment: float = Column(Float, nullable=False)

    order = relationship("Order", back_populates="items")
