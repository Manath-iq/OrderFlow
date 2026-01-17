from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from src.api import deps
from src.models.user import User
from src.models.order import Order
from src.schemas.order import OrderCreate, OrderResponse, OrderStatusUpdate
from src.services.order_service import order_service

router = APIRouter()


@router.post("/", response_model=OrderResponse)
async def create_order(
    *,
    db: AsyncSession = Depends(deps.get_db),
    order_in: OrderCreate,
    current_user: User = Depends(deps.get_current_active_user),
):
    return await order_service.create_order(db, current_user, order_in)


@router.get("/", response_model=List[OrderResponse])
async def read_orders(
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(deps.get_current_active_user),
):
    query = select(Order).options(selectinload(Order.items))
    if current_user.role not in ["admin", "manager"]:
        query = query.filter(Order.user_id == current_user.id)

    return (await db.execute(query.offset(skip).limit(limit))).scalars().all()


@router.get("/{id}", response_model=OrderResponse)
async def read_order(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: int,
    current_user: User = Depends(deps.get_current_active_user),
):
    order = await order_service.get_order(db, id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if current_user.role not in ["admin", "manager"] and order.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return order


@router.patch("/{id}/status", response_model=OrderResponse)
async def update_order_status(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: int,
    status_in: OrderStatusUpdate,
    current_user: User = Depends(deps.get_current_active_user),
):
    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    order = await order_service.get_order(db, id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order.status = status_in.status
    db.add(order)
    await db.commit()
    await db.refresh(order)
    return order
