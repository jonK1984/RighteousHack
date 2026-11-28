#!/usr/bin/env python3
"""Knight quest step 5: the 8 castle guards and the Captain of the Guards."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


LEVEL = read("dat/Kni-strt.lua")
SRC = read("src/knightq.c")
SPEC = read("doc/knight-quest-spec.md")


def spec_spots(ch):
    lines = SPEC.splitlines()
    i = next(n for n, l in enumerate(lines) if l.startswith("HOME LEVEL MAP"))
    rows = lines[i + 2:i + 23]
    return sorted((x, y) for y, row in enumerate(rows)
                  for x, c in enumerate(row) if c == ch)


class GuardAndCaptainPlacementTests(unittest.TestCase):
    def test_eight_watchmen_at_g_spots(self):
        placed = sorted(
            (int(x), int(y)) for x, y in re.findall(
                r'id = "watchman", x = (\d+), y = (\d+), peaceful = 1, waiting = 1',
                LEVEL))
        self.assertEqual(len(placed), 8)
        self.assertEqual(placed, spec_spots("G"))

    def test_captain_at_c_spot(self):
        (cx, cy), = spec_spots("C")
        self.assertIn(
            'id = "watch captain", name = "Captain of the Guards",\n'
            '              x = %d, y = %d, peaceful = 1, waiting = 1'
            % (cx, cy), LEVEL)


class GuardAndCaptainLinesTests(unittest.TestCase):
    HINT = (
        "Beware the marshes beyond the stair, good knight. "
        "The mire will hold fast a man on foot, "
        "but a steed beareth his rider over it lightly."
    )
    LORE = [
        "The princess Isabel is fair beyond any maid in Silene. Her beauty is renowned in every land.",
        "The King hath fasted and prayed many days that the Lord would send a deliverer.",
        "Ixoth came up out of the marshes and poisoned the waters. No herd will drink of them now.",
        "The King's treasury is sealed. It shall not be opened until the dragon be slain.",
        "The Captain of the Guards letteth no untried knight pass to the marshes.",
        "The princess was taken at the brook as she went out to draw water. We heard her cry, but the beast was swift.",
    ]
    CAPTAIN_LOW = (
        "Halt, %s. None pass to the marshes but knights proven in battle. "
        "Return when thou art stronger."
    )
    CAPTAIN_HIGH = "Thou art proven, %s. Pass, and God speed thee."

    def test_all_guard_lines_verbatim_from_spec(self):
        self.assertIn(self.HINT, SRC)
        self.assertIn('"%s"' % self.HINT, SPEC)
        self.assertEqual(SRC.count("guard_hint"), 3)  # 1 def + 2 guards
        for line in self.LORE:
            self.assertIn(line, SRC)
            self.assertIn('"%s"' % line, SPEC)
            self.assertNotIn("\u2014", line)

    def test_captain_lines_and_xl14_gate(self):
        self.assertIn(self.CAPTAIN_LOW, SRC)
        self.assertIn(self.CAPTAIN_HIGH, SRC)
        self.assertIn('"%s"' % self.CAPTAIN_LOW.replace("%s", "%p"), SPEC)
        self.assertIn('"%s"' % self.CAPTAIN_HIGH.replace("%s", "%p"), SPEC)
        self.assertIn("if (u.ulevel < 14)", SRC)
        self.assertIn("captain_step_aside(mtmp);", SRC)
        self.assertIn("rloc_to(mtmp, nx, ny);", SRC)

    def test_captain_aside_spots_open_stairs_and_notch(self):
        m = re.search(r"captain_aside\[\]\s*=\s*\{(.*?)\};", SRC, re.S)
        self.assertIsNotNone(m)
        spots = [(int(x), int(y)) for x, y in re.findall(r"\{\s*(\d+),\s*(\d+)\s*\}", m.group(1))]
        self.assertTrue(spots)
        for spot in spots:
            self.assertNotIn(spot, [(72, 20), (72, 19), (73, 20), (72, 18)])


class GuardAndCaptainProtectionTests(unittest.TestCase):
    def test_protected_from_pets_and_hold_posts(self):
        mon = read("src/mon.c")
        self.assertIn("knight_is_guard(mtmp) || knight_is_captain(mtmp)", mon)
        self.assertIn("if (knight_holds_post(mtmp))", read("src/monmove.c"))
        self.assertIn('!strcmp(MGIVENNAME(mon), "Captain of the Guards")',
                      read("src/do_name.c"))

    def test_editlevel_unchanged(self):
        self.assertRegex(read("include/patchlevel.h"),
                         r"#define EDITLEVEL\s+20\b")


if __name__ == "__main__":
    unittest.main()
