import pytest
from httpx import AsyncClient
from src.core.config import settings


async def create_admin_and_get_headers(client: AsyncClient, email: str):
    """Helper to create admin user and return auth headers."""
    admin_data = {"email": email, "password": "password", "role": "admin"}
    await client.post(f"{settings.API_V1_STR}/auth/register", json=admin_data)
    login_res = await client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": email, "password": "password"}
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


async def create_manager_and_get_headers(client: AsyncClient, email: str):
    """Helper to create manager user and return auth headers."""
    user_data = {"email": email, "password": "password", "role": "manager"}
    await client.post(f"{settings.API_V1_STR}/auth/register", json=user_data)
    login_res = await client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": email, "password": "password"}
    )
    token = login_res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_product_as_admin(client: AsyncClient):
    """Test that admin can create a product."""
    headers = await create_admin_and_get_headers(client, "admin_create_prod@example.com")

    product_data = {"name": "Admin Product", "price": 99.99, "stock": 50}
    response = await client.post(f"{settings.API_V1_STR}/products/", json=product_data, headers=headers)

    assert response.status_code == 200
    content = response.json()
    assert content["name"] == "Admin Product"
    assert content["price"] == 99.99
    assert content["stock"] == 50
    assert "id" in content


@pytest.mark.asyncio
async def test_manager_cannot_create_product(client: AsyncClient):
    """Test that manager cannot create products (only admin can)."""
    headers = await create_manager_and_get_headers(client, "manager_no_create@example.com")

    product_data = {"name": "Manager Product", "price": 50.0, "stock": 10}
    response = await client.post(f"{settings.API_V1_STR}/products/", json=product_data, headers=headers)

    assert response.status_code == 400
    assert "privileges" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_product_list(client: AsyncClient):
    """Test getting list of products."""
    headers = await create_admin_and_get_headers(client, "admin_list_prod@example.com")

    # Create some products
    for i in range(3):
        await client.post(
            f"{settings.API_V1_STR}/products/",
            json={"name": f"List Product {i}", "price": 10.0 * (i + 1), "stock": 100},
            headers=headers
        )

    # Get products (no auth required for reading)
    response = await client.get(f"{settings.API_V1_STR}/products/")

    assert response.status_code == 200
    products = response.json()
    assert len(products) >= 3


@pytest.mark.asyncio
async def test_get_single_product(client: AsyncClient):
    """Test getting a single product by ID."""
    headers = await create_admin_and_get_headers(client, "admin_single_prod@example.com")

    # Create product
    product_data = {"name": "Single Product", "price": 123.45, "stock": 25}
    create_res = await client.post(f"{settings.API_V1_STR}/products/", json=product_data, headers=headers)
    product_id = create_res.json()["id"]

    # Get single product
    response = await client.get(f"{settings.API_V1_STR}/products/{product_id}")

    assert response.status_code == 200
    assert response.json()["name"] == "Single Product"
    assert response.json()["price"] == 123.45


@pytest.mark.asyncio
async def test_get_product_not_found(client: AsyncClient):
    """Test that getting non-existent product returns 404."""
    response = await client.get(f"{settings.API_V1_STR}/products/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_product(client: AsyncClient):
    """Test updating a product."""
    headers = await create_admin_and_get_headers(client, "admin_update_prod@example.com")

    # Create product
    product_data = {"name": "Original Name", "price": 100.0, "stock": 50}
    create_res = await client.post(f"{settings.API_V1_STR}/products/", json=product_data, headers=headers)
    product_id = create_res.json()["id"]

    # Update product
    update_data = {"name": "Updated Name", "price": 150.0}
    response = await client.patch(
        f"{settings.API_V1_STR}/products/{product_id}",
        json=update_data,
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"
    assert response.json()["price"] == 150.0
    assert response.json()["stock"] == 50  # Unchanged


@pytest.mark.asyncio
async def test_filter_products_by_price(client: AsyncClient):
    """Test filtering products by price range."""
    headers = await create_admin_and_get_headers(client, "admin_filter_price@example.com")

    # Create products with different prices
    await client.post(
        f"{settings.API_V1_STR}/products/",
        json={"name": "Cheap Product", "price": 10.0, "stock": 100},
        headers=headers
    )
    await client.post(
        f"{settings.API_V1_STR}/products/",
        json={"name": "Medium Product", "price": 50.0, "stock": 100},
        headers=headers
    )
    await client.post(
        f"{settings.API_V1_STR}/products/",
        json={"name": "Expensive Product", "price": 200.0, "stock": 100},
        headers=headers
    )

    # Filter by min_price
    response = await client.get(f"{settings.API_V1_STR}/products/?min_price=40")
    products = response.json()
    assert all(p["price"] >= 40 for p in products)

    # Filter by max_price
    response = await client.get(f"{settings.API_V1_STR}/products/?max_price=60")
    products = response.json()
    assert all(p["price"] <= 60 for p in products)

    # Filter by range
    response = await client.get(f"{settings.API_V1_STR}/products/?min_price=20&max_price=100")
    products = response.json()
    assert all(20 <= p["price"] <= 100 for p in products)


@pytest.mark.asyncio
async def test_search_products_by_name(client: AsyncClient):
    """Test searching products by name."""
    headers = await create_admin_and_get_headers(client, "admin_search@example.com")

    # Create products
    await client.post(
        f"{settings.API_V1_STR}/products/",
        json={"name": "Apple iPhone", "price": 999.0, "stock": 10},
        headers=headers
    )
    await client.post(
        f"{settings.API_V1_STR}/products/",
        json={"name": "Samsung Galaxy", "price": 899.0, "stock": 15},
        headers=headers
    )

    # Search for "iPhone"
    response = await client.get(f"{settings.API_V1_STR}/products/?name=iPhone")
    products = response.json()
    assert any("iPhone" in p["name"] for p in products)

    # Search for "Galaxy"
    response = await client.get(f"{settings.API_V1_STR}/products/?name=Galaxy")
    products = response.json()
    assert any("Galaxy" in p["name"] for p in products)
