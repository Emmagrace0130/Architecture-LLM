"""Deterministic geometry checks (spec section 12, Stage 6 — lite subset).

Full code/egress/accessibility validation is Phase 5 (compliance engine). This
covers the geometry-level checks the solver can be held to right now.
"""
from app.schemas.floorplan import (
    GeometryModel,
    LayoutValidation,
    SpaceProgram,
    ValidationWarning,
)


def _room_bbox(boundary: list[list[float]]) -> tuple[float, float]:
    xs = [p[0] for p in boundary]
    ys = [p[1] for p in boundary]
    return (max(xs) - min(xs), max(ys) - min(ys))


def validate_layout(
    geometry: GeometryModel, program: SpaceProgram
) -> LayoutValidation:
    min_width = {s.id: s.min_width_ft for s in program.spaces}
    target_by_id = {s.id: s.target_area_sf for s in program.spaces}

    warnings: list[ValidationWarning] = []
    total_area = 0.0

    for level in geometry.levels:
        for room in level.rooms:
            total_area += room.area_sf
            w, h = _room_bbox(room.boundary)
            narrow = min(w, h)

            req_width = min_width.get(room.program_id)
            if req_width and narrow + 1e-6 < req_width:
                warnings.append(
                    ValidationWarning(
                        room_id=room.id,
                        program_id=room.program_id,
                        severity="warning",
                        check="min_width",
                        message=(
                            f"{room.name}: narrowest dimension {narrow:.1f} ft is "
                            f"below required {req_width:.1f} ft."
                        ),
                    )
                )

            # Flag slivers regardless of an explicit min width.
            if narrow > 0 and max(w, h) / narrow > 4.0:
                warnings.append(
                    ValidationWarning(
                        room_id=room.id,
                        program_id=room.program_id,
                        severity="info",
                        check="aspect_ratio",
                        message=f"{room.name}: aspect ratio {max(w, h) / narrow:.1f}:1 is sliver-like.",
                    )
                )

            target = target_by_id.get(room.program_id)
            if target:
                err = abs(room.area_sf - target) / target
                if err > 0.25:
                    warnings.append(
                        ValidationWarning(
                            room_id=room.id,
                            program_id=room.program_id,
                            severity="info",
                            check="area_error",
                            message=(
                                f"{room.name}: area {room.area_sf:.0f} sf differs "
                                f"{err * 100:.0f}% from target {target:.0f} sf."
                            ),
                        )
                    )

    target_total = sum(s.target_area_sf * max(1, s.count) for s in program.spaces)
    ok = not any(w.severity == "error" for w in warnings)
    return LayoutValidation(
        ok=ok,
        warnings=warnings,
        total_area_sf=round(total_area, 1),
        target_area_sf=round(target_total, 1),
    )
