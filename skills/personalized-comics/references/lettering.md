# Lettering options

These options style lines that have a `box`. All are optional. A line without them keeps the original look: a rounded balloon with a straight tail, or a square yellow caption. Unboxed lines stay in the image prompt and ignore these options.

| Field | Values | Use on |
| --- | --- | --- |
| `font` | `sans`, `serif`, `mono`, `comic`, `display`, `vera`, `book` | Any boxed line |
| `balloon` | `round`, `oval`, `burst`, `cloud`, `whisper`, `box` | Speech, thought, caption |
| `tail_style` | `straight`, `curved` | Speech or thought with a `tail` |
| `sfx_style` | `pop`, `impact`, `quiet` | Sound effects |
| `color` | `"#RRGGBB"` letter color | With `sfx_style` |
| `angle` | -45 to 45 degrees, positive turns counterclockwise | With `sfx_style` |

```json
{"panel":1,"speaker":"keeper","kind":"speech","text":"Who took my pencil?","box":[0.08,0.05,0.4,0.12],"tail":[0.3,0.27],"balloon":"oval","tail_style":"curved","font":"comic"}
```

```json
{"panel":2,"speaker":"-","kind":"sfx","text":"CLANG!","box":[0.5,0.4,0.4,0.14],"sfx_style":"impact","font":"display","angle":-10}
```

## Balloons and tails

Setting `balloon` or `tail_style` turns on the refined drawing: tail and balloon share one outline, and rows are evened out. If only `tail_style` is set, speech stays `round`, and thoughts become a `cloud`.

- Use `round` or `oval` for ordinary talk, `burst` for shouting, `whisper` for a dashed quiet voice and `cloud` for thoughts. Keep one ordinary shape through the book, so the others stand out.
- `oval`, `cloud` and `burst` hold less text than `round`. Enlarge the box when the text overflows.
- A `curved` tail leaves the nearer edge and bends toward the speaker. Place the tip near the mouth, clearly outside the balloon. For thoughts, either value draws a trail of bubbles.
- Force a line break with a newline in `text`. In Czech, use one to keep a single-letter preposition with the next word.

## Sound effects

Styled effects have no balloon. The letters grow to fill the box, up to 144 points, including their outline, shadow and rotation. Use a newline for stacked words, since effects never wrap on their own. `pop` is yellow with a dark outline, `impact` is red with a white outline and `quiet` is white with a slate outline and no shadow. The outline and shadow are extra copies of the word, so copying text from the PDF can repeat it.

## Fonts and Czech

- `sans`, `serif` and `mono` use the standard PDF fonts for Windows Western text. Those fonts are not embedded. For other Latin, Greek or Cyrillic letters they switch to an installed font such as Arial, Times New Roman, Liberation or DejaVu, which is embedded.
- `comic` needs Comic Neue, Comic Sans MS or Comic Relief. `display` needs Impact, Anton or Bebas Neue. A missing choice stops with an error and is never swapped silently.
- `vera` comes with the PDF library and is always embedded. It lacks several Czech letters, including r, e and n with caron and u with ring.
- `book` is the project's `font.ttf`. When that file exists, it is also the default for lines without `font`.

Czech needs no setting on a computer with one of these fonts. Lines without `font` on the same page share one automatic font. Pages that need no special letters stay in Helvetica, so set `font.ttf` for one consistent typeface across a book. If no installed font covers the text, the command names the characters. Install DejaVu or Liberation, or add a licensed `font.ttf`.

No font files ship with this skill. Installed fonts differ between computers and are not saved in project revisions. For a book that must render the same elsewhere, use `font.ttf`. Check that the font's license allows embedding before publishing.

Arabic, Hebrew, Indic and other scripts that need shaping are refused. Use an external lettering workflow for them.

After any change, make a new proof and check every balloon, tail and accent before approving the page.
