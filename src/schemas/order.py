from typing import List
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from src.models.order import OrderStatus

class OrderItemSchema(BaseModel):
    product_id: int
    quantity: int

class OrderCreate(BaseModel):
    items: List[OrderItemSchema]

class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    price_at_moment: float
    
    model_config = ConfigDict(from_attributes=True)

class OrderResponse(BaseModel):
    id: int
    user_id: int
    status: OrderStatus
    total_amount: float
    created_at: datetime
    items: List[OrderItemResponse]
    
    model_config = ConfigDict(from_attributes=True)

class OrderStatusUpdate(BaseModel):
    status: OrderStatus
