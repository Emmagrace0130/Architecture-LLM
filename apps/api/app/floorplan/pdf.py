"""Render a stored floor-plan SVG (plus a small title block) to a one-page PDF."""
from io import BytesIO, StringIO

from reportlab.graphics import renderPDF
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from svglib.svglib import svg2rlg


def render_pdf(
    svg_string: str,
    *,
    project_name: str,
    sqft: float | None,
    beds: int,
    baths: int,
    stories: int,
) -> bytes:
    drawing = svg2rlg(StringIO(svg_string))

    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    page_width, _ = letter

    if drawing is not None:
        # Scale the drawing to fit within the page width, leaving room for
        # the title block below it.
        scale = min(1.0, (page_width - 72) / max(drawing.width, 1))
        drawing.scale(scale, scale)
        renderPDF.draw(drawing, c, 36, 792 - 36 - drawing.height * scale)

    c.setFont("Helvetica-Bold", 14)
    c.drawString(36, 60, project_name)
    c.setFont("Helvetica", 10)
    sqft_label = f"{sqft:.0f} sf" if sqft else "—"
    c.drawString(36, 44, f"{sqft_label}  |  {beds} bed  |  {baths} bath  |  {stories} story")
    c.setFont("Helvetica-Oblique", 8)
    c.drawString(36, 30, "BAUMHAUS — generated schematic, not a substitute for licensed design review.")

    c.showPage()
    c.save()
    return buf.getvalue()
