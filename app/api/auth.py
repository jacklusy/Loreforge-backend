"""Authentication endpoints."""
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, TokenResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    """Validate credentials and return a JWT access token."""
    service = AuthService(UserRepository(db), AuditLogRepository(db))
    client_ip = request.client.host if request.client else None
    token = service.login(email=payload.email, password=payload.password, ip_address=client_ip)
    return TokenResponse(access_token=token)
