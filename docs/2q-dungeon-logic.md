# 2Q dungeon logic (planning; the "2Q" dungeon type built in 0.165 - z1rpg.secondq)

A dungeon option for random shapes and mixed chaos: 1Q logic (as now) or 2Q logic. With 2Q logic the levels use
2nd quest's numbers below. After the build, the level labels swap 2-3, 4-5 and 7-8 as 2Q does. The counts below are by the game's own
level number; the swap is what the player reads - LEVEL-N on the map, the HUD and the entrance, and every number
shown: the hints, the spoiler, the Lost Hills man, the recorder, the tracker, and the numbered maps' and
compasses' numbers (a map labeled 3 is LEVEL-3's).

## Order and the "2Q" dungeon type

Old men are picked first, then the shapes are made. First build: a new dungeon type "2Q" - vanilla 2nd quest's
dungeons rebuilt exactly, but Levels 1 and 2 moved into their own grid (grid 1, free under 2Q - z1rpg.levels has
four grids: 1/2 the 1Q blocks, 3/4 the 2Q blocks) at the same squares, so their new item cellars fit without
removing anything. Levels 3-6 stay in grid 3, 7-9 in grid 4.

## Major items per level (16, as 1Q logic)

| Level | Floor | Stairs | Total |
|---|---|---|---|
| 1 | 1 | 1 (new) | 2 |
| 2 | 1 | 1 (new) | 2 |
| 3 | - | 1 | 1 |
| 4 | - | 1 | 1 |
| 5 | - | 2 | 2 |
| 6 | 1 (new) | 1 | 2 |
| 7 | - | 2 | 2 |
| 8 | 1 (new) | 1 | 2 |
| 9 | - | 2 | 2 |

## Placements chosen (the "2Q" type)

- Level 1, room $57 (five pairs of blocks, the compass): the compass a standing item (there at load, the Stalfos
  walk around it); the room gets push-block stairs (the middle row's west block, column 5) down to Level 1's new
  item cellar - the pineapple (before the item shuffle).
- Level 1, room $38 (the desert room north of the map room, a single Dodongo, no item): Level 1's old man room (its
  one slot: a stat old man or a mugger). Its north is solid; its ways in are the south (a shutter) and the west (a
  locked door).
- Level 2, room $65 (the grid room north of the entrance, red Goriyas, no item): Level 2's old man room. A stat
  old man: its doors as vanilla - north open, east locked. A mugger: a north shutter, opening
  once a sacrifice is made, and the east key door kept (as vanilla 2Q's mugger and guardian rooms, which have doors on the north).
  South (the entrance) stays open; west solid.
- Level 2, room $55 (the zigzag room north of that, Ropes): push-block stairs (the middle row's west block,
  column 3) down to Level 2's new item cellar - the blue stick (before the item shuffle); its bombs a standing
  item (were a drop).
- Level 3, room $29 (two fireballs south of Manhandla's $19, blue Keese, no item): Level 3's old man room. South
  open; east the bomb wall; west solid; north open for a stat old man, a shutter (opening once a sacrifice is
  made) for a mugger. (Vanilla: north a shutter opening when the Keese die.)
- Level 4, room $50 (the pointless moat, third up the far left column, no item): Level 4's old man room. East and
  west solid; north and south both open for a stat old man, both shutters (opening once a sacrifice is made) for a
  mugger. (Vanilla: north open, south a shutter.)
- Level 7, room $0E (the maze east of Digdogger's $0D, blue Goriyas, no item): Level 7's old man room. North and
  south solid; east and west both open for a stat old man, both shutters (opening once a sacrifice is made) for a
  mugger. (Vanilla: both shutters, opening when the Goriyas die.)
- Old man slots, all set: L1 $38, L2 $65, L3 $29, L4 $50 (new); L5 $0C, $0D; L6 $42; L7 $0E (new); L8 $3B, $4C.
- Level 6, room $23 (the double moat south-west of the lava moat $14, Vires, no item): Level 6's new floor item -
  the necklace (before the item shuffle), dropping when the room is cleared.
- Level 8, room $3E (two fireballs, blue Gohma, no item; its shutters open when Gohma dies): Level 8's new floor
  item - the broom (before the item shuffle), dropping when Gohma dies.

## The other new items (with major items unshuffled)

- The red bomb upgrade: the prize of the trade that wants the broom.
- The hibiscus: shop A's pool slot.
- The lens: in place of the book - its cellar in internal Level 5 (labeled LEVEL-4 after the swap).
- The book: the rare shop (shop D, the blue ring shop's pool slot - the blue ring's; the bait stays).
- The blue ring: the necklace trade's prize (H7; was the pineapple).
- The Fire Rod: the lens trade's prize (G9; was the broom).
- The wooden arrows (out of shop A): Level 1's floor item in place of the boomerang (vanilla 2Q's Goriya room).
- The boomerang: the wood sword cave (as 1Q logic has it).

## Transports (2Q vanilla: 23, one-way counted where an end has no stairs)

L1 1, L2 1, L3 1, L4 2, L5 1, L6 2, L7 7 (2 one-way), L8 5 (1 one-way), L9 3.
Level 9: 1 two-way + 2 one-way. One of 9's transports always comes up on the east side of a vertical chute room;
a room (or rooms) always lies east of it (the door between: any type - doors later); no guarantee of a way back
(Up + A on controller 2 always works).

## People

- Bomb upgrade men stay where 2Q has them: Levels 5 and 7 (not in the slots below).
- Level 9: the guardian, and one hint man (rolls 1-3: Ganon's part, Zelda's part, the silver arrows) - unless a
  mugger takes his place.
- Levels 1-8: 10 slots for stat old men or muggers: L1-4 one each, L5 two, L6 one, L7 one, L8 two.
- Each seed: roll 0-3 muggers; each rolls a level 1-9 (5 and 8 hold two, the rest one; a full level rolls again).
  A mugger in 9 replaces the hint man. Every slot left in 1-8 gets a stat old man (7-10 of them).
- Mugger: says "A SACRIFICE IS REQUIRED TO PASS!" and offers three random stat losses (of HP, MP, STR, INT, DEF;
  each amount shown under its stat the way a shop shows a price, with a minus sign: -15; the stat men's ranges: HP 12-18, MP 5-7, STR/INT/DEF 3-5); take one to pass (his shutters open).
  No stat below 1; a lower max HP / MP lowers HP / MP above it. (Check: a mugger in Level 9 - its people's table
  covers only $4B-$4E.)

## Room shuffle within a level (2Q)

Take every room out; deal the entrance to a legal spot; deal the rooms one at a time (their drops and enemies go
with them). Doors: random shapes' door making, with each bomb wall roll a 50/50 bomb wall or walk-through wall.
Like solid walls, no level gets more of these than vanilla 2Q has in it: walk-through walls, one-way shutters
(a shutter in a room whose shutters never open - no "all dead" or push-block-door trigger), one-way walk-throughs
(walk-through one side, solid the other), open doors into solid walls. Stairs keep what they lead to (cellar or
transport); one-way transports still come up in the same room. "2Q push blocks" can't be picked with 2Q dungeons.

Vanilla 2Q caps (wall connections inside the level):

| Level | Walk-through (all) | One-way walk-through | One-way shutters | Open into solid |
|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 0 |
| 2 | 0 | 0 | 0 | 0 |
| 3 | 2 | 1 | 0 | 0 |
| 4 | 1 | 0 | 0 | 0 |
| 5 | 7 | 2 | 1 | 1 |
| 6 | 2 | 0 | 0 | 0 |
| 7 | 3 | 0 | 5 | 0 |
| 8 | 0 | 0 | 4 | 0 |
| 9 | 10 | 4 | 8 (not the guardian's 3) | 5 |

- Bait blocks (the hungry Goriyas, Levels 2 and 7) and the bomb upgrade men shuffle with the rest of their own
  level's rooms (a later flag may move them between levels). A hungry Goriya's room gets at least one room north of it - best when he is the
  only way to those rooms.
- Drop tiles: 2Q's, each landing on a square Link can reach.

## Built (0.165, 0.166)

The "2Q" type as above; muggers in 0.166 (their shutters as listed, or the second quest's own; the stat old men's
shutters are open doors). The logic lets Link past any old man in these rooms (gone once taken from).
A push block's stairs show in the top right corner, so the new cellars bring Link back up there.

## Still to settle

More item cellars (later).

## Dungeon logic flag (planned, owner 2026-12-19)

A new flag, dungeon logic: 1Q / 2Q / random (random: one roll for the whole seed). It decides which quest's
dungeon rules the levels use, apart from their shapes:

- the rooms used (their layouts, monsters and drops), the counts of major floor items, item cellars, transports
  (one-way ones too), old men (stat men / muggers) and hungry Goriyas, and the walls and doors (2Q: walk-throughs,
  one-way walls, one-way shutters within its caps);
- the names flip with the logic: under 2Q logic the levels show the second quest's numbers (2-3, 4-5, 7-8 swap).

The dungeon type keeps only the shapes (each level's cells on the map): 1Q dungeons with 2Q logic are the 1Q shapes
filled with 2Q's rooms and counts (Level 1 gets a transport, 7 and 8 a bunch); 2Q dungeons with 1Q logic the
reverse. When logic and type differ, Rooms Off deals as Within. Random shapes and mixed chaos take their rooms,
counts and monsters from the logic's quest too.
