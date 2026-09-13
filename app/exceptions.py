"""
Domain exceptions raised by the service layer.

Routers never catch these directly — a global handler in main.py translates each one
into a structured JSON response with the right HTTP status code, in one place.
"""


class DomainError(Exception):
    """Base class for all business-rule errors raised by the service layer."""


class NotFoundError(DomainError):
    """Raised when a requested resource does not exist."""


class InvalidCredentialsError(DomainError):
    """Raised when login credentials are missing or incorrect."""
