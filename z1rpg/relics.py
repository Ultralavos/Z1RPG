"""Relics (owner 2026-12-25; the test branch; the Gambitomizer's gambit.relics): a Relics flag. Seven to start, each
the same with RPG on or off, Gambitomize on or off, Shrines on or off:

  Key Duplicator             each small key Link picks up counts as two                        150
  Anti-Statue Charm          the statues never fire                                             75
  Skull Ring                 bubbles can't touch Link                                          100
  Ghost Farmer Charm         every Ghini Link kills drops a blue rupee                         100
  Ember Hourglass            fireballs fly at half speed                                        75
  Stone of the Broken Shield Darknuts can't block from the front (shops and shrines only)      200
  Bomb Bag of Replenishment  a bomb every 10 kills                                             150

(base prices in a shop, each with the economy's +-20%; old men, the deck and shrines: free). No prerequisites.

Where (each relic at most once a seed; Link holds 3 at most - shown above the item screen's top row;
a fourth: the spot's usual fallback):
  RPG off, Gambitomize off   shop A's and shop B's magic shield slots, the potion shop's middle slot (3 fixed)
  RPG on, Gambitomize off    shop A's middle slot (its bombs), the potion shop's middle slot (2 fixed)
  Gambitomize                the item deck up to 2 (blue potions the rest); "relic 1" / "relic 2" cards for the old
                             men and the gambitomized shops (one relic at most to a pair / a shop's three)
  Shrines                    relic 1 / relic 2 in each prize pool (z1rpg.shrines' RELIC_PRIZES)
A "relic 1" / "relic 2" card: a random relic not already dealt this seed.

Item codes $2C-$32 (z1rpg.mapcomp's numbered maps' - the build turns Maps and compasses: Yes into Inside with
Relics on). Owned: OWNED ($0673, an inventory byte the game never uses - saved with the file), bit k relic k.

Done (2026-12-25): the flag and plan; the items (pictures, draw, take); the fixed shop slots and their fallback;
Link's relics above the item screen's top row (sprites, their own palettes); the seven effects; Gambitomize (deck,
old men, shops - "relic 1" / "relic 2" cards, one to a pair or a shop) and the shrines' pools. A relic Link can't
get (owned, or MAX_HELD held): Gambitomize's fallback (a blue potion, a bomb pack in a shop - shown and given); a
shrine prize without Gambitomize gives a blue potion (it still shows the relic). Later: RPG on's number relics.

Notes for milestone 2 (2026-12-25, found in the emulator):
  pictures  an 8x16 sprite's tile byte odd = CHR $1000 (the background's table: COMMON_BG's ROM, file 34703),
            even = CHR $0000 (SPRITE_PATTERNS, file 32911) - z1rpg.redbomb's $52/$53 drawn by tile byte $53.
            Blank at runtime with RPG on: CHR $1000 $56-$59 only (z1rpg.mapcomp's two number slots, free without
            numbered maps) - two pictures; $5A/$5B are z1rpg.stick's hiding sprite; the rest the HUD's or a
            level's. RPG off: COMMON_BG $30-$56 blank in ROM (to check at runtime). More relics than slots: load
            pictures as needed (the tile buffer, as z1rpg.mapcomp's number slots).
  draw      RPG on: z1rpg.quest's FD ($E71D) - codes FIRST..LAST go to MCG (maps): relics' first. RPG off:
            z1rpg.mapv's FD / TK hooks (only with numbered maps - never with Relics) - a like pair of hooks.
  take      RPG on: z1rpg.stick's TAKE (BOOST for $25-$40) and z1rpg.mapcomp's TK; RPG off: TakeItem's table read
            ($7391, mapv's TAKE_AT) - OWNED's bit, the cap of MAX_HELD."""
import random

ON = []                                 # (z1rpg.build: [1] with the Relics flag on)
CUR = {}
OWNED = 0x0673
FIRST = 0x2C                            # (set by the build: FIRST_OFF / FIRST_ON)
FIRST_OFF, FIRST_ON = 0x2C, 0x35        # (RPG off: the numbered maps' codes - its own maps are the game's $17;
                                        #  RPG on: the numbered compasses' - its own maps are numbered ($2C-$34, 0.225)
                                        #  but its compasses the game's $16 in their own level, and Relics keeps the
                                        #  maps and compasses there - owner 2026-12-26: maps were missing)


def set_mode(rpg: bool) -> None:
    global FIRST
    FIRST = FIRST_ON if rpg else FIRST_OFF
MAX_HELD = 3
# key: (name, base price, sprite palette, where it may be: None anywhere)
RELICS = {
    "key hoarder": ("Key Duplicator", 150, 2, None),
    "skull ring": ("Skull Ring", 100, 1, None),
    "ghost farmer charm": ("Ghost Farmer Charm", 100, 1, None),
    "ember hourglass": ("Ember Hourglass", 75, 2, None),
    "shield breaker": ("Stone of the Broken Shield", 200, 1, ("shop", "shrine")),
    "bomb bag of replenishment": ("Bomb Bag of Replenishment", 150, 1, None),
    "statue jammer": ("Anti-Statue Charm", 75, 2, None),     # (OWNED's bit 6 - BIT's V, its 3-byte test)
    "mercury boots": ("Mercury Boots", 150, 2, None),        # (owner 2026-12-28; RPG on only: OWNED's bit 7 - BIT's N)
}
RPG_ONLY = {"mercury boots"}
ORDER = list(RELICS)                    # (relic k: code FIRST + k, OWNED's bit k)
# (owner 2026-12-25) the fixed shop slots without Gambitomize: (dest, slot)
POTION, SHOP_A, SHOP_B = 0x1A, 0x1D, 0x1E
FIXED = {False: ((SHOP_A, 0), (SHOP_B, 0), (POTION, 1)),     # (RPG off: A's and B's magic shields, the potion shop)
         True: ((SHOP_A, 1), (POTION, 1))}                    # (RPG on: A's bombs, the potion shop)
SPREAD = 0.2                            # (the economy's +-20%)
# (owner 2026-12-25) the pictures: 16 rows of 8 (. 1 2 3: the palette's colors); five the Gambitomizer's own
PICTURES = {
    "mercury boots": ["........", "........", "3.222...", "33222...", ".3322...", ".3332...", "..222...", "..222...",
                      "..222...", "..222...", "..222...", "..222...", "..2222..", "..22222.", "..22222.", "........"],
    "shield breaker": ["........", "........", ".111.11.", "12221221", "12221221", "12331321", "12321221", "12221121",
                       "12212121", "12212221", "12212221", ".121221.", "..12121.", "...1.1..", "........", "........"],
    "bomb bag of replenishment": ["........", "..2112..", "...22...", "...11...", "..1221..", ".122221.", "12222321",
                                  "12223221", "12211221", "12111121", "12111121", "12211221", ".122221.", "..1111..",
                                  "........", "........"],
}


def picture(key) -> list:
    if key in PICTURES:
        return PICTURES[key]
    from gambit.relics import PICTURES as G
    return G[key]


def code(key) -> int:
    return FIRST + ORDER.index(key)


def plan(seed, rpg: bool, gamb: bool) -> dict:
    """The seed's relics (CUR): the fixed shop slots' without Gambitomize; the rest are dealt where they go (the deck,
    the old men, the gambitomized shops, the shrines) by take(). {} with the flag off."""
    CUR.clear()
    if not ON:
        return CUR
    rng = random.Random(f"z1rpg-relics-{seed}")
    deal = gamb if isinstance(gamb, dict) else {}
    CUR.update(rpg=rpg, gamb=bool(gamb), used=set(), shops={}, prices={}, rng=rng, dealt=[])
    for where, k in deal.get("relics", ()):     # (Gambitomize's deal: the deck, the old men, the shops)
        CUR["used"].add(k)
        CUR["dealt"].append((where, k))
    if not gamb:
        for spot in FIXED[rpg]:
            key = take(rng, "shop")
            CUR["shops"][spot] = key
            CUR["prices"][spot] = price(rng, key)
    return CUR


def take(rng, where: str, label: str = None):
    """A relic not dealt yet this seed that may go to where ("shop", "shrine", "deck", "old man"); None: none left.
    label: noted for the spoiler (the fixed shops note their own)."""
    left = [k for k in ORDER if k not in CUR["used"] and (RELICS[k][3] is None or where in RELICS[k][3])
            and (CUR.get("rpg") or k not in RPG_ONLY)]
    if not left:
        return None
    k = rng.choice(left)
    CUR["used"].add(k)
    if label:
        CUR["dealt"].append((label, k))
    return k


def price(rng, key) -> int:
    base = RELICS[key][1]
    return max(1, min(255, round(base * rng.uniform(1 - SPREAD, 1 + SPREAD))))


def spoiler() -> str:
    if not CUR:
        return ""
    from .spoiler import screen_name  # noqa: F401  (the screens: later, with the shops' places)
    names = {POTION: "the potion shops", SHOP_A: "shop A", SHOP_B: "shop B"}
    s = "\nRelics:\n"
    for (d, slot), key in CUR["shops"].items():
        s += f"  {RELICS[key][0]}: {names[d]} ({('left', 'middle', 'right')[slot]}), {CUR['prices'][(d, slot)]} rupees\n"
    for where, key in CUR.get("dealt", ()):
        s += f"  {RELICS[key][0]}: {where}\n"
    return s


# ---- milestone 2: RPG off - the items in the game ----------------------------------------------------------------
HC = 0x0193                             # (RAM, the stack page's unused bottom) the relics held, counted at a cave's start
TKK = 0x019E                            # (RAM) the relic being taken (RPG off's TK)
FDT = 0x019F                            # (RAM) the relic being drawn's tile (RPG off's FD)
POTION_CODE = 0x1F                      # a blue potion: a relic's fallback with MAX_HELD held
POTION_RAM = 0x065E                     # Link's potion (1 blue, 2 red)
TILES_OFF = 0x40                        # (CHR $1000 / COMMON_BG: relic k's picture at $40 + 2k, $41 + 2k - blank with
                                        #  RPG off; an 8x16 sprite's odd tile byte draws from there)


def _tile(rows) -> bytes:
    lo, hi = bytearray(8), bytearray(8)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            v = 0 if c == "." else int(c)
            lo[y] |= (v & 1) << (7 - x)
            hi[y] |= (v >> 1) << (7 - x)
    return bytes(lo + hi)


def _shops(rom: bytearray) -> None:
    """Both RPG modes: the fixed shop slots - the relic's code and price in the cave table; at the cave's start
    (after z1rpg.shopquote's SQ) a relic owned, or MAX_HELD held: the slot's own ware back."""
    from . import rom as R, space
    from .asm import Asm
    WARES, PRICES = 0x8600, 0x863C
    falls = []
    for (d, slot), key in CUR["shops"].items():
        at = R.off(6, WARES + 3 * (d - 0x10) + slot)
        falls.append((d, slot, rom[at], rom[at + 0x3C], code(key)))
        rom[at] = (rom[at] & 0xC0) | code(key)
        rom[at + 0x3C] = CUR["prices"][(d, slot)]
    from .smuggler import QUOTE_SITE
    cs = R.find(rom, 1, QUOTE_SITE + bytes([0x20]), "relics: the cave's start (after shopquote's JSR SQ)")
    prev = rom[R.off(1, cs + 8)] | rom[R.off(1, cs + 9)] << 8
    if not falls:                       # (Gambitomize: no fixed shop relics)
        return

    if CUR["rpg"]:                      # (RPG on: the check in bank 8 - code8 - through the gate; its fallback
        from .gate import GATE          #  wares and prices as the ROM has them now: the shops' prices are rolled
        t = _kept["asm"].labels         #  after bank 8's code)
        for k, (_, _, w, p_, _) in enumerate(falls):
            rom[R.off(8, t["cs_wv"] + k)] = w
            rom[R.off(8, t["cs_pv"] + k)] = p_
        st = bytes([0x20, prev & 0xFF, prev >> 8, 0xA2, _kept["fn"], 0x4C, GATE & 0xFF, GATE >> 8])
        reg = next(r for r in ("bank1q", "bank1", "bank1b", "bank1d") if space.left(rom, r) >= len(st))
        at = space.alloc(rom, reg, st)
    else:
        def build(w):
            c = Asm(w)
            c.label("CS").abs(0x20, prev)
            _cs(c, falls)
            return c
        n = len(build(0x8000).final())
        reg = next(r for r in ("bank1q", "bank1", "bank1b", "bank1d", "wram2") if space.left(rom, r) >= n)
        at = space.next_free(rom, reg)
        c = build(at)                   # (run from bank 1's ROM: the cave's code's bank)
        assert space.alloc(rom, reg, c.final()) == at
    R.patch(rom, 1, cs + 7, bytes([0x20, prev & 0xFF, prev >> 8]), bytes([0x20, at & 0xFF, at >> 8]),
            "relics: the cave's start")


_kept = {}


def _cs(c, falls) -> None:
    """The cave's start: each fixed slot holding a relic owned, or with MAX_HELD held: its own ware back (Y kept)."""
    c.b(0x98, 0x48).abs(0xAD, OWNED).b(0xA2, 0x00, 0xA0, 0x08)
    c.label("cs_c").b(0x4A).br(0x90, "cs_z").b(0xE8)
    c.label("cs_z").b(0x88).br(0xD0, "cs_c").abs(0x8E, HC).b(0xA0, len(falls) - 1)
    c.label("cs_l").abs(0xBE, "cs_w").abs(0xBD, 0x6A7E).b(0x29, 0x3F).abs(0xD9, "cs_cd").br(0xD0, "cs_nx")
    c.abs(0xAD, OWNED).abs(0x39, "cs_m").br(0xD0, "cs_f").abs(0xAD, HC).b(0xC9, MAX_HELD).br(0x90, "cs_nx")
    c.label("cs_f").abs(0xB9, "cs_wv").abs(0x9D, 0x6A7E).abs(0xB9, "cs_pv").abs(0x9D, 0x6ABA)
    c.label("cs_nx").b(0x88).br(0x10, "cs_l").b(0x68, 0xA8, 0x60)
    c.label("cs_w").b(*[3 * (d - 0x10) + slot for d, slot, _, _, _ in falls])
    c.label("cs_cd").b(*[cd for *_, cd in falls])
    c.label("cs_m").b(*[1 << (cd - FIRST) for *_, cd in falls])
    c.label("cs_wv").b(*[w for _, _, w, _, _ in falls])
    c.label("cs_pv").b(*[p_ for _, _, _, p_, _ in falls])


def code8(a, g, rom) -> None:
    """(bank 8, RPG on; z1rpg.gate's RL_CS from the cave's start) _cs, with the slots' own wares as the ROM has them
    now (before apply writes the relics in). The Mercury Boots' MP (boots8)."""
    _kept.clear()
    if ON and CUR and CUR["rpg"] and "mercury boots" in placed():
        boots8(a, g)
    if ON and CUR and not CUR["rpg"]:
        code8_off(a, g)
        return
    if not ON or not CUR or not CUR["rpg"] or not CUR["shops"]:
        return
    from . import rom as R
    falls = []
    for (d, slot), key in CUR["shops"].items():
        at = R.off(6, 0x8600 + 3 * (d - 0x10) + slot)
        falls.append((d, slot, rom[at], rom[at + 0x3C], code(key)))
    _kept["fn"] = g.fn("RL_CS")
    _kept["asm"] = a
    a.label("RL_CS")
    _cs(a, falls)


def apply(rom: bytearray) -> None:
    """Both: the fixed shops (_shops). RPG off: the relics' pictures (COMMON_BG), their draw (fixed bank $E71D - z1rpg.mapv's place: never with
    Relics) and take (TakeItem's table read, $7391: OWNED's bit, TakeItem returns), and the fixed shop slots (the
    cave's start after z1rpg.shopquote's SQ: a relic owned, or MAX_HELD held - the slot's own ware back)."""
    if not CUR:
        return
    from . import rom as R, space, mapv, stats
    from .asm import Asm
    _shops(rom)
    box(rom)
    effects(rom)
    if CUR["rpg"]:
        boots(rom)
        return
    for k, key in enumerate(ORDER):
        if key in RPG_ONLY:                     # (never dealt with RPG off: its tiles left as they were)
            continue
        rows = picture(key)
        for t, half in ((TILES_OFF + 2 * k, rows[:8]), (TILES_OFF + 2 * k + 1, rows[8:])):
            o = stats.COMMON_BG + 16 * t
            assert not any(rom[o:o + 16]), f"relics: tile {t:#x} not blank"
            rom[o:o + 16] = _tile(half)
    c = R.find(rom, 1, mapv.COPY[:6], "relics: the WRAM copy's end")
    if rom[R.off(1, c) + 7] == 0x7F:
        rom[R.off(1, c) + 7] = 0x80
    org = space.next_free(rom, "wram2")

    def build(w):
        a = Asm(w)
        # FD: the item draw by code - a relic: its picture (odd tile byte) and palette
        a.label("FD").b(0xAA, 0xE0, FIRST).br(0x90, "fd_v").b(0xE0, FIRST + len(ORDER)).br(0xB0, "fd_v")
        a.b(0x8A, 0x38, 0xE9, FIRST, 0xAA, 0x0A, 0x69, TILES_OFF + 1).abs(0x8D, FDT).abs(0xBD, "fd_p")  # (C clear)
        a.abs(0x20, 0x7988).b(0xA9, 0x00, 0x85, 0x0F, 0x85, 0x0C, 0x85, 0x52).abs(0xAC, 0x0341)
        a.abs(0xB9, 0x77AB).abs(0x8D, 0x0343).abs(0xB9, 0x77AC).abs(0x8D, 0x0344)
        a.b(0xA2, 0x0F, 0x86, 0x08, 0xA9, 0x01, 0x85, 0x07, 0xA9, 0x08, 0x85, 0x0A).abs(0xAD, FDT).abs(0x4C, 0x7940)
        a.label("fd_v").abs(0xBD, 0x72C8).abs(0x4C, 0xE721)
        # TK: TakeItem's table read - a relic: its bit, TakeItem returns
        a.label("TK")
        key_extra(a, "tq_")
        a.b(0xAA, 0xE0, FIRST).br(0x90, "tk_v").b(0xE0, FIRST + len(ORDER)).br(0xB0, "tk_v")
        if CUR["gamb"]:                 # (Gambitomize: its GTAKE has made a relic Link can't get the fallback)
            a.b(0x8A, 0x38, 0xE9, FIRST, 0xAA)
        else:                           # (MAX_HELD held: a blue potion)
            a.b(0x8A, 0x38, 0xE9, FIRST).abs(0x8D, TKK).abs(0xAD, OWNED).b(0xA2, 0x00)
            a.label("tk_c").b(0x4A).br(0x90, "tk_z").b(0xE8)
            a.label("tk_z").b(0xC9, 0x00).br(0xD0, "tk_c").b(0xE0, MAX_HELD).br(0x90, "tk_ok").b(0xA2, POTION_CODE)
            a.br(0xD0, "tk_v")
            a.label("tk_ok").abs(0xAE, TKK)
        a.abs(0xBD, "bit").abs(0x0D, OWNED).abs(0x8D, OWNED).b(0x68, 0x68, 0x60)
        a.label("tk_v").abs(0xBD, 0x72A4).b(0x60)
        a.label("fd_p").b(*[RELICS[k][2] for k in ORDER])
        a.label("bit").b(*[1 << k for k in range(len(ORDER))])
        return a
    a = build(org - 0x3870)
    code_ = a.final()
    assert space.alloc(rom, "wram2", code_) == org
    t = a.labels
    c = R.find(rom, 7, mapv.DRAW_AT, "relics: the item draw by code")
    R.patch(rom, 7, c, mapv.DRAW_AT[:4], bytes([0x4C, t["FD"] & 0xFF, t["FD"] >> 8]), "relics: the item draw")
    c = R.find(rom, 1, mapv.TAKE_AT, "relics: TakeItem's tables")
    R.patch(rom, 1, c, mapv.TAKE_AT[:4], bytes([0x20, t["TK"] & 0xFF, t["TK"] >> 8]), "relics: TakeItem's tables")


# ---- milestone 2: RPG on - bank 8's parts (z1rpg.mapcomp's MCG and refresh, stats' BOOST) -------------------------
RSH = 0x0194                            # (RAM) RPG on: the relic last drawn + 1 (0 none) - its picture in slot 0
SLOT_ON = 0x56                          # (CHR $1000 $56 / $57: z1rpg.mapcomp's first number slot, free with Relics -
                                        #  the numbered maps are never on; slot 1 the horseshoe's)


def mcg(a) -> None:
    """Bank 8, z1rpg.mapcomp's MCG at mg_00 (A: the code, $2C-$3D): a relic - its picture's tile byte (slot 0's odd
    tile), its palette (MCK), no number (OVT 0); RSH remembered for refresh. Else on (rl_m)."""
    if not ON:
        return
    from .mapcomp import MCK, OVT
    from .gate import ARG
    a.b(0xC9, FIRST).br(0x90, "rl_m")                   # (the numbered maps below: on)
    a.b(0xC9, FIRST + len(ORDER)).br(0xB0, "rl_m").b(0x38, 0xE9, FIRST - 1).abs(0x8D, RSH).b(0xAA)
    a.abs(0xBD, "rl_pal").abs(0x8D, MCK).b(0xA9, 0x00).abs(0x8D, OVT)
    a.b(0xA9, SLOT_ON + 1, 0xBA).abs(0x9D, ARG).b(0x60)
    a.label("rl_pal").b(0, *[RELICS[k][2] for k in ORDER])
    a.label("rl_m")


def refresh(a, buf: int) -> None:
    """Bank 8, z1rpg.mapcomp's refresh (an odd call, X the tile buffer's next record): a relic drawn (RSH): slot 0
    its picture - one half each call (TOGGLE bit 1), then past the record (rf_x). Else on (rl_n)."""
    if not ON:
        return
    from .mapcomp import TOGGLE
    top = 0x1000 + 16 * SLOT_ON
    a.abs(0xAC, RSH).br(0xF0, "rl_n0").b(0xC0, len(ORDER) + 1).br(0xB0, "rl_n0").b(0x88, 0x98, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0xA8)        # (Y: k * 32)
    a.abs(0xAD, TOGGLE).b(0x29, 0x02).br(0xF0, "rl_h").b(0x98, 0x09, 0x10, 0xA8)
    a.label("rl_h").b(0x98, 0x29, 0x10, 0x18, 0x69, top & 0xFF).abs(0x9D, buf + 1).b(0xA9, top >> 8).abs(0x9D, buf)
    a.b(0xA9, 0x10).abs(0x9D, buf + 2)
    a.label("rl_c").abs(0xB9, "rl_t").abs(0x9D, buf + 3).b(0xE8, 0xC8, 0x98, 0x29, 0x0F).br(0xD0, "rl_c")
    a.b(0xE8, 0xE8, 0xE8).abs(0x4C, "rf_x")
    a.label("rl_n0").abs(0x4C, "rl_n")
    a.label("rl_t")
    for key in ORDER:
        rows = picture(key)
        a.b(*_tile(rows[:8]), *_tile(rows[8:]))
    a.label("rl_n")


KEY_ITEM, KEYS = 0x19, 0x066E           # a small key's item code; Link's keys


def key_extra(a, p) -> None:
    """A: the item taken (kept). The Key Duplicator owned and a small key: one more key (TakeItem adds the other)."""
    k = ORDER.index("key hoarder")
    a.b(0xC9, KEY_ITEM).br(0xD0, p + "x").b(0x48).abs(0xAD, OWNED).b(0x29, 1 << k).br(0xF0, p + "p")
    a.abs(0xAD, KEYS).b(0xC9, 0xFF).br(0xF0, p + "p").abs(0xEE, KEYS)
    a.label(p + "p").b(0x68)
    a.label(p + "x")


def take8(a) -> None:
    """Bank 8, RPG on: rl_tk (from stats' PG - every item taken, A the item): key_extra."""
    if not ON:
        return
    a.label("rl_tk")
    key_extra(a, "rk_")
    a.b(0x60)


def boost(a) -> None:
    """Bank 8, stats' BOOST at bo_mcp (A: the code - $25, 7 and up): a relic - OWNED's bit, return. Else on."""
    if not ON:
        return
    a.b(0xC9, FIRST - 0x25).br(0x90, "rl_b0")           # (the numbered maps below: on, carry set again)
    a.b(0xC9, FIRST - 0x25 + len(ORDER)).br(0xB0, "rl_b").b(0x38, 0xE9, FIRST - 0x25, 0xAA)
    a.b(0x18, 0x69, FIRST).abs(0x20, "rl_fb").br(0x90, "rl_bk")     # (owned, or MAX_HELD held: a blue potion)
    a.abs(0xAD, POTION_RAM).b(0xC9, 0x02).br(0xB0, "rl_br").abs(0xEE, POTION_RAM)
    a.label("rl_br").b(0x60)
    a.label("rl_bk").abs(0xBD, "rl_bit").abs(0x0D, OWNED).abs(0x8D, OWNED).b(0x60)
    a.label("rl_bit").b(*[1 << k for k in range(len(ORDER))])
    fb8(a)
    a.label("rl_b0").b(0x38)
    a.label("rl_b")


# ---- milestone 2: the item screen - Link's relics above the top row's items (owner 2026-12-25) -------------------
SUBMENU = 0xE1                          # the item screen's step (0 closed)
TMP, LIST, RR, RD, SPT, SPJ = 0x0195, 0x0196, 0x0199, 0x019A, 0x019B, 0x019C   # (RAM, the stack page's bottom)
ROW_HOOK, ROW_BYTES = 0xB27A, bytes.fromhex("a9ff8d0603")     # bank 5: the item screen's blank row record's end
BUF = 0x0302
DRAW_ITEMS = 0xB6A7                     # bank 5: DrawSubmenuItems (the items' sprites, every frame the screen is open)
DRAW_CALL = bytes.fromhex("20a7b62026b7")   # its one call (then UpdateSubmenuSelection)
REL_Y = 0x1E - 0x10                     # one sprite's height above the top row's items (raft, book, ring, ...: Y $1E)
REL_XS = (0x80, 0x8C, 0x98)             # from the raft's left edge


def gate(a, buf: int) -> None:
    """Bank 8, z1rpg.mapcomp's refresh (an odd call, X the buffer's next record), RPG on: the item screen open - no
    picture refresh (Link's relics' pictures in slots 0-2); closed, slot 2 ($5A/$5B: the stick's hiding sprite)
    blank again after they used it (RD: 2 tiles to clear) - one tile a call. Else on (rl_g)."""
    if not ON:
        return
    a.b(0xA5, SUBMENU).br(0xF0, "rl_go").abs(0x4C, "rf_x")
    a.label("rl_go").abs(0xAC, RD).br(0xF0, "rl_g").b(0xC0, 0x03).br(0x90, "rl_gc")
    a.b(0xA9, 0x00).abs(0x8D, RD).br(0xF0, "rl_g")
    a.label("rl_gc").b(0x88).abs(0x8C, RD).b(0x98, 0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, 0xA0).abs(0x9D, buf + 1)
    a.b(0xA9, 0x15).abs(0x9D, buf).b(0xA9, 0x10).abs(0x9D, buf + 2).b(0xA0, 0x10, 0xA9, 0x00)
    a.label("rl_gz").abs(0x9D, buf + 3).b(0xE8, 0x88).br(0xD0, "rl_gz").b(0xE8, 0xE8, 0xE8).abs(0x4C, "rf_x")
    a.label("rl_g")


def _list(a, p) -> None:
    """LIST[0-2]: Link's relics (k) in the seed's order, $FF none."""
    a.b(0xA9, 0xFF).abs(0x8D, LIST).abs(0x8D, LIST + 1).abs(0x8D, LIST + 2)
    a.abs(0xAD, OWNED).abs(0x8D, TMP).b(0xA2, 0x00, 0xA0, 0x00)
    a.label(p + "l").abs(0x4E, TMP).br(0x90, p + "n").b(0x8A).abs(0x99, LIST).b(0xC8, 0xC0, 0x03).br(0xF0, p + "d")
    a.label(p + "n").b(0xE8, 0xE0, len(ORDER)).br(0xD0, p + "l")
    a.label(p + "d")


def box(rom: bytearray) -> None:
    """Bank 5. The item screen's items (DrawSubmenuItems' call): then Link's relics as sprites, one sprite height
    above the top row's items from the raft's left edge, in the seed's order, 3 at most, each in its own palette
    (the item draw's sprite path: $7988, $7940). RPG off: relic k's picture $41 + 2k. RPG on: the j-th relic's
    picture is loaded into slot j ($56 + 2j) by the screen's opening rows (rows 14-16: after each blank row record,
    $B27A) - slot 2 cleared again once the screen closes (gate)."""
    from . import rom as R, space
    from .asm import Asm
    rpg = CUR["rpg"]
    call = R.find(rom, 5, DRAW_CALL, "relics: the item screen's items")

    def build(org):
        a = Asm(org)
        # MD: the items, then the relics
        a.label("MD").abs(0x20, DRAW_ITEMS)
        _list(a, "ml_")
        a.b(0xA9, 0x00).abs(0x8D, SPJ)
        a.label("md_j").abs(0xAC, SPJ).abs(0xB9, LIST).b(0xC9, 0xFF).br(0xF0, "md_n").b(0xAA)
        if rpg:
            a.b(0x98, 0x0A, 0x18, 0x69, SLOT_ON + 1)            # (slot j)
        else:
            a.b(0x8A, 0x0A, 0x18, 0x69, TILES_OFF + 1)          # (relic k's own)
        a.abs(0x8D, SPT).abs(0xB9, "md_x").b(0x85, 0x00, 0xA9, REL_Y, 0x85, 0x01).abs(0xBD, "md_p")
        a.abs(0x20, 0x7988).b(0xA9, 0x00, 0x85, 0x0F, 0x85, 0x0C, 0x85, 0x52).abs(0xAC, 0x0341)
        a.abs(0xB9, 0x77AB).abs(0x8D, 0x0343).abs(0xB9, 0x77AC).abs(0x8D, 0x0344)
        a.b(0xA2, 0x0F, 0x86, 0x08, 0xA9, 0x01, 0x85, 0x07, 0xA9, 0x08, 0x85, 0x0A).abs(0xAD, SPT).abs(0x20, 0x7940)
        a.label("md_n").abs(0xEE, SPJ).abs(0xAD, SPJ).b(0xC9, 0x03).br(0xD0, "md_j").b(0x60)
        a.label("md_x").b(*REL_XS)
        a.label("md_p").b(*[RELICS[k][2] for k in ORDER])
        if rpg:
            # BX: the opening rows - row 14 + j: slot j's picture (Link's j-th relic)
            a.label("BX").b(0xA9, 0xFF).abs(0x8D, BUF + 4).b(0x8A, 0x48)
            a.abs(0xAD, BUF + 1).b(0x38, 0xE9, 0xC0, 0xA8).abs(0xAD, BUF).b(0xE9, 0x29).br(0xD0, "bx_o0")
            a.b(0x98, 0x29, 0x9F).br(0xD0, "bx_o0").b(0x98, 0x4A, 0x4A, 0x4A, 0x4A, 0x4A).abs(0x8D, RR)
            a.b(0xC9, 0x03).br(0x90, "bx_go")
            a.label("bx_o0").abs(0x4C, "bx_o")
            a.label("bx_go")
            _list(a, "bl_")
            a.abs(0xAC, RR).abs(0xB9, LIST).b(0xC9, 0xFF).br(0xF0, "bx_o0")
            a.b(0x0A, 0x0A, 0x0A, 0x0A, 0x0A).abs(0x8D, TMP).b(0xA2, 0x04)
            a.b(0xA9, 0x15).abs(0x9D, BUF).b(0xE8, 0x98, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x69, 0x60)
            a.abs(0x9D, BUF).b(0xE8, 0xA9, 0x20).abs(0x9D, BUF).b(0xE8).abs(0xAC, TMP)
            a.label("bx_c").abs(0xB9, "bx_pic").abs(0x9D, BUF).b(0xE8, 0xC8, 0x98, 0x29, 0x1F).br(0xD0, "bx_c")
            a.abs(0xAD, RR).b(0xC9, 0x02).br(0xD0, "bx_e").b(0xA9, 0x02).abs(0x8D, RD)
            a.label("bx_e").b(0xA9, 0xFF).abs(0x9D, BUF).abs(0x8E, BUF - 1)
            a.label("bx_o").b(0x68, 0xAA, 0xA9, 0xFF, 0xA0, 0xFF, 0x60)
            a.label("bx_pic")
            for key in ORDER:
                rows = picture(key)
                a.b(*_tile(rows[:8]), *_tile(rows[8:]))
        return a
    org = space.next_free(rom, "bank5")
    a = build(org)
    assert space.alloc(rom, "bank5", a.final()) == org
    t = a.labels
    R.patch(rom, 5, call, DRAW_CALL, bytes([0x20, t["MD"] & 0xFF, t["MD"] >> 8]) + DRAW_CALL[3:],
            "relics: the item screen's relics")
    if rpg:
        site = R.find(rom, 5, ROW_BYTES + bytes([0x4C]), "relics: the item screen's blank row")
        R.patch(rom, 5, site, ROW_BYTES, bytes([0x20, t["BX"] & 0xFF, t["BX"] >> 8, 0xEA, 0xEA]),
                "relics: the relics' pictures")


# ---- milestone 3: the effects -----------------------------------------------------------------------------------
STATUE_AT, STATUE_BYTES = 0x86D2, bytes.fromhex("a95520af82")     # bank 4: a statue's fireball (LDA #$55 / JSR $82AF)
BUBBLE_AT, BUBBLE_BYTES = 0x845F, bytes.fromhex("a506f00bbd4f03")  # bank 4 UpdateBubble: LDA $06 / BEQ exit / LDA $034F,X
AIM_AT, AIM_BYTES = 0x83C5, bytes.fromhex("a91095ac952860")        # bank 4 UpdateFireball's aim's end (once a shot)
PARRY = bytes.fromhex("c90bf004c90cd00d")   # bank 1 (run from WRAM): the two Darknut checks (the hit's, the sword's)
WRAM_DELTA = 0x3870                     # bank 1 $A500.. -> WRAM $6C90..


def bit(key) -> int:
    return 1 << ORDER.index(key)


ALL = [False]                           # (tests only: every relic's effect built in)


def placed() -> set:
    if ALL[0] and CUR:
        return set(ORDER)
    return set(CUR.get("used", ())) if CUR else set()


def parry_sites(rom) -> list:
    """Bank 1's two Darknut checks (ROM addresses)."""
    from . import rom as R
    b = bytes(rom[R.off(1, 0x8000):R.off(1, 0x8000) + 0x4000])
    out, i = [], b.find(PARRY)
    while i >= 0:
        out.append(0x8000 + i)
        i = b.find(PARRY, i + 1)
    assert len(out) == 2, out
    return out


ROMREF = [None]                         # (z1rpg.stats' build: the ROM, for frame8)


def frame8(a, rom=None) -> None:
    """Bank 8, RPG on, every refresh call: the Stone of the Broken Shield - the Darknut checks' types in WRAM's copy
    of bank 1 ($0B / $0C; $FF owned: no Darknut parries). (The game copies bank 1 again as modes start.)"""
    if not ON or not CUR or "shield breaker" not in placed():
        return
    rom = rom if rom is not None else ROMREF[0]
    ops = [(s - WRAM_DELTA + 1, s - WRAM_DELTA + 5) for s in parry_sites(rom)]
    a.abs(0xAD, OWNED).b(0x29, bit("shield breaker")).br(0xF0, "rl_f0").b(0xA9, 0xFF)
    for o1, o2 in ops:
        a.abs(0x8D, o1).abs(0x8D, o2)
    a.br(0xD0, "rl_f1")
    a.label("rl_f0").b(0xA9, 0x0B)
    for o1, _ in ops:
        a.abs(0x8D, o1)
    a.b(0xA9, 0x0C)
    for _, o2 in ops:
        a.abs(0x8D, o2)
    a.label("rl_f1")


def effects(rom: bytearray) -> None:
    """Both modes, for the seed's relics. Bank 4: the Anti-Statue Charm (a statue's shot skipped), the Skull Ring
    (a bubble's touch: none), the Ember Hourglass (a fireball's speeds halved once aimed). RPG off: the Stone of the
    Broken Shield's check in wram2 (bank 1's Darknut checks: JSR it - ROM, so every copy has it); RPG on: frame8."""
    from . import rom as R, space
    from .asm import Asm
    have = placed()
    if not have:
        return

    def bank4(org):
        j = Asm(org)
        if "statue jammer" in have:
            j.label("jam").abs(0x2C, OWNED).br(0x70, "jm_r").abs(0x4C, 0x82AF)
            j.label("jm_r").b(0x60)
        if "skull ring" in have:
            j.label("bub").abs(0xAD, OWNED).b(0x29, bit("skull ring")).br(0xD0, "bu_no").b(0xA5, 0x06).br(0xF0, "bu_r")
            j.abs(0xBD, 0x034F).b(0x60)
            j.label("bu_no").b(0xA9, 0x00)
            j.label("bu_r").b(0x60)
        if "ember hourglass" in have:
            j.label("emb").b(0x95, 0x28).abs(0xAD, OWNED).b(0x29, bit("ember hourglass")).br(0xF0, "em_r")
            j.abs(0x5E, 0x041F).abs(0x5E, 0x0444)
            j.label("em_r").b(0x60)
        return j
    assert ORDER.index("statue jammer") == 6
    j = bank4(0x8000)
    if j.labels:
        n = len(j.final())              # (owner 2026-12-26: "bank4" can be short with New Enemies and the enemy
        reg = next((r for r in ("bank4", "bank4b", "bank4e", "bank4c", "bank4d", "bank4f")    #  shuffle: bank 4's
                    if space.left(rom, r) >= n), None)                                  #  other free runs)
        assert reg, f"relics: bank 4 short ({n} wanted)"
        j = bank4(space.next_free(rom, reg))
        code = j.final()
        assert space.alloc(rom, reg, code) == j.org
        t = j.labels
        if "jam" in t:
            R.patch(rom, 4, STATUE_AT, STATUE_BYTES, bytes([0xA9, 0x55, 0x20, t["jam"] & 0xFF, t["jam"] >> 8]),
                    "relics: the Anti-Statue Charm")
        if "bub" in t:
            ex = BUBBLE_AT + 4 + BUBBLE_BYTES[3]
            R.patch(rom, 4, BUBBLE_AT, BUBBLE_BYTES, bytes([0x20, t["bub"] & 0xFF, t["bub"] >> 8, 0xF0,
                    (ex - (BUBBLE_AT + 5)) & 0xFF, 0xEA, 0xEA]), "relics: the Skull Ring")
        if "emb" in t:
            R.patch(rom, 4, AIM_AT + 4, AIM_BYTES[4:], bytes([0x4C, t["emb"] & 0xFF, t["emb"] >> 8]),
                    "relics: the Ember Hourglass")
    if "shield breaker" in have and not CUR["rpg"]:
        # DK (A: the monster's type): Z set - a Darknut to check for its parry (not owned); Z clear - not
        org = space.next_free(rom, "wram2")
        d = Asm(org - WRAM_DELTA)
        d.label("DK").b(0xC9, 0x0B).br(0xF0, "dk_d").b(0xC9, 0x0C).br(0xD0, "dk_r")
        d.label("dk_d").abs(0xAD, OWNED).b(0x29, bit("shield breaker"))
        d.label("dk_r").b(0x60)
        assert space.alloc(rom, "wram2", d.final()) == org
        dk = d.labels["DK"]
        for s_ in parry_sites(rom):     # (C9 0B F0 04 C9 0C D0 0D -> JSR DK / BNE (the same place) / NOP x3)
            R.patch(rom, 1, s_, PARRY, bytes([0x20, dk & 0xFF, dk >> 8, 0xD0, 0x0D + 3, 0xEA, 0xEA, 0xEA]),
                    "relics: the Stone of the Broken Shield")


KILL_AT, KILL_BYTES = 0xFCBD, bytes.fromhex("bd4f03c911f003ee4f03")   # (fixed) a kill: the room's kill count (bank 4 in)
RCNT = 0x019D                           # (RAM, the stack page's bottom) kills toward the Bomb Bag's next bomb
HELP_COUNT, HELP_VALUE = 0x50, 0x51     # the help drop's count (10: the next drop sure) and kind (0: 5 rupees)
BOMBS, BOMB_MAX = 0x0658, 0x067C
GHINIS = (0x21, 0x22)                   # a Ghini, its flying ghosts


def kill8(a) -> None:
    """Bank 8, a kill (X the monster's slot; after the cycle's step, before the drop is chosen - X, Y kept): the
    Ghost Farmer Charm - a Ghini: the help drop now (5 rupees, a blue rupee); the Bomb Bag of Replenishment - every
    10th kill a bomb (to the most)."""
    have = placed()
    if "ghost farmer charm" in have:
        a.abs(0xAD, OWNED).b(0x29, bit("ghost farmer charm")).br(0xF0, "rk_gn").abs(0xBD, 0x034F)
        a.b(0xC9, GHINIS[0]).br(0xF0, "rk_gy").b(0xC9, GHINIS[1]).br(0xD0, "rk_gn")
        a.label("rk_gy").b(0xA9, 0x0A, 0x85, HELP_COUNT, 0xA9, 0x00, 0x85, HELP_VALUE)
        a.label("rk_gn")
    if "bomb bag of replenishment" in have:
        a.abs(0xAD, OWNED).b(0x29, bit("bomb bag of replenishment")).br(0xF0, "rk_bn").abs(0xEE, RCNT)
        a.abs(0xAD, RCNT).b(0xC9, 0x0A).br(0x90, "rk_bn").b(0xA9, 0x00).abs(0x8D, RCNT)
        a.abs(0xAD, BOMBS).abs(0xCD, BOMB_MAX).br(0xB0, "rk_bn").abs(0xEE, BOMBS)
        a.label("rk_bn")


def kill_on() -> bool:
    return bool(ON and CUR and {"ghost farmer charm", "bomb bag of replenishment"} & placed())


def code8_off(a, g) -> None:
    """(bank 8, RPG off; z1rpg.gate's RL_KILL from the fixed bank's kill: the argument the slot) the game's room
    kill count, then kill8."""
    if CUR.get("rpg", True) or not kill_on():
        return
    from .gate import ARG
    _kept["kfn"] = g.fn("RL_KILL")
    a.label("RL_KILL").b(0xBA).abs(0xBD, ARG).b(0xAA).abs(0xBD, 0x034F).b(0xC9, 0x11).br(0xF0, "rk_c")
    a.abs(0xEE, 0x034F)
    a.label("rk_c")
    kill8(a)
    a.b(0x60)


def kill_hook_off(rom) -> None:
    """RPG off: the fixed bank's kill (its CMP #$11 / BEQ / INC $034F) -> TXA / LDX #RL_KILL / JSR GATE / TAX (the
    gate gives the argument back)."""
    if "kfn" not in _kept:
        return
    from . import rom as R
    from .gate import GATE
    # (after its LDA $034F,X - z1rpg.newenemies' JSR there with RPG off: either order)
    R.patch(rom, 7, KILL_AT + 3, KILL_BYTES[3:], bytes([0x8A, 0xA2, _kept["kfn"], 0x20, GATE & 0xFF, GATE >> 8,
            0xAA]), "relics: a kill (Ghost Farmer Charm, Bomb Bag)")


# ---- milestone 4: Gambitomize and the shrines (owner 2026-12-25) -------------------------------------------------
R1, R2 = 0x101, 0x102                   # the "relic 1" / "relic 2" cards (no item's code: resolved as dealt)
CARDS = (R1, R2)
DECK_MAX = 2                            # the item deck: up to 2 relics (blue potions' places)


class Dealer:
    """One deal's relics: each at most once (the shrines' rolls after it see the same set)."""

    def __init__(self, rng, used=()):
        self.rng, self.used, self.dealt = rng, set(used), []

    def take(self, where: str, label: str = ""):
        left = [k for k in ORDER if k not in self.used and (RELICS[k][3] is None or where in RELICS[k][3])
                and (FIRST == FIRST_ON or k not in RPG_ONLY)]                  # (RPG on only: the Mercury Boots)
        if not left:
            return None
        k = self.rng.choice(left)
        self.used.add(k)
        self.dealt.append((label or where, k))
        return code(k)


def is_relic(c) -> bool:
    return isinstance(c, int) and FIRST <= c < FIRST + len(ORDER)


def key_of(c) -> str:
    return ORDER[c - FIRST]


def deck_add(deck: dict, rng, dealer, keep=()) -> None:
    """Up to DECK_MAX relics into the deck's blue potions' places (never the Broken Shield: shops and shrines only)."""
    from .gambitize import POTION
    pots = sorted((sp for sp, c in deck.items() if c == POTION and sp not in keep), key=str)
    rng.shuffle(pots)
    for sp in pots[:DECK_MAX]:
        c = dealer.take("deck", f"the deck: {_spot(sp)}")
        if c is None:
            break
        deck[sp] = c


def resolve(cards: list, dealer, where: str, label: str, other=None) -> list:
    """The "relic" cards in cards -> relics (dealt in order); none left -> other() (a card from the pool)."""
    out = []
    for c in cards:
        if c in CARDS:
            r = dealer.take(where, label)
            out.append(r if r is not None else other())
        else:
            out.append(c)
    return out


def _spot(sp) -> str:
    names = {"room": "level {} room ${:02X}", "cellar": "level {} cellar ${:02X}"}
    if sp[0] in names:
        return names[sp[0]].format(sp[1], sp[2])
    if sp[0] == "cave":
        return f"cave ${sp[1]:02X}"
    return sp[0]


def deal_noted(dealer) -> list:
    return [(w, k) for w, k in dealer.dealt]


def fb8(a) -> None:
    """Bank 8 rl_fb (A an item; A, X, Y kept): C set - a relic Link must not get (owned, or MAX_HELD held): the
    spot's fallback instead."""
    a.label("rl_fb").b(0xC9, FIRST).br(0x90, "rf_no").b(0xC9, FIRST + len(ORDER)).br(0xB0, "rf_no2")
    a.b(0x48, 0x8A, 0x48, 0x98, 0x48, 0xBA).abs(0xBD, 0x0103).b(0x38, 0xE9, FIRST, 0xA8)
    a.abs(0xAD, OWNED).abs(0x39, "rf_bit").br(0xD0, "rf_y")
    a.abs(0xAD, OWNED).b(0xA0, 0x00, 0xA2, len(ORDER))
    a.label("rf_c").b(0x4A).br(0x90, "rf_z").b(0xC8)
    a.label("rf_z").b(0xCA).br(0xD0, "rf_c").b(0xC0, MAX_HELD).br(0xB0, "rf_y").b(0x18).br(0x90, "rf_r")
    a.label("rf_y").b(0x38)
    a.label("rf_r").b(0x68, 0xA8, 0x68, 0xAA, 0x68, 0x60)
    a.label("rf_no2").b(0x18)
    a.label("rf_no").b(0x60)
    a.label("rf_bit").b(*[1 << k for k in range(len(ORDER))])


def names_prices() -> None:
    """The relics' names and base prices in rando's tables (the spoiler, a gambitomized shop's price)."""
    from . import rando
    for k, key in enumerate(ORDER):
        rando.NAMES[FIRST + k] = RELICS[key][0].upper()
        rando.PRICES[FIRST + k] = RELICS[key][1]


import re as _re  # noqa: E402

# ---- the Mercury Boots (owner 2026-12-28; RPG on only) ----------------------------------------------------------
# Hold A after a stab: the sword stays out (fully extended - it hurts what it touches), Link's legs run at twice the
# walk's pace for BOOTS_WIND frames with a cloud behind him; letting go first cancels (the sword goes back, no second
# beam). Then BOOTS_MP (less by INT, as every cost) and the dash: straight on at twice the walk, through doors and
# from screen to screen, the sword out, until a wall or anything that stops him - there what a bomb would open (bomb walls,
# the overworld's bombed secrets: the game's own) and a shove back as from a hit, without its damage or flashing.
# A hit (a shove), a cave, the stairs: the dash ends. The beam: from the first stab, as usual (its frame passes).
BOOTS_MP, BOOTS_WIND = 10, 30
MS, MT, MC, MX, MY = 0x0111, 0x0112, 0x0113, 0x0114, 0x0115    # (RAM: the stack page's unused bottom - kept
                                        #  from room to room; z1rpg.poweron clears it)
HANDLE_INPUT_CALL = bytes.fromhex("a90520acff209ab220d0ef")      # fixed bank UpdatePlayer: bank 5, Link_HandleInput,
HANDLE_INPUT, WALKER_MOVE = 0xB29A, 0xEFD0                       #  Walker_Move
DRAW_CLOUD = 0xF9C9                     # fixed bank: A frame (1-3), X object, [00] / [01] where
GB = 0x0116                             # (RAM, by MS) the overworld's open: frames its rock walls see a blast left
ROCK_WALL = bytes.fromhex("a010b9ac00c913")    # (bank 4 UpdateRockWall) LDY #$10 / LDA a:ObjState,Y / CMP #$13
BOMB_WALL = _re.compile(                # (the fixed bank: UpdateBomb's minor state 4)
    rb"\xA0\x04\x88\x30.\xB9(..)\x38\xF5\x70\x20(..)\xC9\x18\xB0.\xB9(..)\x38\xF5\x84\x20..\xC9\x18\xB0.\xB9(..)"
    rb"\x85\x02\x25\xEE\xD0.\xA5\x54\xD0.\xA9\x05\x20\xAC\xFF\x20(..)\xC9\x04\xD0.\xA9\x06\x85\x54\xA5\x02\x85\x55", _re.S)
PLACE_WEAPON = 0xA984 - WRAM_DELTA      # bank 1 (WRAM): A state, X slot - in front of Link (WieldBomb's own)
_mb = {}


def boots8(a, g) -> None:
    """Bank 8 RL_MB: BOOTS_MP (less by INT: stats' mpd) paid - 1, else 0 (MP untouched)."""
    from .gambit_rpg import LABELS
    from .gate import ARG
    from .stats import MP, MPT
    _mb["fn"] = g.fn("RL_MB")
    a.label("RL_MB").b(0xA9, BOOTS_MP).abs(0x20, LABELS["mpd"]).abs(0x8D, MPT).abs(0xAD, MP).abs(0xCD, MPT)
    a.br(0x90, "mb_no").abs(0xED, MPT).abs(0x8D, MP).b(0xA9, 0x01).br(0xD0, "mb_o")
    a.label("mb_no").b(0xA9, 0x00)
    a.label("mb_o").b(0xBA).abs(0x9D, ARG).b(0x60)


def _input_call(rom, bank: int):
    """UpdatePlayer's input call (LDA #5 / JSR SwitchBank / JSR Link_HandleInput / JSR Walker_Move): its place and
    what it calls now (z1rpg.newenemies' LFZ when the New Enemies flag took it first); None where it isn't."""
    from . import rom as R
    base = 0xC000 if bank == 7 else 0x8000
    lo = R.off(bank, base)
    data = bytes(rom[lo:lo + R.BANK_SIZE])
    hits = [i for i in range(len(data) - 10) if data[i:i + 6] == HANDLE_INPUT_CALL[:6]
            and data[i + 8:i + 11] == HANDLE_INPUT_CALL[8:]]
    if len(hits) != 1:
        return None
    i = hits[0]
    return base + i, data[i + 6] | data[i + 7] << 8


def boots(rom: bytearray) -> None:
    """Bank 5 MB, called in Link_HandleInput's place every frame UpdatePlayer runs (fixed bank $EDBF). With the New
    Enemies flag its LFZ holds that call first: MB calls LFZ for the input step, and leaves a frozen Link to it."""
    from . import rom as R, space
    from .asm import Asm
    from .gate import GATE
    if not CUR or not CUR["rpg"] or "mercury boots" not in placed():
        return
    site = _input_call(rom, 7)
    assert site, "relics: UpdatePlayer's input call"
    inp = site[1]                       # (Link_HandleInput, or z1rpg.newenemies' LFZ in its place)
    w = _bomb_wall(rom)

    def build(org):
        a = Asm(org)
        a.label("MB").abs(0x2C, OWNED).br(0x30, "mb_own").abs(0x4C, inp)
        if inp != HANDLE_INPUT:         # (z1rpg.newenemies: Link frozen - LFZ's, no dash)
            from .newenemies import STUN
            a.label("mb_own").abs(0xAD, STUN).br(0xF0, "mb_o0").abs(0x4C, inp)
            a.label("mb_o0")
        else:
            a.label("mb_own")
        a.abs(0xAD, GB).br(0xF0, "mb_o1").abs(0xCE, GB)
        a.label("mb_o1").b(0xA5, 0x12, 0xC9, 0x05).br(0xF0, "mb_5")
        a.b(0xC9, 0x04).br(0xF0, "mb_hi").b(0xC9, 0x06).br(0xF0, "mb_hi").b(0xC9, 0x07).br(0xF0, "mb_hi")   # (a screen's
        a.b(0xA9, 0x00).abs(0x8D, MS)                                                   #  change: on)
        a.label("mb_hi").abs(0x4C, inp)
        a.label("mb_5").abs(0xAD, MS).br(0xD0, "mb_act")
        # idle: the usual input; a stab's beam frame (state 3) with A held - back to the sword out, the wind-up
        a.abs(0x20, inp).b(0xA5, 0xB9, 0x29, 0x0F, 0xC9, 0x03).br(0xD0, "mb_r")
        a.b(0xA5, 0xFA, 0x29, 0x80).br(0xF0, "mb_r").b(0xA5, 0xC0).br(0xD0, "mb_r")
        a.b(0xA9, 0x02, 0x85, 0xB9).abs(0x8D, 0x03DD).b(0xA9, 0x01).abs(0x8D, MS).b(0xA9, BOOTS_WIND).abs(0x8D, MT)
        a.b(0xA9, 0x00).abs(0x8D, MC).b(0x85, 0xAC)
        a.label("mb_r").b(0xA2, 0x00, 0x60)
        a.label("mb_act").b(0xA5, 0xC0).br(0xF0, "mb_a1").abs(0x4C, "mb_stop")     # (shoved - a hit: the end)
        a.label("mb_a1").abs(0xAD, MS).b(0xC9, 0x01).br(0xF0, "mb_ch").abs(0x4C, "mb_dash")
        # the wind-up: A let go - cancel; else the sword out, Link still, his legs every 3 frames, the cloud
        a.label("mb_ch").b(0xA5, 0xFA, 0x29, 0x80).br(0xD0, "mb_c1").abs(0x4C, "mb_cancel")
        a.label("mb_c1").abs(0x20, "mb_keep").b(0xA9, 0x00).abs(0x8D, 0x03F8)
        a.abs(0xCE, MC).br(0x10, "mb_c2").b(0xA9, 0x02).abs(0x8D, MC).abs(0xAD, 0x03E4).b(0x49, 0x01).abs(0x8D, 0x03E4)
        a.label("mb_c2").abs(0x20, "mb_cloud").abs(0xCE, MT).br(0xD0, "mb_r")
        a.b(0xA9, 0x00, 0xA2, 0xFF).abs(0x20, GATE).b(0xC9, 0x00).br(0xD0, "mb_c3").abs(0x4C, "mb_cancel")   # (MP)
        a.label("mb_c3").b(0xA9, 0x02).abs(0x8D, MS).b(0xA9, 0x00).abs(0x8D, MC).br(0xF0, "mb_r")
        # the dash: blocked - where it was a frame ago (after its first): bomb, shove, the end; else facing on, no A /
        # B, and a second step each frame away from the play area's edges (there the game's own steps line Link up
        # for the screen's change)
        a.label("mb_dash").abs(0xAD, MC).br(0xF0, "mb_d0").b(0xA5, 0x70).abs(0xCD, MX).br(0xD0, "mb_d0")
        a.b(0xA5, 0x84).abs(0xCD, MY).br(0xD0, "mb_d0").abs(0x4C, "mb_blk")
        a.label("mb_d0").b(0xA9, 0x01).abs(0x8D, MC).b(0xA5, 0x70).abs(0x8D, MX).b(0xA5, 0x84).abs(0x8D, MY)
        a.abs(0x20, "mb_keep").b(0xA5, 0x98).abs(0x8D, 0x03F8).b(0xA5, 0xF8, 0x29, 0x3F, 0x85, 0xF8)
        a.abs(0x20, inp).b(0xA5, 0x12, 0xC9, 0x05).br(0xD0, "mb_r2").b(0xA5, 0xC0).br(0xD0, "mb_r2")
        a.b(0xA5, 0x70, 0xC9, 0x20).br(0x90, "mb_r2").b(0xC9, 0xD0).br(0xB0, "mb_r2")
        a.b(0xA5, 0x84, 0xC9, 0x5D).br(0x90, "mb_r2").b(0xC9, 0xBD).br(0xB0, "mb_r2")
        a.b(0xA2, 0x00).abs(0x20, WALKER_MOVE).abs(0x4C, "mb_r2")
        # blocked: no bomb - slot $10's spot in front of Link (the game's own placing, the slot left empty) opens
        # what a bomb there would: a level's bombable wall (the bomb's own check, as it blasts), or the overworld's
        # rock walls (GB: their check sees a blast there for 2 frames - RW)
        a.label("mb_blk").abs(0x20, "mb_open")
        a.label("mb_nob").b(0xA5, 0x98, 0x29, 0x03).br(0xF0, "mb_v").b(0xA5, 0x98, 0x49, 0x03).br(0xD0, "mb_sh")
        a.label("mb_v").b(0xA5, 0x98, 0x49, 0x0C)
        a.label("mb_sh").b(0x09, 0x80, 0x85, 0xC0, 0xA9, 0x20, 0x85, 0xD3)
        a.label("mb_stop").b(0xA9, 0x00).abs(0x8D, MS)
        a.label("mb_cancel").b(0xA9, 0x00).abs(0x8D, MS).b(0xA5, 0xB9, 0x29, 0x0F, 0xC9, 0x02).br(0xD0, "mb_r2")
        a.b(0xA9, 0x04, 0x85, 0xB9, 0xA9, 0x01).abs(0x8D, 0x03DD)
        a.label("mb_r2").b(0xA2, 0x00, 0x60)
        a.label("mb_keep").b(0xA9, 0x02, 0x85, 0xB9).abs(0x8D, 0x03DD).b(0xA9, 0x00, 0x85, 0xAC, 0x60)
        # the cloud: 16 pixels behind Link, frames 2 / 3 by turns
        a.label("mb_cloud").b(0xA5, 0x70, 0x85, 0x00, 0xA5, 0x84, 0x85, 0x01, 0xA5, 0x98)
        a.b(0xC9, 0x01).br(0xD0, "mb_k2").b(0xA5, 0x00, 0x38, 0xE9, 0x10, 0x85, 0x00).br(0xB0, "mb_kd")
        a.label("mb_k2").b(0xC9, 0x02).br(0xD0, "mb_k4").b(0xA5, 0x00, 0x18, 0x69, 0x10, 0x85, 0x00).br(0x90, "mb_kd")
        a.label("mb_k4").b(0xC9, 0x04).br(0xD0, "mb_k8").b(0xA5, 0x01, 0x38, 0xE9, 0x10, 0x85, 0x01).br(0xB0, "mb_kd")
        a.label("mb_k8").b(0xA5, 0x01, 0x18, 0x69, 0x10, 0x85, 0x01)
        a.label("mb_kd").abs(0xAD, MT).b(0x4A, 0x4A, 0x29, 0x01, 0x18, 0x69, 0x02, 0xA2, 0x0D).abs(0x20, DRAW_CLOUD)
        a.b(0x60)
        a.label("mb_open")
        a.b(0xA5, 0xBC).br(0xD0, "mb_ox").b(0xA2, 0x10, 0xA9, 0x12).abs(0x20, PLACE_WEAPON).b(0xA9, 0x00, 0x85, 0xBC, 0x85, 0x38)
        a.b(0xA5, 0x10).br(0xD0, "mb_uw").b(0xA9, 0x02).abs(0x8D, GB).br(0xD0, "mb_ox")
        a.label("mb_uw").b(0xA5, 0x12, 0xC9, 0x09).br(0xF0, "mb_ox").b(0xA0, 0x04)
        a.label("mb_hl").b(0x88).br(0x30, "mb_ox").abs(0xB9, w["hx"]).b(0x38, 0xE5, 0x80).abs(0x20, w["abs"])
        a.b(0xC9, 0x18).br(0xB0, "mb_hl").abs(0xB9, w["hy"]).b(0x38, 0xE5, 0x94).abs(0x20, w["abs"])
        a.b(0xC9, 0x18).br(0xB0, "mb_hl").abs(0xB9, w["rev"]).b(0x85, 0x02, 0x25, 0xEE).br(0xD0, "mb_ox")
        a.b(0xA5, 0x54).br(0xD0, "mb_ox").b(0xA2, 0x10).abs(0x20, w["find"]).b(0xC9, 0x04).br(0xD0, "mb_ox")
        a.b(0xA9, 0x06, 0x85, 0x54, 0xA5, 0x02, 0x85, 0x55)
        a.label("mb_ox").b(0x60)
        return a
    size = len(build(0x8000).final())   # (where it goes: "bank5", else bank 5's other run - New Enemies,
    reg = next((r for r in ("bank5", "bank5b") if space.left(rom, r) >= size), None)   #  Shrines and the rest fill
    assert reg, f"relics: bank 5 short ({size} wanted)"                              #  "bank5" first)
    org = space.next_free(rom, reg)
    a = build(org)
    code = bytearray(a.final())
    # (the gate's routine number: LDX #$FF above)
    i = code.find(bytes([0xA2, 0xFF, 0x20, GATE & 0xFF, GATE >> 8]))
    assert i > 0
    code[i + 1] = _mb["fn"]
    assert space.alloc(rom, reg, bytes(code)) == org
    mb = a.labels["MB"]
    for b in (7, 15):
        here = _input_call(rom, b)
        if not here:
            continue
        c, t = here
        R.patch(rom, b, c + 5, bytes([0x20, t & 0xFF, t >> 8]), bytes([0x20, mb & 0xFF, mb >> 8]),
                "relics: the Mercury Boots")
    # (bank 4) UpdateRockWall's search for a blast in slot $10: RW - GB set and the slot empty, a blast there
    org = space.next_free(rom, "bank4")
    r = Asm(org)
    r.label("RW").b(0xA0, 0x10).abs(0xAD, GB).br(0xF0, "rw_n").b(0xA5, 0xBC).br(0xD0, "rw_n").b(0xA9, 0x13).br(0xD0, "rw_c")
    r.label("rw_n").b(0xA5, 0xBC)
    r.label("rw_c").b(0xC9, 0x13, 0x60)
    assert space.alloc(rom, "bank4", r.final()) == org
    at = R.find(rom, 4, ROCK_WALL, "relics: the rock walls' bomb check")
    R.patch(rom, 4, at, ROCK_WALL, bytes([0x20, org & 0xFF, org >> 8, 0xEA, 0xEA, 0xEA, 0xEA]),
            "relics: the Mercury Boots (rock walls)")


def _bomb_wall(rom) -> dict:
    """The fixed bank's bomb wall check (UpdateBomb, its minor state 4): its tables' and routines' addresses."""
    import re
    from . import rom as R
    o = R.off(7, 0xC000)
    m = list(BOMB_WALL.finditer(bytes(rom[o:o + 0x4000])))
    assert len(m) == 1, "relics: the bomb's wall check"
    g = [int.from_bytes(x, "little") for x in m[0].groups()]
    return dict(hx=g[0], abs=g[1], hy=g[2], rev=g[3], find=g[4])
