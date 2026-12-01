
from fastapi import APIRouter, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.user import UserCreate, UserResponse
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.auth_service import register_user, login_user
from app.dependencies.auth import get_current_user
from fastapi import Depends


# Create a router for authentication-related endpoints.
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def register(data: UserCreate,db: AsyncSession = Depends(get_db)):
    """Register a new user."""

    try:
        # Call the service layer to register the user.
        new_user = await register_user(data, db)
        return new_user

    except ValueError as error:
        # Return HTTP 409 when the username already exists.
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)

async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Authenticate a user and return an access token."""

    try:
        # Verify credentials and generate JWT.
        token_data = await login_user(
        username=data.username,
        password=data.password,
        db=db
)
        return token_data

    except ValueError as error:
        # Return HTTP 401 for invalid credentials.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
            headers={"WWW-Authenticate": "Bearer"}
        )



@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK
)
async def get_my_profile(
    current_user: dict = Depends(get_current_user)
):
    """Return the profile of the currently authenticated user."""

    # Return only safe user information.
    # Never expose the stored password hash.
    return {
        "id": current_user["id"],
        "username": current_user["username"],
        "email": current_user["email"],
        "role": current_user["role"]
    }
