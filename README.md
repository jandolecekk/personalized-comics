# Personalized Comics

Turn a person's habits, favorite phrases and small adventures into a comic they will recognize. An English-language skill for Codex and Claude Code, with a local Python companion for page planning, review and PDF production.

> Make a four-page gift comic about a fictional lighthouse keeper who labels everything. Use warm watercolor, write the dialogue in Spanish and end on a silent visual joke. Show me the storyboard before drawing.

<img src="skills/personalized-comics/assets/lighthouse.png" width="460" alt="Mara labels a kettle and a gull's perch. The gull steals the label. Mara decides to try pencil." />

*The Keeper* is a fictional, AI-illustrated sample in the adventure style. Try its [one-page script](skills/personalized-comics/assets/lighthouse.json) below. New generations will vary.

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

## Install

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

These are text art directions. Add a named entry to [styles.json](skills/personalized-comics/references/styles.json) to extend the catalog. For a single book, add an optional top-level `art_notes` string. Keep likeness, lighting and lettering decisions consistent across pages.

## Optional local workflow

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

Each export writes a new numbered folder under `exports/`. Digital PDFs fit the artwork. A4, A5 and Letter print PDFs preserve proportions with margins in millimeters, in reading order. Resolution warnings do not resample artwork. This is a white-margin workflow without bleed, CMYK conversion, PDF/X certification or booklet imposition.

## Dialogue and continuity

The [story checker](skills/personalized-comics/references/continuity.md) flags potential crowding, out-of-order lines and conflicting recorded prop states. It reads the script, so still inspect the pictures. For instance, a cup recorded as broken on page two and intact on page five needs a repair scene or a correction.

Add [box coordinates](skills/personalized-comics/references/workflows.md#editable-pdf-lettering) to keep selected dialogue out of image generation. Run `comic proof "$book"` to preview lettering over the finished PNGs. Change words in the manifest and proof again with the same artwork. Only affected pages need fresh review. For lettering already baked into a picture, edit the image itself.

## Revise without restarting

Run `comic status "$book"` for a read-only check. It distinguishes missing art, new pages awaiting review, changed prompts and replaced illustrations.

Run `comic notes "$book/review.pdf"` for one JSON record per embedded PDF annotation. Check flattened notes and drawings visually. Work from clean originals. Edit the manifest and rerun `plan`. Any changed prompt or PNG loses its approved status. If the only change is a reference photo, manually review the related pages. Keep earlier art in a separate version folder before replacing a page.

## Privacy and development

Use a fresh private directory outside the clone for each recipient. The project initializer adds a local ignore file. This is not encryption. A host may transmit content to its model provider. Use only material you have permission to process. Use fictional cases in issues, tests and contributions.

Run `python -m unittest discover -s tests` with the script dependencies installed. Tests use synthetic images and temporary files.

## Design references

The folder layout follows the [Agent Skills specification](https://agentskills.io/specification). Installation paths follow [Codex](https://developers.openai.com/codex/skills) and [Claude Code](https://code.claude.com/docs/en/skills). Separate lettering and visual review address [text placement and consistency limits](https://developers.openai.com/api/docs/guides/image-generation). The [Blambot lettering guide](https://blambot.com/pages/comic-book-grammar-tradition) informed the different tails for speech and thoughts.
