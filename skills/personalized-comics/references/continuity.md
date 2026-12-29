# Continuity check

Run `python scripts/storycheck.py PROJECT/book.json` (path relative to the skill) after editing the script and before drawing. From Python, `storycheck.check(book)` returns a list of warnings. They are advice and never block export.

Three page fields are optional. The page prompts include them. Describe how each change happens in `scene`.

```json
{
  "scene": "1. Mara reaches for the cup. 2. It falls. 3. Mara stares at the pieces.",
  "cast": ["keeper"],
  "panel_count": 3,
  "before": {"cup": "intact, on the shelf"},
  "after": {"cup": "smashed, on the floor"},
  "lines": [{"panel": 1, "speaker": "keeper", "kind": "speech", "text": "Tea first."}]
}
```

- **States:** `before` is compared with the last recorded state, even several pages back. Only letter case and spacing are ignored, so reuse the same wording and prop names. Record a change in `after` on the page that shows it.
- **Crowding:** the guides are 25 words per balloon, 3 balloons per panel and 50 words per panel. Sound effects are excluded. These are rules of thumb. Words are split on spaces, so check languages such as Japanese or Chinese by eye.
- **Order:** list lines by ascending panel number. Panel 1 is read first in both LTR and RTL books.
- **Empty panels:** with `panel_count`, panels without lettering are listed. A silent beat is often right, so confirm it and move on.
