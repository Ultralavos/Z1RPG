"""Small changes to the game's own data (owner 2026-12-14).

  items      Level 1's bow (grid 1's cellar $7F) and Level 6's wand - the Ice Rod (cellar $75) trade places; so do
             Level 1's boomerang (the Goriyas' room $44) and Level 8's book (grid 2's cellar $6F). The level blocks'
             fifth table (bank 6 $8900: grid 1, $8C00: grid 2): a room's item, its low 5 bits.
             Then (owner 2026-12-14) Level 2's magical boomerang -> a sword (the blue stick), the wood sword cave's
             sword -> the boomerang; (owner 2026-12-28) Level 9's red ring -> a sword, Level 1's $44 and Level 8's
             $6F placeholders for z1rpg.roomext's broom and lens.
  room       (owner 2026-12-15: Level 1's Wallmaster room south of Aquamentus, $45, is the grid room again - its
             double moat of 2026-12-14 undone)
  sword caves (owner 2026-12-14) the white and magical sword caves' swords want the seed's triforce pieces (3-5 /
             6-8), not hearts (owner 2026-12-21: the caves in their own places again, A11 and C2).
  shops      (owner 2026-12-14) the shield / bombs / arrows and shield / key / blue candle shops: the shield becomes
             the mini potion (5 rupees); the shield / bait / heart shops: the bait becomes bombs (20 rupees).
  take any   (owner 2026-12-14) the take-any caves' empty middle: the MP up (z1rpg.quest's MP_UP: max MP + 15).
  fast text  a person's words come faster (bank 1 $881C: LDA #$06 / STA $29, the letters' wait: TEXT_WAIT - owner
             2026-12-14: ZORA's fast text, 2).
  no beep    (owner 2026-12-14) no low-health beep.
"""
from . import rom as R

NAME_SINK = 0x6010                      # (save RAM: file 2's name, free) where the level's number goes, unseen
TEXT_WAIT = 0x02                        # (owner 2026-12-14) ZORA's fast text speed (was 0: a letter a frame)
GRID1, GRID2 = 0x8700, 0x8A00           # bank 6: the first quest's level blocks (six 128-byte tables each)
ITEM_SWAPS = ((GRID1, 0x7F, 0x0A, GRID1, 0x75, 0x10),       # Level 1's bow <-> Level 6's wand (the Ice Rod)
              (GRID1, 0x44, 0x1D, GRID2, 0x6F, 0x11))       # Level 1's boomerang <-> Level 8's book
# (owner 2026-12-14) then: Level 2's magical boomerang (grid 1's $4F) becomes a sword (item 1, the next tier: the
# blue stick after the stick); Level 8's boomerang (grid 2's $6F, from the swap above) the magical boomerang; the wood
# sword cave's sword (the overworld block's cave wares, bank 6 $8600: cave 0's middle) the boomerang
# (owner 2026-12-28) Level 8's book cellar keeps the swap's boomerang as z1rpg.roomext's placeholder (the lens); Level
# 1's $44 the book as its placeholder (the broom); Level 9's red ring cellar (grid 2's $00) a sword
ITEM_SETS = ((GRID1, 0x4F, 0x1E, 0x01), (GRID1, 0x44, 0x11, 0x1D), (GRID2, 0x00, 0x13, 0x01))
SWORD_CAVE_WARE, SWORD, BOOMERANG = 0x8601, 0x01, 0x1D
# (owner 2026-12-14) the white / magical sword caves (owner 2026-12-21: no longer moved onto F15's and E7's shops);
# their swords' check (bank 1 $88FC: Y $40 / $B0 against the hearts, $066F) asks
# for triforce pieces instead (TCHK: the seed's - owner 2026-12-14: 3-5 for the white sword cave's person $6C,
# else 6-8)
SWORD_SHOPS = ()                       # (owner 2026-12-21: none - the sword caves back at A11 and C2)
LEVEL_BLOCK_DEST = 0x8480
# (owner 2026-12-14) shops (the cave wares, bank 6 $8600 + 3 x (dest - $10); prices + $3C): the shield / bombs /
# arrows shops and the shield / key / blue candle shops sell the mini potion (z1rpg.drops: MP + MINI_MP) for 5
# rupees in place of the shield (0.158, owner 2026-12-18: shop B - the key / blue candle one - the blue potion, 60
# rupees); the shield / bait / heart shops sell bombs (20 rupees) in place of the bait
WARES = 0x8600
# (owner 2026-12-28) and their majors: shop A's arrows the boomerang, shop C's magic shield the book, shop D's blue
# ring a sword (prices: z1rpg.economy's spread of rando's)
SHOP_SETS = ((0x1D, 0, 0x1C, 0x2A, 5), (0x1E, 0, 0x1C, 0x1F, 60), (0x1F, 1, 0x04, 0x00, 20),
             (0x1D, 2, 0x08, 0x1D, 75), (0x1F, 0, 0x1C, 0x11, 150), (0x20, 1, 0x12, 0x01, 225))   # (dest, slot, was, now, price)
# (owner 2026-12-14) Level 5's hidden old man (grid 1's $15, behind a bomb wall north of $25, off the map) is gone:
# $25's north wall solid; his room's slot becomes Level 2's item cellar holding the necklace (z1rpg.roomext's EXTRA:
# the quest reward code, z1rpg.trade's tq tables naming it), reached by a push block in Level 2's $5E (the five
# pairs room: its block - the left of the middle pair, pushed up - on, its trigger the block's stairs, the
# ringleader's gone; the stairs show in the top right corner, where Link comes back out: x 13, y 5). Level 2's stairway list gets the cellar.
CELLAR, CELLAR_FROM, CELLAR_EXIT, CELLAR_LEVEL = 0x15, 0x5E, 0xD5, 2
BOMB_WALL_ROOM = 0x25
# (owner 2026-12-14) Level 5's room south of Digdogger ($34, the Gibdos): clearing it drops the red bomb upgrade
# (z1rpg.roomext's EXTRA; its trigger all dead + item - its shutter north still opens)
RED_BOMB_ROOM = 0x34
# (owner 2026-12-14) Level 6's three-headed Gleeok ($18): its death drops the hibiscus (z1rpg.roomext's EXTRA, the
# quest reward code; z1rpg.trade's FLOOR_QUEST names it; its shutters still open)
HIBISCUS_ROOM = 0x18
# (owner 2026-12-14) Level 7's triple Digdogger room before the hungry Goriya's (grid 2's $39): its clearing drops
# the magnifying lens (z1rpg.roomext's EXTRA, the quest reward code; z1rpg.trade's FLOOR_QUEST)
LENS_ROOM = 0x39
LEVEL_INFO = 0x9300                     # bank 6: each level's information, $FC bytes (stairways at + $34)


def blank_name(rom: bytearray) -> None:
    """The game's LEVEL-N record blank and its number's store sunk (z1rpg.counter writes the name; RPG off: when
    z1rpg.hudv does - owner 2026-12-20, no number showing as a level loads)."""
    c = R.find(rom, 6, bytes.fromhex("204207150e1f0e156200ff"), "tweaks: the level's name")
    R.put(rom, 6, c + 3, bytes([0x24] * 7))
    c = R.find(rom, 5, bytes.fromhex("adb16bf0eb8d2568"), "tweaks: the level's number")
    R.patch(rom, 5, c + 5, bytes.fromhex("8d2568"), bytes([0x8D, NAME_SINK & 0xFF, NAME_SINK >> 8]),
            "tweaks: the level's number")


def apply(rom: bytearray, pieces=(4, 8)) -> None:
    t5 = lambda g, room: R.off(6, g + 4 * 0x80 + room)
    for ga, ra, ia, gb, rb, ib in ITEM_SWAPS:
        a, b = t5(ga, ra), t5(gb, rb)
        assert rom[a] & 0x1F == ia and rom[b] & 0x1F == ib, "tweaks: the items' rooms"
        rom[a] = (rom[a] & 0xE0) | ib
        rom[b] = (rom[b] & 0xE0) | ia
    for g, room, was, now in ITEM_SETS:
        o = t5(g, room)
        assert rom[o] & 0x1F == was, "tweaks: an item's room"
        rom[o] = (rom[o] & 0xE0) | now
    o = R.off(6, SWORD_CAVE_WARE)
    assert rom[o] & 0x3F == SWORD, "tweaks: the wood sword cave"
    rom[o] = (rom[o] & 0xC0) | BOOMERANG
    tb = lambda t, room: R.off(6, GRID1 + t * 0x80 + room)
    assert rom[tb(0, BOMB_WALL_ROOM)] >> 5 == 4, "tweaks: Level 5's bomb wall"
    rom[tb(0, BOMB_WALL_ROOM)] = (1 << 5) | (rom[tb(0, BOMB_WALL_ROOM)] & 0x1F)
    assert rom[tb(3, CELLAR_FROM)] & 0x7F == 0x1F, "tweaks: Level 2's five pairs room"
    rom[tb(3, CELLAR_FROM)] |= 0x40                                            # (the block)
    rom[tb(5, CELLAR_FROM)] = (rom[tb(5, CELLAR_FROM)] & 0xF8) | 5             # (BLOCK_STAIRS)
    assert rom[tb(2, CELLAR)] & 0x3F == 0x0D, "tweaks: Level 5's hidden old man"
    for t, v in enumerate((CELLAR_FROM, CELLAR_FROM, CELLAR_EXIT, 0x3F, 0x1D, 0x00)):   # (item: a placeholder)
        rom[tb(t, CELLAR)] = v
    o = R.off(6, LEVEL_INFO + CELLAR_LEVEL * 0xFC + 0x34)
    k = bytes(rom[o:o + 10]).index(0xFF)
    rom[o + k] = CELLAR
    assert rom[tb(5, RED_BOMB_ROOM)] & 0x07 == 1 and rom[tb(4, RED_BOMB_ROOM)] & 0x1F == 0x03, "tweaks: Level 5's $34"
    rom[tb(5, RED_BOMB_ROOM)] = (rom[tb(5, RED_BOMB_ROOM)] & 0xF8) | 7                 # (ALL_DEAD_ITEM)
    rom[tb(4, RED_BOMB_ROOM)] = (rom[tb(4, RED_BOMB_ROOM)] & 0xE0) | 0x1D              # (an item: a placeholder)
    assert rom[tb(5, HIBISCUS_ROOM)] & 0x07 == 1 and rom[tb(4, HIBISCUS_ROOM)] & 0x1F == 0x03, "tweaks: Level 6's $18"
    rom[tb(5, HIBISCUS_ROOM)] = (rom[tb(5, HIBISCUS_ROOM)] & 0xF8) | 7                 # (ALL_DEAD_ITEM)
    rom[tb(4, HIBISCUS_ROOM)] = (rom[tb(4, HIBISCUS_ROOM)] & 0xE0) | 0x1D              # (an item: a placeholder)
    t2b = lambda t, room: R.off(6, GRID2 + t * 0x80 + room)
    assert rom[t2b(5, LENS_ROOM)] & 0x07 == 0 and rom[t2b(4, LENS_ROOM)] & 0x1F == 0x03, "tweaks: Level 7's $39"
    rom[t2b(5, LENS_ROOM)] = (rom[t2b(5, LENS_ROOM)] & 0xF8) | 7                     # (ALL_DEAD_ITEM)
    rom[t2b(4, LENS_ROOM)] = (rom[t2b(4, LENS_ROOM)] & 0xE0) | 0x1D                  # (an item: a placeholder)
    for dest, slot, was, now, price in SHOP_SETS:
        o = R.off(6, WARES + 3 * (dest - 0x10) + slot)
        assert rom[o] & 0x3F == was, f"tweaks: shop {dest:#x}'s ware"
        rom[o] = (rom[o] & 0xC0) | now
        rom[o + 0x3C] = price
    from .trade import TAKE_ANY, TAKE_ANY_DEST, QREWARD
    for screen in TAKE_ANY:                     # (z1rpg.owquest: the overworld quest's take-any screens)
        assert rom[R.off(6, LEVEL_BLOCK_DEST + screen)] >> 2 == TAKE_ANY_DEST, f"tweaks: screen {screen:#x}'s take-any cave"
    o = R.off(6, WARES + 3 * (TAKE_ANY_DEST - 0x10) + 1)
    assert rom[o] & 0x3F == 0x3F, "tweaks: the take-any caves' middle"
    rom[o] = (rom[o] & 0xC0) | QREWARD
    for screen, was, now in SWORD_SHOPS:
        o = R.off(6, LEVEL_BLOCK_DEST + screen)
        assert rom[o] >> 2 == was, f"tweaks: screen {screen:#x}'s shop"
        rom[o] = (rom[o] & 0x03) | (now << 2)
    from . import space
    from .asm import Asm
    a = Asm(space.next_free(rom, "bank1"))
    a.label("tchk").b(0xA0, 0x00).abs(0xAD, 0x0671)
    a.label("tc_l").b(0x0A).br(0x90, "tc_n").b(0xC8)
    a.label("tc_n").b(0xC9, 0x00).br(0xD0, "tc_l").abs(0xAD, 0x0350).b(0xC9, 0x6C).br(0xF0, "tc_4")
    a.b(0xC0, pieces[1], 0x60)
    a.label("tc_4").b(0xC0, pieces[0], 0x60)
    code = a.final()
    assert space.alloc(rom, "bank1", code) == a.org
    old = bytes.fromhex("a040ad5003c96cf002a0b0cc6f06f003900160")
    c = R.find(rom, 1, old, "tweaks: the swords' check")
    R.patch(rom, 1, c, old, bytes([0x20, a.org & 0xFF, a.org >> 8, 0xB0, len(old) - 5, 0x60]),
            "tweaks: the swords' check")
    c = R.find(rom, 1, bytes.fromhex("a529d05da9068529"), "tweaks: the words' letters")
    R.patch(rom, 1, c + 4, bytes.fromhex("a906"), bytes([0xA9, TEXT_WAIT]), "tweaks: the words' letters")
    # (owner 2026-12-14) the level's name over the minimap stays blank on entering too (z1rpg.counter writes it
    # once Link has the map): the game's record (bank 6 $9D04, copied to WRAM $681C at power-on: $2042, 7 tiles,
    # "LEVEL-" and the number InitMode3 stores at $6825) blank, the number's store (bank 5: STA $6825) to NAME_SINK
    blank_name(rom)
    # (owner 2026-12-21, was 2026-12-14: none) the low-health beep at 10% (0.284; was 5%) of max HP or less (fixed bank: LDA $066F /
    # AND #$0F / BNE - a heart or less - becomes NOP NOP / LDA LOWHP / BEQ: z1rpg.stats' sync sets it); the player's
    # nobeep turns it off
    from .stats import LOWHP
    old = bytes.fromhex("ad6f06290fd008ad04060940")
    c = R.find(rom, 7, old, "tweaks: the low-health beep")
    R.patch(rom, 7, c, old[:7], bytes([0xEA, 0xEA, 0xAD, LOWHP & 0xFF, LOWHP >> 8, 0xF0, 0x08]),
            "tweaks: the low-health beep")
