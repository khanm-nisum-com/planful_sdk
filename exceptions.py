# planful_sdk/exceptions.py

class PlanfulError(Exception):
    """Base exception for all Planful SDK errors."""
    pass


class PlanfulAPIError(PlanfulError):
    """Raised when the Planful API returns an error response."""

    def __init__(self, status_code, message, details=None):
        self.status_code = status_code
        self.message = message
        self.details = details
        super().__init__(self.__str__())

    def __str__(self):
        base = f"Planful API Error ({self.status_code}): {self.message}"
        if self.details:
            return f"{base} | Details: {self.details}"
        return base

# Following classes are to segment exact error types and are used in http.py for error handling based on status codes.
class AuthenticationError(PlanfulAPIError):
    """401 / 403 errors."""
    pass


class NotFoundError(PlanfulAPIError):
    """404 errors."""
    pass


class RateLimitError(PlanfulAPIError):
    """429 errors."""
    pass


class ServerError(PlanfulAPIError):
    """5xx errors."""
    pass
