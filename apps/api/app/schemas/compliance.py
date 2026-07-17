from pydantic import BaseModel, Field

from app.schemas.floorplan import GeometryModel, ProjectBrief, SpaceProgram


class CodeReference(BaseModel):
    """A traceable basis for a finding. 'modeled_on' = the section whose rule
    this calculation follows; values must be confirmed against the adopted code."""

    code_family: str = "IBC"
    section: str
    description: str


class ComplianceFinding(BaseModel):
    id: str
    category: str  # occupant_load | egress | plumbing | accessibility | geometry
    status: str  # pass | fail | warning | not_evaluated
    title: str
    detail: str
    reference: CodeReference | None = None
    values: dict = Field(default_factory=dict)


class OccupantLoadItem(BaseModel):
    program_id: str
    name: str
    factor_key: str
    factor_sf_per_occupant: float
    area_sf: float
    occupant_load: int


class ComplianceReport(BaseModel):
    project_name: str
    jurisdiction: str | None = None
    occupancy_group: str
    total_occupant_load: int
    occupant_load_breakdown: list[OccupantLoadItem]
    findings: list[ComplianceFinding]
    summary: dict[str, int]  # counts by status
    not_evaluated: list[str]
    disclaimers: list[str]


class EvaluateComplianceRequest(BaseModel):
    brief: ProjectBrief
    program: SpaceProgram
    geometry: GeometryModel | None = None
    occupancy_group: str | None = None  # override; else inferred from brief


# --- Individual tool endpoints (spec section 15) ---


class OccupantLoadRequest(BaseModel):
    area_sf: float
    factor_sf_per_occupant: float


class OccupantLoadResponse(BaseModel):
    area_sf: float
    factor_sf_per_occupant: float
    occupant_load: int


class PlumbingRequest(BaseModel):
    occupant_load: int
    occupancy_group: str = "B"


class PlumbingResponse(BaseModel):
    occupancy_group: str
    occupant_load: int
    required_water_closets: int
    required_lavatories: int
    required_drinking_fountains: int
    required_service_sinks: int
    reference: CodeReference
