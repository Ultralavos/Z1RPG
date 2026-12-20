"""Maps and compasses of their own with RPG off (owner 2026-12-19; z1rpg.mode): z1rpg.mapcomp's numbered items
($2C-$34 the maps of levels 1-9, $35-$3D their compasses) on the original game - shuffled anywhere, each marks its
own level; in its own level it is the game's map or compass; elsewhere drawn with its level's number beside it.

  copy   the power-on copy of bank 1 into WRAM (bank 1 $8D30: CMP #$7F, its end) runs to $7FFF: "wram2" (bank 1
         $B770-$B86E, WRAM $7F00-$7FFE) holds this module's code, run with any bank in
  FD     the item draw by code (fixed bank $E71D: TAX / LDA $72C8,X - JMP FD): a numbered item's picture by bank 8's
         MCG (z1rpg.mapcomp's: the map's or compass's tile; away from its level a number slot) and SD (two sprites,
         as the game's wide items: the picture, then the number)
  TK     TakeItem's table read (bank 1 $AC01, WRAM $7391: TAX / LDA $72A4,X): in its own level as the game's ($17 /
         $16); elsewhere its level's bit ($0668 / $0667 bit level - 1; Level 9 $066A / $0669 bit 0), and TakeItem
         returns (the room's item taken and the sound done before)
  slots  z1rpg.hudv's VDRAW writes one slot's digit (CHR RAM: tiles $57 / $59) every other call (refresh)

A room's item past $1F: z1rpg.roomext (EXTRA, filled by the item shuffle). RAM: the stack page's unused bottom
($0147-$014E).
"""
from . import rom as R, space, mapcomp
from .asm import Asm
from .gate import GATE, ARG

FIRST, LAST = mapcomp.FIRST, mapcomp.LAST
SLOT_TILES, X_OFF = mapcomp.SLOT_TILES, mapcomp.X_OFF
MAP_TILE, COMPASS_TILE = mapcomp.MAP_TILE, mapcomp.COMPASS_TILE
RAM = 0x0147
SLOTD, NEXT, TOGGLE, RFO, RFC, OVT, TMP, TMP2, MCK = (RAM + k for k in (0, 2, 3, 4, 5, 6, 7, 8, 9))
SAVX = RAM + 10                          # (z1rpg.roomext's X kept)
COPY = bytes.fromhex("a50369008503c97fd0de")
DRAW_AT = bytes.fromhex("aabdc872c930")
TAKE_AT = bytes.fromhex("aabda472a8bdc872")


def mcg(a: Asm) -> None:
    """Bank 8 (through the gate): MCG - the argument a numbered item's code -> its picture's tile; OVT the number
    slot's tile (0: none - in its own level), MCK its palette."""
    a.label("MCG").b(0xBA).abs(0xBD, ARG).b(0x38, 0xE9, FIRST, 0xA0, 0x00, 0xC9, 0x09).br(0x90, "mg_m")
    a.b(0xE9, 0x09, 0xC8)
    a.label("mg_m").abs(0x8D, TMP).abs(0x8C, TMP2).b(0xA9, 0x00).abs(0x8D, OVT).abs(0xAD, TMP)
    a.b(0x18, 0x69, 0x01, 0xC5, 0x10).br(0xF0, "mg_r")
    a.b(0xA2, len(SLOT_TILES) - 1)
    a.label("mg_l").abs(0xBD, SLOTD).abs(0xCD, TMP).br(0xF0, "mg_f").b(0xCA).br(0x10, "mg_l")
    a.abs(0xAE, NEXT).b(0xE8, 0xE0, len(SLOT_TILES)).br(0x90, "mg_n").b(0xA2, 0x00)
    a.label("mg_n").abs(0x8E, NEXT).abs(0xAD, TMP).abs(0x9D, SLOTD)
    a.label("mg_f").abs(0xBD, "mg_st").abs(0x8D, OVT)
    a.label("mg_r").abs(0xAC, TMP2).abs(0xB9, "mg_base").b(0xBA).abs(0x9D, ARG).b(0xA9, 0x02).abs(0x8D, MCK).b(0x60)
    a.label("mg_base").b(MAP_TILE, COMPASS_TILE)
    a.label("mg_st").b(*[t + 1 for t in SLOT_TILES])


def refresh(a: Asm, buf: int, glyphs) -> None:
    """In z1rpg.hudv's VDRAW (its call, every other one: TOGGLE odd), X the tile buffer's next record: one slot's
    digit into CHR RAM (the background table: $1000 + 16 * its lower tile; the digit in both planes: white) - the
    slots in turn; X past it."""
    a.abs(0xAD, TOGGLE).b(0x4A, 0x29, 0x01, 0xA8)
    a.abs(0xB9, SLOTD).b(0xC9, 0x09).br(0xB0, "rf_q")
    a.b(0x0A, 0x0A, 0x0A).abs(0x8D, RFO)
    a.abs(0xB9, "rf_hi").abs(0x9D, buf).abs(0xB9, "rf_lo").abs(0x9D, buf + 1).b(0xA9, 0x10).abs(0x9D, buf + 2)
    a.abs(0xAC, RFO).b(0xA9, 0x08).abs(0x8D, RFC)
    a.label("rf_l").abs(0xB9, "rf_g").abs(0x9D, buf + 3).abs(0x9D, buf + 11).b(0xC8, 0xE8).abs(0xCE, RFC)
    a.br(0xD0, "rf_l").b(0x8A, 0x18, 0x69, 0x0B, 0xAA)
    a.label("rf_q").abs(0x4C, "rf_x")
    a.label("rf_hi").b(*[(0x1000 + 16 * (t + 1)) >> 8 for t in SLOT_TILES])
    a.label("rf_lo").b(*[(0x1000 + 16 * (t + 1)) & 0xFF for t in SLOT_TILES])
    a.label("rf_g")
    for g in glyphs:
        a.b(*g)
    a.label("rf_x")


def wram(rom: bytearray, g) -> None:
    """The copy's end, FD / SD / TK into "wram2", the hooks."""
    c = R.find(rom, 1, COPY, "mapv: the WRAM copy's end")
    R.patch(rom, 1, c + 6, bytes([0xC9, 0x7F]), bytes([0xC9, 0x80]), "mapv: the WRAM copy's end")
    org = space.next_free(rom, "wram2")
    w = org - 0x3870                                    # (its WRAM address: the code's own)
    a = Asm(w)
    mcg_fn = g.fn("MCG")
    a.label("FD").b(0xAA, 0xE0, FIRST).br(0x90, "fd_v").b(0xE0, LAST + 1).br(0xB0, "fd_v")
    a.b(0x8A, 0xA2, mcg_fn).abs(0x20, GATE).abs(0x8D, "fdt").abs(0xAD, MCK).abs(0x4C, "SD")
    a.label("fd_v").abs(0xBD, 0x72C8).abs(0x4C, 0xE721)
    # SD (z1rpg.quest's): $790C's start (A the palette) with the tile fdt; a number (OVT): two sprites ($7868)
    a.label("SD").abs(0x20, 0x7988).b(0xA9, 0x00, 0x85, 0x0F, 0x85, 0x0C, 0x85, 0x52).abs(0xAC, 0x0341)
    a.abs(0xB9, 0x77AB).abs(0x8D, 0x0343).abs(0xB9, 0x77AC).abs(0x8D, 0x0344)
    a.b(0xA2, 0x0F, 0x86, 0x08, 0xA9, 0x01, 0x85, 0x07).abs(0xAD, OVT).br(0xD0, "sd_2")
    a.b(0xA9, 0x08, 0x85, 0x0A).abs(0xAD, "fdt").abs(0x4C, 0x7940)
    a.label("sd_2").b(0x85, 0x03, 0xA9, X_OFF, 0x85, 0x0A).abs(0xAD, "fdt").b(0x85, 0x02).abs(0x4C, 0x7868)
    # TK
    a.label("TK").b(0xAA, 0xE0, FIRST).br(0x90, "tk_v").b(0xE0, LAST + 1).br(0xB0, "tk_v")
    a.b(0x8A, 0x38, 0xE9, FIRST, 0xA0, 0x17, 0xC9, 0x09).br(0x90, "tk_m").b(0xE9, 0x09, 0xA0, 0x16)
    a.label("tk_m").b(0x18, 0x69, 0x01, 0xC5, 0x10).br(0xD0, "tk_o").b(0x98, 0xAA)
    a.label("tk_v").abs(0xBD, 0x72A4).b(0x60)
    a.label("tk_o").b(0xAA, 0xC0, 0x17).br(0xF0, "tk_mp")
    a.b(0xE0, 0x09).br(0xD0, "tk_c8").abs(0xAD, 0x0669).b(0x09, 0x01).abs(0x8D, 0x0669).abs(0x4C, "tk_d")
    a.label("tk_c8").abs(0xBD, "tk_bit").abs(0x0D, 0x0667).abs(0x8D, 0x0667).abs(0x4C, "tk_d")
    a.label("tk_mp").b(0xE0, 0x09).br(0xD0, "tk_m8").abs(0xAD, 0x066A).b(0x09, 0x01).abs(0x8D, 0x066A)
    a.abs(0x4C, "tk_d")
    a.label("tk_m8").abs(0xBD, "tk_bit").abs(0x0D, 0x0668).abs(0x8D, 0x0668)
    a.label("tk_d").b(0x68, 0x68, 0x60)
    a.label("tk_bit").b(0, 1, 2, 4, 8, 16, 32, 64, 128)
    a.label("fdt").b(0x00)
    code = a.final()
    assert space.alloc(rom, "wram2", code) == org
    t = a.labels
    c = R.find(rom, 7, DRAW_AT, "mapv: the item draw by code")
    R.patch(rom, 7, c, DRAW_AT[:4], bytes([0x4C, t["FD"] & 0xFF, t["FD"] >> 8]), "mapv: the item draw by code")
    c = R.find(rom, 1, TAKE_AT, "mapv: TakeItem's tables")
    R.patch(rom, 1, c, TAKE_AT[:4], bytes([0x20, t["TK"] & 0xFF, t["TK"] >> 8]), "mapv: TakeItem's tables")
