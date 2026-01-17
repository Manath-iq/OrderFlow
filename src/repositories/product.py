from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.models.product import Product
from src.schemas.product import ProductCreate, ProductUpdate


class ProductRepository:
    async def get(self, db: AsyncSession, id: int) -> Optional[Product]:
        return await db.get(Product, id)

    async def list(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        is_active: Optional[bool] = None,
        name_ilike: Optional[str] = None,
    ) -> List[Product]:
        query = select(Product)

        if min_price is not None:
            query = query.filter(Product.price >= min_price)
        if max_price is not None:
            query = query.filter(Product.price <= max_price)
        if is_active is not None:
            query = query.filter(Product.is_active == is_active)
        if name_ilike:
            query = query.filter(Product.name.ilike(f"%{name_ilike}%"))

        return (await db.execute(query.offset(skip).limit(limit))).scalars().all()

    async def create(self, db: AsyncSession, obj_in: ProductCreate) -> Product:
        db_obj = Product(**obj_in.model_dump())
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self, db: AsyncSession, db_obj: Product, obj_in: ProductUpdate | dict
    ) -> Product:
        update_data = obj_in if isinstance(obj_in, dict) else obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)

        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


product_repository = ProductRepository()
