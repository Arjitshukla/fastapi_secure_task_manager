from typing import Optional, Literal

from pydantic import BaseModel, Field, ConfigDict


class TaskCreate(BaseModel):
    """Validate incoming task creation and update data."""

    title: str = Field(min_length=1, max_length=100)
    description: Optional[str] = None

    # Restrict task priority to supported values.
    priority: Literal["low", "medium", "high"] = "medium"

    # Task status is stored in the PostgreSQL status column.
    status: Literal["pending", "in_progress", "completed"] = "pending"


class TaskResponse(BaseModel):
    """Define the task data returned by the API."""

    # Allow Pydantic to read values directly from SQLAlchemy objects.
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str] = None
    priority: Literal["low", "medium", "high"]
    status: str
    user_id: int
    