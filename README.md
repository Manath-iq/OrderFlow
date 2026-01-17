<div align="center">

# OrderFlow

### Production-Ready Order Management System

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://postgresql.org)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)
[![Tests](https://img.shields.io/badge/Tests-19%20Passed-success?style=for-the-badge&logo=pytest&logoColor=white)](tests/)

A scalable backend service for managing products and orders with transactional processing, background tasks, and role-based access control.

[Features](#features) • [Tech Stack](#tech-stack) • [Quick Start](#quick-start) • [API](#api-examples) • [Architecture](#architecture)

</div>

---

## Features

| Feature | Description |
|---------|-------------|
| **Product Catalog** | Full CRUD with filtering by price, name, and availability |
| **Order Management** | Transactional order creation with atomic stock reservation |
| **Background Tasks** | Celery workers for email notifications and daily statistics |
| **Authentication** | JWT-based auth with role-based access control (Admin/Manager) |
| **Async Architecture** | Fully async using FastAPI and SQLAlchemy 2.0 |
| **Scheduled Tasks** | Celery Beat for automated daily stats calculation |

## Tech Stack

```
┌─────────────────────────────────────────────────────────────────┐
│                         OrderFlow                                │
├─────────────────────────────────────────────────────────────────┤
│  API Layer        │  FastAPI + Pydantic                         │
│  Database         │  PostgreSQL + SQLAlchemy 2.0 (async)        │
│  Cache/Broker     │  Redis                                      │
│  Task Queue       │  Celery + Celery Beat                       │
│  Migrations       │  Alembic                                    │
│  Containerization │  Docker & Docker Compose                    │
│  Testing          │  pytest + pytest-asyncio                    │
│  CI/CD            │  GitHub Actions                             │
└─────────────────────────────────────────────────────────────────┘
```

## Architecture

```
┌──────────────────────────────────────────────────────────────────────────┐
│                              Client Request                               │
└────────────────────────────────────┬─────────────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                           FastAPI Application                             │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│  │   Auth API  │  │ Products API│  │  Orders API │  │  Health API │      │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └─────────────┘      │
│         │                │                │                               │
│         ▼                ▼                ▼                               │
│  ┌─────────────────────────────────────────────────────────────────┐     │
│  │                         Service Layer                            │     │
│  │  • Business Logic  • Validation  • Transaction Management       │     │
│  └──────────────────────────────────┬──────────────────────────────┘     │
│                                     │                                     │
│                                     ▼                                     │
│  ┌─────────────────────────────────────────────────────────────────┐     │
│  │                       Repository Layer                           │     │
│  │              • Database Access  • Query Building                 │     │
│  └─────────────────────────────────────────────────────────────────┘     │
└──────────────────────────────────────┬───────────────────────────────────┘
                                       │
          ┌────────────────────────────┼────────────────────────────┐
          │                            │                            │
          ▼                            ▼                            ▼
┌──────────────────┐      ┌──────────────────┐      ┌──────────────────┐
│    PostgreSQL    │      │      Redis       │      │  Celery Workers  │
│    (Database)    │      │  (Cache/Broker)  │      │  (Background)    │
└──────────────────┘      └──────────────────┘      └──────────────────┘
```

## Quick Start

### Prerequisites
- Docker & Docker Compose

### Setup

```bash
# Clone the repository
git clone https://github.com/Manath-iq/OrderFlow.git
cd OrderFlow

# Configure environment
cp .env.example .env

# Start all services
docker-compose up --build -d

# Run migrations
docker-compose exec app alembic revision --autogenerate -m "Initial"
docker-compose exec app alembic upgrade head
```

### Access Points

| Service | URL |
|---------|-----|
| API Documentation | http://localhost:8000/docs |
| Flower (Celery Monitor) | http://localhost:5555 |
| Health Check | http://localhost:8000/health |

## API Examples

### Authentication

```bash
# Register a new user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "secret123", "role": "admin"}'

# Login and get token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=admin@example.com&password=secret123"
```

### Products

```bash
# Create product (admin only)
curl -X POST http://localhost:8000/api/v1/products/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999.99, "stock": 50}'

# List products with filters
curl "http://localhost:8000/api/v1/products/?min_price=100&max_price=1000&is_active=true"

# Search by name
curl "http://localhost:8000/api/v1/products/?name=laptop"
```

### Orders

```bash
# Create order (automatically deducts stock)
curl -X POST http://localhost:8000/api/v1/orders/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"items": [{"product_id": 1, "quantity": 2}]}'

# Update order status
curl -X PATCH http://localhost:8000/api/v1/orders/1/status \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"status": "PAID"}'
```

## Project Structure

```
OrderFlow/
├── src/
│   ├── api/
│   │   ├── deps.py              # Dependencies (auth, db session)
│   │   └── v1/endpoints/        # Route handlers
│   ├── core/
│   │   ├── config.py            # Settings from environment
│   │   ├── celery_app.py        # Celery configuration
│   │   └── security.py          # JWT utilities
│   ├── models/                  # SQLAlchemy models
│   ├── schemas/                 # Pydantic schemas
│   ├── repositories/            # Database access layer
│   ├── services/                # Business logic
│   ├── migrations/              # Alembic migrations
│   └── tasks/                   # Celery tasks
├── tests/
│   ├── test_auth.py             # Auth tests (6 tests)
│   ├── test_products.py         # Product tests (7 tests)
│   └── test_orders.py           # Order tests (6 tests)
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
└── alembic.ini
```

## Business Logic

### Stock Management
Orders atomically reserve stock using `SELECT FOR UPDATE` to prevent race conditions.

### Price History
`price_at_moment` is saved in OrderItem to preserve accurate order history even if product prices change.

### Order Statuses
```
NEW  ──►  PAID  ──►  SHIPPED  ──►  DONE
 │
 └──────►  CANCELED
```

### Access Control

| Role | Products | Orders |
|------|----------|--------|
| **Admin** | Create, Read, Update, Delete | Full access |
| **Manager** | Read only | Create, Update status |

## Background Tasks

| Task | Trigger | Description |
|------|---------|-------------|
| `send_order_confirmation` | On order creation | Sends confirmation email |
| `recalculate_daily_stats` | Daily at 01:00 UTC | Aggregates daily orders and revenue |

## Running Tests

```bash
# Run all tests
docker-compose exec app pytest

# Run with coverage
docker-compose exec app pytest --cov=src

# Run specific test file
docker-compose exec app pytest tests/test_orders.py -v
```

## Database Schema

```
┌───────────────────┐       ┌───────────────────┐
│       User        │       │      Product      │
├───────────────────┤       ├───────────────────┤
│ id                │       │ id                │
│ email (unique)    │       │ name              │
│ hashed_password   │       │ description       │
│ role              │       │ price             │
│ is_active         │       │ stock             │
│ created_at        │       │ is_active         │
└───────────────────┘       │ created_at        │
                            └─────────┬─────────┘
                                      │
┌───────────────────┐                 │
│       Order       │                 │
├───────────────────┤                 │
│ id                │                 │
│ user_id (FK)      │       ┌─────────┴─────────┐
│ status            │       │    OrderItem      │
│ total_amount      │       ├───────────────────┤
│ created_at        │◄──────│ order_id (FK)     │
│ updated_at        │       │ product_id (FK)   │
└───────────────────┘       │ quantity          │
                            │ price_at_moment   │
┌───────────────────┐       └───────────────────┘
│    DailyStats     │
├───────────────────┤
│ id                │
│ date (unique)     │
│ total_orders      │
│ total_revenue     │
│ created_at        │
└───────────────────┘
```

## License

MIT

---

<div align="center">

**[Manath-iq](https://github.com/Manath-iq)** | Made with FastAPI

</div>
