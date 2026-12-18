"""Drops and refills (owner 2026-12-14).

  mini potion   item $2A: a small blue potion the size of a small heart (tiles $50/$51, z1rpg.quest's NEW_ITEMS);
                taken, MP + MINI_MP (at most max MP: stats' BOOST). Two of group A's single rupees (the drop group of
                the red Octoroks, red Tektites, red Moblins, blue Leevers, red Wizzrobes), one of group B's single
                hearts (the money group: Wallmasters, Ghini, blue Tektites, red Leevers, Zols, Ropes, Stalfos, Pols
                Voice) and one of group D's (the blue Darknuts' group) drop it instead (bank 4 $B042: four tables of
                ten).
  small heart   HP + 10; a fairy HP + 50 and MP + 50 (stats' HEART); a fairy fountain fills HP and MP (stats' HSTEP).
"""
from . import rom as R

MINI_POTION = 0x2A
MINI_MP = 10                            # (owner 2026-12-14: drops and the shops alike)
SMALL_HEART_HP, FAIRY_HP = 10, 50
FAIRY_MP = 50                           # (0.159, owner 2026-12-18) a fairy's MP too
TILE = 0x50
DROPS = 0xB042                          # bank 4: the drop tables, A-D, ten each
RUPEE, HEART = 0x18, 0x22
SWAPS = ((0, 3, RUPEE), (0, 8, RUPEE), (1, 2, HEART), (3, 4, HEART))     # (table, place, the game's item)
ART = """
........
........
........
..1111..
..1221..
...11...
...11...
..1111..
..1321..
..1221..
..1231..
..1231..
..1221..
..1111..
........
........"""   # (owner 2026-12-14: the owner's own drawing; blue)


def apply(rom: bytearray) -> None:
    from .stats import COMMON_BG, _tile
    rows = ART.strip("\n").split("\n")
    for t, data in ((TILE, _tile(rows[:8])), (TILE + 1, _tile(rows[8:]))):
        o = COMMON_BG + 16 * t
        assert all(x == 0 for x in rom[o:o + 16]), f"drops: tile {t:#x} not blank"
        rom[o:o + 16] = data
    tables = bytes.fromhex("22182218231822221818" "0f182218 0f2221181818".replace(" ", ""))
    c = R.find(rom, 4, tables, "drops: the drop tables")
    for table, place, old in SWAPS:
        o = R.off(4, c + 10 * table + place)
        assert rom[o] == old, "drops: the drop tables"
        rom[o] = MINI_POTION
