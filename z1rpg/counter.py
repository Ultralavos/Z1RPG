"""The item counter (owner 2026-12-14; 0.140: with the "compass" flag only - COMPASS_COUNT): in a level, once Link has its compass, the HUD row between the rupees and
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
from . import rom as R

CHEST_TILE = 0x54
CHEST = bytes.fromhex("0000000018100000007eff00e7e7ff00")      # (3Q/4Q's tile $4E)
SLASH, BLANK = 0x55, 0x24
SLASH_TILE = bytes.fromhex("0102040810204000" "0000000000000000")   # (the digits' color, 1: white here)
PPU = 0x208B
# (owner 2026-12-16) the overworld submenu: the game's map sprite left of the triforce and its compass right (the
# submenu's own level map and compass, slots $10 / $11 - drawn on the overworld too: SUBMENU), the levels Link has
# each for (1-9) in nametable row 26 below them
SUBMENU = False                         # (the build sets it: maps and compasses shuffled)
# (0.140, owner 2026-12-17; the build sets them: its "compass" and "mapname" flags) COMPASS_COUNT: the item count
# shown, once Link has the level's compass (else never); MAP_NAME: the level's name shown once he has its map (else
# always)
COMPASS_COUNT = False
MAP_NAME = False
# (owner 2026-12-20; the build sets them: its "counter" and "levelnum" flags - COMPASS_COUNT and MAP_NAME follow)
# COUNTER: "off" no count, "on" always in a level, "compass" once its compass is had; LEVELNUM: "shown" the level's
# number, "hidden" LEVEL-? always, "map" LEVEL-? until its map is had
COUNTER = "off"
LEVELNUM = "shown"
QMARK = 0x2E                            # (the game's "?")


def set_modes(counter: str, levelnum: str) -> None:
    global COUNTER, LEVELNUM, COMPASS_COUNT, MAP_NAME
    COUNTER, LEVELNUM = counter, levelnum
    COMPASS_COUNT, MAP_NAME = counter != "off", levelnum != "shown"
SUB_MAP, SUB_COMPASS = 0x2800 + 32 * 26 + 1, 0x2800 + 32 * 26 + 22
SUB_MAP_X, SUB_COMPASS_X, SUB_Y = 0x28, 0xCC, 0x76     # (the sprites: the map over column 5, the compass column 26)
HEAD = 0x2042                           # the level's name over the minimap (LEVEL- from here, the number at $2048)
WORD = "LEVEL"                          # (owner 2026-12-20: the player's word - z1rpg.player's levelword; the build)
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


def draw(a, buf: int, tmp: int, tmp2: int, ram=None) -> None:
    """In stats' DRAW, X the tile buffer's next record: the counter's record (4 tiles); X past it. ram: (CTX, NUML,
    MSIG) of its own (RPG off: z1rpg.hudv's), else stats'."""
    from .stats import CTX, NUML, MSIG
    if ram:
        CTX, NUML, MSIG = ram
    from . import bonus
    # (0.148: lag) the counter's and the name's records only when what they show changed (stats' MSIG: the level,
    # the maps and compasses had, the submenu, the room and (in a level) its item taken; and DRAW's forcing)
    a.b(0x8A, 0x48, 0xA5, 0x10, 0x18).abs(0x6D, 0x0667).b(0x2A).abs(0x6D, 0x0668).b(0x2A).abs(0x6D, 0x0669).b(0x2A)
    a.abs(0x6D, 0x066A).b(0x2A, 0x65, 0xE1, 0x2A, 0x65, 0xEB)
    if bonus.CUR:
        a.b(0x2A).abs(0x6D, bonus.ACTIVE)
    a.b(0x48, 0xA9, 0x00, 0xA4, 0x10).br(0xF0, "ms_o").b(0xC0, 10).br(0xB0, "ms_o")
    a.b(0xA6, 0xEB).abs(0x20, "ct_fl").b(0x29, TAKEN)
    a.label("ms_o").b(0xBA, 0x18).abs(0x7D, 0x0101).abs(0x9D, 0x0101).b(0x68, 0xA8, 0x68, 0xAA, 0x98)
    a.abs(0xCD, MSIG).br(0xD0, "ms_go").abs(0x4C, "hd_x")
    a.label("ms_go").abs(0x8D, MSIG)
    a.abs(0x8E, CTX)                                                        # (the record's place)
    if bonus.CUR:
        a.abs(0xAD, bonus.ACTIVE).br(0xF0, "ct_nb").abs(0x4C, "ct_b")
        a.label("ct_nb")
    if SUBMENU:
        a.b(0xA5, 0x10).br(0xD0, "ct_go").b(0xA5, 0xE1).br(0xF0, "ct_go").abs(0x4C, "ct_e")   # (the submenu: room)
        a.label("ct_go")
    if not COMPASS_COUNT:
        a.abs(0x4C, "ct_b")
    if COUNTER == "on":                                     # (owner 2026-12-20: always, in a level)
        a.b(0xA5, 0x10).br(0xF0, "ct_b").b(0xC9, 10).br(0xB0, "ct_b").b(0xAA).abs(0x4C, "ct_s")
    a.b(0xA5, 0x10).br(0xF0, "ct_b").b(0xC9, 10).br(0xB0, "ct_b").b(0xAA, 0xE0, 9).br(0xD0, "ct_8")
    a.abs(0xAD, 0x0669).b(0x29, 0x01).br(0xD0, "ct_s").br(0xF0, "ct_b")
    a.label("ct_8").abs(0xBD, "ct_bit").abs(0x2D, 0x0667).br(0xF0, "ct_b")
    # (0.144) a level with no major items (total 0): no loop - it ran 256 times (lag, a wrong count)
    a.label("ct_s").abs(0xBC, "ct_ofs").b(0xA9, 0x00).abs(0x8D, tmp2).abs(0xBD, "ct_tot").abs(0x8D, tmp).abs(0x8D, NUML)
    a.br(0xF0, "ct_d")
    a.label("ct_l").abs(0xB9, "ct_rm").b(0xAA).abs(0x20, "ct_fl").b(0x29, TAKEN).br(0xF0, "ct_n").abs(0xEE, tmp2)
    a.label("ct_n").b(0xC8).abs(0xCE, tmp).br(0xD0, "ct_l")
    a.label("ct_d").abs(0xAE, CTX).b(0xA9, CHEST_TILE).abs(0x9D, buf + 3).abs(0xAD, tmp2).abs(0x9D, buf + 4)
    a.b(0xA9, SLASH).abs(0x9D, buf + 5).abs(0xAD, NUML).abs(0x9D, buf + 6).abs(0x4C, "ct_h")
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
    # (owner 2026-12-14) the level's name over the minimap ("LEVEL-N", nametable $2042-$2048): (0.140: with the
    # "mapname" flag - MAP_NAME; else always shown) blank in a level until Link has its map ($0668's bit (level - 1); Level 9's: $066A bit 0)
    a.abs(0x8E, CTX).b(0xA5, 0x10).br(0xD0, "hd_go").abs(0x4C, "hd_x")
    a.label("hd_go")
    from . import shrines                                   # (the test branch: in a shrine "SHRINE-A".."SHRINE-D")
    if shrines.CUR.get("shrines"):
        from .player import level_tiles as _lt
        stx = _lt("SHRINE") + b"\x62"
        a.abs(0xAD, shrines.SHRINE).br(0xF0, "hd_ns").b(0x18, 0x69, shrines.LETTER_TILES[0] - 1, 0x48, 0xA0, 0x00)
        a.label("hd_sl").abs(0xB9, "hd_stx").abs(0x9D, buf + 3).b(0xE8, 0xC8, 0xC0, len(stx)).br(0xD0, "hd_sl")
        a.b(0x68).abs(0x9D, buf + 3).abs(0xAE, CTX)
        a.b(0xA9, (0x2048 - len(stx)) >> 8).abs(0x9D, buf).b(0xA9, (0x2048 - len(stx)) & 0xFF).abs(0x9D, buf + 1)
        a.b(0xA9, len(stx) + 1).abs(0x9D, buf + 2).b(0x8A, 0x18, 0x69, len(stx) + 4, 0xAA).abs(0x4C, "hd_x")
        a.label("hd_stx").b(*stx)
        a.label("hd_ns")
    if bonus.CUR:
        a.abs(0xAD, bonus.ACTIVE).br(0xF0, "hd_nb").b(0xA9, bonus.HEART_TILE).br(0xD0, "hd_nm")
        a.label("hd_nb")
    # (0.196) the level's information not loaded yet (its shown number 0: Link on the way in, the overworld's on the
    # screen - it showed WORD-0): blank
    a.abs(0xAD, 0x6BB1).br(0xD0, "hd_in").abs(0x4C, "hd_b")
    a.label("hd_in")
    a.b(0xA5, 0x10).b(0xC9, 10).br(0xB0, "hd_x")
    if not MAP_NAME:
        a.abs(0x4C, "hd_s")
    if LEVELNUM == "hidden":                                # (owner 2026-12-20: LEVEL-? always)
        a.abs(0x4C, "hd_q")
    a.b(0xA8, 0xC0, 9).br(0xD0, "hd_8")
    a.abs(0xAD, 0x066A).b(0x29, 0x01).br(0xD0, "hd_s").br(0xF0, "hd_q")
    a.label("hd_8").abs(0xB9, "ct_bit").abs(0x2D, 0x0668).br(0xF0, "hd_q").br(0xD0, "hd_s")
    a.label("hd_q").b(0xA9, QMARK).br(0xD0, "hd_nm")        # (owner 2026-12-20: LEVEL-? until the map, not blank)
    a.label("hd_s").abs(0xAD, 0x6BB1)                       # (the level's shown number: its information's $33 -
                                                             #  2Q dungeons' swap 2-3, 4-5, 7-8)
    from .player import level_tiles
    txt = level_tiles(WORD) + b"\x62"                       # (owner 2026-12-20: the player's word, its dash and
    head = 0x2048 - len(txt)                                #  number in their columns - six letters a column left)
    a.label("hd_nm").b(0x48, 0xA0, 0x00)                    # (the level's mark: its number, or the bonus' heart)
    a.label("hd_l").abs(0xB9, "hd_txt").abs(0x9D, buf + 3).b(0xE8, 0xC8, 0xC0, len(txt)).br(0xD0, "hd_l")
    a.b(0x68).abs(0x9D, buf + 3).abs(0x4C, "hd_h")
    a.label("hd_b").b(0xA0, len(txt) + 1, 0xA9, BLANK)
    a.label("hd_k").abs(0x9D, buf + 3).b(0xE8, 0x88).br(0xD0, "hd_k")
    a.label("hd_h").abs(0xAE, CTX).b(0xA9, head >> 8).abs(0x9D, buf).b(0xA9, head & 0xFF).abs(0x9D, buf + 1)
    a.b(0xA9, len(txt) + 1).abs(0x9D, buf + 2).b(0x8A, 0x18, 0x69, len(txt) + 4, 0xAA).abs(0x4C, "hd_x")
    a.label("hd_txt").b(*txt)
    a.label("hd_x")
    # (owner 2026-12-16) the overworld's submenu ($10 0, $E1 set): below the map and compass sprites either side of
    # the triforce (SUBMENU's), the levels (1-9) Link has each for - one side a call, by the frame count ($15 bit 3)
    if not SUBMENU:
        return
    a.b(0xA5, 0x10).br(0xD0, "sm_j").b(0xA5, 0xE1).br(0xD0, "sm_go")
    a.label("sm_j").abs(0x4C, "sm_x")
    a.label("sm_go").b(0xA5, 0x15, 0x29, 0x08).br(0xF0, "sm_m").abs(0x4C, "sm_c")
    a.label("sm_m")
    for side, (have, nine, row) in enumerate(((0x0668, 0x066A, SUB_MAP), (0x0667, 0x0669, SUB_COMPASS))):
        if side:
            a.label("sm_c")
        a.b(0xA9, row >> 8).abs(0x9D, buf).b(0xA9, row & 0xFF).abs(0x9D, buf + 1).b(0xA9, 0x09).abs(0x9D, buf + 2)
        a.b(0xA0, 0x01)                                     # (digit d: the level shown as d - z1rpg.dshuffle's label)
        a.label(f"sm_d{side}").abs(0xAD, have).abs(0x39, "sm_bt").br(0xF0, f"sm_b{side}").b(0x98).br(0xD0, f"sm_n{side}")
        a.label(f"sm_b{side}").b(0xA9, BLANK)
        a.label(f"sm_n{side}").abs(0x9D, buf + 3).b(0xE8, 0xC8, 0xC0, 0x09).br(0xD0, f"sm_d{side}")
        a.abs(0xAD, nine).b(0x29, 0x01).br(0xF0, f"sm_9{side}").b(0xA9, 0x09).br(0xD0, f"sm_w{side}")
        a.label(f"sm_9{side}").b(0xA9, BLANK)
        a.label(f"sm_w{side}").abs(0x9D, buf + 3).b(0xE8, 0xE8, 0xE8, 0xE8).abs(0x4C, "sm_x")
    from .dshuffle import label
    shown = {label(n): n for n in range(1, 9)}
    a.label("sm_bt").b(0, *[1 << (shown[d] - 1) for d in range(1, 9)])
    a.label("sm_x")


def apply(rom: bytearray) -> None:
    from .stats import COMMON_BG
    o = COMMON_BG + 16 * CHEST_TILE
    assert all(x == 0 for x in rom[o:o + 16]), "counter: the chest's tile is not blank"
    rom[o:o + 16] = CHEST
    o = COMMON_BG + 16 * SLASH
    assert all(x == 0 for x in rom[o:o + 16]), "counter: the slash's tile is not blank"
    rom[o:o + 16] = SLASH_TILE


def submenu(rom: bytearray) -> None:
    """(owner 2026-12-16) The submenu's level map and compass (bank 5: slots $10 / $11, drawn only in a level) drawn
    on the overworld too, either side of the triforce: their check (LDA $10 / BEQ - none) gives "drawn" there, and
    their place (LDA #$2C / STA $00 / LDA #$9E / CPX #$11 / BCC / LDA #$76) the overworld's."""
    from . import space
    from .asm import Asm
    chk = R.find(rom, 5, bytes.fromhex("a210d002a211a510f012"), "counter: the submenu's map check") + 6
    pos = R.find(rom, 5, bytes.fromhex("a92c8500a99ee0119002a9768501"), "counter: the submenu's map place")
    a = Asm(space.next_free(rom, "bank5"))
    a.label("chk").b(0xA5, 0x10).br(0xF0, "ck_o").b(0x60)          # (a level: the game's own check goes on)
    a.label("ck_o").b(0x68, 0x68, 0xA9, 0x01, 0x60)                  # (the overworld: drawn - back to its caller)
    a.label("pos").b(0xA5, 0x10).br(0xF0, "ps_o").b(0xA9, 0x2C, 0x85, 0x00, 0xA9, 0x9E, 0xE0, 0x11).br(0x90, "ps_r")
    a.b(0xA9, 0x76)
    a.label("ps_r").b(0x60)
    a.label("ps_o").b(0xA9, SUB_COMPASS_X, 0xE0, 0x11).br(0xD0, "ps_c").b(0xA9, SUB_MAP_X)
    a.label("ps_c").b(0x85, 0x00, 0xA9, SUB_Y, 0x60)
    code = a.final()
    assert space.alloc(rom, "bank5", code) == a.org
    R.patch(rom, 5, chk, bytes.fromhex("a510f012"), bytes([0x20]) + a.labels["chk"].to_bytes(2, "little") + b"\xEA",
            "counter: the submenu's map check")
    R.patch(rom, 5, pos, bytes.fromhex("a92c8500a99ee0119002a976"),
            bytes([0x20]) + a.labels["pos"].to_bytes(2, "little") + b"\xEA" * 9, "counter: the submenu's map place")
