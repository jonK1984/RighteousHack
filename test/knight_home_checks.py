#!/usr/bin/env python3
"""Knight quest step 2: the home level map, engravings and pasture spawns."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


LEVEL = read("dat/Kni-strt.lua")


def spec_map():
    lines = read("doc/knight-quest-spec.md").splitlines()
    i = next(n for n, l in enumerate(lines) if l.startswith("HOME LEVEL MAP"))
    return lines[i + 2:i + 23]


def spec_spots(ch):
    return sorted((x, y) for y, row in enumerate(spec_map())
                  for x, c in enumerate(row) if c == ch)


def lua_plan():
    return re.search(r"local plan = \[\[\n(.*?)\n\]\]", LEVEL, re.S).group(1)


def call_args(name):
    """(x, y) of each des.<name>(state, x, y) call."""
    return re.findall(r"des\.%s\(\"(\w+)\", (\d+), (\d+)\)" % name, LEVEL)


class Terrain:
    """The plan as the level builds it, before the rooms are filled in."""

    def __init__(self):
        self.rows = [list(r) for r in spec_map()]
        for y, row in enumerate(self.rows):
            for x, c in enumerate(row):
                if c == "}":
                    row[x] = "P" if x < 30 else "}"
                elif c not in "-|+ST.":
                    row[x] = "."
        for _, x, y in call_args("door"):
            self.rows[int(y)][int(x)] = "+"

    def floor(self, x, y):
        return (0 <= y < 21 and 0 <= x < 76 and self.rows[y][x] == ".")

    def fill(self, x, y):
        seen, todo = set(), [(x, y)]
        while todo:
            p = todo.pop()
            if p in seen or not self.floor(*p):
                continue
            seen.add(p)
            px, py = p
            todo += [(px + dx, py + dy) for dx in (-1, 0, 1)
                     for dy in (-1, 0, 1)]
        return seen


def room_seeds():
    block = re.search(r"local rooms = \{(.*?)\n\}", LEVEL, re.S).group(1)
    seeds = [(int(x), int(y))
             for x, y in re.findall(r"\{ (\d+),(\d+) \}", block)]
    for x1, y1, _, _ in re.findall(
            r'des\.region\(\{ region = \{ (\d+),(\d+), (\d+),(\d+) \}, '
            r'type = "[^"]*shop"', LEVEL):
        seeds.append((int(x1), int(y1)))
    return seeds


class KnightHomeMapTests(unittest.TestCase):
    def test_plan_is_the_spec_map_verbatim(self):
        self.assertEqual(lua_plan().split("\n"), spec_map())
        self.assertEqual(len(spec_map()), 21)
        self.assertTrue(all(len(r) == 76 for r in spec_map()))

    def test_level_flags(self):
        flags = re.search(r"des\.level_flags\((.*?)\)", LEVEL).group(1)
        self.assertIn('"noflip"', flags)
        self.assertNotIn("nomongen", flags)
        self.assertIn("des.non_diggable(selection.area(00,00,75,20))", LEVEL)

    def test_doors(self):
        doors = {(int(x), int(y)): s for s, x, y in call_args("door")}
        for x, y in spec_spots("+"):
            self.assertIn((x, y), doors)
        for x in (3, 7, 11, 15):
            self.assertEqual(doors[(x, 4)], "locked")
        self.assertEqual(doors[(67, 9)], "locked")
        self.assertEqual(doors[(17, 7)], "nodoor")
        self.assertEqual(doors[(72, 19)], "nodoor")
        self.assertEqual(spec_spots("C"), [(72, 20)])
        self.assertEqual(len(spec_spots("S")), 4)

    def test_features(self):
        (tx, ty), = spec_spots("\\")
        (fx, fy), = spec_spots("{")
        (ax, ay), = spec_spots("_")
        (px, py), = spec_spots("^")
        (sx, sy), = spec_spots(">")
        self.assertIn('des.feature("throne", %02d, %02d)' % (tx, ty), LEVEL)
        self.assertIn('des.feature("fountain", %02d, %02d)' % (fx, fy), LEVEL)
        self.assertIn('des.altar({ x = %d, y = %02d, align = "law"'
                      % (ax, ay), LEVEL)
        self.assertIn('des.levregion({ region = { %d,%d,%d,%d }, '
                      'type = "branch" })' % (px, py, px, py), LEVEL)
        self.assertIn('des.stair("down", %d, %d)' % (sx, sy), LEVEL)

    def test_shops_and_stock_wait_for_later_steps(self):
        for call in ("des.object", "des.gold", "des.message", "des.trap"):
            self.assertNotIn(call, LEVEL)


class KnightHomeEngravingTests(unittest.TestCase):
    TEXTS = [
        "The Castle of King Constantine of Silene",
        "The King's Stable. Horses for the Lord's knights.",
        "The Armoury of Silene. Saddles, lances, and the furniture of war.",
        "The Apothecary. Anointing oils for the healing of wounds.",
        "The King's Treasury. Sealed until the dragon be slain.",
        "The Wayfarer's House",
    ]

    def test_six_verbatim_engravings_at_the_e_spots(self):
        found = re.findall(
            r'des\.engraving\(\{ x = (\d+), y = (\d+), type = "engrave", '
            r'degrade = false,\s+text = "([^"]*)" \}\)', LEVEL)
        self.assertEqual(len(found), 6)
        self.assertEqual(sorted((int(x), int(y)) for x, y, _ in found),
                         spec_spots("E"))
        self.assertEqual([t for _, _, t in found], self.TEXTS)
        spec = read("doc/knight-quest-spec.md")
        for t in self.TEXTS:
            self.assertIn('"%s"' % t, spec)
            self.assertNotIn("\u2014", t)

    def test_engravings_come_before_the_doorways(self):
        self.assertLess(LEVEL.rindex("des.engraving("),
                        LEVEL.index('des.door("nodoor", 17, 07)'))


class KnightHomeRoomTests(unittest.TestCase):
    """Every building and castle part is a room; the rest is pasture."""

    def setUp(self):
        self.t = Terrain()
        self.rooms = [self.t.fill(*s) for s in room_seeds()]

    def test_sixteen_closed_rooms(self):
        self.assertEqual(len(self.rooms), 16)
        for seed, room in zip(room_seeds(), self.rooms):
            self.assertTrue(room, seed)
            self.assertNotIn((0, 0), room, seed)
            self.assertTrue(all(0 < y < 20 for _, y in room), seed)
        for i, a in enumerate(self.rooms):
            for b in self.rooms[i + 1:]:
                self.assertFalse(a & b)

    def test_pasture_is_only_the_outer_ground(self):
        inside = set().union(*self.rooms)
        pasture = self.t.fill(0, 1) | self.t.fill(75, 20)
        self.assertFalse(pasture & inside)
        floor = {(x, y) for y in range(21) for x in range(76)
                 if self.t.floor(x, y)}
        self.assertEqual(floor - inside, pasture)

    def test_castle_and_buildings_are_inside(self):
        inside = set().union(*self.rooms)
        for ch in "@#\\_*{!^G":
            for x, y in spec_spots(ch):
                if ch == "G" and x == 36:
                    continue  # the two gate guards stand on the causeway
                self.assertIn((x, y), inside, (ch, x, y))
        for x, y in [(37, 10), (16, 14), (27, 16), (72, 20)]:
            self.assertNotIn((x, y), inside)
        for p in [(36, 9), (36, 10), (36, 11), (21, 7), (22, 7)]:
            self.assertNotIn(p, inside)

    def test_room_making_features_are_placed_after_the_rooms(self):
        last_room = LEVEL.index("irregular = true")
        for feat in ('des.feature("throne"', 'des.feature("fountain"',
                     "des.altar("):
            self.assertGreater(LEVEL.index(feat), last_room)
        keep = re.search(r"local keep = \{(.*?)\}", LEVEL, re.S).group(1)
        self.assertNotIn('"{"', keep)
        self.assertNotIn("\\\\", keep)


class KnightPastureSpawnTests(unittest.TestCase):
    def setUp(self):
        self.src = read("src/knightq.c")
        self.makemon = read("src/makemon.c")

    def test_only_newt_gecko_iguana(self):
        self.assertIn("pasture_mons[] = { PM_NEWT, PM_GECKO, PM_IGUANA };",
                      self.src)
        self.assertIn("&mons[ROLL_FROM(pasture_mons)]", self.src)

    def test_only_open_ground_outside_every_room(self):
        self.assertIn("levl[x][y].typ == ROOM", self.src)
        self.assertIn("!*in_rooms(x, y, 0)", self.src)
        self.assertIn("Role_if(PM_KNIGHT) && Is_qstart(&u.uz)", self.src)

    def test_random_spawns_use_it(self):
        self.assertIn("if (anymon && x == 0 && y == 0 && knight_home_here())"
                      " {\n        if (!(ptr = knight_pasture_spawn(&cc)))",
                      self.makemon)

    def test_built_everywhere(self):
        for rel in ("sys/unix/Makefile.src", "sys/windows/Makefile.nmake",
                    "sys/windows/vs/NetHack/NetHack.vcxproj",
                    "sys/windows/vs/NetHackW/NetHackW.vcxproj"):
            self.assertIn("knightq", read(rel), rel)
        self.assertEqual(read("sys/windows/Makefile.nmake").count(
            "knightq.o: knightq.c $(HACK_H)"), 2)

    def test_editlevel_unchanged(self):
        self.assertRegex(read("include/patchlevel.h"),
                         r"#define EDITLEVEL\s+20\b")


if __name__ == "__main__":
    unittest.main()
