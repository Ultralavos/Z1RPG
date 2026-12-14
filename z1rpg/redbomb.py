"""The red bomb upgrade (owner 2026-12-14): item $2B, a red bomb with a plus. Taken (stats' BOOST): bombs' capacity
+ 4 ($067C) and the bag filled; from then on (RED, $066B - an unused inventory byte, saved with the file, cleared
for a new one) bombs are red (the bombs' palette, WRAM $72EC + 1: 2) and deal 50 + INT / 2 (rounded down; stats'
DRAW). Where Link finds it: to decide (it is no shop's or old man's ware yet).
"""
from . import rom as R

RED_BOMB = 0x2B
RED = 0x066B
CAPACITY = 4
RED_BASE = 50
BOMB_PAL = 0x72EC + 1                   # (WRAM) the bombs' palette by inventory place
TILE = 0x52
ART = """
........
........
.....3..
....3...
...22...
..1111..
.121111.
11131111
11333111
11131111
.111111.
..1111..
........
........
........
........"""


def apply(rom: bytearray) -> None:
    from .stats import COMMON_BG, _tile
    rows = ART.strip("\n").split("\n")
    for t, data in ((TILE, _tile(rows[:8])), (TILE + 1, _tile(rows[8:]))):
        o = COMMON_BG + 16 * t
        assert all(x == 0 for x in rom[o:o + 16]), f"redbomb: tile {t:#x} not blank"
        rom[o:o + 16] = data
