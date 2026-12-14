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


def reset(rom) -> None:
    _extra[id(rom)] = []


def add(rom: bytearray, rows) -> int:
    """New words (rows of at most 24): the new quote number."""
    from .trade import words
    at = space.alloc(rom, "bank1q", words(rows))
    lst = _extra.setdefault(id(rom), [])
    lst.append(at)
    return COUNT + len(lst) - 1


def finish(rom: bytearray) -> None:
    """The table's copy (the game's 38 and the new ones) and the reads' patch."""
    o = R.off(1, QUOTES)
    table = bytes(rom[o:o + 2 * COUNT]) + b"".join(bytes([a & 0xFF, a >> 8]) for a in _extra.get(id(rom), []))
    at = space.alloc(rom, "bank1q", table)
    c = R.find(rom, 1, READ, "quotes: the reads")
    lo, hi = at & 0xFF, at >> 8
    R.patch(rom, 1, c, READ, bytes([0xAC, 0x15, 0x04, 0xB9, lo, hi, 0x85, 0x00, 0xC8, 0xB9, lo, hi]),
            "quotes: the reads")
