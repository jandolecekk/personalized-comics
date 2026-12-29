"""Draw editable dialogue over clean page art in normalized image coordinates.

Lines without styling options keep the original look. See references/lettering.md.
"""
import hashlib
import os
import re
import sys
import unicodedata
from functools import lru_cache
from math import cos, hypot, pi, radians, sin
from pathlib import Path

import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFError, TTFont

BALLOONS = ("round", "oval", "burst", "cloud", "whisper", "box")
TAILS = ("straight", "curved")
# Fill, outline and shadow colors, then the default angle in degrees.
SFX = {
    "pop": ("#FFD42A", "#141414", "#141414", 8),
    "impact": ("#E3242B", "#FFFFFF", "#141414", -6),
    "quiet": ("#FFFFFF", "#33475B", None, 0),
}
# A standard PDF font for Windows Western text, then font files in order of preference.
FONTS = {
    "sans": ("Helvetica-Bold", (
        "Arial Bold.ttf", "arialbd.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf",
        "NotoSans-Bold.ttf", "Verdana Bold.ttf", "verdanab.ttf", "VeraBd.ttf")),
    "serif": ("Times-Bold", (
        "Times New Roman Bold.ttf", "timesbd.ttf", "LiberationSerif-Bold.ttf",
        "DejaVuSerif-Bold.ttf", "NotoSerif-Bold.ttf", "Georgia Bold.ttf", "georgiab.ttf")),
    "mono": ("Courier-Bold", (
        "Courier New Bold.ttf", "courbd.ttf", "LiberationMono-Bold.ttf",
        "DejaVuSansMono-Bold.ttf", "NotoSansMono-Bold.ttf")),
    "comic": (None, (
        "ComicNeue-Bold.ttf", "Comic Sans MS Bold.ttf", "comicbd.ttf", "ComicRelief-Bold.ttf")),
    "display": (None, ("Impact.ttf", "Anton-Regular.ttf", "BebasNeue-Regular.ttf")),
    "vera": (None, ("VeraBd.ttf",)),
}
INK = 1.3  # Visible outline width in points.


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
    for key, choices in (("font", (*FONTS, "book")), ("balloon", BALLOONS),
                         ("tail_style", TAILS), ("sfx_style", tuple(SFX))):
        if key in line and line[key] not in choices:
            raise ValueError(f"Unknown {key}. Choose {', '.join(choices)}")
    kind = line.get("kind")
    if "tail_style" in line and (kind not in ("speech", "thought") or "tail" not in line):
        raise ValueError("tail_style needs a speech or thought line with a tail")
    if "balloon" in line and kind == "sfx":
        raise ValueError("Use sfx_style instead of balloon for sound effects")
    if "sfx_style" in line and kind != "sfx":
        raise ValueError("sfx_style needs an sfx line")
    if ("color" in line or "angle" in line) and "sfx_style" not in line:
        raise ValueError("color and angle need sfx_style")
    if "color" in line and not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(line["color"])):
        raise ValueError("Expected color as #RRGGBB")
    angle = line.get("angle", 0)
    if type(angle) not in (float, int) or not -45 <= angle <= 45:
        raise ValueError("Expected angle in -45..45 degrees")


def font_folders():
    """List the bundled ReportLab fonts and the usual system and user font folders."""
    home = Path.home()
    if sys.platform == "darwin":
        found = [Path("/System/Library/Fonts"), Path("/Library/Fonts"), home / "Library/Fonts"]
    elif os.name == "nt":
        found = [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",
                 Path(os.environ.get("LOCALAPPDATA", home)) / "Microsoft/Windows/Fonts"]
    else:
        found = [Path("/usr/share/fonts"), Path("/usr/local/share/fonts"),
                 Path(os.environ.get("XDG_DATA_HOME") or home / ".local/share") / "fonts",
                 home / ".fonts"]
    return [Path(reportlab.__file__).parent / "fonts", *found]


@lru_cache(maxsize=None)
def installed():
    """Map lowercase names of the known font files to paths, first folder first."""
    wanted = {name.lower() for _, names in FONTS.values() for name in names}
    found = {}
    for folder in font_folders():
        for parent, folders, files in os.walk(folder):
            folders.sort()
            for name in sorted(files):
                if name.lower() in wanted:
                    found.setdefault(name.lower(), Path(parent) / name)
    return found


@lru_cache(maxsize=None)
def load(path):
    """Register a discovered font once. Return its PDF name and file hash, or None."""
    try:
        checksum = hashlib.sha256(path.read_bytes()).hexdigest()
        name = "Lettering-" + checksum[:12]
        pdfmetrics.registerFont(TTFont(name, str(path)))
    except (OSError, TTFError):
        return None
    return name, checksum


def covers(name, text):
    glyphs = pdfmetrics.getFont(name).face.charToGlyph
    return all(glyphs.get(ord(c)) for c in text if not c.isspace())


def simple(text):
    """Accept scripts that need neither shaping nor bidirectional layout."""
    return all(
        unicodedata.name(c, "").startswith(("LATIN", "GREEK", "CYRILLIC", "MODIFIER", "FEMININE",
                                            "MASCULINE", "MICRO"))
        if c.isalpha() else unicodedata.category(c)[0] != "M"
        and unicodedata.bidirectional(c) not in ("R", "AL", "AN") for c in text)


def western(text):
    try:
        text.encode("cp1252", "strict")
    except UnicodeEncodeError:
        return False
    return True


def select(choice, text):
    """Find a font for text. Return its PDF name and file hash, empty for standard fonts."""
    standard, names = FONTS[choice]
    if standard and western(text):
        return standard, ""
    if not simple(text):
        raise ValueError("Lettering needs complex shaping, combining marks or right-to-left "
                         "layout. Use an external lettering workflow.")
    for filename in names:
        path = installed().get(filename.lower())
        font = path and load(path)
        if font and covers(font[0], text):
            return font
    missing = "".join(sorted({c for c in text if ord(c) > 126 and not c.isspace()}))
    raise ValueError(f"No installed {choice} font covers this lettering"
                     + (f" ({missing})" if missing else "")
                     + ". Choose another font or add a licensed TrueType file as font.ttf")


def assign(root, lines):
    """Return (font name, file hash, text) for each line.

    Lines without a font option share one automatic font, so a page never mixes
    Helvetica with a substitute.
    """
    path = root / "font.ttf"
    book = None
    compose = lambda text: text if western(text) else unicodedata.normalize("NFC", text)
    plain = [compose(line["text"]) for line in lines if "font" not in line]
    automatic = select("sans", "\n".join(plain)) if plain and not path.exists() else None
    result = []
    for line in lines:
        text, choice = line["text"], line.get("font")
        if choice == "book" or not choice and path.exists():
            if not book:
                if not path.exists():
                    raise ValueError("The book font needs font.ttf in the project")
                try:
                    pdfmetrics.registerFont(TTFont("BookFont", str(path)))
                except (TTFError, OSError) as exc:
                    raise ValueError("Invalid font.ttf. Use a readable TrueType font.") from exc
                book = "BookFont", hashlib.sha256(path.read_bytes()).hexdigest()
            if not covers("BookFont", text):
                text = compose(text)
                if not covers("BookFont", text):
                    raise ValueError("Missing glyph in font.ttf")
            result.append((*book, text))
        else:
            text = compose(text)
            result.append((*(select(choice, text) if choice else automatic), text))
    return result


def font_signature(root, lines):
    """Identify fonts beyond font.ttf and the standard PDF fonts, for approval records.

    Empty when every line uses those, so records made without such fonts stay valid.
    """
    try:
        found = {(name, checksum) for name, checksum, _ in assign(root, lines)
                 if checksum and name != "BookFont"}
    except ValueError:
        return "unavailable"
    return ",".join(sorted(checksum for _, checksum in found))


def wrap(text, font, size, width):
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
    return rows


def widest(rows, font, size):
    return max((pdfmetrics.stringWidth(r, font, size) for r in rows), default=0)


def fit(text, font, width, height):
    for size in range(16, 7, -1):
        rows = wrap(text, font, size, width)
        if len(rows)*size*1.2 <= height and widest(rows, font, size) <= width:
            return size, rows
    raise ValueError("Lettering overflow. Enlarge box or shorten text.")


def balance(text, font, size, rows):
    """Even out row lengths without adding rows, so no word is left alone."""
    best = rows
    width = widest(rows, font, size)
    while width > size:
        width -= size/4
        trial = wrap(text, font, size, width)
        if len(trial) > len(rows) or widest(trial, font, size) > width:
            break
        best = trial
    return best


def write_rows(doc, font, size, rows, cx, cy):
    doc.setFillColorRGB(0, 0, 0)
    doc.setFont(font, size)
    for i, row in enumerate(rows):
        doc.drawCentredString(cx, cy+((len(rows)-1)/2-i)*size*1.2-size*.33, row)


def polygon(doc, points):
    path = doc.beginPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    path.close()
    return lambda **paint: doc.drawPath(path, **paint)


def body(doc, balloon, cx, cy, w, h):
    """Return the shapes whose union is the balloon, all inside its w by h box."""
    a, b = w/2, h/2
    if balloon in ("round", "whisper", "box"):
        radius = 0 if balloon == "box" else min(w, h)*.22
        return [lambda **paint: doc.roundRect(cx-a, cy-b, w, h, radius, **paint)]
    if balloon == "oval":
        return [lambda **paint: doc.ellipse(cx-a, cy-b, cx+a, cy+b, **paint)]
    if balloon == "burst":
        spikes = max(12, min(24, round((w+h)/18)))
        points = []
        for i in range(spikes*2):
            reach = .8 if i % 2 else (1, .93, .97)[i//2 % 3]
            turn = pi*i/spikes
            points.append((cx+a*reach*cos(turn), cy+b*reach*sin(turn)))
        return [polygon(doc, points)]
    puff = min(w, h)*.17
    a, b = a-puff, b-puff
    steps = [(a*cos(pi*i/180), b*sin(pi*i/180)) for i in range(361)]
    lengths = [0]
    for (x0, y0), (x1, y1) in zip(steps, steps[1:]):
        lengths.append(lengths[-1]+hypot(x1-x0, y1-y0))
    count = max(8, round(lengths[-1]/(puff*1.35)))
    shapes = [lambda **paint: doc.ellipse(cx-a, cy-b, cx+a, cy+b, **paint)]
    for i in range(count):
        px, py = steps[next(j for j, n in enumerate(lengths) if n >= lengths[-1]*i/count)]
        shapes.append(lambda px=px, py=py, **paint: doc.circle(cx+px, cy+py, puff, **paint))
    return shapes


def pointer(doc, line, cx, cy, w, h, dx, dy):
    """Return tail shapes from inside the balloon to the tip at an offset of dx, dy."""
    shape = line.get("balloon", "cloud" if line["kind"] == "thought" else "round")
    if shape in ("round", "whisper", "box"):
        # Intersect the ray with a rounded rectangle via its corner distance.
        radius = 0 if shape == "box" else min(w, h)*.22
        lo, hi = 0., 1.
        for _ in range(20):
            t = (lo+hi)/2
            x = max(0, abs(dx)*t-w/2+radius)
            y = max(0, abs(dy)*t-h/2+radius)
            if hypot(x, y) <= radius:
                lo = t
            else:
                hi = t
        edge = hi
    else:
        edge = 1/max(hypot(dx/(w/2), dy/(h/2)), 1e-9)
    if edge >= .97:
        raise ValueError("Tail ends inside its balloon. Move the tail point outward.")
    if line["kind"] == "thought":
        # Keep the last bubble's outline close to the tip.
        return [lambda t=edge+(1-edge)*share, r=r, **paint: doc.circle(cx+t*dx, cy+t*dy, r, **paint)
                for share, r in ((.3, 5), (.7, 3.5), (1, 2))]
    base = edge*.72
    half = max(4, min(9, min(w, h)*.16))
    reach = hypot(dx, dy)
    nx, ny = -dy/reach*half, dx/reach*half
    bx, by = cx+base*dx, cy+base*dy
    tip = cx+dx, cy+dy
    if line.get("tail_style") != "curved":
        return [polygon(doc, [(bx+nx, by+ny), tip, (bx-nx, by-ny)])]
    # Leave across the nearer edge, then bend. The bend stays between balloon and tip.
    along, across = (.25, .75) if abs(dy)*w > abs(dx)*h else (.75, .25)
    mx, my = bx+(1-base)*dx*along, by+(1-base)*dy*across
    path = doc.beginPath()
    path.moveTo(bx+nx, by+ny)
    path.curveTo(mx+nx*.7, my+ny*.7, mx+nx*.2, my+ny*.2, *tip)
    path.curveTo(mx-nx*.2, my-ny*.2, mx-nx*.7, my-ny*.7, bx-nx, by-ny)
    path.close()
    return [lambda **paint: doc.drawPath(path, **paint)]


def draw_balloon(doc, line, text, font, cx, cy, w, h, tail):
    default = {"caption": "box", "thought": "cloud"}.get(line["kind"], "round")
    balloon = line.get("balloon", default)
    share = {"oval": (.76, .62), "burst": (.6, .48), "cloud": (.66, .54)}.get(balloon, (.82, .78))
    size, rows = fit(text, font, w*share[0], h*share[1])
    rows = balance(text, font, size, rows)
    # Stroke every part first, then fill every part. Only the outer half of the
    # stroke survives, so tail and balloon share one outline. The inset keeps its
    # overhang equal to the original half line width.
    w, h = w-INK, h-INK
    if min(w, h) <= 0:
        raise ValueError("Lettering overflow. Enlarge box or shorten text.")
    shapes = body(doc, balloon, cx, cy, w, h)
    if tail:
        shapes += pointer(doc, line, cx, cy, w, h, *tail)
    doc.setFillColorRGB(*((1, .87, .43) if line["kind"] == "caption" else (1, 1, 1)))
    doc.setLineWidth(INK*2)
    doc.setLineJoin(1)
    if balloon == "whisper":
        doc.setDash(4, 3)
    for shape in shapes:
        shape(stroke=1, fill=0)
    for shape in shapes:
        shape(stroke=0, fill=1)
    write_rows(doc, font, size, rows, cx, cy)


def draw_sfx(doc, line, text, font, cx, cy, w, h):
    fill, outline, shadow, angle = SFX[line["sfx_style"]]
    fill, angle = line.get("color", fill), line.get("angle", angle)
    c, s = cos(radians(angle)), abs(sin(radians(angle)))
    rows = [" ".join(row.split()) for row in text.splitlines()]
    for size in range(144, 7, -1):
        ascent, descent = pdfmetrics.getAscentDescent(font, size)
        ascent, descent = max(ascent, size*.95), min(descent, -size*.21)
        ink, drop = size*.06, size*.06 if shadow else 0
        tw = widest(rows, font, size)+2*ink
        th = (len(rows)-1)*size*1.05+ascent-descent+2*ink
        if tw*c+th*s+drop <= w and tw*s+th*c+drop <= h:
            break
    else:
        raise ValueError("Lettering overflow. Enlarge box or shorten text.")
    top = th/2-ink-ascent
    doc.setLineJoin(1)
    doc.setLineWidth(ink*2)
    doc.setFont(font, size)
    layers = [(shadow, drop/2, 2)] if shadow else []
    for color, shift, mode in [*layers, (outline, -drop/2, 1), (fill, -drop/2, 0)]:
        doc.saveState()
        doc.translate(cx+shift, cy-shift)
        doc.rotate(angle)
        doc.setFillColor(color)
        doc.setStrokeColor(color)
        for i, row in enumerate(rows):
            doc.drawCentredString(0, top-i*size*1.05, row, mode=mode)
        doc.restoreState()


def draw(doc, root, lines, x, y, width, height):
    if not lines:
        return
    for line in lines:
        validate(line)
    for line, (font, _, text) in zip(lines, assign(root, lines)):
        left, top, w, h = line["box"]
        cx, cy = x+(left+w/2)*width, y+(1-top-h/2)*height
        w, h = w*width, h*height
        if {"balloon", "tail_style", "sfx_style"} & line.keys():
            doc.saveState()
            if "sfx_style" in line:
                draw_sfx(doc, line, text, font, cx, cy, w, h)
            else:
                tail = None
                if "tail" in line and line["kind"] in ("speech", "thought"):
                    u, v = line["tail"]
                    tail = x+u*width-cx, y+(1-v)*height-cy
                draw_balloon(doc, line, text, font, cx, cy, w, h, tail)
            doc.restoreState()
            continue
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
        write_rows(doc, font, size, rows, cx, cy)
        doc.restoreState()
