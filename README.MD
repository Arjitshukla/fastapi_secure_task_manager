# Secure Task Manager API

A secure Task Management REST API built using **FastAPI**, **JWT Authentication**, and **Role-Based Access Control (RBAC)**.

The application supports user registration, login, task management, protected routes, admin permissions, password hashing, and temporary login blocking.

## 1. Project Features

- User registration and login.
- Password hashing using bcrypt.
- JWT-based authentication.
- Token expiration and validation.
- Role-based access control (User and Admin).
- Task CRUD operations.
- Users can access their own tasks.
- Admins can access and manage all users' tasks.
- Standardized API error responses.
- Temporary login blocking after 5 failed attempts.
- Automated API testing using Pytest.

## 2. Project Structure

```text
fastapi_secure_task_manager/
│
├── app/
│   ├── api/
│   │   ├── auth.py
│   │   └── tasks.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── errors.py
│   │
│   ├── data/
│   │   └── store.py
│   │
│   ├── dependencies/
│   │   └── auth.py
│   │
│   ├── schemas/
│   │   ├── auth.py
│   │   ├── user.py
│   │   └── task.py
│   │
│   ├── services/
│   │   ├── auth_service.py
│   │   └── task_service.py
│   │
│   └── main.py
│
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   └── test_tasks.py
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 3. Prerequisites

Make sure the following are installed:

- Python 3.10 or above
- pip
- Git

## 4. Clone the Repository

```bash
git clone <your-repository-url>
cd fastapi_secure_task_manager
```

## 5. Create a Virtual Environment

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Activate it on Linux/macOS:

```bash
source .venv/bin/activate
```

## 6. Install Dependencies

Install all required packages:

```bash
pip install -r requirements.txt
```

## 7. Environment Configuration

Create a `.env` file in the project root directory.

Add the following configuration:

```env
SECRET_KEY=your-long-random-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_SECONDS=1800
```

**Configuration details:**

| Variable | Description |
|---|---|
| SECRET_KEY | Secret key used for JWT signing |
| ALGORITHM | JWT signing algorithm |
| ACCESS_TOKEN_EXPIRE_SECONDS | Token expiration time in seconds |

Generate a strong random secret key before using the application outside development.

**Important:** Never commit your actual `.env` file or expose your secret key publicly.

## 8. Start the FastAPI Server

Run the development server:

```bash
uvicorn app.main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

## 9. API Documentation

FastAPI provides interactive Swagger documentation.

Open:

```text
http://127.0.0.1:8000/docs
```

Alternative ReDoc documentation:

```text
http://127.0.0.1:8000/redoc
```

Protected endpoints support Bearer token authentication through Swagger's Authorize option.

## 10. API Endpoints

### Authentication APIs

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/api/v1/auth/register` | Register a new user | Public |
| POST | `/api/v1/auth/login` | Authenticate and generate JWT | Public |
| GET | `/api/v1/auth/me` | Get logged-in user profile | Protected |

### Task Management APIs

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/api/v1/tasks/` | Retrieve tasks | User/Admin |
| POST | `/api/v1/tasks/` | Create a task | User/Admin |
| GET | `/api/v1/tasks/{task_id}` | Retrieve a specific task | Owner/Admin |
| PUT | `/api/v1/tasks/{task_id}` | Update a task | Owner/Admin |
| DELETE | `/api/v1/tasks/{task_id}` | Delete a task | Owner/Admin |

## 11. Authentication and Authorization

The application uses JWT Bearer authentication.

**Authentication workflow:**

1. Register a user.
2. Login using username and password.
3. Receive an access token.
4. Use the token to access protected endpoints.

Include the token in the request header:

```text
Authorization: Bearer <your-access-token>
```

**Role-based permissions:**

- User: Can create and manage their own tasks.
- Admin: Can view, update, and delete tasks belonging to any user.

## 12. Security Features

- Passwords are stored as bcrypt hashes.
- JWT tokens are signed using HS256.
- JWT tokens include user identity, role, and expiration.
- Environment variables are used for secret configuration.
- Protected endpoints validate authentication tokens.
- Unauthorized access is restricted through role and ownership checks.
- Login is temporarily blocked after 5 consecutive failed attempts.
- Failed login counters reset after successful authentication.

## 13. Standardized Error Responses

The application uses a consistent error response format.

Example:

```json
{
  "error": {
    "code": "TASK_NOT_FOUND",
    "message": "Task not found"
  }
}
```

Common HTTP status codes:

| Status Code | Description |
|---|---|
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Resource not found |
| 409 | Duplicate username |
| 422 | Request validation error |

## 14. Run Automated Tests

The project uses Pytest and FastAPI TestClient.

Install testing dependencies if required:

```bash
pip install pytest httpx
```

Run all tests:

```bash
pytest -v
```

Run authentication tests:

```bash
pytest tests/test_auth.py -v
```

Run task management tests:

```bash
pytest tests/test_tasks.py -v
```

The test suite covers 15 test cases, including registration, authentication, authorization, task operations, and request validation.

## 15. Data Storage Note

This Day 6 implementation uses in-memory dictionaries for storing users, tasks, failed login attempts, and blocked users.

**Note:** Data is temporary and will be lost when the application restarts. Persistent database storage and Redis-based login tracking can be introduced in the next development phase.

---

## Technology Stack

- Python
- FastAPI
- Pydantic
- JWT (python-jose)
- Passlib / bcrypt
- Python-dotenv
- Pytest
- HTTPX

## Project Status

The Secure Task Manager API includes authentication, authorization, task management, security controls, standardized exception handling, and automated tests.

**Automated Tests:** 15 test cases passed.