#!/usr/bin/env python3
"""Knight quest step 4: The Armoury of Silene and the King's apothecary."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


LEVEL = read("dat/Kni-strt.lua")
SRC = read("src/knightq.c")
SHK = read("src/shk.c")
SHKNAM = read("src/shknam.c")
SPEC = read("doc/knight-quest-spec.md")


class KnightShopRegionsTests(unittest.TestCase):
    def test_both_shops_declared_in_level(self):
        self.assertIn(
            'des.region({ region = { 05,13, 14,16 }, type = "shop", lit = 1,\n'
            '             filled = 1, joined = false })', LEVEL)
        self.assertIn(
            'des.region({ region = { 62,14, 68,16 }, type = "potion shop", lit = 1,\n'
            '             filled = 1, joined = false })', LEVEL)

    def test_stock_room_hook(self):
        self.assertIn("if (knight_stock_shop(sroom)) {", SHKNAM)


class ArmouryStockAndPricingTests(unittest.TestCase):
    def test_armoury_stock_list(self):
        m = re.search(r"armoury_stock\[\]\s*=\s*\{(.*?)\};", SRC, re.S)
        self.assertIsNotNone(m)
        items = re.findall(r"[A-Z0-9_]+", m.group(1))
        expected = [
            "SADDLE", "LANCE", "LONG_SWORD", "PLATE_MAIL", "RING_MAIL",
            "HELMET", "LARGE_SHIELD", "GAUNTLETS_OF_DEXTERITY",
            "GAUNTLETS_OF_POWER", "GAUNTLETS_OF_FUMBLING", "HIGH_BOOTS",
            "CARROT", "APPLE",
        ]
        self.assertEqual(items, expected)

    def test_guaranteed_minimum_items(self):
        self.assertIn("case 0:\n                case 1:\n"
                      "                    otmp = mksobj_at(CARROT,", SRC)
        self.assertIn("case 2:\n                case 3:\n"
                      "                    otmp = mksobj_at(APPLE,", SRC)
        self.assertEqual(SRC.count("otmp->quan = 10L;"), 2)
        self.assertIn("otmp = mksobj_at(LANCE, sx, sy, FALSE, FALSE);", SRC)
        self.assertIn("bless(otmp);\n                        otmp->spe = 2;",
                      SRC)
        self.assertIn("mksobj_at(SADDLE, sx, sy, FALSE, FALSE);", SRC)

    def test_double_pricing_in_armoury(self):
        self.assertIn("if (knight_armoury_shk(shkp))\n        tmp *= 2L;",
                      SHK)
        self.assertNotIn("knight_apothecary_shk(shkp))\n        tmp *= 2L;",
                         SHK)


class ApothecaryStockAndGreetingTests(unittest.TestCase):
    GREETING = (
        "Welcome to the King's apothecary. "
        "Here be anointing oils for the healing of wounds."
    )

    def test_apothecary_stocks_anointing_oils_of_healing(self):
        self.assertEqual(SRC.count("mksobj_at(ANO_HEALING,"), 2)

    def test_greetings(self):
        self.assertIn('"%s"' % self.GREETING, SPEC)
        self.assertIn('verbalize("%s");' % self.GREETING, SHK)
        self.assertNotIn("\u2014", self.GREETING)
        self.assertIn('verbalize("Welcome to The Armoury of Silene!");', SHK)

    def test_editlevel_unchanged(self):
        self.assertRegex(read("include/patchlevel.h"),
                         r"#define EDITLEVEL\s+20\b")


if __name__ == "__main__":
    unittest.main()
