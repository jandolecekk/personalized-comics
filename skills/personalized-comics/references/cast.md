# A recognizable cast across pages

## Build a working reference

Use the smallest set of images needed. If the host can inspect images, compare the same person across angles and lighting. Ask which person to draw if a group shot is ambiguous. Follow the reader's identification. Avoid guessing identity, personality, health, relationships or background from appearance. When image inspection is unavailable, say so and work from a short description. With no photos, let a recognizable gesture or accessory carry the likeness.

1. Give each character a short stable ID. Keep additional notes in a private `characters/ID.md` inside the project. Separate what the reader confirmed, what you observed and what you invented. Keep personal notes out of image prompts.
2. Put a concise, drawable description in the corresponding `cast` entry. Use a few strong signals that survive at thumbnail size. Write left and right from the character's perspective. Establish relative heights in a shared shot. Specify temporary changes in the relevant scene and track props with `before` and `after`.
3. Place working references in `refs/`. The optional top-level `references` object maps cast IDs to lists of filenames relative to that folder, as in `{"keeper":["keeper.png"]}`. Never include the project path or credentials in a prompt. Attach images explicitly through the host. A path in text alone gives the image tool no visual reference.

### Fictional profile for keeper

- **Story facts** — Runs the lighthouse with her apprentice. She labels anything that stands still.
- **Voice** — Clipped nouns when busy. Uses a full sentence only when afraid. Shows affection by fixing things.
- **Cast entry** — Mara, wide square glasses, short triangular fringe, straight brows, mustard oilskin with two toggles, boots one size too big. A head shorter than the apprentice.
- **Acting** — Pushes up her glasses with one knuckle when a plan fails. Smiles with one corner of her mouth.
- **Page changes** — Hood up outside on pages 2–3. One wet sleeve through page 4.
- **Decision** — Sheet v2 selected. Retain the wide frames. Page 2 composition still open.

## Design and approve

For recurring characters, uncertain likeness or a requested approval, consider a single sheet before rendering full pages. Keep the same style, proportions and clothing across front, three-quarter and profile views. Add one full-body pose for scale and three expressions the story actually needs. Use a plain ground and no labels. A one-panel gift may only need a written description.

Show a requested sheet and wait for the reader's decision before page production. Ask for the smallest actionable correction, such as “Does the silhouette feel right, or should I change the hair or glasses?” Record the chosen version and what must stay fixed. Preserve the last accepted sheet. Use approved sheets when they suffice, avoiding repeated submission of raw photos. Compare each new page with the original anchors and adjacent art. Feeding only the previous page forward can accumulate drift. If the host cannot use image references, explain the reduced control and repeat the same text anchors.

## Lock the visual language

Read the [catalog](styles.json). Pick a base that supports the story. For a supplied style reference, extract edge quality, shape language, color relationships, material, light, framing and gutter treatment. Keep the reference's people, plot, signatures and lettering out of the cast. Use `art_notes` to specify which base traits to replace and what should stay fixed. Test a difficult moment once before extending a custom treatment across a long book.

| Base | A staging idea to test |
| --- | --- |
| adventure | Establish a landmark, then frame a chase against it so the route stays clear. |
| watercolor | Leave a paper-white gap between two figures and close it in the final embrace. |
| noir | Repeat a hard wedge of light and reveal who steps into it. |
| manga | Place a small reaction after a wide, quiet view. Keep screentone clear of eyes. |
| sunday | Lock the camera for two panels and let a single eyebrow sell the reversal. |
| retro-space | Follow a sweeping launch with a tiny inset of a mundane cockpit problem. |
| paper-cut | Separate foreground, acting plane and scenery with three distinct shadow depths. |
| clear-line | Hide the clue in a precise establishing shot and revisit the same angle. |
| linocut | Reverse the light and dark masses as a storm breaks. |
| clay | Indent a prop on impact and preserve the dent through the next close-up. |
| risograph | Use the overlap color for a surprise when two silhouettes meet. |
| pastel | Lead the eye between small islands of light and save the brightest one for the reveal. |

Use the same scene, cast, crop and action for requested comparisons. Show existing gallery samples first. Generate personalized alternatives only when useful within the agreed budget.

## Compare before commissioning another image

For recurring locations, outfits or props, keep a book-level design library. Give each design a distinct ID outside the cast. Use only visible details. A reference image is optional.

```json
{
  "designs": {
    "dock": "Raised pine boards, three mooring posts, sun on the right.",
    "boat": "Small folded paper boat with a slightly crooked bow."
  },
  "references": {"boat": ["paper-boat.png"]}
}
```

Set `"designs": ["dock", "boat"]` on each relevant page. Include the character IDs separately in `cast`. Text goes into the page prompt. Attach images yourself. A change to a mapped image or description reopens the relevant pages for review.

Run `sheets PROJECT` to prepare optional character and detail prompts. Combine related prompts for a group sheet when helpful. Keep the primary photo and approved sheet linked to the same ID. Do not spend image credits just to fill the library.

Run `compare PROJECT` before a batch when references exist, then after each batch. Use `compare PROJECT --character boat` for one character or design. Inspect the resulting private PDF under proofs/. References appear in cast order, then design order, followed by clean pages in reading order. Blanks identify missing art. Compare shape, relative height, handedness, expressions, light direction and prop state. Recheck the full page at reading size and note any intentional changes. This tool arranges images for visual inspection. It does not recognize faces or assign likeness scores.

These PDFs contain copies of reference images. Never include them in a recipient's export. Remove them alongside old proofs, snapshots and original references during privacy cleanup.
