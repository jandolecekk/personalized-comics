# Printing

Ask the printer for trim size, bleed per edge, safe distance, target ppi and color requirements before drawing. The commands below use `comic` as shorthand for `python3 skills/personalized-comics/scripts/run.py`.

## Choose an edition

| Edition | Command | Print file |
| --- | --- | --- |
| White margins (default) | `comic export "$book" --size A4 --margin 10` | `A4.pdf` |
| Art to the paper edge | `comic export "$book" --size A4 --bleed 3` | `A4-bleed.pdf`, alongside the default files |

Trim sizes are A4, A5 and Letter. `--bleed` is millimeters added to each edge, up to 25. `--margin` affects only the white-margin edition. `proof` accepts the same options, so you can inspect the bleed edition before approving pages.

## Size the art

Bleed art covers the trim size plus bleed on both sides:

    pixels = (trim mm + 2 × bleed mm) ÷ 25.4 × ppi

For 3 mm bleed at 300 ppi:

| Trim | Page with bleed | Minimum pixels |
| --- | --- | --- |
| A4 | 216 × 303 mm | 2552 × 3579 |
| A5 | 154 × 216 mm | 1819 × 2552 |
| Letter | 221.9 × 285.4 mm | 2621 × 3371 |

Art is scaled evenly to fill the bleed box, then centered. Up to 2% of its width or height may fall beyond the bleed edge. Preflight rejects anything that needs a larger crop, which includes 2:3 and 3:4 art at these sizes. Redraw or extend such art, or use white margins, which never crop.

## Run preflight

    comic preflight "$book" --size A4 --bleed 3 --safe 5 --dpi 300

Leave out `--bleed` to check the white-margin edition. Preflight needs art for every page but not approval, and writes no PDF. It prints page dimensions, pixels, effective ppi and crop for each page. Effective ppi is the resolution at the printed size, whatever the PNG metadata says.

| Level | Finding |
| --- | --- |
| FAIL | The aspect ratio needs more than a 2% crop |
| FAIL | A lettering box crosses the trim edge or the safe area |
| FAIL | A speech or thought tail crosses the trim edge |
| FAIL | Lettering overflows its box or `font.ttf` lacks a character |
| WARN | Effective ppi is below `--dpi` |
| WARN | A tail enters the safe margin |
| WARN | Transparent pixels will print over white |
| WARN | Lettering uses Helvetica, which is not embedded |

`--safe` is the distance inside trim, 5 mm by default. Any FAIL makes the command exit with an error. `proof` and `export` run the same checks when you pass `--bleed`, and a FAIL stops them before they write any file. Warnings never block.

## What the bleed PDF contains

MediaBox and BleedBox are the full page including bleed. TrimBox is the finished page, inset by the bleed. Pages are single, in reading order, without crop marks.

## Check these yourself

- **Lettering drawn into the art.** Preflight measures only lines with a `box` in `book.json`. Look at every proof for painted words, faces and hands near the trim edge.
- **Fonts.** Put a licensed TrueType font at `font.ttf` in the project to embed the lettering font. The PDF library still lists standard Helvetica on every page, even unused, and a strict printer check may report it.
- **Color and standards.** Images are not converted to CMYK, and the PDFs are not PDF/X certified.
- **Binding.** The tools do not impose booklets, check page count or allow for a gutter. Saddle stitching usually needs a multiple of four pages.

Order a single printed proof before a full run.
