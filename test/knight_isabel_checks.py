#!/usr/bin/env python3
"""Knight quest step 8: princess species, Isabel unkillable follower, King Constantine return/completion, sealed treasury, Lamp of God's Word, marriage Easter egg."""

import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class KnightIsabelTests(unittest.TestCase):
    def test_princess_monster_species_defined_at_end(self):
        mh = read("include/monsters.h")
        self.assertIn('MON(NAM("princess"), S_HUMAN,', mh)
        self.assertIn("M2_FEMALE", mh.split('MON(NAM("princess")', 1)[1][:400])
        self.assertIn("PRINCESS),", mh)
        # Added after SHEPHERD so no existing monster indices shift.
        self.assertGreater(mh.index("PRINCESS),"), mh.index("SHEPHERD),"))

    def test_isabel_never_uses_prisoner(self):
        self.assertNotIn('"prisoner"', read("dat/Kni-goal.lua"))
        self.assertNotIn("PM_PRISONER", read("src/knightq.c"))
        self.assertNotIn("PM_PRISONER", read("src/do_name.c"))
        self.assertIn("PM_PRINCESS", read("src/knightq.c"))
        self.assertIn("PM_PRINCESS", read("src/do_name.c"))

    def test_king_and_lamp_placed_on_home_level(self):
        strt = read("dat/Kni-strt.lua")
        self.assertIn('id = "King Constantine"', strt)
        self.assertNotIn("King Arthur", strt)
        self.assertIn("x = 50, y = 06, peaceful = 1, waiting = 1", strt)
        self.assertIn('id = "Lamp of God\'s Word", x = 66, y = 06', strt)

    def test_isabel_unkillable_hooks(self):
        for rel in (
            "src/mon.c",
            "src/uhitm.c",
            "src/zap.c",
            "src/mhitm.c",
            "src/explode.c",
            "src/trap.c",
            "src/mthrowu.c",
            "src/monmove.c",
        ):
            self.assertIn("knight_isabel_unhurt", read(rel), f"missing in {rel}")
        mc = read("src/mon.c")
        self.assertIn("knight_is_isabel(mtmp)", mc)
        self.assertIn("knight_is_king(mtmp)", mc)

    def test_treasury_sealed_until_quest_complete(self):
        kq = read("src/knightq.c")
        self.assertIn("knight_treasury_sealed", kq)
        self.assertIn("!u.uevent.qcompleted", kq)
        self.assertIn("knight_open_treasury()", kq)
        self.assertIn("knight_treasury_sealed(x, y)", read("src/zap.c"))

    def test_verbatim_lines_match_spec(self):
        kq = read("src/knightq.c")
        expected = [
            "Thou hast slain the beast! Blessed be the Lord who sent thee. Wilt thou bring me home to my father?",
            "Isabel is yet in the dragon's keeping. Delay not, %s; the Lord go with thee.",
            "Where is my daughter, %s? I see her not. Bring her home to me.",
            "My daughter is restored to me! The Lord hath heard my prayer and sent thee, %s. In my prayers I have sensed a great destiny for thee. Go into the treasury and take the great Lamp of God's Word; let it guide thee in the way thou must go.",
            r'\"I loveth thee, %s. Wilt thou marry me?\"',
            "Then I am thine, and thou art mine! Let us tell my father.",
            "My husband, %s! Come home safely to me.",
            "Thou always trackest mud into the castle, %s.",
            "Thou never writest, %s. Not one letter!",
            "Father asketh when we shall give him grandchildren.",
            "I love thee, %s.",
            "Welcome, my son, husband of my daughter. Silene is ever thy home.",
            "Thou art as a sister to me, %s. God keep thee.",
        ]
        for line in expected:
            self.assertIn(line, kq, f"Missing verbatim line: {line}")
        self.assertIn("EDOG(mtmp)->apport = 0;", kq)

    def test_blanket_pickup_text(self):
        kni = read("dat/quest.lua").split("Kni = {", 1)[1].split("\n   },", 1)[0]
        gotit = kni.split("gotit = {", 1)[1].split("guardtalk_after", 1)[0]
        self.assertIn(
            "As you lift the Riding Blanket of the Heavenly Host, you feel a deep peace settle upon you, and a strength not thine own. The blanket shimmereth softly, as if woven by the hands of angels.",
            gotit)
        self.assertIn(
            "Thou hast what thou camest for. Now go and bring Isabel home to her father.",
            gotit)
        self.assertNotIn("protective fields", gotit)

    def test_isabel_apport_zero_is_not_passed_to_rn2(self):
        dog = read("src/dogmove.c")
        self.assertIn("droppables(mtmp) && edog->apport > 0", dog)
        self.assertIn("!obj->cursed && edog->apport > 0", dog)
        self.assertIn("dog_has_minvent && edog->apport > 0", dog)
        self.assertEqual(dog.count("rn2(edog->apport)"), 3)

    def test_married_attack_refusal_no_turn(self):
        uh = read("src/uhitm.c")
        idx = uh.index("attack_checks(")
        snippet = uh[idx : idx + 450]
        self.assertIn("knight_is_isabel(mtmp) && u.uevent.knight_married", snippet)
        self.assertIn("Thou couldst never harm the woman thou lovest.", snippet)
        self.assertIn("svc.context.move = 0;", snippet)
        self.assertIn("return TRUE;", snippet)

    def test_editlevel_and_marriage_bit(self):
        self.assertIn("#define EDITLEVEL 20 ", read("include/patchlevel.h"))
        self.assertIn("Bitfield(knight_married, 1);", read("include/you.h"))
        you = read("include/you.h")
        self.assertIn("Bitfield(knight_isabel_forgive, 2);", you)
        self.assertIn("Bitfield(knight_isabel_was_follow, 1);", you)
        self.assertIn("Bitfield(knight_isabel_struck, 1);", you)

    def test_angry_chat_forgives_and_a_blow_restarts_it(self):
        kq = read("src/knightq.c")
        for line in (
            "Hmph! Leave me be, %s. Thou hast struck me!",
            "Thou wast confused, %s? ... I suppose the dragon's den would addle anyone.",
            "Oh, very well. I forgive thee, %s. But mind thy sword arm!",
        ):
            self.assertIn(line, kq)
        self.assertIn("u.uevent.knight_isabel_forgive = 0;", kq)
        self.assertIn("knight_isabel_hero_struck(mtmp);", kq)
        self.assertIn("if (u.uevent.knight_isabel_was_follow)", kq)
        self.assertIn("knight_isabel_follow(mtmp);", kq)
        home = kq.split("knight_home_chat(", 1)[1].split("knight_treasury_sealed", 1)[0]
        self.assertLess(home.index("knight_is_isabel(mtmp)"),
                        home.index("!mtmp->mpeaceful"))

    def test_following_lines_join_the_exploration_pool(self):
        kq = read("src/knightq.c")
        self.assertIn(
            "Thou art braver than any knight in my father's court, %s.", kq)
        self.assertIn(
            "Stay close, %s. I feel safer when thou art near.", kq)
        sounds = read("src/sounds.c")
        self.assertIn('pline_msg = "discusses dungeon exploration.";', sounds)
        self.assertIn("knight_isabel_follow_chat(mtmp)", sounds)


if __name__ == "__main__":
    unittest.main()
