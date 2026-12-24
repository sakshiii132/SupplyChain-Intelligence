import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.decision_recommendations import (
    router as decision_recommendations_router,
)
from app.api.v1.endpoints.decision_scenarios import router as decision_scenarios_router
from app.api.v1.endpoints.demand_forecasts import router as demand_forecasts_router
from app.api.v1.endpoints.dispatch_explainability import (
    router as dispatch_explainability_router,
)
from app.api.v1.endpoints.dispatch_predictions import router as dispatch_predictions_router
from app.api.v1.endpoints.explainability import router as explainability_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.inventory import router as inventory_router
from app.api.v1.endpoints.inventory_optimization import (
    router as inventory_optimization_router,
)
from app.api.v1.endpoints.monitoring import router as monitoring_router
from app.api.v1.endpoints.products import router as products_router
from app.api.v1.endpoints.supplier_deliveries import router as supplier_deliveries_router
from app.api.v1.endpoints.suppliers import router as suppliers_router
from app.api.v1.endpoints.users import router as users_router
from app.api.v1.endpoints.warehouses import router as warehouses_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.rate_limit import limiter
from app.core.security_headers import SecurityHeadersMiddleware

settings = get_settings()
configure_logging()

logger = logging.getLogger(__name__)

is_production = settings.app_env.strip().lower() == "production"

docs_url = None if is_production else "/docs"
redoc_url = None if is_production else "/redoc"
openapi_url = None if is_production else "/openapi.json"


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s", settings.app_name)
    yield
    logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Predictive and prescriptive supply chain intelligence platform.",
    debug=settings.debug,
    lifespan=lifespan,
    docs_url=docs_url,
    redoc_url=redoc_url,
    openapi_url=openapi_url,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.add_middleware(SecurityHeadersMiddleware)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(health_router, prefix="/api/v1")
app.include_router(products_router, prefix="/api/v1")
app.include_router(warehouses_router, prefix="/api/v1")
app.include_router(suppliers_router, prefix="/api/v1")
app.include_router(supplier_deliveries_router, prefix="/api/v1")
app.include_router(inventory_router, prefix="/api/v1")
app.include_router(inventory_optimization_router, prefix="/api/v1")
app.include_router(monitoring_router, prefix="/api/v1")
app.include_router(dispatch_predictions_router, prefix="/api/v1")
app.include_router(demand_forecasts_router, prefix="/api/v1")
app.include_router(decision_scenarios_router, prefix="/api/v1")
app.include_router(decision_recommendations_router, prefix="/api/v1")
app.include_router(explainability_router, prefix="/api/v1")
app.include_router(dispatch_explainability_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "message": "Welcome to SupplyChain Intelligence",
        "status": "running",
        "docs": docs_url,
    }

