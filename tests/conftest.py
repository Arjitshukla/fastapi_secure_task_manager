
import os

import pytest_asyncio
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.database import Base

# Import models so SQLAlchemy registers all tables and relationships.
from app.models.user import User
from app.models.task import Task
from app.models.task_history import TaskHistory


load_dotenv()

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise ValueError("TEST_DATABASE_URL is not configured")


@pytest_asyncio.fixture
async def db_session():
    """Create an isolated database session for each test."""

    test_engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
    )

    # Create tables in the separate test database.
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    TestSessionLocal = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with TestSessionLocal() as session:
        yield session

    # Remove test tables and close database connections.
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)

    await test_engine.dispose()
