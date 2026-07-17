"""Configurable reference factors for deterministic code calculations.

IMPORTANT: These are commonly-referenced NUMERIC factors modeled on IBC-family
values (occupant-load factors, plumbing ratios, exit thresholds). Numbers and
facts are not copyrightable, but they are only DEFAULTS here — the authoritative
values must come from the code edition actually adopted by the project's
jurisdiction. Every calculation carries a citation to the section it models so
findings stay traceable, and every finding is marked advisory, not authoritative.
"""

# --- Occupant-load factors (square feet per occupant), modeled on IBC 1004.5 ---
# "net" vs "gross" noted for reference; we apply the number to the given area.
OCCUPANT_LOAD_FACTORS: dict[str, float] = {
    "assembly-concentrated": 7,      # chairs only, not fixed
    "assembly-unconcentrated": 15,   # tables and chairs
    "assembly-standing": 5,
    "business": 150,
    "outpatient": 100,
    "clinical": 100,
    "educational": 20,               # classroom area
    "mercantile": 60,
    "kitchen-commercial": 200,
    "exercise": 50,
    "storage": 300,
    "mechanical": 300,
    "residential": 200,
    "warehouse": 500,
    "circulation": 0,                # corridors not separately loaded
}
DEFAULT_OCCUPANT_LOAD_FACTOR = 150  # business, gross

# Map free-text space occupancy/department keywords onto a factor key.
_KEYWORD_TO_FACTOR = [
    ("waiting", "assembly-unconcentrated"),
    ("lobby", "assembly-unconcentrated"),
    ("conference", "assembly-unconcentrated"),
    ("exam", "outpatient"),
    ("clinical", "clinical"),
    ("treatment", "outpatient"),
    ("classroom", "educational"),
    ("office", "business"),
    ("admin", "business"),
    ("reception", "business"),
    ("retail", "mercantile"),
    ("kitchen", "kitchen-commercial"),
    ("gym", "exercise"),
    ("fitness", "exercise"),
    ("storage", "storage"),
    ("record", "storage"),
    ("mechanical", "mechanical"),
    ("electrical", "mechanical"),
    ("corridor", "circulation"),
    ("circulation", "circulation"),
    ("restroom", "circulation"),   # accessory, not separately loaded
    ("toilet", "circulation"),
]


def factor_key_for(*labels: str | None) -> str:
    """Pick the best occupant-load factor key from space labels."""
    text = " ".join(l.lower() for l in labels if l)
    for keyword, key in _KEYWORD_TO_FACTOR:
        if keyword in text:
            return key
    return "business"


# --- Minimum number of exits by occupant load, modeled on IBC 1006.3.1 ---
def min_exits_for_occupant_load(occupant_load: int) -> int:
    if occupant_load <= 500:
        return 2
    if occupant_load <= 1000:
        return 3
    return 4


# Two exits required from a single space when OL reaches this, modeled on
# IBC Table 1006.2.1 (business threshold).
TWO_EXIT_OCCUPANT_LOAD = 50


# --- Plumbing fixture ratios, modeled on IBC Table 2902.1 ---
# ratio = one fixture per N occupants (per sex unless noted). "first"/"then"
# encodes tiered ratios where they apply.
class PlumbingRatio:
    def __init__(self, first_n: int | None, first_ratio: int, then_ratio: int):
        self.first_n = first_n
        self.first_ratio = first_ratio
        self.then_ratio = then_ratio

    def required(self, occupants_per_sex: float) -> int:
        if self.first_n is None:
            import math

            return math.ceil(occupants_per_sex / self.first_ratio)
        import math

        if occupants_per_sex <= self.first_n:
            return math.ceil(occupants_per_sex / self.first_ratio)
        base = math.ceil(self.first_n / self.first_ratio)
        rest = math.ceil((occupants_per_sex - self.first_n) / self.then_ratio)
        return base + rest


# Keyed by occupancy group letter.
PLUMBING_TABLE: dict[str, dict[str, PlumbingRatio]] = {
    "B": {
        "water_closet": PlumbingRatio(50, 25, 50),
        "lavatory": PlumbingRatio(80, 40, 80),
    },
    "A": {
        "water_closet": PlumbingRatio(None, 125, 125),
        "lavatory": PlumbingRatio(None, 200, 200),
    },
    "M": {
        "water_closet": PlumbingRatio(None, 500, 500),
        "lavatory": PlumbingRatio(None, 750, 750),
    },
}
DEFAULT_PLUMBING_OCCUPANCY = "B"

# Drinking fountains: one per this many occupants (total, both sexes).
DRINKING_FOUNTAIN_RATIO = 100

# --- Minimum corridor clear width (feet), modeled on IBC 1020.2 ---
CORRIDOR_MIN_WIDTH_FT = 44 / 12  # 44 inches
CORRIDOR_MIN_WIDTH_LOW_OL_FT = 36 / 12  # 36 inches where OL < 50
CORRIDOR_LOW_OL_THRESHOLD = 50
