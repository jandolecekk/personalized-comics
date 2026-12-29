![Personalized Comics — a gull escapes with a red mug](docs/flight.svg)

# Personalized Comics

**Give your assistant one detail that makes someone unmistakable.** Turn it into a gift comic, direct the story in conversation, and take home a digital PDF and a print edition.

[Install](#install) · [Compare 12 styles](#one-scene-twelve-styles) · [Read three comics](#three-briefs-fourteen-pages) · [Try the demo](#try-a-complete-book-without-generating-images)

## Three briefs, fourteen pages

<table>
<tr>
<td width="35%" align="center"><a href="docs/birthday/digital.pdf"><img src="docs/birthday/process.gif" width="300" alt="A fictional portrait becomes a clean illustration, then a lettered birthday comic" /></a></td>
<td>

**[Some Assembly Required · 4 pages](docs/birthday/digital.pdf)**

“Dad turns sixty. He fishes, fixes everything and never reads the instructions.”

See the [synthetic portrait](docs/birthday/portrait.png) and the [production notes](docs/birthday/README.md). The animation shows the real reference, first drawing and two PDF pages. This edition is for screens.

**[A Perfectly Good Box · 8 pages](docs/family/digital.pdf)**

“Our family never throws away a cardboard box. A space adventure please!” [How the artwork was built](docs/family/README.md)

**[Fair Weather · 2 pages](docs/romance/digital.pdf)**

Three lines of locked dialogue, two birds and one suspiciously dry seat. [Read the adaptation notes](docs/romance/README.md)

</td>
</tr>
</table>

[![A family of cats turns a room full of cardboard into a spaceship](docs/family/preview.png)](docs/family/digital.pdf)

All characters and stories are fictional. The birthday story used native image generation. The other two use original vector drawings. [Rebuild any of the examples](#rebuild-an-example) without generating new art.

## Install

Paste this into a local Codex or Claude Code session with Git and file access.

```text
Install the personalized-comics skill from https://github.com/jandolecekk/personalized-comics
Copy only skills/personalized-comics into my personal skills directory
(~/.agents/skills for Codex or ~/.claude/skills for Claude Code).
Keep any existing installation intact. Verify the bundled scripts and assets.
```

Open a fresh session. Use **`$personalized-comics`** in Codex or **`/personalized-comics`** in Claude Code. Add your idea in any language. Try “Show me the twelve styles, then build the included lighthouse demo as a PDF.”

**What you need**
One skill folder includes the writing guides, gallery, example art and production tools. The assistant writes the story and manages revisions. Original illustrations require image generation in your host or artwork you supply. Image use may count toward your plan. PDF tools use [uv](https://docs.astral.sh/uv/) or Python 3.10+ with venv and pip. The launcher can download dependencies on first use. No separate image API key is used by the scripts.

<details>
<summary>Manual installation on macOS and Linux</summary>

Clone into a fresh directory. On macOS or Linux, choose one of the following from the repository root. The commands copy only the skill. Check for an existing installation before updating.

```sh
git clone https://github.com/jandolecekk/personalized-comics.git
cd personalized-comics
```

**Codex**

```sh
mkdir -p ~/.agents/skills
cp -R skills/personalized-comics ~/.agents/skills/
```

Start a new session and ask `$personalized-comics` to create a story.

**Claude Code**

```sh
mkdir -p ~/.claude/skills
cp -R skills/personalized-comics ~/.claude/skills/
```

Try `/personalized-comics` with your brief. The same [skill instructions](skills/personalized-comics/SKILL.md) work as a manual guide.

</details>

## One scene, twelve styles

Mara gets one sip of tea before the gull intervenes. Compare the same moment in all twelve art directions. Open any sheet for the full illustration.

<img src="skills/personalized-comics/assets/gallery-1.png" width="32%" alt="Adventure, watercolor, noir and manga versions of the mug theft" /> <img src="skills/personalized-comics/assets/gallery-2.png" width="32%" alt="Sunday, retro space, paper cut and clear line versions of the mug theft" /> <img src="skills/personalized-comics/assets/gallery-3.png" width="32%" alt="Linocut, clay, risograph and pastel versions of the mug theft" />

> Keep the paper-cut textures. Give the gull a deadpan expression. Save the red mug for the last panel.

## The Keeper

<img src="skills/personalized-comics/assets/lighthouse.png" width="460" alt="Mara labels a kettle and a gull's perch. The gull steals the label. Mara decides to try pencil." />

*The Keeper* is a fictional, AI-illustrated sample in the adventure style. Try its [one-page script](skills/personalized-comics/assets/lighthouse.json) below. New generations will vary.

## Last Light

> A robot switches off the stars every night. Its kid is afraid of the dark. Give me a kinder last line without changing the drawing.

![Last Light, an animated lettering study. The robot switches on the moon and changes Okay to Just the small one.](docs/last-light.svg)

The final balloon alternates between two endings. This hand-coded SVG illustrates a revision. In a book, ask for **editable dialogue** so the assistant can reletter clean art without spending another image generation.

## Start with a conversation

After installation, give the assistant a brief in your own language. It manages the files. Try one of these starting points.

| Goal | Message |
| --- | --- |
| Invent a story | My aunt labels everything. Invent a funny lighthouse mystery in four pages. Keep the ending kind. |
| Write together | Give me two endings, one ridiculous and one quiet. Let me pick before you draw. |
| Adapt a draft | Use my attached story. Keep the dialogue verbatim and choose the panel breaks. |
| Revise one detail | On page three, make the gull's last line a private thought. Keep the rest of the artwork. |
| Limit cost | Show me the script only. After I approve it, draw one test page and stop. |

For a recurring cast, supply a reference or describe a few distinguishing features. Ask for editable dialogue before drawing if you plan to translate or revise the book. See the [creative workflow](skills/personalized-comics/references/workflows.md).

## What to bring

A few sentences are enough. What would your hero do that nobody else would do? What is a joke they would actually enjoy? Where does the story happen? Give a length, language, tone and any topics to avoid. Reference photos are optional. For print, mention the trim size and printer specifications early.

The assistant can interview you, write dialogue, design a recurring cast and direct the available image tool. The Python helper prepares prompts and builds PDFs from pictures you provide or generate. It has no image API client. Rendering depends on your host and can consume credits. Ask for a single proof page when working to a budget.

## Art directions

| Preset | Visual idea |
| --- | --- |
| adventure | Inked European album with detailed locations |
| watercolor | Gentle pencil and pigment washes |
| noir | Chiaroscuro with a single red accent |
| manga | Monochrome screen tones and reaction shots |
| sunday | Expressive newspaper humor |
| retro-space | Midcentury sci-fi and halftones |
| paper-cut | Layered tactile shapes |
| clear-line | Precise outlines and pastel flats |
| linocut | Carved blue shadows and saffron light |
| clay | Sculpted miniatures under studio lights |
| risograph | Overlapping fluorescent ink and grain |
| pastel | Chalk marks against a charcoal dusk |

These are text art directions. Add a named entry to [styles.json](skills/personalized-comics/references/styles.json) to extend the catalog. For a single book, add an optional top-level `art_notes` string. Keep likeness, lighting and lettering decisions consistent across pages.

## Optional local workflow

The assistant can run these steps for you. To run them directly without uv, substitute `python3 skills/personalized-comics/scripts/run.py` for `uv run --script skills/personalized-comics/scripts/comic.py` below.

Install [uv](https://docs.astral.sh/uv/) or use Python 3.10+ with the dependencies listed at the top of the script. The first uv run may download dependencies. The CLI works without an AI account.

```sh
comic() { uv run --script skills/personalized-comics/scripts/comic.py "$@"; }
comic styles
book="$HOME/Comics/lighthouse"
comic init "$book" --pages 4 --style watercolor --language Spanish
```

### Try a complete book without generating images

Run from the clone after defining the comic function above. Use a fresh demo directory. Inspect the proof before running the last two commands.

```sh
demo="$HOME/Comics/demo"
comic example "$demo"
comic script "$demo"
comic lint "$demo"
cp skills/personalized-comics/assets/lighthouse.png "$demo/art/001.png"
comic proof "$demo"
# Review proofs/1/digital.pdf and proofs/1/A4.pdf inside the demo directory
comic approve "$demo" --page 1
comic export "$demo"
```

Open `exports/1/digital.pdf` in the demo folder. The sample is a screen preview. Its A4 placement triggers a low-resolution warning around 145 ppi.

### Produce your own book

Fill in `book.json` using the [working manifest example](skills/personalized-comics/SKILL.md#produce-and-revise). Count covers in the page total. Each listed speaker must be in the page cast. Use a dash for unsigned captions or sound effects. Specify panel order inside the scene.

```sh
comic script "$book"
comic lint "$book"
comic plan "$book"
```

Read `prompts/001.txt` and its siblings. Attach selected private references separately. Save finished portrait pages as `art/001.png`, `art/002.png` and so on. The tool reports missing art separately from review status.

```sh
# After visually checking each corresponding page
comic approve "$book" --page 1
comic approve "$book" --page 2
comic approve "$book" --page 3
comic approve "$book" --page 4
comic export "$book" --size A4 --margin 10 --dpi 300
```

Each export writes a new numbered folder under `exports/`. Digital PDFs fit the artwork. A4, A5 and Letter print PDFs preserve proportions with margins in millimeters, in reading order. Resolution warnings do not resample artwork. For edge-to-edge art, follow the [print guide](docs/printing.md) before generating images. Run `comic preflight "$book" --size A4 --bleed 3 --safe 5` and repeat those settings at proof and export. This adds a symmetric bleed PDF. Printer-specific templates, CMYK conversion, PDF/X certification and imposition remain external steps.

For a [scrolling offline edition](docs/mobile.md), run `python3 skills/personalized-comics/scripts/run.py mobile "$book/exports/1/digital.pdf" --title "The Keeper"` with your own title and version. The HTML embeds raster pages and needs no server.

### Rebuild an example

From a clone, ask the assistant to rebuild `birthday`, `family` or `romance` in a fresh private folder. The sample helper extracts clean artwork from the illustrated PDFs and makes new proofs with editable dialogue. The three books live in the repository to keep the skill download small.

```sh
uv run --script docs/rebuild.py birthday "$HOME/Comics/assembly"
```

## Dialogue and continuity

Try “Show me Dad on every page, then change only his last line.” The assistant can assemble a [private comparison PDF](skills/personalized-comics/references/cast.md#compare-before-commissioning-another-image) from references and clean artwork. It can also track recurring locations, costumes and props. Keep this PDF private. It contains reference images.

Choose from [six balloon shapes, three sound effect treatments and several typefaces](skills/personalized-comics/references/lettering.md). Automatic font selection can cover Czech on a machine with a suitable font. The assistant can mark faces and props so the checker warns about overlapping boxes. Face placement and the final visual review need human or assistant judgment.

The [story checker](skills/personalized-comics/references/continuity.md) flags potential crowding, out-of-order lines and conflicting recorded prop states. It reads the script, so still inspect the pictures. For instance, a cup recorded as broken on page two and intact on page five needs a repair scene or a correction.

Add [box coordinates](skills/personalized-comics/references/workflows.md#editable-pdf-lettering) to keep selected dialogue out of image generation. Run `comic proof "$book"` to preview lettering over the finished PNGs. Change words in the manifest and proof again with the same artwork. Only affected pages need fresh review. For lettering already baked into a picture, edit the image itself.

## Revise without restarting

Run `comic status "$book"` for a read-only check. It distinguishes missing art, new pages awaiting review, changed prompts and replaced illustrations.

Run `comic notes "$book/review.pdf"` for one JSON record per embedded PDF annotation. Check flattened notes and drawings visually. Work from clean originals. Edit the manifest and rerun `plan`. Any changed prompt or PNG loses its approved status. Changes to photos mapped in the [cast profile](skills/personalized-comics/references/cast.md) reopen only pages using the affected character. Review other attachments manually. Before edits, [save a private revision](skills/personalized-comics/references/history.md). Restoring creates a separate project. Snapshots retain unencrypted copies of earlier photos.

## Troubleshooting

| Symptom | What to ask the assistant |
| --- | --- |
| The skill does not appear | Check that the copied folder contains SKILL.md directly. Start a fresh session. |
| No image tool is available | Prepare the storyboard, cast notes and prompts, or use supplied drawings. Try the bundled demo for PDF output. |
| The first run stalls | Check network access for dependency installation and verify Python 3.10+ with venv and pip or uv. |
| Lettering overflows | Enlarge the box or shorten the line, then proof that page with `--page N`. |
| Missing accents or symbols | Supply a licensed TrueType font with the needed glyphs. Complex shaping and bidirectional text need separate lettering. |
| The bleed check fails | Check the aspect ratio against the full bleed size. Extend the background or use margins. |
| Export says review | Run status, inspect the affected proof, then record QA for those pages. |

## Privacy and development

Use a fresh private directory outside the clone for each recipient. The project initializer adds a local ignore file. This is not encryption. A host may transmit content to its model provider. Use only material you have permission to process. Use fictional cases in issues, tests and contributions.

For contributions, include a fictional reproduction and a regression test. Review the [design research and trial briefs](docs/research.md). Run `python -m unittest discover -s tests` with the dependencies from both comic.py and mobile.py installed. Tests use synthetic images and temporary files.

## Design references

The folder layout follows the [Agent Skills specification](https://agentskills.io/specification). Installation paths follow [Codex](https://developers.openai.com/codex/skills) and [Claude Code](https://code.claude.com/docs/en/skills). Separate lettering and visual review address [text placement and consistency limits](https://developers.openai.com/api/docs/guides/image-generation). The [Blambot lettering guide](https://blambot.com/pages/comic-book-grammar-tradition) informed the different tails for speech and thoughts.

## License

The [MIT License](LICENSE) covers this entire repository, including the skill, scripts, documentation, illustrations, animations and example comics.
