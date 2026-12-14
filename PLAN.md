# Z1RPG plan

Base game first, randomizer later. Each step is playable on its own and checked in the emulator before the next.

## 1. Base (0.001, done)
- 256 KB ROM; one save file with doubled room; no second quest; levels can go in any of the four grids.

## 2. Dungeons across four grids
- Design the 9 levels across grids 1-4 (about 490 rooms in all; no level wider than 8 columns: the HUD map).
- Two entrances per level: a start room per overworld entrance, and leaving through an entrance room returns to its
  own overworld screen.
- Shrines (4-8) in the room left over.
- Every level and shrine has its own map and compass (the game keeps bits for levels 1-9; shrines need their own).

## 3. The RPG HUD and stats
- The status bar's LIFE and hearts become: HP, MP, LV and XP on the left; STR, INT, DEF on the right.
- HP as one 16-bit number (1 HP = 1/16 heart in the game's terms); max HP from about 50 up to 999.
- STR against enemy health on a finer scale; DEF against enemy damage (at least 1); rings and swords as gear bonuses.

## 4. XP and levels
- Z1RPG's own XP and level system (not the Gambitomizer's): about 30 levels in the base game, room to stretch later.

## 5. Magic
- MP and INT: magic items cost MP (to decide: the wand, the candle, the book, others), INT scales magic damage.

## 6. Quests
- To design.

## Later
- The Gambitomizer's enemies and relics (not yet).
- A randomizer: dungeon shapes, entrances, shrines, items.

## Save RAM (one file)
| Range | Use |
|---|---|
| $6212-$6291 | grid 3 room memory, working |
| $6292-$6311 | grid 4 room memory, working |
| $6312-$6391 | grid 3 room memory, saved |
| $6392-$6411 | grid 4 room memory, saved |
| $6412-$6511 | free (256 bytes) |
| $6042-$6091, $600A-$6019 | free (files 2-3's items and names) |
