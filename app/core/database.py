import os
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)
from sqlalchemy.orm import DeclarativeBase

# Load environment variables from the .env file.
load_dotenv()

# Read the PostgreSQL connection URL.
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured in .env")

# Create an asynchronous PostgreSQL engine.
engine = create_async_engine(
    DATABASE_URL,
    echo=True,  # Display SQL queries in the terminal during development.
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
