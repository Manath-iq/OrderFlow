import pytest
from httpx import AsyncClient
from src.core.config import settings

@pytest.mark.asyncio
async def test_register_user(client: AsyncClient):
    data = {
        "email": "test@example.com",
        "password": "password123",
        "role": "manager"
    }
    response = await client.post(f"{settings.API_V1_STR}/auth/register", json=data)
    assert response.status_code == 200
    content = response.json()
    assert content["email"] == data["email"]
    assert "id" in content

@pytest.mark.asyncio
async def test_login_user(client: AsyncClient):
    # Register first
    data = {
        "email": "login@example.com",
        "password": "password123"
    }
    await client.post(f"{settings.API_V1_STR}/auth/register", json=data)

    # Login
    login_data = {
        "username": "login@example.com",
        "password": "password123"
    }
    response = await client.post(f"{settings.API_V1_STR}/auth/login", data=login_data)
    assert response.status_code == 200
    content = response.json()
    assert "access_token" in content
    assert content["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_password(client: AsyncClient):
    """Test login with wrong password returns 400."""
    # Register user
    data = {"email": "wrongpass@example.com", "password": "correctpassword"}
    await client.post(f"{settings.API_V1_STR}/auth/register", json=data)

    # Try login with wrong password
    login_data = {"username": "wrongpass@example.com", "password": "wrongpassword"}
    response = await client.post(f"{settings.API_V1_STR}/auth/login", data=login_data)
    assert response.status_code == 400
    assert "Incorrect email or password" in response.json()["detail"]


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    """Test login with non-existent user returns 400."""
    login_data = {"username": "nonexistent@example.com", "password": "password"}
    response = await client.post(f"{settings.API_V1_STR}/auth/login", data=login_data)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_current_user_me(client: AsyncClient):
    """Test /auth/me endpoint returns current user."""
    # Register and login
    data = {"email": "me_test@example.com", "password": "password123"}
    await client.post(f"{settings.API_V1_STR}/auth/register", json=data)

    login_res = await client.post(
        f"{settings.API_V1_STR}/auth/login",
        data={"username": "me_test@example.com", "password": "password123"}
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Get /me
    response = await client.get(f"{settings.API_V1_STR}/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["email"] == "me_test@example.com"


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    """Test registering with existing email returns 400."""
    data = {"email": "duplicate@example.com", "password": "password123"}
    await client.post(f"{settings.API_V1_STR}/auth/register", json=data)

    # Try to register again with same email
    response = await client.post(f"{settings.API_V1_STR}/auth/register", json=data)
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]
