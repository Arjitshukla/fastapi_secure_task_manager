
from sqlalchemy import select,func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.task_history import TaskHistory
from app.models.task import Task


# Create a new task in PostgreSQL.
async def create_task(db: AsyncSession, task: Task):
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


async def get_tasks(
    db: AsyncSession,
    user_id: int | None = None,
    skip: int = 0,
    limit: int = 10
):
    # Build the base query with optional user filtering.
    query = select(Task)
    count_query = select(func.count(Task.id))

    if user_id is not None:
        query = query.where(Task.user_id == user_id)
        count_query = count_query.where(Task.user_id == user_id)

    # Count matching records without fetching all task objects.
    total_result = await db.execute(count_query)
    total = total_result.scalar_one()

    # Fetch only the requested page from the database.
    query = query.order_by(Task.id).offset(skip).limit(limit)

    result = await db.execute(query)
    tasks = result.scalars().all()

    return tasks, total


# Fetch a single task by its ID.
async def get_task_by_id(db: AsyncSession, task_id: int):
    result = await db.execute(
        select(Task).where(Task.id == task_id)
    )
    return result.scalar_one_or_none()


# Update an existing task in PostgreSQL.
async def update_task(db: AsyncSession, task: Task):
    await db.commit()
    await db.refresh(task)
    return task


# Delete a task from PostgreSQL.
async def delete_task(db: AsyncSession, task: Task):
    await db.delete(task)
    await db.commit()


# Add task history to the current database transaction.
async def add_task_history(db: AsyncSession, history: TaskHistory):
    db.add(history)
