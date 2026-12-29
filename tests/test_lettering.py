import hashlib
import sys
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest import mock

import reportlab
from PIL import Image, ImageChops
from pypdf import PdfReader
from reportlab.pdfgen.canvas import Canvas

SKILL = Path(__file__).resolve().parents[1] / "skills/personalized-comics"
sys.path.insert(0, str(SKILL / "scripts"))
import lettering

VERA = Path(reportlab.__file__).parent / "fonts/VeraBd.ttf"
# Czech letters that the bundled Vera font contains, then a pangram that needs a fuller font.
PARTIAL = "\u010cau, \u017e\u00e1bo!"
PANGRAM = ("P\u0159\u00edli\u0161 \u017elu\u0165ou\u010dk\u00fd k\u016f\u0148 "
           "\u00fap\u011bl \u010f\u00e1belsk\u00e9 \u00f3dy.")
SIZE = 400


class Lettering(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def line(self, **options):
        return dict(dict(kind="speech", text="Pencil next time.", box=[.2, .2, .5, .3]), **options)

    def draw(self, *lines):
        out = BytesIO()
        doc = Canvas(out, pagesize=(SIZE, SIZE), invariant=1)
        lettering.draw(doc, self.root, lines, 0, 0, SIZE, SIZE)
        doc.save()
        return out.getvalue()

    def text(self, *lines):
        return " ".join(PdfReader(BytesIO(self.draw(*lines))).pages[0].extract_text().split())

    def image(self, *lines):
        import pypdfium2
        return pypdfium2.PdfDocument(self.draw(*lines))[0].render(scale=2).to_pil().convert("RGB")

    def bundled_only(self):
        return mock.patch.object(lettering, "installed", lambda: {"verabd.ttf": VERA})

    def test_hidden_tail_near_corner(self):
        for shape in ("round", "box", "whisper"):
            with self.assertRaisesRegex(ValueError, "inside its balloon"):
                self.draw(self.line(balloon=shape, box=[.2,.2,.5,.2], tail=[.68,.38]))

    def test_plain_lines_keep_original_drawing(self):
        with mock.patch.object(lettering, "draw_balloon") as styled, self.bundled_only():
            data = self.draw(self.line(tail=[.3, .9]), self.line(kind="caption", text="Caf\u00e9"))
        styled.assert_not_called()
        page = PdfReader(BytesIO(data)).pages[0]
        fonts = {f.get_object()["/BaseFont"] for f in page["/Resources"]["/Font"].values()}
        self.assertLessEqual(fonts, {"/Helvetica", "/Helvetica-Bold"})
        stream = page.get_contents().get_data().decode("latin1")
        self.assertIn("1.3 w", stream)
        self.assertIn("174 260 m 120 40 l 186 260 l", stream)

    def test_designs_stay_inside_box(self):
        blank = Image.new("RGB", (SIZE*2, SIZE*2), "white")
        # Allow half the original outline plus one antialiased pixel.
        limit = (.2*SIZE*2-3, .2*SIZE*2-3, .7*SIZE*2+3, .5*SIZE*2+3)
        lines = [self.line(balloon=name, text="No!") for name in lettering.BALLOONS]
        lines += [self.line(kind="sfx", text="CR\u00c2C!\nBOOM", sfx_style=name, angle=angle)
                  for name in lettering.SFX for angle in (-45, 0, 30)]
        seen = set()
        for line in lines:
            with self.subTest(line=line):
                image = self.image(line)
                left, top, right, bottom = ImageChops.difference(image, blank).getbbox()
                self.assertGreaterEqual(left, limit[0])
                self.assertGreaterEqual(top, limit[1])
                self.assertLessEqual(right, limit[2])
                self.assertLessEqual(bottom, limit[3])
                seen.add(image.tobytes())
        self.assertEqual(len(seen), len(lines))

    def test_tail_joins_balloon_and_reaches_tip(self):
        for style in lettering.TAILS:
            with self.subTest(style=style):
                image = self.image(self.line(tail=[.45, .9], tail_style=style, balloon="round"))
                # No outline crosses the join on the axis from the balloon to the tip.
                column = [image.getpixel((round(.45*SIZE*2), y)) for y in range(380, 480)]
                self.assertGreater(min(min(pixel) for pixel in column), 200)
                around = image.crop((355, 708, 366, 724)).convert("L")
                self.assertLess(around.getextrema()[0], 100)
        with self.assertRaisesRegex(ValueError, "Tail ends inside"):
            self.draw(self.line(tail=[.45, .4], tail_style="curved"))

    def test_thought_bubbles(self):
        image = self.image(self.line(kind="thought", balloon="cloud", tail=[.45, .9]))
        self.assertLess(image.crop((350, 705, 371, 730)).convert("L").getextrema()[0], 100)

    def test_czech_with_bundled_font(self):
        with self.bundled_only():
            self.assertIn(PARTIAL, self.text(self.line(text=PARTIAL)))
            decomposed = PARTIAL.replace("\u010c", "C\u030c")
            self.assertIn(PARTIAL, self.text(self.line(text=decomposed)))
            with self.assertRaisesRegex(ValueError, "font.ttf"):
                self.draw(self.line(text=PANGRAM))

    def test_czech_with_system_font(self):
        try:
            lettering.select("sans", PANGRAM + PANGRAM.upper())
        except ValueError:
            self.skipTest("No system font with full Czech coverage")
        for words in (PANGRAM, PANGRAM.upper()):
            self.assertIn(words, self.text(self.line(text=words, box=[.1, .1, .8, .4])))

    def test_one_automatic_font_per_page(self):
        with self.bundled_only():
            found = lettering.assign(self.root, [self.line(), self.line(text=PARTIAL),
                                                 self.line(font="serif")])
        self.assertEqual(found[0][0], found[1][0])
        self.assertTrue(found[0][0].startswith("Lettering-"))
        self.assertEqual(found[2][0], "Times-Bold")

    def test_font_choices_and_signature(self):
        with self.bundled_only():
            for choice in ("sans", "serif", "mono", "vera"):
                self.assertIn("Pencil", self.text(self.line(font=choice)))
            for choice in ("comic", "display", "book"):
                with self.assertRaises(ValueError):
                    self.draw(self.line(font=choice))
            self.assertEqual(lettering.font_signature(self.root, []), "")
            self.assertEqual(lettering.font_signature(self.root, [self.line()]), "")
            checksum = hashlib.sha256(VERA.read_bytes()).hexdigest()
            self.assertEqual(lettering.font_signature(self.root, [self.line(text=PARTIAL)]), checksum)
            missing = [self.line(font="comic")]
            self.assertEqual(lettering.font_signature(self.root, missing), "unavailable")

    def test_project_font(self):
        (self.root / "font.ttf").write_bytes(VERA.read_bytes())
        found = lettering.assign(self.root, [self.line(), self.line(font="book"),
                                             self.line(font="sans")])
        self.assertEqual([name for name, _, _ in found], ["BookFont", "BookFont", "Helvetica-Bold"])
        self.assertEqual(lettering.font_signature(self.root, [self.line()]), "")
        with self.assertRaisesRegex(ValueError, "Missing glyph in font.ttf"):
            self.draw(self.line(text=PANGRAM))

    def test_unsupported_scripts_are_refused(self):
        for words in ("\u0645\u0631\u062d\u0628\u0627", "\u05e9\u05dc\u05d5\u05dd",
                      "\u0928\u092e\u0938\u094d\u0924\u0947"):
            with self.subTest(words=words), self.assertRaisesRegex(ValueError, "external lettering"):
                self.draw(self.line(text=words))

    def test_invalid_options(self):
        for options in (
            dict(font="unknown"), dict(balloon="square"), dict(tail_style="curved"),
            dict(tail=[.5, .9], tail_style="bent"), dict(sfx_style="pop"),
            dict(kind="sfx", balloon="oval"), dict(kind="sfx", color="#FF0000"),
            dict(kind="sfx", sfx_style="pop", color="red"),
            dict(kind="sfx", sfx_style="pop", angle=60),
            dict(kind="sfx", sfx_style="pop", angle=float("nan")),
        ):
            with self.subTest(options=options), self.assertRaises(ValueError):
                lettering.validate(self.line(**options))

    def test_overflow(self):
        for options in (dict(balloon="burst"), dict(kind="sfx", sfx_style="impact")):
            with self.subTest(options=options), self.assertRaisesRegex(ValueError, "overflow"):
                self.draw(self.line(text="A"*300, **options))

    def test_balanced_rows(self):
        text = "Keep every row about the same length please now"
        rows = lettering.wrap(text, "Helvetica-Bold", 16, 340)
        even = lettering.balance(text, "Helvetica-Bold", 16, rows)
        self.assertEqual(len(even), len(rows))
        self.assertEqual(" ".join(even), text)
        self.assertLess(lettering.widest(even, "Helvetica-Bold", 16),
                        lettering.widest(rows, "Helvetica-Bold", 16))


if __name__ == "__main__":
    unittest.main()
