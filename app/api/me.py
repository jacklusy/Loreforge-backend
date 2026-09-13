"""Current-user profile endpoints: account info, password change, recent activity."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.user_repository import UserRepository
from app.schemas.audit_log import AuditLogRead
from app.schemas.user import ChangePasswordRequest, UserRead
from app.services.profile_service import ProfileService

router = APIRouter(prefix="/me", tags=["me"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=UserRead)
def get_my_profile(current_user: User = Depends(get_current_user)) -> UserRead:
    """Return the current user's own account info."""
    return UserRead.model_validate(current_user)


@router.put("/password", status_code=204)
def change_my_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Change the current user's password, given their current one."""
    service = ProfileService(UserRepository(db), AuditLogRepository(db))
    service.change_password(
        user_id=current_user.id,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )


@router.get("/activity", response_model=list[AuditLogRead])
def get_my_activity(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[AuditLogRead]:
    """Return the current user's most recent account activity (logins, purchases)."""
    entries = AuditLogRepository(db).list_for_user(current_user.id)
    return [AuditLogRead.model_validate(entry) for entry in entries]
