# Some Assembly Required

[Read all four pages](digital.pdf) · [See the editable dialogue](book.json) · [Open the fictional reference](portrait.png)

> Dad turns sixty. He fishes, fixes everything and never reads the instructions. Make him a four-page birthday comic.

![From a synthetic fisherman portrait to clean art and two lettered pages](process.gif)

## Why the boat matters

One possible ending was a stool with three spare legs and a father insisting the extras were fishing rods. It got a prop joke but left the daughter outside the story. In the chosen ending, the same man who ignores instructions spots the one thing missing from a perfectly good kit. Keep page three quiet so the reader has a moment to guess what he is building.

## Try changing the ending

From the repository root, choose a fresh project directory. The helper extracts the clean artwork embedded in each page and typesets the editable script again. It accepts only the three named examples. No image generation is needed.

```sh
uv run --script docs/rebuild.py birthday "$HOME/Comics/assembly"
```

Ask the assistant to make the father's reply more understated, proof only the last page and leave the drawing untouched. Try “Seemed a bit short.”

## Trial notes

Two native generation calls produced one synthetic portrait and one four-frame illustration sheet. The sheet was divided into four pages. There was no private photo, no follow-up interview and no redraw. This checks reference handling across a single sheet. Independent generations over a long book can drift.

The visual review compared glasses, moustache, suspenders and paper boat with the source and adjacent pages. The boat ended up on the wet dock instead of floating, so the script records its actual position. The digital and A5 proofs were inspected before approval. The A5 placement gives about 105 ppi. Use this edition for screens. Generate larger individual pages for print.

A separate Czech overlay trial changed three pages. The silent page retained approval. Both digital and A5 proofs preserved the translated words and accents in text extraction. The public edition is in English.
