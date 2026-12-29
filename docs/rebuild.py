# /// script
# requires-python = ">=3.10"
# dependencies = ["pypdf>=6,<7", "pillow>=12,<13", "reportlab>=4,<5"]
# ///
"""Recover clean art from one of the three known sample PDFs, then proof it."""
import argparse
import json
from pathlib import Path
import shutil
import sys

from pypdf import PdfReader

DOCS = Path(__file__).resolve().parent
sys.path.insert(0, str(DOCS.parent / "skills/personalized-comics/scripts"))
import comic


def rebuild(sample, root):
    source = DOCS / sample
    book = json.loads((source / "book.json").read_text(encoding="utf8"))
    comic.init(root, len(book["pages"]), book["style"], book["language"])
    comic.write(root / "book.json", book)
    if sample == "birthday":
        shutil.copyfile(source / "portrait.png", root / "refs/portrait.png")
    pdf = PdfReader(source / "digital.pdf")
    for n, (page, scene) in enumerate(zip(pdf.pages, book["pages"], strict=True), 1):
        words = " ".join(line["text"] for line in scene["lines"])
        if page.extract_text().split() != words.split() or len(page.images) != 1:
            raise ValueError(f"{sample} page {n} no longer matches the editable source")
        page.images[0].image.save(root / f"art/{n:03}.png")
    for command in ("plan", "proof"):
        comic.run(root, command, 0, "A5", 10, 300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=["birthday", "family", "romance"])
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    rebuild(args.sample, args.project)
