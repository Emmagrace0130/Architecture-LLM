from collections import Counter

from app.compliance.factors import (
    CORRIDOR_LOW_OL_THRESHOLD,
    CORRIDOR_MIN_WIDTH_FT,
    CORRIDOR_MIN_WIDTH_LOW_OL_FT,
    TWO_EXIT_OCCUPANT_LOAD,
    min_exits_for_occupant_load,
)
from app.compliance.occupant_load import (
    occupant_load_breakdown,
    total_occupant_load,
)
from app.compliance.plumbing import required_fixtures
from app.schemas.compliance import (
    CodeReference,
    ComplianceFinding,
    ComplianceReport,
)
from app.schemas.floorplan import GeometryModel, ProjectBrief, SpaceProgram

# Geometry checks we cannot yet perform because the schematic layout has no
# doors, exits, or an egress network (spec section 12, Stage 6 — deferred).
NOT_EVALUATED = [
    "Travel distance to exits (requires exit placement)",
    "Common path of egress travel (requires door/exit placement)",
    "Exit remoteness / separation (requires exit placement)",
    "Dead-end corridor length (requires corridor network)",
    "Door clear width and maneuvering clearance (requires doors)",
    "Fire-resistance ratings and shaft/opening protection",
]

DISCLAIMERS = [
    "Advisory only — not an authoritative code review or approval.",
    "Factors are configurable defaults; confirm against the code edition adopted "
    "by the project's jurisdiction.",
    "Occupant loads use gross/net area approximations from the space program.",
]


def _infer_occupancy_group(brief: ProjectBrief, override: str | None) -> str:
    if override:
        return override.upper()
    if brief.occupancy_candidates:
        return brief.occupancy_candidates[0].upper()
    return "B"


def evaluate(
    brief: ProjectBrief,
    program: SpaceProgram,
    geometry: GeometryModel | None = None,
    occupancy_group: str | None = None,
) -> ComplianceReport:
    group = _infer_occupancy_group(brief, occupancy_group)
    breakdown = occupant_load_breakdown(program)
    total_ol = total_occupant_load(breakdown)

    findings: list[ComplianceFinding] = []

    # --- Occupant load (informational) ---
    findings.append(
        ComplianceFinding(
            id="occupant-load-total",
            category="occupant_load",
            status="info",
            title=f"Building occupant load: {total_ol}",
            detail=f"Aggregated from {len(breakdown)} program spaces.",
            reference=CodeReference(
                section="1004.5",
                description="Occupant load determined by area / factor.",
            ),
            values={"total_occupant_load": total_ol},
        )
    )

    # --- Egress: minimum number of exits for the story ---
    required_exits = min_exits_for_occupant_load(total_ol)
    findings.append(
        ComplianceFinding(
            id="egress-exit-count",
            category="egress",
            status="warning",
            title=f"At least {required_exits} exits required from the story",
            detail=(
                f"Occupant load {total_ol} → minimum {required_exits} exits. "
                "Confirm exits are placed and adequately separated."
            ),
            reference=CodeReference(
                section="1006.3.1",
                description="Minimum number of exits by occupant load.",
            ),
            values={"occupant_load": total_ol, "required_exits": required_exits},
        )
    )

    # --- Egress: spaces that individually require two exits ---
    high_ol_spaces = [b for b in breakdown if b.occupant_load >= TWO_EXIT_OCCUPANT_LOAD]
    if high_ol_spaces:
        names = ", ".join(f"{b.name} ({b.occupant_load})" for b in high_ol_spaces)
        findings.append(
            ComplianceFinding(
                id="egress-two-exit-spaces",
                category="egress",
                status="warning",
                title=f"{len(high_ol_spaces)} space(s) need two exits",
                detail=f"Occupant load ≥ {TWO_EXIT_OCCUPANT_LOAD}: {names}.",
                reference=CodeReference(
                    section="1006.2.1",
                    description="Two exits required above the threshold occupant load.",
                ),
                values={"space_ids": [b.program_id for b in high_ol_spaces]},
            )
        )

    # --- Plumbing fixtures ---
    fixtures = required_fixtures(total_ol, group)
    findings.append(
        ComplianceFinding(
            id="plumbing-fixtures",
            category="plumbing",
            status="info",
            title="Minimum plumbing fixtures",
            detail=(
                f"Occupancy {fixtures.occupancy_group}, OL {total_ol}: "
                f"{fixtures.required_water_closets} water closets, "
                f"{fixtures.required_lavatories} lavatories, "
                f"{fixtures.required_drinking_fountains} drinking fountains, "
                f"{fixtures.required_service_sinks} service sink."
            ),
            reference=fixtures.reference,
            values=fixtures.model_dump(exclude={"reference"}),
        )
    )

    # --- Accessibility (light checks) ---
    findings.append(_accessibility_finding(program, fixtures.required_water_closets))

    # --- Geometry: corridor clear width (uses layout if provided) ---
    if geometry is not None:
        findings.extend(_corridor_width_findings(program, geometry, total_ol))

    summary = Counter(f.status for f in findings)
    return ComplianceReport(
        project_name=brief.project_name,
        jurisdiction=brief.jurisdiction,
        occupancy_group=group,
        total_occupant_load=total_ol,
        occupant_load_breakdown=breakdown,
        findings=findings,
        summary=dict(summary),
        not_evaluated=NOT_EVALUATED,
        disclaimers=DISCLAIMERS,
    )


def _accessibility_finding(program: SpaceProgram, required_wc: int) -> ComplianceFinding:
    any_accessible = any(s.accessible for s in program.spaces)
    if any_accessible:
        return ComplianceFinding(
            id="accessibility-fixtures",
            category="accessibility",
            status="info",
            title="At least one accessible fixture required per type",
            detail=(
                f"Provide at least one accessible water closet and lavatory of the "
                f"{required_wc} required; verify accessible route to marked spaces."
            ),
            reference=CodeReference(
                code_family="ICC A117.1",
                section="—",
                description="Accessible fixtures and route (advisory).",
            ),
        )
    return ComplianceFinding(
        id="accessibility-none-marked",
        category="accessibility",
        status="warning",
        title="No spaces marked accessible",
        detail="No program space is flagged accessible; confirm accessibility scope.",
        reference=CodeReference(
            code_family="ICC A117.1",
            section="—",
            description="Accessible spaces and routes (advisory).",
        ),
    )


def _corridor_width_findings(
    program: SpaceProgram, geometry: GeometryModel, total_ol: int
) -> list[ComplianceFinding]:
    circulation_ids = {
        s.id
        for s in program.spaces
        if (s.department or "").lower() == "circulation"
        or "corridor" in s.name.lower()
    }
    if not circulation_ids:
        return []

    min_required = (
        CORRIDOR_MIN_WIDTH_LOW_OL_FT
        if total_ol < CORRIDOR_LOW_OL_THRESHOLD
        else CORRIDOR_MIN_WIDTH_FT
    )

    findings: list[ComplianceFinding] = []
    for level in geometry.levels:
        for room in level.rooms:
            if room.program_id not in circulation_ids:
                continue
            xs = [p[0] for p in room.boundary]
            ys = [p[1] for p in room.boundary]
            narrow = min(max(xs) - min(xs), max(ys) - min(ys))
            passed = narrow + 1e-6 >= min_required
            findings.append(
                ComplianceFinding(
                    id=f"corridor-width-{room.id}",
                    category="geometry",
                    status="pass" if passed else "fail",
                    title=f"Corridor clear width: {room.name}",
                    detail=(
                        f"Narrowest dimension {narrow:.1f} ft vs required "
                        f"{min_required:.1f} ft ({'ok' if passed else 'too narrow'})."
                    ),
                    reference=CodeReference(
                        section="1020.2",
                        description="Minimum corridor width.",
                    ),
                    values={"width_ft": round(narrow, 2), "required_ft": round(min_required, 2)},
                )
            )
    return findings
