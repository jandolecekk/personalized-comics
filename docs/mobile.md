# A comic for the phone

Ask for “a scrolling copy I can read offline on my phone.” The assistant can
convert the latest approved digital PDF to a single file called `mobile.html`
in the same export folder. Open it in a browser, tap a page number, scroll
vertically and pinch to zoom. No hosting, JavaScript or network access is
needed to read it. Some messaging apps block HTML attachments or offer only
a limited preview. In that case send the digital PDF instead.

## Local conversion

Run from the installed skill directory. Substitute the actual PDF path.

```sh
uv run --script scripts/mobile.py PROJECT/exports/1/digital.pdf --title "The Keeper"
```

The first conversion can download Pillow and pypdfium2. With those packages
already installed in Python 3.10+, use `python3 scripts/mobile.py` with the
same arguments. The converter reads the supplied PDF as-is, including visible
lettering. It does not check the project's approvals. Use a proof PDF only for
private review. Existing mobile files are protected against overwrites.

Pages are embedded as JPEG images, 1440 pixels wide by default. Try
`--width 960` for smaller files or `--width 1920` for fine lettering.
Check text on a phone before sharing. The reader preserves panel order and
page layout, including right-to-left artwork. It cannot reflow speech, provide
a transcript or retain selectable PDF text. For long books the HTML file
can use substantial memory. Keep the PDF and editable project as originals.

The HTML contains every visible page and the supplied title. Keep it private
unless the reader has agreed to share it.
