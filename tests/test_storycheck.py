import copy
import json
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/personalized-comics"
sys.path.insert(0, str(SKILL / "scripts"))
import storycheck


def line(panel, text="Tea?", kind="speech"):
    return dict(panel=panel, speaker="keeper", kind=kind, text=text)


def check(*pages):
    return storycheck.check({"pages": list(pages)})


class StoryCheck(unittest.TestCase):
    def assertWarns(self, warnings, *fragments):
        self.assertEqual(len(warnings), len(fragments), warnings)
        for warning, fragment in zip(warnings, fragments):
            self.assertIn(fragment, warning)

    def test_example_is_clean_and_untouched(self):
        book = json.loads((SKILL / "assets/lighthouse.json").read_text(encoding="utf8"))
        original = copy.deepcopy(book)
        self.assertEqual(storycheck.check(book), [])
        self.assertEqual(book, original)

    def test_contradiction_across_gap_warns_once(self):
        warnings = check({"after": {"cup": "smashed"}}, {},
                         {"before": {"cup": "intact"}}, {"before": {"cup": "intact"}})
        self.assertWarns(warnings, "Page 3: 'cup' starts as 'intact' but was last 'smashed' on page 1")

    def test_change_within_page_and_matching_state(self):
        self.assertEqual(check({"before": {"cup": "intact"}, "after": {"cup": "smashed"}},
                               {"before": {"cup": " Smashed "}}), [])

    def test_before_only_state_carries_forward(self):
        self.assertWarns(check({"before": {"lamp": "lit"}}, {"before": {"lamp": "dark"}}), "'lamp'")

    def test_crowding_limits(self):
        self.assertEqual(check({"lines": [line(1, "fog " * 25), line(1, "fog " * 25)]}), [])
        self.assertWarns(check({"lines": [line(1, "fog " * 26)]}), "26 words")
        self.assertWarns(check({"lines": [line(1, "fog " * 17)] * 3}), "51 words in total")
        self.assertWarns(check({"lines": [line(1)] * 4}), "4 balloons")
        self.assertEqual(check({"lines": [line(1)] * 3 + [line(1, "CLANG", "sfx")]}), [])

    def test_panel_order(self):
        self.assertWarns(check({"lines": [line(1), line(3), line(2)]}), "returns to panel 2 after panel 3")
        self.assertEqual(check({"lines": [line(1), line(1), line(3)]}), [])

    def test_panel_count(self):
        self.assertWarns(check({"panel_count": 3, "lines": [line(1), line(3, "CLANG", "sfx")]}),
                         "no lettering in panel 2.")
        self.assertWarns(check({"panel_count": 1, "lines": [line(1), line(2)]}), "panel_count is 1")

    def test_malformed_optional_fields(self):
        self.assertWarns(check({"before": ["cup"], "panel_count": 0, "lines": [line("two")]}),
                         "'before'", "'panel_count'", "needs a panel number")


if __name__ == "__main__":
    unittest.main()
