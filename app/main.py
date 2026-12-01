from fastapi import FastAPI
from app.api.auth import router as auth_router
from app.api.tasks import router as tasks_router
from app.core.config import APP_NAME, APP_VERSION
from contextlib import asynccontextmanager
from app.core.redis import check_redis_connection, redis_client
from fastapi.exceptions import RequestValidationError

from app.core.errors import (http_exception_handler,validation_exception_handler)
from fastapi import HTTPException


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Verify Redis connectivity when the application starts.
    is_connected = await check_redis_connection()
    print(f"Redis connected: {is_connected}")

    yield

    # Close Redis connection when the application shuts down.
    await redis_client.aclose()

# Initialize the FastAPI application.
app = FastAPI(
    title=APP_NAME,
    description="A secure task management API",
    version=APP_VERSION,
    lifespan=lifespan
)



# Register global handler for HTTP exceptions.
app.add_exception_handler(
    HTTPException,
    http_exception_handler
)

# Register global handler for request validation errors.
app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler
)




# Register authentication routes with the API version prefix.
app.include_router(
    auth_router,
    prefix="/api/v1"
)

# Register task management endpoints under API v1.
app.include_router(tasks_router, prefix="/api/v1")



@app.get("/")
async def home():
    """Return a welcome message for the API."""
    return {
        "message": "Secure Task Manager API is running"
    }
