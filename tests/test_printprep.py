import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from PIL import Image
from pypdf import PdfReader

SKILL = Path(__file__).resolve().parents[1] / "skills/personalized-comics"
sys.path.insert(0, str(SKILL / "scripts"))
import comic
import printprep

MM = 72/25.4
A4 = comic.SIZES["A4"]


class Print(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "book"
        comic.init(self.root, 2, "noir", "English")
        self.line = dict(panel=1, speaker="-", kind="caption", text="Dawn.", box=[.3, .3, .4, .1])
        self.book = dict(title="Test", language="English", style="noir", direction="LTR",
                         cast={"cat": "A grey cat"}, continuity="", pages=[
                             dict(scene="Sea", cast=["cat"], lines=[self.line]),
                             dict(scene="Sky", cast=[], lines=[])])
        self.save()
        for i in (1, 2):
            self.art(i)

    def test_companion_edition_overflow(self):
        self.line["text"] = "Dawn. " * 8
        self.save()
        with self.assertRaisesRegex(ValueError, "preflight failed"):
            with redirect_stdout(StringIO()):
                comic.run(self.root, "proof", 0, "A4", 95, 300, bleed=3)
        self.assertFalse((self.root / "proofs").exists())
        with self.assertRaisesRegex(ValueError, "overflow"):
            with redirect_stdout(StringIO()):
                comic.run(self.root, "proof", 0, "A4", 95, 300)
        self.assertEqual(list((self.root / "proofs").iterdir()), [])

    def save(self):
        comic.write(self.root / "book.json", self.book)

    def art(self, page, size=(720, 1010), color="navy", mode="RGB"):
        Image.new(mode, size, color).save(self.root / f"art/{page:03}.png")

    def call(self, command, page=0, bleed=0, safe=5, dpi=300, margin=10):
        with redirect_stdout(StringIO()) as self.out:
            comic.run(self.root, command, page, "A4", margin, dpi, bleed, safe)
        return self.out.getvalue()

    def approve(self):
        for i in (1, 2):
            self.call("approve", i)

    def rejects(self, message, **options):
        with self.assertRaisesRegex(ValueError, "Print preflight failed: 001.png"):
            self.call("preflight", **{"bleed": 3, **options})
        self.assertIn(message, self.out.getvalue())

    def test_bleed_boxes(self):
        self.approve()
        self.call("export", bleed=3)
        folder = self.root / "exports/1"
        self.assertEqual({p.name for p in folder.iterdir()}, {"A4.pdf", "digital.pdf", "A4-bleed.pdf"})
        pdf = PdfReader(folder / "A4-bleed.pdf")
        self.assertEqual(len(pdf.pages), 2)
        full = [0, 0, 216*MM, 303*MM]
        trim = [3*MM, 3*MM, 213*MM, 300*MM]
        for page in pdf.pages:
            for box, expected in ((page.mediabox, full), (page.bleedbox, full), (page.trimbox, trim)):
                for a, b in zip(box, expected):
                    self.assertAlmostEqual(float(a), b, places=2)
        self.assertIn("Dawn.", pdf.pages[0].extract_text())

    def test_default_export_unchanged(self):
        self.approve()
        self.assertNotIn("Preflight", self.call("export"))
        folder = self.root / "exports/1"
        self.assertEqual({p.name for p in folder.iterdir()}, {"A4.pdf", "digital.pdf"})
        page = PdfReader(folder / "A4.pdf").pages[0]
        self.assertNotIn("/TrimBox", page)
        self.assertAlmostEqual(float(page.mediabox.width), 210*MM, places=2)

    def test_layout(self):
        place = printprep.layout(A4, (2160, 3030), bleed=3)
        self.assertAlmostEqual(place["ppi"], 254)
        self.assertAlmostEqual(place["crop"], 0)
        for art in ((2160, 3060), (2190, 3030)):
            place = printprep.layout(A4, art, bleed=3)
            x, y, w, h = place["art"]
            self.assertLessEqual(max(x, y), 1e-6)
            self.assertGreaterEqual(x+w, place["page"][0]-1e-6)
            self.assertGreaterEqual(y+h, place["page"][1]-1e-6)
            self.assertAlmostEqual(w/h, art[0]/art[1])
        margin = printprep.layout(A4, (1900, 2770))
        self.assertAlmostEqual(margin["art"][0], 10*MM)
        self.assertEqual(margin["crop"], 0)
        for options in (dict(bleed=-1), dict(bleed=float("nan")), dict(bleed=26), dict(margin=105)):
            with self.assertRaises(ValueError):
                printprep.layout(A4, (100, 140), **options)

    def test_resolution(self):
        text = self.call("preflight", bleed=3)
        self.assertIn("page 216 x 303 mm, art 720 x 1010 px, 84.7 ppi", text)
        self.assertIn("WARN resolution", text)
        self.assertNotIn("WARN resolution", self.call("preflight", bleed=3, dpi=84))
        self.assertFalse((self.root / "exports").exists())

    def test_aspect_rejected_before_writing(self):
        self.approve()
        for size in ((1000, 1500), (1000, 1000), (1500, 1000)):
            self.art(1, size)
            self.rejects("aspect ratio")
            self.call("approve", 1)
            with self.assertRaisesRegex(ValueError, "preflight failed"):
                self.call("export", bleed=3)
            self.assertFalse((self.root / "exports").exists())
            self.call("preflight")  # White margins never crop.

    def test_lettering_edges(self):
        for box, edge in (([0, .3, .3, .1], "left"), ([.7, .3, .3, .1], "right"),
                          ([.3, 0, .3, .1], "top"), ([.3, .9, .3, .1], "bottom")):
            self.line["box"] = box
            self.save()
            self.rejects(f"cut off at the {edge} trim edge")
        self.line["box"] = [.02, .3, .3, .1]  # 1.3 mm inside trim
        self.save()
        self.rejects("outside the 5 mm safe area at the left")
        self.call("preflight", bleed=3, safe=1)

    def test_tail(self):
        self.line.update(speaker="cat", kind="speech", tail=[1, .5])
        self.save()
        self.rejects("tail would be cut off at the right trim edge")
        self.line["tail"] = [.96, .5]
        self.save()
        self.assertIn("WARN lettering box 1 (panel 1): tail enters", self.call("preflight", bleed=3))
        self.line.update(speaker="-", kind="caption", tail=[1, .5])  # Captions draw no tail.
        self.save()
        self.assertNotIn("tail", self.call("preflight", bleed=3))

    def test_other_findings(self):
        self.assertIn("Helvetica-Bold, which is not embedded", self.call("preflight", bleed=3))
        self.line["font"] = "vera"
        self.save()
        self.assertNotIn("not embedded", self.call("preflight", bleed=3))
        self.art(1, color=(0, 0, 0, 90), mode="RGBA")
        self.assertIn("transparent pixels", self.call("preflight", bleed=3))
        self.art(1, color=(0, 0, 0, 255), mode="RGBA")
        self.assertNotIn("transparent pixels", self.call("preflight", bleed=3))
        self.line["text"] = "word " * 300
        self.save()
        self.rejects("Lettering overflow")

    def test_bad_settings(self):
        for options in (dict(safe=-1), dict(safe=105), dict(safe=float("nan")), dict(dpi=0), dict(bleed=-3)):
            with self.assertRaises(ValueError):
                self.call("preflight", **options)
        self.approve()
        with self.assertRaises(ValueError):
            self.call("export", bleed=-3)
        self.assertFalse((self.root / "exports").exists())

    def test_cli(self):
        def cli(*args):
            return subprocess.run([sys.executable, SKILL / "scripts/comic.py", *args],
                                  capture_output=True, text=True)
        good = cli("preflight", self.root, "--bleed", "3", "--safe", "4")
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertIn("safe area 4 mm", good.stdout)
        self.assertEqual(cli("proof", self.root, "--bleed", "3").returncode, 0)
        self.assertTrue((self.root / "proofs/1/A4-bleed.pdf").exists())
        self.art(1, (1000, 1500))
        bad = cli("preflight", self.root, "--bleed", "3")
        self.assertEqual(bad.returncode, 2)
        self.assertIn("001.png FAIL", bad.stdout)


if __name__ == "__main__":
    unittest.main()
