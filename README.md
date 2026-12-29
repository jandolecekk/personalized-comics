# Personalized Comics

Turn a person's habits, favorite phrases and small adventures into a comic they will recognize. An English-language skill for Codex and Claude Code, with a local Python companion for page planning, review and PDF production.

> Make a four-page gift comic about a fictional lighthouse keeper who labels everything. Use warm watercolor, write the dialogue in Spanish and end on a silent visual joke. Show me the storyboard before drawing.

## Install

Clone into a fresh directory. On macOS or Linux, choose one of the following from the repository root. The commands copy only the skill. Check for an existing installation before updating.

```sh
git clone https://github.com/jandolecekk/personalized-comics.git
cd personalized-comics
```

**Codex**

```sh
mkdir -p ~/.codex/skills
cp -R skills/personalized-comics ~/.codex/skills/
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

## Local workflow

Install [uv](https://docs.astral.sh/uv/) or use Python 3.10+ with the dependencies listed at the top of the script. The first uv run may download dependencies. The CLI works without an AI account.

```sh
comic() { uv run --script skills/personalized-comics/scripts/comic.py "$@"; }
comic styles
book="$HOME/Comics/lighthouse"
comic init "$book" --pages 4 --style watercolor --language Spanish
```

For a ready-made fictional example, run `comic example "$HOME/Comics/demo"` in a fresh directory instead. It writes the manifest and first prompt without requesting artwork.

Fill in `book.json` using the [working manifest example](skills/personalized-comics/SKILL.md#produce-and-revise). Count covers in the page total. Each listed speaker must be in the page cast. Use a dash for unsigned captions or sound effects. Specify panel order inside the scene.

```sh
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

## Revise without restarting

Run `comic status "$book"` for a read-only check. It distinguishes missing art, new pages awaiting review, changed prompts and replaced illustrations.

Run `comic notes "$book/review.pdf"` for one JSON record per embedded PDF annotation. Check flattened notes and drawings visually. Work from clean originals. Edit the manifest and rerun `plan`. Any changed prompt or PNG loses its approved status. If the only change is a reference photo, manually review the related pages. Keep earlier art in a separate version folder before replacing a page.

## Privacy and development

Use a fresh private directory outside the clone for each recipient. The project initializer adds a local ignore file. This is not encryption. A host may transmit content to its model provider. Use only material you have permission to process. Use fictional cases in issues, tests and contributions.

Run `python -m unittest discover -s tests` with the script dependencies installed. Tests use synthetic images and temporary files.
