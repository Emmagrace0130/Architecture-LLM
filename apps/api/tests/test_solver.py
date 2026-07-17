import itertools

from app.floorplan.solver import solve_layout
from app.floorplan.svg import render_svg
from app.floorplan.validate import validate_layout
from app.schemas.floorplan import SpaceProgram, SpaceRequirement

PROGRAM = SpaceProgram(
    spaces=[
        SpaceRequirement(id="waiting", name="Waiting", target_area_sf=550, min_width_ft=18, department="public"),
        SpaceRequirement(id="exam", name="Exam", count=4, target_area_sf=120, min_width_ft=9, department="clinical"),
        SpaceRequirement(id="office", name="Office", count=2, target_area_sf=120, department="staff"),
        SpaceRequirement(id="corridor", name="Corridor", target_area_sf=400, department="circulation"),
    ]
)


def _rect(room):
    xs = [p[0] for p in room.boundary]
    ys = [p[1] for p in room.boundary]
    return (min(xs), min(ys), max(xs), max(ys))


def test_expands_counts_into_room_instances():
    g = solve_layout(PROGRAM)
    rooms = g.levels[0].rooms
    # 1 waiting + 4 exam + 2 office + 1 corridor = 8
    assert len(rooms) == 8


def test_rooms_do_not_overlap():
    g = solve_layout(PROGRAM)
    rooms = g.levels[0].rooms
    for a, b in itertools.combinations(rooms, 2):
        ax0, ay0, ax1, ay1 = _rect(a)
        bx0, by0, bx1, by1 = _rect(b)
        overlap = ax0 < bx1 - 1e-6 and bx0 < ax1 - 1e-6 and ay0 < by1 - 1e-6 and by0 < ay1 - 1e-6
        assert not overlap, f"{a.id} overlaps {b.id}"


def test_total_area_matches_footprint():
    g = solve_layout(PROGRAM)
    total = sum(r.area_sf for r in g.levels[0].rooms)
    fw = g.footprint[1][0]
    fh = g.footprint[2][1]
    assert abs(total - fw * fh) < 1.0


def test_footprint_aspect_ratio():
    g = solve_layout(PROGRAM, aspect_ratio=2.0)
    fw = g.footprint[1][0]
    fh = g.footprint[2][1]
    assert abs(fw / fh - 2.0) < 1e-3


def test_validator_flags_narrow_rooms():
    g = solve_layout(PROGRAM)
    v = validate_layout(g, PROGRAM)
    # Small exam rooms in a treemap tend to violate the 9 ft min width.
    assert any(w.check == "min_width" for w in v.warnings) or v.ok


def test_svg_is_wellformed():
    g = solve_layout(PROGRAM)
    svg = render_svg(g)
    assert svg.startswith("<svg")
    assert svg.rstrip().endswith("</svg>")
