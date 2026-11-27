from fastapi.responses import JSONResponse
from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError


def create_error_response(
    status_code: int,
    error_code: str,
    message: str
):
    """Create a standardized API error response."""

    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": error_code,
                "message": message
            }
        }
    )



async def http_exception_handler(request: Request, exc: HTTPException):
    """Convert HTTP exceptions into the standard error format."""

    # Map HTTP status codes to application error codes.
    error_codes = {
        401: "INVALID_TOKEN",
        403: "FORBIDDEN",
        404: "TASK_NOT_FOUND",
        409: "DUPLICATE_USERNAME",
    }

    error_code = error_codes.get(exc.status_code, "HTTP_ERROR")
    message = str(exc.detail)

    # Use specific codes for different authentication failures.
    if exc.status_code == 401:
        if message == "Invalid username or password":
            error_code = "INVALID_CREDENTIALS"
        elif message == "Missing authentication token":
            error_code = "MISSING_TOKEN"

    # Return the standardized error response.
    return create_error_response(
        exc.status_code,
        error_code,
        message
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    """Handle invalid request data with a standard 422 response."""

    return create_error_response(
        422,
        "VALIDATION_ERROR",
        "Invalid request data."
    )