"""
Custom exception classes for the Umbra Educational Data Platform.

These exceptions provide structured error handling across all microservices.
"""


class UmbraException(Exception):
    """Base exception class for all Umbra platform errors."""

    def __init__(self, message: str = "An error occurred in the Umbra platform"):
        self.message = message
        super().__init__(self.message)


class ConfigurationException(UmbraException):
    """Exception raised for configuration-related errors."""

    def __init__(self, message: str = "Configuration error occurred"):
        super().__init__(message)


class DatabaseException(UmbraException):
    """Exception raised for database-related errors."""

    def __init__(self, message: str = "Database error occurred"):
        super().__init__(message)


class AuthenticationException(UmbraException):
    """Exception raised for authentication-related errors."""

    def __init__(self, message: str = "Authentication error occurred"):
        super().__init__(message)


class ValidationException(UmbraException):
    """Exception raised for data validation errors."""

    def __init__(self, message: str = "Validation error occurred"):
        super().__init__(message)


class ResourceNotFoundError(UmbraException):
    """Exception raised when a requested resource is not found."""

    def __init__(self, resource_type: str, resource_id: str = None):
        if resource_id:
            message = f"{resource_type} with ID '{resource_id}' not found"
        else:
            message = f"{resource_type} not found"
        super().__init__(message)


class BusinessLogicError(UmbraException):
    """Exception raised for business logic violations."""

    def __init__(self, message: str = "Business logic error occurred"):
        super().__init__(message)
