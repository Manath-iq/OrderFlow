import pytest
from httpx import AsyncClient
from src.core.config import settings


async def create_admin_and_get_headers(client: AsyncClient, email: str = "admin_order@example.com"):
    """Helper to create admin user and return auth headers."""
    admin_data = {"email": email, "password": "password", "role": "admin"}
    await client.post(f"{settings.API_V1_STR}/auth/register", json=admin_data)
    login_res = await client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": email, "password": "password"}
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def create_product(client: AsyncClient, headers: dict, name: str, price: float, stock: int):
    """Helper to create a product."""
    product_data = {"name": name, "price": price, "stock": stock}
    res = await client.post(f"{settings.API_V1_STR}/products/", json=product_data, headers=headers)
    return res.json()


@pytest.mark.asyncio
async def test_create_order_flow(client: AsyncClient):
    """Test complete order creation flow with stock deduction."""
    admin_data = {"email": "admin@example.com", "password": "password", "role": "admin"}
    await client.post(f"{settings.API_V1_STR}/auth/register", json=admin_data)
    admin_login = await client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": "admin@example.com", "password": "password"}
    )
    admin_token = admin_login.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    product_data = {"name": "Test Product", "price": 100.0, "stock": 10}
    prod_res = await client.post(f"{settings.API_V1_STR}/products/", json=product_data, headers=admin_headers)
    assert prod_res.status_code == 200
    product_id = prod_res.json()["id"]

    order_data = {"items": [{"product_id": product_id, "quantity": 2}]}
    order_res = await client.post(f"{settings.API_V1_STR}/orders/", json=order_data, headers=admin_headers)
    assert order_res.status_code == 200
    order_json = order_res.json()
    assert order_json["total_amount"] == 200.0
    assert order_json["status"] == "NEW"

    prod_check = await client.get(f"{settings.API_V1_STR}/products/{product_id}", headers=admin_headers)
    assert prod_check.json()["stock"] == 8

    history_res = await client.get(f"{settings.API_V1_STR}/orders/", headers=admin_headers)
    assert len(history_res.json()) > 0


@pytest.mark.asyncio
async def test_create_order_insufficient_stock(client: AsyncClient):
    """Test that creating an order with insufficient stock returns 400."""
    headers = await create_admin_and_get_headers(client, "admin_stock@example.com")

    # Create product with limited stock
    product = await create_product(client, headers, "Limited Stock Product", 50.0, 5)
    product_id = product["id"]

    # Try to order more than available
    order_data = {"items": [{"product_id": product_id, "quantity": 10}]}
    response = await client.post(f"{settings.API_V1_STR}/orders/", json=order_data, headers=headers)

    assert response.status_code == 400
    assert "Not enough stock" in response.json()["detail"]


@pytest.mark.asyncio
async def test_create_order_nonexistent_product(client: AsyncClient):
    """Test that ordering a non-existent product returns 404."""
    headers = await create_admin_and_get_headers(client, "admin_nonexist@example.com")

    order_data = {"items": [{"product_id": 99999, "quantity": 1}]}
    response = await client.post(f"{settings.API_V1_STR}/orders/", json=order_data, headers=headers)

    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_order_not_found(client: AsyncClient):
    """Test that getting a non-existent order returns 404."""
    headers = await create_admin_and_get_headers(client, "admin_order404@example.com")

    response = await client.get(f"{settings.API_V1_STR}/orders/99999", headers=headers)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_order_status(client: AsyncClient):
    """Test that admin can change order status."""
    headers = await create_admin_and_get_headers(client, "admin_status@example.com")

    # Create product and order
    product = await create_product(client, headers, "Status Test Product", 25.0, 100)
    order_data = {"items": [{"product_id": product["id"], "quantity": 1}]}
    order_res = await client.post(f"{settings.API_V1_STR}/orders/", json=order_data, headers=headers)
    order_id = order_res.json()["id"]

    # Update status to PAID
    status_update = {"status": "PAID"}
    response = await client.patch(
        f"{settings.API_V1_STR}/orders/{order_id}/status",
        json=status_update,
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "PAID"

    # Update to SHIPPED
    response = await client.patch(
        f"{settings.API_V1_STR}/orders/{order_id}/status",
        json={"status": "SHIPPED"},
        headers=headers
    )
    assert response.json()["status"] == "SHIPPED"


@pytest.mark.asyncio
async def test_order_contains_items(client: AsyncClient):
    """Test that order response includes items with price_at_moment."""
    headers = await create_admin_and_get_headers(client, "admin_items@example.com")

    product = await create_product(client, headers, "Items Test Product", 75.0, 50)
    order_data = {"items": [{"product_id": product["id"], "quantity": 3}]}
    order_res = await client.post(f"{settings.API_V1_STR}/orders/", json=order_data, headers=headers)

    order_json = order_res.json()
    assert "items" in order_json
    assert len(order_json["items"]) == 1
    assert order_json["items"][0]["price_at_moment"] == 75.0
    assert order_json["items"][0]["quantity"] == 3
    assert order_json["total_amount"] == 225.0
