"""Order retrieval endpoints — order history, and reloading a single receipt."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import OrderListResponse, OrderRead
from app.services.purchase_service import PurchaseService

router = APIRouter(prefix="/orders", tags=["orders"], dependencies=[Depends(get_current_user)])


def _purchase_service(db: Session) -> PurchaseService:
    return PurchaseService(ProductRepository(db), OrderRepository(db), AuditLogRepository(db))


@router.get("", response_model=OrderListResponse)
def list_my_orders(
    page: int = Query(1, ge=1, description="1-indexed page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page, max 100"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderListResponse:
    """List the current user's own past orders, newest first."""
    service = _purchase_service(db)
    items, page, page_size, total = service.list_orders_for_user(
        user_id=current_user.id, page=page, page_size=page_size
    )
    return OrderListResponse(
        items=[OrderRead.model_validate(item) for item in items],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.get("/{order_id}", response_model=OrderRead)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderRead:
    """Retrieve one of the current user's own past orders."""
    service = _purchase_service(db)
    order = service.get_order_for_user(user_id=current_user.id, order_id=order_id)
    return OrderRead.model_validate(order)
