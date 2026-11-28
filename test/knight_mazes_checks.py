#!/usr/bin/env python3
"""Knight quest marsh mazes: Marsh's Edge, Deep Fen, Heart of the Marsh."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

MAZE_FILES = [
    (1, "dat/Kni-fila.lua", (1, 1), (73, 19), False),
    (2, "dat/Kni-filb.lua", (1, 1), (73, 19), False),
    (3, "dat/Kni-loca.lua", (1, 1), (37, 10), True),
]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def spec_maze(num):
    lines = read("doc/knight-quest-spec.md").splitlines()
    idx = lines.index(f"MAZE {num}")
    return lines[idx + 1:idx + 22]


def lua_plan(rel):
    m = re.search(r"local plan = \[\[\n(.*?)\n\]\]", read(rel), re.S)
    assert m, f"no plan block in {rel}"
    return m.group(1).splitlines()


class KnightMarshMazesTests(unittest.TestCase):
    def test_plans_match_spec_character_for_character(self):
        for num, rel, up, dn, has_center_door in MAZE_FILES:
            spec = spec_maze(num)
            got = lua_plan(rel)
            self.assertEqual(len(spec), 21, rel)
            self.assertTrue(all(len(r) == 75 for r in spec), rel)
            self.assertEqual(got, spec, f"MAZE {num} mismatch in {rel}")
            self.assertEqual(got[up[1]][up[0]], "<", rel)
            self.assertEqual(got[dn[1]][dn[0]], ">", rel)
            if has_center_door:
                self.assertEqual(got[10][33], "+", rel)
                self.assertEqual(got[9][33], "|", rel)
                self.assertEqual(got[11][33], "|", rel)

    def test_bog_terrain_never_water(self):
        for _, rel, up, dn, _ in MAZE_FILES:
            text = read(rel)
            self.assertIn('des.level_flags("mazelevel", "noflip")', text)
            self.assertIn('if c == "}" then\n         c = "b"', text)
            self.assertNotIn('c = "P"', text)
            self.assertNotIn('c = "}"', text)
            self.assertIn(f'des.stair("up", {up[0]}, {up[1]})', text)
            self.assertIn(f'des.stair("down", {dn[0]}, {dn[1]})', text)

    def test_six_bog_free_pockets_and_two_oils_each(self):
        for num, rel, _, _, _ in MAZE_FILES:
            text = read(rel)
            plan = lua_plan(rel)
            m = re.search(r"local pockets = \{\n(.*?)\n\}", text, re.S)
            self.assertIsNotNone(m, rel)
            coords = [(int(x), int(y))
                      for x, y in re.findall(r"\{\s*(\d+)\s*,\s*(\d+)\s*\}",
                                             m.group(1))]
            self.assertEqual(len(coords), 6, f"MAZE {num} pocket count")
            self.assertEqual(len(set(coords)), 6, f"MAZE {num} distinct pockets")
            for x, y in coords:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        self.assertEqual(
                            plan[y + dy][x + dx], ".",
                            f"MAZE {num} pocket ({x},{y}) not bog-free at ({x+dx},{y+dy})")
            self.assertEqual(
                text.count('id = "anointing oil of healing"'), 2, rel)

    def test_dungeon_wiring_knight_only(self):
        dgn = read("src/dungeon.c")
        self.assertIn('Role_if(PM_KNIGHT) && !strcmp(lvl_name, "x-loca")', dgn)
        self.assertIn("lvl_base = 4;", dgn)
        self.assertIn(
            'Role_if(PM_KNIGHT) && !strcmp(svd.dungeons[dngidx].dname, "The Quest")',
            dgn)
        self.assertIn("svd.dungeons[dngidx].num_dunlevs = 5;", dgn)
        mklev = read("src/mklev.c")
        self.assertIn("if (Role_if(PM_KNIGHT))", mklev)
        self.assertIn('Strcat(fillname, (u.uz.dlevel == 2) ? "a" : "b");', mklev)

    def test_enemy_lists_and_ixoths_brood(self):
        kq = read("src/knightq.c")
        self.assertIn(
            "PM_NEWT, PM_GECKO, PM_IGUANA, PM_BABY_CROCODILE, PM_GIANT_BEETLE",
            kq)
        self.assertIn(
            "PM_LIZARD, PM_BABY_CROCODILE, PM_WATER_MOCCASIN, PM_SNAKE,\n"
            "    PM_BABY_RED_DRAGON",
            kq)
        self.assertIn(
            "PM_CROCODILE, PM_COBRA, PM_PIT_VIPER, PM_BABY_RED_DRAGON",
            kq)
        mk = read("src/makemon.c")
        self.assertIn("if (knight_marsh_maze_here())\n        return knight_marsh_rndmonst();", mk)
        self.assertIn(
            'if (knight_marsh_maze_here() && mndx == PM_BABY_RED_DRAGON)\n'
            '        mtmp = christen_monst(mtmp, "Ixoth\'s brood");',
            mk)
        dn = read("src/do_name.c")
        self.assertIn(
            "mtmp->data == &mons[PM_BABY_RED_DRAGON] && has_mgivenname(mtmp)\n"
            '               && !strcmp(MGIVENNAME(mtmp), "Ixoth\'s brood")',
            dn)

    def test_editlevel_unchanged(self):
        self.assertIn("#define EDITLEVEL 20 ", read("include/patchlevel.h"))


if __name__ == "__main__":
    unittest.main()
