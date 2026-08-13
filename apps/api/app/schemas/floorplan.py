import re
from typing import Literal

from pydantic import BaseModel, Field, field_validator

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


# --- Conversational intake: accumulated/merged requirements across turns ---


class DesignRequirements(BaseModel):
    project_name: str = "Untitled Project"
    jurisdiction: str | None = None
    building_type: str = "Single-Family Residential"
    occupancy_candidates: list[str] = Field(default_factory=list)
    stories: int = 1
    target_area_sf: float = 1500.0
    construction_type_candidate: str | None = None
    program: list[str] = Field(default_factory=list)
    site_constraints: list[str] = Field(default_factory=list)
    design_preferences: list[str] = Field(default_factory=list)

    # Section-5 follow-up items. Optional so "unknown" is representable
    # distinctly from "no" — the model should only fill these in once asked.
    bedrooms: int | None = None
    bathrooms: float | None = None
    garage: bool | None = None
    garage_spaces: int | None = None
    dedicated_dining_room: bool | None = None
    kitchen_island: bool | None = None
    kitchen_island_seating: bool | None = None
    open_concept_kitchen_living: bool | None = None
    primary_bedroom_on_first_floor: bool | None = None
    walk_in_closets: bool | None = None
    pantry: bool | None = None
    laundry: str | None = None  # "room" | "closet" | null
    front_porch: bool | None = None
    rear_porch: bool | None = None
    deck: bool | None = None
    balcony: bool | None = None
    office: bool | None = None
    bonus_room: bool | None = None
    special_requirements: list[str] = Field(default_factory=list)

    # The LLM is instructed to always populate these, but json_format mode
    # doesn't strictly enforce that — coerce an explicit null/0/"" back to
    # the field's default rather than failing validation.
    @field_validator("project_name", "building_type", mode="before")
    @classmethod
    def _default_str(cls, v, info):
        return v or cls.model_fields[info.field_name].default

    # The model sometimes stuffs a descriptive string (e.g. "2 car") into a
    # boolean field instead of a plain true/false — coerce leniently rather
    # than failing the whole turn on a minor shape mismatch.
    @field_validator(
        "garage",
        "dedicated_dining_room",
        "kitchen_island",
        "kitchen_island_seating",
        "open_concept_kitchen_living",
        "primary_bedroom_on_first_floor",
        "walk_in_closets",
        "pantry",
        "front_porch",
        "rear_porch",
        "deck",
        "balcony",
        "office",
        "bonus_room",
        mode="before",
    )
    @classmethod
    def _lenient_bool(cls, v):
        if v is None or isinstance(v, bool):
            return v
        if isinstance(v, (int, float)):
            return bool(v)
        if isinstance(v, str):
            return v.strip().lower() not in ("", "false", "no", "none", "null")
        return bool(v)

    # Similarly, garage_spaces/bedrooms/bathrooms can arrive as descriptive
    # strings ("2 car", "2.5") instead of plain numbers.
    @field_validator("garage_spaces", "bedrooms", mode="before")
    @classmethod
    def _lenient_int(cls, v):
        if v is None or isinstance(v, int):
            return v
        if isinstance(v, str):
            match = re.search(r"\d+", v)
            return int(match.group()) if match else None
        return int(v)

    @field_validator("bathrooms", mode="before")
    @classmethod
    def _lenient_float(cls, v):
        if v is None or isinstance(v, (int, float)):
            return v
        if isinstance(v, str):
            match = re.search(r"\d+(\.\d+)?", v)
            return float(match.group()) if match else None
        return float(v)

    @field_validator("stories", mode="before")
    @classmethod
    def _default_stories(cls, v):
        return v or 1

    @field_validator("target_area_sf", mode="before")
    @classmethod
    def _default_target_area(cls, v):
        return v or 1500.0

    def to_brief(self) -> ProjectBrief:
        """Project this superset down to a ProjectBrief so
        generate_space_program/generate_adjacency need no changes — the
        section-5 extras get folded into program/design_preferences."""
        extra_program = []
        if self.bedrooms:
            extra_program.append(f"{self.bedrooms} bedrooms")
        if self.bathrooms:
            extra_program.append(f"{self.bathrooms} bathrooms")
        if self.garage:
            extra_program.append(f"garage ({self.garage_spaces or 1} car)")
        if self.dedicated_dining_room:
            extra_program.append("dedicated dining room")
        if self.office:
            extra_program.append("office")
        if self.bonus_room:
            extra_program.append("bonus room")

        preferences = list(self.design_preferences)
        if self.kitchen_island:
            preferences.append(
                "kitchen island"
                + (" with seating" if self.kitchen_island_seating else "")
            )
        if self.open_concept_kitchen_living:
            preferences.append("open-concept kitchen/living area")
        if self.primary_bedroom_on_first_floor:
            preferences.append("primary bedroom on first floor")
        if self.walk_in_closets:
            preferences.append("walk-in closets")
        if self.pantry:
            preferences.append("pantry")
        if self.laundry:
            preferences.append(f"laundry {self.laundry}")
        if self.front_porch:
            preferences.append("front porch")
        if self.rear_porch:
            preferences.append("rear porch")
        if self.deck:
            preferences.append("rear deck")
        if self.balcony:
            preferences.append("balcony")
        preferences.extend(self.special_requirements)

        return ProjectBrief(
            project_name=self.project_name,
            jurisdiction=self.jurisdiction,
            building_type=self.building_type,
            occupancy_candidates=self.occupancy_candidates,
            stories=self.stories,
            target_area_sf=self.target_area_sf,
            construction_type_candidate=self.construction_type_candidate,
            program=[*self.program, *extra_program],
            site_constraints=self.site_constraints,
            design_preferences=preferences,
        )


class ConversationTurnResult(BaseModel):
    action: Literal["ask", "generate"]
    question: str | None = None
    requirements: DesignRequirements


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
