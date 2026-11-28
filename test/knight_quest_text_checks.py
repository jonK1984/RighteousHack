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

    def test_role_and_king_constantine_species(self):
        role_c = read("src/role.c")
        kni_role = role_c.split('{ { "Knight", 0 },', 1)[1].split('{ { "Healer", 0 },', 1)[0]
        self.assertIn('"the Castle of Silene"', kni_role)
        self.assertIn('"the Heart of the Marsh"', kni_role)
        self.assertIn("PM_KING_CONSTANTINE", kni_role)
        self.assertNotIn("Camelot", kni_role)
        self.assertNotIn("Isle of Glass", kni_role)
        self.assertNotIn("PM_KING_ARTHUR", kni_role)

        mh = read("include/monsters.h")
        self.assertIn('MON(NAM("King Constantine"), S_HUMAN,', mh)
        self.assertIn("KING_CONSTANTINE),", mh)
        self.assertGreater(mh.index("KING_CONSTANTINE),"), mh.index("PRINCESS),"))
        # King Arthur monster stays intact
        self.assertIn('MON(NAM("King Arthur"), S_HUMAN,', mh)
        # Knight leader checks use PM_KING_CONSTANTINE, not PM_KING_ARTHUR
        kq = read("src/knightq.c")
        self.assertIn("PM_KING_CONSTANTINE", kq)
        self.assertNotIn("PM_KING_ARTHUR", kq)

    def test_kni_quest_messages_verbatim(self):
        # quest_portal overrides in Kni + qt_pager hook in do.c
        self.assertIn('qt_pager("quest_portal")', read("src/do.c"))
        self.assertIn(
            "You receive a faint message from %l:\n"
            "Thy help is urgently needed at %H! The dragon hath taken my daughter.\n"
            "Look for a ...al portal.\n"
            "You couldn't quite make out that last message.",
            self.kni,
        )
        self.assertIn(
            '"You again sense King Constantine pleading for help."',
            self.kni,
        )
        self.assertIn(
            '"You again sense King Constantine demanding thy attendance."',
            self.kni,
        )
        # firsttime, nexttime, othertime, othertime_married
        self.assertEqual(
            self._entry_text("firsttime"),
            "You arrive in the shadow of the Castle of Silene. Immediately, you notice that something is wrong. The pastures around the castle are withered, and the waters are foul, as if poisoned.\n\n"
            "Exploring further, you see great scorch marks upon the walls of the castle. You know of only one creature that leaves such marks...",
        )
        self.assertIn('"Once again, you stand before the Castle of Silene."', self.kni)
        self.assertIn(
            '"Again, you stand before the Castle of Silene. Say hello to thine old friend King Constantine."',
            self.kni,
        )
        self.assertIn(
            '"Again, you stand before the Castle of Silene. Say hello to thy father-in-law, King Constantine. Best wipe thy boots, lest Isabel see the mud."',
            self.kni,
        )
        self.assertIn(
            '"\\"Well met, %p. How fareth thy journey? Isabel speaketh of thee often, thou knowest.\\""',
            self.kni,
        )
        self.assertIn(
            '"\\"Well met, %p. How fareth thy journey? The Lord go with thee.\\""',
            self.kni,
        )
        self.assertNotIn("How goeth thy search for the Amulet of Yendor", self.kni)
        # locate_first, locate_next
        self.assertEqual(
            self._entry_text("locate_first"),
            "You stand at the edge of the Heart of the Marsh. The bog lies still, and the air is heavy with the stench of the dragon.",
        )
        self.assertIn('"Again, you stand at the edge of the Heart of the Marsh."', self.kni)
        # nemesis_first removed for Kni and guarded in quest.c
        self.assertNotIn("nemesis_first", self.kni)
        qc = read("src/quest.c")
        self.assertIn('if (!Role_if(PM_KNIGHT))\n                qt_pager("nemesis_first");', qc)
        # killed_nemesis verbatim
        self.assertEqual(
            self._entry_text("killed_nemesis"),
            "As Ixoth sinks to the ground, blood gushing from his open mouth, he defiantly curses you and King Constantine:\n\n"
            '    "Thou hast not won yet, knight. I shall return and dog thy steps to the grave!"\n\n'
            "His tail flailing madly, Ixoth tries to crawl towards you, but slumps to the ground and dies in a pool of his own blood.",
        )

    def test_no_expulsion_and_othertime_married_in_quest_c(self):
        qc = read("src/quest.c")
        self.assertIn('othertime_married', qc)
        self.assertIn(
            'qt_pager(flags.female ? "posthanks_female" : "posthanks");',
            qc,
        )
        self.assertIn("else if (Role_if(PM_KNIGHT))", qc)
        # Every expulsion(FALSE) call in chat_with_leader is guarded against Knights
        chat_block = qc.split("chat_with_leader(", 1)[1].split("leader_speaks(", 1)[0]
        self.assertEqual(chat_block.count("expulsion(FALSE);"), 3)
        self.assertEqual(
            chat_block.count("if (!Role_if(PM_KNIGHT))\n                expulsion(FALSE);")
            + chat_block.count("if (!Role_if(PM_KNIGHT))\n                    expulsion(FALSE);"),
            3,
        )

    def test_no_forbidden_arthurian_or_pagan_text_for_knights(self):
        forbidden = ("Camelot", "Arthur", "Merlin", "Isle of Glass", "By the gods")
        role_c = read("src/role.c")
        kni_role = role_c.split('{ { "Knight", 0 },', 1)[1].split('{ { "Healer", 0 },', 1)[0]
        targets = {
            "dat/quest.lua (Kni)": self.kni,
            "src/role.c (Knight)": kni_role,
            "src/quest.c": read("src/quest.c"),
        }
        for p in sorted((ROOT / "dat").glob("Kni-*.lua")):
            if "BAK" in p.name:
                continue
            targets[f"dat/{p.name}"] = p.read_text(encoding="utf-8")
        for label, text in targets.items():
            for word in forbidden:
                self.assertNotIn(word, text, f"Forbidden '{word}' found in {label}")


if __name__ == "__main__":
    unittest.main()
