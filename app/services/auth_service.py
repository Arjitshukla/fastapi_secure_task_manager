
from app.data.store import users
from app.data import store
from app.schemas.user import UserCreate
from app.core.security import hash_password, verify_password, create_access_token 
# to generate JWT TOken 
from datetime import datetime, timedelta, timezone
from app.core.config import (
    ACCESS_TOKEN_EXPIRE_SECONDS,
    MAX_FAILED_LOGIN_ATTEMPTS,
    LOGIN_BLOCK_DURATION_SECONDS
)


def register_user(user_data: UserCreate) -> dict:
    """
    Register a new user after checking username uniqueness.
    Store only the hashed password, never the plain password.
    """

    # Check whether the username is already registered.
    for existing_user in users.values():
        if existing_user["username"] == user_data.username:
            raise ValueError("Username already exists")

    # Generate a secure hash of the user's password.
    password_hash = hash_password(user_data.password)

    # Create a new user record.
    new_user = {
        "id": store.user_id_counter,
        "username": user_data.username,
        "email": str(user_data.email),
        "password_hash": password_hash,
        "role": user_data.role
    }

    # Store the user using their unique ID.
    users[store.user_id_counter] = new_user

    # Increment the counter for the next user.
    store.user_id_counter += 1
    

    # Return safe user information without the password hash.
    return {
        "id": new_user["id"],
        "username": new_user["username"],
        "email": new_user["email"],
        "role": new_user["role"]
    }


def authenticate_user(username: str, password: str):
    """
    Verify username and password during login.
    Return the user if credentials are valid, otherwise None.
    """

    # Find the registered user by username.
    for user in users.values():
        if user["username"] == username:

            # Verify the provided password against the stored hash.
            if verify_password(password, user["password_hash"]):
                return user

            # Password does not match.
            return None

    # Username was not found.
    return None


def login_user(username: str, password: str) -> dict:
    """
    Authenticate user and generate an access token.
    Apply temporary blocking after repeated failed attempts.
    """

    # Get the block expiry time for this username.
    blocked_until = store.blocked_users.get(username)

    # Check whether the username is currently blocked.
    if blocked_until:
        current_time = datetime.now(timezone.utc)

        if current_time < blocked_until:
            raise ValueError("Too many failed attempts. Try again later.")

        # Remove expired block and reset failed attempts.
        store.blocked_users.pop(username, None)
        store.failed_login_attempts.pop(username, None)

    # Verify the user's login credentials.
    user = authenticate_user(username, password)

    # Handle incorrect credentials.
    if user is None:

        # Increase the failed login counter.
        attempts = store.failed_login_attempts.get(username, 0) + 1
        store.failed_login_attempts[username] = attempts
        # Display current failed login attempts in the terminal.
        print(f"Failed attempts for {username}: {attempts}")

        # Block login after 5 failed attempts.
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

    # Generate JWT using user ID and role.
    access_token = create_access_token(
        user_id=user["id"],
        role=user["role"]
    )

    # Return authentication details.
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_SECONDS
    }