"""Check print geometry and write a full-bleed edition with PDF page boxes.

Sizes are millimetres unless noted. PDF coordinates are points from bottom left.
"""
from io import BytesIO
from math import isfinite

from PIL import Image
from pypdf import PdfReader
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

from lettering import assign, draw, validate

MAX_CROP = .02  # Largest share of the art's width or height lost beyond the bleed edge.
STROKE = .65  # Half the bubble outline drawn by lettering.py, in points.
TAIL = 6.5  # Furthest a mitred tail outline can reach past its tip, in points.


def layout(trim, art, margin=10, bleed=0):
    """Place art on a page: cover the bleed box, or fit inside white margins."""
    if not all(isfinite(n) and n >= 0 for n in (margin, bleed)):
        raise ValueError("Margin and bleed must be zero or more")
    if bleed > 25:
        raise ValueError("Bleed is in millimetres per edge and cannot exceed 25")
    page = [(n + 2*bleed)*mm for n in trim]
    inset = 0 if bleed else margin*mm
    room = [n - 2*inset for n in page]
    if min(room) <= 0:
        raise ValueError("Margin leaves no room for art")
    scale = (max if bleed else min)(r/n for r, n in zip(room, art))
    size = [n*scale for n in art]
    edge = bleed*mm
    return dict(
        page=page, trim=[edge, edge, page[0]-edge, page[1]-edge],
        art=[(page[0]-size[0])/2, (page[1]-size[1])/2, *size],
        ppi=72/scale, crop=max(0, *(1-r/n for r, n in zip(room, size))))


def outside(rect, limit):
    """Name the edges where rect extends past limit, allowing for rounding."""
    return [name for name, gap in (
        ("left", rect[0]-limit[0]), ("bottom", rect[1]-limit[1]),
        ("right", limit[2]-rect[2]), ("top", limit[3]-rect[3])) if gap < -.01]


def lettering_problems(lines, place, safe):
    x, y, w, h = place["art"]
    trim = place["trim"]
    area = [trim[0]+safe*mm, trim[1]+safe*mm, trim[2]-safe*mm, trim[3]-safe*mm]
    for number, line in enumerate(lines, 1):
        validate(line)
        left, top, bw, bh = line["box"]
        box = [x+left*w-STROKE, y+(1-top-bh)*h-STROKE,
               x+(left+bw)*w+STROKE, y+(1-top)*h+STROKE]
        name = f"lettering box {number} (panel {line['panel']})"
        if edges := outside(box, trim):
            yield "FAIL", f"{name} would be cut off at the {', '.join(edges)} trim edge"
        elif edges := outside(box, area):
            yield "FAIL", f"{name} is outside the {safe:g} mm safe area at the {', '.join(edges)}"
        if "tail" in line and line["kind"] in ("speech", "thought"):
            u, v = line["tail"]
            tx, ty = x+u*w, y+(1-v)*h
            tip = [tx-TAIL, ty-TAIL, tx+TAIL, ty+TAIL]
            if edges := outside(tip, trim):
                yield "FAIL", f"{name}: tail would be cut off at the {', '.join(edges)} trim edge"
            elif edges := outside(tip, area):
                yield "WARN", f"{name}: tail enters the safe margin at the {', '.join(edges)}"


def inspect(root, paths, overlays, trim, margin=10, bleed=0, safe=5, dpi=300):
    """Return one dict per page: its layout, pixels and (level, message) findings."""
    if not isfinite(safe) or not 0 <= safe < min(trim)/2:
        raise ValueError("Safe distance must be zero or more and leave a safe area")
    if dpi <= 0:
        raise ValueError("Resolution target must be positive")
    pages = []
    for path, lines in zip(paths, overlays, strict=True):
        with Image.open(path) as im:
            pixels = im.size
            clear = im.has_transparency_data and im.convert("RGBA").getextrema()[3][0] < 255
        place = layout(trim, pixels, margin, bleed)
        found = []
        if place["crop"] > MAX_CROP:
            across, down = (n + 2*bleed for n in trim)
            found.append(("FAIL", f"aspect ratio needs a {place['crop']:.1%} crop beyond the bleed, "
                          f"limit {MAX_CROP:.0%}. Redraw or extend the art to {across:g}:{down:g}"))
        if place["ppi"] < dpi - 1e-6:
            found.append(("WARN", f"resolution is below the {dpi} ppi target"))
        if clear:
            found.append(("WARN", "transparent pixels will print over white"))
        found += lettering_problems(lines, place, safe)
        editions = {"white margin": layout(trim, pixels, margin)["art"],
                    "digital": (0, 0, 540, pixels[1]*540/pixels[0])}
        if bleed:
            editions["bleed"] = place["art"]
        for edition, bounds in editions.items():
            try:
                draw(Canvas(BytesIO()), root, lines, *bounds)
            except ValueError as exc:
                found.append(("FAIL", f"{edition}: {exc}"))
        if lines and not any(level == "FAIL" for level, _ in found):
            for name in sorted({name for name, checksum, _ in assign(root, lines) if not checksum}):
                found.append(("WARN", f"lettering uses {name}, which is not embedded. Supply font.ttf and select book"))
        pages.append(dict(place, name=path.name, pixels=pixels, findings=found))
    return pages


def preflight(root, paths, overlays, trim, margin=10, bleed=0, safe=5, dpi=300):
    """Print the report. Raise ValueError if any page fails, else return the pages."""
    pages = inspect(root, paths, overlays, trim, margin, bleed, safe, dpi)
    kind = f"bleed {bleed:g} mm per edge" if bleed else f"white margin {margin:g} mm, no bleed"
    print(f"Preflight: trim {trim[0]:g} x {trim[1]:g} mm, {kind}, safe area {safe:g} mm inside trim")
    for page in pages:
        width, height = (n/mm for n in page["page"])
        levels = {level for level, _ in page["findings"]}
        result = next((level for level in ("FAIL", "WARN") if level in levels), "OK")
        print(f"{page['name']} {result}: page {width:g} x {height:g} mm, "
              f"art {page['pixels'][0]} x {page['pixels'][1]} px, "
              f"{page['ppi']:.1f} ppi, crop {page['crop']:.1%}")
        for level, message in page["findings"]:
            print(f"  {level} {message}")
    failed = [p["name"] for p in pages if any(level == "FAIL" for level, _ in p["findings"])]
    if failed:
        raise ValueError("Print preflight failed: " + ", ".join(failed))
    return pages


def write_bleed(path, root, paths, overlays, pages):
    """Write preflighted pages with MediaBox = BleedBox and an inset TrimBox."""
    full = [0, 0, *pages[0]["page"]]
    trim = pages[0]["trim"]
    doc = Canvas(str(path), pagesize=full[2:], bleedBox=full, trimBox=trim)
    for art, lines, place in zip(paths, overlays, pages, strict=True):
        doc.drawImage(str(art), *place["art"], mask="auto")
        draw(doc, root, lines, *place["art"])
        doc.showPage()
    doc.save()
    written = PdfReader(path).pages
    if len(written) != len(paths):
        raise ValueError("PDF page count mismatch")
    for page in written:
        for box, expected in ((page.mediabox, full), (page.bleedbox, full), (page.trimbox, trim)):
            if any(abs(float(a)-b) > .01 for a, b in zip(box, expected)):
                raise ValueError("PDF page box mismatch")
