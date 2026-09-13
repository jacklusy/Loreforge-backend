"""FastAPI application entrypoint: app factory, middleware, and router registration."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.auth import router as auth_router
from app.api.me import router as me_router
from app.api.orders import router as orders_router
from app.api.products import router as products_router
from app.core.config import get_settings
from app.exceptions import DomainError, InvalidCredentialsError, NotFoundError

settings = get_settings()

app = FastAPI(title=settings.app_name)
app.include_router(auth_router)
app.include_router(products_router)
app.include_router(orders_router)
app.include_router(me_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(NotFoundError)
def handle_not_found(request: Request, exc: NotFoundError) -> JSONResponse:
    """Translate a missing-resource domain error into a 404 JSON response."""
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(InvalidCredentialsError)
def handle_invalid_credentials(request: Request, exc: InvalidCredentialsError) -> JSONResponse:
    """Translate a failed-login domain error into a 401 JSON response."""
    return JSONResponse(status_code=401, content={"detail": str(exc)})


@app.exception_handler(DomainError)
def handle_domain_error(request: Request, exc: DomainError) -> JSONResponse:
    """Fallback for any other business-rule violation: a 400 JSON response."""
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Liveness check used by Docker/monitoring and manual smoke tests."""
    return {"status": "ok"}
