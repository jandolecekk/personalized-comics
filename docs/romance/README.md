# Fair Weather

[Read the two-page comic](digital.pdf) · [Editable script](book.json) · [Original artwork source](draw.py)

![Two birds meet at a branch in the rain. A silent flashback shows a puffin shading the same empty spot on a sunny day. The pair squeeze under a red umbrella.](preview.png)

## The adaptation

Three lines were locked. The only other direction was a silent reveal between the second and third lines. The red umbrella stays in the same position across the page turn, so the change in weather gives away Sol's excuse.

## Rebuild

Run from the repository root with Python 3.10+ and the packages listed in the skill's comic.py and mobile.py. Choose a new destination. The drawing script creates clean PNGs and replaces pages 001 and 002 if they exist.

```sh
book="$HOME/Comics/fair-weather"
skill="skills/personalized-comics"
python3 "$skill/scripts/run.py" init "$book" --pages 2 --style paper-cut &&
  cp docs/romance/book.json "$book/" &&
  python3 docs/romance/draw.py "$book/art" &&
  python3 "$skill/scripts/run.py" plan "$book" &&
  python3 "$skill/scripts/run.py" proof "$book" --size A5
```

Open the proofs before recording page approvals. Dialogue and tails live in the manifest, so changing them needs no new drawing.

## Trial notes

- The trial used an isolated copy of the RC2 skill and original programmatic illustrations. Two pages, no photo inputs, no follow-up questions and no image generation calls. It exercises adaptation and production, without evaluating an image model's ability to maintain likeness.
- Ran script, sheets, lint and plan. The only story warning identified the intentionally silent sunny panel. Reviewed both proof sizes, adjusted the umbrella and balloon tails, then reviewed the second proofs before approval.
- Exported digital and A5 PDFs and built a mobile HTML copy. Extracted the PDF text and checked all three lines verbatim after normalizing line breaks and spaces. A5 preflight measured 357 ppi and warned about unembedded Helvetica. No physical print or phone test.
- Saved a revision, moved the last balloon tail and proofed page two alone. Only page two required fresh review. Restoring to a separate project recovered the original manifest byte for byte and both approvals.

The published script now marks the silent beat explicitly with `silent_panels` for RC3.
