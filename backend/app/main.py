
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.inventory import router as inventory_router
from app.api.v1.endpoints.monitoring import router as monitoring_router
from app.api.v1.endpoints.products import router as products_router
from app.api.v1.endpoints.supplier_deliveries import router as supplier_deliveries_router
from app.api.v1.endpoints.suppliers import router as suppliers_router
from app.api.v1.endpoints.warehouses import router as warehouses_router
from app.core.config import get_settings
from app.core.logging import configure_logging

settings = get_settings()
configure_logging()

logger = logging.getLogger(__name__)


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
)

app.include_router(health_router, prefix="/api/v1")
app.include_router(products_router, prefix="/api/v1")
app.include_router(warehouses_router, prefix="/api/v1")
app.include_router(suppliers_router, prefix="/api/v1")
app.include_router(supplier_deliveries_router, prefix="/api/v1")
app.include_router(inventory_router, prefix="/api/v1")
app.include_router(monitoring_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "message": "Welcome to SupplyChain Intelligence",
        "status": "running",
        "docs": "/docs",
    }





