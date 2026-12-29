"""Private visual continuity proof. Never include these pages in an export."""
from io import BytesIO
from pathlib import Path
from tempfile import mkstemp
import os

from PIL import Image, ImageOps
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas


def review_image(source):
    image = ImageOps.exif_transpose(source)
    if image.mode.startswith("I;16"):
        image = image.convert("I").point(lambda value: value * (1/257)).convert("L")
    if image.has_transparency_data:
        layer = image.convert("RGBA")
        image = Image.new("RGB", layer.size, "white")
        image.paste(layer, mask=layer.getchannel("A"))
    image.thumbnail((432, 550))
    return image.convert("RGB")


def compare(root, book, who=None):
    keys = [*book["cast"], *book.get("designs", {})]
    if who is not None and who not in keys:
        raise ValueError("Choose a cast or design ID")
    items = []
    for index, key in enumerate(keys, 1):
        if who is None or who == key:
            for n, filename in enumerate(book.get("references", {}).get(key, []), 1):
                tag = f"Cast {index}" if key in book["cast"] else f"Design {index-len(book['cast'])}"
                items.append((f"{tag} / ref {n}", root / "refs" / filename))
    for number, page in enumerate(book["pages"], 1):
        if who is None or who in page["cast"] or who in page.get("designs", []):
            items.append((f"Page {number}", root / "art" / f"{number:03}.png"))
    if not items:
        raise ValueError("No matching pages or references")
    output = BytesIO()
    doc = Canvas(output, pagesize=(960, 720))
    doc.setTitle("Private continuity review")
    for start in range(0, len(items), 8):
        doc.setFillColorRGB(.08, .14, .22)
        doc.rect(0, 0, 960, 720, stroke=0, fill=1)
        doc.setFillColorRGB(1, .84, .45)
        doc.setFont("Helvetica-Bold", 17)
        doc.drawString(22, 684, "PRIVATE   /   Visual continuity review")
        doc.setFont("Helvetica", 12)
        doc.drawRightString(938, 684, "Check faces, scale, costume, props and screen direction")
        for i, (label, path) in enumerate(items[start:start+8]):
            x, y = 22 + 232*(i % 4), 390 - 324*(i // 4)
            if path.is_file():
                with Image.open(path) as source:
                    doc.drawImage(ImageReader(review_image(source)), x, y, 216, 275,
                                  preserveAspectRatio=True)
            else:
                label += " / missing art"
            doc.setFont("Helvetica-Bold", 13)
            doc.drawString(x, y-20, label)
        doc.showPage()
    doc.save()
    folder = root / "proofs"
    folder.mkdir(exist_ok=True)
    if folder.is_symlink():
        raise ValueError("Use a local proofs directory")
    fd, name = mkstemp(prefix="private-review-", suffix=".pdf", dir=folder)
    with os.fdopen(fd, "wb") as stream:
        stream.write(output.getvalue())
    return Path(name)
