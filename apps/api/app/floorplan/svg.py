"""Render a GeometryModel to a standalone SVG string for the browser preview."""
from app.schemas.floorplan import GeometryModel

# Muted, department-keyed fills (brand-neutral).
_DEPARTMENT_COLORS = {
    "public": "#cfe8ff",
    "clinical": "#d7f0d7",
    "staff": "#ffe9c7",
    "support": "#eadcf7",
    "circulation": "#eeeeee",
}
_DEFAULT_FILL = "#f2f2f2"


def _color(department: str | None) -> str:
    if not department:
        return _DEFAULT_FILL
    return _DEPARTMENT_COLORS.get(department.lower(), _DEFAULT_FILL)


def render_svg(
    geometry: GeometryModel,
    *,
    scale: float = 6.0,
    pad: float = 20.0,
    watermark: str | None = None,
) -> str:
    fx = [p[0] for p in geometry.footprint]
    fy = [p[1] for p in geometry.footprint]
    fw, fh = max(fx) - min(fx), max(fy) - min(fy)

    width = fw * scale + 2 * pad
    height = fh * scale + 2 * pad

    def sx(x: float) -> float:
        return pad + x * scale

    # Flip Y so the plan reads with origin bottom-left, like a drawing.
    def sy(y: float) -> float:
        return pad + (fh - y) * scale

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" '
        f'height="{height:.0f}" viewBox="0 0 {width:.0f} {height:.0f}" '
        f'font-family="sans-serif">',
        f'<rect x="{pad:.0f}" y="{pad:.0f}" width="{fw * scale:.0f}" '
        f'height="{fh * scale:.0f}" fill="white" stroke="#333" stroke-width="2"/>',
    ]

    for level in geometry.levels:
        for room in level.rooms:
            xs = [p[0] for p in room.boundary]
            ys = [p[1] for p in room.boundary]
            rx, ry = min(xs), max(ys)  # top-left in screen space
            rw = (max(xs) - min(xs)) * scale
            rh = (max(ys) - min(ys)) * scale
            cx = sx((min(xs) + max(xs)) / 2)
            cy = sy((min(ys) + max(ys)) / 2)

            parts.append(
                f'<rect x="{sx(rx):.1f}" y="{sy(ry):.1f}" width="{rw:.1f}" '
                f'height="{rh:.1f}" fill="{_color(room.department)}" '
                f'stroke="#444" stroke-width="1"/>'
            )
            parts.append(
                f'<text x="{cx:.1f}" y="{cy - 4:.1f}" font-size="10" '
                f'text-anchor="middle">{_escape(room.name)}</text>'
            )
            parts.append(
                f'<text x="{cx:.1f}" y="{cy + 8:.1f}" font-size="8" '
                f'fill="#666" text-anchor="middle">{room.area_sf:.0f} sf</text>'
            )

    if watermark:
        parts.append(_watermark_overlay(watermark, width, height))

    parts.append("</svg>")
    return "".join(parts)


def _watermark_overlay(text: str, width: float, height: float) -> str:
    """Tile a translucent, rotated repeat of `text` across the canvas."""
    esc = _escape(text)
    step_x, step_y = 160, 120
    tiles = []
    for row in range(int(height // step_y) + 2):
        for col in range(int(width // step_x) + 2):
            x = col * step_x - step_x / 2
            y = row * step_y
            tiles.append(
                f'<text x="{x:.0f}" y="{y:.0f}" font-size="22" fill="#999" '
                f'fill-opacity="0.18" text-anchor="middle" '
                f'transform="rotate(-30 {x:.0f} {y:.0f})">{esc}</text>'
            )
    return f'<g pointer-events="none">{"".join(tiles)}</g>'


def _escape(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
