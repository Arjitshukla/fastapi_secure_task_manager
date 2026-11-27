
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.data import store


@pytest.fixture
def client():
    """Create a fresh test client and reset in-memory storage."""

    # Reset users, tasks and ID counters before each test.
    store.users.clear()
    store.tasks.clear()
    store.failed_login_attempts.clear()
    store.blocked_users.clear()

    store.user_id_counter = 1
    store.task_id_counter = 1

    # Provide the FastAPI test client.
    return TestClient(app)



