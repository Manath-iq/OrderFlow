from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException

from src.models.order import Order, OrderItem, OrderStatus
from src.models.product import Product
from src.schemas.order import OrderCreate
from src.models.user import User
from src.tasks.email_tasks import send_order_confirmation


class OrderService:
    async def create_order(self, db: AsyncSession, user: User, order_in: OrderCreate) -> Order:
        total_amount = 0.0
        db_items = []

        for item in order_in.items:
            result = await db.execute(
                select(Product).filter(Product.id == item.product_id).with_for_update()
            )
            product = result.scalars().first()

            if not product:
                raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")

            if product.stock < item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Not enough stock for product '{product.name}'. Available: {product.stock}, Requested: {item.quantity}"
                )

            product.stock -= item.quantity
            db.add(product)

            price = product.price
            total_amount += price * item.quantity

            db_item = OrderItem(
                product_id=product.id,
                quantity=item.quantity,
                price_at_moment=price
            )
            db_items.append(db_item)

        order = Order(
            user_id=user.id,
            total_amount=total_amount,
            status=OrderStatus.NEW
        )
        db.add(order)
        await db.flush()

        for db_item in db_items:
            db_item.order_id = order.id
            db.add(db_item)

        await db.commit()
        await db.refresh(order)

        send_order_confirmation.delay(order.id)

        return order

    async def get_order(self, db: AsyncSession, order_id: int) -> Order | None:
        result = await db.execute(
            select(Order).options(selectinload(Order.items)).filter(Order.id == order_id)
        )
        return result.scalars().first()


order_service = OrderService()
