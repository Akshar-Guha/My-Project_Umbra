from fastapi import HTTPException, status


class UmbraException(Exception):
    """Base exception class for all custom exceptions in the Umbra Platform."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


# --- HTTP Exceptions ---


class NotFoundException(HTTPException):
    """Raised when a requested resource is not found."""

    def __init__(self, detail: str = "Resource not found"):
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class UnauthorizedException(HTTPException):
    """Raised for authentication failures."""

    def __init__(self, detail: str = "Could not validate credentials"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )


class ForbiddenException(HTTPException):
    """Raised when a user does not have permission to perform an action."""

    def __init__(
        self, detail: str = "You do not have permission to perform this action"
    ):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class BadRequestException(HTTPException):
    """Raised for malformed requests or validation errors."""

    def __init__(self, detail: str = "Bad Request"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


class ConflictException(HTTPException):
    """Raised when an attempt to create a resource fails because it already exists."""

    def __init__(self, detail: str = "Resource conflict or already exists"):
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)


# --- Service and Internal Exceptions ---


class DatabaseException(UmbraException):
    """Raised for database-related errors."""

    def __init__(self, message: str = "A database error occurred"):
        super().__init__(message)


class ServiceConnectionException(UmbraException):
    """Raised when a connection to an external service fails."""

    def __init__(
        self, service_name: str, message: str = "Could not connect to service"
    ):
        full_message = f"{message}: {service_name}"
        super().__init__(full_message)


class ConfigurationException(UmbraException):
    """Raised when there is a misconfiguration in the application."""

    def __init__(self, message: str = "A configuration error occurred"):
        super().__init__(message)
