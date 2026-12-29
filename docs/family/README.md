# A Perfectly Good Box

> Our family never throws away a cardboard box. A space adventure please!

[Read the eight-page comic](digital.pdf) · [See the editable script](book.json)

![Eight illustrated pages following a cat family from a room full of boxes to a moon with a shortage of beds](preview.png)

## Production notes

This fictional test used an eight-page constraint and no follow-up questions. The family became cats because even an empty box has a job in a cat household. The heart on the little shoebox connects the first and last pages. Three rocket sections become three beds. The kittens finally get to dream at the same time.

The drawing source builds original SVG scenes and renders them as clean PNGs. The installed skill adds all dialogue and captions as PDF text. The drawings cost zero image generation calls. This checks an art-supplied workflow. It does not measure a generative model's ability to maintain character likeness.

An isolated copy of the skill produced four rounds of proofs. Revisions separated overlapping faces, reserved the heart for the shoebox, gave each kitten a different dream and raised the resolution. The script check flagged the intentional silence on page six. The digital and A5 exports each matched their final proofs in a page-by-page raster comparison. The mobile file contained eight images. No physical print or phone test was performed.

A5 with 10 mm margins placed the pages at about 318 ppi. Preflight warned about unembedded Helvetica on lettered pages. Use a licensed font and check the printer's specifications before ordering copies.

## Rebuild from the repository root

This optional example uses uv to fetch the SVG renderer. The drawing script refuses to overwrite existing page art.

```sh
project="$(mktemp -d)/box"
comic_example() { python3 skills/personalized-comics/scripts/run.py "$@"; }
comic_example init "$project" --pages 8 --style retro-space
cp docs/family/book.json "$project/"
comic_example lint "$project"
comic_example plan "$project"
uv run --script docs/family/draw.py "$project"
comic_example proof "$project" --size A5
```

Inspect the digital and A5 proofs in the new project's proofs/1 directory. After checking each page, record its review and export.

```sh
for page in 1 2 3 4 5 6 7 8; do
    comic_example approve "$project" --page "$page"
done
comic_example export "$project" --size A5
```

The published script now marks the silent beat explicitly with `silent_panels` for RC3.
