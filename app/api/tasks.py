from fastapi import APIRouter, Depends, status,HTTPException

from app.schemas.task import TaskCreate, TaskResponse
from app.dependencies.auth import get_current_user
from app.services.task_service import create_task,get_task_by_id,get_tasks,update_task,delete_task


# Create router for task-related endpoints.
router = APIRouter(prefix="/tasks", tags=["Tasks Api EndPoints"])



# POST – Create taskGET 
@router.post("/",response_model=TaskResponse,status_code=status.HTTP_201_CREATED)
async def create_new_task(
    task_data: TaskCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new task for the authenticated user."""

    # Call service function to create and store the task.
    return create_task(task_data, current_user)



# GET – Get all tasks
@router.get( "/",response_model=list[TaskResponse],status_code=status.HTTP_200_OK)
async def get_all_tasks(
    current_user: dict = Depends(get_current_user)
):
    """Return tasks based on the authenticated user's role."""

    # Service handles user ownership and admin permissions.
    return get_tasks(current_user)



# GET – Get task by ID
@router.get( "/{task_id}",response_model=TaskResponse,status_code=status.HTTP_200_OK)
async def get_single_task(
    task_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Return a single task after checking user permissions."""

    try:
        # Fetch task through the service layer.
        return get_task_by_id(task_id, current_user)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

    except PermissionError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )



# PUT – Update task
@router.put("/{task_id}",response_model=TaskResponse,status_code=status.HTTP_200_OK)
async def update_existing_task(
    task_id: int,
    task_data: TaskCreate,
    current_user: dict = Depends(get_current_user)
):
    """Update an existing task after checking permissions."""

    try:
        # Service checks task ownership and updates its details.
        return update_task(task_id, task_data, current_user)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

    except PermissionError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )


# DELETE – Delete task
@router.delete("/{task_id}",status_code=status.HTTP_200_OK)
async def delete_existing_task(
    task_id: int,
    current_user: dict = Depends(get_current_user)
):
    """Delete a task after checking ownership and permissions."""

    try:
        # Service checks ownership and deletes the task.
        return delete_task(task_id, current_user)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error)
        )

    except PermissionError as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(error)
        )