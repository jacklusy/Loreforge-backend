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
    """Raised when the request's auth token itself is missing, invalid, or expired.

    Deliberately distinct from InvalidInputError below: the frontend treats a 401
    from this exception as "your session is gone" and force-logs-out. Reusing it
    for something like "you typed your current password wrong while changing it"
    would incorrectly trigger that same forced logout on an otherwise-valid
    session.
    """


class InvalidInputError(DomainError):
    """Raised when otherwise well-formed input fails a business rule that isn't
    about the request's auth token — e.g. an incorrect current-password
    confirmation. Maps to 400 via the DomainError fallback handler."""
