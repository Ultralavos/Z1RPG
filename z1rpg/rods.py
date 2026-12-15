"""The rods' book bonuses (owner 2026-12-14), ported from the Gambitomizer's Frozen Wand Tip (gambit.relics' BOOM and
ICE).

The shot's end (fixed bank $F3D9: LDA $0661 / BEQ - the book's flame) becomes LDX #BOOM / JSR GATE. BOOM:
  - the Ice Rod in use with the book: the monster the shot hit (the WRAM hit check's JSR, its return $7CD8 on the
    stack under the gate's frame, its PHA'd slot at $0109 + S) is frozen - its stun $3D := FROST_T (about 4 seconds),
    if it can be hurt (its mask's $10 bit clear), still alive, and of FREEZE_TYPES (no boss: owner, exceptions later).
  - the Fire Rod in use with the book (stats' BOOKF): the game's flame (returns into $F3DE as the game's would);
    else the shot ends without one (the return becomes $F411: LDX #$0E / JMP $F855).

The shot's flight ($F379: LDA $0394,X / BNE +0 - dead bytes) becomes LDX #ICE / JSR GATE. ICE: the Ice Rod in use
with the book, in a level (on the overworld: OW_FREEZE's squares), the wand's shot ($AC + $0E bit 7): the square under its middle, water ($F4), becomes ice -
PlayAreaTiles' ($6530) four $68 (sand's tile: walkable) and the same through the tile buffer, its attribute quadrant
palette 0 (white, grey, blue; the byte's
other squares keep theirs: water 3, else 2). The room's next layout (Link leaving) brings the water back. X back to the shot's $0E.
"""
from . import rom as R
from .asm import Asm
from .gate import GATE
from .stats import BOOKF, SAVY
from .stick import WSEL

# (owner 2026-12-14) the overworld's water the Ice Rod with the book freezes: {screen: [(row, column) squares]} -
# B8-B10's river, C8's river above the lake, the coast (F16): the water between the land and the first broken dock
# and the square between the two docks; all of H6's water. Frozen, a square's four tiles become OW_ICE (a common
# background tile, walkable on the overworld: below $89), blue with pale streaks in the water's own palette
OW_FREEZE = {0x17: [(4, c) for c in range(6, 16)] + [(r, 6) for r in range(5, 11)],      # B8
             0x18: [(4, c) for c in range(16)],                                       # B9
             0x19: [(4, c) for c in range(16)],                                       # B10
             0x27: [(r, 6) for r in range(7)] + [(6, 7)],                              # C8
             0x5F: [(5, 9), (5, 11)],                                                 # F16, the coast
             0x75: [(r, c) for r in range(11) for c in (5, 6)]}                       # H6
OW_ICE = 0x5E                           # (not $60: the HUD's split sprite (sprite 0, tile $61) needs $60 blank)
OW_ICE_ART = ["33333233", "33332333", "23323333", "32233332", "33333323", "33332233", "32223333", "33333333"]
FROST_T = 0x18                  # the stun counts down once in 10 frames: about 4 seconds (the Gambitomizer's)
ICE_TILE, WATER_TILE = 0x68, 0xF4
PLAY = 0x6530                   # PlayAreaTiles
SHOT_DONE = 0xF411              # LDX #$0E / JMP $F855: the shot's end without the flame
# the monsters a shot can freeze: Lynels to Like Likes, Peahats, Keese, Armos, Ghini, Wizzrobes, Wallmasters, Ropes,
# Stalfos, Gibdos (the Gambitomizer's DOOM_TYPES: no boss)
FREEZE_TYPES = (tuple(range(0x01, 0x18)) + (0x1A, 0x1B, 0x1C, 0x1D, 0x1E, 0x21, 0x22, 0x23, 0x24, 0x27, 0x28, 0x2A,
                0x30))
BOOM_BYTES = bytes.fromhex("ad6106f035")
ICE_BYTES = bytes.fromhex("bd9403d000")


def _ice_rod_book(a: Asm, skip: str) -> None:
    """Falls through with the Ice Rod in use and the book owned; else to skip."""
    a.abs(0xAD, 0x0661).br(0xF0, skip).abs(0xAD, WSEL).b(0xC9, 0x01).br(0xD0, skip)


def routines(a: Asm) -> None:
    # ---- BOOM: the wand's shot blocked (a wall or a monster)
    a.label("BOOM").abs(0x8C, SAVY)
    _ice_rod_book(a, "bo_nf")
    a.b(0xBA).abs(0xBD, 0x0108).b(0xC9, 0x7C).br(0xD0, "bo_nf").abs(0xBD, 0x0107).b(0xC9, 0xD8).br(0xD0, "bo_nf")
    a.abs(0xBC, 0x0109).abs(0xB9, 0x04B2).b(0x29, 0x10).br(0xD0, "bo_nf").abs(0xB9, 0x0485).br(0xF0, "bo_nf")
    # (owner 2026-12-15) not the monsters the Ice Rod can't hurt (z1rpg.abilities' FIRE_WEAK: immune to its shot)
    from .abilities import FIRE_WEAK
    rod_freeze = tuple(t for t in FREEZE_TYPES if t not in FIRE_WEAK)
    a.abs(0xB9, 0x034F).b(0xA2, len(rod_freeze) - 1)
    a.label("bo_ft").abs(0xDD, "bo_tab").br(0xF0, "bo_fz").b(0xCA).br(0x10, "bo_ft").br(0x30, "bo_nf")
    a.label("bo_tab").b(*rod_freeze)
    a.label("bo_fz").b(0xA9, FROST_T).abs(0x99, 0x003D)
    a.label("bo_nf").abs(0xAD, BOOKF).br(0xD0, "bo_f")                          # the Fire Rod's flame: the game's
    a.b(0xBA, 0xA9, (SHOT_DONE - 1) & 0xFF).abs(0x9D, 0x0105).b(0xA9, (SHOT_DONE - 1) >> 8).abs(0x9D, 0x0106)
    a.label("bo_f").abs(0xAC, SAVY).b(0x60)
    # ---- ICE: the shot's flight, each frame (Y kept; X back to $0E)
    a.label("ic_x").abs(0xAC, SAVY).b(0xA2, 0x0E, 0x60)
    a.label("ICE").abs(0x8C, SAVY)
    _ice_rod_book(a, "ic_x")
    a.b(0xA5, 0xAC + 0x0E).br(0x10, "ic_x")
    a.abs(0xAD, 0x0301).b(0xC9, 0x20).br(0xB0, "ic_x")                          # (the tile buffer long already)
    a.b(0xA5, 0x84 + 0x0E, 0x18, 0x69, 0x08, 0x38, 0xE9, 0x3D).br(0x90, "ic_x")
    a.b(0x4A, 0x4A, 0x4A, 0x4A, 0xC9, 0x0B).br(0xB0, "ic_x").b(0x85, 0x02)       # $02: the square's row
    a.b(0xA5, 0x70 + 0x0E, 0x18, 0x69, 0x08, 0x4A, 0x4A, 0x4A, 0x4A, 0x85, 0x03)   # $03: its column
    a.b(0xA5, 0x10).br(0xD0, "ic_lv").abs(0x4C, "ic_ow")                        # (the overworld: OW_FREEZE's)
    a.label("ic_lv").abs(0x20, "ic_sq").b(0xA0, 0x00, 0xB1, 0x00, 0xC9, WATER_TILE).br(0xD0, "ic_x")
    a.b(0xA9, ICE_TILE, 0x91, 0x00, 0xC8, 0x91, 0x00, 0xA0, 0x16, 0x91, 0x00, 0xC8, 0x91, 0x00)
    a.abs(0xAE, 0x0301)                                                         # the tiles: two rows of two
    a.b(0xA5, 0x02, 0x4A, 0x4A, 0x18, 0x69, 0x21).abs(0x9D, 0x0302).abs(0x9D, 0x0307)
    a.b(0xA5, 0x02, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x85, 0x04, 0xA5, 0x03, 0x0A, 0x05, 0x04)
    a.abs(0x9D, 0x0303).b(0x09, 0x20).abs(0x9D, 0x0308)
    a.b(0xA9, 0x02).abs(0x9D, 0x0304).abs(0x9D, 0x0309)
    a.b(0xA9, ICE_TILE).abs(0x9D, 0x0305).abs(0x9D, 0x0306).abs(0x9D, 0x030A).abs(0x9D, 0x030B)
    a.b(0xA9, 0x23).abs(0x9D, 0x030C).b(0xA9, 0x01).abs(0x9D, 0x030E)        # its attribute byte
    a.b(0xA5, 0x02, 0x4A, 0x18, 0x69, 0x02, 0x0A, 0x0A, 0x0A, 0x85, 0x04, 0xA5, 0x03, 0x4A, 0x05, 0x04)
    a.b(0x18, 0x69, 0xC0).abs(0x9D, 0x030D)
    a.b(0xA5, 0x02, 0x29, 0xFE, 0x85, 0x02, 0xA5, 0x03, 0x29, 0xFE, 0x85, 0x03, 0xA9, 0x00, 0x85, 0x04)
    a.b(0xE6, 0x02, 0xE6, 0x03).abs(0x20, "ic_q").b(0xC6, 0x03).abs(0x20, "ic_q")      # BR, BL
    a.b(0xC6, 0x02, 0xE6, 0x03).abs(0x20, "ic_q").b(0xC6, 0x03).abs(0x20, "ic_q")      # TR, TL
    a.b(0xA5, 0x04).abs(0x9D, 0x030F).b(0xA9, 0xFF).abs(0x9D, 0x0310)
    a.b(0x8A, 0x18, 0x69, 0x0E).abs(0x8D, 0x0301).abs(0x4C, "ic_x")
    # the overworld: a square of OW_FREEZE's for this screen ($EB) becomes OW_ICE (its palette kept)
    a.label("ic_ow").b(0xA2, 0x00)
    a.label("io_l").abs(0xBD, "io_s").b(0xC9, 0xFF).br(0xF0, "io_x").b(0xC5, 0xEB).br(0xD0, "io_n")
    a.abs(0xBD, "io_r").b(0xC5, 0x02).br(0xD0, "io_n").abs(0xBD, "io_c").b(0xC5, 0x03).br(0xF0, "io_y")
    a.label("io_n").b(0xE8).br(0xD0, "io_l")
    a.label("io_x").abs(0x4C, "ic_x")
    a.label("io_y").abs(0x20, "ic_sq").b(0xA0, 0x00, 0xB1, 0x00, 0xC9, OW_ICE).br(0xF0, "io_x")
    a.b(0xA9, OW_ICE, 0x91, 0x00, 0xC8, 0x91, 0x00, 0xA0, 0x16, 0x91, 0x00, 0xC8, 0x91, 0x00)
    a.abs(0xAE, 0x0301)
    a.b(0xA5, 0x02, 0x4A, 0x4A, 0x18, 0x69, 0x21).abs(0x9D, 0x0302).abs(0x9D, 0x0307)
    a.b(0xA5, 0x02, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x85, 0x04, 0xA5, 0x03, 0x0A, 0x05, 0x04)
    a.abs(0x9D, 0x0303).b(0x09, 0x20).abs(0x9D, 0x0308)
    a.b(0xA9, 0x02).abs(0x9D, 0x0304).abs(0x9D, 0x0309)
    a.b(0xA9, OW_ICE).abs(0x9D, 0x0305).abs(0x9D, 0x0306).abs(0x9D, 0x030A).abs(0x9D, 0x030B)
    a.b(0xA9, 0xFF).abs(0x9D, 0x030C)
    a.b(0x8A, 0x18, 0x69, 0x0A).abs(0x8D, 0x0301).abs(0x4C, "ic_x")
    ow = [(scr, r, c) for scr, sq in sorted(OW_FREEZE.items()) for r, c in sq]
    assert len(ow) < 255
    a.label("io_s").b(*[x[0] for x in ow], 0xFF)
    a.label("io_r").b(*[x[1] for x in ow])
    a.label("io_c").b(*[x[2] for x in ow])
    # ic_q: the square ($02 row, $03 column) into $04's next 2 bits: 0 ice, 3 water (its blue), 2 else
    a.label("ic_q").abs(0x20, "ic_sq").b(0x06, 0x04, 0x06, 0x04, 0xA0, 0x00, 0xB1, 0x00, 0xC9, ICE_TILE)
    a.br(0xF0, "ic_qr").b(0xC9, WATER_TILE).br(0xD0, "ic_q2").b(0xA5, 0x04, 0x09, 0x01, 0x85, 0x04)
    a.label("ic_q2").b(0xA5, 0x04, 0x09, 0x02, 0x85, 0x04)
    a.label("ic_qr").b(0x60)
    # ic_sq: ($00) = PlayAreaTiles + 44 * column + 2 * row (Y lost)
    a.label("ic_sq").b(0xA9, PLAY & 0xFF, 0x85, 0x00, 0xA9, PLAY >> 8, 0x85, 0x01)
    a.b(0xA5, 0x02, 0x0A, 0x18, 0x65, 0x00, 0x85, 0x00).br(0x90, "ic_s1").b(0xE6, 0x01)
    a.label("ic_s1").b(0xA4, 0x03).br(0xF0, "ic_sr")
    a.label("ic_sl").b(0xA5, 0x00, 0x18, 0x69, 44, 0x85, 0x00).br(0x90, "ic_s2").b(0xE6, 0x01)
    a.label("ic_s2").b(0x88).br(0xD0, "ic_sl")
    a.label("ic_sr").b(0x60)


def apply(rom: bytearray, g) -> None:
    from .stats import COMMON_BG, _tile
    o = COMMON_BG + 16 * OW_ICE
    assert all(x == 0 for x in rom[o:o + 16]), "rods: the ice tile is not blank"
    rom[o:o + 16] = _tile(OW_ICE_ART)
    red_shot(rom)                       # (owner 2026-12-15)
    c = R.find(rom, 7, bytes.fromhex("b5ac0a903d") + BOOM_BYTES, "rods: the shot's end")
    R.patch(rom, 7, c + 5, BOOM_BYTES, bytes([0xA2, g.fn("BOOM"), 0x20, GATE & 0xFF, GATE >> 8]), "rods: the shot's end")
    c = R.find(rom, 7, ICE_BYTES + bytes.fromhex("b598"), "rods: the shot's flight")
    R.patch(rom, 7, c, ICE_BYTES, bytes([0xA2, g.fn("ICE"), 0x20, GATE & 0xFF, GATE >> 8]), "rods: the shot's flight")


# (owner 2026-12-15) the Fire Rod's shot red: the projectiles' draw (fixed bank $F3A6: LDA $15 / AND #$03 - the frame's
# palette, every shot and beam flashes) becomes JSR SPAL (WRAM, bank 1's copy): object $0E a rod's shot ($AC bit 7)
# with the Fire Rod in use: palette 2 (red); else the game's
SPAL_AT, SPAL_OLD = 0xF3A6, bytes.fromhex("a5152903")


def red_shot(rom: bytearray) -> None:
    from . import space
    a = Asm(space.next_free(rom, "wram1") - 0x3870)       # (its WRAM address)
    a.b(0xE0, 0x0E).br(0xD0, "sp_v").b(0xB5, 0xAC).br(0x10, "sp_v").abs(0xAD, WSEL).b(0xC9, 0x02).br(0xD0, "sp_v")
    a.b(0xA9, 0x02, 0x60)
    a.label("sp_v").b(0xA5, 0x15, 0x29, 0x03, 0x60)
    code = a.bytes()
    assert space.alloc(rom, "wram1", code) - 0x3870 == a.org
    R.patch(rom, 7, SPAL_AT, SPAL_OLD, bytes([0x20, a.org & 0xFF, a.org >> 8, 0xEA]), "rods: the Fire Rod's red shot")
