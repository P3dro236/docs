"""Regression fixtures for scan_text_integrity. Run: python3 -m unittest discover -s scripts/tests"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from _common import scan_text_integrity  # noqa: E402


def rules(text: str) -> set[str]:
    return {rule for _, rule, _ in scan_text_integrity(text)}


class DamagedText(unittest.TestCase):
    def test_escape_decoded_as_control_character(self):
        for damaged in ("$\x0crac{1}{2}$", "$x \x07pprox 2$", "$\x08ig($", "$\x0bec{v}$", "a\x1b[0m", "bad \ufffd"):
            with self.subTest(damaged=damaged):
                self.assertEqual(rules(damaged), {"text.control_char"})

    def test_lone_carriage_return(self):
        self.assertIn("text.control_char", rules("$$\\left( x \right)$$"))

    def test_tab_inside_math(self):
        for damaged in ("$\text{cost}$", "$I \to 0$", "$$a \times b$$"):
            with self.subTest(damaged=damaged):
                self.assertEqual(rules(damaged), {"text.math_escape"})

    def test_right_turned_into_line_break(self):
        self.assertEqual(rules("$$\\left( x \night)$$"), {"text.math_escape"})

    def test_code_span_split_by_blank_line(self):
        self.assertEqual([(3, "text.code_span"), (5, "text.code_span")], [f[:2] for f in scan_text_integrity("ok\n\nsend `: ping\n\n` often\n")])

    def test_line_number(self):
        self.assertEqual(scan_text_integrity("ok\n\nx \x07")[0][0], 3)


class LegitimateText(unittest.TestCase):
    def test_accepted(self):
        for text in (
            "a\tb\n\tindented\n",
            "line one\r\nline two\r\n",
            "```make\nall:\n\techo $HOME\t$PATH\n```\n",
            "`$A\t$B` costs",
            "costs $5\nor\t$6",
            "$$\n\\frac{a}{b} \\approx \\text{c}\n$$",
            "$$\\left( x \\right) \\leftarrow \\rightarrow$$",
            "a span `over\nlines` and ``with ` inside``",
            "acentuação, 漢字, emoji 🎛️",
        ):
            with self.subTest(text=text):
                self.assertEqual(scan_text_integrity(text), [])


if __name__ == "__main__":
    unittest.main()
