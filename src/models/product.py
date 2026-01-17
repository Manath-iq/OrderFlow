from sqlalchemy import Boolean, Column, Integer, String, Float
from src.db.base import Base

class Product(Base):
    id: int = Column(Integer, primary_key=True, index=True)
    name: str = Column(String, index=True, nullable=False)
    description: str | None = Column(String, nullable=True)
    price: float = Column(Float, nullable=False)
    stock: int = Column(Integer, default=0, nullable=False)
    is_active: bool = Column(Boolean, default=True)
