
from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.core.database import Base


class TaskHistory(Base):
    # Define the database table name.
    __tablename__ = "task_history"

    # Primary key for each history record.
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Connect history record to its task.
    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id"),
        nullable=False,
        index=True,
    )

    # User who changed the task status.
    changed_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
    )

    # Store previous and updated task statuses.
    old_status: Mapped[str | None] = mapped_column(String(30), nullable=True)
    new_status: Mapped[str] = mapped_column(String(30), nullable=False)

    # Automatically record when the change happened.
    changed_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    # Relationship with the Task model.
    task = relationship("Task", back_populates="history")
