"""The item counter (owner 2026-12-14): in a level, once Link has its compass, the HUD row between the rupees and
the keys shows a treasure chest and found/total: the level's major items taken and how many it has. Elsewhere (the
overworld, a level without its compass) the row stays blank.

The chest: Legend of Link's 3Q/4Q counter's (its background tile $4E there), here in the background table's spare
tile $54 - blank and on no screen in every area (not $24, the blank the HUD and the screens draw with). The digits
are the game's ($00-$09), the slash its own in their color (tile $55: stats' $39 is the right side's color 3). The row: nametable $208B-$208E (row 4, columns 11-14),
written by stats' DRAW with its rows (the tile buffer, every other frame).

Major items: the levels' equipment (owner 2026-12-15: not heart containers; not keys, maps, compasses, triforces, bombs, rupees); taken:
the room's flag in the level's room memory (0.110: its grid's) + room, bit $10 (a cellar's too). ROOMS: the first quest's levels as Z1RPG has them (z1rpg.
tweaks' swaps), to be worked out from the dungeons once they are designed. Level 9's compass: $0669 bit 0; levels
1-8: $0667's bit (level - 1).
"""
CHEST_TILE = 0x54
CHEST = bytes.fromhex("0000000018100000007eff00e7e7ff00")      # (3Q/4Q's tile $4E)
SLASH, BLANK = 0x55, 0x24
SLASH_TILE = bytes.fromhex("0102040810204000" "0000000000000000")   # (the digits' color, 1: white here)
PPU = 0x208B
# (owner 2026-12-16) the overworld submenu's map and compass counts: either side of the triforce (row 25)
SUB_MAP, SUB_COMPASS = 0x2800 + 32 * 25 + 5, 0x2800 + 32 * 25 + 24
MAP_TILE, COMPASS_TILE, TIMES = 0x56, 0x57, 0x21       # (spare common background tiles, blank; the HUD's X)
MAP_ART = """
11111111
12222221
12333321
12222221
12333221
12222221
11111111
........"""
COMPASS_ART = """
..1111..
.122221.
12232221
12233221
12223321
.122221.
..1111..
........"""
HEAD = 0x2042                           # the level's name over the minimap
ROOM_FLAGS, TAKEN = 0x06FF, 0x10
MEM_PTR = 0x6BAF                        # the level's room memory (low, high: its info's bytes $31/$32)
# level: rooms holding a major item (Z1RPG 0.016: the first quest's levels with z1rpg.tweaks' swaps)
ROOMS = {1: (0x44, 0x7F),               # book (was the boomerang), Ice Rod (cellar; was the bow)
         2: (0x4F, 0x15),               # a sword (was the magical boomerang), the necklace (cellar)
         3: (0x0F,),                    # raft (cellar)
         4: (0x60,),                    # ladder (cellar)
         5: (0x04, 0x34),               # recorder (cellar), red bomb upgrade
         6: (0x75, 0x18),               # bow (cellar; was the wand), hibiscus (the Gleeok)
         7: (0x4A, 0x39),               # red candle (cellar), magnifying lens (triple Digdogger)
         8: (0x0F, 0x6F),               # magic key, boomerang (cellars; was the book)
         9: (0x00, 0x4F)}               # red ring, silver arrows (cellars)               # red ring, silver arrows (cellars)


def draw(a, buf: int, tmp: int, tmp2: int) -> None:
    """In stats' DRAW, X the tile buffer's next record: the counter's record (4 tiles); X past it."""
    from .stats import CTX, NUML
    a.abs(0x8E, CTX)                                                        # (the record's place)
    a.b(0xA5, 0x10).br(0xF0, "ct_b").b(0xC9, 10).br(0xB0, "ct_b").b(0xAA, 0xE0, 9).br(0xD0, "ct_8")
    a.abs(0xAD, 0x0669).b(0x29, 0x01).br(0xD0, "ct_s").br(0xF0, "ct_b")
    a.label("ct_8").abs(0xBD, "ct_bit").abs(0x2D, 0x0667).br(0xF0, "ct_b")
    a.label("ct_s").abs(0xBC, "ct_ofs").abs(0xBD, "ct_tot").abs(0x8D, tmp).abs(0x8D, NUML).b(0xA9, 0x00).abs(0x8D, tmp2)
    a.label("ct_l").abs(0xB9, "ct_rm").b(0xAA).abs(0x20, "ct_fl").b(0x29, TAKEN).br(0xF0, "ct_n").abs(0xEE, tmp2)
    a.label("ct_n").b(0xC8).abs(0xCE, tmp).br(0xD0, "ct_l")
    a.abs(0xAE, CTX).b(0xA9, CHEST_TILE).abs(0x9D, buf + 3).abs(0xAD, tmp2).abs(0x9D, buf + 4)
    a.b(0xA9, SLASH).abs(0x9D, buf + 5).abs(0xAD, NUML).abs(0x9D, buf + 6).br(0xD0, "ct_h")
    a.label("ct_b").abs(0xAE, CTX).b(0xA9, BLANK).abs(0x9D, buf + 3).abs(0x9D, buf + 4).abs(0x9D, buf + 5).abs(0x9D, buf + 6)
    a.label("ct_h").b(0xA9, PPU >> 8).abs(0x9D, buf).b(0xA9, PPU & 0xFF).abs(0x9D, buf + 1).b(0xA9, 0x04)
    a.abs(0x9D, buf + 2).b(0x8A, 0x18, 0x69, 0x07, 0xAA).abs(0x4C, "ct_e")
    # (0.110) the room's flags in the level's own room memory (its grid's: z1rpg.levels' MEMORY - the level's info
    # pointer, copied to $6BAF/$6BB0): it read grid 1's ($06FF) always, so a level in another grid counted wrong
    from .levels import MEMORY
    m = MEMORY
    assert m[1] >> 8 != m[2] >> 8 and m[3] >> 8 == m[4] >> 8 and m[3] & 0xFF != m[4] & 0xFF
    a.label("ct_fl").abs(0xAD, MEM_PTR + 1).b(0xC9, m[1] >> 8).br(0xD0, "cf_2").abs(0xBD, m[1]).b(0x60)
    a.label("cf_2").b(0xC9, m[2] >> 8).br(0xD0, "cf_3").abs(0xBD, m[2]).b(0x60)
    a.label("cf_3").abs(0xAD, MEM_PTR).b(0xC9, m[3] & 0xFF).br(0xD0, "cf_4").abs(0xBD, m[3]).b(0x60)
    a.label("cf_4").abs(0xBD, m[4]).b(0x60)
    a.label("ct_bit").b(0, *[1 << (lv - 1) for lv in range(1, 9)])
    ofs, rooms = [0], []
    for lv in range(1, 10):
        ofs.append(len(rooms)); rooms += ROOMS[lv]
    a.label("ct_ofs").b(*ofs)
    a.label("ct_tot").b(0, *[len(ROOMS[lv]) for lv in range(1, 10)])
    a.label("ct_rm").b(*rooms)
    a.label("ct_e")
    # (owner 2026-12-14) the level's name over the minimap ("LEVEL-N", nametable $2042-$2048): blank in a level
    # until Link has its map ($0668's bit (level - 1); Level 9's: $066A bit 0)
    a.abs(0x8E, CTX).b(0xA5, 0x10).br(0xF0, "hd_x").b(0xC9, 10).br(0xB0, "hd_x").b(0xA8, 0xC0, 9).br(0xD0, "hd_8")
    a.abs(0xAD, 0x066A).b(0x29, 0x01).br(0xD0, "hd_s").br(0xF0, "hd_b")
    a.label("hd_8").abs(0xB9, "ct_bit").abs(0x2D, 0x0668).br(0xF0, "hd_b")
    a.label("hd_s").b(0xA0, 0x00)
    a.label("hd_l").abs(0xB9, "hd_txt").abs(0x9D, buf + 3).b(0xE8, 0xC8, 0xC0, 0x06).br(0xD0, "hd_l")
    a.b(0xA5, 0x10).abs(0x9D, buf + 3).br(0x10, "hd_h")
    a.label("hd_b").b(0xA0, 0x07, 0xA9, BLANK)
    a.label("hd_k").abs(0x9D, buf + 3).b(0xE8, 0x88).br(0xD0, "hd_k")
    a.label("hd_h").abs(0xAE, CTX).b(0xA9, HEAD >> 8).abs(0x9D, buf).b(0xA9, HEAD & 0xFF).abs(0x9D, buf + 1)
    a.b(0xA9, 0x07).abs(0x9D, buf + 2).b(0x8A, 0x18, 0x69, 0x0A, 0xAA).abs(0x4C, "hd_x")
    a.label("hd_txt").b(0x15, 0x0E, 0x1F, 0x0E, 0x15, 0x62)
    a.label("hd_x")
    # (owner 2026-12-16) the overworld's submenu ($10 0, $E1 set): the maps and compasses Link has (levels 1-9) on
    # each side of the triforce - a map and "X n" left, a compass and "X n" right (nametable SUB_MAP / SUB_COMPASS)
    a.b(0xA5, 0x10).br(0xD0, "sm_x").b(0xA5, 0xE1).br(0xF0, "sm_x")
    for k, (have, nine, ppu, tile) in enumerate(((0x0668, 0x066A, SUB_MAP, MAP_TILE),
                                                 (0x0667, 0x0669, SUB_COMPASS, COMPASS_TILE))):
        a.abs(0xAD, have).abs(0x20, "sm_pop").abs(0x8D, tmp2).abs(0xAD, nine).b(0x29, 0x01, 0x18).abs(0x6D, tmp2)
        a.abs(0x9D, buf + 5).b(0xA9, ppu >> 8).abs(0x9D, buf).b(0xA9, ppu & 0xFF).abs(0x9D, buf + 1)
        a.b(0xA9, 0x03).abs(0x9D, buf + 2).b(0xA9, tile).abs(0x9D, buf + 3).b(0xA9, TIMES).abs(0x9D, buf + 4)
        a.b(0x8A, 0x18, 0x69, 0x06, 0xAA)
    a.abs(0x4C, "sm_x")
    # SM_POP: A = the set bits of A (TMP lost)
    a.label("sm_pop").abs(0x8D, tmp).b(0xA9, 0x00, 0xA0, 0x08)
    a.label("sm_pl").abs(0x4E, tmp).b(0x69, 0x00, 0x88).br(0xD0, "sm_pl").b(0x60)
    a.label("sm_x")


def apply(rom: bytearray) -> None:
    from .stats import COMMON_BG, _tile
    for t, art in ((MAP_TILE, MAP_ART), (COMPASS_TILE, COMPASS_ART)):     # (owner 2026-12-16: the submenu's)
        o = COMMON_BG + 16 * t
        assert all(x == 0 for x in rom[o:o + 16]), f"counter: tile {t:#x} is not blank"
        rom[o:o + 16] = _tile(art.strip("\n").split("\n"))
    o = COMMON_BG + 16 * CHEST_TILE
    assert all(x == 0 for x in rom[o:o + 16]), "counter: the chest's tile is not blank"
    rom[o:o + 16] = CHEST
    o = COMMON_BG + 16 * SLASH
    assert all(x == 0 for x in rom[o:o + 16]), "counter: the slash's tile is not blank"
    rom[o:o + 16] = SLASH_TILE
