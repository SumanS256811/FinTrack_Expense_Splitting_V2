class ApplicationError(Exception):
    """Base exception for application domain errors."""
    pass


class AuthorizationError(ApplicationError):
    """Raised when a user is not authorized to perform an action."""
    pass


class ValidationError(ApplicationError):
    """Raised when input data fails validation."""
    pass
