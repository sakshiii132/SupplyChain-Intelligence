from fastapi import APIRouter, Depends, HTTPException

from app.api.v1.endpoints.auth import require_role
from app.models.user import UserRole
from app.schemas.decision_intelligence.business_impact import (
    BusinessImpactRequest,
    BusinessImpactResponse,
)
from app.schemas.decision_intelligence.comparison import (
    ScenarioComparisonRequest,
    ScenarioComparisonResponse,
)
from app.schemas.decision_intelligence.scenario import (
    ScenarioRequest,
    ScenarioResponse,
)
from app.services.decision_intelligence.business_impact_service import (
    BusinessImpactService,
)
from app.services.decision_intelligence.comparison_service import (
    ScenarioComparisonService,
)
from app.services.decision_intelligence.scenario_service import (
    ScenarioService,
)

router = APIRouter(
    prefix="/decision-intelligence/scenarios",
    tags=["Decision Intelligence & Scenarios"],
    dependencies=[
        Depends(require_role(UserRole.ADMIN, UserRole.ANALYST))
    ],
)


@router.post("/simulate", response_model=ScenarioResponse)
def simulate_scenario(request: ScenarioRequest):
    try:
        return ScenarioService.simulate(request)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc


@router.post("/compare", response_model=ScenarioComparisonResponse)
def compare_scenarios(request: ScenarioComparisonRequest):
    return ScenarioComparisonService.compare(request)


@router.post(
    "/business-impact",
    response_model=BusinessImpactResponse,
)
def analyze_business_impact(request: BusinessImpactRequest):
    return BusinessImpactService.analyze(request)
