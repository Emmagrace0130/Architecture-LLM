from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.floorplan.generate import generate_adjacency, generate_space_program
from app.floorplan.solver import solve_layout
from app.floorplan.svg import render_svg
from app.floorplan.validate import validate_layout
from app.schemas.floorplan import (
    AdjacencyGraph,
    GenerateAdjacencyRequest,
    GenerateLayoutRequest,
    GenerateProgramRequest,
    LayoutResponse,
    SpaceProgram,
)

router = APIRouter(prefix="/api/v1/floorplan", tags=["floorplan"])


@router.post("/program/generate", response_model=SpaceProgram)
async def program_generate(
    request: GenerateProgramRequest, settings: Settings = Depends(get_settings)
) -> SpaceProgram:
    return await generate_space_program(request.brief, settings)


@router.post("/adjacency/generate", response_model=AdjacencyGraph)
async def adjacency_generate(
    request: GenerateAdjacencyRequest, settings: Settings = Depends(get_settings)
) -> AdjacencyGraph:
    return await generate_adjacency(request.brief, request.program, settings)


@router.post("/layout/generate", response_model=LayoutResponse)
async def layout_generate(request: GenerateLayoutRequest) -> LayoutResponse:
    # Deterministic — no LLM call. Geometry is solved, then validated.
    geometry = solve_layout(request.program, aspect_ratio=request.aspect_ratio)
    validation = validate_layout(geometry, request.program)
    svg = render_svg(geometry)
    return LayoutResponse(geometry=geometry, validation=validation, svg=svg)
