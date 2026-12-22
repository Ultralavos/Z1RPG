"""The quotes (owner 2026-12-14): the game's 38 people's words ($00-$25) plus Z1RPG's own, past them.

The game reads a quote's words through its pointer table (bank 1 $8000 + $0415, the quote number x 2: LDY $0415 /
LDA $8000,Y twice, bank 1 $8837). Both reads take a copy of the table (bank 1, "bank1q") that goes on past $25:
each new quote (add) gets the next number, its words also in "bank1q". Every quote the game has keeps its number
and words - the game's every quote is someone's in some level or quest (quote $1A and $1E are no one's in the
first quest's rooms; they stay as they are).
"""
from . import rom as R, space

QUOTES, COUNT = 0x8000, 0x26
READ = bytes.fromhex("ac1504b90080850 0c8b90080".replace(" ", ""))
_extra = {}
TABLE_AT = {}                           # (0.232) where finish put the table's copy (z1rpg.oldhints sets entries in it)
ALIAS = {}                              # (owner 2026-12-21) {a game quote: a new quote} - the game's number reads the new
                                        # words (the Lost Hills old man's hint: z1rpg.economy)


def reset(rom) -> None:
    _extra[id(rom)] = []
    ALIAS.clear()                       # (0.230: each build sets its own)
    from . import oldhints, shopquote
    oldhints.clear()
    shopquote.clear()


def add(rom: bytearray, rows, region: str = "bank1q") -> int:
    """New words (rows of at most 24): the new quote number (their words in region: bank 1's)."""
    from .trade import words
    at = space.alloc(rom, region, words(rows))
    lst = _extra.setdefault(id(rom), [])
    lst.append(at)
    return COUNT + len(lst) - 1


def finish(rom: bytearray) -> None:
    """The table's copy (the game's 38 and the new ones) and the reads' patch."""
    o = R.off(1, QUOTES)
    table = bytearray(rom[o:o + 2 * COUNT]) + b"".join(bytes([a & 0xFF, a >> 8]) for a in _extra.get(id(rom), []))
    for old, new in ALIAS.items():
        table[2 * old:2 * old + 2] = table[2 * new:2 * new + 2]
    table = bytes(table)
    at = space.alloc(rom, "bank1q", table)
    TABLE_AT[id(rom)] = TABLE_AT["last"] = at
    c = R.find(rom, 1, READ, "quotes: the reads")
    lo, hi = at & 0xFF, at >> 8
    R.patch(rom, 1, c, READ, bytes([0xAC, 0x15, 0x04, 0xB9, lo, hi, 0x85, 0x00, 0xC8, 0xB9, lo, hi]),
            "quotes: the reads")
