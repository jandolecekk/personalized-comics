import json
import sys
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Text

SKILL = Path(__file__).resolve().parents[1] / "skills/personalized-comics"
sys.path.insert(0, str(SKILL / "scripts"))
import comic


class Production(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "draft"
        comic.init(self.root, 2, "noir", "English")
        self.book = json.loads((SKILL / "SKILL.md").read_text().split("```json")[1].split("```")[0])
        self.book["pages"].append(dict(scene="Silent empty sea", cast=[], lines=[]))
        comic.write(self.root / "book.json", self.book)

    def call(self, cmd, page=0):
        with redirect_stdout(StringIO()) as out:
            comic.run(self.root, cmd, page, "A4", 10, 300)
        return out.getvalue()

    def cli(self, *args):
        return subprocess.check_output(
            [sys.executable, SKILL / "scripts/comic.py", *args], text=True)

    def test_references_and_single_proof(self):
        self.book["references"] = {"keeper": ["private.png"]}
        comic.write(self.root / "book.json", self.book)
        photo = self.root / "refs/private.png"
        Image.new("RGB", (20, 30)).save(photo)
        self.assertNotIn("private.png", self.cli("sheets", self.root))
        for page in (1, 2):
            Image.new("RGB", (80, 90)).save(self.root / f"art/{page:03}.png")
            self.call("approve", page)
            if page == 1:
                self.call("proof", page)
                self.assertEqual(len(PdfReader(self.root / "proofs/1/digital.pdf").pages), 1)
        Image.new("RGB", (21, 30)).save(photo)
        status = self.call("status")
        self.assertIn("001 review (references changed)", status)
        self.assertIn("002 approved", status)
        del self.book["references"]
        comic.write(self.root / "book.json", self.book)
        self.assertIn("references changed", self.call("status"))

    def test_private_review(self):
        self.book["references"] = {"keeper": ["secret.png"]}
        self.book["pages"] += self.book["pages"] * 4
        comic.write(self.root / "book.json", self.book)
        Image.new("RGB", (20, 30)).save(self.root / "refs/secret.png")
        Image.new("RGB", (40, 50)).save(self.root / "art/001.png")
        result = Path(self.cli("compare", self.root, "--character", "keeper").strip())
        self.assertEqual(result.parent, self.root / "proofs")
        self.assertFalse((self.root / "exports").exists())
        pdf = PdfReader(result)
        self.assertEqual(len(pdf.pages), 1)
        words = pdf.pages[0].extract_text()
        self.assertNotIn("secret", words)
        self.assertNotIn("Page 2", words)
        self.assertIn("Page 3 / missing art", words)
        self.assertEqual(len(pdf.pages[0].images), 2)
        full = PdfReader(self.cli("compare", self.root).strip())
        self.assertEqual(len(full.pages), 2)

    def test_recurring_design(self):
        self.book["designs"] = {"pier": "A cracked oak pier"}
        self.book["pages"][1]["designs"] = ["pier"]
        self.book["references"] = {"pier": ["oak.png"]}
        comic.write(self.root / "book.json", self.book)
        ref = self.root / "refs/oak.png"
        Image.new("RGB", (20, 20)).save(ref)
        self.assertIn("A cracked oak pier", self.cli("sheets", self.root))
        self.assertNotIn("oak pier", comic.plan(self.root)["001"])
        self.assertIn("oak pier", comic.plan(self.root)["002"])
        for n in (1, 2):
            Image.new("RGB", (50, 50)).save(self.root / f"art/{n:03}.png")
            self.call("approve", n)
        Image.new("RGB", (21, 21)).save(ref)
        self.assertEqual(self.call("status").splitlines(),
                         ["001 approved", "002 review (references changed)"])
        proof = PdfReader(self.cli("compare", self.root, "--character", "pier").strip())
        self.assertNotIn("Page 1", proof.pages[0].extract_text())
        self.assertIn("Design 1", proof.pages[0].extract_text())

    def test_compare_pixels(self):
        from compare import review_image
        for mode, value, expected in (("I;16", 30000, 116), ("RGBA", (0, 0, 0, 0), 255)):
            result = review_image(Image.new(mode, (5, 5), value))
            self.assertEqual(result.getpixel((0, 0)), (expected,)*3)

    def test_invalid_font(self):
        self.book["pages"][0]["lines"][0]["box"] = [.1, .1, .6, .2]
        comic.write(self.root / "book.json", self.book)
        Image.new("RGB", (50, 50)).save(self.root / "art/001.png")
        (self.root / "font.ttf").write_bytes(b"not a font")
        self.assertIn("001 review", self.call("status"))
        for cmd in ("approve", "export"):
            with self.assertRaisesRegex(ValueError, "Check lettering fonts"):
                self.call(cmd, 1)
        with self.assertRaisesRegex(ValueError, "Invalid font.ttf"):
            self.call("proof", 1)

    def test_reference_escape(self):
        self.book["references"] = {"keeper": ["../book.json"]}
        comic.write(self.root / "book.json", self.book)
        with self.assertRaisesRegex(ValueError, "unsafe reference"):
            self.call("plan")

    def test_script(self):
        story = self.cli("script", self.root)
        self.assertIn("keeper (speech) — Pencil next time.", story)
        self.assertIn("*Silent page*", story)
        self.assertLess(story.index("Pencil"), story.index("Page 2"))

    def test_states(self):
        self.book["pages"][0]["after"] = {"label": "gone"}
        self.book["pages"][1]["before"] = {"label": "attached"}
        comic.write(self.root / "book.json", self.book)
        self.assertIn("Page 2", self.cli("lint", self.root))
        self.assertIn("gone", comic.plan(self.root)["001"])

    def test_edit_lettering(self):
        line = self.book["pages"][0]["lines"][2]
        line.update(box=[.1, .7, .4, .14], tail=[.2, .95])
        comic.write(self.root / "book.json", self.book)
        for i in [1, 2]:
            Image.new("RGB", (300, 400), "white").save(self.root / f"art/{i:03}.png")
        before = comic.plan(self.root)
        self.assertNotIn(line["text"], before["001"])
        self.call("proof")
        self.assertIn(line["text"], PdfReader(self.root / "proofs/1/digital.pdf").pages[0].extract_text())
        for i in [1, 2]:
            self.call("approve", i)
        line["text"] = "Permanent ink."
        comic.write(self.root / "book.json", self.book)
        self.assertEqual(before, comic.plan(self.root))
        self.assertEqual(self.call("status").splitlines(), ["001 review (lettering changed)", "002 approved"])
        with self.assertRaises(ValueError):
            self.call("export")
        self.call("approve", 1)
        self.call("export")
        for edition in ["A4", "digital"]:
            pdf = PdfReader(self.root / f"exports/1/{edition}.pdf")
            self.assertIn(line["text"], pdf.pages[0].extract_text())
        line["text"] = "A" * 300
        comic.write(self.root / "book.json", self.book)
        with self.assertRaisesRegex(ValueError, "overflow"):
            self.call("proof")
        line["box"][0] = .9
        comic.write(self.root / "book.json", self.book)
        with self.assertRaisesRegex(ValueError, "outside"):
            comic.plan(self.root)

    def test_bundled_demo(self):
        for name in ("gallery-1", "gallery-2", "lighthouse"):
            with Image.open(SKILL / "assets" / (name + ".png")) as im:
                im.verify()
        dest = self.root.parent / "bundled example"
        subprocess.check_output([sys.executable, SKILL / "scripts/run.py", "example", dest])
        (dest / "art/001.png").write_bytes((SKILL / "assets/lighthouse.png").read_bytes())
        self.cli("approve", dest, "--page", "1")
        self.cli("export", dest)
        for name in ("digital", "A4"):
            self.assertEqual(len(PdfReader(dest / "exports/1" / (name + ".pdf")).pages), 1)

    def test_catalog(self):
        output = self.cli("styles")
        for style in comic.STYLES:
            self.assertIn(style + " — ", output)

    def test_example(self):
        target = self.root.parent / "example"
        self.cli("example", target)
        self.assertIn("Pencil next time.", (target / "prompts/001.txt").read_text())

    def test_roundtrip(self):
        self.assertIn("missing", self.call("plan"))
        for i in [1, 2]:
            Image.new("RGB", (300, 400), (100*i, 20, 10)).save(self.root / f"art/{i:03}.png")
            self.call("approve", i)
        self.assertIn("LOW", self.call("export"))
        for filename, width in [("A4", 210*72/25.4), ("digital", 540)]:
            pdf = PdfReader(self.root / f"exports/1/{filename}.pdf")
            self.assertEqual(len(pdf.pages), 2)
            for i, page in enumerate(pdf.pages, 1):
                self.assertAlmostEqual(float(page.mediabox.width), width, places=3)
                self.assertEqual(page.images[0].image.getpixel((1, 1))[0], i*100)
        self.book["cast"]["gull"] = "White gull"
        comic.write(self.root / "book.json", self.book)
        self.assertEqual(self.call("plan").splitlines(), ["001 review (prompt changed)", "002 approved"])
        with self.assertRaises(ValueError):
            self.call("export")
        Image.new("RGB", (20, 30)).save(self.root / "art/002.png")
        self.assertIn("002 review (art changed)", self.cli("status", self.root))

    def test_styles_and_speaker(self):
        for style in comic.STYLES:
            self.book["style"] = style
            self.assertIn(comic.STYLES[style], next(comic.prompts(self.book)))
        self.book["pages"][0]["lines"][2]["speaker"] = "ghost"
        with self.assertRaises(ValueError):
            list(comic.prompts(self.book))

    def test_annotation(self):
        pdf = PdfWriter()
        pdf.add_blank_page(width=400, height=500)
        pdf.add_annotation(0, Text(rect=(10, 30, 80, 90), text="Change the hat"))
        path = self.root / "review.pdf"
        pdf.write(path)
        with redirect_stdout(StringIO()) as out:
            comic.notes(path)
        note = json.loads(out.getvalue())
        self.assertEqual((note["page"], note["text"]), (1, "Change the hat"))
