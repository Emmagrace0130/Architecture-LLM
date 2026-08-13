import json
import re

from app.core.config import Settings
from app.llm.ollama_client import OllamaClient
from app.schemas.floorplan import (
    AdjacencyGraph,
    ConversationTurnResult,
    DesignRequirements,
    ProjectBrief,
    SpaceProgram,
)

_BRIEF_SYSTEM = """You are an architectural intake assistant. Given a free-text
project description (and optionally some already-known facts), produce a
ProjectBrief.

Return ONLY a JSON object of this exact shape:
{"project_name": "string", "jurisdiction": "string or null",
 "building_type": "string", "occupancy_candidates": ["string"],
 "stories": 1, "target_area_sf": 8500,
 "construction_type_candidate": "string or null",
 "program": ["string"], "site_constraints": ["string"],
 "design_preferences": ["string"]}

Rules:
- Infer reasonable defaults for anything the prompt doesn't state (e.g. a
  plausible target_area_sf and occupancy_candidates from building_type and
  program); never leave building_type or target_area_sf empty.
- known_facts (if given) describe an existing project and take priority over
  guesses, unless the prompt explicitly asks to change one of them."""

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


_CONVERSATION_SYSTEM = """You are an architectural intake assistant running a
multi-turn conversation with a client about ONE evolving building design. You
are given the full conversation history, the currently-known structured
requirements (from earlier turns), and the client's newest message. Decide
what to do next and return ONLY a JSON object of this exact shape:

{"action": "ask" or "generate",
 "question": "string or null",
 "requirements": {
   "project_name": "string", "jurisdiction": "string or null",
   "building_type": "string", "occupancy_candidates": ["string"],
   "stories": 1, "target_area_sf": 1500,
   "construction_type_candidate": "string or null",
   "program": ["string"], "site_constraints": ["string"],
   "design_preferences": ["string"],
   "bedrooms": null, "bathrooms": null, "garage": null,
   "garage_spaces": null, "dedicated_dining_room": null,
   "kitchen_island": null, "kitchen_island_seating": null,
   "open_concept_kitchen_living": null,
   "primary_bedroom_on_first_floor": null, "walk_in_closets": null,
   "pantry": null, "laundry": "room, closet, or null",
   "front_porch": null, "rear_porch": null, "deck": null,
   "balcony": null, "office": null, "bonus_room": null,
   "special_requirements": ["string"]
 }}

Rules for "requirements":
- ALWAYS return the full merged requirements object, not a diff: start from
  the currently-known requirements given to you, then apply whatever the
  newest message adds or changes. Never drop or null-out a field the client
  already answered in an earlier turn just because this turn doesn't mention
  it again.
- Only overwrite an existing value when the client's newest message clearly
  states a change to that specific thing.
- Leave a field null if it is genuinely unknown; do not guess a boolean
  (e.g. garage) into true/false just to fill it in — that is exactly what
  "ask" is for. Numeric/text fields that must always stay populated
  (building_type, target_area_sf, project_name) may use a reasonable default
  if the client never states one.
- Any field already non-null/non-empty in the currently-known requirements
  you were given is ALREADY KNOWN — including when it was seeded from
  existing project data, not from the conversation itself. Never ask about a
  field that already has a value; only ask about fields that are null.

Rules for "action":
- Ask about core sizing facts FIRST, before any other unknown: bedrooms,
  bathrooms, stories, and target area. Do not ask about garage/dining/island/
  porches/etc. while any of these core facts are still unknown.
- Count how many messages with role "assistant" already appear in the
  conversation history you were given. Once core sizing facts are known: if
  that count is 0, you may return "ask" ONE time about at most one or two of
  the extras below. If that count is 1 or more, you MUST return "generate"
  regardless of how many extras are still unknown — leave them null and let
  defaults fill in. Never ask more than one follow-up question in an entire
  conversation.
- The extras (choose at most one or two, only on that single allowed "ask"):
  garage and garage spaces, dedicated dining room, kitchen island and island
  seating, open-concept kitchen/living, primary bedroom location/floor,
  walk-in closets, pantry, laundry room vs. closet, front porch, rear porch,
  deck, balcony, office, bonus room, mechanical room, preferred overall
  arrangement. Do not invent other questions.
- Do not interrogate the client. If enough is known to produce a reasonable
  floor plan (bedrooms/bathrooms/stories/target area/building type are known,
  and at most a couple of the extras remain unknown), return
  "action": "generate" and let defaults fill the rest.
- If the newest message is clearly a request to change or regenerate an
  EXISTING design (e.g. "make the primary bedroom bigger", "I don't like this
  kitchen", "give me another version", "separate the bedrooms more") rather
  than an answer to your last question, return "action": "generate"
  immediately, folding the requested change into "requirements" — do not ask
  a clarifying question first unless the request is genuinely ambiguous
  about which existing element to change.
- When action is "generate", "question" must be null. When action is "ask",
  "question" must be a single short, conversational, non-technical question
  (as if a human designer were asking) and must not restate information
  already known.
- When action is "ask", still return your best-effort merged "requirements"
  (don't wait for the question to be answered to record what you already
  know)."""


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


async def extract_brief_from_prompt(
    prompt: str, settings: Settings, *, known_facts: dict | None = None
) -> ProjectBrief:
    user_content = (
        prompt
        if not known_facts
        else json.dumps({"prompt": prompt, "known_facts": known_facts})
    )
    messages = [
        {"role": "system", "content": _BRIEF_SYSTEM},
        {"role": "user", "content": user_content},
    ]
    client = OllamaClient(settings)
    try:
        raw = await client.chat(messages, json_format=True, temperature=0.2)
    finally:
        await client.aclose()
    return ProjectBrief.model_validate(_extract_json(raw))


async def advance_conversation(
    messages: list[dict],
    requirements: dict,
    user_message: str,
    settings: Settings,
) -> ConversationTurnResult:
    payload = {
        "history": messages,
        "requirements": requirements,
        "new_message": user_message,
    }
    llm_messages = [
        {"role": "system", "content": _CONVERSATION_SYSTEM},
        {"role": "user", "content": json.dumps(payload)},
    ]
    client = OllamaClient(settings)
    try:
        raw = await client.chat(llm_messages, json_format=True, temperature=0.2)
    finally:
        await client.aclose()
    return ConversationTurnResult.model_validate(_extract_json(raw))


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
