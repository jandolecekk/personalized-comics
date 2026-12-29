import base64
from io import BytesIO
from pathlib import Path
import re
import sys
import tempfile
import unittest

from PIL import Image
from reportlab.pdfgen.canvas import Canvas

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/personalized-comics/scripts"))
try:
    import mobile
except ModuleNotFoundError as error:
    if error.name != "pypdfium2":
        raise
    mobile = None


@unittest.skipUnless(mobile, "Optional mobile export needs pypdfium2")
class MobileTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.pdf = Path(folder.name) / "digital.pdf"

    def make_pdf(self, last_height=180):
        doc = Canvas(str(self.pdf), pagesize=(360, 540))
        doc.setTitle("Private metadata")
        doc.drawString(40, 100, "Vector lettering")
        doc.showPage()
        doc.setPageSize((360, last_height))
        doc.showPage()
        doc.save()

    def test_self_contained(self):
        self.make_pdf()
        html = mobile.render(self.pdf, 360, "Čaj <script>").read_text(encoding="utf-8")
        self.assertIn("Čaj &lt;script&gt;", html)
        self.assertNotIn("<script", html)
        self.assertNotIn("Private metadata", html)
        self.assertIn('href="#p2"', html)
        pages = re.findall(r'src="data:image/jpeg;base64,([^"]+)"', html)
        self.assertEqual(len(pages), 2)
        for data, height in zip(pages, (540, 180)):
            with Image.open(BytesIO(base64.b64decode(data, validate=True))) as image:
                self.assertEqual(image.size, (360, height))
                if height == 540:
                    self.assertLess(image.convert("L").getextrema()[0], 100)
        with self.assertRaises(FileExistsError):
            mobile.render(self.pdf)
        self.assertEqual(self.pdf.with_name("mobile.html").read_text(encoding="utf-8"), html)

    def test_no_partial_output(self):
        self.make_pdf(last_height=9000)
        for width in (0, 360, 9999):
            with self.assertRaises(ValueError):
                mobile.render(self.pdf, width)
            self.assertFalse(self.pdf.with_name("mobile.html").exists())
