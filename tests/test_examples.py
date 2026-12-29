from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


class PublishedExamples(unittest.TestCase):
    def test_editable_proofs(self):
        for name, count in (("birthday", 4), ("family", 8), ("romance", 2)):
            with self.subTest(sample=name), tempfile.TemporaryDirectory() as temp:
                root = Path(temp) / "new book"
                subprocess.run([sys.executable, ROOT / "docs/rebuild.py", name, root],
                               cwd=temp, check=True, stdout=subprocess.PIPE)
                original = PdfReader(ROOT / "docs" / name / "digital.pdf")
                for edition in ("digital", "A5"):
                    proof = PdfReader(root / "proofs/1" / f"{edition}.pdf")
                    self.assertEqual(len(proof.pages), count)
                    for a, b in zip(original.pages, proof.pages, strict=True):
                        self.assertEqual(a.extract_text().split(), b.extract_text().split())
                self.assertFalse((root / "approved.json").exists())
