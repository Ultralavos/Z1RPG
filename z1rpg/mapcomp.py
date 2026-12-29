"""Maps and compasses of their own (owner 2026-12-14): items $2C-$34 the maps of levels 1-9, $35-$3D their compasses.
Taken anywhere, each marks its own level (stats' BOOST: $0668 / $0667's bit (level - 1); Level 9's $066A / $0669
bit 0); in its own level TakeItem takes it as the game's map or compass ($17 / $16: the minimap's redraw, the
compass's sound - TK). Drawn (z1rpg.quest's FD: bank 8's MCG its tile and number; SD) in its own level as the game's
map or compass; anywhere else with its level's number beside it - the HUD's own digit (white), a second sprite as
the game's wide items have (the raft's, the ladder's), from one of two spare slots (tiles $56/$57, $58/$59: blank on top, the digit
below - an 8x16 sprite's pair: the number at the item's bottom right; owner 2026-12-14). SLOTD: the level each slot holds ($FF none); stats' DRAW writes one slot's digit
into CHR RAM every other call (the tile buffer), so a slot is ready within a few frames and a reload of the tiles is
put right. Used by the item shuffle's flag (maps and compasses with the important items; off by default) once there
is one.

Also here (save RAM blob 3, $6042: files 2-3's items, free with one file; copied at a file's load): TK (TakeItem's
table read), moved from z1rpg.quest's $7F00 block for room (MPCK and BPAL went to z1rpg.stick's).
"""
from .asm import Asm

FIRST, LAST = 0x2C, 0x3D
MAP_TILE, COMPASS_TILE, PAL = 0x4C, 0x6A, 0x02          # (the game's map and compass: the sprite table; red)
SLOT_TILES = (0x56, 0x58)               # (two since 0.067: $5A/$5B went to z1rpg.stick's hiding sprites; no place shows 3)
HELPERS3 = 0x6042
SLOTD, NEXT, TOGGLE, RFO, RFC, OVT, MCL, MCK = (HELPERS3 + k for k in (0, 3, 4, 5, 6, 7, 8, 9))   # (data first)
X_OFF = 8                                               # the number's place: this far right of the picture


def helpers3() -> Asm:
    from .stick import FIRE_ROD_ITEM
    from .stats import MP, WAND_MP
    a = Asm(HELPERS3)
    a.b(0xFF, 0xFF, 0xFF, 0, 0, 0, 0, 0, 0, 0)          # SLOTD, NEXT, TOGGLE, RFO, RFC, OVT, MCL, MCK
    # TK: TakeItem's table read (WRAM $7391: TAX / LDA $72A4,X): the Fire Rod as the wand ($10: $065F); a map or
    # compass in its own level as the game's ($17 / $16); every other code past $23 nothing more (z1rpg.stick's
    # TAKE has done its part): TakeItem returns
    a.label("TK").b(0xAA, 0xE0, FIRE_ROD_ITEM).br(0xD0, "tk_1").b(0xA2, 0x10)
    from . import relics                                # (the test branch: with Relics the numbered compasses' codes
    top = relics.FIRST_ON if relics.ON else LAST + 1    #  are the relics' - stats' BOOST takes them; TakeItem returns)
    a.label("tk_1").b(0xE0, FIRST).br(0x90, "tk_2").b(0xE0, top).br(0xB0, "tk_2")
    # (0.202: the level number straight from the code - SBC #FIRST - 1, three bytes fewer)
    a.b(0x8A, 0x38, 0xE9, FIRST - 1, 0xA0, 0x17, 0xC9, 0x0A).br(0x90, "tk_m").b(0xE9, 0x09, 0xA0, 0x16)
    a.label("tk_m").b(0xC5, 0x10).br(0xD0, "tk_s").b(0x98, 0xAA)
    a.label("tk_2").b(0xE0, 0x24).br(0xB0, "tk_s").abs(0xBD, 0x72A4).b(0x60)
    a.label("tk_s").b(0x68, 0x68, 0x60)
    # (z1rpg.quest's FD) the new items' pictures and palettes by code - $24 (moved here from helpers 2), then the
    # blue stick's (owner 2026-12-14: a sword item when the next weapon is the blue stick shows it)
    from .quest import NEW_ITEMS
    from .stick import V_TILE
    # (after NEW_ITEMS: the blue stick, then (0.202) the Ice Rod in its own blue - the game's draw took the wand slot's
    # palette, red with the Fire Rod in use)
    a.label("x_tile").b(*[t for t, _ in NEW_ITEMS], V_TILE, 0x4A)
    a.label("x_pal").b(*[p for _, p in NEW_ITEMS], 0x01, 0x01)
    assert a.org + len(a.final()) <= 0x608F, "mapcomp: helpers 3 run into stats' DTIER ($608F; file 1's room memory $6092)"
    return a


def routines(a: Asm, sd: int, fdt: int) -> None:
    """Bank 8, through the gate (X, Y lost). MCG: the argument a map's or compass's code -> the argument its picture's
    tile byte; away from its level a slot holding its digit (OVT: the slot's tile byte, else 0). z1rpg.quest's SD then
    draws it in the caller's bank ($7940's path needs it): with a number as the game's wide items are drawn."""
    from .gate import ARG
    TMP, TMP2 = MCL, MCK
    # (owner 2026-12-14) a quest item as a trade's reward (z1rpg.trade's QREWARD): the trade's on this screen -
    # its picture (z1rpg.quest's q_tile) and palette (MCK, q_pal), no number
    from .trade import QREWARD
    a.label("MCG").b(0xBA).abs(0xBD, ARG).b(0xC9, QREWARD).br(0xD0, "mg_0").abs(0x20, "TQ")   # (Y: z1rpg.trade's TQ)
    a.abs(0xB9, "q_pal").abs(0x8D, MCK).b(0xA9, 0x00).abs(0x8D, OVT)
    a.abs(0xB9, "q_tile").b(0xBA).abs(0x9D, ARG).b(0x60)
    # (owner 2026-12-16) past QREWARD (z1rpg.quest's FD sends codes to the horseshoe's): the horseshoe - its slot's
    # picture (z1rpg.horseshoe), its palette, no number ($3F, no ware, is never drawn)
    from . import horseshoe
    a.label("mg_0").b(0xC9, QREWARD + 1).br(0x90, "mg_00").b(0xA9, horseshoe.PAL).abs(0x8D, MCK)
    a.b(0xA9, 0x00).abs(0x8D, OVT).b(0xA9, SLOT_TILES[horseshoe.SLOT] + 1).b(0xBA).abs(0x9D, ARG).b(0x60)
    a.label("mg_00")
    from . import relics
    relics.mcg(a)                                       # (the test branch: a relic's picture)
    a.b(0x38, 0xE9, FIRST, 0xA0, 0x00, 0xC9, 0x09).br(0x90, "mg_m")
    a.b(0xE9, 0x09, 0xC8)
    a.label("mg_m").abs(0x8D, TMP).abs(0x8C, TMP2).b(0xA9, 0x00).abs(0x8D, OVT).abs(0xAD, TMP)
    a.b(0x18, 0x69, 0x01, 0xC5, 0x10).br(0xF0, "mg_r")                               # its own level: no number
    a.b(0xA2, len(SLOT_TILES) - 1)                                                    # a slot holding its level
    a.label("mg_l").abs(0xBD, SLOTD).abs(0xCD, TMP).br(0xF0, "mg_f").b(0xCA).br(0x10, "mg_l")
    a.abs(0xAE, NEXT).b(0xE8, 0xE0, len(SLOT_TILES)).br(0x90, "mg_n").b(0xA2, 0x00)
    a.label("mg_n").abs(0x8E, NEXT).abs(0xAD, TMP).abs(0x9D, SLOTD)
    a.label("mg_f").abs(0xBD, "mg_st").abs(0x8D, OVT)
    a.label("mg_r").abs(0xAC, TMP2).abs(0xB9, "mg_base").b(0xBA).abs(0x9D, ARG).b(0xA9, 0x02).abs(0x8D, MCK).b(0x60)
    a.label("mg_base").b(MAP_TILE, COMPASS_TILE)
    a.label("mg_st").b(*[t + 1 for t in SLOT_TILES])


def refresh(a: Asm, buf: int, glyphs) -> None:
    """In stats' DRAW (after its one row), X the tile buffer's next record, every other call (TOGGLE odd): one
    slot's digit into CHR RAM
    (the background table: $1000 + 16 * its tile; 16 bytes, the digit in color 3: white); X past it."""
    from . import relics
    relics.frame8(a)                                    # (the test branch: the Stone of the Broken Shield's types)
    a.abs(0xAD, TOGGLE).b(0x29, 0x01).br(0xD0, "rf_go").abs(0x4C, "rf_x")             # (DRAW counts TOGGLE)
    a.label("rf_go")
    from . import people
    people.refresh(a)                                   # (owner 2026-12-19: a hungry something's picture)
    from . import statmen
    statmen.refresh(a, buf)                             # (owner 2026-12-18: a mugger's boosts - letters only)
    from . import markers, relics as _rl
    markers.frame(a, buf, "rf_x", "rf_x", submenu=True, wait=_rl.RD if _rl.ON else None)   # (the test branch: an
                                                        #  overworld marker's picture in the slots, its square)
    from . import relics
    relics.gate(a, buf)                                 # (the test branch: the item screen open - the RELICS box's)
    from . import horseshoe
    horseshoe.refresh(a, buf)                           # (owner 2026-12-16: the horseshoe's picture in slot 1)
    from . import relics
    relics.refresh(a, buf)                              # (the test branch: the relic drawn's picture in slot 0)
    a.abs(0xAD, TOGGLE).b(0x4A).b(0x29, 0x03).b(0xC9, 0x03).br(0x90, "rf_k").b(0xA9, 0x00)
    a.label("rf_k").b(0xA8).b(0xC0, 0x02).br(0xD0, "rf_kk").abs(0x4C, "bl_go")     # (0.139: z1rpg.blood's turn)
    a.label("rf_kk").abs(0xB9, SLOTD).b(0xC9, 0x09).br(0xB0, "rf_q")
    a.b(0x0A, 0x0A, 0x0A).abs(0x8D, RFO)                                              # (the glyph's offset)
    a.abs(0xB9, "rf_hi").abs(0x9D, buf).abs(0xB9, "rf_lo").abs(0x9D, buf + 1).b(0xA9, 0x10).abs(0x9D, buf + 2)
    a.abs(0xAC, RFO).b(0xA9, 0x08).abs(0x8D, RFC)
    a.label("rf_l").abs(0xB9, "rf_g").abs(0x9D, buf + 3).abs(0x9D, buf + 11).b(0xC8, 0xE8).abs(0xCE, RFC)
    a.br(0xD0, "rf_l").b(0x8A, 0x18, 0x69, 0x0B, 0xAA)
    a.label("rf_q").abs(0x4C, "rf_x")
    a.label("rf_hi").b(*[(0x1000 + 16 * (t + 1)) >> 8 for t in SLOT_TILES])        # (the pair's lower tile)
    a.label("rf_lo").b(*[(0x1000 + 16 * (t + 1)) & 0xFF for t in SLOT_TILES])
    a.label("rf_g")
    for g in glyphs:
        a.b(*g)
    from . import blood
    blood.refresh(a, buf)
    a.label("rf_x")


def glyphs(rom) -> list:
    """The HUD's digits 1-9 (the background table's tiles $01-$09, their first plane: color 1)."""
    from .stats import COMMON_BG
    from .dshuffle import label                 # (a level's map shows the number the player sees for it)
    return [bytes(rom[COMMON_BG + 16 * label(d):COMMON_BG + 16 * label(d) + 8]) for d in range(1, 10)]
