# /// script
# requires-python = ">=3.10"
# dependencies = ["pypdfium2>=4.30,<6", "pillow>=12,<13"]
# ///
"""Turn a digital comic PDF into a self-contained, scrolling mobile.html."""
import argparse
import base64
from contextlib import closing
from html import escape
from io import BytesIO
from pathlib import Path

import pypdfium2 as pdfium


HEADER = """<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>{title}</title>
<style>
body {{margin:0 auto; max-width:56rem; background:#14141b; color:#fff;
       font:1rem/1.5 system-ui,sans-serif; text-align:center}}
h1 {{font-size:1.4rem; overflow-wrap:anywhere}}
nav {{display:flex; flex-wrap:wrap; justify-content:center; padding-bottom:1rem}}
a {{display:inline-block; padding:.7rem; min-width:1.5rem; color:#ffd27c}}
figure {{margin:0}}
img {{width:100%; height:auto; display:block}}
</style></head>
<body><h1 id="top" dir="auto">{title}</h1>
<nav aria-label="Jump to page">
"""


def encode_page(page, width):
    w, h = page.get_size()
    if not (w > 0 and h > 0 and width * h / w <= 8192):
        raise ValueError("Invalid or unusually tall page. Try a smaller width.")
    with closing(page.render(scale=width / w)) as bitmap:
        with bitmap.to_pil() as image:
            data = BytesIO()
            image.convert("RGB").save(data, format="JPEG", quality=92, subsampling=0)
            return image.size, base64.b64encode(data.getvalue()).decode("ascii")


def render(source, width=1440, title="Comic"):
    if not 360 <= width <= 2560:
        raise ValueError("Choose a width between 360 and 2560 pixels")
    dest = source.with_name("mobile.html")
    with closing(pdfium.PdfDocument(source)) as book:
        count = len(book)
        if not count:
            raise ValueError("PDF has no pages")
        with dest.open("x", encoding="utf-8") as out:
            try:
                out.write(HEADER.format(title=escape(title)))
                for n in range(1, count + 1):
                    out.write(f'<a href="#p{n}">{n}</a>\n')
                out.write("</nav><main>\n")
                for n in range(1, count + 1):
                    with closing(book[n - 1]) as page:
                        (w, h), image = encode_page(page, width)
                    out.write(f'<figure id="p{n}"><img width="{w}" height="{h}" '
                              f'loading="lazy" alt="Comic page {n}" src="data:image/jpeg;base64,{image}">'
                              f'<figcaption>{n} / {count} · <a href="#top">Page index</a>'
                              '</figcaption></figure>\n')
                out.write("</main></body></html>\n")
                out.flush()
            except BaseException:
                out.close()
                dest.unlink(missing_ok=True)
                raise
    return dest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--width", type=int, default=1440, help="Page width in pixels (360–2560)")
    parser.add_argument("--title", default="Comic")
    args = parser.parse_args()
    try:
        print(render(args.pdf, args.width, args.title))
    except FileExistsError:
        parser.error("mobile.html already exists. Move it or use another export.")
    except (OSError, ValueError, pdfium.PdfiumError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
