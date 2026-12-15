"""The stat old men (owner 2026-12-14; owner 2026-12-15: every old man in levels 1-8, not the bomb upgrade men - one
each in 1-5 and 7, two each in 6 and 8) offer three stat boosts - three of HP, MP, STR, INT, DEF, the seed's for each - "TAKE ANY ONE YOU WANT.":
Link takes one, the other two vanish, and the old man is gone for good (the room's item-taken bit, the game's).

The boosts are items $25-$29 (HP, MP, STR, INT, DEF), drawn as their HUD names over a plus (tiles $46-$4F, white:
z1rpg.quest's NEW_ITEMS / FD); taken, bank 8's BOOST adds the seed's amount (stats' BOOSTS) as a level's gain does
(HP: max HP and HP; MP: max MP and MP). Amounts (owner 2026-12-14: rolled per seed, about 150% of a level's average
gain - HP 10, MP 4, the rest 2.5): BOOST_RANGES.

How (as the Gambitomizer's gambit.oldman): InitUnderworldPerson's jump table (bank 1 $8A07 + 2 * level) goes, for a
level with a stat old man, to a stub (bank 1's free run): in his room, CHOICE; else the level's own routine. CHOICE
makes him the take-any old man ($6B), puts his three boosts in cave 1's wares (RAM $6A81, no prices) for InitCave
($85D0), then puts cave 1's back. His words (owner 2026-12-14): "YOU RESCUED ME! LET ME MAKE YOU STRONGER!" (spare
own quote, z1rpg.quotes - owner 2026-12-14: quote $1D was level 6's room $6A old man's, Gohma's hint).
"""
from . import rom as R, space
from .asm import Asm
from .stats import FONT, _tile, SAVX

# (level, room) of every old man in levels 1-8: in levels 1, 2, 5 and 7 a type $4F person is no old man (bank 1
# $8A23: the bomb upgrade man - Level 5's $17, Level 7's $48); in 3, 4, 6 and 8 every person is one ($8A69: words only)
# (Level 5's hidden old man, $15, is gone since 0.050: his room is Level 2's item cellar)
CANDIDATES = ((1, 0x41), (2, 0x1F), (3, 0x2B), (4, 0x00), (5, 0x67), (6, 0x0B), (6, 0x6A), (7, 0x5B), (8, 0x3B),
              (8, 0x3D))
NAMES = ("HP", "MP", "ST", "IN", "DF")          # items $25-$29
FIRST_ITEM = 0x25
BOOST_RANGES = ((12, 18), (5, 7), (3, 5), (3, 5), (3, 5))     # (owner 2026-12-14: about 150% of a level's average)
FIRST_TILE = 0x46
TABLE = 0x8A07                          # bank 1: InitUnderworldPerson's jump table (entry = level)
INIT_CAVE = 0x85D0
WARES, PRICES = 0x6A81, 0x6ABD          # cave 1's three items and prices (RAM), as InitCave reads them
TAKE_ANY = 0x6B
TEXT = ["YOU RESCUED ME!", "LET ME MAKE YOU", "STRONGER!"]


def roll(rng) -> dict:
    """The seed's stat old men: {"men": [(level, room, (three stat numbers 0-4))], "amounts": (HP, MP, STR, INT,
    DEF)}."""
    men = sorted(CANDIDATES)
    return {"men": [(lv, room, tuple(rng.sample(range(5), 3))) for lv, room in men],
            "amounts": tuple(rng.randint(lo, hi) for lo, hi in BOOST_RANGES)}


def tiles():
    plus = ["........", "...3....", "...3....", ".33333..", "...3....", "...3....", "........", "........"]
    out = []
    for name in NAMES:
        a, b = FONT[name[0]], FONT[name[1]]
        top = ["........"] * 3 + [(a[i] + "." + b[i] + ".").replace("X", "3") for i in range(5)]
        out.append((_tile(top), _tile(plus)))
    return out


def apply(rom: bytearray, choice: dict) -> None:
    from .stats import COMMON_BG
    for k, (top, bottom) in enumerate(tiles()):
        for t, data in ((FIRST_TILE + 2 * k, top), (FIRST_TILE + 2 * k + 1, bottom)):
            o = COMMON_BG + 16 * t
            assert all(x == 0 for x in rom[o:o + 16]), f"statmen: tile {t:#x} not blank"
            rom[o:o + 16] = data
    men = choice["men"]
    if not men:
        return
    b1 = lambda x: R.off(1, x)
    from . import quotes
    QUOTE = quotes.add(rom, TEXT)
    vanilla = {lv: rom[b1(TABLE) + 2 * lv] | rom[b1(TABLE) + 2 * lv + 1] << 8 for lv, _, _ in men}

    def build(org):
        # (owner 2026-12-15: 10 men - a table, not code per man) the level ($10) and room ($EB) looked up in the
        # men's (Y: his number, for his wares), else the level's own routine (its address - 1 pushed: RTS to it)
        a = Asm(org)
        a.label("scan").b(0xA0, len(men) - 1)
        a.label("sc_l").abs(0xB9, "m_lv").b(0xC5, 0x10).br(0xD0, "sc_n").abs(0xB9, "m_rm").b(0xC5, 0xEB)
        a.br(0xF0, "choice")
        a.label("sc_n").b(0x88).br(0x10, "sc_l")
        a.b(0xA4, 0x10).abs(0xB9, "v_hi").b(0x48).abs(0xB9, "v_lo").b(0x48, 0x60)
        a.label("choice").abs(0x8E, SAVX).b(0xA9, TAKE_ANY).abs(0x8D, 0x0350)
        a.b(0xA2, 0x02).label("sv").abs(0xBD, WARES).b(0x48).abs(0xBD, PRICES).b(0x48)
        a.b(0xA9, 0x00).abs(0x9D, PRICES).b(0xCA).br(0x10, "sv")
        a.abs(0xB9, "w0").abs(0x8D, WARES).abs(0xB9, "w1").abs(0x8D, WARES + 1)
        a.abs(0xB9, "w2").b(0x09, 0x40).abs(0x8D, WARES + 2)                  # (cave 1's flag: its third ware's $40)
        a.abs(0xAE, SAVX).abs(0x20, INIT_CAVE).b(0xA9, 2 * QUOTE).abs(0x8D, 0x0415)
        a.b(0xA2, 0x00).label("rs").b(0x68).abs(0x9D, PRICES).b(0x68).abs(0x9D, WARES).b(0xE8, 0xE0, 0x03)
        a.br(0xD0, "rs").abs(0xAE, SAVX).b(0x60)
        for k in range(3):
            a.label(f"w{k}").b(*[FIRST_ITEM + offer[k] for _, _, offer in men])
        a.label("m_lv").b(*[lv for lv, _, _ in men])
        a.label("m_rm").b(*[room for _, room, _ in men])
        lvs = range(min(vanilla), max(vanilla) + 1)
        a.label("v_hi").b(*[(vanilla.get(lv, 0) - 1) >> 8 & 0xFF for lv in lvs])
        a.label("v_lo").b(*[(vanilla.get(lv, 0) - 1) & 0xFF for lv in lvs])
        a.labels["v_hi"] -= min(vanilla)
        a.labels["v_lo"] -= min(vanilla)
        return a

    a = build(space.next_free(rom, "bank1"))
    a.final()
    a = build(space.next_free(rom, "bank1"))
    assert space.alloc(rom, "bank1", a.final()) == a.org
    for lv in vanilla:
        t = a.labels["scan"]
        rom[b1(TABLE) + 2 * lv:b1(TABLE) + 2 * lv + 2] = bytes([t & 0xFF, t >> 8])
