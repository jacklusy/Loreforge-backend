"""Data access for AuditLog records."""
import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


class AuditLogRepository:
    """Encapsulates every query and write against the audit_logs table."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def record(
        self,
        *,
        event_type: str,
        user_id: int | None = None,
        ip_address: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> AuditLog:
        """Persist one audit log entry."""
        entry = AuditLog(
            user_id=user_id,
            event_type=event_type,
            ip_address=ip_address,
            metadata_json=json.dumps(metadata) if metadata else None,
        )
        self._db.add(entry)
        self._db.commit()
        self._db.refresh(entry)
        return entry

    def list_for_user(self, user_id: int, *, limit: int = 20) -> list[AuditLog]:
        """Return a user's most recent audit log entries, newest first."""
        return list(
            self._db.execute(
                select(AuditLog)
                .where(AuditLog.user_id == user_id)
                .order_by(AuditLog.created_at.desc())
                .limit(limit)
            ).scalars()
        )
