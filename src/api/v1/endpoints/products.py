from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.api import deps
from src.repositories.product import product_repository
from src.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from src.models.user import User

router = APIRouter()


@router.get("/", response_model=List[ProductResponse])
async def read_products(
    db: AsyncSession = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    is_active: Optional[bool] = None,
    q: Optional[str] = Query(None, alias="name"),
):
    return await product_repository.list(
        db,
        skip=skip,
        limit=limit,
        min_price=min_price,
        max_price=max_price,
        is_active=is_active,
        name_ilike=q,
    )


@router.get("/{id}", response_model=ProductResponse)
async def read_product(
    id: int,
    db: AsyncSession = Depends(deps.get_db),
):
    product = await product_repository.get(db, id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/", response_model=ProductResponse)
async def create_product(
    *,
    db: AsyncSession = Depends(deps.get_db),
    item_in: ProductCreate,
    current_user: User = Depends(deps.get_current_active_superuser),
):
    return await product_repository.create(db, item_in)


@router.patch("/{id}", response_model=ProductResponse)
async def update_product(
    *,
    db: AsyncSession = Depends(deps.get_db),
    id: int,
    item_in: ProductUpdate,
    current_user: User = Depends(deps.get_current_active_superuser),
):
    product = await product_repository.get(db, id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return await product_repository.update(db, product, item_in)
