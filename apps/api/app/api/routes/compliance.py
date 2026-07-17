from fastapi import APIRouter

from app.compliance.engine import evaluate
from app.compliance.occupant_load import occupant_load
from app.compliance.plumbing import required_fixtures
from app.schemas.compliance import (
    ComplianceReport,
    EvaluateComplianceRequest,
    OccupantLoadRequest,
    OccupantLoadResponse,
    PlumbingRequest,
    PlumbingResponse,
)

router = APIRouter(prefix="/api/v1/compliance", tags=["compliance"])


@router.post("/evaluate", response_model=ComplianceReport)
def evaluate_compliance(request: EvaluateComplianceRequest) -> ComplianceReport:
    return evaluate(
        request.brief,
        request.program,
        geometry=request.geometry,
        occupancy_group=request.occupancy_group,
    )


# --- Individual deterministic tools (spec section 15) ---


@router.post("/occupant-load", response_model=OccupantLoadResponse)
def calc_occupant_load(request: OccupantLoadRequest) -> OccupantLoadResponse:
    ol = occupant_load(request.area_sf, request.factor_sf_per_occupant)
    return OccupantLoadResponse(
        area_sf=request.area_sf,
        factor_sf_per_occupant=request.factor_sf_per_occupant,
        occupant_load=ol,
    )


@router.post("/plumbing-fixtures", response_model=PlumbingResponse)
def calc_plumbing(request: PlumbingRequest) -> PlumbingResponse:
    return required_fixtures(request.occupant_load, request.occupancy_group)
