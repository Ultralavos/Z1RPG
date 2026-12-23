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
# (owner 2026-12-18) a mugger (z1rpg.secondq's 2Q dungeons): three stat losses, one to take - each amount shown as a
# price with a minus (the cave's flags: prices shown, amounts negative; nothing paid), his shutters open after (the
# room's money or life trigger); stats' BOOST takes the stat away (MUGR / MUGA)
MUG_TEXT = ["A SACRIFICE IS", "REQUIRED TO PASS!"]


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
    from .stats import MUGR, MUGA
    muggers = choice.get("muggers", [])
    men = [(lv, rm, st, None) for lv, rm, st in choice["men"]] + [(lv, rm, st, am) for lv, rm, st, am in muggers]
    b1 = lambda x: R.off(1, x)
    from .people import BOMB_ROUTINE            # (owner 2026-12-19: z1rpg.people - a level with a bomb man: his
    bomb = choice.get("bomb_levels", ())        #  routine, the stat old men's stub before it)
    for lv in bomb:
        if lv not in {m[0] for m in men}:
            r = BOMB_ROUTINE
            rom[b1(TABLE) + 2 * lv:b1(TABLE) + 2 * lv + 2] = bytes([r & 0xFF, r >> 8])
    if bomb:                                    # (0.222: the bomb man's frame routine in those levels too)
        from .people import bomb_update, BOMB_LEVELS_VANILLA
        bomb_update(rom, set(BOMB_LEVELS_VANILLA) | set(bomb))
    if not men:
        return
    from . import quotes
    from . import gambit_rpg
    gw = gambit_rpg.men_wares()                 # (the test branch: items in place of 1-3 boosts, their own words)
    QUOTE = quotes.add(rom, gambit_rpg.TEXT if gw else TEXT)
    QUOTE2 = quotes.add(rom, MUG_TEXT) if muggers else QUOTE
    from . import secondq                       # (the test branch, owner 2026-12-23: the item muggers' own words)
    imk = set(secondq.ITEM_MUGGERS) if gw else set()
    imq = [bool((tuple(st), tuple(am)) in imk) for _n, _c, st, am in muggers]
    QUOTE3 = quotes.add(rom, gambit_rpg.ITEM_MUG_TEXT) if any(imq) else QUOTE2
    if muggers:
        cave_patches(rom)
    nstat = len(choice["men"])
    vanilla = {lv: rom[b1(TABLE) + 2 * lv] | rom[b1(TABLE) + 2 * lv + 1] << 8 for lv, _, _, _ in men}
    vanilla.update({lv: BOMB_ROUTINE for lv in bomb if lv in vanilla})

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
        if gw:
            a.abs(0x8C, gambit_rpg.GM)          # (his number: z1rpg.gambit_rpg's GTR)
        a.b(0xA2, 0x02).label("sv").abs(0xBD, WARES).b(0x48).abs(0xBD, PRICES).b(0x48)
        a.b(0xA9, 0x00).abs(0x9D, PRICES).b(0xCA).br(0x10, "sv")
        a.abs(0xB9, "w0").abs(0x8D, WARES).abs(0xB9, "w1").abs(0x8D, WARES + 1)
        a.abs(0xB9, "w2").b(0x09, 0x40).abs(0x8D, WARES + 2)                  # (cave 1's flag: its third ware's $40)
        a.b(0xA9, 0xFF).abs(0x8D, MUGR).b(0xC0, nstat).br(0x90, "ch_c")      # (a mugger: past the stat men)
        a.b(0xA5, 0xEB).abs(0x8D, MUGR)          # (his offer stands: BOOST's - every CHOICE sets MUGR, so a stat
                                                 #  boost from anyone else never finds it)
        a.b(0x98, 0x38, 0xE9, nstat).abs(0x8D, MUGA)                             # (his number, for BOOST's amounts)
        for k in range(3):                      # (his amounts shown as prices: his wares' flags - w0, w2 - minus)
            a.abs(0xB9, f"a{k}").abs(0x8D, PRICES + k)
        a.label("ch_c").abs(0xAE, SAVX).abs(0x20, INIT_CAVE)
        a.abs(0xAD, MUGR).b(0xC5, 0xEB).br(0xF0, "ch_q2").b(0xA9, 2 * QUOTE).br(0xD0, "ch_q")
        a.label("ch_q2")
        if any(imq):                            # (each mugger's words by his number: MUGA)
            a.abs(0xAC, MUGA).abs(0xB9, "m_q2")
        else:
            a.b(0xA9, 2 * QUOTE2)
        a.label("ch_q").abs(0x8D, 0x0415)
        a.b(0xA2, 0x00).label("rs").b(0x68).abs(0x9D, PRICES).b(0x68).abs(0x9D, WARES).b(0xE8, 0xE0, 0x03)
        a.br(0xD0, "rs").abs(0xAE, SAVX).b(0x60)
        for name, at in tables.items():         # (the tables: in "bank1q" - "bank1" is short)
            a.labels[name] = at
        return a

    # the tables (bank 1's other free run): the men's wares (a mugger's: w0 $80 - amounts negative; w2 $80 - prices
    # shown), the muggers' amounts, the men's levels and rooms, the levels' own routines (address - 1)
    tabs = []

    def put(name, bs, less=0):
        tabs.append((name, bytes(bs), less))
    for k in range(3):
        put(f"w{k}", [(gw[(lv, rm)][k] if (lv, rm) in gw else FIRST_ITEM + offer[k])
                      | (0x80 if am and k != 1 else 0) for lv, rm, offer, am in men])
    for k in range(3):
        put(f"a{k}", [am[k] for _, _, _, am in men[nstat:]], nstat)
    if any(imq):
        put("m_q2", [2 * (QUOTE3 if q else QUOTE2) for q in imq])
    put("m_lv", [lv for lv, _, _, _ in men])
    put("m_rm", [room for _, room, _, _ in men])
    lvs = range(min(vanilla), max(vanilla) + 1)
    put("v_hi", [(vanilla.get(lv, 0) - 1) >> 8 & 0xFF for lv in lvs], min(vanilla))
    put("v_lo", [(vanilla.get(lv, 0) - 1) & 0xFF for lv in lvs], min(vanilla))
    # (0.168: bank 1 is short) the code's room first, then each table where there is room: "bank1b", "bank1", "bank1q"
    tables = {name: 0x8000 for name, _, _ in tabs}
    size = len(build(space.next_free(rom, "bank1")).final())
    org = space.alloc(rom, "bank1", b"\xff" * size)
    for name, bs, less in tabs:
        for region in ("bank1b", "bank1", "bank1q"):    # (room kept for what comes after: z1rpg.trade's, the quotes')
            if space.left(rom, region) >= len(bs) + {"bank1b": 0, "bank1": 45, "bank1q": 130}[region]:
                tables[name] = space.alloc(rom, region, bs) - less if bs else 0x8000 - less
                break
        else:
            raise ValueError("statmen: no room in bank 1 for the old men's tables")
    a = build(org)
    code = a.final()
    assert len(code) == size
    rom[b1(org):b1(org) + size] = code
    for lv in vanilla:
        t = a.labels["scan"]
        rom[b1(TABLE) + 2 * lv:b1(TABLE) + 2 * lv + 2] = bytes([t & 0xFF, t >> 8])


PST = 0x0171                            # RAM (the stack page's unused bottom): how many boosts' plus tiles are blank


def refresh(a, buf: int) -> None:
    """(owner 2026-12-18) In z1rpg.mapcomp's refresh (an odd call, X the tile buffer's next record): in a mugger's
    room while his offer stands (stats' MUGR) the boosts show their letters only - one plus tile blanked a call
    (CHR RAM: $1000 + 16 * $47 + 32k); away, put back. Then past the record (rf_x); nothing to do: on (pl_n)."""
    from .stats import MUGR, MUG_AMOUNTS
    if not MUG_AMOUNTS:
        return
    plus = tiles()[0][1]
    a.abs(0xAD, PST).b(0xC9, 0x06).br(0x90, "pl_ok").b(0xA9, 0x05).abs(0x8D, PST)  # (power-on garbage: all put back)
    a.label("pl_ok").b(0xA0, 0x00, 0xA5, 0xEB).abs(0xCD, MUGR).br(0xD0, "pl_t").b(0xA0, 0x05)
    a.label("pl_t").b(0x98).abs(0xCD, PST).br(0xF0, "pl_n").br(0x90, "pl_dn")
    a.abs(0xAD, PST).abs(0xEE, PST).abs(0x20, "pl_a").b(0xA0, 0x10, 0xA9, 0x00)
    a.label("pl_z").abs(0x9D, buf + 3).b(0xE8, 0x88).br(0xD0, "pl_z").br(0xF0, "pl_e")
    a.label("pl_dn").abs(0xCE, PST).abs(0xAD, PST).abs(0x20, "pl_a").b(0xA0, 0x00)
    a.label("pl_c").abs(0xB9, "pl_p").abs(0x9D, buf + 3).b(0xE8, 0xC8, 0xC0, 0x10).br(0xD0, "pl_c")
    a.label("pl_e").b(0xE8, 0xE8, 0xE8).abs(0x4C, "rf_x")
    tile = 0x1000 + 16 * (FIRST_TILE + 1)
    a.label("pl_a").b(0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, tile & 0xFF).abs(0x9D, buf + 1)
    a.b(0xA9, tile >> 8).abs(0x9D, buf).b(0xA9, 0x10).abs(0x9D, buf + 2).b(0x60)
    a.label("pl_p").b(*plus)
    a.label("pl_n")


def cave_patches(rom: bytearray) -> None:
    """(owner 2026-12-18) A mugger's prices (the cave's flags, $0413: amounts negative, $80) without the rupee: bank
    1's cave draw - the rupee sprite (only when prices show and amounts aren't negative) and the price row's "x"
    (blank when negative: its LDA #$21 / STA $0305 is the template's own byte, spare)."""
    a = Asm(space.next_free(rom, "bank1q"))
    a.label("rp").abs(0xAD, 0x0413).b(0x29, 0x88, 0x49, 0x08, 0x60)        # (0: draw the rupee)
    a.label("rx").abs(0xAD, 0x0413).br(0x10, "rx_r").b(0xA9, 0x24).abs(0x8D, 0x0305)
    a.label("rx_r").b(0x60)
    code = a.final()
    assert space.alloc(rom, "bank1q", code) == a.org
    rp, rx = a.labels["rp"], a.labels["rx"]
    R.patch(rom, 1, 0x8774, bytes.fromhex("ad1304290 8f00f".replace(" ", "")),
            bytes([0x20, rp & 0xFF, rp >> 8, 0xEA, 0xEA, 0xD0, 0x0F]), "statmen: the cave's rupee")
    R.patch(rom, 1, 0x8795, bytes.fromhex("a9218d0503"), bytes([0x20, rx & 0xFF, rx >> 8, 0xEA, 0xEA]),
            "statmen: the price row's x")