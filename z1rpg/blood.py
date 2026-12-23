"""The blood sword's look (0.139, owner 2026-12-17): the top weapon (tier 5) was drawn in the monsters' palette (3),
which each level (and room) sets its own way - its red, black and teal on the overworld only. Now the red palette
(2, as the magical sword's) with the sword's pictures redrawn at tier 5: the blade and its edge red (color 1), the
hilt orange (color 2) - the owner's pick "B" of the pictures shown.

The pictures: the sprite table's sword tiles (TILES: the swing's upright and level ones, the item's), shared by every
sword - so written while Link has the blood sword, the game's back otherwise. z1rpg.mapcomp's refresh writes one
tile in its third slot's turn (every 8 frames; all eight in 64): the redrawn one at tier 5, else the game's (a file
with the blood sword left for one without). The tile: TOGGLE / 8 (0.141: no byte of its own - $6513 was file 2's active flag).
"""
TILES = (0x20, 0x21, 0x82, 0x83, 0x84, 0x85, 0x48, 0x49)    # (the swing upright, level (and the beam's), the item)
ORIG = [bytes(16)] * len(TILES)         # (stats' build: the ROM's own)


LOWER = 20164                           # (file) the sprite table's tiles from $80 (every area's: the level sword's)


def load(rom) -> None:
    from .stick import SPRITE_PATTERNS

    def at(t):
        return SPRITE_PATTERNS + 16 * t if t < 0x70 else LOWER + 16 * (t - 0x80)
    ORIG[:] = [bytes(rom[at(t):at(t) + 16]) for t in TILES]   # (0.241: no check of the pictures - a ROM with its
                                                                 #  own sprites has its own sword, redrawn as well)


def redraw(t: bytes) -> bytes:
    """Colors 1 and 3 -> 1 (red), 2 stays (orange): plane 1 loses the pixels plane 0 has."""
    return bytes(t[:8]) + bytes(t[8 + k] & ~t[k] & 0xFF for k in range(8))


def refresh(a, buf: int) -> None:
    """z1rpg.mapcomp's refresh, its third slot's turn (X the tile buffer's next record): one sword tile; X past it."""
    from .stick import TIER
    from .mapcomp import RFO, RFC
    n = len(TILES)
    from .mapcomp import TOGGLE
    assert n == 8
    # (0.150: lag) only with the blood sword (tier 5): the tiles are the game's own till then
    a.label("bl_go").abs(0xAD, TIER).b(0xC9, 0x05).br(0xF0, "bl_y").abs(0x4C, "rf_x")
    a.label("bl_y").abs(0xAD, TOGGLE).b(0x4A, 0x4A, 0x4A, 0x29, 0x07, 0xA8)     # (the tile: TOGGLE / 8 - one a turn)
    a.abs(0xB9, "bl_hi").abs(0x9D, buf).abs(0xB9, "bl_lo").abs(0x9D, buf + 1).b(0xA9, 0x10).abs(0x9D, buf + 2)
    a.b(0x98, 0x0A, 0x0A, 0x0A, 0x0A).abs(0x8D, RFO)
    a.abs(0xAD, TIER).b(0xC9, 0x05).br(0xD0, "bl_o").abs(0xAD, RFO).b(0x18, 0x69, 16 * n).abs(0x8D, RFO)
    a.label("bl_o").abs(0xAC, RFO).b(0xA9, 0x10).abs(0x8D, RFC)
    a.label("bl_l").abs(0xB9, "bl_t").abs(0x9D, buf + 3).b(0xC8, 0xE8).abs(0xCE, RFC).br(0xD0, "bl_l")
    a.b(0xE8, 0xE8, 0xE8).abs(0x4C, "rf_x")
    a.label("bl_hi").b(*[(16 * t) >> 8 for t in TILES])          # (the sprite table, $0000)
    a.label("bl_lo").b(*[(16 * t) & 0xFF for t in TILES])
    a.label("bl_t")
    for t in ORIG:
        a.b(*t)
    for t in ORIG:
        a.b(*redraw(t))
