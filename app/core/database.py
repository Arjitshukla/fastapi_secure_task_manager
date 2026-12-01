import os
from sqlalchemy.orm import DeclarativeBase
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)

# Load environment variables from the .env file.
load_dotenv()

# Read the PostgreSQL connection URL.
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured in .env")


# Read database connection pool settings from environment.
DB_POOL_SIZE = int(os.getenv("DB_POOL_SIZE", "10"))
DB_MAX_OVERFLOW = int(os.getenv("DB_MAX_OVERFLOW", "20"))

# Create an asynchronous PostgreSQL engine with connection pooling.
engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    pool_size=DB_POOL_SIZE,
    max_overflow=DB_MAX_OVERFLOW,
)

# Create a reusable factory for asynchronous database sessions.
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Base class for all SQLAlchemy database models.
class Base(DeclarativeBase):
    pass


# Provide a database session to FastAPI endpoints.
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
