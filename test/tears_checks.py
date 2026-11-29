#!/usr/bin/env python3
"""Tears of the Children: three charges, no quaff, four-turn ward."""

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def src(rel):
    return (ROOT / rel).read_text()


APPLY = (
    "You remember the suffering of the children of Hinnom, and their tears "
    "become your own. Your mind is sharpened to a single purpose: the utter "
    "destruction of all evil. Nothing can harm you for four turns."
)
DROPPED_VERSE = (
    '\\"And God shall wipe away all tears from their eyes\\" '
    "(Revelation 21:4 KJV)"
)
FADE = "The holy resolve fades, and you feel mortal once more."
LAST = "The last of the tears is spent, and the vial is gone."
QUAFF = "It would not be right to drink these."
OLD_QUAFF = "These tears are not yours to drink."

POTION = src("src/potion.c")
APPLY_C = src("src/apply.c")
TIMEOUT = src("src/timeout.c")
HACK = src("src/hack.c")
YOU = src("include/youprop.h")
READ = src("src/read.c")


def between(text, start, end):
    return text.split(start, 1)[1].split(end, 1)[0]


class TearsText(unittest.TestCase):
    def test_approved_lines_and_no_old_quaff(self):
        use = between(APPLY_C, "use_tears(", "doapply(")
        self.assertLess(use.index(APPLY), use.index(LAST))
        self.assertNotIn(DROPPED_VERSE, use)
        self.assertNotIn(DROPPED_VERSE, APPLY_C)
        self.assertIn(FADE, TIMEOUT)
        drink = between(POTION, "dodrink(", "peffects(")
        self.assertIn(QUAFF, drink)
        tree = "\n".join(src(p) for p in (
            "src/potion.c", "src/apply.c", "src/timeout.c"))
        self.assertNotIn(OLD_QUAFF, tree)
        self.assertNotIn("\u2014", APPLY + FADE + LAST + QUAFF)

    def test_quaff_returns_before_the_elixir_is_used(self):
        drink = between(POTION, "dodrink(", "peffects(")
        guard = drink.split(QUAFF, 1)[0]
        self.assertIn("POT_TEARS_OF_CHILDREN", guard)
        after = drink.split(QUAFF, 1)[1][:80]
        self.assertIn("return ECMD_OK", after)
        self.assertNotIn("useup(", after)

    def test_eat_uses_the_stock_refusal(self):
        eat = src("src/eat.c")
        edible = between(eat, "is_edible(", "init_uhunger(")
        self.assertLess(edible.index("POT_TEARS_OF_CHILDREN"),
                        edible.index("PM_FIRE_ELEMENTAL"))
        self.assertIn("return FALSE",
                      edible.split("POT_TEARS_OF_CHILDREN", 1)[1][:120])
        self.assertIn('You("cannot eat that!");', eat)
        effects = between(POTION, "\npeffects(", "\nhealup(")
        self.assertNotIn("POT_TEARS_OF_CHILDREN", effects)
        self.assertNotIn("pluslvl", effects)


class TearsCharges(unittest.TestCase):
    def test_three_charges_and_known_display(self):
        give = between(src("src/hinnom.c"), "give_tears(", "say_clue(")
        self.assertIn("otmp->spe = 3", give)
        made = between(src("src/mkobj.c"), "case POTION_CLASS:", "case SPBOOK_CLASS:")
        self.assertIn("POT_TEARS_OF_CHILDREN", made)
        self.assertIn("otmp->spe = 3", made)
        self.assertIn("otmp->known = 1", made)
        name = src("src/objnam.c")
        self.assertIn('ConcatF1(bp, 0, " (%d/3)", (int) obj->spe);', name)
        self.assertLess(name.index("case POTION_CLASS:"),
                        name.index('ConcatF1(bp, 0, " (%d/3)"'))
        rest = between(src("src/restore.c"), "restobj(", "otmp->lua_ref_cnt")
        self.assertIn("otmp->spe <= 0", rest)
        self.assertIn("otmp->spe = 3", rest)

    def test_recharge_is_the_ordinary_loss(self):
        recharge = between(READ, "recharge(", "forget(")
        self.assertNotIn("POT_TEARS_OF_CHILDREN", recharge)
        self.assertIn('You("have a feeling of loss.");', recharge)

    def test_apply_spends_one_and_the_last_charge_destroys_the_vial(self):
        use = between(APPLY_C, "use_tears(", "doapply(")
        self.assertIn("obj->spe <= 1", use)
        self.assertIn("set_itimeout(&Invulnerable, 4L)", use)
        self.assertIn("obj->spe--", use)
        self.assertIn("useup(obj)", use)
        self.assertIn("*objp = (struct obj *) 0", use)
        body = APPLY_C.split("case POT_TEARS_OF_CHILDREN:", 1)[1][:200]
        self.assertIn("use_tears(&obj)", body)


class TearsWard(unittest.TestCase):
    def test_the_ward_is_the_existing_timeout(self):
        self.assertIn("tears_ward() ((Invulnerable & TIMEOUT) != 0)", YOU)
        fade = between(TIMEOUT, "case INVULNERABLE:", "case STONED:")
        self.assertIn(FADE, fade)
        for kind in ("STONED", "SLIMED", "SICK", "STRANGLED"):
            arm = TIMEOUT.split("case %s:" % kind, 1)[1][:400]
            self.assertIn("tears_ward()", arm)

    def test_damage_and_status_hooks(self):
        self.assertIn("tears_ward()", between(HACK, "losehp(", "done("))
        self.assertIn("tears_ward()", between(HACK, "void\nnomul(", "void\nunmul("))
        self.assertIn("action_nomul(", HACK)
        self.assertIn("tears_ward()", between(src("src/mhitu.c"),
                                              "mdamageu(", "u.uhp -= "))
        self.assertIn("tears_affliction_slot", POTION)
        gate = between(POTION, "set_itimeout(", "incr_itimeout(")
        self.assertIn("tears_ward()", gate)
        for fn in ("make_confused", "make_stunned", "make_sick",
                   "make_slimed", "make_stoned", "make_vomiting",
                   "make_blinded", "make_deaf", "make_hallucinated",
                   "make_glib"):
            body = POTION.split(fn, 1)[1][:500]
            self.assertIn("tears_ward()", body)
        self.assertIn("tears_ward()", between(src("src/attrib.c"),
                                              "adjattrib(", "losestr("))
        self.assertIn("tears_ward()", between(src("src/attrib.c"),
                                              "losestr(", "poisoned("))
        self.assertIn("tears_ward()", between(src("src/attrib.c"),
                                              "poisoned(", "exercise("))
        self.assertIn("tears_ward()", between(src("src/exper.c"),
                                              "losexp(", "newexplevel("))
        sleep = src("src/timeout.c").split("fall_asleep(int", 1)[1][:400]
        self.assertIn("tears_ward()", sleep)
        done = between(src("src/end.c"), "done(", "in_wilderness()")
        self.assertIn("tears_ward()", done)
        self.assertLess(done.index("heaven_spare_hero();"),
                        done.index("tears_ward()"))
        self.assertIn("tears_ward()", src("src/were.c").split("set_ulycn(int", 1)[1][:200])
        self.assertIn("tears_ward()", src("src/polyself.c").split(
            "polyself(", 1)[1][:900])


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
