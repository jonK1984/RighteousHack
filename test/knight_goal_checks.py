#!/usr/bin/env python3
"""Knight quest goal level: Cave of the Dragon, Ixoth, riding blanket, Princess Isabel, Ixoth blackout taunt."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class KnightGoalLevelTests(unittest.TestCase):
    def test_goal_level_keeps_cave_ixoth_blanket_and_places_isabel(self):
        goal = read("dat/Kni-goal.lua")
        self.assertIn('des.stair("up", 03,08)', goal)
        self.assertIn(
            'des.object({ id = "saddle", x=50,y=06, buc="blessed", spe=0, '
            'name="Riding Blanket of the Heavenly Host" })',
            goal,
        )
        self.assertIn(
            'des.monster({ id = "Ixoth", x=50, y=06, peaceful=0 })', goal
        )
        m = re.search(
            r'des\.monster\(\{\s*id\s*=\s*"princess",\s*name\s*=\s*"Princess Isabel",'
            r'\s*x\s*=\s*(\d+),\s*y\s*=\s*(\d+),\s*peaceful\s*=\s*1,'
            r'\s*waiting\s*=\s*1,\s*female\s*=\s*true\s*\}\)',
            goal,
        )
        self.assertIsNotNone(m, "Princess Isabel monster entry missing or malformed")
        self.assertNotIn('"prisoner"', goal)
        ix, iy = int(m.group(1)), int(m.group(2))
        mm = re.search(r"des\.map\(\[\[\n(.*?)\n\]\]\)", goal, re.S)
        self.assertIsNotNone(mm)
        rows = mm.group(1).splitlines()
        self.assertEqual(len(rows), 20)
        self.assertEqual(rows[iy][ix], ".", f"Isabel spot ({ix},{iy}) is not floor")

    def test_isabel_displayed_as_princess_never_prisoner(self):
        dn = read("src/do_name.c")
        self.assertIn(
            'mtmp->data == &mons[PM_PRINCESS] && has_mgivenname(mtmp)\n'
            '               && !strcmp(MGIVENNAME(mtmp), "Princess Isabel")',
            dn,
        )
        self.assertNotIn("PM_PRISONER", dn)

    def test_ixoth_blackout_taunt_verbatim_from_spec(self):
        spec = read("doc/knight-quest-spec.md")
        m_spec = re.search(
            r"Ixoth, blackout text on first entering the goal level:\n"
            r'("So, %p,.*?among the rest!")',
            spec,
            re.S,
        )
        self.assertIsNotNone(m_spec, "Could not locate Ixoth taunt in spec")
        expected = m_spec.group(1)

        qlua = read("dat/quest.lua")
        kni = qlua.split("   Kni = {", 1)[1].split("\n   Mon = {", 1)[0]
        m_goal = re.search(
            r'goal_first\s*=\s*\{\s*output\s*=\s*"text",\s*text\s*=\s*\[\[(.*?)\]\]',
            kni,
            re.S,
        )
        self.assertIsNotNone(m_goal, "Kni.goal_first blackout text not found")
        self.assertEqual(m_goal.group(1), expected)

    def test_on_goal_uses_goal_first(self):
        qc = read("src/quest.c")
        self.assertIn('qt_pager("goal_first");', qc)

    def test_editlevel_unchanged(self):
        self.assertIn("#define EDITLEVEL 20 ", read("include/patchlevel.h"))


if __name__ == "__main__":
    unittest.main()
