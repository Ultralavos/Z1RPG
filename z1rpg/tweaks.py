"""Small changes to the game's own data (owner 2026-12-14).

  items      Level 1's bow (grid 1's cellar $7F) and Level 6's wand - the Ice Rod (cellar $75) trade places; so do
             Level 1's boomerang (the Goriyas' room $44) and Level 8's book (grid 2's cellar $6F). The level blocks'
             fifth table (bank 6 $8900: grid 1, $8C00: grid 2): a room's item, its low 5 bits.
             Then (owner 2026-12-14) Level 2's magical boomerang -> a sword (the blue stick), Level 8's boomerang ->
             the magical boomerang, the wood sword cave's sword -> the boomerang.
  room       Level 1's Wallmaster room south of Aquamentus ($45) takes the double moat (owner 2026-12-14: two moats
             across it, one near the top, one near the bottom - layout $19: the fourth table, $8880, its low 6 bits)
             and the water's blue (its inner palette, the second table's low 2 bits: room $23's).
  fast text  a person's words come one letter a frame (bank 1 $881C: LDA #$06 / STA $29, the letters' wait: 0).
"""
from . import rom as R

GRID1, GRID2 = 0x8700, 0x8A00           # bank 6: the first quest's level blocks (six 128-byte tables each)
ITEM_SWAPS = ((GRID1, 0x7F, 0x0A, GRID1, 0x75, 0x10),       # Level 1's bow <-> Level 6's wand (the Ice Rod)
              (GRID1, 0x44, 0x1D, GRID2, 0x6F, 0x11))       # Level 1's boomerang <-> Level 8's book
# (owner 2026-12-14) then: Level 2's magical boomerang (grid 1's $4F) becomes a sword (item 1, the next tier: the
# blue stick after the stick); Level 8's boomerang (grid 2's $6F, from the swap above) the magical boomerang; the wood
# sword cave's sword (the overworld block's cave wares, bank 6 $8600: cave 0's middle) the boomerang
ITEM_SETS = ((GRID1, 0x4F, 0x1E, 0x01), (GRID2, 0x6F, 0x1D, 0x1E))
SWORD_CAVE_WARE, SWORD, BOOMERANG = 0x8601, 0x01, 0x1D
LAYOUT_ROOM, LAYOUT, WATER_ROOM = (GRID1, 0x45), 0x19, (GRID1, 0x23)   # (layout $19: two moats across)


def apply(rom: bytearray) -> None:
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
    t4 = lambda g, room: R.off(6, g + 3 * 0x80 + room)
    to = t4(*LAYOUT_ROOM)
    rom[to] = (rom[to] & 0xC0) | LAYOUT
    t2 = lambda g, room: R.off(6, g + 0x80 + room)                      # (its inner palette: the water's blue)
    to, frm = t2(*LAYOUT_ROOM), t2(*WATER_ROOM)
    rom[to] = (rom[to] & 0xFC) | (rom[frm] & 0x03)
    c = R.find(rom, 1, bytes.fromhex("a529d05da9068529"), "tweaks: the words' letters")
    R.patch(rom, 1, c + 4, bytes.fromhex("a906"), bytes([0xA9, 0x00]), "tweaks: the words' letters")
