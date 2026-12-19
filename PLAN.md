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

## 3. The RPG HUD and stats (0.002, done)
- HUD: HP, MP, LV, XP, STR, INT, DEF, NX. HP 16-bit (1 HP = 1/16 heart), start 48. DEF against damage (at least 1);
  rings as DEF. XP from kills; levels 1-30 at 6 x (L^2 - 1) XP.
- Not yet: STR in the sword's damage (16 = the wood sword's, so nothing changes until levels raise it); max HP over
  256 (the hearts mirror is exact up to 256).

## 3b. The stick (next)
- Link starts with a stick: the wood sword's colors, its own picture in the A box, new horizontal and vertical
  swing pictures.

## 4. Level-ups
- Stats grow with levels (HP, STR, DEF, later MP / INT); STR drives sword damage (+ the sword's bonus).

## 5. Magic
- The rods (0.004-0.005): the Ice Rod (blue, the game's wand) and the Fire Rod (red) share the wand's slot; B in the
  submenu switches between them once both are owned. Not progressive: both shots deal 16 + INT.
- The book: the Fire Rod's shot leaves the book's flame (Link's own flames never burn him); the Ice Rod's shot freezes
  the monster it hits (about 4 seconds; no boss - exceptions to come) and turns dungeon water it crosses to ice until
  Link leaves the room (the Gambitomizer's Frozen Wand Tip: z1rpg.rods).
- Elements: fire and ice; some enemies will take double damage from one (table to come).
- MP (0.014): a rod's shot costs 5 MP (no MP: the stab only); every room or screen entered gives 1 MP back.
- Bombs (0.015): 25 + INT / 4 damage (rounded down).
- Red bomb upgrade (0.016, item $2B, z1rpg.redbomb): capacity + 4 and the bag filled; bombs red, 50 + INT / 2.
  Where it is found: to decide.
- To decide: which bosses can be frozen; other MP costs (the candle, the book?).

## 5b. Stat old men (0.010, z1rpg.statmen)
- 3-5 of levels 1-8's old men (the seed's; Levels 5 and 6 have two each, both may be chosen) say "YOU RESCUED ME!
  LET ME MAKE YOU STRONGER!" over three of HP / MP / ST / IN / DF (items $25-$29, drawn as their names over a plus); one taken, the
  rest vanish and he is gone. Amounts per seed, about 150% of a level's average gain: HP 12-18, MP 5-7,
  ST / IN / DF 3-5. Dungeon old men offer no items in Z1RPG.

## 6. Quests
- The quest item slot (0.006, z1rpg.quest): the bait's slot holds the quest items - the bait (still thrown, still for
  the hungry Goriya) and the letter (moved from the potion's slot, which now holds only potions). B in the submenu
  switches the one in use when both are owned. More quest items (delivery and trade items) come with the quests.
- The trade items (0.007): the broom, the necklace, the pineapple, the hibiscus and the magnifying lens join the slot
  (owned: $0677's bits 2-6). Next: who gives and takes each one (the chain), and what the lens reveals.
- Trade people (0.008, z1rpg.trade), one potion shop at a time: G5's ($64) is an old man - "BRING ME A BROOM AND
  I'LL GIVE YOU THE FIRE ROD." B with the broom in use there trades it (saved: $0677 bit 7); the red rod appears to
  grab; once taken he is gone.
- The Fire Rod has its own item code (0.009: $24, drawn as the wand in red); the game's wand item is the Ice Rod,
  wherever it lies. Any cave, shop or trade can hold either. A level room's floor item has 5 bits ($00-$1F): the
  randomizer will need a way to put codes past $1F there.

## Small changes (0.011, z1rpg.tweaks)
- Level 1's bow and Level 6's wand (the Ice Rod) trade places; so do Level 1's boomerang and Level 8's book.
- Level 1's Wallmaster room south of Aquamentus is a double moat room (two moats across it,
  near the top and near the bottom: layout $19, blue water).
- Fast text: a person's words come one letter a frame. Heart containers: max HP and HP + 15.

## The item counter (0.017, z1rpg.counter)
- In a level, once Link has its compass: a chest and found/total of the level's major items (equipment, heart
  containers) between the rupees and the keys. ROOMS is the first quest's for now: redo it with the new dungeons.
- The level's name over the minimap ("LEVEL-N") stays blank until Link has that level's map.
- Maps and compasses of their own (0.020, z1rpg.mapcomp): items $2C-$34 maps 1-9, $35-$3D compasses 1-9; in their
  own level the game's look, elsewhere the level's number beside them (the HUD digit, written into one of three
  spare sprite slots as needed). Next: the item shuffle - with its flag, maps and compasses join the important items.
- Room-item extension (0.019, z1rpg.roomext): EXTRA {(level, room): item} puts codes past $1F on dungeon floors.

## Drops and refills (0.013, z1rpg.drops)
- Mini potion (item $2A, a small blue potion): MP + 10 (0.058; was 5). Shops sell it for 5 rupees (0.057). Group A's drop table (red Octoroks...) has two of its single
  rupees changed to it, group B's (the money group: Wallmasters...) one single heart, group D's (blue Darknuts...)
  one single heart.
- A small heart HP + 10; a fairy HP + 50; a fairy fountain fills HP and MP.

## The randomizer (0.060, z1rpg.rando)
- Options (build: --overworld, --majors, --mapcomp no|yes|inside, --hearts no|yes|inside, --spoiler):
  - Overworld: every entrance shuffled but the Armos' at C5, D5, E15, D14, B13 and the any roads; a screen keeps
    its way in, what's behind it moves (trades, take-any caves, shops follow: trade.WHERE).
  - Major items: 32 spots - the levels' items (16), the wood sword, white sword, magical sword and letter caves,
    the 5 trades' rewards, the Armos', the coast's heart container (0.061), the 5 pool shop slots (sold once, gone from every shop of the kind: POOL
    $0679). Swords are progressive (any sword = the next tier).
  - Maps and compasses: yes joins the pool; inside: after the deal each level's map then compass 50/50 swaps
    with one of its major items. Heart containers (levels 1-8): yes / inside the same, after the maps.
- Logic: the Gambitomizer's overworld walk and ZORA's level walk on the built game's tables; Z1RPG's needs - any
  candle burns bushes; the bow needs arrows; in a level the Ice Rod with the book crosses water as the ladder does (0.061); bait for the hungry Goriya; the sword caves their triforce pieces; a
  trade its quest item; Level 9 the 8 triforces; Ganon the bow and silver arrows. Every seed beatable.
- Quest items anywhere: TQ (bank 8) finds a QREWARD's quest item by level and screen/room; one quest item a screen.
- Not the owner's: a heart container sells for 100, a map or compass for 30 when one lands in a shop.

## The item shuffle (planned, owner 2026-12-14)
- The five shop items join the major item pool: magic shield, bait, wood arrows, blue candle, blue ring. Five
  items from the pool end up in the shops in their place (the shops as of 0.057: A mini potion / bombs / arrows,
  B mini potion / key / blue candle, C magic shield / bombs / heart, D key / blue ring / bait - the potion, bomb,
  key and heart slots stay).
- A shop's price goes by what lands there:

| Item | Rupees |
|---|---|
| quest items (broom, necklace, pineapple, hibiscus, magnifying lens) | 50 |
| candles | 60 |
| arrows | 80 |
| rings, swords | 225 |
| raft, power bracelet | 60 |
| recorder, ladder | 80 |
| boomerangs | 75 |
| book | 150 |
| magic key | 200 |
| wand (the rods) | 150 |
| bow | 100 |
| bait | 50 |
| letter | 50 |
| red bomb upgrade | 150 |
| magic shield | 90 |

## The web page
- The game is built (and randomized) by a web page like the Gambitomizer's: the player's ROM, a seed and options in,
  the patched game out. The Python build runs there as it does here; the seed decides every random part (so far:
  the starting HP, 1-16).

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
| $6412-$6431 | stats, working and saved (z1rpg.stats) |
| $6432-$6449 | scratch |
| $6450-$64D8 | save RAM helpers (copied at file load) |
| $7F00-$7FEC | save RAM helpers 2 (nearly full)
| $6042-$608x | save RAM helpers 3 (z1rpg.mapcomp's data and TK): the quest slot's, new items' draw and take (copied at file load) |
| $6042-$6091, $600A-$6019 | free (files 2-3's items and names) |
- Red Wizzrobe: health 29-38, body 20, spell 65, XP 6. Blue Wizzrobe: health 73-95, body 40, spell 50, XP 15. Like Like: health 51-68, body 21, XP 14. (0.026)
- Manhandla: each head 38-50, body 15, fireballs 25, XP 75 on the body's death only (0.029)
- Two-headed Gleeok: first head 60-80, second 60% of it; attached head 15, fireballs 30, flying head 45; XP 150 when all is dead (0.030); 3-headed 175 XP, 4-headed 200 (0.031). 3/4-headed: to decide
- Multiplier by triforce pieces (dungeon: n pieces = level n+1's; overworld x1, x3 at 3, x4 at 6, x5 at 8). Damage to Link 16-bit (no 255 cap). Enemy health over 255 halved to fit, Link's hits on it halved as often (0.032)
- Digdogger: each little one ($18) 60-80, body 50 (big and little), XP 90 for the last little one (0.033)
- Arrows: wood 16 + STR/2, silver 40 + INT. Red Gohma 20-40, fireball 25, body 50, XP 75; blue Gohma 60-120 (own roll; every enemy its own roll, 0.035), fireball 38, body 75, XP 150 (0.034)
- Patra (both kinds, own rolls): 60-80, body 65, XP 200 on her death; small eyes 30-40, touch 50, no XP (0.036)
- Ganon: 100-150 (refilled to it each time he turns brown), body 98, fireballs 25, XP 255 on his death (his own death path hooked) (0.037)
- Dodongo (both types, own rolls): 40-60. An eaten bomb (the bloat) deals the bomb's damage; at 0 it dies (the game's bloat death). A blast next to it stuns it (the game's) and lowers its health to at most 25% of its spawn health. Stunned, any sword (not the sticks) hurts it; a stab kill drops a bomb pack (the game's $50/$51). XP 38, body 15 (0.039)
- Moldorm segments 15-20, body 10, XP 8 a worm; red Lanmola segments 19-25, body 43, XP 19; blue 33-44, body 64, XP 28. A segment brought back (the game's $20) gets the type's health (0.040)
- Overworld: red Moblin 11-15/7/arrow 12/XP 3; blue Moblin 18-24/8/arrow 10/4; red Lynel 27-35/16/sword 29/9; blue Lynel 49-63/23/sword 50/13; Peahat 17-23/3/5; boulder 3; Ghini 66-86/28/1 (grave Ghinis the same, own roll); Armos 15-21/7/1. Arrows and Lynel swords by who is in the room (0.041)
- Blade traps 31 (the Gibdo's x 1.35) (0.042)
- Every Gleeok (1-4 heads, own rolls): first head 60-80, each after 60%; touch 15, fireballs 30; one-headed XP 75. Old men's flames 10 (their fireballs, statues' and the Zora's 10 too) (0.043)
- Trade 2: the white sword cave (A11) is a Peahat: pineapple for the blue stick (for now: the next sword tier). Trade words built from what the trade holds (by seed once rewards are placed). Quotes: z1rpg.quotes - an extended pointer table, new quotes past $25 (the stat old men moved off $1D, which was level 6's $6A old man's). Fixes: new items ($24-$2B) drew as tile 0 since 2722b4e (a line swallowed by a comment); the old men's flames are $40 (10 damage). (0.044)
- Trades 3-5: magical sword cave (C2) hibiscus -> sword; door repair G9 magnifying lens -> broom; money game H7 (old woman) necklace -> pineapple. Trade flags in $0678. Quest items as wares ($3E). Words wrapped to 24. (0.045)
- Items moved: A11's trade gives the wood sword (the next tier); Level 2's magical boomerang room a sword (the blue stick); Level 8's boomerang -> magical boomerang; the wood sword cave -> boomerang (0.046)
- F15's candle shop -> white sword cave (4 triforce pieces), E7's shop -> magical sword cave (8 pieces); the hearts check now counts pieces (0.047)
- Words name rewards by kind: swords 'A BETTER WEAPON'; candles, rings, boomerangs, arrows 'A CANDLE' etc.; else 'THE <name>'. The sword caves: 'SHOW ME 4 (8) PIECES OF THE TRIFORCE AND I'LL GIVE YOU A BETTER WEAPON.' (0.048)
- The sword caves want the seed's pieces (white 3-5, magical 6-8) and say 'COME BACK WITH N TRIFORCE PIECES.' (0.049)
- Level 5's hidden old man ($15) and the bomb wall to him gone; his room slot is Level 2's item cellar with the necklace, down stairs under a push block in $5E (the ringleader rule gone there). Counter: Level 2 has 3 major items (0.050)
- Red bomb upgrade: Level 5's room south of Digdogger ($34) drops it once the Gibdos are dead (0.051)
- Hibiscus: Level 6's three-headed Gleeok ($18) drops it (0.052)
- Magnifying lens: Level 7's triple Digdogger room before the hungry Goriya ($39) drops it once cleared. Every item now has a home (0.053)
- Quest item powers (B, MP): broom 35 freezes non-boss monsters (Darknuts too: their stun kept while DKF is on); necklace 45 doubles DEF for the room; pineapple 35 heals 50; hibiscus 50 halves every monster's health (bosses too); magnifying lens 20 shows bomb walls (grey) and walk-through walls (orange) in a level room. Magical boomerang: INT / 10 damage, 2 MP a throw (0.054)
- Candles: blue 5 MP a flame, 1 + INT/4; red 3 MP, 5 + INT/2; double on Stalfos, Gibdos, Ghinis, Peahats, Pols Voices; Pols Voices now take fire (0.055)
- Magical boomerang under 2 MP: still thrown, free, its hit does 0 and only stuns (0.056)
- Shops: mini potion (5 rupees) in place of the shield in shops A and B; bombs (20) in place of the bait in shop C (0.057)
- Take-any caves: the empty middle holds the MP up (a red potion with a plus): max MP and MP + 15. Mini potion 10 MP (0.058)
- Shops' pool slots sold once (POOL $0679); quest item lookup by level and screen (0.059)
- The randomizer: overworld, major items, maps/compasses, heart containers (0.060)
- Randomizer: the coast's heart container joins the major items; the Ice Rod + book count as the ladder in levels (0.061)
- The Ice Rod with the book freezes overworld water: B8-B10's river, C8's river above the lake, the coast's water between the land and the first broken dock and between the two docks (F16), all of H6's water; the logic counts it (0.062)
- Fix: the title's story froze at power-on (the save RAM helpers weren't there before a file's load: now copied at power-on too). Text at ZORA's fast speed (a letter every 2 frames). No low-health beep (0.063)
- The level's name over the minimap stays blank while entering a level too (the game's record blanked; counter writes it with the map) (0.064)
- Fixes: the old man rooms froze (WRAM hit checks jumped into bank 4 with bank 1 in: z1rpg.banksafe's fixed-bank stubs); a stray sprite in cellars (the game's hiding sprites used tile $1C, now the stick's picture: they take $5E/$5F; the overworld ice moved to $60). XP needed for every level doubled (0.065)
- Rings: DEF +5 blue, +10 red (0.066)
- Fixes: the HUD's split (sprite 0 reads background $60/$61: $60 must stay blank; the ice back to $5E, the hiding sprites to $5A/$5B - map/compass number slots now two). Progressive rings and boomerangs (the first found is the blue ring / the boomerang); a sword item shows the weapon it gives (the blue stick, then the wood, white, magical sword); the blue stick drawn blue. The file select shows LV and HP instead of hearts (0.067)
- Fix: the Fire Rod's book flame crashed when the shot ended on a monster (the flame's start, shared with the candle, jumped to the candle's MP code in bank 5 with bank 4 in): a fixed-bank stub; the book's flame never pays the candle's MP (0.068)
- Fixes: B in the submenu switches quest items (and rods) in levels too (the open submenu is $E1 7 there); the letter given to the old woman no longer shows (0.069)
- The recorder's whirlwind takes Link to where the levels were shuffled to (ZORA's previous rooms and drop ys). Player options as the Gambitomizer's (--player: reduce flashing, Up + A on controller 1, Select swaps the B item, Link's tunic colors) and custom graphics ROMs taken. The build page (web/: Randomizer and Player tabs, the build in the browser; GitHub Pages) (0.070)
- Dungeon room shuffle (--dungeons within): each level's rooms dealt over its own cells (the way in to a cell with no room of the level below it; Zelda above Ganon), stairs re-dealt to the level's item cellars and transports, doors dealt from the level's pile (old men's north, the corridor stair room's east, Zelda's north/west/east solid; a push block shutter room's one shutter; key doors, bomb walls and open/shutter pairs matched; no solid wall that leaves a room out; an open door 25% a shutter). Add 2Q push block rooms (--pushq). South out of a level's way in leaves it wherever it is. Level 1's double moat room is the grid room again (0.071)
- Full dungeon shuffle (--dungeons full): each level's rooms but its stair rooms, way in, people, the hungry Goriya and Ganon/Zelda go in one pool; levels 7, 6, 4, 8, 3, 1, 2, 5 draw as many as they gave, only rooms whose monsters (and boss) they can show (a monster to the families it is found in), 9 takes the rest. Items come out into each level's pool and are dealt over its rooms that held one: majors and heart containers, triforce, map, compass, then minors (spares to levels short of them); a level short of item rooms trades a room without an item for one with. Lanmolas never in the layouts they crash in (2Q push block rolls too). Then each level dealt as within (0.072)
- Every room item stands on land Link gets to (never a block or water; the ladder allowed): another of the level's item squares, else the nearest empty room. Every stairway brings Link up where he can walk out. The randomizer's logic wants the ladder (or the Ice Rod with the book) for an item reached only across water (0.073)
- Random dungeon shapes (--dungeons shapes, z1rpg.shapes): nine shapes grown across the four grids (sizes 15-30 x3, 25-40 x3, 35-50 x2, 40-64 x1; the biggest three are 7-9, then 5-6, 3-4, 1-2), segments joined by transports, people/Goriya/Zelda-Ganon/stair rooms placed by rule, the first quest's other rooms pooled and dealt 7,5,9,6,4,8,1,2,3 (random layouts past the pool), doors rolled 1-4 (open/shutter, locked, bomb, solid), bosses then the level's monster groups, majors/heart/map/compass/triforce then the shared minor pool. Every level reads from its own grid (dshuffle.parse_world) (0.074)
- Random shapes: a room whose push block opens shutters always has one - its open doors become shutters, else one key door or bomb wall does (0.075)
- Random shapes: pieces of a level that grew into each other are one piece (no transport between rooms that touch) (0.076)
- Random shapes: each level takes one of ZORA's 23 dungeon color sets (levels 1-8's own, the raised clone, 14 template variants), no two alike (0.077)
- The item counter counts major items only, not heart containers (0.078)
- The spoiler log redone as ZORA's Basic one (z1rpg.spoiler): seed, level 9, start screen, item places by level and entrance, caves by screen, shops with prices, level maps; read from the built game, every option (0.079)
- Spoiler log: trades named by the item they ask for (Hibiscus trade, ...) (0.080)
- 0.081: spoiler level maps mark each item cellar: [a] the room with its stairs, (a) the cellar's own square on the grid.
- 0.082: extra dungeon entrances (random shapes only, --extra-entrances): a cut-off section of two rooms or more gets its own way in (levels 1-6 one more, 7-9 two more) at a Door Repair screen; Link starts in that section ($6012), leaves by it; the recorder goes to the way in the triforce is reached from; the B13 old man names the levels; the logic walks from the ways in Link can reach; the spoiler lists every entrance.
- 0.083: extra dungeon entrances: Level 9's triforce guardian stands in the section Ganon is in (his room changes places with one there that can hold him).
- 0.084: fix: random shapes and the full shuffle dealt empty rooms ($7F, ZORA's Item.NOTHING) as minor items - set to drop when cleared, they dropped the dungeons' "no item" $03, the magical sword (owner's seed 2134345088, 0.078: Level 2 room $4C). The deals use $7F as "no item"; a room left set to drop with nothing opens its shutters instead.
- 0.085: Shuffle Armos (--armos, ZORA's OW-CAVE-05 via the Gambitomizer's: the item's Armos to C5/B13/D5/D14/E15, that screen's cave to C5) and shuffle any roads (--anyroads, with --overworld: the four any road caves in the deal; the Gambitomizer's fix_any_roads for their table and stairs, run on a trial in the deal so the logic sees any swap it makes).
- 0.086: enemy shuffle (--enemies): ZORA's enemy groups and overworld monsters (the Gambitomizer's Enemy Mix, z1rpg.enemymix) over all four grids - the reader sees grids 3 and 4 as its second quest, every room drawn again from its old monster's group; a blue Moblin in a level keeps the overworld's colors (InitObject's health store, bank 4).
- 0.087: boss shuffle (--bosses, ZORA's Shuffle Bosses: levels 1-8 draw a boss tier - its pictures, bank 3 $8014 - and their bosses of the old tier are drawn again from it, never on a barred layout) and Shuffle Ganon and Zelda (--ganonzelda linked|unlinked, the Gambitomizer's port of ZORA's; with extra dungeon entrances Level 9 then gets none). Both run in the dungeon plan, with any dungeon mode (off too).
- 0.088: no dark rooms but Ganon's in every dungeon plan (within, full, shapes, and the boss/Ganon-Zelda plans); a quest item's use lifts it over Link's head 30 frames (the game's lift, $0505/$0506, the letter's code: the quest item's picture), the room's item put back where it was after (the lift moves it).
- 0.089: Shuffle Ganon and Zelda is Z1RPG's own (z1rpg.ganonzelda, from the Gambitomizer's): every Level 9 way in counts, Ganon only in the triforce guardian's section, Zelda anywhere (only no push block and her squares reached from a door; ZORA's layout bars dropped), linked: her doors shutters that open with the Triforce of Power, every other room reached before Ganon dies; extra entrances allowed with it again. Ganon's roar (the Gambitomizer's gambit.roar: only the rooms next to Ganon's roar, every dungeon mode) and ROAR in the XP number's place on the status bar while the room roars.
- 0.090: the rods' elements (z1rpg.enemies' ELEM at DH): Fire Rod shot red (fixed $F3A6 -> SPAL in bank 1's WRAM copy, $7EE1) and x2 on Stalfos, Gibdos, Ghinis, Peahats, Pols Voice and Manhandla (flames x2 on Manhandla too); Ice Rod (shot and stab) x2 on Zora, Leevers, Wizzrobes, Like Likes, Zols, Digdoggers, its shot 0 on the fire-weak five (and no freeze); Wizzrobes take nothing from the Fire Rod (their mask $F6 -> $E6 lets the rods' shots in), swords and bombs as before.
- 0.091: Wizzrobes' damage to Link (owner): blue body 30 (was 40), its spell 35 (was 50); the red's spell 45 (was 65); Ganon's body stays 98.
- 0.092: a hit on Link does at least a tenth of itself before DEF (rounded up, at least 1); the rings +15 DEF each (blue 15, red 30), the magic shield +5.
- 0.093: the power bracelet STR + 5, the book INT + 10 and max MP / MP + 15 (the first time each is taken: PG's PGS). Fix: BOOST's MP cap and the map/compass code shared the label bo_mc - the second won, so the take-any MP up (and a mini potion over the top) jumped into the map/compass code when MP reached its max; the assembler now refuses a label twice.
- 0.094: tier 5 (the magical sword's upgrade) in the monsters' palette (3): its swing (SWPAL by tier, DRAW's), the A box and a sword lying once the next tier is 5 (WRAM $72EC's sword base and $72C8 + 3's level, set by DRAW per tier); the inventory draw shows the magical sword's own picture ($48) for palette 2 or more (fixed $E77A BNE -> BCC).
- 0.095: weapon damage by tier (z1rpg.stick's WEAPONS, DRAW's WFM): stick 4 + STR/2; blue stick 8 + 3/4 STR; wood 12 + STR; white 16 + 1.25 STR, beam 16 + STR/2 + INT/2; magical 20 + 1.25 STR + INT/2, beam 20 + .75 STR + .75 INT; blood sword (tier 5) 25 + 1.5 STR + INT, beam 25 + STR + 1.5 INT - rounded down once, at most 255.
- 0.096: the blood sword (tier 5): a swing costs 2 MP (DRAW sees the sword state $B9 turn 1; LASTSW $6018) and arms its heal (LEECHF $6017): a sword hit then heals Link the hit (in full, before halving; LEECHD $6019) / 10, rounded down (DH -> LEECH); under 2 MP the swing is free and heals nothing. The magical sword (tier 4): +2 MP more a room or screen (3 with the base 1).
- 0.097: every old man in levels 1-8 (not the bomb upgrade men) is a stat old man: one each in 1-5 and 7, two each in 6 and 8 (Level 5's hidden $15 is gone since 0.050) - was 3-5 of them; his lookup now a table (level, room) in bank 1 (the code per man no longer fit).
- 0.098: the MP up (the take-any caves' middle ware) drawn symmetrical: cap, neck, bottle and plus centered on one column.
- 0.099: prices and hints by seed (z1rpg.economy; always on): secrets small 1-20, medium 21-49, large 50-150; door repair 15-25; every shop price +-20% (1-255, after the shuffle's); the bomb upgrade man 75-125 rupees (shown) for 2-6 more bombs; the two pay hint caves' six prices 1-60 each and six hints from the build's items - LOOK FOR A <item> IN LEVEL n / YOU WON'T FIND A <arrow, weapon, recorder, ladder, bow> IN LEVEL n / YOU DON'T NEED TO TRADE AWAY THE <quest item> (Zelda reached without that trade's reward) / A GOOD TRADE CAN GET YOU A <item> / YOU WON'T GET A <...> BY TRADING (a kind at random, then a true statement). Spoiler: Prices, Pay hint caves.
- 0.100: the upgrade woman (H6's cave, dest $19, z1rpg.upgrade): one item by seed - power bracelet (STR + 20 in all), book (INT + 20, MP + 30 in all), one quest item (half MP; still tradable), recorder (to the levels without their triforce), bow (arrows free), raft (every map), magical boomerang (takes a room's key, bombs or 5 rupees), red ring (DEF 60), wand (both rods free), candle (no MP, the blue any number a screen) - for 75-125 rupees; her ware shown while Link has the item (not yet upgraded); the upgraded item drawn red <-> blue (Link's palette -> red; candle, ring, wand: the monsters' palette). UPGF $067A. The room item's touch (WRAM $7346) now through the gate (RCATCH).
- 0.101: the upgraded wand recolors only the Ice Rod (the monsters' palette); the Fire Rod stays red. Both rods still free.
- 0.102: the upgraded candle recolors only the blue candle (the monsters' palette); the red stays red. Both still free and unlimited.
- 0.103: fix (website): a second build on the page failed (KeyError: quote) - the worker cleared the z1rpg submodules but not the package, whose attributes kept the last build's modules; the package is cleared too.
- 0.104: fix (website): a build without the dungeon shuffle failed (No module named zora.rom) - Ganon's roar for the game's own dungeons imported ZORA before anything had put it on the path, and the page's /g/zora folder was found instead. The z1rpg package now puts the Gambitomizer and ZORA on the path when imported (and forgets a bare zora folder already imported). Checked with the page's own glue code over the packed zip: four builds in a row.
- 0.105: the page's options in three tabs - Overworld (overworld, Armos, any roads, extra dungeon entrances), Dungeons (major items, maps and compasses, heart containers, dungeon rooms, 2Q push block rooms), Enemies (enemies, bosses, Ganon and Zelda) - beside Player. The flagset: the options as one alphanumeric code (base 36, mixed radix; z1rpg.build flagset / from_flagset, the page the same) with Copy, typed or pasted to set them; the CLI's --flags; the spoiler and the page's log show it. Every roll now uses the seed mixed with the flags as they take effect (z1rpg.build mixed: SHA-256 of the seed and the flags) - any flag changed, a different game from the same seed (every seed's game changed with this version).
- 0.106: fixes - (1) dungeon shuffle "no deal passed the logic check": a second check (Zelda with the trades left out, every spot reached) threw out deals a trade made whole; now the logic's own answer, trades in (a trade counts once its wanted quest item can be had): a deal fails only on a spot out of reach or Zelda not reached. (2) Shuffle Armos: the logic's ROM (rando.hybrid) lacked the Armos table (bank 4 $8CB2), so a cave moved to C5 under an Armos had no way in (Shop D, then what its ring opened). (3) PRG0: the bow upgrade's arrow patch found, not at PRG1's address. 60 random flag sets and every earlier failure build.
- 0.107: fix - enemy drops could not be picked up (0.100 on): the game's drop update (bank 4 $B148) tests Link's, the sword's, the boomerang's and the arrow's touch through the room item's check ($733F, X the drop's slot), and 0.100's RCATCH patch there took slot $13 (the room's item) always. RCATCH now gets the slot and gives it back (+ $80: no touch); the boomerang's catch only for slot $13. Checked on fresh emulator states (the old one held the unpatched WRAM code: the 0.100 checks of this patch had not run it): G6's blue Octoroks' rupees and bombs picked up; a room's key; the upgraded magical boomerang's catch.
- 0.108: fix - garbled monsters in levels with the enemy shuffle and a dungeon shuffle: the game the dungeon plan reads (base0) had the enemy shuffle in it, so the plan's rooms held monsters already dealt (overworld Moblins, Lynels, Tektites in levels), and the final build's deal took those for overworld monsters and drew the overworld group's (seed 685395509: Darknuts, Wizzrobes) in levels that load none of their pictures. base0 is built without it now. Seed 685395509 (E4F): before, 11 level rooms with Darknuts and Wizzrobes; now none, and Level 1's Lynels and Moblins drawn right in the emulator. Seeds with the enemy shuffle and a dungeon shuffle play differently from this version.
- 0.109: random shapes - far fewer empty rooms: after the level's first quest monster groups (once each), its groups again at random into random empty rooms until at most a tenth of its rooms are empty (shapes.EMPTY_SHARE; was 35-40% empty, the first quest about 8%; now about 12% - way-in rooms and rooms no group fits stay empty). 24 random shapes builds pass.
- 0.110: (1) random shapes fill as ZORA's shapes do (owner 2026-12-15, lag in mind): after the bosses and the level's own first quest groups (once each), every other empty room a group drawn evenly from the first quest groups of the levels sharing its sprite set (A 1, 2, 7; B 3, 5, 8; C 4, 6, 9), redrawn while the room cannot hold it, a drawn group's count at most 6 (FILL_MAX: the 8s to 6) - only the ways in stay empty (was 35-40% empty; 0.109's tenth replaced). (2) fix - the item counter read grid 1's room memory ($06FF) always; now the level's own (its info pointer $6BAF/$6BB0: $06FF, $077F, $6212, $6292), so a level in grids 2-4 (any shuffled one) counts right. Checked in the emulator, seed 1486199974 (E4F): a pickup counted in a level of each grid.
- 0.111: random shapes' sizes (owner 2026-12-15): three shapes 15-25 rooms, two 20-30, two 25-35, two 30-60 (was 15-30 x3, 25-40 x3, 35-50 x2, 40-64 x1); the biggest three still levels 7-9, then 5-6, 3-4, 1-2. 32 random shapes builds pass.
- 0.112: random shapes' sizes (owner 2026-12-15): three shapes 15-30 rooms, three 20-35, three 30-60. Fix (smaller levels: "no deal passed the logic check" - a room item that cannot stand had no empty room left to move to): the minor items' deal (keys first) leaves two fifths of a level's empty item rooms empty (shapes.MINOR_RESERVE); leftover bombs and rupees are left out (none in the seeds checked: all 45 keys, 23 bombs, 17 rupees placed). 40 random flag sets with random shapes build.
- 0.113: progressive arrows (owner 2026-12-16): both arrow items (codes 8, 9) are the next arrows - DRAW sets their level (WRAM $72C8 + 8, + 9: what taking one gives, and its picture's palette) to Link's arrows + 1, at most silver; the logic takes the first arrow item reached as wood, the second as silver (Ganon wants both); spoiler: "Arrows (progressive)". Emulator: a silver item with no arrows gave wood (drawn wood), then either gave silver (drawn silver); silver never drops back. 24 random flag sets build.
- 0.114: progressive rings, candles, boomerangs (owner 2026-12-16) - rings ($0662) and candles ($065B) as the arrows (DRAW: both codes' level, WRAM $72C8, the next one); boomerangs (own slots $0674, $0675): both codes' slot (WRAM $72A4 + $1D, + $1E: where taking one goes and its picture) the magical boomerang's once Link has the boomerang. Logic: rando.PROGRESSIVE - the first of a kind reached the lower, the second the higher. Spoiler: "Candle Upgrade (...)", "Arrow Upgrade (...)" as rings and boomerangs. Emulator: each pair lower first, then higher, never back. 24 random flag sets build.
- 0.115: ring DEF multiplies (owner 2026-12-16): the blue ring DEF x 2, the red x 2.5 (rounded down), the upgrade woman's red ring x 3 (was +15 / +30 / +60); then the magic shield +5, the necklace x 2, at most 255.
- 0.116: luck and critical hits (owner 2026-12-16; z1rpg.luck): a hidden luck stat (save RAM $650E, saved copy $650F) - a new file the seed's 1-5, + the seed's 0-1 a level, + 1 a quest item traded, + 10 while the letter is held (not after the potion shop); no old men. A sword's or a rod's stab is a critical hit (x 2, at most 255) when a random byte < luck x 2.5 (~1% a point); the blood sword heals 10% of the hit as dealt. Drops: each drop class's chance + luck x 2 / 256. The spoiler shows the start's luck and its gains. A start or continue (game over, Up+A): HP half max HP, at least 50, at most max HP (was max HP at most 48).
- 0.117: rod damage (owner 2026-12-16): a rod's shot 16 (32 with the book) + INT x LV / 4, rounded down; a rod's stab 16 + (STR + INT) / 2 (book or not; WRAM $7D6D, was the game's 32); at most 255.
- 0.118: a dungeon deal the logic check fails on a needed level item out of reach (behind itself or a chain of such - seed 1620998280 shapes + extra: the bow in Level 6's cellar past a Red Gohma) swaps that item with the shops' pool items in order (shop D's two, C's, B's, A's), then the Armos' item, and checks again before throwing the deal out (owner 2026-12-16; dshuffle._swap_fix); a level item swapped into a shop costs its base price (z1rpg.rando's PRICES, the bow 100), then the seed's +-20%.
- 0.119: fix (seed 414405961 E4F) the letter lying in a cave or room was drawn as the quest item in use (the two share the letter's picture entries, WRAM $78DC + $17 / $72EC + $0F): while the room's item ($AB) or a cave's ware ($0422-$0424) is the letter, DRAW keeps the letter's own picture there (the B box shows the letter meanwhile).
- 0.120: the wood sword cave's and the letter cave's words by what each holds, picked when the seed is made (owner 2026-12-16; z1rpg.cavequote): the owner's line per item; quest items "FOR <MP> MP THIS WILL <power>"; a map "LEVEL n IS AT <screen>"; a compass "LEVEL n HAS k ITEMS" (the item counter's total); the book's words not the owner's yet. In the spoiler.
- 0.121: the logic counts a level's map and compass as needed for it (owner 2026-12-16): its triforce counts only once both are had, Zelda once Level 9's are - no map or compass behind its own level's triforce (Level 9, a sword cave wanting that many pieces, an item behind them). The game itself unchanged: a level can still be beaten without them.
- 0.122: the overworld submenu shows the maps and compasses Link has (levels 1-9) either side of the triforce: a map and "X n" left, a compass and "X n" right (owner 2026-12-16; z1rpg.counter, stats' DRAW while $E1 is set; tiles $56/$57).
- 0.123: the overworld submenu's map and compass (owner 2026-12-16): the game's own map and compass sprites (the level submenu's, slots $10/$11 - now drawn on the overworld too, the map left of the triforce, the compass right) and below each the levels (1-9) Link has it for (nametable row 26). Replaces 0.122's icons and counts; tiles $56-$59 free again.
- 0.124: the overworld submenu's maps and compasses only with maps and compasses shuffled (owner 2026-12-16; counter.SUBMENU from the plan's mapcomp).
- 0.125: Level 9's old men (owner 2026-12-16; z1rpg.l9hints) - besides the guardian: one says the quarter of Level 9 Ganon is in, one Zelda's (wherever the shuffles put them; quarters of the level as its map shows it, centred - the HUD and the submenu), one the arrows: both in shops / trades / Level 9 / the sword and letter caves their own lines, one in Level 9 "DID YOU FIND THE ARROWS HERE?", else the quarter of Hyrule of an entrance with arrows (the highest level's, else a trade cave's). In the spoiler. Fix: the wood sword / letter caves' map words named a screen with the level's number but no way in.
- 0.126: dungeon rooms' mixed chaos (owner 2026-12-16; --dungeons mixed, the page's last choice; flagset: random shapes + a new last flag, so older codes and seeds keep their meaning): Level 9 rolls first - 1Q: 1Q Level 7 or 9's shape, 2Q: 2Q Level 5, 7 or 9's, else a random shape of 32-60 rooms; then levels 1-8 roll 1Q / 2Q / random (a vanilla level of that quest not yet drawn - one too small for the level's people and stairs not drawn; a random one 15-40 rooms, its own roll). The vanilla shapes go down first (where they were if free, pairs from one vanilla grid together, else moved along their rows or to another grid), then Level 9's random shape, then the others largest first; rooms, doors, monsters, items and extra entrances as random shapes. Three times the deal's tries. The spoiler names each level's shape.
- 0.127: mixed chaos (owner 2026-12-16): Level 9's 1Q roll also 1Q Level 6 or 8 (6, 7, 8 or 9); a vanilla shape's way in a random room of it with none of its rooms south (was its vanilla way in).
- 0.128: Level 9's guardian says "USUALLY I'M NOT HERE. MOST WAIT UNTIL THEY HAVE 8 TRIFORCES." (owner 2026-12-16; the owner's words but "TO COME HERE" - three rows of 24; l9hints.NINE_PIECES for a later triforce requirement flag).
- 0.129: with Shuffle Armos and the overworld shuffle, the caves under the Armos (C5, D5, D14, E15, B13 - all but the item's) join the entrance shuffle (owner 2026-12-16; ZORA enrols them too). Checked: a level under an Armos is entered by its stairs.
- 0.130: fix (owner 2026-12-16) Bubbles hit Link for 1 HP: a hit worth 0 (the game's damage 0 - Bubbles only stop the sword) does nothing (it was made a tenth of itself, at least 1).
- 0.131: internal changes (level loads; the free run of bank 6 mapped in z1rpg.space).
- 0.132: the horseshoe (owner 2026-12-16): with random shapes or mixed chaos, one random level gets a hidden room (off its map, as 1Q Level 4's rupee room): black, no enemies, a horseshoe (item $40, the blue items' colors) - taken, luck + 10 (at most 255). Its way in a wall of one of the level's rooms, 50/50 a wall to bomb or to walk through. Drawn in z1rpg.mapcomp's second number slot while Link is in the room (no spare tiles). The game's own shapes have no free square: no horseshoe.
- 0.133: fix the game freezing as Ganon drops the Triforce of Power (since 0.037): the XP hook on his death took the RTS at bank 4 $AD94 too, the end of the routine's other branch; now only his INC goes.
- 0.134: progressive items held up (a cave's, a shop's, any lift) show what was taken, not the level after it: DRAW leaves the arrow/ring/candle/boomerang pictures alone while the lift timer ($0506) runs, and the swords' pictures go by DTIER (the tier, kept during a lift). Also: the submenu's map (slots $11, $13) drawn with its own picture - it shared the letter's entry, so it showed the quest item in use.
- 0.135: Level 9's triforce guardian (random shapes, mixed chaos) stands directly north of the way in (his section's, Ganon's with more than one): placed there with the people (shapes), or moved there after the doors; his room's other doors (up to 3) are shutters, opened when he is gone (ALL_DEAD: the game leaves him out once Link has the 8 triforces).
- 0.136: every boss damage of 64 and more (no other enemy reaches 64) x 0.85, rounded (owner 2026-12-17): blue Lanmola 64 -> 54, Patra 65 -> 55, blue Gohma 75 -> 64, Ganon 98 -> 83; fireballs unchanged.
- 0.137: blade traps hit for 25 (owner 2026-12-17; were 31).
- 0.138: sword beams cost no MP (owner 2026-12-17): the blood sword's swing at full HP (the beam's) is free - its heal not armed then (nothing to heal).
- 0.139: the blood sword looks the same everywhere (owner 2026-12-17, pick B): the red palette (2) with its pictures redrawn - blade red, hilt orange - z1rpg.blood writes the sword tiles ($20/$21, $82-$85, $48/$49) in z1rpg.mapcomp refresh's spare turn (the game's back below tier 5); was the monsters' palette 3, which every level sets its own way.
- 0.140 (owner 2026-12-17): two dungeon flags (the flagset's last two digits; off keeps old codes and seeds): "compass shows item count" (on: the HUD item count once Link has the level's compass; off, the default: no count) and "map needed to show level number" (on: LEVEL-N only with the map; off, the default: always) - each off/on/random. Extra dungeon entrances moved to the Dungeons tab, under the dungeon rooms. Candle flames burn Link again (base 1 HP - the candle boost works); the book's flames never (FLAMEBK: the slot's flame the book's). The magnifying lens costs 5 MP (was 20; its cave words say so), its upgrade makes it free. The pay hint caves may say "DID YOU FIND THE LUCK HORSESHOE IN LEVEL N?" (in a quarter of the horseshoe seeds' hint pools), always at 75 rupees.
- 0.141: the recorder (owner 2026-12-17: it took Link to D1 and B12, second quest screens): a level with extra entrances warps only among its first quest ways in (gambit.overworld.ways_in); every warp sets Link down where he can stand and walk to the entrance (rando.recorder_safe: the Gambitomizer's fix_recorder rows).
- 0.141 (also): RETRY erased the save file (since 0.134): stats' DTIER sat on $6512, file 1's active flag - the menu erases an inactive file. DTIER and z1rpg.abilities' FLAMEBK (0.140; was on file 1's saved items, $601A) moved to $608F-$6091 (file 3's items' last bytes; z1rpg.mapcomp's helpers 3 end before them); z1rpg.blood's tile counter ($6513, file 2's flag) dropped - the tile from TOGGLE. save.py lists the save RAM that is not free.
- 0.142: Level 9's way in (random shapes, mixed chaos; the guardian's section) has only its north door, open, into the guardian's room (owner 2026-12-17): east and west walled up on both sides; rooms cut off by that get a wall opened to the reached ones (a shutter on the guardian's room; never a person's north), else Retry.
- 0.143: the page (owner 2026-12-17): "Dungeon" (1Q dungeons / random shapes / mixed chaos) and below it "Dungeon room shuffle" (off / within own dungeon / across all dungeons; the shapes always across) in place of "Dungeon rooms" - the same flagset; every tooltip short. Fix: a pasted flagset with mixed chaos showed random shapes (0.140: the chaos flag no longer last).
- 0.144: fix (since 0.016): a level with no major items (its total 0) with its compass ran the item counter's loop 256 times every other frame - lag, and a wrong count; now 0/0.
- 0.145: lag (owner 2026-12-17: lag tests against the vanilla game) - a flame's damage (z1rpg.abilities' CDMG) was worked out at the start of the flame/bomb hit check, which the game runs for every monster and both flame slots every frame (~1000 cycles a frame in a full room): now at the hit only (WRAM $7D18's JSR $7C16, through z1rpg.banksafe's CD). The HUD's numbers (stats' DEC5): 8-bit values by registers (the 16-bit subtraction loop ran up to ~45 times a number). Lag frames over 298 rooms and screens of a default seed: 3502 -> 1727 (vanilla 449).
- 0.146: lag (owner 2026-12-17: the HUD drawn only when a number changes) - each stat row drawn only when its signature (stats' RSIG: its numbers; DEF as shown; the roar) changed, the weapons' numbers (melee, beam, rod stab, wand shot) only when TIER/STR/INT/LV/WSEL/the book changed (WSIG); every 4th call one row redrawn anyway, every 32nd the weapons, and all on a change of the game's mode ($12) - the top of the screen repainted. RAM: $0156-$0161 (the stack page's unused bottom). Lag frames, the default seed's 298 rooms: 1727 -> 1260 (vanilla 449).
- 0.147: the Rope gives 2 XP (was 3; owner 2026-12-17).
- 0.148: lag (owner 2026-12-17) - the quest item upkeep only when what it reads changes (stats' QSIG); the counter's and the level name's records only when what they show changes (MSIG: level, maps, compasses, submenu, room, its item taken); the HUD rows looked at two a call; the room item's touch is the game's own unless the boomerang upgrade or the bonus needs RCATCH (a gate call every frame an item lay); FD skips PV for $14-$1C (keys, maps, compasses, rupees, hearts, triforces). Lag frames, the default seed's 298 rooms: 1260 -> 856 (vanilla 449).
- 0.149: the upgrade woman says what her upgrade does (owner 2026-12-17: "BRING ME THE RAFT AND I'LL ENCHANT IT WITH ALL THE MAPS." and the like; z1rpg.upgrade's SAYS).
- 0.150: lag - the quest upkeep's signature reads slot 1 and the cave wares only on the overworld (in a level they change every frame: it ran every call); the blood sword's tile refresh only at tier 5.
- Tracker (owner 2026-12-17): the Z1RPG Tracker for Windows (BETA, desktop/Z1RPGTracker; C# .NET 4.8, one .exe): the levels (beaten, triforce, map, compass, five boxes for what each held), the inventory (progressive weapons stick to blood sword, rods, quest items, red bomb upgrade), the five trades (what each gives, done), the upgrade woman (her item, bought), the horseshoe, the overworld (each screen's cave, trade or level; checked), a level's rooms, timer, notes; saved in %APPDATA%\Z1RPGTracker. Built by .github/workflows/tracker-app.yml (release tracker-app from main); the page's download link. Pictures: scripts/gen_tracker_img.py.
- 0.151: enemy damage rolled once per seed in the owner's ranges (owner 2026-12-17: Gels, Keese, Octoroks 1-3 ... Ganon 60-85; shots and boss fireballs too; z1rpg.damage), the seed's values in the spoiler.
- 0.152: XP (owner 2026-12-17): blue Lynel 11, Dodongo 25, blue Lanmola 35; Moldorm and the Lanmolas give XP once the last part dies (as Digdogger); XP rolled once per seed around each base - normal enemies 1-8 +/- 1 (at least 1), 9-15 +/- 2, Moldorm and Lanmolas +/- 5, Dodongo to the two-headed Gleeok +/- 15, the three- and four-headed +/- 25 (Patra, Ganon kept); in the spoiler.
- Tracker (owner 2026-12-17): heart and map/compass shuffle dropdowns; each level's boxes as the game's - heart container (click when taken), floor items (levels 1 2 5 6 7), stair items (one, two in 8 and 9); hearts inside: the heart box a floor box, the last empty one the heart; anywhere: floor boxes; maps/compasses: two more floor boxes each, in the picker (anywhere: then which level, each once); a picture box of the major items left (progressive ones as a silhouette with P and how many left; one heart, nine with hearts shuffled).
- Tracker (owner 2026-12-17): the level board 8 x 8 under LEVEL-N; thin doors between rooms (click: open, locked, bomb, shutter, wall, walk through; right click unknown); mouse wheel up a room's monsters, down its item (pictures of the monsters from the game, img/en_*.png).
- Tracker (owner 2026-12-17): the board shows the level's column (number, triforce, map, compass, found boxes) beside its rooms - the same marks as the levels' panel's.
- Tracker (owner 2026-12-17): blockers - three boxes a level (key, bombs, sword, ladder, recorder, bow, bait), three levels a row above the notes.
- Tracker (owner 2026-12-17): shops - 'Shop (A-D, its wares)' opens the four shops, three wares each (the major items left, magic refill, pity heart, small key, bomb pack); OK places the chosen one; the map shows its wares, a major one clicked bought (a check on every screen of that shop) counts in the inventory.
- Tracker (owner 2026-12-17): 'Hidden level numbers' - columns 1-8 lettered A-H with the full set of boxes (a middle click turns one floor / stair); click a letter for its number, its items then move to that level's boxes (mode changes move them too).
- 0.153: fix - a map lying in a room or for sale (the game's $17) showed as the quest item in use (it shares the letter's picture entry; seed 453834874: Level 1's map as the broom): drawn as itself, the letter's picture, while it lies there.
- 0.154: fix - rings now recolor Link's tunic when taken (the progressive ring's level lost the game's class bits, so TakeItem's ring branch - the palette update - never ran).
- 0.155: fix - the recorder's whirlwind to a level at B13 set Link down at B12 (it starts a screen west and scrolls east; the Lost Hills sent it back): the mazes' check is skipped while the whirlwind carries Link (seed 1408982864, 5Q4F).
- 0.155: fix - the four any road screens' rocks (B14, C4, E10, H10) move every visit, as in the game (once found, H10's diamond kept its stairs boxed in and the rock fixed).
- 0.156: tracker - an "Extra entrances" check box: on, a level can be marked on more than one overworld screen.
- 0.157: tracker - the dungeon board: the first room is the way in (dark, neon blue edge, a green arrow from below), the rest light blue with a neon blue edge, clicked again lit up; right click a room picks its look (the way in, plain, push block, moats, chutes, stairs 1-8 two rooms each, item stairs, X removes it); doors: click open, right click wall, middle click key door, the wheel bombed / shutter / walk through.
- 0.157: tracker - room pictures drawn from the game's layouts (T, lava, chevy moats as the rooms are); a circle moat added.
- 0.157: tracker - the white and magical sword caves become one "Triforce cave" spot (how many triforces, then its item; a triforce with its number beside the item); the Armos spot picks its item the same way; the coast: click picks its item, then click got it, right click seen (grey), middle click change.
- 0.157: tracker - the overworld picker is icons (levels, any roads 1-4 once each, door repair, money game, trade, triforce cave, potion shop, wood sword / letter cave, secrets, hint, enchanter woman, take any, shop, Armos); trades on the map: what they want > their prize (click traded: the wanted item leaves the inventory, the prize checked; right click seen); the enchanter woman on the map with her item, a check once enchanted.
- 0.158: shop B (the key / blue candle shop) sells the blue potion (60 rupees, +-20%) in place of the mini potion; potions, the triforce and fairies refill HP and MP to full (fairies were HP + 50). Tracker: the blue potion as a shop ware.
- 0.159: a fairy heals HP + 50 and MP + 50 (not full).
- 0.160: mixed chaos Level 9 - any 1Q or 2Q level; a small one (1Q 1-5, 2Q 1-4, 6) takes a partner: a small shape that fits beside it (8 columns, not touching, the shorter slid up or down) or a random shape making 30-60 rooms; its way in a room with one north (the guardian) that leaves its piece whole; the guardian's section reached within the way in's own piece (fixes multi-piece Level 9s).
- 0.160: the manual (web/manual.html, made by scripts/gen_manual.py), linked from the page (opens in a new window).
- 0.161: fix - the last bomb thrown moved B to the quest item in the same frame, and that press fired its power (now: the quest slot must have been in use before the press); fix - a shop's letter showed as the quest item in use (its ware's flag bits masked). Seed 1878101329, 1JVB.
- 0.162: Ganon (owner 2026-12-18): health 500-999, body 150-200, fireball 50-100, XP his base x 5 (1275) - none use the triforce multiplier; his hits do at least 20% (was 10%). Enemy health of $F0 or more halved once more. Manual updated.
- 0.163 (owner 2026-12-18): every 10 INT takes 1 MP off every MP cost (rods, candles, magical boomerang, quest items, the blood sword; at least 1, free stays free) and adds 1 MP back a room; the lens 10 MP; the blood sword costs MP and heals only on a critical hit. Manual and item guide updated.
- 0.164: the blood sword's critical-hit heal costs 10 MP (was 2), less INT / 10.
- 0.165 (owner 2026-12-18): 2Q dungeons (z1rpg.secondq; flag secondq, the page's Dungeon box): the second quest's levels, Levels 1-2 moved to grid 1 on the same squares; new item cellars under push blocks in Level 1's $57 (the pineapple) and Level 2's $55 (the blue stick); floor drops in Level 6's $23 (the necklace) and Level 8's $3E (the broom); the lens in the book's cellar; the wooden arrows in Level 1's $78; ten stat old men (five new rooms); Level 9's hint man rolled from three; shops and trades take the displaced items. Labels swap 2-3, 4-5, 7-8 (HUD, map digits, submenu, hints, spoiler). The logic lets Link past a stat old man.
- 0.166 (owner 2026-12-18): 2Q dungeons' muggers - 0-3 a seed, each in a level 1-9 (5 and 8 hold two; in 9 the hint man's room): "A SACRIFICE IS REQUIRED TO PASS!", three stat losses (the boosts' ranges) shown as prices with a minus (cave flags: amounts negative, prices shown, nothing paid) - no rupee or x on his row, his boosts' plus tiles blanked in CHR RAM while his offer stands (letters only); taking one takes the stat away (at least 1; max HP / MP lower HP / MP) and opens his shutters (money or life trigger). Spoiler lists them; manual updated.
- 0.167 (owner 2026-12-19): 2Q dungeons' room shuffle (z1rpg.q2shuffle; dungeon rooms within / full with secondq): the 2Q shapes kept; stair rooms one pile, the rest another (full: shared, drawn by monster families; each level keeps its way in, people, hungry Goriya; 9 its guardian north of the way in, Zelda over Ganon unless Ganon and Zelda shuffle); levels dealt 9, 7, 6, 4, 8, 3, 1, 2, 5; items dealt per level (full) as 1Q's full shuffle; walls the random shapes way plus 2Q's walk-throughs, one-way walk-throughs, one-way shutters, open-into-solid within each level's 2Q caps; muggers' shutters; random stairs to cellars, two-way transports in pairs, one-way transports to random plain rooms (_access: the arrival room only).
- 0.168 (owner 2026-12-19): 2Q dungeons' monsters as the second quest's: Ropes flash and have the red Lynel's health and the blue Moblin's XP (their damage their own); Stalfos throw swords (the quest tests at bank 4 $934D / $938D take the second quest's way), a Stalfos' sword the red Lynel's x 0.8. Bubbles: a monster mix with red bubbles always has a blue one (the game's mixes do; checked).
- 0.169 (owner 2026-12-19): the dungeon logic flag (dlogic: default / 1q / 2q / random, one roll a seed; build resolves options "q2"; dshuffle.is_2q = the logic, type_2q = the shapes). Other-quest logic in vanilla shapes: z1rpg.shapes.make with the shapes given (secondq.vanilla_geo: same squares, spread over the four grids - 1Q 1-3/7-8/4-6/9, 2Q 1-2/3-4/5-6/7-9; touching rooms per segment, segments joined by transports), q2 (2Q content: per-level stair counts with one-way transports to random plain rooms; q2shuffle's walls in shapes mode), within (rooms off: each level's own rooms). Random shapes and mixed chaos with 2Q logic: 2Q content too. Old men never where their north is the only way between parts of a shape. Web: the Dungeon logic box.
- 0.170: fix - 2Q dungeons with rooms shuffled (0.167-0.169): Level 9's guardian could be walked around (the way in's side doors, his own solid north): now the way in's only way on is north through his room - its east and west solid, its north open - and his other doors shutters that open when he is gone. Seed 2045870962. The page: an option that can't go with the others (extra entrances, any roads, the 2Q box with shapes) is set off and counts as off in the flags.
- 0.171: the page - the flags code follows the boxes always (typing can't stay on after a code is put in; the Dungeon and room shuffle boxes, and leaving the code box, show the boxes' code); picking 2Q dungeons after random shapes kept the 2Q box off (the two boxes now change together). Seed 2045870962 showed C70F (random shapes) while the boxes said 2Q dungeons, across all dungeons.
- 0.172 (owner 2026-12-19): 2Q logic - shop C sells bait in place of its pity heart (not a pool slot: bought again and again) for the second hungry Goriya.
- 0.173 (owner 2026-12-19): the dungeon logic flag's vanilla shapes - a shape's pieces split by its vanilla walls (was: touching rooms), so 1Q Level 5's halves (and the like) are joined by a transport, as vanilla; a shape's pieces joined by the level's own two-way transports first (only pieces left over get one more; the pieces capped by the 10 stairways - the smallest joins a neighbor). Shapes, 2Q-logic shapes (and the 2Q room shuffle): a part cut off once the walls are up - one end of a two-way transport trades rooms with a room there (everything in them moves, the doors stay; a shutter the moved room can't have opens), kept if it reaches more rooms; then a bomb wall (2Q logic: a walk-through wall while the level allows one) into it (was: an open door); a room walled in on every side gets a bomb wall. People may have rooms north (was: never where their north was the only way on); a mugger may have a door north. Mixed chaos: a level's fewest rooms count its floor items (2Q logic's counts with 2Q logic: 9 14, 7 22, 8 18); Level 9 alone at least 15 rooms, else a partner shape. Tracker: a 2Q dungeon logic box (the levels' floor / stair boxes as 2Q logic has them, by the number each level shows); placing a level on the overworld shows its rooms, and without extra entrances a placed level isn't offered again; rooms a grey base with a light edge (seen dark, cleared light; none yet dark with a dim blue edge); old man room, mugger and bait block room types; the overworld outlines (neon blue) only screens the items open (bombs, candle, power bracelet, recorder, raft); a run starts with the wood stick.
- 0.174 (owner 2026-12-19): every level keeps its own quest's transports - a shape's pieces are joined by the level's own two-way transports; with more pieces than those, a piece that touches another side to side becomes one with it (the walls join them), and only a piece touching none of the rest gets a transport of its own (random shapes' parts, mixed chaos's two-shape levels, a vanilla shape's separate part). Fix (0.173): merging pieces could fail on the list's order (IndexError); a repair door never goes into a narrow stair room's east (its stairs block it - a stairway couldn't be walked out of). An old man whose north is the only way on (and no transport to move) trades rooms with a plain room in reach (everything in them moves, the doors stay). Mixed chaos with 2Q logic: Level 9 under 20 rooms, 7 under 25 and 8 under 22 take a partner shape (another small vanilla shape beside it, or a random one), as Level 9's small shapes do.
- 0.175 (owner 2026-12-19): transports, made plain - every level has its own quest's transports (2Q logic's Level 2 none: its one only reached its separate part); a shape's every part past the first (a part touching no other side to side - random shapes, mixed chaos, a vanilla shape's) gets a transport of its own on top. The dungeon logic flag's vanilla shapes split into parts by touching again (0.173-0.174: by their walls; a level's own transports no longer join the parts).
