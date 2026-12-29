#!/usr/bin/env python3
"""The buttons under the post list must fit on a phone: python3 -I tools/test_pagination.py

"← По-нови", "2 / 5" and "По-стари →" need about 375 px in one row, a 360 px phone
has 312, so the labels once broke in two at the hyphen.
"""
import re
import unittest
from pathlib import Path

CSS = (Path(__file__).resolve().parent.parent / "static/css/styles.css").read_text(encoding="utf-8")


class Pagination(unittest.TestCase):
    def test_labels_never_break(self):
        self.assertRegex(CSS, r"\n\.blog-pagination \.btn, \.blog-page-info \{[^}]*white-space: nowrap;")

    def test_phone_puts_page_number_on_its_own_row(self):
        blocks = re.findall(r"@media \(max-width: (\d+)px\) \{\n((?:  .*\n)+)\}", CSS)
        phone = [(int(w), b) for w, b in blocks if ".blog-pagination {" in b]
        self.assertEqual(len(phone), 1)
        width, block = phone[0]
        self.assertGreaterEqual(width, 430)  # the widest common phones
        self.assertRegex(block, r"\.blog-pagination \{[^}]*flex-wrap: wrap;")
        self.assertRegex(block, r"\.blog-page-info \{[^}]*flex-basis: 100%;")


if __name__ == "__main__":
    unittest.main()
