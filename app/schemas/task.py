
from typing import Optional, Literal

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    """Schema for creating a new task."""

    title: str = Field(min_length=1, max_length=100)
    description: Optional[str] = None

    # Only low, medium and high priorities are allowed.
    priority: Literal["low", "medium", "high"] = "medium"

    # Task is incomplete by default.
    completed: bool = False


class TaskResponse(BaseModel):
    """Schema for returning task information."""

    id: int
    title: str
    description: Optional[str] = None
    priority: Literal["low", "medium", "high"]
    completed: bool
    user_id: int
