# /// script
# requires-python = ">=3.10"
# ///
"""Advisory story and continuity checks for book.json. Never blocks production."""
import json
import sys

MAX_BALLOON_WORDS = 25
MAX_PANEL_WORDS = 50
MAX_PANEL_BALLOONS = 3


def is_number(value):
    return type(value) is int and value > 0


def normal(state):
    return " ".join(state.split()).casefold() if isinstance(state, str) else state


def check(book):
    """Return human-readable warnings in page order. The book is not modified."""
    warnings = []
    known = {}  # prop -> (state, page where it was last recorded)
    for number, page in enumerate(book.get("pages", []), 1):
        where = f"Page {number}"
        warnings += [f"{where}: {text}" for text in
                     check_states(page, number, known) + check_panels(page) + check_layout(page)]
    return warnings


def check_states(page, number, known):
    found = []
    for field in ("before", "after"):
        states = page.get(field) or {}
        if not isinstance(states, dict):
            found.append(f"'{field}' should map each prop to its state.")
            continue
        for prop, state in states.items():
            if field == "before" and prop in known:
                last, source = known[prop]
                if normal(last) != normal(state):
                    found.append(f"'{prop}' starts as '{state}' but was last '{last}' on page "
                                 f"{source}. Show the change or correct one of the states.")
            # Adopt the new state even after a conflict, so one slip warns once.
            known[prop] = (state, number)
    return found


def rectangle(box):
    """Convert a normalized lettering or protected box to page edges."""
    if not (isinstance(box, list) and len(box) == 4 and
            all(type(n) in (float, int) and 0 <= n <= 1 for n in box)):
        return None
    x, y, width, height = box
    if width and height and x + width <= 1 and y + height <= 1:
        return x, y, x + width, y + height
    return None


def overlaps(a, b):
    # Touching edges can differ by a rounding error in normalized coordinates.
    return (min(a[2], b[2]) - max(a[0], b[0]) > 1e-9 and
            min(a[3], b[3]) - max(a[1], b[1]) > 1e-9)


def check_layout(page):
    found = []
    regions = page.get("protected", [])
    if not isinstance(regions, list):
        found.append("'protected' should be a list of page rectangles.")
        regions = []
    occupied = []
    for i, region in enumerate(regions, 1):
        bounds = rectangle(region)
        if bounds is None:
            found.append(f"protected region {i} needs [left, top, width, height] inside the page.")
        else:
            occupied.append((f"protected region {i}", bounds))
    for i, line in enumerate(page.get("lines") or [], 1):
        if "box" not in line:
            continue
        bounds = rectangle(line["box"])
        if bounds is None:
            found.append(f"line {i} needs a nonempty lettering box inside the page.")
            continue
        for label, other in occupied:
            if overlaps(bounds, other):
                found.append(f"line {i} overlaps {label}. Check the proof or move the lettering.")
        occupied.append((f"line {i}", bounds))
    return found


def check_panels(page):
    found = []
    panels = {}
    highest = 0
    count = page.get("panel_count")
    if count is not None and not is_number(count):
        found.append("'panel_count' should be a whole number above zero.")
        count = None
    silent = page.get("silent_panels", [])
    if not isinstance(silent, list) or any(
            not is_number(p) or (count is not None and p > count) for p in silent):
        found.append("'silent_panels' should list valid panel numbers, counting from 1.")
        silent = []
    silent = set(silent)
    for position, line in enumerate(page.get("lines") or [], 1):
        panel = line.get("panel")
        if not is_number(panel):
            found.append(f"line {position} needs a panel number, counting from 1.")
            continue
        if panel < highest:
            found.append(f"line {position} returns to panel {panel} after panel {highest}. "
                         "List lines in reading order.")
        highest = max(highest, panel)
        words = len(str(line.get("text", "")).split())
        if line.get("kind") != "sfx":
            panels.setdefault(panel, []).append(words)
            if words > MAX_BALLOON_WORDS:
                found.append(f"line {position} in panel {panel} has {words} words "
                             f"(aim for {MAX_BALLOON_WORDS} or fewer). Trim or split it.")
        else:
            panels.setdefault(panel, [])
    for panel, balloons in sorted(panels.items()):
        if panel in silent:
            found.append(f"panel {panel} is marked silent but contains lettering.")
        if len(balloons) > MAX_PANEL_BALLOONS:
            found.append(f"panel {panel} has {len(balloons)} balloons or captions "
                         f"(aim for {MAX_PANEL_BALLOONS} or fewer). Move some to another panel.")
        if len(balloons) > 1 and sum(balloons) > MAX_PANEL_WORDS:
            found.append(f"panel {panel} has {sum(balloons)} words in total "
                         f"(aim for {MAX_PANEL_WORDS} or fewer). Trim or add a panel.")
    if count is not None:
        extra = [str(p) for p in sorted(panels) if p > count]
        if extra:
            found.append(f"lettering uses panel {', '.join(extra)} but panel_count is {count}.")
        empty = [str(p) for p in range(1, count + 1) if p not in panels and p not in silent]
        if empty:
            found.append(f"no lettering in panel {', '.join(empty)}. "
                         "Confirm each is an intentional silent beat described in the scene.")
    return found


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: storycheck.py PROJECT/book.json")
    with open(sys.argv[1], encoding="utf8") as source:
        print("\n".join(check(json.load(source))) or "No warnings")
