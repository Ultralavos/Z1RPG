# Z1RPG

The Legend of Zelda rebuilt as an RPG: HP, MP, STR, INT, DEF, levels and XP in place of hearts, bigger dungeons
across all four of the game's dungeon grids, two entrances per dungeon, shrines, and quests. It is built as a patch
on the original game (NES, MMC1), with tools taken from the Zelda 1 Gambitomizer and Legend of Link.

A base game comes first; a randomizer comes later.

## Building

You need a clean **The Legend of Zelda (USA)** ROM, PRG0 or PRG1, with its iNES header.

```
python -m z1rpg.build zelda.nes z1rpg.nes [--ips z1rpg.ips]
```

Randomizer: `--overworld --majors --mapcomp no|yes|inside --hearts no|yes|inside --dungeons off|within|full|shapes --pushq --extra-entrances --armos --anyroads --enemies --bosses --ganonzelda no|linked|unlinked --spoiler` (needs the Zelda 1
Gambitomizer beside this repository, or `GAMBIT_PATH`). Player options: `--player noflash,ctrl1,selectswap,tunic=29/32/16`.
A ROM with custom graphics (only its pictures and Link's colors changed) is taken too.

The page (`web/`, published by GitHub Pages) runs the same build in the browser, with Randomizer and Player tabs.

Tests: `Z1RPG_PRG1=path/to/zelda.nes python tests/test_build.py`

## What's in it so far (0.002)

- **256 KB ROM.** Banks 8-14 are new (bank 8 holds the RPG code so far); bank 15 is the fixed bank.
- **One save file, twice the room.** The file select shows a single file. Files 2 and 3's save memory becomes the
  first file's: room memory for dungeon grids 3 and 4 (a working copy and a saved copy each, so a reset without
  saving undoes progress there as everywhere else), the stats, and about 200 bytes kept free for quests.
- **No second quest.** The name ZELDA and finishing the game both stay in the first quest; the file always saves it.
- **Four grids for levels.** Each level's room block and room memory are set per level (`z1rpg.levels.set_grid`), so
  any level can live in any of the four grids. For now the levels sit where the first quest has them (grids 1 and
  2); grids 3 and 4 are free to build into.

- **Stats on the HUD** in place of -LIFE- and the hearts: HP, MP, LV, XP, STR, INT, DEF and NX (the XP to the next
  level). 1 HP = 1/16 of a heart; Link starts at 48 / 48 HP, LV 1, STR 16. Enemy damage is in HP (a red Octorok's
  half heart is 8) minus DEF, at least 1; the blue ring doubles DEF, the red multiplies it by 2.5
  (3 once upgraded). A hidden luck stat (1-5, + 0-1 a level, + 1 a quest item traded, + 10 while holding the
  letter, + 10 for a horseshoe in one level's hidden room) gives sword and rod stabs a critical hit chance (double damage, about 1% a point) and raises enemies'
  drop chance. A start or continue gives half max HP, at least 50. The rods' shots do 16 (32 with the book) +
  INT x LV / 4; a rod's stab 16 + (STR + INT) / 2. Hearts, fairies, potions and
  heart containers heal or raise HP (16 a heart). Kills give XP (the enemy's health plus its damage / 8); a level
  is reached at 6 x (L^2 - 1) XP, up to 30. Levels don't raise stats yet. The game's hearts bytes mirror HP, so the
  sword beam at full health and the low-health beep work as before.

See [PLAN.md](PLAN.md) for what comes next.

## Layout

| Module | What it does |
|---|---|
| `z1rpg/rom.py` | ROM checks, offsets, 256 KB expansion, IPS |
| `z1rpg/asm.py` | a small 6502 assembler |
| `z1rpg/space.py` | the map of free ROM space the build uses |
| `z1rpg/save.py` | the one-file menus and the grids' save memory |
| `z1rpg/levels.py` | levels to grids; no second quest |
| `z1rpg/gate.py` | the gate into bank 8 from any bank |
| `z1rpg/stats.py` | stats, the HUD, damage, healing, XP and levels |
| `z1rpg/build.py` | the build |

**Mixed chaos** (dungeon rooms): each level gets a first quest level's shape, a second quest level's or a random
shape, rolled by seed (Level 9 first: any 1Q or 2Q level, or a random shape of 32-60 rooms - a small one, 1Q Level 1-5 or 2Q Level 1-4 or 6, joined by a second small shape that fits beside it in the map's 8 columns without touching, or by a random shape that brings Level 9 to 30-60 rooms;
the rest 15-40). The vanilla shapes are placed first, the random ones around them; rooms, doors, monsters and
items as random shapes. Extra dungeon entrances work with it too.

**2Q dungeons** (Dungeon: 2Q dungeons; flag `secondq` with dungeon rooms off): the second quest's nine levels as the
game has them, with 16 major items as the first quest has: Levels 1 and 2 each get a push-block item cellar, and
Levels 6 and 8 a floor item. The levels show the second quest's numbers (2-3, 4-5 and 7-8 swap) on the HUD, the maps,
the hints and the spoiler. Ten old man rooms in Levels 1-8: 0-3 are muggers ("A SACRIFICE IS REQUIRED TO PASS!" -
three stat losses - the stat names, the amounts below with a minus; take one and his shutters open; no stat below 1; in Level 9 a mugger
takes the hint man's place), the rest stat old men. 2Q push block rooms can't be picked with it. The
displaced items go to the overworld: the book and the hibiscus to the shops, the red bomb upgrade, the Fire Rod and
the blue ring to the trades. With dungeon rooms Within or Full (Across all dungeons) the 2Q levels keep their shapes
and their rooms are shuffled (z1rpg/q2shuffle.py): stair rooms in one pile, every other room in another (Full: shared
by all the levels; each level keeps its way in, its old men, bomb upgrade men and hungry Goriya; Level 9 its guardian,
Zelda and Ganon), new walls the random shapes way with the second quest's walk-through walls, one-way walls and
one-way shutters (never more in a level than the second quest has), stairs to random cellars and transports, and the
one-way transports coming up in random rooms. 2Q dungeons use the second quest's monsters: the Ropes flash (the red
Lynel's health, the blue Moblin's XP) and the Stalfos throw swords (the red Lynel's sword x 0.8).

**Dungeon logic** (flag `dlogic`: same as dungeons / 1Q / 2Q / random / 1Q chaos / 2Q chaos - one roll a seed): which quest's rules the
dungeons use apart from their shapes - the rooms, the counts of floor items, item cellars, transports (one-way ones
too), old men and hungry Goriyas, the walls and doors, the monsters, and the level numbers (2Q: 2-3, 4-5, 7-8 swap).
1Q dungeons with 2Q logic: the 1Q shapes on the same squares (spread over all four grids so the cellars fit) filled
the random shapes way with 2Q's rooms and counts; 2Q dungeons with 1Q logic the reverse; random shapes and mixed
chaos take the logic's rooms too. With the dungeon room shuffle off, the rooms stay in their own level.
1Q chaos and 2Q chaos follow 1Q or 2Q logic, but each shuffled item in a dungeon (major items, plus heart
containers, maps and compasses when those are shuffled) has a 50/50 chance to be a floor item (standing or dropped)
or in an item cellar. Each level keeps its number of items; cellars nobody needs go, and new cellars open from
random stair rooms when more items than usual roll a cellar.
With RPG off, same as dungeons is **Classic**: the dungeon type's own quest with ZORA's room items. A room item
stands only on one of its level's four item squares that ZORA's table allows for the room's layout (some layouts
hold no item in some levels - the item moves to the nearest room that can hold it). In random shapes and mixed
chaos, as in ZORA's shapes, an item room with monsters drops its item two times in three (else it stands), each
item's square is drawn from the allowed ones, push-block stair rooms hold no item, and a plain room whose layout
seats no square is drawn again from ZORA's layouts; bombs and rupees no room can seat are left out, as ZORA's shapes
do. 2Q dungeons keep the game's own squares (ZORA's table is the first quest's) (z1rpg/dshuffle.py classic).
**Total chaos** follows the dungeon type's own quest, except for the items. With the major item shuffle on, the
dungeons' items of the mix (major items, plus heart containers, maps and compasses when they are shuffled anywhere)
are dealt to the levels again: levels 1 to 9 each roll 50/50 for one more, round and round, until all are dealt (seven
a level at most); items kept in their own level stay there. Every item then rolls 50/50 floor or item cellar. Each
level keeps its centre item square (the Triforce's) and rolls three random others, never in front of a door; an item
always stands where Link can reach it and never in the way in, an old man's, the hungry Goriya's, Zelda's, a turnstile,
circle block or single block room (z1rpg/ichaos.py, z1rpg/dshuffle.py tchaos_fix).

**RPG** (flag `rpg`: on - the default - / off / random): off, the original game - its caves, old men, items and
their places, hearts and its HUD, its enemies and damage, no XP, its shops (their prices still spread +-20%), its
take-any caves; the dungeons only the game's own rooms, stairs and old men (2Q: the second quest's as it has them);
no horseshoe. The other flags still work: the overworld and item shuffles (the wood and magical swords, the letter
and the shops' wares stay home; nothing progressive), the dungeon types, room shuffles, logic and people shuffles,
the boss, Ganon and Zelda and enemy shuffles, the hint caves and Level 9's old men (only what the game has). The HUD flags work
on the game's own HUD; the pay hint caves keep Z1RPG's prices. Maps and compasses shuffled anywhere are drawn with their
level's number away from it, as with RPG on (z1rpg/mode.py, z1rpg/mapv.py).

**Overworld quest** (flag `owquest`: 1Q / 2Q / 1Q mixed / 2Q mixed / random - ZORA's): 2Q, the second quest's
overworld (its secret caves shown, the first quest's gone, its dungeon doors, its A12, D13 and H5, the recorder opening
its lakes); 1Q mixed and 2Q mixed, that quest's secret caves dealt over all 31 secret places of both quests (the rest
hidden; 2Q mixed also takes the second quest's seven caves on ordinary screens, and keeps Levels 5 and 7 at their
first-quest doors); random, one of the four a seed. Played from a first-quest file. With RPG on, the hibiscus trade
follows the magical sword cave (2Q: A10) and the take-any caves' MP up follows the take-any caves (z1rpg/owquest.py).

**Shuffle overworld** (flag `owshuffle`: none / all caves / dungeons only / 1-8 open / random; the old flag
`overworld`'s yes is all caves, the same game): dungeons only swaps the nine levels' doors among themselves - with a
mixed overworld quest, onto both quests' 15 door screens: D8, H5, E6, A12 and C3 each roll a level, the other four
levels go to four of D13, D5, B12, D1, E3, G13, G14, B10, A1 and A6 (a cave on a chosen screen moves to a door screen
left empty, or a hidden secret place; a door screen left empty closes). 1-8 open is all caves with levels 1-8 always on
entrances that need no item to get to or go in (no raft, ladder, bombs, candle, bracelet or recorder: open doors,
Armos, the waterfall, graves to push) (z1rpg/owquest.py, z1rpg/rando.py).

**Level word** (a player option: `--player levelword=WORD`; the page's Player tab - your own, or random from a
list): four to six letters over the dungeon map in place of LEVEL, the dash and number always in their columns (six
letters start a column left, four leave a blank before the dash). The tracker's board: click LEVEL to type yours.

**Item counter** (flag `counter`: off / on / with compass / random) and **Level numbers** (flag `levelnum`: shown /
hidden / hidden until map / random): a dungeon's items found / its total on the HUD - never, always in a dungeon, or
once its compass is had; and its number over the minimap - LEVEL-N, LEVEL-? always, or LEVEL-? until its map is had.
The old flags `compass` / `mapname` "on" are "with compass" / "hidden until map", the same game (z1rpg/counter.py).

**Start screen** (flag `start`: vanilla / easy / full / wood): where Link starts - H8, one of ZORA's 51 start
screens (easy), one of its 90 (full), or the wood sword cave's screen (the screen below where Link can't start
there). Link starts only on land he walks to H8 and back from, so the logic is the same as from H8; the start
screen's monsters trade places with H8's, so it starts empty (z1rpg/start.py, the Gambitomizer's start pass).

**Shuffle bomb upgrade men** (flag `bombmen`: no / yes / random): two rolls of levels 1-8. A rolled level that has a
bomb upgrade man keeps him; otherwise a bomb upgrade man trades rooms with one of its old men (the same level rolled
twice: two there; a level with one old man or bomb man room can't be rolled twice). **Shuffle hungry Goriya** (flag
`goriya`: no / yes / random): a roll of levels 1-9 for each hungry Goriya (1Q logic one, 2Q logic two), the same way -
in Level 9 it takes the hint man's (or mugger's) room, never the guardian's - and the old man in its old room is a stat
old man (gone once taken from, so the way north opens). In a level whose monster pictures have no Goriya it's a hungry
Wizzrobe, Darknut or the like (z1rpg/people.py).
