"""(0.234, owner 2026-12-22) Shop D on two screens, whatever screen the overworld shuffle puts it on (owner 2026-12-22:
shop D only - one cave type; other shops there keep their own words and prices, and so does shop D anywhere else):

  E12 (the first quest's potion shop, behind the bush)   "THE BEST SHOPS ARE HERE AT MCCLEAN!", prices 10% off
  C16 (the island past the river)                        "WELCOME TO KING ISLAND", prices 10% up

(owner 2026-12-22: not in the manual.) How: the cave's start (bank 1 $8606, STA $0415 - the quote its person says,
from the cave table) becomes JSR SQ (bank 1's free run): the store, then in shop D (person $7A) its three prices in
the cave table's RAM copy ($6ABA + 3 x 16) set from PRICES - the seed's own, E12's or C16's (filled at the end, write:
the prices the build gave shop D) - and on E12 / C16 that screen's quote. Both RPG on and off."""
from . import rom as R, space, quotes
from .asm import Asm

SHOP_D, CAVE_D = 0x7A, 0x10             # (its person; its cave number, dest $20 - $10)
SCREENS = {0x4B: ("THE BEST SHOPS ARE HERE AT MCCLEAN!", 0.9), 0x2F: ("WELCOME TO KING ISLAND", 1.1)}
PRICES_ROM = 0x863C                     # bank 6: the caves' prices (3 a cave)
PRICES_RAM = 0x6ABA                     # (its RAM copy: bank 6 $8400-$86FF at $687E)
SITE = bytes.fromhex("a8b9a28548293f8d15046829c0")       # (TAY / LDA $85A2,Y / PHA / AND #$3F / STA $0415 / PLA / AND #$C0)
REGION = "bank1d"                       # (0.236: bank 1's free run before $A500 - "bank1", "bank1q" are all but full)
_kept = {}


def apply(rom: bytearray, gambit: bool = False) -> None:
    from .trade import wrap
    c = R.find(rom, 1, SITE, "shopquote: the cave's quote")
    nums = {s: quotes.add(rom, wrap(t), REGION) for s, (t, _) in SCREENS.items()}
    assert all(2 * n < 0x100 for n in nums.values())
    tbl = space.alloc(rom, REGION, bytes(3 * (1 + len(SCREENS))))
    a = Asm(space.next_free(rom, REGION))
    a.abs(0x8D, 0x0415)
    if gambit:                                  # (the test branch: z1rpg.gambitize's GS - its JSR written later)
        a.label("sq_gs").b(0xEA, 0xEA, 0xEA)
    a.abs(0xAD, 0x0350).b(0xC9, SHOP_D).br(0xD0, "sq_x")
    a.b(0x8A, 0x48, 0x98, 0x48)                 # (X, Y kept)
    a.b(0xA2, 0x00).b(0xA5, 0xEB)
    for k, (s, n) in enumerate(nums.items(), 1):
        a.b(0xC9, s).br(0xD0, f"sq_n{s}").b(0xA2, 3 * k).b(0xA9, 2 * n).abs(0x8D, 0x0415).abs(0x4C, "sq_p")
        a.label(f"sq_n{s}")
    a.label("sq_p").b(0xA0, 0x00)
    a.label("sq_l").abs(0xBD, tbl).abs(0x99, PRICES_RAM + 3 * CAVE_D).b(0xE8, 0xC8, 0xC0, 0x03).br(0xD0, "sq_l")
    a.b(0x68, 0xA8, 0x68, 0xAA)
    a.label("sq_x").b(0x60)
    code = a.final()
    at = space.alloc(rom, REGION, code)
    assert at == a.org
    R.patch(rom, 1, c + 7, bytes.fromhex("8d1504"), bytes([0x20, at & 0xFF, at >> 8]), "shopquote: the cave's quote")
    _kept["tbl"] = tbl
    if gambit:
        _kept["gs_at"] = a.labels["sq_gs"]


def write(rom: bytearray) -> None:
    """Shop D's prices as the build left them, then E12's and C16's."""
    if "tbl" not in _kept:
        return
    o = R.off(6, PRICES_ROM + 3 * CAVE_D)
    base = list(rom[o:o + 3])
    rows = [base] + [[min(255, max(1, int(p * f + 0.5))) if p else 0 for p in base] for _, f in SCREENS.values()]
    t = R.off(1, _kept["tbl"])
    rom[t:t + 3 * len(rows)] = bytes(sum(rows, []))


def clear() -> None:
    _kept.clear()
