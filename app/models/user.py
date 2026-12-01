
from sqlalchemy import String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func

from app.core.database import Base


class User(Base):
    # Define the PostgreSQL table name.
    __tablename__ = "users"

    # Primary key: uniquely identifies each user.
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # User's unique username and email.
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)

    # Store the hashed password, never the plain password.
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    # Optional phone number for the user.
    phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )

    # User role: user or admin.
    role: Mapped[str] = mapped_column(String(20), default="user")

    # Indicates whether the account is active.
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Automatically stores the creation timestamp.
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
     # One user can have multiple tasks.
    tasks = relationship("Task", back_populates="user")