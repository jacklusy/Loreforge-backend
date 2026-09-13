"""AuditLog ORM model — a lightweight, queryable record of security-relevant events."""
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AuditLog(Base):
    """
    One security-relevant event: a login attempt or a purchase.

    `user_id` is nullable because a failed login for an unknown email has no user
    to attach to, but the attempt is still worth recording. `metadata_json` holds a
    small amount of event-specific context (e.g. the product bought, or the email
    address a failed login attempt used) as a JSON string — deliberately not a
    separate table per event type, since the shape is small and heterogeneous.
    """

    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
    metadata_json: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
