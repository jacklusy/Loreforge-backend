"""Product listing and detail endpoints. Every route here requires authentication."""
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.product import Location
from app.models.user import User
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import OrderRead
from app.schemas.product import ProductListResponse, ProductRead
from app.services.product_service import ProductService
from app.services.purchase_service import PurchaseService

router = APIRouter(
    prefix="/products", tags=["products"], dependencies=[Depends(get_current_user)]
)


@router.get("", response_model=ProductListResponse)
def list_products(
    page: int = Query(1, ge=1, description="1-indexed page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page, max 100"),
    location: Location | None = Query(None, description="Filter by location: JO or SA"),
    search: str | None = Query(None, max_length=100, description="Match title or description"),
    sort: str = Query(
        "default", description="default | price_asc | price_desc | title_asc"
    ),
    db: Session = Depends(get_db),
) -> ProductListResponse:
    """List products, paginated, searchable, and optionally filtered by location."""
    service = ProductService(ProductRepository(db))
    items, page, page_size, total = service.list_products(
        page=page, page_size=page_size, location=location, search=search, sort=sort
    )
    return ProductListResponse(
        items=[ProductRead.model_validate(item) for item in items],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, db: Session = Depends(get_db)) -> ProductRead:
    """Retrieve one product's details."""
    service = ProductService(ProductRepository(db))
    product = service.get_product(product_id)
    return ProductRead.model_validate(product)


@router.post("/{product_id}/buy", response_model=OrderRead, status_code=201)
def buy_product(
    product_id: int,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderRead:
    """Buy exactly one product and return the resulting order as a receipt."""
    service = PurchaseService(ProductRepository(db), OrderRepository(db), AuditLogRepository(db))
    client_ip = request.client.host if request.client else None
    order = service.buy_product(user_id=current_user.id, product_id=product_id, ip_address=client_ip)
    return OrderRead.model_validate(order)
