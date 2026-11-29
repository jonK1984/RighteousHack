#!/usr/bin/env python3
"""#study: menu, essence effects without eating, 28 unique-item texts."""

import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

NOTHING = "You have nothing of interest worth studying."
EAT_NO = "It would not be right to consume this essence."
PROMPT = "What do you want to study?"
ESSENCE_CHOICE = "an essence"
UNIQUE_CHOICE = "a unique item"

# Approved hints, lore, and property lines. Keys are object types or artifacts.
# Grand Grimoire and your soul have lore and no properties.
ENTRIES = {
    "BURNT_OFFERING": (
        "Lay it on Gibeon's altar.",
        "The burnt offering is held by tradition to be a remnant of the "
        "sacrifices required under the Law, when fire upon the altar consumed "
        "what was given to the Lord. Its preparers are unnamed, but the "
        "priests of old set aside such portions already touched by flame, that "
        "they might be laid down again when a vow was to be sealed. Later "
        "accounts speak of one such offering kept for the high place at "
        "Gibeon, where kings once sought the Lord.",
        ["When it lies on the altar in the Cave of Gibeon and a prayer is "
         "offered there, the sacrifice is accepted, a vision follows, and the "
         "offering is consumed."],
    ),
    "ROCK_WITH_KEYHOLE": (
        "A lock for Babylon's key.",
        "The Rock with a keyhole is held to be a fixed lock set in the "
        "courtyard of Babylon's Palace, cut so that the palace key would work "
        "the drawbridge from without. The masons who raised the great house "
        "left no record of their names, but the old surveys of the city mark "
        "this stone as the outdoor fastening of the bridge. In later telling "
        "it is simply the castle's gate-stone, not a thing to be carried or "
        "kicked aside.",
        ["The Key to Babylon's Palace fits this lock and lowers or raises the "
         "drawbridge."],
    ),
    "HIGH_PRIEST_CLOAK": (
        "A disguise for a fortress.",
        "The High Priest of Moloch's cloak is held to have been the vestment "
        "of the chief priest who served in the fortress of Hinnom, where "
        "children were kept for Moloch. Its weavers are unknown. The garrison "
        "of that place was taught to honor the garment as the mark of their "
        "high priest, and to treat whoever wore it as one of their own. Old "
        "reports add that the disguise failed the moment the cloak was laid "
        "aside within the fortress, and that the alarm was then raised.",
        ["When worn on the Hinnom level, the fortress takes the wearer for "
         "the High Priest of Moloch and remains peaceful.",
         "Taking it off on that level sounds the alarm."],
    ),
    "SCR_SCHOLARS_SCROLL": (
        "It names a certain rock.",
        "The scholar's scroll is held to be a note left by a learned man who "
        "studied the name upon which the church was said to be built. Its "
        "author is not recorded, but the writing that survives states that "
        "the rock in question is written PETRA. Copies of the note were kept "
        "and reread, for the letters themselves were the point of the lesson.",
        ["It states that the rock the church was built on is written PETRA."],
    ),
    "GRAND_GRIMOIRE": (
        "An evil book for Peter.",
        "The Grand Grimoire: The Red Dragon is a tome bound in red dragon "
        "hide, held by tradition to record the rites and counsels of the "
        "Great Dragon. Its compilers are unnamed, and the faithful have long "
        "shunned its pages, judging that only one with authority to bind such "
        "evil ought to look upon them. Later accounts say the book was "
        "brought out of hidden libraries so that its contents might be judged "
        "by holy eyes and answered.",
        [],
    ),
    "SMOOTH_STONE_FROM_GIBRALTAR": (
        "It recalls places thou hast trod.",
        "The Smooth Stone from the rock of Gibraltar is held to have been "
        "worked from that great rock until fire and roughness were gone from "
        "it. Who first smoothed it is not recorded, though later writers "
        "credit a heavenly hand. The old accounts say that such a stone will "
        "carry its bearer to places already trodden, once the way is open and "
        "the land itself does not forbid the journey.",
        ["#invoke presents a list of notable places already visited and "
         "carries the bearer to the one chosen. It will not work while the "
         "road to salvation is unfinished, or on a level that forbids "
         "teleport."],
    ),
    "FIERY_PEBBLE_FROM_GIBRALTAR": (
        "It can carry thee farther.",
        "The fiery pebble from the rock of Gibraltar is held to be the same "
        "Gibraltar stone after it had been cast into a fire of coals and "
        "drawn forth glowing, yet without burning the hand. The work is "
        "ascribed in later telling to the apostle Peter, who heated the "
        "pebble so that it might bear a traveler not only home to Capernaum "
        "but also unto the palace of Babylon. Watchmen and messengers are "
        "said to have kept such a coal when they had two roads to tread.",
        ["#invoke offers a choice of two notable places and carries the "
         "bearer to the one chosen. It will not work while the road to "
         "salvation is unfinished, or on a level that forbids teleport.",
         "Michael can take the fire out of it and make it a Smooth Stone from "
         "the rock of Gibraltar."],
    ),
    "PEBBLE_FROM_GIBRALTAR": (
        "It can carry thee home.",
        "The pebble from the rock of Gibraltar is held to have been struck "
        "from that great rock at the mouth of the sea, a token of the firm "
        "ground between the waters. Its first keepers are unknown. Travelers' "
        "accounts say that when the way is open, the stone grows warm and "
        "carries its bearer home to Capernaum.",
        ["#invoke carries the bearer to a notable place. It will not work "
         "while the road to salvation is unfinished, or on a level that "
         "forbids teleport.",
         "Peter can cast it into a fire of coals and make it a fiery pebble "
         "from the rock of Gibraltar.",
         "Michael can smooth it into a Smooth Stone from the rock of "
         "Gibraltar."],
    ),
    "SCR_PETERS_SCROLL": (
        "A hint about a name.",
        "Peter's scroll is held to be a short writing that recalls how the "
        "Master gave Simon a new name. The hand that copied it is not named, "
        "but the text bids the reader remember that name, for by it the "
        "ground would hold. Later teachers kept the note as a lesson on the "
        "rock and the man who bore it.",
        ["It says the Master gave Peter a new name, and to remember that name "
         "so the floor will hold you."],
    ),
    "PETER_NET": (
        "Peter lost this fishing net.",
        "Peter's net is held to be a fishing net of the apostle who once "
        "worked the Sea of Galilee. Its cords are plain cloth, and no wonder "
        "is recorded of the mesh itself. Old church inventories speak of it "
        "as a thing misplaced in a deep working, and of the apostle's wish "
        "that it be restored to his hands.",
        ["Returning it to Peter uses it up and yields the Key to Babylon's "
         "Palace and a pebble from the rock of Gibraltar."],
    ),
    "KEY_TO_SANCTUM": (
        "It opens the Sanctum gates.",
        "The Key to the Sanctum is held by tradition to have been cut for the "
        "hidden gates that close the Sanctum of the Great Dragon. Its smith "
        "is unknown. The old wardens wrote that it was not a key for ordinary "
        "doors, but only for those gates once the way to them had been "
        "revealed.",
        ["When applied to the revealed gates at the vibrating square, it "
         "opens the way into the Sanctum.",
         "It is not used on ordinary doors."],
    ),
    "KEY_TO_GATES": (
        "It opens Gehennom's gates.",
        "The Key to the Gates of Hell is held to be the key that opens the "
        "way from the Valley of the Dead into Gehennom. Who first forged it "
        "is not recorded. Later accounts warn that it governs that descent "
        "alone, and that the gates of the Sanctum are not subject to it.",
        ["It must be carried to enter Gehennom from the Valley of the Dead.",
         "It does not open the Sanctum gates."],
    ),
    "KEY_TO_BABYLON": (
        "It lowers Babylon's bridge.",
        "The Key to Babylon's Palace is held to be the key of the great house "
        "of that city, made to turn the locks of the palace and the outdoor "
        "stone that works the drawbridge. The royal smiths left no name. "
        "Surveyors of the city note that the key is bound to that place, and "
        "is of no use in other lands.",
        ["It only works on the Babylon level.",
         "When applied beside the Rock with a keyhole, it lowers or raises "
         "the drawbridge.",
         "When applied to palace doors, it always unlocks."],
    ),
    "POT_TEARS_OF_CHILDREN": (
        "They steel thee against harm.",
        "The Tears of the Children are held to have been gathered from the "
        "little ones who suffered in the fortress of Hinnom, where they were "
        "kept for Moloch. No craftsman made the vial; the tears themselves "
        "are the treasure. The old accounts say that those who remember that "
        "suffering find the mind sharpened to a single purpose against all "
        "evil, and that for a brief time nothing can do them harm.",
        ["When applied, it spends one of three charges and makes the user "
         "invulnerable for four turns."],
    ),
    "LAMP_OF_GODS_WORD": (
        "Its flame showeth the way.",
        "The Lamp of God's Word is held by tradition to have been trimmed from "
        "the oil of the golden candlestick that stood before the veil in the "
        "tabernacle. Its makers are unknown, but the scribes who kept it "
        "wrote that its flame never failed in the presence of Scripture read "
        "aloud. In later ages it was carried by watchmen sent to search out "
        "hidden places of idolatry, and the old accounts say its light began "
        "to blaze whenever the Sanctum of the Great Dragon lay near.",
        ["When applied, it lights a radius of 4.",
         "While lit, hostile monsters in its light are easier to hit. This "
         "scales with your experience level.",
         "#invoke helps you locate the Sanctum of the Great Dragon."],
    ),
    "PLAYER_SOUL": (
        "This is thine own soul.",
        "What is called your soul is held to be a living spirit laid up as a "
        "pledge in the Sanctum of the Great Dragon. It was not fashioned by "
        "any smith. The old accounts say that without this spirit no one may "
        "leave that sanctuary by the upward way, and that wizards of great "
        "power have long coveted such a prize and stolen it when they could.",
        [],
    ),
    "ART_SHIELD_OF_FAITH": (
        "It steadies thee in peril.",
        "The Shield of Faith is counted among the ancient armaments called "
        "the Armor of God, an old defense raised against the fiery darts of "
        "the wicked. Its first bearer is not named in the surviving lists. "
        "Teachers of the church wrote that faith, held fast as a shield, "
        "steadies the body against sudden seizure and against fire and stone.",
        ["When worn, it grants free action, immunity to stoning, fire "
         "resistance, and a strength bonus equal to its enchantment.",
         "When carried, it grants magic resistance.",
         "#invoke heals half of missing hit points and cures sickness, "
         "sliming, and blindness."],
    ),
    "ART_HELMET_OF_SALVATION": (
        "It guards life and breath.",
        "The Helmet of Salvation is held to be the divine covering of the "
        "Armor of God, a helm made to guard the head and the breath of those "
        "who hoped in the Lord. Its smiths are unknown. Later writers say "
        "that salvation worn upon the brow mends the body without ceasing, "
        "and that a soul recovered from a dark sanctuary could not be carried "
        "out unless this covering was worn.",
        ["When worn, it grants magical breathing, half physical damage, "
         "regeneration, and a dexterity bonus equal to its enchantment.",
         "When carried, it grants disintegration resistance.",
         "#invoke heals half of missing hit points and cures sickness, "
         "sliming, and blindness.",
         "It must be worn, with your soul in open inventory, to leave the "
         "Sanctum by the upward way."],
    ),
    "ART_SWORD_OF_THE_SPIRIT": (
        "It shines against great foes.",
        "The Sword of the Spirit is held to be the doubled-edged blade of the "
        "Armor of God, called in the old teaching the word of God. Who forged "
        "it is not recorded. Chronicles of later wars say it shone against "
        "the great and the cruel, stunned those it struck, and bit twice as "
        "deep in the places of the enemy's pride, at Tyre, in the Sanctum, "
        "and against Lucifer himself.",
        ["When wielded, it reflects attacks, warns of nasty foes, and deals "
         "extra stun damage.",
         "It deals further melee damage that scales with experience level.",
         "It may also stun the target. This is more likely at higher "
         "charisma.",
         "Damage is doubled at Tyre and against Lucifer, and increased in the "
         "Sanctum.",
         "It cannot be whipped."],
    ),
    "ART_BELT_OF_TRUTH": (
        "It finds what is hidden.",
        "The Belt of Truth is counted among the Armor of God, a humble sash "
        "worn close to the body. Its weavers are unnamed. The old teachers "
        "said that truth so worn opens the eyes to what is hidden, clears the "
        "sight, and steadies the mind against sleep, blindness, and false "
        "visions. Some accounts join the belt to Gibeon, where wisdom was "
        "once asked of the Lord.",
        ["When worn, it grants see invisible, better searching, resistance to "
         "sleep, blindness, and hallucination, and an intelligence bonus "
         "equal to its enchantment.",
         "#invoke grants enlightenment."],
    ),
    "ART_PLATE_OF_RIGHTEOUSNESS": (
        "Spells glance from it.",
        "The Breastplate of Righteousness is held to be the gleaming plate of "
        "the Armor of God, made to cover the heart with righteousness as with "
        "armor. Its smith is unknown. Writers of the church taught that such "
        "a breastplate turned aside spells and the draining of life, and that "
        "even when it was only carried, it warded against poison.",
        ["When worn, it grants magic resistance, magic cancellation 3, half "
         "spell damage, and drain resistance.",
         "When carried, it grants poison resistance.",
         "#invoke restores energy."],
    ),
    "ART_SHOES_GOSPEL_OF_PEACE": (
        "Thy feet find sure ground.",
        "The Gospel of Peace is held to be the sandal of the Armor of God, "
        "recalling the old charge that the feet be shod with the preparation "
        "of the gospel of peace. Its makers are unknown. Later accounts say "
        "that those so shod walked upon the water as upon sure ground, and "
        "that fire did not kindle upon them, whether the sandals were worn or "
        "only borne.",
        ["When worn, it grants water walking and a charisma bonus equal to "
         "its enchantment.",
         "When carried or worn, it grants fire resistance.",
         "#invoke tames horses and unicorns in a 5-by-5 area."],
    ),
    "ART_STAFF_OF_SIGNS_AND_WONDERS": (
        "It can part the waters.",
        "The Staff of Signs and Wonders is held to be a rod in the line of "
        "those staves by which signs were worked in Egypt and at the sea. "
        "Its first keeper is not named with certainty, though later writers "
        "liken it to the rod of Moses. The old accounts say it parted water "
        "and dry ground, and that in a day of wrath it could call down fire "
        "and lightning together.",
        ["While this staff or the Golden Censer of Incense is in inventory, "
         "prayer is ready sooner (timeout divided by 3, but never less than "
         "40 turns).",
         "Prayer restores its charges to 6 if they have fallen below 6. It is "
         "placed with 8 charges.",
         "When applied, it costs one charge and toggles a distant visible "
         "square between water and dry ground. Lava and ice become floor. A "
         "failed attempt still costs a charge. If the staff is drained, it "
         "may regain a charge or two.",
         "#invoke deals some fire damage to the user, then a burst of fire "
         "and lightning in a 3-by-3 area, reduced if the target resists, and "
         "briefly paralyzes those caught in it."],
    ),
    "ART_SCARLET_CORD_OF_RAHAB": (
        "It helps thee scale walls.",
        "The Scarlet Cord of Rahab is held to be the line that Rahab of "
        "Jericho bound in her window, by which the spies of Israel went down "
        "the wall and by which her house was known when the city fell. The "
        "cord itself is plain rope. Later tellings say that such a line can "
        "still let a climber pass into a wall or a hidden door, and out "
        "again, and that it may veil the one who carries it from sight.",
        ["When applied, it climbs into an adjacent wall or secret door, or "
         "steps back out. The cord is not used up.",
         "#invoke toggles invisibility."],
    ),
    "ART_GOLDEN_CENSER_OF_INCENSE": (
        "Prayer comes more readily.",
        "The Golden Censer of Incense is held to be a priestly thurible, made "
        "for the offering of incense before the Lord, when prayer was to rise "
        "as smoke. Its smith is unknown. Temple inventories speak of a censer "
        "whose coal gave a standing light, and of a rite in which the words "
        "of a psalm were set upon the ground and the hostile were driven from "
        "the place.",
        ["While this censer or the Staff of Signs and Wonders is in "
         "inventory, prayer is ready sooner (timeout divided by 3, but never "
         "less than 40 turns).",
         "When applied, it lights a permanent radius-5 flame.",
         "#invoke burns the words PSALM 91 on the border of a 5-by-5 area and "
         "teleports hostile monsters away."],
    ),
    "ART_HANDKERCHIEF_OF_THE_APOSTLE_PAUL": (
        "It heals every affliction.",
        "The Handkerchief of the Apostle Paul is held to be a torn cloth from "
        "the work of that apostle, in the days when handkerchiefs and aprons "
        "were carried from his body to the sick. Its first keepers in the "
        "churches are not named. Later accounts add that a remnant of such "
        "cloth was kept as a pledge of healing and of the driving back of "
        "foes.",
        ["When carried, it grants disease resistance.",
         "#invoke fully heals the user, clears many ailments, uncurses all "
         "worn items, and knocks hostile monsters in a 5-by-5 area backward "
         "and briefly paralyzes them."],
    ),
    "ART_BLANKET_OF_THE_HEAVENLY_HOST": (
        "It fits a heavenly steed.",
        "The Riding Blanket of the Heavenly Host is held to be a saddle-cloth "
        "of the host of heaven, made for the fiery steeds that serve the Lord "
        "of hosts. Its weavers are unnamed. Old songs say that a horse or "
        "unicorn covered with it was changed into a steed of heaven, that the "
        "rider was not easily thrown, and that a sword or mace or hammer or "
        "saber in that seat could joust or pound as in a charge.",
        ["#invoke tames horses and unicorns in a 5-by-5 area.",
         "It keeps the rider seated when an attack would throw him, more "
         "often at higher riding skill.",
         "While mounted, a long sword, mace, hammer, or saber can joust or "
         "pound.",
         "When applied to a horse or unicorn, it turns the animal into a "
         "fiery steed of heaven, adds 100 hit points, and saddles it."],
    ),
    "ART_APOSTOLIC_WRITING_KIT": (
        "The ink never fails.",
        "The Apostolic Writing Kit is held to be a writing tablet and ink of "
        "the sort used when the apostles and their scribes set down letters "
        "and gospels for the churches. Its first owner is not recorded. Those "
        "who kept the kit wrote that the ink never failed, that every verse "
        "or book taken from it went forth blessed, and that by its invocation "
        "a blank parchment could be called into being.",
        ["Writing never spends ink, and written verses or books are always "
         "blessed.",
         "#invoke creates a blank parchment."],
    ),
}

NO_PROPS = {"GRAND_GRIMOIRE", "PLAYER_SOUL"}


def src(rel):
    return (ROOT / rel).read_text()


def between(text, start, end):
    return text.split(start, 1)[1].split(end, 1)[0]


def parse_study(text):
    entries = {}
    key = None
    hint = None
    lore = None
    props = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@") and line != "@end":
            key = line[1:]
            hint = lore = None
            props = []
            continue
        if line == "@end":
            entries[key] = (hint, lore, props)
            key = None
            continue
        if line.startswith("hint: "):
            hint = line[len("hint: "):]
        elif line.startswith("lore: "):
            lore = line[len("lore: "):]
        elif line.startswith("prop: "):
            props.append(line[len("prop: "):])
    return entries


class StudyText(unittest.TestCase):
    def test_twenty_eight_entries_match_the_approved_text(self):
        data = src("dat/study.txt")
        self.assertNotIn("\u2014", data)
        self.assertNotIn("\u2013", data)
        parsed = parse_study(data)
        self.assertEqual(list(parsed), list(ENTRIES))
        self.assertEqual(len(parsed), 28)
        for key, (hint, lore, props) in ENTRIES.items():
            self.assertEqual(parsed[key][0], hint, key)
            self.assertEqual(parsed[key][1], lore, key)
            self.assertEqual(parsed[key][2], props, key)
        for key in NO_PROPS:
            self.assertEqual(parsed[key][2], [])
        self.assertNotIn("KEY_TO_HINNOM", data)
        for line in data.splitlines():
            self.assertLess(len(line), 4000, line[:40])

    def test_database_is_installed_on_unix_and_windows(self):
        top = src("sys/unix/Makefile.top")
        self.assertIn(
            "bogusmon data engrave epitaph oracles options quest.lua rumors "
            "study.txt",
            top)
        nmake = src("sys/windows/Makefile.nmake")
        self.assertIn("@echo study.txt >>dlb.lst", nmake)
        self.assertIn("copy $(DAT)study.txt $(GAMEDIR)", nmake)
        self.assertIn("$(DAT)study.txt", nmake)


class StudyCommand(unittest.TestCase):
    def test_command_registration_and_messages(self):
        cmd = src("src/cmd.c")
        listing = between(cmd, '"stats"', '"suspend"')
        self.assertIn('"study"', listing)
        self.assertIn("dostudy", listing)
        do = src("src/do.c")
        self.assertIn(NOTHING, do)
        self.assertIn(PROMPT, do)
        self.assertIn(ESSENCE_CHOICE, do)
        self.assertIn(UNIQUE_CHOICE, do)
        self.assertNotIn("\u2014", NOTHING + EAT_NO + PROMPT)
        empty = between(do, "dostudy(", "study_essence(")
        self.assertLess(empty.index(NOTHING), empty.index("return ECMD_OK"))
        shown = between(do, "study_unique(struct obj *obj)",
                        "study_pick_kind(int ness")
        self.assertIn("not_fully_identified(obj)", shown)
        self.assertLess(shown.index("not_fully_identified(obj)"),
                        shown.index('pline("%s", hint)'))
        self.assertIn("rh_text_window(text)", do)
        self.assertIn('"\\n\\nLore:\\n"', do)
        self.assertIn('"\\n\\nProperties:\\n"', do)
        self.assertIn("doname(obj)",
                      between(do, "study_show(struct obj *obj",
                              "study_unique(struct obj *obj)"))
        self.assertIn("return ECMD_TIME", shown)
        keys = between(do, "study_keys[]", "study_key_for(")
        for key in ENTRIES:
            self.assertIn('"%s"' % key, keys)

    def test_eat_refusal_and_essence_effects(self):
        eat = src("src/eat.c")
        doeat = between(eat, "\nint\ndoeat(", "\nint\n")
        self.assertIn(EAT_NO, doeat)
        after = doeat.split(EAT_NO, 1)[1][:80]
        self.assertIn("return ECMD_OK", after)
        self.assertNotIn("useup(", after)
        body = between(eat, "study_essence(", "\n/* the #eat command */")
        self.assertIn("eatcorpse(otmp)", body)
        self.assertIn("cprefx(", body)
        self.assertIn("cpostfx(", body)
        self.assertIn("useup(", body)
        self.assertIn("nmod = 0", body)
        self.assertNotIn("lesshungry", body)
        self.assertNotIn("start_eating", body)
        taste = between(eat, "is_demon(&mons[mnum]))", "apply_raw_meat_poison")
        self.assertIn("else if (!studying_essence)", taste)
        objnam = src("src/objnam.c")
        essence = between(objnam, "is_essence(", "meat_noun(")
        self.assertIn("leaves_essence(", essence)
        self.assertIn("CORPSE", essence)


class StudySaves(unittest.TestCase):
    def test_editlevel_unchanged(self):
        self.assertIn("#define EDITLEVEL 20", src("include/patchlevel.h"))


if __name__ == "__main__":
    unittest.main()
