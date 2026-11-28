#!/usr/bin/env python3
"""The vibrating-square wall from reveal_gates() is diggable."""

import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def function_body(src, name):
    start = src.index(name + "(")
    # The signature may span lines. The body starts at the next brace.
    brace = src.index("{", start)
    depth = 0
    for i in range(brace, len(src)):
        if src[i] == "{":
            depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0:
                return src[brace : i + 1]
    raise AssertionError("unclosed " + name)


class RevealGatesTests(unittest.TestCase):
    def test_gate_wall_is_diggable_and_still_blocks_passwall(self):
        body = function_body(read("src/mklev.c"), "reveal_gates")
        self.assertIn("levl[x][y].wall_info |= W_NONPASSWALL;", body)
        self.assertIn("levl[x][y].wall_info &= ~W_NONDIGGABLE;", body)
        self.assertNotIn("W_NONDIGGABLE | W_NONPASSWALL", body)
        self.assertNotIn("wallification(", body)
        self.assertNotIn("set_wall_state(", body)

    def test_later_wall_updates_do_not_set_nondiggable(self):
        display = read("src/display.c")
        state = function_body(display, "xy_set_wall_state")
        self.assertIn("lev->wall_info = (lev->wall_info & ~WM_MASK) | wmode;", state)
        self.assertNotIn("W_NONDIGGABLE", state)
        walls = function_body(read("src/mkmaze.c"), "wallification")
        self.assertNotIn("W_NONDIGGABLE", walls)
        self.assertNotIn("wall_info", walls)
        # Edge walls are marked only while the level is first built.
        mklev = read("src/mklev.c")
        self.assertEqual(mklev.count("bound_digging("), 1)
        self.assertIn("bound_digging();", function_body(mklev, "level_finalize_topology"))


if __name__ == "__main__":
    unittest.main()
