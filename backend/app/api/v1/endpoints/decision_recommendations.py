from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.endpoints.auth import require_role
from app.api.v1.endpoints.demand_forecasts import (
    get_demand_forecasting_predictor,
)
from app.api.v1.endpoints.inventory_optimization import (
    get_inventory_optimization_predictor,
)
from app.core.database import get_db
from app.models.user import UserRole
from app.schemas.decision_intelligence.decision import (
    DecisionIntelligenceResponse,
)
from app.services.decision_intelligence.decision_engine import (
    DecisionEngine,
)

router = APIRouter(
    prefix="/decision-intelligence",
    tags=["Decision Intelligence"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@router.get(
    "/recommendations",
    response_model=DecisionIntelligenceResponse,
)
def get_decision_recommendations(
    db: Session = Depends(get_db),
    inventory_predictor=Depends(get_inventory_optimization_predictor),
    demand_predictor=Depends(get_demand_forecasting_predictor),
):
    return DecisionEngine.generate_recommendations(
        db=db,
        inventory_predictor=inventory_predictor,
        demand_predictor=demand_predictor,
    )
