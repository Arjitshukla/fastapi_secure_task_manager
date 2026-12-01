import os
from dotenv import load_dotenv

# Load environment variables from the project root .env file.
load_dotenv()

# Application configuration settings.
APP_NAME = "Secure Task Manager"
APP_VERSION = "1.0.0"
DEBUG = True

# JWT configuration.
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")

# JWT token validity in seconds (30 minutes).
ACCESS_TOKEN_EXPIRE_SECONDS = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_SECONDS", "1800")
)

# Maximum allowed consecutive failed login attempts.
MAX_FAILED_LOGIN_ATTEMPTS = 5

# Temporarily block login for 15 minutes after 5 failures.
LOGIN_BLOCK_DURATION_SECONDS = 900

# Stop application startup if SECRET_KEY is missing.
if not SECRET_KEY:
    raise ValueError("SECRET_KEY is missing from environment variables")



# Redis connection URL and cache expiration time.
REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://localhost:6379/0"
)

CACHE_TTL_SECONDS = int(
    os.getenv("CACHE_TTL_SECONDS", "300")
)