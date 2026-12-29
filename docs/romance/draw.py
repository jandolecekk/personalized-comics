"""Draw the two original pages of Fair Weather. Run with an empty art folder."""
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
from random import Random
import sys

import pypdfium2 as pdfium
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

INK = "#16223d"
CREAM = "#fff4d8"
RED = "#f64745"
GOLD = "#ffbc36"


@contextmanager
def position(x, y, scale=1, angle=0):
    c.saveState()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(scale, scale)
    yield
    c.restoreState()


def oval(x, y, w, h, color, angle=0):
    with position(x, y, angle=angle):
        c.setFillColor(HexColor(color))
        c.ellipse(-w, -h, w, h, stroke=0, fill=1)


def shape(color, start, *points, stroke=0):
    p = c.beginPath()
    p.moveTo(*start)
    for pt in points:
        (p.lineTo if len(pt) == 2 else p.curveTo)(*pt)
    if stroke:
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(stroke)
    else:
        p.close()
        c.setFillColor(HexColor(color))
    c.drawPath(p, fill=not stroke, stroke=bool(stroke))


def sky(sun=False):
    rng = Random(501)
    colors = (["#ffe9a8", "#ffc16b", "#f99560", "#cc5854", "#852e53"] if sun else
              ["#9cded2", "#68bbc1", "#42939f", "#235777", "#152d50"])
    c.setFillColor(HexColor(colors[0]))
    c.rect(0, 0, 688, 456, fill=1, stroke=0)
    if sun:
        for i in range(18):
            with position(126, 118, angle=i*20):
                shape("#ffdb84", (0, 0), (600, -55), (600, 55))
        oval(126, 118, 71, 71, "#fffad8")
    for layer in range(1, 4):
        for x in range(-48, 830, 75):
            y = 201+layer*65+rng.randint(-50, 25)
            oval(x, y+117, 91, 135, colors[layer])
    for x, angle in [(24, 9), (650, -6)]:
        with position(x, 0, angle=angle):
            shape(colors[3], (-12, 0), (-9, 460), (35, 460), (4, 0))
            for i in range(9):
                oval(0, 15*i, 72-i*5, 23, colors[3], i*46)
    if not sun:
        for _ in range(200):
            x, y = rng.randrange(710), rng.randrange(440)
            shape("#b6efe2", (x, y), (x-6, y+16), stroke=1.6)
    for x in range(-15, 735, 34):
        oval(x, 455, 19, rng.randint(23, 72), colors[4], rng.randint(-50, 50))


def perch():
    shape("#522841", (711, 295), (540, 331, 337, 338, 83, 295),
          (207, 362, 462, 400, 711, 365))
    shape("#9b5051", (711, 295), (540, 331, 337, 338, 83, 295),
          (254, 354, 500, 357, 711, 320))
    shape("#522841", (165, 316), (94, 290), (131, 322, 158, 327, 233, 339))
    for x, y, a in [(111, 272, 42), (73, 300, -13), (147, 341, -42)]:
        oval(x, y, 42, 16, "#148678", a)
        oval(x-2, y-4, 34, 9, "#7ec56b", a)


def umbrella(x, y, scale):
    with position(x, y, scale):
        shape(INK, (0, -8), (0, 242), (0, 269, 33, 268, 33, 243), stroke=7)
        oval(0, -5, 6, 14, INK)
        for i, color in enumerate(("#a42744", "#e33c42", "#ff6552", RED)):
            a = -160+i*80
            shape(color, (0, 0), (.7*a, 0, a, 62, a, 112),
                  (a+18, 87, a+60, 87, a+80, 112), (a+80, 62, .7*(a+80), 0, 0, 0))
            oval(a, 112, 4, 4, INK)
        oval(160, 112, 4, 4, INK)


def bird(x, y, scale=1, pip=False, flying=False, happy=False):
    with position(x, y, scale):
        if pip:
            c.scale(-1, 1)
        coat, wing = (GOLD, "#e6762f") if pip else (INK, "#30446c")
        for a in [0, -14]:
            oval(64, -40, 63, 12, wing, a)
        for k in (-30, 7):
            oval(k, -4, 17, 7, "#f67834")
            shape("#f67834", (k+4, -20), (k+4, -4), stroke=7)
        oval(0, -86, 74, 81, coat)
        oval(-26, -66, 46, 52, CREAM)
        oval(-15, -119, 62, 57, coat)
        oval(-28, -117, 45, 42, "#ffe27d" if pip else CREAM)
        if pip:
            oval(3, -171, 26, 7, coat, -25)
            shape("#148678", (-48, -83), (-4, -69, 45, -95, 55, -98),
                  (61, -77), (27, -63, -13, -60, -48, -72))
            oval(80, -86, 41, 10, "#098677", -12)
        if flying:
            for i in range(3):
                oval(47+i*12, -86+i*12, 66, 16, wing, -58+i*14)
        else:
            oval(48, -65, 26, 44, wing, -32)
            for i in range(3):
                oval(51+i*9, -64+i*6, 9, 3, coat, 55)
        if pip:
            shape("#893e35", (-69, -120), (-102, -107), (-67, -99))
        else:
            shape("#ff7934", (-65, -126), (-98, -125, -112, -98, -110, -82),
                  (-63, -94), (-57, -110))
            shape("#ffd566", (-65, -126), (-75, -126), (-72, -92), (-63, -94), (-57, -110))
            shape(INK, (-110, -82), (-94, -95, -81, -96, -63, -96), stroke=2)
        oval(-10, -102, 14, 7, "#ff9081")
        if happy:
            shape(INK, (-46, -119), (-43, -128, -34, -128, -31, -119), stroke=4)
        else:
            oval(-40, -121, 7, 9, INK)
            oval(-42, -125, 2, 2, CREAM)
            shape(INK, (-49, -140), (-37, -143), stroke=3)


def panel(second, lower):
    with position(16, 488 if lower else 16):
        frame = c.beginPath()
        frame.rect(0, 0, 688, 456)
        c.clipPath(frame, stroke=0)
        sky(second and not lower)
        if not lower:
            perch()
            umbrella(338, 83, .91)
            bird(567, 320)
            if not second:
                bird(104, 277, .68, True, True)
                for x in (514, 565, 602):
                    oval(x, 146, 3, 10, "#d0fbf4", 20)
        elif not second:
            umbrella(-17, 14, 1.65)
            bird(545, 499, 2.26)
            for x, y in [(460, 147), (573, 124), (412, 183)]:
                oval(x, y, 5, 14, "#a4e7e2", 26)
        else:
            perch()
            umbrella(382, 27, 1.12)
            bird(463, 325, .96, happy=True)
            bird(300, 325, .82, pip=True, happy=True)
            shape(RED, (382, 183), (349, 161, 374, 151, 382, 166),
                  (391, 151, 412, 160, 382, 183))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True)
    for number in (1, 2):
        data = BytesIO()
        c = Canvas(data, pagesize=(720, 960))
        c.translate(0, 960)
        c.scale(1, -1)
        c.setLineCap(1)
        c.setFillColor(HexColor(CREAM))
        c.rect(0, 0, 720, 960, stroke=0, fill=1)
        for lower in (False, True):
            panel(number == 2, lower)
        c.save()
        with pdfium.PdfDocument(data.getvalue()) as pdf:
            pdf[0].render(scale=2.5).to_pil().save(folder / f"{number:03}.png")
