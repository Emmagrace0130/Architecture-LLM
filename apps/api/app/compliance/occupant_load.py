import math

from app.compliance.factors import (
    DEFAULT_OCCUPANT_LOAD_FACTOR,
    OCCUPANT_LOAD_FACTORS,
    factor_key_for,
)
from app.schemas.compliance import OccupantLoadItem
from app.schemas.floorplan import SpaceProgram


def occupant_load(area_sf: float, factor_sf_per_occupant: float) -> int:
    """Occupants = ceil(area / factor). A zero/na factor means not separately loaded."""
    if factor_sf_per_occupant <= 0:
        return 0
    return math.ceil(area_sf / factor_sf_per_occupant)


def occupant_load_breakdown(program: SpaceProgram) -> list[OccupantLoadItem]:
    items: list[OccupantLoadItem] = []
    for space in program.spaces:
        key = factor_key_for(space.occupancy, space.name, space.department)
        factor = OCCUPANT_LOAD_FACTORS.get(key, DEFAULT_OCCUPANT_LOAD_FACTOR)
        total_area = space.target_area_sf * max(1, space.count)
        ol = occupant_load(total_area, factor)
        items.append(
            OccupantLoadItem(
                program_id=space.id,
                name=space.name,
                factor_key=key,
                factor_sf_per_occupant=factor,
                area_sf=total_area,
                occupant_load=ol,
            )
        )
    return items


def total_occupant_load(items: list[OccupantLoadItem]) -> int:
    return sum(i.occupant_load for i in items)
