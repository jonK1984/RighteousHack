#!/usr/bin/env python3
"""Knight quest step 9: King Constantine quest text verbatim from spec."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class KnightQuestTextTests(unittest.TestCase):
    def setUp(self):
        self.spec = read("doc/knight-quest-spec.md")
        qlua = read("dat/quest.lua")
        self.kni = qlua.split("   Kni = {", 1)[1].split("\n   Mon = {", 1)[0]

    def _entry_text(self, key):
        m = re.search(
            rf'{key}\s*=\s*\{{[^{{}}]*output\s*=\s*"text",[^{{}}]*text\s*=\s*\[\[(.*?)\]\]',
            self.kni,
            re.S,
        )
        self.assertIsNotNone(m, f"Kni.{key} blackout text entry not found")
        return m.group(1)

    def test_leader_first_verbatim_blackout(self):
        m = re.search(
            r'King Constantine first greeting \(blackout quest text window\):\n'
            r'("Hear me, %p\..*?He hath sent thee\.")',
            self.spec,
            re.S,
        )
        self.assertIsNotNone(m)
        self.assertEqual(self._entry_text("leader_first"), m.group(1))

    def test_badlevel_verbatim(self):
        m = re.search(r'Below XL 14: ("Yet thou art young.*?my daughter\.")', self.spec)
        self.assertIsNotNone(m)
        self.assertEqual(self._entry_text("badlevel"), m.group(1))

    def test_assignquest_verbatim(self):
        m = re.search(r'XL 14\+: ("Thou art proven in battle.*?go with thee\.")', self.spec)
        self.assertIsNotNone(m)
        self.assertEqual(self._entry_text("assignquest"), m.group(1))

    def test_encourage_and_offeredit_verbatim_and_no_merlin(self):
        self.assertIn(
            '\\"Isabel is yet in the dragon\'s keeping. Delay not, %p; the Lord go with thee.\\"',
            self.kni,
        )
        self.assertNotIn("Merlin", self.kni)


if __name__ == "__main__":
    unittest.main()
