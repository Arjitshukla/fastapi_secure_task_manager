from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError

from app.core.security import decode_access_token
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.user import User

# Extract Bearer token manually so missing tokens can return 401.
bearer_scheme = HTTPBearer(auto_error=False)



async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db)
):
    """
    Extract and validate JWT token.
    Return the authenticated user if the token is valid.
    """

     # Reject requests that do not contain an authentication token.
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Missing authentication token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Extract JWT token from the Authorization header.
    token = credentials.credentials

    try:
        # Decode the token and verify its signature and expiry.
        payload = decode_access_token(token)
        

        # Extract user identity and role from JWT payload.
        user_id = payload.get("sub")
        token_role = payload.get("role")

        # Reject tokens without required identity information.
        if user_id is None or token_role is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )

    except JWTError:
        # Reject invalid or expired JWT tokens.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Fetch the authenticated user from PostgreSQL.
    result = await db.execute(
    select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()

    # Reject tokens belonging to missing users.
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    # Verify that the token role matches the current stored role.
    if user.role != token_role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user role in token"
        )

    # Return authenticated user information.
    return {
    "id": user.id,
    "username": user.username,
    "email": user.email,
    "role": user.role,
    "is_active": user.is_active
}
