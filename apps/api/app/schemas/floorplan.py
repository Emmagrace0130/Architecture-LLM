from pydantic import BaseModel, Field

# --- Stage 1: Project Brief ---


class ProjectBrief(BaseModel):
    project_name: str
    jurisdiction: str | None = None
    building_type: str
    occupancy_candidates: list[str] = Field(default_factory=list)
    stories: int = 1
    target_area_sf: float
    construction_type_candidate: str | None = None
    program: list[str] = Field(default_factory=list)
    site_constraints: list[str] = Field(default_factory=list)
    design_preferences: list[str] = Field(default_factory=list)


# --- Stage 2: Space Program ---


class SpaceRequirement(BaseModel):
    id: str
    name: str
    count: int = 1
    target_area_sf: float
    min_width_ft: float | None = None
    occupancy: str | None = None
    accessible: bool = False
    department: str | None = None


class SpaceProgram(BaseModel):
    spaces: list[SpaceRequirement]


# --- Stage 3: Adjacency Graph ---


class AdjacencyRelationship(BaseModel):
    source: str
    target: str
    type: str = "direct"  # direct | near | separated
    weight: float = 1.0


class AdjacencyGraph(BaseModel):
    relationships: list[AdjacencyRelationship]


# --- Stage 5: Geometry Model ---


class Room(BaseModel):
    id: str
    program_id: str
    name: str
    boundary: list[list[float]]  # [[x,y], ...] closed polygon, feet
    area_sf: float
    department: str | None = None


class Level(BaseModel):
    id: str
    elevation: float = 0.0
    rooms: list[Room]


class GeometryModel(BaseModel):
    units: str = "feet"
    footprint: list[list[float]]  # bounding rectangle
    levels: list[Level]


# --- Stage 6 (lite): Validation ---


class ValidationWarning(BaseModel):
    room_id: str | None = None
    program_id: str | None = None
    severity: str  # info | warning | error
    check: str
    message: str


class LayoutValidation(BaseModel):
    ok: bool
    warnings: list[ValidationWarning]
    total_area_sf: float
    target_area_sf: float


# --- Request / response wrappers ---


class GenerateProgramRequest(BaseModel):
    brief: ProjectBrief


class GenerateAdjacencyRequest(BaseModel):
    brief: ProjectBrief
    program: SpaceProgram


class GenerateLayoutRequest(BaseModel):
    program: SpaceProgram
    adjacency: AdjacencyGraph | None = None
    aspect_ratio: float = 1.5  # footprint width : height


class LayoutResponse(BaseModel):
    geometry: GeometryModel
    validation: LayoutValidation
    svg: str
