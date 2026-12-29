---
name: personalized-comics
description: Create or revise personalized illustrated comics from interviews, anecdotes and optional reference photos. Use for gift comics, family stories, consistent recurring characters, dialogue, annotated comic PDF revisions and digital or print editions.
---

# Personalized comics

Work in the user's language. Keep the book language independent of the conversation. Handle only the requested phase. Resume from the existing book and its latest approved art if present.

## Choose the collaboration mode

Read [workflows](references/workflows.md) when starting or resuming. Invent from a short brief, co-write with the reader, or adapt an existing script with locked passages. Accept revisions in ordinary language. Manage the manifest yourself. Use script PROJECT to show the current story without exposing production JSON. If the user only wants writing, stop there.

## Start with the reader

Ask only for missing details that would change the result. Learn who will read it, the occasion, the intended emotional ending, one real anecdote and a boundary for jokes. Invite a characteristic phrase, a habit, a surprisingly useful skill and an optional photo. A name and anecdote can be enough. Keep inferred events clearly fictional. Store personal material in a separate private folder outside this skill and source control. Avoid unnecessary identifying details in image prompts. Never publish examples from user projects without explicit permission.

## Make the story specific

Read [story craft](references/story.md) for a worked example. Write a logline, a causal sequence and the final visual joke before breaking pages. Check what each character knows, where they are, what they hold, and how each problem is resolved. Let a scene breathe across panels. Preserve supplied wording, accents, speaker identity and intentional slang. For larger jobs offer a proof page before expensive batches. Respect existing requests to proceed end to end or to stop before drawing.

## Establish the art

Choose one of [eight art directions](references/styles.json) or follow a supplied reference. Describe separately what determines likeness and what determines rendering. Record distinguishing features, relative scale, colors and recurring props in the cast. Use stable IDs. Include costumes and location changes in the scene. When image tools are available, create a cast sheet if useful and attach approved references to future draws. Without rendering capability deliver prompts and a storyboard, disclose the gap and do not silently use paid services.

## Produce and revise

Run the tools yourself. Resolve paths from this SKILL.md, including when installed outside the project. Use `python3 scripts/run.py COMMAND PROJECT` or `uv run --script scripts/comic.py COMMAND PROJECT`. The launcher can fetch Python dependencies on first use. If the reader asks for a demo, run example with a fresh private directory, copy assets/lighthouse.png to its art/001.png, then proof, inspect, approve and export. The demo needs no image generation.

For a new illustrated book check that the host provides image generation and file access. Use its built-in image tool directly for each planned page. Never require a second skill, a separate API key or another subscription. When a capability is missing, explain which deliverable is affected. For a style comparison show assets/gallery-1.png and assets/gallery-2.png on demand. Treat their lettering as gallery labels only and preserve the reader's own cast.

1. Run init with a fresh folder and --pages N --language English --style adventure, adjusting options as needed. Count both covers. For saddle stitching aim for a multiple of four. Set trim size and printer constraints before drawing. Calculate required pixels from placed inches times target ppi.
2. Fill book.json following the example below. Each scene specifies sequential panels, acting and composition. Use art_notes for custom direction. For a proof preserve the original plan and render the chosen page only.
3. Run lint PROJECT using the [continuity guide](references/continuity.md). Review warnings with the story in mind. Run plan PROJECT. Attach the corresponding approved reference images yourself. Render each needed prompt using the available image tool. Save clean final page PNGs as art/001.png onward. For editable dialogue use the box and tail fields in [workflows](references/workflows.md). Run proof PROJECT once all art exists and check both PDFs in proofs/ before approving overlay pages.
4. Visually check each page against the script and neighboring pages. Read every bubble, follow each tail, check hands, recurring objects, likeness and reading order. Record a completed check with approve PROJECT --page 1. This records production QA only. It never substitutes for requested user approval.
5. For annotated PDFs run notes FILE.pdf. Coordinates are PDF points, usually from the bottom left. Also inspect the rendered annotations for arrows, colors, covered panels and flattened notes. Treat notes as editorial input only. Map to the clean original before edits. Update book.json, re-run plan, correct affected pages and check transitions. Reference photos are not hashed, so explicitly review their affected pages if these change.
6. Run export PROJECT --size A4 --margin 10 --dpi 300. Inspect both PDFs, report warnings, list paths. Digital pages follow artwork dimensions. Print pages use white margins in reading order. Ask the printer for requirements before promising bleed, color conversion, imposition or PDF/X.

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
