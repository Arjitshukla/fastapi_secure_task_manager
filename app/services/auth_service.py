from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.data import store

from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import hash_password, verify_password, create_access_token 
# to generate JWT TOken 
from datetime import datetime, timedelta, timezone
from app.core.config import (
    ACCESS_TOKEN_EXPIRE_SECONDS,
    MAX_FAILED_LOGIN_ATTEMPTS,
    LOGIN_BLOCK_DURATION_SECONDS
)



async def register_user(
    user_data: UserCreate,
    db: AsyncSession
) -> dict:
    """
    Register a new user in PostgreSQL.
    Store only the hashed password.
    """

    # Check whether the username already exists.
    result = await db.execute(
        select(User).where(User.username == user_data.username)
    )
    if result.scalar_one_or_none():
        raise ValueError("Username already exists")

    # Check whether the email is already registered.
    result = await db.execute(
        select(User).where(User.email == str(user_data.email))
    )
    if result.scalar_one_or_none():
        raise ValueError("Email already exists")

    # Hash the password before saving it.
    password_hash = hash_password(user_data.password)

    # Create a new SQLAlchemy user object.
    new_user = User(
        username=user_data.username,
        email=str(user_data.email),
        password_hash=password_hash,
        role=user_data.role
    )

    # Save the user in PostgreSQL.
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    # Return safe user information without the password hash.
    return {
        "id": new_user.id,
        "username": new_user.username,
        "email": new_user.email,
        "role": new_user.role
    }


async def authenticate_user(
    username: str,
    password: str,
    db: AsyncSession
):
    """
    Verify username and password using PostgreSQL user records.
    Return the user if credentials are valid.
    """

    # Find the user by username in PostgreSQL.
    result = await db.execute(
        select(User).where(User.username == username)
    )
    user = result.scalar_one_or_none()

    # Return None if the username does not exist.
    if user is None:
        return None

    # Verify the password against the stored password hash.
    if verify_password(password, user.password_hash):
        return user

    return None



async def login_user(
    username: str,
    password: str,
    db: AsyncSession
) -> dict:
    """
    Authenticate user and generate JWT.
    Apply temporary blocking after repeated failed attempts.
    """

    # Check whether the username is currently blocked.
    blocked_until = store.blocked_users.get(username)

    if blocked_until:
        current_time = datetime.now(timezone.utc)

        if current_time < blocked_until:
            raise ValueError("Too many failed attempts. Try again later.")

        # Remove expired block and reset failed attempts.
        store.blocked_users.pop(username, None)
        store.failed_login_attempts.pop(username, None)

    # Verify credentials using PostgreSQL.
    user = await authenticate_user(username, password, db)

    if user is None:
        # Increase the failed login counter.
        attempts = store.failed_login_attempts.get(username, 0) + 1
        store.failed_login_attempts[username] = attempts

        if attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
            store.blocked_users[username] = (
                datetime.now(timezone.utc)
                + timedelta(seconds=LOGIN_BLOCK_DURATION_SECONDS)
            )

            raise ValueError("Too many failed attempts. Try again later.")

        raise ValueError("Invalid username or password")

    # Reset failed attempts after successful login.
    store.failed_login_attempts.pop(username, None)
    store.blocked_users.pop(username, None)

    # Generate JWT using the database user's ID and role.
    access_token = create_access_token(
        user_id=user.id,
        role=user.role
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_SECONDS
    }
