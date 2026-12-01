
import pytest
from sqlalchemy import select
from app.core.redis import redis_client
from app.models.user import User
from app.models.task import Task
from app.models.task_history import TaskHistory
from app.schemas.task import TaskCreate
from app.services.task_service import update_task
import httpx
from app.main import app
from app.dependencies.auth import get_current_user
from app.core.database import get_db



@pytest.mark.asyncio
async def test_create_user_and_task(db_session):
    """Verify that a user and task can be created in PostgreSQL."""

    # Create a new user.
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash="hashed_test_password",
    )

    db_session.add(user)
    await db_session.flush()

    # Create a task linked to the newly created user.
    task = Task(
        user_id=user.id,
        title="Complete FastAPI testing",
        description="Test PostgreSQL task creation",
        priority="high",
        status="pending",
    )

    db_session.add(task)
    await db_session.commit()

    # Retrieve both records from PostgreSQL.
    saved_user = await db_session.scalar(
        select(User).where(User.email == "test@example.com")
    )

    saved_task = await db_session.scalar(
        select(Task).where(Task.title == "Complete FastAPI testing")
    )

    # Verify that both records were saved correctly.
    assert saved_user is not None
    assert saved_task is not None
    assert saved_task.user_id == saved_user.id
    assert saved_task.title == "Complete FastAPI testing"



@pytest.mark.asyncio
async def test_retrieve_task_from_db(db_session):
    """Verify that an existing task can be retrieved by its ID."""

    # Create a user first because the task requires a valid owner.
    user = User(
        username="retrieveuser",
        email="retrieve@example.com",
        password_hash="hashed_test_password",
    )

    db_session.add(user)
    await db_session.flush()

    # Create and save a task.
    task = Task(
        user_id=user.id,
        title="Retrieve this task",
        description="Testing task retrieval",
        priority="medium",
        status="pending",
    )

    db_session.add(task)
    await db_session.commit()

    task_id = task.id

    # Retrieve the task using its primary key.
    retrieved_task = await db_session.get(Task, task_id)

    # Verify the retrieved task.
    assert retrieved_task is not None
    assert retrieved_task.id == task_id
    assert retrieved_task.title == "Retrieve this task"
    assert retrieved_task.user_id == user.id



@pytest.mark.asyncio
async def test_update_task(db_session):
    """Verify that an existing task can be updated in PostgreSQL."""

    # Create a user who owns the task.
    user = User(
        username="updateuser",
        email="update@example.com",
        password_hash="hashed_test_password",
    )

    db_session.add(user)
    await db_session.flush()

    # Create the original task.
    task = Task(
        user_id=user.id,
        title="Original task",
        description="Original description",
        priority="low",
        status="pending",
    )

    db_session.add(task)
    await db_session.commit()

    # Update task details.
    task.title = "Updated task"
    task.description = "Updated description"
    task.priority = "high"
    task.status = "completed"

    await db_session.commit()

    # Fetch the updated task from PostgreSQL.
    updated_task = await db_session.get(Task, task.id)

    # Verify the updated values.
    assert updated_task is not None
    assert updated_task.title == "Updated task"
    assert updated_task.description == "Updated description"
    assert updated_task.priority == "high"
    assert updated_task.status == "completed"




@pytest.mark.asyncio
async def test_delete_task(db_session):
    """Verify that a task can be deleted from PostgreSQL."""

    # Create a task owner.
    user = User(
        username="deleteuser",
        email="delete@example.com",
        password_hash="hashed_test_password",
    )

    db_session.add(user)
    await db_session.flush()

    # Create a task.
    task = Task(
        user_id=user.id,
        title="Task to delete",
        description="This task will be deleted",
        priority="medium",
        status="pending",
    )

    db_session.add(task)
    await db_session.commit()

    task_id = task.id

    # Delete the task.
    await db_session.delete(task)
    await db_session.commit()

    # Verify that the task no longer exists.
    deleted_task = await db_session.get(Task, task_id)

    assert deleted_task is None


@pytest.mark.asyncio
async def test_user_cannot_access_another_users_task(db_session):
    """Verify that a normal user cannot access another user's task."""

    # Create two separate users.
    user_a = User(
        username="owner_user",
        email="owner@example.com",
        password_hash="hashed_password",
        role="user",
    )

    user_b = User(
        username="other_user",
        email="other@example.com",
        password_hash="hashed_password",
        role="user",
    )

    db_session.add_all([user_a, user_b])
    await db_session.flush()

    # Create a task owned by User A.
    task = Task(
        user_id=user_a.id,
        title="User A private task",
        description="Only the owner should access this task",
        priority="high",
        status="pending",
    )

    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)

    # Simulate User B as the authenticated user.
    async def override_get_current_user():
        return {
            "id": user_b.id,
            "role": "user",
        }

    # Use the isolated test database session.
    async def override_get_db():
        yield db_session

    # Override authentication and database dependencies.
    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[get_db] = override_get_db

    try:
        transport = httpx.ASGITransport(app=app)

        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:

            # User B tries to access User A's task.
            response = await client.get(
                f"/api/v1/tasks/{task.id}"
            )

        print("STATUS CODE:", response.status_code)
        print("RESPONSE BODY:", response.text)

        # Verify that access is forbidden.
        assert response.status_code == 403

        # Support either the standard FastAPI or custom error format.
        response_data = response.json()

        if "detail" in response_data:
            error_message = response_data["detail"]
        else:
            error_message = response_data["error"]["message"]

        assert error_message == "You are not allowed to access this task"

    finally:
        # Always clear overrides to avoid affecting other tests.
        app.dependency_overrides.clear()




@pytest.mark.asyncio
async def test_admin_can_access_another_users_task(db_session):
    """Verify that an admin can access any user's task."""

    # Create a normal user and an admin.
    normal_user = User(
        username="normal_user_admin_test",
        email="normal_admin_test@example.com",
        password_hash="hashed_password",
        role="user",
    )

    admin_user = User(
        username="admin_user_test",
        email="admin_test@example.com",
        password_hash="hashed_password",
        role="admin",
    )

    db_session.add_all([normal_user, admin_user])
    await db_session.flush()

    # Create a task owned by the normal user.
    task = Task(
        user_id=normal_user.id,
        title="Normal user's task",
        description="Admin should be able to access this task",
        priority="high",
        status="pending",
    )

    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)

    # Simulate an authenticated admin.
    async def override_get_current_user():
        return {
            "id": admin_user.id,
            "role": "admin",
        }

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[get_db] = override_get_db

    try:
        transport = httpx.ASGITransport(app=app)

        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:

            response = await client.get(
                f"/api/v1/tasks/{task.id}"
            )

        print("ADMIN STATUS CODE:", response.status_code)
        print("ADMIN RESPONSE:", response.json())

        assert response.status_code == 200
        assert response.json()["id"] == task.id
        assert response.json()["title"] == "Normal user's task"

    finally:
        app.dependency_overrides.clear()



@pytest.mark.asyncio
async def test_task_history_created_after_status_update(db_session):
    """Verify that status changes create a task history record."""

    from sqlalchemy import select

    # Create a user.
    user = User(
        username="history_user",
        email="history_user@example.com",
        password_hash="hashed_password",
        role="user",
    )

    db_session.add(user)
    await db_session.flush()

    # Create a task with pending status.
    task = Task(
        user_id=user.id,
        title="History test task",
        description="Testing task history",
        priority="medium",
        status="pending",
    )

    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)

    # Simulate the task owner as the authenticated user.
    async def override_get_current_user():
        return {
            "id": user.id,
            "role": "user",
        }

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[get_db] = override_get_db

    try:
        transport = httpx.ASGITransport(app=app)

        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:

            response = await client.put(
                f"/api/v1/tasks/{task.id}",
                json={
                    "title": "History test task",
                    "description": "Testing task history",
                    "priority": "medium",
                    "status": "completed",
                },
            )

        print("HISTORY STATUS CODE:", response.status_code)
        print("HISTORY RESPONSE:", response.json())

        assert response.status_code == 200
        assert response.json()["status"] == "completed"

        # Fetch the history record from PostgreSQL.
        result = await db_session.execute(
            select(TaskHistory).where(
                TaskHistory.task_id == task.id
            )
        )

        history = result.scalar_one_or_none()

        assert history is not None
        assert history.old_status == "pending"
        assert history.new_status == "completed"
        assert history.changed_by == user.id

    finally:
        app.dependency_overrides.clear()



@pytest.mark.asyncio
async def test_transaction_rollback_when_history_insert_fails(db_session):
    """Verify task update is rolled back when history insertion fails."""

    from unittest.mock import AsyncMock, patch

    # Create a user.
    user = User(
        username="rollback_user",
        email="rollback@example.com",
        password_hash="hashed_password",
        role="user",
    )

    db_session.add(user)
    await db_session.flush()

    # Create a task with pending status.
    task = Task(
        user_id=user.id,
        title="Rollback test task",
        description="Testing transaction rollback",
        priority="medium",
        status="pending",
    )

    db_session.add(task)
    await db_session.commit()
    await db_session.refresh(task)

    # Simulate the authenticated task owner.
    current_user = {
        "id": user.id,
        "role": "user",
    }

    # Force history insertion to fail.
    with patch(
        "app.services.task_service.task_repository.add_task_history",
        new_callable=AsyncMock,
        side_effect=Exception("Simulated history insertion failure"),
    ):
        with pytest.raises(Exception, match="Simulated history insertion failure"):
            await update_task(
                task_id=task.id,
                task_data=TaskCreate(
                    title="Updated rollback task",
                    description="This update should be rolled back",
                    priority="high",
                    status="completed",
                ),
                current_user=current_user,
                db=db_session,
            )

    # Refresh the task from PostgreSQL after rollback.
    await db_session.refresh(task)

    # Original values must remain unchanged.
    assert task.title == "Rollback test task"
    assert task.priority == "medium"
    assert task.status == "pending"




@pytest.mark.asyncio
async def test_pagination_returns_correct_page(db_session):
    """Verify pagination returns the expected number of tasks."""

    user = User(
        username="pagination_user",
        email="pagination@example.com",
        password_hash="hashed_password",
        role="user",
    )

    db_session.add(user)
    await db_session.flush()

    # Create five tasks for the same user.
    for number in range(1, 6):
        db_session.add(
            Task(
                user_id=user.id,
                title=f"Pagination Task {number}",
                description="Testing pagination",
                priority="medium",
                status="pending",
            )
        )

    await db_session.commit()

    async def override_get_current_user():
        return {"id": user.id, "role": "user"}

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_current_user] = override_get_current_user
    app.dependency_overrides[get_db] = override_get_db

    # Pagination cache keys must be cleared before the test.
    cache_keys = [
        f"tasks:user:{user.id}:role:user:page:{page}:size:2"
        for page in (1, 2, 3)
    ]

    try:
        for key in cache_keys:
            await redis_client.delete(key)

        transport = httpx.ASGITransport(app=app)

        async with httpx.AsyncClient(
            transport=transport,
            base_url="http://test",
        ) as client:

            page_1 = await client.get(
                "/api/v1/tasks/?page=1&page_size=2"
            )

            page_2 = await client.get(
                "/api/v1/tasks/?page=2&page_size=2"
            )

            page_3 = await client.get(
                "/api/v1/tasks/?page=3&page_size=2"
            )

        assert page_1.status_code == 200
        assert page_2.status_code == 200
        assert page_3.status_code == 200

        assert len(page_1.json()["items"]) == 2
        assert len(page_2.json()["items"]) == 2
        assert len(page_3.json()["items"]) == 1

        assert page_1.json()["total"] == 5
        assert page_2.json()["total"] == 5
        assert page_3.json()["total"] == 5

        assert page_1.json()["page"] == 1
        assert page_2.json()["page"] == 2
        assert page_3.json()["page"] == 3

        # Ensure different pages contain different task IDs.
        ids_1 = {item["id"] for item in page_1.json()["items"]}
        ids_2 = {item["id"] for item in page_2.json()["items"]}
        ids_3 = {item["id"] for item in page_3.json()["items"]}

        assert ids_1.isdisjoint(ids_2)
        assert ids_1.isdisjoint(ids_3)
        assert ids_2.isdisjoint(ids_3)

    finally:
        for key in cache_keys:
            await redis_client.delete(key)

        app.dependency_overrides.clear()
