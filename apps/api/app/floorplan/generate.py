import json
import re

from app.core.config import Settings
from app.llm.ollama_client import OllamaClient
from app.schemas.floorplan import (
    AdjacencyGraph,
    ProjectBrief,
    SpaceProgram,
)

_PROGRAM_SYSTEM = """You are an architectural space programmer. Given a project
brief, produce a realistic room/space program.

Return ONLY a JSON object of this exact shape:
{"spaces": [
  {"id": "kebab-case-id", "name": "Human Name", "count": 1,
   "target_area_sf": 200, "min_width_ft": 10, "occupancy": "short label",
   "accessible": true, "department": "public|clinical|staff|support|..."}
]}

Rules:
- ids are unique, lowercase, kebab-case.
- Cover circulation (corridors), restrooms, and required support spaces.
- Sum of target_area_sf * count should be roughly the brief target area
  (allow ~15-25% for circulation/walls).
- Do not include site or exterior spaces."""

_ADJACENCY_SYSTEM = """You are an architectural planner. Given a space program,
produce an adjacency graph describing which spaces should be near each other.

Return ONLY a JSON object of this exact shape:
{"relationships": [
  {"source": "space-id", "target": "space-id", "type": "direct|near|separated",
   "weight": 1.0}
]}

Rules:
- Only use ids that appear in the program.
- "direct" = must be adjacent/connected; "near" = close; "separated" = keep apart.
- weight in [0,1] indicates importance. Keep it to the meaningful relationships."""


def _extract_json(text: str) -> dict:
    """Parse a JSON object from an LLM response, tolerating stray prose/fences."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in model output: {text[:200]}")
    return json.loads(match.group(0))


async def generate_space_program(
    brief: ProjectBrief, settings: Settings
) -> SpaceProgram:
    messages = [
        {"role": "system", "content": _PROGRAM_SYSTEM},
        {"role": "user", "content": brief.model_dump_json()},
    ]
    client = OllamaClient(settings)
    try:
        raw = await client.chat(messages, json_format=True, temperature=0.2)
    finally:
        await client.aclose()
    return SpaceProgram.model_validate(_extract_json(raw))


async def generate_adjacency(
    brief: ProjectBrief, program: SpaceProgram, settings: Settings
) -> AdjacencyGraph:
    payload = {
        "building_type": brief.building_type,
        "spaces": [{"id": s.id, "name": s.name} for s in program.spaces],
    }
    messages = [
        {"role": "system", "content": _ADJACENCY_SYSTEM},
        {"role": "user", "content": json.dumps(payload)},
    ]
    client = OllamaClient(settings)
    try:
        raw = await client.chat(messages, json_format=True, temperature=0.2)
    finally:
        await client.aclose()

    graph = AdjacencyGraph.model_validate(_extract_json(raw))
    # Drop relationships that reference unknown ids (model can hallucinate).
    ids = {s.id for s in program.spaces}
    graph.relationships = [
        r for r in graph.relationships if r.source in ids and r.target in ids
    ]
    return graph
