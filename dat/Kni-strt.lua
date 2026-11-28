-- NetHack Knight Kni-strt.lua
-- RighteousHack: King Constantine's castle in Silene.
--
-- The plan below is the approved spec map, character for character.
-- It is turned into terrain by the table that follows it; the people,
-- the stable, the shops and the treasury come in later steps.

des.level_init({ style = "solidfill", fg = " " });
des.level_flags("mazelevel", "noteleport", "hardfloor", "noflip")

local plan = [[
T...................}}......................................................
.-----------------..}}.........T...}-----}}}}}}}}}}}}}}}}}}}}}}}}}}}}}-----}
.|...|...|...|...|...}}............}|...|}}}}}}}}}}}}}}}}}}}}}}}}}}}}}|...|}
.|...|...|...|...|...}}............}|...|-----------------------------|...|}
.--+---+---+---+--....}}...........}|...S.....|........|........|....||...|}
.|...............|....}}.........T.}-----.....|........|........|....|-S---}
.|.......@.......+....}}...........}}}|.......|...\....+...._...|.*..|..|}}}
.|.............##E...==............}}}|.......|........|........|.E..|..|}}}
.-----------------...}}............}}}|.......|........|........|.G..|..|}}}
....................}}.............}G}|.......-----+-------+-------+--..|}}}
..T................}}...------.......E+............G.......G.......G....|}}}
..................T}}...|....|.....}G}|.................................|}}}
....------------..}}....|.^..|.....}}}|.........G.......................|}}}
....|..........|..}}....|....|.T...}}}|.................{....---------..|}}}
....|..........+E.}}....|....|.....}}}|...............G......|....E..|..|}}}
....|..........|...}}...--+---.....}-----....................+...!...|-S---}
....|..........|...}}......E.......}|...S....................|.......||...|}
....------------....}}.............}|...|-----------------------------|...|}
.....................}}...T........}|...|}}}}}}}}}}}}}}}}}}}}}}}}}}}}}|...|}
.T.......T...........}}............}-----}}}}}}}}}}}}}}}}}}}}}}}}}}}}}--.--}
T.................T...}}......T.........................................C>..
]]

-- The western } is the pasture brook (pool); the eastern } is the moat.
local BROOK_EDGE = 30
-- The throne and the fountain are placed after the rooms are filled in.
local keep = { ["-"] = true, ["|"] = true, ["+"] = true, ["S"] = true,
               ["T"] = true, ["."] = true }

local rows = {}
for line in plan:gmatch("[^\n]+") do
   local out = {}
   for x = 1, #line do
      local c = line:sub(x, x)
      if c == "}" then
         c = (x - 1 < BROOK_EDGE) and "P" or "}"
      elseif not keep[c] then
         c = "."
      end
      out[x] = c
   end
   rows[#rows + 1] = table.concat(out)
end

des.map({ halign = "center", valign = "center", map = table.concat(rows, "\n") })

des.region(selection.area(00,00,75,20), "lit")
des.non_diggable(selection.area(00,00,75,20))

-- Engravings at the E spots of the plan
des.engraving({ x = 37, y = 10, type = "engrave", degrade = false,
                text = "The Castle of King Constantine of Silene" })
des.engraving({ x = 17, y = 07, type = "engrave", degrade = false,
                text = "The King's Stable. Horses for the Lord's knights." })
des.engraving({ x = 16, y = 14, type = "engrave", degrade = false,
                text = "The Armoury of Silene. Saddles, lances, and the furniture of war." })
des.engraving({ x = 66, y = 14, type = "engrave", degrade = false,
                text = "The Apothecary. Anointing oils for the healing of wounds." })
des.engraving({ x = 66, y = 07, type = "engrave", degrade = false,
                text = "The King's Treasury. Sealed until the dragon be slain." })
des.engraving({ x = 27, y = 16, type = "engrave", degrade = false,
                text = "The Wayfarer's House" })

-- The stable engraving and the Captain's notch are open gaps in a wall;
-- they must be doorways before the rooms below are filled in.
des.door("nodoor", 17, 07)
des.door("nodoor", 72, 19)

-- Every building and every part of the castle is a room, so that only the
-- outer pastures are open ground (see knight_pasture_spot()).
local rooms = {
   { 09,06 },                                  -- stable
   { 03,02 }, { 07,02 }, { 11,02 }, { 15,02 }, -- the four stalls
   { 27,13 },                                  -- the Wayfarer's House
   { 38,02 }, { 72,02 }, { 38,18 }, { 72,18 }, -- the four spires
   { 50,12 },                                  -- courtyard
   { 50,07 },                                  -- throne room
   { 58,07 },                                  -- chapel
   { 66,05 },                                  -- treasury
}
for _, r in ipairs(rooms) do
   des.region({ region = { r[1], r[2], r[1], r[2] }, type = "ordinary",
                lit = 1, irregular = true, joined = false })
end

-- Shops: The Armoury of Silene (SW) and the King's Apothecary (SE keep).
des.region({ region = { 05,13, 14,16 }, type = "shop", lit = 1,
             filled = 1, joined = false })
des.region({ region = { 62,14, 68,16 }, type = "potion shop", lit = 1,
             filled = 1, joined = false })

-- Doors
des.door("locked", 03, 04)                     -- stall gate
des.door("locked", 07, 04)                     -- stall gate
des.door("locked", 11, 04)                     -- stall gate
des.door("locked", 15, 04)                     -- stall gate
des.door("closed", 17, 06)                     -- stable
des.door("closed", 38, 10)                     -- castle gate
des.door("closed", 55, 06)                     -- throne room to chapel
des.door("closed", 51, 09)                     -- throne room
des.door("closed", 59, 09)                     -- chapel
des.door("locked", 67, 09)                     -- treasury
des.door("closed", 15, 14)                     -- the Armoury of Silene
des.door("closed", 26, 15)                     -- the Wayfarer's House
des.door("closed", 61, 15)                     -- apothecary

-- Features
des.feature("throne", 50, 06)
des.feature("fountain", 56, 13)
des.altar({ x = 60, y = 06, align = "law", type = "altar" })
des.levregion({ region = { 26,12,26,12 }, type = "branch" })
des.stair("down", 73, 20)

-- Stablemaster and the four stall steeds (tamed on level setup)
des.monster({ id = "human", name = "stablemaster", x = 09, y = 06,
              peaceful = 1, waiting = 1 })
des.monster({ id = "pony", x = 03, y = 02, peaceful = 1 })
des.monster({ id = "horse", x = 07, y = 02, peaceful = 1 })
des.monster({ id = "horse", x = 11, y = 02, peaceful = 1 })
des.monster({ id = "warhorse", x = 15, y = 02, peaceful = 1 })

-- Castle guards (2 gate, 2 courtyard, 3 keep doors, 1 treasury) and Captain
des.monster({ id = "watchman", x = 36, y = 09, peaceful = 1, waiting = 1 })
des.monster({ id = "watchman", x = 36, y = 11, peaceful = 1, waiting = 1 })
des.monster({ id = "watchman", x = 48, y = 12, peaceful = 1, waiting = 1 })
des.monster({ id = "watchman", x = 54, y = 14, peaceful = 1, waiting = 1 })
des.monster({ id = "watchman", x = 51, y = 10, peaceful = 1, waiting = 1 })
des.monster({ id = "watchman", x = 59, y = 10, peaceful = 1, waiting = 1 })
des.monster({ id = "watchman", x = 67, y = 10, peaceful = 1, waiting = 1 })
des.monster({ id = "watchman", x = 66, y = 08, peaceful = 1, waiting = 1 })
des.monster({ id = "watch captain", name = "Captain of the Guards",
              x = 72, y = 20, peaceful = 1, waiting = 1 })
des.monster({ id = "King Arthur", name = "King Constantine",
              x = 50, y = 06, peaceful = 1, waiting = 1 })
des.object({ id = "Lamp of God's Word", x = 66, y = 06,
             buc = "blessed", spe = 1 })
