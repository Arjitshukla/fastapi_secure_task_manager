# Secure Task Manager API

A secure and scalable Task Management REST API built using **FastAPI, PostgreSQL, SQLAlchemy, Alembic, Redis, and JWT Authentication**.

## 1. Features

- User registration and login with bcrypt password hashing.
- JWT-based authentication and role-based access control (User/Admin).
- Task CRUD operations with ownership validation.
- PostgreSQL integration using async SQLAlchemy.
- Repository and Service architecture.
- Database migrations using Alembic.
- Transaction management and task status history.
- Pagination for task listing.
- Redis caching with a 300-second TTL.
- Cache invalidation after task creation, update, and deletion.
- Database indexes and connection pool configuration.
- Temporary login blocking after 5 failed attempts.
- Standardized API error responses.
- Automated testing using Pytest and HTTPX.

## 2. Technology Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy (Async)
- Alembic
- Redis
- Docker
- Pydantic
- JWT (python-jose)
- bcrypt
- Pytest and HTTPX

## 3. Project Structure

```text
fastapi_secure_task_manager/
│
├── app/
│   ├── api/
│   ├── core/
│   ├── dependencies/
│   ├── models/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── main.py
│
├── alembic/
├── tests/
├── .env.example
├── .gitignore
├── alembic.ini
├── requirements.txt
└── README.md
```

## 4. Setup and Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd fastapi_secure_task_manager
```

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## 5. Environment Configuration

Create a `.env` file using `.env.example` as a reference.

Configure the following variables:

```env
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_SECONDS=1800

DATABASE_URL=your-postgresql-database-url
TEST_DATABASE_URL=your-test-database-url

REDIS_URL=redis://localhost:6379/0
CACHE_TTL_SECONDS=300

DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
```

Never commit your actual `.env` file or expose credentials.

## 6. Database Migrations

Apply migrations:

```bash
alembic upgrade head
```

Generate a new migration:

```bash
alembic revision --autogenerate -m "migration description"
```

## 7. Run the Application

Start Redis using Docker if it is not already running.
```bash
docker start task-manager-redis
```

#### Start FastAPI:

```bash
uvicorn app.main:app --reload
```

API documentation:

- Swagger: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## 8. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/auth/register` | Register user |
| POST | `/api/v1/auth/login` | User login |
| GET | `/api/v1/auth/me` | Current user profile |
| POST | `/api/v1/tasks/` | Create task |
| GET | `/api/v1/tasks/` | Get paginated tasks |
| GET | `/api/v1/tasks/{task_id}` | Get task details |
| PUT | `/api/v1/tasks/{task_id}` | Update task |
| DELETE | `/api/v1/tasks/{task_id}` | Delete task |

## 9. Security and Permissions

- Users can access and manage their own tasks.
- Admins can access and manage all users' tasks.
- JWT authentication protects task endpoints.
- Passwords are stored as hashes.
- Login is temporarily blocked after 5 failed attempts.
- Backend ownership and role checks prevent unauthorized access.

## 10. Testing

Run the complete test suite:

```bash
pytest -v
```

The test suite covers:

- Database CRUD operations.
- User ownership and admin permissions.
- Task history and transaction rollback.
- Redis cache creation, cache hits, and invalidation.
- Pagination and duplicate email validation.
- Database constraints and migrations.

## Project Status

**Day 1:** PostgreSQL setup, async SQLAlchemy, models, relationships, and Alembic.

**Day 2:** CRUD, repository/service pattern, transactions, task history, and pagination.

**Day 3:** Redis caching, cache invalidation, indexes, automated tests, optimization review, and project demo.

**Status:** PostgreSQL and Redis-based Secure Task Manager API implementation completed.