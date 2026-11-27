from app.data import store
from app.data.store import tasks
from app.schemas.task import TaskCreate

# create [Post]
def create_task(task_data: TaskCreate, current_user: dict) -> dict:
    """Create a new task and assign it to the logged-in user."""

    # Generate a new task using the current task ID.
    new_task = {
        "id": store.task_id_counter,
        "title": task_data.title,
        "description": task_data.description,
        "priority": task_data.priority,
        "completed": task_data.completed,
        "user_id": current_user["id"]
    }

    # Store the newly created task in memory.
    tasks[store.task_id_counter] = new_task

    # Increment the counter for the next task.
    store.task_id_counter += 1

    return new_task


#  [GET]
def get_tasks(current_user: dict) -> list:
    """Return tasks based on the logged-in user's role."""

    # Admin can view all tasks.
    if current_user["role"] == "admin":
        return list(tasks.values())

    # Normal users can view only their own tasks.
    return [
        task for task in tasks.values()
        if task["user_id"] == current_user["id"]
    ]

def get_task_by_id(task_id: int, current_user: dict) -> dict:
    """Return a task after checking ownership and permissions."""

    # Check whether the requested task exists.
    task = tasks.get(task_id)

    if task is None:
        raise ValueError("Task not found")

    # Allow access to the owner or an admin.
    if (
        task["user_id"] != current_user["id"]
        and current_user["role"] != "admin"
    ):
        raise PermissionError("You are not allowed to access this task")

    return task


def update_task(
    task_id: int,
    task_data: TaskCreate,
    current_user: dict
) -> dict:
    """Update a task after checking ownership and permissions."""

    # Find the requested task.
    task = tasks.get(task_id)

    if task is None:
        raise ValueError("Task not found")

    # Only the task owner or an admin can update it.
    if (
        task["user_id"] != current_user["id"]
        and current_user["role"] != "admin"
    ):
        raise PermissionError("You are not allowed to update this task")

    # Update task details using validated schema data.
    task["title"] = task_data.title
    task["description"] = task_data.description
    task["priority"] = task_data.priority
    task["completed"] = task_data.completed

    return task


def delete_task(task_id: int, current_user: dict) -> dict:
    """Delete a task after checking ownership and permissions."""

    # Find the requested task.
    task = tasks.get(task_id)

    if task is None:
        raise ValueError("Task not found")

    # Only the task owner or an admin can delete it.
    if (
        task["user_id"] != current_user["id"]
        and current_user["role"] != "admin"
    ):
        raise PermissionError("You are not allowed to delete this task")

    # Remove the task from in-memory storage.
    del tasks[task_id]

    return {"message": "Task deleted successfully"}