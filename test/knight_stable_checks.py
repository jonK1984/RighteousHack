#!/usr/bin/env python3
"""Knight quest step 3: the King's Stable purchase mechanic."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


LEVEL = read("dat/Kni-strt.lua")
SRC = read("src/knightq.c")
SPEC = read("doc/knight-quest-spec.md")


class StablePlacementTests(unittest.TestCase):
    def test_stablemaster_and_four_steeds_placed(self):
        self.assertIn('id = "human", name = "stablemaster", x = 09, y = 06',
                      LEVEL)
        self.assertIn('id = "pony", x = 03, y = 02, peaceful = 1', LEVEL)
        self.assertIn('id = "horse", x = 07, y = 02, peaceful = 1', LEVEL)
        self.assertIn('id = "horse", x = 11, y = 02, peaceful = 1', LEVEL)
        self.assertIn('id = "warhorse", x = 15, y = 02, peaceful = 1', LEVEL)
        self.assertEqual(len(re.findall(r"des\.monster\(", LEVEL)), 5)

    def test_steeds_tamed_on_setup(self):
        self.assertIn("knight_home_setup();", read("src/mklev.c"))
        self.assertIn("tamedog(mtmp, (struct obj *) 0, FALSE)", SRC)


class StablePricingAndLinesTests(unittest.TestCase):
    LINES = [
        "Welcome, good knight, to the King's Stable. Every beast here is gentle and ready for the saddle.",
        "This %s is thine for %d pieces of gold. Wilt thou buy?",
        "Well chosen. The gate is open; take thy steed and ride in the Lord's service.",
        "Thou hast not gold enough for this beast. Return when thy purse is fuller.",
        "As thou wilt. The stall shall wait for thee.",
    ]

    def test_stall_table_matches_spec(self):
        rows = re.findall(
            r'\{\s*(\d+),\s*(\d+),\s*\d+,\s*\d+,\s*2,\s*3,\s*(\d+),\s*2,\s*"(\w+)",\s*(\d+)\s*\}',
            SRC)
        self.assertEqual(rows, [
            ("3", "4", "3", "pony", "500"),
            ("7", "4", "7", "horse", "2500"),
            ("11", "4", "11", "horse", "2500"),
            ("15", "4", "15", "warhorse", "7500"),
        ])

    def test_all_five_lines_verbatim_from_spec(self):
        for line in self.LINES:
            self.assertIn(line, SRC)
            self.assertIn('"%s"' % line, SPEC)
            self.assertNotIn("\u2014", line)


class StableWiringTests(unittest.TestCase):
    def test_chat_and_open_hooks(self):
        self.assertIn("if (knight_home_chat(mtmp))", read("src/sounds.c"))
        self.assertIn("if (knight_stall_open(cc.x, cc.y))", read("src/lock.c"))

    def test_unpaid_stalls_blocked_everywhere(self):
        self.assertGreaterEqual(read("src/lock.c").count("knight_stall_blocks"), 3)
        self.assertIn("knight_stall_blocks(x, y)", read("src/dokick.c"))
        self.assertIn("knight_stall_blocks(dpx, dpy)", read("src/dig.c"))
        self.assertIn("knight_stall_locked(x, y)", read("src/zap.c"))
        self.assertIn("knight_in_unpaid_stall(mtmp->mx, mtmp->my)",
                      read("src/apply.c"))

    def test_stablemaster_protected_from_pets_and_named_on_farlook(self):
        self.assertIn("if (knight_is_stablemaster(mtmp))", read("src/mon.c"))
        self.assertIn('!strcmp(MGIVENNAME(mon), "stablemaster")',
                      read("src/do_name.c"))

    def test_saved_bits_and_editlevel(self):
        self.assertIn("Bitfield(knight_stalls, 4);", read("include/you.h"))
        self.assertRegex(read("include/patchlevel.h"),
                         r"#define EDITLEVEL\s+20\b")


if __name__ == "__main__":
    unittest.main()
