from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "SupplyChain Intelligence",
        "version": "0.1.0",
    }
