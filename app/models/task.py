
from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.core.database import Base


class Task(Base):
    # Define the database table name.
    __tablename__ = "tasks"

    # Primary key for each task.
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Foreign key connects each task to its owner.
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    # Task information.
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Task priority and current status.
    priority: Mapped[str] = mapped_column(String(20), default="medium")
    status: Mapped[str] = mapped_column(String(30), default="pending")

    # Automatically manage creation and update timestamps.
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    # One task can have multiple history records.
    history = relationship(
        "TaskHistory",
        back_populates="task",
        cascade="all, delete-orphan",
    )
    # Relationship with the User model.
    user = relationship("User", back_populates="tasks")

