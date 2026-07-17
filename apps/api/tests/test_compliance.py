from app.compliance.engine import evaluate
from app.compliance.occupant_load import occupant_load
from app.compliance.plumbing import required_fixtures
from app.schemas.floorplan import ProjectBrief, SpaceProgram, SpaceRequirement

BRIEF = ProjectBrief(
    project_name="Test Clinic",
    building_type="Outpatient clinic",
    occupancy_candidates=["B"],
    stories=1,
    target_area_sf=8500,
)
PROGRAM = SpaceProgram(
    spaces=[
        SpaceRequirement(id="waiting", name="Waiting Room", target_area_sf=550, department="public", accessible=True),
        SpaceRequirement(id="exam", name="Exam Room", count=8, target_area_sf=120, department="clinical"),
        SpaceRequirement(id="corridor", name="Corridor", target_area_sf=800, department="circulation"),
    ]
)


def test_occupant_load_rounds_up():
    assert occupant_load(550, 15) == 37  # 36.67 -> 37
    assert occupant_load(300, 150) == 2
    assert occupant_load(100, 0) == 0  # not separately loaded


def test_circulation_not_separately_loaded():
    report = evaluate(BRIEF, PROGRAM)
    corridor = next(i for i in report.occupant_load_breakdown if i.program_id == "corridor")
    assert corridor.occupant_load == 0


def test_total_occupant_load_and_exit_count():
    report = evaluate(BRIEF, PROGRAM)
    # waiting 37 + exam(960/100=10) = 47
    assert report.total_occupant_load == 47
    exit_finding = next(f for f in report.findings if f.id == "egress-exit-count")
    assert exit_finding.values["required_exits"] == 2


def test_plumbing_fixtures_business():
    fx = required_fixtures(51, "B")
    assert fx.required_water_closets == 4  # ceil(25.5/25)=2 per sex * 2
    assert fx.required_lavatories == 2
    assert fx.required_drinking_fountains == 1
    assert fx.required_service_sinks == 1


def test_more_exits_for_large_occupant_load():
    fx = evaluate(BRIEF, PROGRAM)
    assert fx.summary  # sanity
    from app.compliance.factors import min_exits_for_occupant_load

    assert min_exits_for_occupant_load(400) == 2
    assert min_exits_for_occupant_load(700) == 3
    assert min_exits_for_occupant_load(1500) == 4


def test_no_accessible_space_warns():
    prog = SpaceProgram(
        spaces=[SpaceRequirement(id="office", name="Office", target_area_sf=300, department="staff")]
    )
    report = evaluate(BRIEF, prog)
    assert any(f.id == "accessibility-none-marked" and f.status == "warning" for f in report.findings)


def test_report_has_disclaimers_and_not_evaluated():
    report = evaluate(BRIEF, PROGRAM)
    assert report.disclaimers
    assert report.not_evaluated
