from sqlalchemy.ext.asyncio import AsyncSession
import json
from app.core.redis import redis_client
from app.core.config import CACHE_TTL_SECONDS
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskResponse
from app.models.task_history import TaskHistory
from app.repositories import task_repository


# Remove all cached task pages for a specific user.
async def invalidate_task_cache(user_id: int):
    pattern = f"tasks:user:{user_id}:*"

    # SCAN safely finds matching keys without blocking Redis.
    async for key in redis_client.scan_iter(match=pattern):
        await redis_client.delete(key)



# Create a task and assign it to the authenticated user.
async def create_task(
    task_data: TaskCreate,
    current_user: dict,
    db: AsyncSession
):
    new_task = Task(
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        status=task_data.status,
        user_id=current_user["id"]
    )
    created_task = await task_repository.create_task(db, new_task)

    # Remove cached task pages after successful database creation.
    await invalidate_task_cache(current_user["id"])

    return created_task



# Retrieve tasks according to the user's role.
async def get_tasks(
    current_user: dict,
    db: AsyncSession,
    page: int = 1,
    page_size: int = 10
):
    # Identify the requester and pagination details in the cache key.
    # Keep cache separate for each user, role, and pagination request.
    cache_key = (
        f"tasks:user:{current_user['id']}:"
        f"role:{current_user['role']}:"
        f"page:{page}:size:{page_size}"
)    

    # Check Redis before querying PostgreSQL.
    cached_tasks = await redis_client.get(cache_key)
    print("Cache Key:", cache_key)
    print("Cached Data Found:", cached_tasks is not None)

    if cached_tasks:
        print("CACHE HIT")
        return json.loads(cached_tasks)

    print("CACHE MISS")
    # Calculate the number of records to skip for the requested page.
    skip = (page - 1) * page_size

    user_id = None

    # Admin can see all tasks; normal users can see only their own.
    if current_user["role"] != "admin":
        user_id = current_user["id"]
    print("Fetching tasks from PostgreSQL")
    tasks, total = await task_repository.get_tasks(
        db=db,
        user_id=user_id,
        skip=skip,
        limit=page_size
    )
    # Convert SQLAlchemy objects into JSON-compatible dictionaries.
    task_items = [
        TaskResponse.model_validate(task).model_dump(mode="json")
        for task in tasks
    ]

    response = {
        "items": task_items,
        "page": page,
        "page_size": page_size,
        "total": total
    }

    # Save the PostgreSQL result in Redis for the configured TTL.
    await redis_client.set(
        cache_key,
        json.dumps(response, default=str),
        ex=CACHE_TTL_SECONDS
    )
    return response




# Retrieve one task with ownership validation.
async def get_task_by_id(
    task_id: int,
    current_user: dict,
    db: AsyncSession
):
    task = await task_repository.get_task_by_id(db, task_id)

    if task is None:
        raise ValueError("Task not found")

    # Only the owner or an admin can access the task.
    if (
        task.user_id != current_user["id"]
        and current_user["role"] != "admin"
    ):
        raise PermissionError("You are not allowed to access this task")

    return task


# Update an existing task after permission validation.

# Update task and record its status change in one transaction.
async def update_task(
    task_id: int,
    task_data: TaskCreate,
    current_user: dict,
    db: AsyncSession
):
    task = await get_task_by_id(task_id, current_user, db)

    # Store the task owner's ID before updating.
    task_owner_id = task.user_id

    # Store the old status before modifying the task.
    old_status = task.status

    try:
        task.title = task_data.title
        task.description = task_data.description
        task.priority = task_data.priority
        task.status = task_data.status

        # Create history only when the task status changes.
        if old_status != task.status:
            history = TaskHistory(
                task_id=task.id,
                changed_by=current_user["id"], 
                # for demostrate one rollback case.
                # changed_by=-1,  
                old_status=old_status,
                new_status=task.status
            )

            await task_repository.add_task_history(db, history)

        # Commit task update and history together.
        updated_task = await task_repository.update_task(db, task)

        # Clear the owner's cached task pages after successful commit.
        await invalidate_task_cache(task_owner_id)

        # If an admin updated another user's task, clear admin's cache too.
        if current_user["role"] == "admin":
            await invalidate_task_cache(current_user["id"])

        return updated_task

    except Exception:
        # Roll back all uncommitted changes if something fails.
        await db.rollback()
        raise



# Delete an existing task after permission validation.
async def delete_task(
    task_id: int,
    current_user: dict,
    db: AsyncSession
):
    task = await get_task_by_id(task_id, current_user, db)

    # Store the task owner's ID before deletion.
    task_owner_id = task.user_id

    # Delete the task from PostgreSQL.
    await task_repository.delete_task(db, task)

    # Clear the owner's cached task pages after successful deletion.
    await invalidate_task_cache(task_owner_id)

    # Admin's task list also needs fresh data.
    if current_user["role"] == "admin":
        await invalidate_task_cache(current_user["id"])

    return {"message": "Task deleted successfully"}