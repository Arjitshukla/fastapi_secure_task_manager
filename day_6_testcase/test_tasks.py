
def register_and_login(client, username, email, role="user"):
    """Register a user and return their authentication token."""

    # Register the user.
    client.post(
        "/api/v1/auth/register",
        json={
            "username": username,
            "email": email,
            "password": "StrongPass@123",
            "role": role
        }
    )

    # Login using the registered credentials.
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": username,
            "password": "StrongPass@123"
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


def create_task(client, token, title="Test Task"):
    """Create a task using the supplied user's token."""

    return client.post(
        "/api/v1/tasks/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": title,
            "description": "Task created during testing",
            "priority": "medium",
            "completed": False
        }
    )


def test_user_creates_task(client):
    """Verify that a logged-in user can create a task."""

    token = register_and_login(
        client, "taskuser", "task@example.com"
    )

    response = create_task(client, token)

    assert response.status_code == 201
    assert response.json()["title"] == "Test Task"


def test_user_views_own_tasks(client):
    """Verify that users can view their own tasks."""

    token = register_and_login(
        client, "owner", "owner@example.com"
    )

    # Create a task for the user.
    create_response = create_task(client, token)
    assert create_response.status_code == 201

    # Retrieve the user's task list.
    response = client.get(
        "/api/v1/tasks/",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Test Task"


def test_user_cannot_update_another_users_task(client):
    """Verify that users cannot update tasks owned by others."""

    # Register the task owner.
    owner_token = register_and_login(
        client, "owner1", "owner1@example.com"
    )

    # Create a task belonging to the owner.
    task_response = create_task(client, owner_token)
    task_id = task_response.json()["id"]

    # Register a different user.
    other_token = register_and_login(
        client, "otheruser", "other@example.com"
    )

    # Try updating the owner's task using another user's token.
    response = client.put(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {other_token}"},
        json={
            "title": "Unauthorized Update",
            "description": "Trying to update another user's task",
            "priority": "high",
            "completed": True
        }
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_admin_can_view_another_users_task(client):
    """Verify that admins can access tasks owned by other users."""

    # Register a normal user and create a task.
    user_token = register_and_login(
        client, "normaluser", "normal@example.com"
    )

    task_response = create_task(client, user_token)
    task_id = task_response.json()["id"]

    # Register an admin.
    admin_token = register_and_login(
        client, "adminuser", "admin@example.com", role="admin"
    )

    # Admin accesses the normal user's task.
    response = client.get(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 200
    assert response.json()["id"] == task_id


def test_admin_can_delete_another_users_task(client):
    """Verify that admins can delete tasks owned by other users."""

    # Register a normal user and create a task.
    user_token = register_and_login(
        client, "deleteuser", "delete@example.com"
    )

    task_response = create_task(client, user_token)
    task_id = task_response.json()["id"]

    # Register an admin.
    admin_token = register_and_login(
        client, "deleteadmin", "deleteadmin@example.com", role="admin"
    )

    # Admin deletes the normal user's task.
    response = client.delete(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 200

    # Verify that the deleted task is no longer accessible.
    check_response = client.get(
        f"/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert check_response.status_code == 404


def test_invalid_priority_should_fail_validation(client):
    """Verify that unsupported task priorities return HTTP 422."""

    token = register_and_login(
        client, "priorityuser", "priority@example.com"
    )

    # Try creating a task with an invalid priority.
    response = client.post(
        "/api/v1/tasks/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": "Invalid Priority Task",
            "description": "Testing priority validation",
            "priority": "urgent",
            "completed": False
        }
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_unknown_task_id_returns_404(client):
    """Verify that an unknown task ID returns HTTP 404."""

    token = register_and_login(
        client, "unknownuser", "unknown@example.com"
    )

    # Request a task ID that does not exist.
    response = client.get(
        "/api/v1/tasks/99999",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "TASK_NOT_FOUND"
