"""(0.228, owner 2026-12-22) Lag: no dungeon room holds 8 of the monsters that slow the game down.

Every level's count table is 3, 5, 6, 8 (the overworld's 1, 4, 5, 6). Emulator tests (0.227, Level 1, 600 frames
each, RPG on and off alike): 6 of a kind run clean, 7 lag now and then, 8 lag one frame in three - Goriyas (their
boomerangs) and Vires worst, then Darknuts, Gibdos, Stalfos, Like Likes, Ropes; Zols a little. Keese, Gels,
Wizzrobes, Pols Voice and Wallmasters run clean at 8. So, last of the build, a room of 8 (count index 3) whose
monsters are any but those becomes a room of 6 (index 2) - a mixed group too when any of its members is one of them.
Bosses and staircases are left alone."""
from . import rom as R

GRIDS = (0x8700, 0x8A00, 0x8D00, 0x9000)        # (bank 6: 1Q levels 1-6, 7-9; 2Q levels 1-6, 7-9)
LEVEL_INFO = 0x9300                             # (bank 6: levels 0-9, $FC bytes each; the counts at +$24)
MIXED_PTRS, MIXED_FIRST, MIXED_N = 0x873F, 0x62, 0x1E      # (bank 5's mixed groups: pointers, their codes)
LIGHT = {0x1B, 0x1C, 0x1D, 0x14, 0x15, 0x23, 0x24, 0x16, 0x27}     # Keese, Gels, Wizzrobes, Pols Voice, Wallmasters
HEAVY = {0x05, 0x06, 0x0B, 0x0C, 0x12, 0x13, 0x17, 0x28, 0x2A, 0x30}
CAP_FROM, CAP_TO = 3, 2                         # (count index 3, 8 monsters -> 2, 6)
VARIETY = False                                 # (0.267, owner 2026-12-29: enemy variety, with the enemy shuffle - a mixed group
LAG_CAP = 6                                     #  capped only when more than LAG_CAP of its 8 are ones that lag)


def _mixed(rom) -> dict:
    out = {}
    for i in range(MIXED_N):
        p = rom[R.off(5, MIXED_PTRS + 2 * i)] | rom[R.off(5, MIXED_PTRS + 2 * i + 1)] << 8
        out[MIXED_FIRST + i] = list(rom[R.off(5, p):R.off(5, p) + 8])
    return out


def cap(rom) -> int:
    """The rooms changed in place; returns how many."""
    for lv in range(1, 10):                     # (only with the game's own counts: 6 at index 2, 8 at index 3)
        q = rom[R.off(6, LEVEL_INFO + lv * 0xFC + 0x24):R.off(6, LEVEL_INFO + lv * 0xFC + 0x28)]
        if q[CAP_TO] != 6 or q[CAP_FROM] != 8:
            return 0
    mixed, n = _mixed(rom), 0
    for g in GRIDS:
        for r in range(0x80):
            c, d = R.off(6, g + 0x100 + r), R.off(6, g + 0x180 + r)
            if rom[d] & 0x3F in (0x3E, 0x3F) or rom[c] >> 6 != CAP_FROM:
                continue
            typ = (rom[c] & 0x3F) | (0x40 if rom[d] & 0x80 else 0)
            if typ in mixed and VARIETY:
                if sum(1 for m in mixed[typ] if m in HEAVY) <= LAG_CAP:
                    continue
            if typ in HEAVY or (typ in mixed and set(mixed[typ]) & HEAVY):
                rom[c] = (rom[c] & 0x3F) | CAP_TO << 6
                n += 1
    return n
