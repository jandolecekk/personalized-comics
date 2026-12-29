"""Draw editable dialogue over clean page art in normalized image coordinates."""
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def validate(line):
    box = line["box"]
    tail = line.get("tail", [])
    if len(box) != 4 or ("tail" in line and len(tail) != 2) or not all(
        type(n) in (float, int) and 0 <= n <= 1 for n in [*box, *tail]
    ):
        raise ValueError("Expected box [left, top, width, height] and optional tail [x, y] in 0..1")
    x, y, w, h = box
    if not w or not h or x+w > 1 or y+h > 1:
        raise ValueError("Lettering box outside page or empty")


def fit(text, font, width, height):
    for size in range(16, 7, -1):
        rows = []
        for paragraph in text.splitlines():
            row = ""
            for word in paragraph.split():
                candidate = (row + " " + word).strip()
                if row and pdfmetrics.stringWidth(candidate, font, size) > width:
                    rows.append(row)
                    row = word
                else:
                    row = candidate
            rows.append(row)
        if len(rows)*size*1.2 <= height and all(
            pdfmetrics.stringWidth(r, font, size) <= width for r in rows
        ):
            return size, rows
    raise ValueError("Lettering overflow. Enlarge box or shorten text.")


def draw(doc, root, lines, x, y, width, height):
    if not lines:
        return
    font = "Helvetica-Bold"
    path = root / "font.ttf"
    if path.exists():
        font = "BookFont"
        pdfmetrics.registerFont(TTFont(font, str(path)))
    for line in lines:
        validate(line)
        text = line["text"]
        if path.exists():
            glyphs = pdfmetrics.getFont(font).face.charToGlyph
            if any(not glyphs.get(ord(c)) for c in text if not c.isspace()):
                raise ValueError("Missing glyph in font.ttf")
        else:
            text.encode("cp1252", "strict")
        left, top, w, h = line["box"]
        cx, cy = x+(left+w/2)*width, y+(1-top-h/2)*height
        w, h = w*width, h*height
        size, rows = fit(text, font, w*.82, h*.78)
        doc.saveState()
        color = (1, .87, .43) if line["kind"] == "caption" else (1, 1, 1)
        doc.setFillColorRGB(*color)
        doc.setLineWidth(1.3)
        if "tail" in line and line["kind"] in ("speech", "thought"):
            u, v = line["tail"]
            dx, dy = x+u*width-cx, y+(1-v)*height-cy
            if line["kind"] == "thought":
                for t, radius in ((.6, 5), (.8, 3.5), (1, 2)):
                    doc.circle(cx+t*dx, cy+t*dy, radius, fill=1)
            else:
                a, b = (6, 0) if abs(dy) > abs(dx) else (0, 6)
                p = doc.beginPath()
                p.moveTo(cx-a, cy-b)
                p.lineTo(cx+dx, cy+dy)
                p.lineTo(cx+a, cy+b)
                doc.drawPath(p, fill=1)
        doc.roundRect(cx-w/2, cy-h/2, w, h, 0 if line["kind"] == "caption" else min(w,h)*.22, fill=1)
        doc.setFillColorRGB(0, 0, 0)
        doc.setFont(font, size)
        for i, row in enumerate(rows):
            doc.drawCentredString(cx, cy+((len(rows)-1)/2-i)*size*1.2-size*.33, row)
        doc.restoreState()
