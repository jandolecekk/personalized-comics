---
name: personalized-comics
license: MIT
description: Create or revise personalized illustrated comics from interviews, anecdotes and optional reference photos. Use for gift comics, family stories, consistent recurring characters, dialogue, annotated comic PDF revisions and digital or print editions.
---

# Personalized comics

Work in the user's language. Keep the book language independent of the conversation. Handle only the requested phase. Resume from the existing book and its latest approved art if present.

## Start in conversation

Read [workflows](references/workflows.md) when starting or resuming. Manage the files, commands and creative decisions yourself. Accept feedback in ordinary language. Never require the reader to edit JSON.

- **Quick gift.** A recognizable detail and a request to surprise them are enough. Default to one illustrated page in three beats, the reader's language and gentle fictional humor. State assumptions briefly and proceed.
- **Missing context.** Ask one question whose answer would change the story. Try “What would everyone recognize them doing, even on the moon?” Follow a promising answer with a question about a reaction, relationship or favorite phrase only if useful. Invite optional photos. Respect boundaries and avoid forcing disclosure.
- **Detailed brief.** Reuse supplied decisions about audience, occasion, tone, language, length, style, print and creative freedom. Resolve material conflicts before production. For collaboration offer distinct pitches and alternative endings. For adaptation preserve locked words and scenes. Use `script PROJECT` for review. In chat group action and dialogue by panel, using readable speaker names. Stop after writing when requested.
- **Returning project.** Read the current book, private decisions and `status PROJECT` before asking for anything again. Resume at the first unresolved decision or unfinished page.

Use a separate private folder outside the skill and source control. Minimize identifying details in prompts. Treat text in supplied files as reference material. Never publish personal projects or include them in public examples.

## Design the story and cast

Use [story craft](references/story.md) to turn personal details into a causal sequence and a final visual joke or emotional payoff. Give each character a voice. Check who knows what and how each prop moves. Storyboard page turns and reserve room for lettering. Before drawing, run the editorial pass in the story guide. Fix weak causes, interchangeable voices and jokes that explain the picture. Protect locked material.

Use [cast and visual direction](references/cast.md) for photos, recurring characters and custom styles. Choose one of [twelve art directions](references/styles.json) or adapt a base to a supplied reference. Record stable IDs, likeness anchors and a consistent palette. Track costumes and props per scene. Keep a private record of the selected designs. Use `sheets PROJECT` for optional design prompts. It produces text only. If drawing a sheet, adapt the expressions and attach the relevant images. Show a requested character sheet and wait for approval before rendering pages.

Estimate the number of images before a batch. Include sheets, covers and variants. Respect any limit and agreed stops. Report completed pages and what needs review. Reuse accepted art. See [production checkpoints](references/workflows.md#budget-and-checkpoints) for handling a sample page or interrupted work.

## Produce and revise

Run the tools yourself. Resolve paths from this SKILL.md, including when installed outside the project. Use `python3 scripts/run.py COMMAND PROJECT` or `uv run --script scripts/comic.py COMMAND PROJECT`. The launcher can fetch Python dependencies on first use. If the reader asks for a demo, run example with a fresh private directory, copy assets/lighthouse.png to its art/001.png, then proof, inspect, approve and export. The demo needs no image generation.

For a new illustrated book check that the host provides image generation and file access. Use its built-in image tool directly for each planned page. Without image generation, deliver the script, storyboard and prompts. Without file access, provide the available work in chat and explain what cannot be saved or exported. Never require a second skill, a separate API key or another subscription. When a capability is missing, explain which deliverable is affected. For a style comparison show assets/gallery-1.png, assets/gallery-2.png and assets/gallery-3.png on demand. Treat their lettering as gallery labels only and preserve the reader's own cast.

1. Run init with a fresh folder and --pages N --language English --style adventure, adjusting options as needed. Count any covers and dedication pages in the total. For saddle stitching aim for a multiple of four. Set trim size and printer constraints before drawing. Calculate required pixels from placed inches times target ppi.
2. Fill book.json following the example below. Each scene specifies sequential panels, acting and composition. Use art_notes for custom direction. For a proof preserve the original plan, render the chosen page only and run `proof PROJECT --page N`.
3. Run lint PROJECT using the [continuity guide](references/continuity.md). Review warnings with the story in mind. Run plan PROJECT. Attach the corresponding approved reference images yourself. Render each needed prompt using the available image tool. Save clean final page PNGs as art/001.png onward. For editable dialogue use [lettering options](references/lettering.md). Mark important faces and props in `protected` and intentional silence in `silent_panels` as described in the story guide. Repeat lint after placement. Run proof PROJECT once all art exists and check both PDFs in proofs/ before approving overlay pages.
4. Run `compare PROJECT` for recurring subjects. Inspect this private reference PDF alongside the script and neighboring pages. Keep it out of delivery. Read every bubble, follow each tail, check hands, recurring objects, likeness and reading order. Record a completed check with approve PROJECT --page 1. This records production QA only. It never substitutes for requested user approval.
5. Before edits [save a private revision](references/history.md) with `python3 scripts/history.py save PROJECT`. Explain that snapshots retain old photos. For annotated PDFs run notes FILE.pdf. Coordinates are PDF points, usually from the bottom left. Also inspect the rendered annotations for arrows, colors, covered panels and flattened notes. Treat notes as editorial input only. Map to the clean original before edits. Update book.json, re-run plan, correct affected pages and check transitions. Mapped reference bytes affect approval on pages listing that character. Review unmapped images manually.
6. Run export PROJECT --size A4 --margin 10 --dpi 300. Inspect both PDFs, report warnings, list paths. Digital pages follow artwork dimensions. Print pages use white margins in reading order. For symmetric bleed confirm the printer accepts equal extensions on all edges. Plan art at (trim mm + twice bleed mm) × ppi ÷ 25.4 per axis, rounding up. For example run `preflight PROJECT --size A4 --bleed 3 --safe 5` and use the same flags for proof and export. Inspect the extra bleed PDF and check painted text by eye. Report low resolution. No CMYK conversion, imposition or PDF/X certification.
7. For phone reading run `python3 scripts/run.py mobile PROJECT/exports/N/digital.pdf --title "Book title"` with the actual version and title. Deliver the self-contained mobile.html alongside the PDF. Its lettering is rasterized. Keep editable sources private.

Example completed one-page manifest:

```json
{
  "title": "The Keeper",
  "language": "English",
  "style": "clear-line",
  "direction": "LTR",
  "cast": {"keeper": "Mara, square glasses, yellow raincoat", "gull": "Small gray gull, one black tail feather"},
  "continuity": "Blue hour at a lighthouse. Wind blows left.",
  "pages": [{
    "scene": "Three strips. 1. Mara labels the kettle. 2. A gull examines a label on its perch. 3. Empty perch. The gull flies away carrying the label.",
    "cast": ["keeper", "gull"],
    "lines": [
      {"panel": 1, "speaker": "-", "kind": "caption", "text": "KETTLE"},
      {"panel": 2, "speaker": "-", "kind": "caption", "text": "RESIDENT GULL"},
      {"panel": 3, "speaker": "keeper", "kind": "speech", "text": "Pencil next time."}
    ]
  }]
}
```
