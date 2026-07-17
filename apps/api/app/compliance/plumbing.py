import math

from app.compliance.factors import (
    DEFAULT_PLUMBING_OCCUPANCY,
    DRINKING_FOUNTAIN_RATIO,
    PLUMBING_TABLE,
)
from app.schemas.compliance import CodeReference, PlumbingResponse


def required_fixtures(occupant_load: int, occupancy_group: str = "B") -> PlumbingResponse:
    group = occupancy_group.upper()
    ratios = PLUMBING_TABLE.get(group, PLUMBING_TABLE[DEFAULT_PLUMBING_OCCUPANCY])

    # Code convention: split occupant load evenly between two sexes.
    per_sex = occupant_load / 2

    wc = ratios["water_closet"].required(per_sex) * 2
    lav = ratios["lavatory"].required(per_sex) * 2
    fountains = math.ceil(occupant_load / DRINKING_FOUNTAIN_RATIO) if occupant_load else 0
    service_sinks = 1 if occupant_load else 0

    return PlumbingResponse(
        occupancy_group=group if group in PLUMBING_TABLE else DEFAULT_PLUMBING_OCCUPANCY,
        occupant_load=occupant_load,
        required_water_closets=wc,
        required_lavatories=lav,
        required_drinking_fountains=fountains,
        required_service_sinks=service_sinks,
        reference=CodeReference(
            code_family="IBC",
            section="2902.1",
            description="Minimum plumbing fixtures (modeled on Table 2902.1).",
        ),
    )
