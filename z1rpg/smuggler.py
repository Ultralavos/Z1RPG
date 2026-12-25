"""The smuggler (owner 2026-12-24; the test branch, with the Shrines flag; the Gambitomizer's gambit.secret): one seed
in three a one-time shop on one of four screens that have no secret in either quest, there once all four shrines'
prizes are taken (each prize room's memory, bit $10); once Link buys from it (the screen's overworld room memory,
bit $10 - no cave was ever there) the cave stays, its wares gone.

  C11  the desert: C3's two-door mouth, its Armos brown bushes          (walk in)
  A9   east Death Mountain: C16's mouth in the middle                     (walk in)
  E13  the forest: a bomb wall                                            (bomb)
  D3   east of the graveyard: four bushes, one burns                      (candle)

The screen's version with the way in: a layout of its own (gambit.columns: new columns in bank 5's free run), its
destination shop A's (dest $1D) and where Link comes out; the overworld's load (z1rpg.shrines' bank 6 wrapper) puts
it in. The shop (bank 1, the cave's start after z1rpg.shopquote's SQ): "A TURNCOAT DODONGO NAMED DONGO HELPED ME
SMUGGLE THESE." - the ring (red ring; ring upgrade with RPG on or Gambitomize), the sword (magical sword; with
either on two sword upgrades) at 25 rupees each, and 1-3 triforce pieces (the seed's) at 50 a piece: the pieces Link
lacks, lowest levels first (owner 2026-12-25: fewer left to him - that many, 50 a piece). A ware he has (owner
2026-12-25): the first of FALLBACKS he lacks and no other ware fell back to. Buying one: his wares are gone (the cave stays, he still talks).
The hint: a door repair cave becomes a hint old man (dest $15, his words by screen): where to go, or with no shop
this seed "THE OLD SMUGGLER IS ON VACATION.\""""
import random

from . import rom as R, space
from .asm import Asm

CHANCE = 1 / 3
SCREENS = (0x2A, 0x08, 0x4C, 0x32)              # C11, A9, E13, D3
C3, C16 = 0x22, 0x2F
SHOP_DEST, HINT_DEST, DOOR_REPAIR = 0x1D, 0x15, 0x17
SHOP_PERSON = 0x6A + SHOP_DEST - 0x10
PRICE, PIECE_PRICE, SALES = 25, 50, (1, 2, 3)
OW_MEM = 0x067F                                 # the overworld's room memory (bit $10: bought)
RAM_A, RAM_B, RAM_D, RAM_F = 0x687E, 0x68FE, 0x69FE, 0x6AFE     # (bank 6 $8400.. as the overworld's load copies it)
CAVE_WARES, CAVE_PRICES = 0x6A7E, 0x6ABA        # (RAM: the cave table's copy, 3 a cave)
WARES_ROM, PRICES_ROM = 0x8600, 0x863C          # bank 6
TAKE_CALL, TAKE_ITEM = 0x891E, 0x7370           # bank 1: an item Link touches in a cave -> TakeItem (WRAM)
QUOTE_SITE = bytes.fromhex("a8b9a28548293f")    # (z1rpg.shopquote's SITE: its STA $0415 at +7 its JSR SQ)
DONGO = "A TURNCOAT DODONGO NAMED DONGO HELPED ME SMUGGLE THESE."
HINTS = {0x2A: "AFTER COMPLETING ALL SHRINES, HEAD TO THE DESERT.",          # (owner 2026-12-24, his words)
         0x08: "AFTER COMPLETING ALL SHRINES HEAD TO EAST DEATH MOUNTAIN.",
         0x4C: "AFTER COMPLETING ALL FOUR SHRINES, BOMB THE GREEN WALL IN THE FOREST.",
         0x32: "AFTER COMPLETING ALL THE SHRINES BURN THE BUSH EAST OF THE GRAVEYARD."}
VACATION = "THE OLD SMUGGLER IS ON VACATION."
RED_RING, RING_UP, MAGIC_SWORD, SWORD_UP, TRIFORCE, HEART = 0x13, 0x12, 0x03, 0x02, 0x1B, 0x22
NAMES = {0x2A: "C11 (the desert)", 0x08: "A9 (east Death Mountain)", 0x4C: "E13 (the forest)",
         0x32: "D3 (east of the graveyard)"}
# (owner 2026-12-25) a ware Link already has (ring or sword at the top, every triforce piece): the first of these he
# lacks (red bombs only with RPG on; the bomb pack always)
FALLBACKS = ((0x0B, 25, 0x0664, 1), (0x0D, 10, 0x0663, 1), (0x2B, 10, 0x066B, 1), (0x0A, 10, 0x065A, 1),
             (0x00, 1, None, None))         # (item, price, has: its place, at least)
CUR = {}
_kept = {}


class _Shim:
    """gambit.columns' space: its "columns" room bank 5's free run (z1rpg.space's "bank5")."""
    def __init__(self):
        b, lo, hi = space.REGIONS["bank5"]
        self.REGIONS = {"columns": (5, lo, hi)}

    def alloc(self, rom, region, data):
        return space.alloc(rom, "bank5", data)


def _columns():
    from . import dshuffle
    dshuffle._z()
    import gambit.columns as C
    C.space = _Shim()
    return C


def _design(out, s, rng):
    """{(col, row): square} for the screen's version, the door (col, row) and its kind ("open", "bomb", "burn")."""
    from gambit import overworld as O
    L = O.layout(out, s)
    put = {}
    if s == 0x2A:                               # C3's mouth, its Armos brown bushes, on the sand
        M = O.layout(out, C3)
        for c in range(3, 13):
            for r in range(3, 7):
                q = M[c][r]
                if q == 0x0E:
                    continue
                put[c, r] = O.PLAIN[O.SQ_TREE] if q == O.SQ_ARMOS else q
        return put, (7, 4), "open"
    if s == 0x08:                               # C16's mouth, in the middle
        M = O.layout(out, C16)
        for c in range(3):
            for r in range(2):
                put[6 + c, 3 + r] = M[5 + c][3 + r]
        return put, (7, 4), "open"
    if s == 0x4C:                               # a bomb wall: a tree wall's square with ground below
        cands = [(c, r) for c in range(2, 14) for r in range(1, 9) if L[c][r] == 0x1B and L[c][r + 1] == 0x0E]
        c, r = rng.choice(cands)
        put[c, r] = O.SQ_BOMB
        return put, (c, r), "bomb"
    # D3: four bushes on row 7, one burns
    cols = (4, 6, 8, 10)
    burn = rng.choice(cols)
    for c in cols:
        put[c, 7] = O.SQ_TREE if c == burn else O.PLAIN[O.SQ_TREE]
    return put, (burn, 7), "burn"


def early(rom: bytearray, seed, rpg: bool = False, gamb: bool = False) -> None:
    """(before z1rpg.quotes.finish) The seed's roll - a smuggler or not, his screen - and the two quotes."""
    from . import quotes
    from .trade import wrap
    CUR.clear()
    rng = random.Random(f"z1rpg-smuggler-{seed}")
    from .trade import words

    def add(rows):                      # (bank 1 anywhere: the words' room where there is some)
        n = len(words(rows))
        from . import relics           # (Relics: z1rpg.relics' draw and take need wram2 - bank1b first)
        order = ("bank1b", "wram2", "bank1d") if relics.ON else ("wram2", "bank1d", "bank1b")
        return quotes.add(rom, rows, next(r for r in order   # (not bank1q: the quotes'
                                                                                 #  table; nor bank1: the old men's)
                                          if space.left(rom, r) >= n))
    if rng.random() < CHANCE:
        CUR["want"] = rng.choice(SCREENS)
        CUR["qd"] = add(wrap(DONGO))
        either = rpg or gamb
        n = rng.choice(SALES)
        CUR.update(pieces=n, twice=either, rpg=rpg,
                   wares=(RING_UP if either else RED_RING, SWORD_UP if either else MAGIC_SWORD, TRIFORCE),
                   prices=(PRICE, PRICE, PIECE_PRICE * n))
    CUR["qh"] = add(wrap(HINTS[CUR["want"]] if "want" in CUR else VACATION))


def plan(out: bytearray, seed, shrines, rpg: bool, gamb: bool) -> dict:
    """The seed's smuggler (CUR: screen, on = the version's A, B, D, F, wares) and the hint's door repair screen."""
    from gambit import overworld as O
    from .rando import LEVEL_BLOCK_DEST
    rng = random.Random(f"z1rpg-smuggler-place-{seed}")
    B = R.off(6, LEVEL_BLOCK_DEST)
    taken = {sh.get("screen") for sh in shrines}
    repairs = [s for s in range(128) if out[B + s] >> 2 == DOOR_REPAIR and s not in taken]
    CUR["hint"] = rng.choice(repairs) if repairs else None
    if "want" not in CUR:
        return CUR
    s = CUR["want"]
    C = _columns()
    if not C.free_layouts(out):
        return CUR
    put, (dc, dr), kind = _design(out, s, rng)
    lay = out[O.D + s] & 0x7F
    codes = list(out[O.LAYOUTS + 16 * lay:O.LAYOUTS + 16 * lay + 16])
    for c in sorted({c for c, _ in put}):
        sq = O.column(out, codes[c])
        for (cc, r), q in put.items():
            if cc == c:
                sq[r] = q
        codes[c] = C.add(out, sq)
    new = C.new_layout(out, codes)
    from gambit.secret import _exit
    L = O.layout(out, s)
    ex, ey = _exit(L, "stairs" if kind == "burn" else "bomb", dc, dr)
    a = ex << 4 | out[O.A + s] & 0x0F
    b = SHOP_DEST << 2 | out[O.B + s] & 0x03
    d = out[O.D + s] & 0x80 | new
    f = out[O.F + s] & 0x38 | ey
    CUR.update(screen=s, kind=kind, door=(dc, dr), on=(a, b, d, f), layout=new)
    return CUR


def unlock(a: Asm, shrines) -> None:
    """(bank 6, the overworld's load, after the game's) All four prizes taken and nothing bought: the version in."""
    if "on" not in CUR:
        return
    from .levels import MEMORY
    s = CUR["screen"]
    for k, sh in enumerate(shrines):
        a.abs(0xAD, MEMORY[sh["grid"]] + sh["prize"]).b(0x29, 0x10).br(0xF0, "sm_x")
    for ram, v in zip((RAM_A, RAM_B, RAM_D, RAM_F), CUR["on"]):
        a.b(0xA9, v).abs(0x8D, ram + s)
    a.label("sm_x")


def hooks(out: bytearray) -> None:
    """Bank 1: the cave's start (after z1rpg.shopquote's SQ: the shop's wares, prices and words; the hint's words) and
    the take (bought: the shop gone; the sword twice; the pieces)."""
    hint = CUR.get("hint")
    if hint is None and "on" not in CUR:
        return
    c = R.find(out, 1, QUOTE_SITE + bytes([0x20]), "smuggler: the cave's quote (after shopquote's JSR SQ)")
    sq = out[R.off(1, c + 8)] | out[R.off(1, c + 9)] << 8
    from . import relics                                          # (Relics: wram2 last)
    regions = (("bank1q", "bank1", "bank1d", "bank1b", "wram2") if relics.ON else
               ("wram2", "bank1q", "bank1", "bank1d", "bank1b"))  # (wram2: bank 1 $B770-$B86F - run from bank 1's
                                                                  #  ROM here, the cave's code's bank)
    reg = lambda n: next(r for r in regions if space.left(out, r) >= n)
    qh, qd = CUR["qh"], CUR.get("qd")
    ci = SHOP_DEST - 0x10
    if "on" in CUR:
        w0 = out[R.off(6, WARES_ROM + 3 * ci):R.off(6, WARES_ROM + 3 * ci) + 3]
        wares = [(w0[k] & 0xC0) | CUR["wares"][k] for k in range(3)]

    def build(org):
        a = Asm(org)
        a.label("sm").abs(0x20, sq).b(0xA5, 0x10).br(0xD0, "sm_r").b(0xA5, 0xEB)
        if "on" in CUR:
            a.b(0xC9, CUR["screen"]).br(0xD0, "sm_h").abs(0xAD, 0x0350).b(0xC9, SHOP_PERSON).br(0xD0, "sm_r")
            a.b(0xA2, 0x00)
            a.label("sm_l").abs(0xBD, "sm_w").abs(0x9D, CAVE_WARES + 3 * ci).abs(0xBD, "sm_p")
            a.abs(0x9D, CAVE_PRICES + 3 * ci).b(0xE8, 0xE0, 0x03).br(0xD0, "sm_l")
            a.b(0x98, 0x48, 0xA2, _kept["fn"]).abs(0x20, _gate()).b(0x68, 0xA8)  # (SM_FB, bank 8; Y kept)
            a.abs(0xAD, OW_MEM + CUR["screen"]).b(0x29, 0x10).br(0xF0, "sm_q")   # (bought: his wares gone)
            a.b(0xA2, 0x02).label("sm_e").abs(0xBD, CAVE_WARES + 3 * ci).b(0x09, 0x3F).abs(0x9D, CAVE_WARES + 3 * ci)
            a.b(0xA9, 0x00).abs(0x9D, CAVE_PRICES + 3 * ci).b(0xCA).br(0x10, "sm_e")
            a.b(0xBA).abs(0xBD, 0x0103).b(0x29, 0x3F).abs(0x9D, 0x0103)  # (and the cave's kind no shop: the game's
            a.label("sm_q")                                              #  pushed byte, its bits 6-7)
            a.b(0xA9, 2 * qd).abs(0x8D, 0x0415).b(0x60)
            a.label("sm_h")
        if hint is not None:
            a.b(0xC9, hint).br(0xD0, "sm_r").b(0xA9, 2 * qh).abs(0x8D, 0x0415)
        a.label("sm_r").b(0x60)
        if "on" in CUR:
            a.label("sm_w").b(*wares)
            a.label("sm_p").b(*CUR["prices"])
        return a
    r1 = reg(len(build(0x8000).final()))
    a = build(space.next_free(out, r1))
    assert space.alloc(out, r1, a.final()) == a.org
    R.patch(out, 1, c + 7, bytes([0x20, sq & 0xFF, sq >> 8]), bytes([0x20, a.labels["sm"] & 0xFF,
                                                                    a.labels["sm"] >> 8]), "smuggler: the cave's start")
    if "on" not in CUR:
        return
    s = CUR["screen"]
    def build_t(org):
        t = Asm(org)
        t.label("tk").b(0x48, 0xA5, 0x10).br(0xD0, "tk_n").b(0xA5, 0xEB, 0xC9, s).br(0xD0, "tk_n")
        t.abs(0xAD, 0x0350).b(0xC9, SHOP_PERSON).br(0xD0, "tk_n")
        t.abs(0xAD, OW_MEM + s).b(0x09, 0x10).abs(0x8D, OW_MEM + s)          # (bought: the shop gone)
        t.b(0xA9, 0xFF).abs(0x8D, 0x0422).abs(0x8D, 0x0423).abs(0x8D, 0x0424)   # (the other wares gone too)
        t.b(0x68)
        if CUR["twice"]:
            t.b(0xC9, SWORD_UP).br(0xD0, "tk_t").b(0x48).abs(0x20, TAKE_ITEM).b(0x68).abs(0x4C, TAKE_ITEM)
        t.label("tk_t").b(0xC9, TRIFORCE).br(0xD0, "tk_g").abs(0x4C, tri)
        t.label("tk_g").abs(0x4C, TAKE_ITEM)
        t.label("tk_n").b(0x68).abs(0x4C, TAKE_ITEM)
        return t

    def build_p(org):                       # (the pieces: the ones Link lacks, lowest first; then a heart)
        p = Asm(org)
        p.label("tp").b(0xA0, CUR["pieces"], 0xA2, 0x00, 0xA9, 0x01, 0x85, 0x00)
        p.label("tp_l").abs(0xAD, 0x0671).b(0x25, 0x00).br(0xD0, "tp_nx")
        p.abs(0xAD, 0x0671).b(0x05, 0x00).abs(0x8D, 0x0671).b(0x88).br(0xF0, "tp_d")
        p.label("tp_nx").b(0x06, 0x00).br(0xD0, "tp_l")
        p.label("tp_d").b(0xA9, HEART).abs(0x4C, TAKE_ITEM)
        return p
    r3 = reg(len(build_p(0x8000).final()))
    p = build_p(space.next_free(out, r3))
    assert space.alloc(out, r3, p.final()) == p.org
    tri = p.labels["tp"]
    r2 = reg(len(build_t(0x8000).final()))
    t = build_t(space.next_free(out, r2))
    assert space.alloc(out, r2, t.final()) == t.org
    R.patch(out, 1, TAKE_CALL, bytes([0x20, TAKE_ITEM & 0xFF, TAKE_ITEM >> 8]),
            bytes([0x20, t.labels["tk"] & 0xFF, t.labels["tk"] >> 8]), "smuggler: the take")


def code8(a, g, rom) -> None:
    """(bank 8; z1rpg.gate's SM_FB, from the shop's start) Each ware Link already has -> the first of FALLBACKS he
    lacks and no other ware took, its price; the pieces fewer than the seed's left to him -> that many's price."""
    from . import shrines
    if "want" not in CUR or not shrines.CUR.get("shrines"):
        return
    from . import stick
    _kept["fn"] = g.fn("SM_FB")
    ci = SHOP_DEST - 0x10
    w0 = rom[R.off(6, WARES_ROM + 3 * ci):R.off(6, WARES_ROM + 3 * ci) + 3]
    wares = [(w0[k] & 0xC0) | CUR["wares"][k] for k in range(3)]
    rpg = CUR["twice"] and CUR["rpg"]
    has0 = [(0x0662, 2), (stick.TIER, 5) if rpg else (0x0657, 3), (0x0671, 0xFF)]  # (ring, sword, every piece)
    fbs = [f for f in FALLBACKS if f[0] != 0x2B or rpg]

    n = CUR["pieces"]

    if True:                            # ($02 the slot, 0 up to 2; $03 the fallbacks taken; $00/$01 its "has" place)
        a.label("SM_FB").b(0x98, 0x48, 0xA9, 0x00, 0x85, 0x02, 0x85, 0x03)     # (Y kept: the game's cave index)
        a.label("fb_l").b(0xA6, 0x02).abs(0xBD, "fb_hl").b(0x85, 0x00).abs(0xBD, "fb_hh").b(0x85, 0x01)
        a.b(0xA0, 0x00, 0xB1, 0x00).abs(0xDD, "fb_hn").br(0x90, "fb_no").b(0xA0, 0xFF)
        a.label("fb_f").b(0xC8).abs(0xBE, "fb_fh").br(0xF0, "fb_s")      # (the bomb pack: always)
        a.abs(0xB9, "fb_bit").b(0x25, 0x03).br(0xD0, "fb_f")              # (another ware's fallback already)
        a.abs(0xBD, 0x0600).br(0xD0, "fb_f")                              # (he has it)
        a.abs(0xB9, "fb_bit").b(0x05, 0x03, 0x85, 0x03)
        a.label("fb_s").b(0xA6, 0x02).abs(0xBD, "fb_wt").abs(0x19, "fb_fi").abs(0x9D, CAVE_WARES + 3 * ci)
        a.abs(0xB9, "fb_fp").abs(0x9D, CAVE_PRICES + 3 * ci).abs(0x4C, "fb_n")
        # (the pieces: fewer than the seed's left to him - that many, 50 a piece)
        a.label("fb_no").b(0xE0, 0x02).br(0xD0, "fb_n").abs(0xAD, 0x0671).b(0xA2, 0x08, 0xA0, 0x00)
        a.label("fb_c").b(0x4A).br(0xB0, "fb_c1").b(0xC8)
        a.label("fb_c1").b(0xCA).br(0xD0, "fb_c").b(0xC0, n).br(0xB0, "fb_n")
        a.abs(0xB9, "fb_pp").abs(0x8D, CAVE_PRICES + 3 * ci + 2)
        a.label("fb_n").b(0xE6, 0x02, 0xA5, 0x02, 0xC9, 0x03).br(0xD0, "fb_l").b(0x68, 0xA8, 0x60)
        a.label("fb_hl").b(*[at & 0xFF for at, _ in has0])
        a.label("fb_hh").b(*[at >> 8 for at, _ in has0])
        a.label("fb_hn").b(*[n_ for _, n_ in has0])
        a.label("fb_wt").b(*[w & 0xC0 for w in wares])
        a.label("fb_fh").b(*[(h or 0) & 0xFF for _, _, h, _ in fbs])
        a.label("fb_fi").b(*[it for it, _, _, _ in fbs])
        a.label("fb_fp").b(*[pr for _, pr, _, _ in fbs])
        a.label("fb_bit").b(*[1 << k for k in range(len(fbs))])
        a.label("fb_pp").b(*[PIECE_PRICE * k for k in range(4)])


def _gate() -> int:
    from .gate import GATE
    return GATE


def _rpg() -> bool:
    from . import mode
    return bool(mode.RPG)


def place_hint(out: bytearray) -> None:
    from .rando import LEVEL_BLOCK_DEST
    h = CUR.get("hint")
    if h is not None:
        B = R.off(6, LEVEL_BLOCK_DEST)
        out[B + h] = (out[B + h] & 0x03) | HINT_DEST << 2


def spoiler() -> str:
    from .spoiler import screen_name
    s = ""
    if "on" in CUR:
        w = ["ring upgrade" if CUR["twice"] else "red ring", "two sword upgrades" if CUR["twice"] else "magical sword"]
        s += (f"\nSmuggler: {NAMES[CUR['screen']]} ({CUR['kind']}), after all four shrines: {w[0]} {PRICE}, {w[1]} "
              f"{PRICE}, {CUR['pieces']} triforce piece{'s' if CUR['pieces'] > 1 else ''} {CUR['prices'][2]}"
              " - one buy\n")
    if CUR.get("hint") is not None:
        s += f"Smuggler's hint: {screen_name(CUR['hint'])}\n"
    return s
