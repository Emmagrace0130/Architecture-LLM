"""Deterministic rectangular room-packing solver.

Uses a squarified treemap (Bruls, Huizing & van Wijk, 2000) to pack rooms into
a bounding footprint with good aspect ratios and areas proportional to each
room's target. The LLM proposes the program and adjacency; THIS solves the
geometry (spec section 12, Stage 4). Rooms are clustered by department so that
same-department spaces end up spatially adjacent.
"""
import math

from app.schemas.floorplan import (
    GeometryModel,
    Level,
    Room,
    SpaceProgram,
)


class _Item:
    def __init__(self, program_id: str, name: str, area: float, department: str | None):
        self.program_id = program_id
        self.name = name
        self.area = area
        self.department = department


def _expand(program: SpaceProgram) -> list[_Item]:
    items: list[_Item] = []
    for space in program.spaces:
        for _ in range(max(1, space.count)):
            items.append(
                _Item(space.id, space.name, max(1.0, space.target_area_sf), space.department)
            )
    return items


def _order(items: list[_Item]) -> list[_Item]:
    # Cluster by department (departments ordered by total area desc), and within
    # a department by area desc — the treemap then keeps clusters contiguous.
    by_dept: dict[str, list[_Item]] = {}
    for it in items:
        by_dept.setdefault(it.department or "", []).append(it)
    dept_order = sorted(
        by_dept, key=lambda d: sum(i.area for i in by_dept[d]), reverse=True
    )
    ordered: list[_Item] = []
    for d in dept_order:
        ordered.extend(sorted(by_dept[d], key=lambda i: i.area, reverse=True))
    return ordered


# --- squarified treemap (canonical implementation) ---


def _layout_row(sizes, x, y, dy):
    width = sum(sizes) / dy
    rects = []
    for s in sizes:
        rects.append((x, y, width, s / width))
        y += s / width
    return rects


def _layout_col(sizes, x, y, dx):
    height = sum(sizes) / dx
    rects = []
    for s in sizes:
        rects.append((x, y, s / height, height))
        x += s / height
    return rects


def _layout(sizes, x, y, dx, dy):
    return _layout_row(sizes, x, y, dy) if dx >= dy else _layout_col(sizes, x, y, dx)


def _leftover(sizes, x, y, dx, dy):
    if dx >= dy:
        width = sum(sizes) / dy
        return (x + width, y, dx - width, dy)
    height = sum(sizes) / dx
    return (x, y + height, dx, dy - height)


def _worst_ratio(sizes, x, y, dx, dy):
    return max(
        max(w / h, h / w) for (_, _, w, h) in _layout(sizes, x, y, dx, dy) if h and w
    )


def _squarify(sizes, x, y, dx, dy):
    if not sizes:
        return []
    if len(sizes) == 1:
        return _layout(sizes, x, y, dx, dy)
    i = 1
    while i < len(sizes) and _worst_ratio(sizes[:i], x, y, dx, dy) >= _worst_ratio(
        sizes[: i + 1], x, y, dx, dy
    ):
        i += 1
    current, remaining = sizes[:i], sizes[i:]
    lx, ly, ldx, ldy = _leftover(current, x, y, dx, dy)
    return _layout(current, x, y, dx, dy) + _squarify(remaining, lx, ly, ldx, ldy)


def solve_layout(program: SpaceProgram, aspect_ratio: float = 1.5) -> GeometryModel:
    items = _order(_expand(program))
    total_area = sum(it.area for it in items)

    # Footprint sized so width/height == aspect_ratio and width*height == total.
    width = math.sqrt(total_area * aspect_ratio)
    height = total_area / width

    # Normalize areas to fill the footprint exactly (treemap requirement).
    scale = (width * height) / total_area
    sizes = [it.area * scale for it in items]

    rects = _squarify(sizes, 0.0, 0.0, width, height)

    rooms: list[Room] = []
    for idx, (it, (x, y, w, h)) in enumerate(zip(items, rects, strict=True), start=1):
        rooms.append(
            Room(
                id=f"room-{idx}",
                program_id=it.program_id,
                name=it.name,
                boundary=[
                    [round(x, 2), round(y, 2)],
                    [round(x + w, 2), round(y, 2)],
                    [round(x + w, 2), round(y + h, 2)],
                    [round(x, 2), round(y + h, 2)],
                ],
                area_sf=round(w * h, 1),
                department=it.department,
            )
        )

    return GeometryModel(
        units="feet",
        footprint=[
            [0.0, 0.0],
            [round(width, 2), 0.0],
            [round(width, 2), round(height, 2)],
            [0.0, round(height, 2)],
        ],
        levels=[Level(id="level-1", elevation=0.0, rooms=rooms)],
    )
