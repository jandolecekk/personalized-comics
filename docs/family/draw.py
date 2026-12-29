# /// script
# requires-python = ">=3.10"
# dependencies = ["resvg-py>=0.2,<1"]
# ///
"""Draw the eight clean pages of A Perfectly Good Box in a fresh project."""
from pathlib import Path
from random import Random
import sys

import resvg_py

ink, paper, gold, red = "#191838", "#FFF4DB", "#FFCA44", "#FB5E4E"
mint, lagoon, sky, violet = "#79E2CC", "#137889", "#31346D", "#9283E3"
art = []


def emit(svg):
    art.append(svg)


def path(d, fill="none", stroke=ink, w=4):
    emit(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')


def oval(x, y, rx, ry, fill, stroke="none", w=4):
    emit(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')


def rect(x, y, w, h, color, r=0, stroke="none"):
    emit(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}" stroke="{stroke}" stroke-width="4"/>')


def start(x, y, scale=1, angle=0):
    emit(f'<g transform="translate({x} {y}) rotate({angle}) scale({scale})">')


def end():
    emit('</g>')


def star(x, y, s, color=gold):
    start(x, y, s)
    path("M0 -15 Q1 -2 9 0 Q1 2 0 15 Q-1 2 -9 0 Q-1 -2 0 -15", color, "none")
    end()


def night(seed):
    rng = Random(seed)
    rect(0, 0, 600, 800, "url(#night)")
    path("M-50 610 Q80 270 650 80 Q180 310 -50 760Z", "url(#dots)", "none")
    for i in range(130):
        x, y = rng.randrange(600), rng.randrange(800)
        if i % 11:
            r = rng.choice([1, 1, 1.5, 2])
            oval(x, y, r, r, rng.choice([mint, paper, violet]))
        else:
            star(x, y, rng.uniform(.38, 1.1), rng.choice([gold, paper, mint]))


def planet(x, y, scale):
    start(x, y, scale, -22)
    oval(0, 0, 84, 84, red, ink)
    path("M-81 -17Q0 -38 81 -17 M-65 47Q0 21 65 47", "none", gold, 8)
    path("M-78 -17C-258 14 -124 30 0 26S250 2 78 -17C165 8 98 9 0 11S-173 12 -78 -17Z", paper, ink)
    end()


def kitten(x, y, size, who="pip", face="happy", tilt=0):
    """The grown-up wears porthole glasses. Moon cats have antennae."""
    start(x, y, size, tilt)
    fur = {"pip": "#FF9547", "mum": paper, "moon": mint}[who]
    if who == "moon":
        path("M0 -34Q0 -70 19 -68")
        oval(19, -68, 7, 7, gold, ink, 3)
    path("M-55 -4L-53 -57Q-52 -65 -45 -61L-17 -41Q0 -46 17 -41L45 -61Q52 -65 53 -57L55 -4C66 54 -66 54 -55 -4Z", fur)
    path("M-45 -25L-44 -49L-28 -36ZM45 -25L44 -49L28 -36Z", red, "none")
    if who == "pip":
        path("M-17 -40L-13 -27M0 -41V-23M17 -40L13 -27", "none", "#C04A37", 7)
    if who == "mum":
        oval(0, -50, 9, 9, red, ink, 3)
        path("M-21 -48Q0 -82 21 -48", "none", red, 7)
        path("M-42 -10H42")
    for side in (-1, 1):
        start(side * 22, -9)
        if who == "mum":
            oval(0, 0, 18, 18, "#FFE495", ink)
        if face in ("sleep", "grin"):
            a = 10 if face == "sleep" else -10
            path(f"M-8 0Q0 {a} 8 0")
        else:
            oval(0, 0, 5, 8, ink)
            oval(1, -3, 1.7, 2, paper)
        oval(side * 11, 19, 8, 4, "#FA8277")
        end()
        for h in (0, 8):
            path(f"M{43*side} {h}l{23*side} {h-4}", "none", ink, 3)
    path("M-4 3H4L0 7Z", ink, ink, 2)
    if face == "shock":
        oval(0, 17, 6, 8, ink)
    elif face == "sad":
        path("M-8 20Q0 11 8 20")
    else:
        path("M-10 12Q-5 18 0 10Q5 18 10 12", "none", ink, 3)
    end()


def box(x, y, size, tilt=0, heart=False):
    start(x, y, size, tilt)
    rect(-70, -48, 140, 96, "#E19A58", 4, ink)
    path("M-67 30L67 5V45H-67Z", "url(#dots)", "none")
    path("M-13 -46H13V-19L4 -23L-6 -19L-13 -23Z", "#FFE6A5", "none")
    if heart:
        path("M0 26C-44 -4 -9 -15 0 0C9 -15 44 -4 0 26Z", red, ink, 3)
    else:
        path("M-54 32V10L-61 18M-54 10L-47 18M-36 32V10L-43 18M-36 10L-29 18", "none", ink, 3)
        rect(15, 5, 38, 26, paper)
        path("M20 13H48M20 20H39", "none", ink, 2)
    end()


def paws(x, y, scale, color):
    for dx in (-29, 29):
        oval(x + dx * scale, y, 11 * scale, 9 * scale, color, ink, 3 * scale)


def moon():
    oval(290, 1095, 735, 715, "#EAD5F8", ink)
    oval(290, 1115, 735, 715, violet)
    for x, y, s in [(530, 503, .7), (15, 574, 1), (76, 757, 1.5), (515, 697, .72), (294, 458, .5)]:
        oval(x, y + 6, 61*s, 16*s, "#EAD5F8")
        oval(x, y, 61*s, 16*s, sky)


def ship(x, y, size, angle):
    start(x, y, size, angle)
    path("M-57 115Q-18 280 0 360Q18 280 57 115", red, ink)
    path("M-36 122L0 269L36 122", gold, "none")
    path("M-30 128L0 211L30 128", paper, "none")
    path("M-77 -15L-153 140L-72 104 M77 -15L153 140L72 104", red)
    for dy in (75, -24, -123):
        box(0, dy, 1.1)
    path("M-90 -167L0 -275L90 -167Z", red)
    path("M0 -275L90 -167H40Z", "url(#dots)", "none")
    for dy, who in [(-115, "pip"), (-12, "mum")]:
        oval(0, dy, 47, 47, lagoon, ink)
        oval(0, dy, 39, 39, ink)
        kitten(0, dy+6, .54, who)
    end()


def bed(x, y, size, face="sleep"):
    start(x, y, size)
    kitten(0, -65, .93, "moon", face)
    box(0, 0, 1)
    paws(0, -48, 1, mint)
    end()


def draw(n):
    art.clear()
    emit('''<svg xmlns="http://www.w3.org/2000/svg" width="1602" height="2136"
        viewBox="0 0 600 800" stroke-linejoin="round" stroke-linecap="round">
      <defs>
        <linearGradient id="night" x2="0" y2="1">
          <stop stop-color="#161737"/><stop offset="1" stop-color="#43408A"/>
        </linearGradient>
        <pattern id="dots" width="7" height="7" patternUnits="userSpaceOnUse">
          <circle cx="2" cy="2" r="1.5" fill="#191838" opacity=".27"/>
        </pattern>
      </defs>''')
    night(n)
    if n == 1:
        rect(0, 0, 600, 800, mint)
        rect(152, 100, 296, 378, paper, 148, ink)
        rect(167, 115, 266, 348, sky, 133, ink)
        planet(331, 229, .48)
        star(227, 256, 1)
        star(354, 160, 1)
        for i in range(7):
            box(46, 730 - i*112, 1.17, 3 if i == 6 else 0)
            box(553, 730 - i*112, 1.17, -4 if i == 6 else 0)
        kitten(216, 410, 1.44, "mum", "sad", -8)
        kitten(382, 450, .98, "pip", "happy", 11)
        box(307, 616, 2.64)
        paws(207, 489, 1.5, paper)
        paws(391, 489, 1, "#FF9547")
        box(104, 715, 1.5)
        box(495, 715, 1.5)
        box(312, 731, .82, heart=True)
    elif n == 2:
        planet(90, 368, .68)
        oval(40, 1000, 485, 445, mint, ink)
        oval(40, 1020, 485, 445, lagoon)
        for i in range(6):
            path(f"M{110+i*134} 520l-220 280", "none", mint, 2)
        ship(320, 390, 1.18, 35)
    elif n == 3:
        planet(470, 160, .45)
        ship(118, 291, .54, 65)
        moon()
        for i in range(3):
            kitten(155+i*145, 548, 1.25, "moon", "sad", 7*i-7)
        box(300, 674, 2.05)
        for i in range(3):
            paws(165+i*135, 576, 1.15, mint)
        for i in range(3):
            path(f"M{290+i*20} 407l{(i-1)*15} -29", "none", gold, 7)
    elif n == 4:
        moon()
        for i in range(3):
            kitten(80 + i*82, 490, .8, "moon", "sad")
        box(162, 568, 1.26)
        kitten(389, 451, 1.04, "pip", "shock", -10)
        kitten(516, 446, 1.13, "mum", "sad", 10)
        box(464, 564, 1.52)
    elif n == 5:
        moon()
        for i in range(3):
            box(170 + i*142, 390, 1.02, (i-1)*14)
        path("M88 289L120 170L214 256Z", red)
        path("M375 228L484 140L471 231Z", red)
        for i in range(2):
            oval(260+i*62, 249-i*60, 33, 33, lagoon, ink)
            oval(260+i*62, 249-i*60, 24, 24, ink)
        start(435, 297, .76, 25)
        path("M-6 0L41 -70L49 -69L-10 23H-18ZM6 0L-41 -70L-49 -69L10 23H18Z", paper)
        oval(-15, 21, 12, 14, red, ink)
        oval(15, 21, 12, 14, red, ink)
        oval(-15, 21, 5, 6, sky)
        oval(15, 21, 5, 6, sky)
        end()
        kitten(164, 580, 1.6, "mum", "grin", -6)
        kitten(393, 603, 1.16, "pip", "grin", 8)
        box(270, 739, 2.3)
        paws(153, 627, 1.6, paper)
        paws(388, 627, 1.16, "#FF9547")
    elif n == 6:
        planet(476, 124, .47)
        moon()
        for i in range(3):
            oval(120+i*180, 564, 84, 17, sky)
            bed(120+i*180, 512, 1.1)
        star(36, 308, 1.5)
        star(211, 322, .9)
        star(566, 302, 1.4)
        for x, angle in [(120, -20), (300, 0), (480, 20)]:
            start(x, 242, .88, angle)
            oval(0, 0, 79, 59, paper, ink)
            oval(-5, 78, 10, 10, paper, ink)
            oval(-11, 104, 6, 6, paper, ink)
            if x == 120:
                path("M-54 0 L-33 -23 L-33 -8 Q17 -46 53 0 Q17 46 -33 8 L-33 23Z", red)
                oval(25, -5, 4, 4, ink)
            elif x == 300:
                planet(0, 0, .39)
            else:
                box(0, 0, .59, -10)
            end()
    elif n == 7:
        moon()
        kitten(170, 435, 1.86, "pip", "shock", -8)
        kitten(449, 385, 2.16, "mum", "grin", 4)
        box(316, 641, 3)
        paws(153, 494, 1.65, "#FF9547")
        paws(464, 494, 1.9, paper)
    elif n == 8:
        planet(517, 198, .46)
        start(316, 400, 1.16, 24)
        path("M-35 45L0 269L35 45", red)
        path("M-25 45L0 197L25 45", gold, "none")
        kitten(-39, -94, .94, "mum", "grin", -13)
        kitten(47, -80, .76, "pip", "happy", 12)
        box(0, 0, 1.16, heart=True)
        paws(-35, -54, .82, paper)
        paws(46, -54, .67, "#FF9547")
        end()
    emit("</svg>")
    return resvg_py.svg_to_bytes(svg_string="".join(art))


if __name__ == "__main__":
    for number in range(1, 9):
        with (Path(sys.argv[1]) / "art" / f"{number:03}.png").open("xb") as file:
            file.write(draw(number))
