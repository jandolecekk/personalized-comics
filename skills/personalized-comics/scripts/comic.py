# /// script
# requires-python = ">=3.10"
# dependencies = ["pypdf>=6,<7", "pillow>=12,<13", "reportlab>=4,<5"]
# ///
"""Local comic production helpers. No image service or credentials required."""
import argparse
import hashlib
import json
from pathlib import Path

STYLES = json.loads((Path(__file__).resolve().parents[1] / "references/styles.json").read_text())
SIZES = {"A4": (210, 297), "A5": (148, 210), "Letter": (215.9, 279.4)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def init(root, count, style, language):
    require(1 <= count <= 200, "Specify 1–200 pages including covers")
    pages = [{"scene": "", "cast": [], "lines": []} for _ in range(count)]
    root.mkdir(parents=True, mode=0o700)
    (root / ".gitignore").write_text("*\n")
    for folder in ("art", "refs", "prompts"):
        (root / folder).mkdir()
    write(root / "book.json", dict(title="", language=language, style=style,
          direction="LTR", cast={}, continuity="", pages=pages))


def designs(book):
    entries = book.get("designs", {})
    require(isinstance(entries, dict) and not entries.keys() & book["cast"].keys(),
            "Use distinct IDs for the cast and the designs")
    require(all(isinstance(value, str) and value.strip() for value in entries.values()),
            "Give each design a visual description")
    return entries


def prompts(book):
    library = designs(book)
    style = STYLES[book["style"]]
    require(book["direction"] in ("LTR", "RTL"), "Use LTR or RTL")
    require(book["title"].strip() and book["pages"], "Title and pages required")
    for index, page in enumerate(book["pages"], 1):
        ids = page["cast"]
        require(page["scene"].strip(), f"Page {index} needs a scene")
        cast = {key: book["cast"][key] for key in ids}
        anchors = page.get("designs", [])
        require(isinstance(anchors, list) and all(k in library for k in anchors),
                f"Page {index} needs valid design IDs")
        lines = []
        for line in page["lines"]:
            who, kind, words = line["speaker"], line["kind"], line["text"]
            require(kind in ("speech", "thought", "caption", "sfx"), "Unknown lettering kind")
            require(who in cast or (who == "-" and kind in ("caption", "sfx")),
                    f"Page {index} has an unlisted speaker {who}")
            require(words.strip(), "Empty lettering")
            if "box" in line:
                from lettering import validate
                validate(line)
                lines.append(f"Panel {line['panel']} | leave quiet background at {line['box']} "
                             "(left, top, width, height as fractions from top left). No text or bubble there.")
                continue
            lines.append(f"Panel {line['panel']} | {who} | {kind} | {words}")
        yield "\n".join([
            f"One complete portrait comic page. {book['direction']}. Language {book['language']}.",
            style, book.get("art_notes", ""), book["continuity"],
            *[f"{k} — {v}" for k, v in cast.items()],
            *[f"Visual reference: {library[k]}" for k in anchors],
            *[f"{k}: {page[k]}" for k in ("panel_count", "before", "after") if page.get(k)],
            page["scene"], "Render only the following lettering exactly, in order.",
            "Speech tails to speakers, dotted clouds to thinkers. Never print labels or panel numbers.",
            *lines, "No extra text. Keep faces, hands and lettering inside the safe area."
        ])


def plan(root):
    book = json.loads((root / "book.json").read_text(encoding="utf8"))
    return {f"{i:03}": text for i, text in enumerate(prompts(book), 1)}


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def reference_ids(root, book):
    folder = root / "refs"
    result = {}
    valid = book["cast"].keys() | designs(book).keys()
    for who, names in book.get("references", {}).items():
        require(who in valid and isinstance(names, list), "Invalid cast or design reference list")
        hashes = []
        for name in names:
            path = folder / name
            require(not folder.is_symlink() and not Path(name).is_absolute()
                    and ".." not in Path(name).parts and path.is_file()
                    and path.resolve().is_relative_to(folder.resolve()),
                    f"Missing or unsafe reference for {who}")
            hashes.append(hashlib.sha256(path.read_bytes()).hexdigest())
        if hashes:
            result[who] = hashes
    return result


def sheets(book):
    library = designs(book)
    for who, description in book["cast"].items():
        print(f"## {who}\n", STYLES[book["style"]], book.get("art_notes", ""),
              description, "Character sheet on a plain field, no lettering. Match the supplied "
              "references. Front, three-quarter, profile and full-body views in one outfit. "
              "Repeat signature props. Show delight, suspicion and relief.", sep="\n")
    for key, description in library.items():
        print(f"## {key}", STYLES[book["style"]], book.get("art_notes", ""), description,
              "Continuity study. Show an establishing view and two distinctive details. "
              "Match materials, scale and palette. No text.", sep="\n")


def run(root, command, page, size, margin, dpi, bleed=0, safe=5):
    from PIL import Image
    book = json.loads((root / "book.json").read_text(encoding="utf8"))
    pages = {f"{i:03}": text for i, text in enumerate(prompts(book), 1)}
    overlays = [[line for line in p["lines"] if "box" in line] for p in book["pages"]]
    references = reference_ids(root, book)
    font = root / "font.ttf"
    font_id = hashlib.sha256(font.read_bytes()).hexdigest() if font.exists() else ""
    ledger = root / "approved.json"
    approved = json.loads(ledger.read_text()) if ledger.exists() else {}
    if command == "approve":
        require(f"{page:03}" in pages, "Page outside book")
    paths = []
    pending = []
    for key, text in pages.items():
        path = root / "art" / (key + ".png")
        if command == "plan":
            (root / "prompts" / (key + ".txt")).write_text(text, encoding="utf8")
        state = "art missing"
        if path.is_file():
            with Image.open(path) as im:
                require(im.format == "PNG", f"Expected PNG for {key}")
                im.load()
            record = [digest(text), hashlib.sha256(path.read_bytes()).hexdigest()]
            overlay = overlays[int(key)-1]
            if overlay:
                from lettering import font_signature
                fonts = font_signature(root, overlay)
                if command in ("approve", "export") and (command == "export" or int(key) == page):
                    require(fonts != "unavailable", f"Check lettering fonts for page {key}")
                styled = any({"balloon", "tail_style", "sfx_style", "font"} & line.keys()
                             for line in overlay)
                version = "styled-v1:" if styled else ""
                record.append(digest(version + json.dumps(overlay, sort_keys=True) + font_id + fonts))
            scene = book["pages"][int(key)-1]
            used = {k: references[k] for k in scene["cast"] + scene.get("designs", []) if k in references}
            if used:
                if not overlay:
                    record.append(None)
                record.append(digest(json.dumps(used, sort_keys=True)))
            if command == "approve" and int(key) == page:
                approved[key] = record
            state = "approved" if approved.get(key) == record else "review"
            if state == "review" and key in approved:
                causes = [label for label, old, new in zip(("prompt", "art", "lettering", "references"), approved[key]+[None]*4, record+[None]*4) if old != new]
                state += " (" + ", ".join(causes) + " changed)"
        if state != "approved":
            pending.append(key)
        paths.append(path)
        print(key, state)
    if command == "approve":
        require(paths[page-1].exists(), "Missing page")
        write(ledger, approved)
    if command == "export":
        require(not pending, "Missing or unreviewed pages: " + ", ".join(pending))
        export(root, paths, size, margin, dpi, overlays, bleed=bleed, safe=safe)
    if command == "proof":
        if page:
            require(1 <= page <= len(paths), "Page outside book")
            paths, overlays = [paths[page-1]], [overlays[page-1]]
        require(all(p.exists() for p in paths), "Proof needs art for every selected page")
        export(root, paths, size, margin, dpi, overlays, proof=True, bleed=bleed, safe=safe)
    if command == "preflight":
        from printprep import preflight
        require(all(p.exists() for p in paths), "Preflight needs art for every page")
        preflight(root, paths, overlays, SIZES[size], margin, bleed, safe, dpi)


def export(root, paths, size, margin, dpi, overlays, proof=False, bleed=0, safe=5):
    from lettering import draw
    from PIL import Image
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.units import mm
    from pypdf import PdfReader
    width, height = (x * mm for x in SIZES[size])
    pad = margin * mm
    require(0 <= pad < min(width, height)/2 and dpi > 0, "Invalid margin or resolution target")
    if bleed:
        from printprep import preflight, write_bleed
        checked = preflight(root, paths, overlays, SIZES[size], margin, bleed, safe, dpi)
    dest = root / ("proofs" if proof else "exports")
    dest.mkdir(exist_ok=True)
    version = 1
    while (dest / str(version)).exists():
        version += 1
    import tempfile
    final = dest / str(version)
    with tempfile.TemporaryDirectory(dir=dest, ignore_cleanup_errors=True) as stage:
        dest = Path(stage) / "output"
        dest.mkdir()
        for name in (size, "digital"):
            path = dest / (name + ".pdf")
            doc = Canvas(str(path), pagesize=(width, height))
            for art, lines in zip(paths, overlays):
                with Image.open(art) as im:
                    w, h = im.size
                scale = min((width-2*pad)/w, (height-2*pad)/h)
                if name == "digital":
                    scale = 540/w
                    x, y = 0, 0
                    doc.setPageSize((540, h*scale))
                else:
                    x, y = (width-w*scale)/2, (height-h*scale)/2
                    print(art.name, round(72/scale), "ppi", "LOW" if 72/scale < dpi else "OK")
                doc.drawImage(str(art), x, y, w*scale, h*scale, mask="auto")
                try:
                    draw(doc, root, lines, x, y, w*scale, h*scale)
                except ValueError as exc:
                    raise ValueError(f"{art.name}: {exc}") from exc
                doc.showPage()
            doc.save()
            require(len(PdfReader(path).pages) == len(paths), "PDF page count mismatch")
        if bleed:
            write_bleed(dest / (size + "-bleed.pdf"), root, paths, overlays, checked)
        dest.rename(final)
    print("Writing", final)


def notes(path):
    from pypdf import PdfReader
    for i, page in enumerate(PdfReader(path).pages, 1):
        for ref in page["/Annots"] if "/Annots" in page else []:
            obj = ref.get_object()
            print(json.dumps(dict(page=i, box=list(obj.get("/Rect", [])),
                  kind=str(obj.get("/Subtype")), text=str(obj.get("/Contents", ""))),
                  ensure_ascii=False))


def main():
    import sys
    if sys.argv[1:] == ["styles"]:
        for key, description in STYLES.items():
            print(key, description, sep=" — ")
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["compare", "sheets", "script", "proof", "lint", "status", "example", "init", "plan", "approve", "preflight", "export", "notes"])
    parser.add_argument("path", type=Path, help="New or existing project directory, or annotated PDF for notes")
    parser.add_argument("--pages", type=int, default=4)
    parser.add_argument("--style", choices=STYLES, default="adventure")
    parser.add_argument("--language", default="English")
    parser.add_argument("--page", type=int, default=0)
    parser.add_argument("--size", choices=SIZES, default="A4")
    parser.add_argument("--margin", type=float, default=10, help="Print margin in mm")
    parser.add_argument("--dpi", type=int, default=300, help="Warn below this effective print resolution")
    parser.add_argument("--bleed", type=float, default=0, help="Bleed per edge in mm. Adds a full-bleed PDF to proof and export")
    parser.add_argument("--safe", type=float, default=5, help="Keep lettering this many mm inside trim in print checks")
    parser.add_argument("--character", help="Limit compare to one cast or design ID")
    a = parser.parse_args()
    try:
        if a.command == "example":
            demo = Path(__file__).resolve().parents[1] / "assets/lighthouse.json"
            book = json.loads(demo.read_text(encoding="utf8"))
            init(a.path, len(book["pages"]), book["style"], book["language"])
            write(a.path / "book.json", book)
            run(a.path, "plan", 0, a.size, a.margin, a.dpi)
        elif a.command == "init":
            init(a.path, a.pages, a.style, a.language)
        elif a.command == "compare":
            from compare import compare
            book = json.loads((a.path / "book.json").read_text(encoding="utf8"))
            reference_ids(a.path, book)
            print(compare(a.path, book, a.character))
        elif a.command == "sheets":
            sheets(json.loads((a.path / "book.json").read_text(encoding="utf8")))
        elif a.command == "script":
            book = json.loads((a.path / "book.json").read_text(encoding="utf8"))
            print("#", book["title"])
            for index, page in enumerate(book["pages"], 1):
                print(f"\n## Page {index}\n\n{page['scene']}\n")
                for line in page["lines"]:
                    print(f"- Panel {line['panel']} · {line['speaker']} ({line['kind']}) — {line['text']}")
                if not page["lines"]:
                    print("*Silent page*")
        elif a.command == "lint":
            from storycheck import check
            book = json.loads((a.path / "book.json").read_text(encoding="utf8"))
            print("\n".join(check(book)) or "No warnings")
        elif a.command == "notes":
            notes(a.path)
        else:
            run(a.path, a.command, a.page, a.size, a.margin, a.dpi, a.bleed, a.safe)
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
