"""Response schema for a user's own account-activity feed."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditLogRead(BaseModel):
    """One account-activity entry, as shown to the user it belongs to.

    Deliberately omits the raw metadata blob — it's an internal storage detail,
    not something to expose verbatim over the API.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    event_type: str
    ip_address: str | None
    created_at: datetime
