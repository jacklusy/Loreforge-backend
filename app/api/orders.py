"""Order retrieval endpoints — lets a client reload a receipt (e.g. after a refresh)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import OrderRead
from app.services.purchase_service import PurchaseService

router = APIRouter(prefix="/orders", tags=["orders"], dependencies=[Depends(get_current_user)])


@router.get("/{order_id}", response_model=OrderRead)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderRead:
    """Retrieve one of the current user's own past orders."""
    service = PurchaseService(ProductRepository(db), OrderRepository(db))
    order = service.get_order_for_user(user_id=current_user.id, order_id=order_id)
    return OrderRead.model_validate(order)
