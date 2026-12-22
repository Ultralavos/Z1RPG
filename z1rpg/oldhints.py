"""(0.230, owner 2026-12-22) RPG off: the old men of levels 1-8 (either quest's) say hints of Z1RPG's pool (z1rpg.economy's
statements - none the pay hint caves say) instead of the game's own words.

Their game quotes ($13-$18, $1A, $1C-$21: "EASTMOST PENNINSULA IS THE SECRET." ... "10TH ENEMY HAS THE BOMB."; not the
bomb man's $19, the mugger's $1B, Level 9's $22-$25) each get a hint of their own (0.232, owner 2026-12-22: 13, none
said twice). The words, known only at the end (write), go into the room those 13 quotes' own words took (no one else
reads them) and RESERVED more 72-byte runs kept in bank 1 while the game is built (reserve); each quote's pointer in
z1rpg.quotes' table copy is set to its hint. RPG on: they are stat old men."""
from . import rom as R, quotes, space
from .economy import RESERVE

OLD = (0x13, 0x14, 0x15, 0x16, 0x17, 0x18, 0x1A, 0x1C, 0x1D, 0x1E, 0x1F, 0x20, 0x21)
K = len(OLD)
RESERVED = 6                            # (bank 1's runs kept besides the old words' room)
_kept = {}


def _span(rom, q) -> tuple:
    o = R.off(1, quotes.QUOTES)
    a = rom[o + 2 * q] | rom[o + 2 * q + 1] << 8
    p = R.off(1, a)
    while rom[p] & 0xC0 != 0xC0:
        p += 1
    return a, a + (p - R.off(1, a)) + 1


def reserve(rom: bytearray, seed) -> None:
    spans = {q: _span(rom, q) for q in range(quotes.COUNT)}
    free = []
    for q in OLD:                               # (only if no other quote's words share the room)
        a, b = spans[q]
        if not any(s < b and a < e for k, (s, e) in spans.items() if k not in OLD):
            free.append((a, b))
    free.sort()
    merged = []
    for a, b in free:
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    from .trade import words
    n = len(words(RESERVE))
    for _ in range(RESERVED):
        merged.append((space.alloc(rom, "bank1q", b"\xFF" * n), None))
    _kept["chunks"] = [(a, b if b is not None else a + n) for a, b in merged]


def active() -> bool:
    return bool(_kept.get("chunks"))


def write(rom: bytearray, said: list) -> None:
    """Each old quote its hint: the longest first, each into the run with the least room left that holds it."""
    from .trade import words, wrap
    room = [[a, b] for a, b in _kept["chunks"]]
    tbl = quotes.TABLE_AT["last"]
    for q, text in sorted(zip(OLD, said), key=lambda t: -len(words(wrap(t[1])))):
        rows = wrap(text)
        data = words(rows)
        assert len(rows) <= 3, text
        fit = [c for c in room if c[1] - c[0] >= len(data)]
        if not fit:                             # (no room: the shortest hint's words this one says too - never seen)
            data, rows = words(wrap("IT'S A SECRET TO EVERYBODY.")), None
            fit = [c for c in room if c[1] - c[0] >= len(data)]
        c = min(fit, key=lambda c: c[1] - c[0])
        at = c[0]
        rom[R.off(1, at):R.off(1, at) + len(data)] = data
        c[0] += len(data)
        o = R.off(1, tbl + 2 * q)
        rom[o:o + 2] = bytes([at & 0xFF, at >> 8])


def clear() -> None:
    _kept.clear()
