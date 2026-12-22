"""(0.230, owner 2026-12-22) RPG off: the old men of levels 1-8 (either quest's) say hints of Z1RPG's pool (z1rpg.economy's
statements - none the pay hint caves say) instead of the game's own words.

Their game quotes ($13-$18, $1A, $1C-$21: "DODONGO DISLIKES SMOKE." ... "10TH ENEMY HAS THE BOMB."; not the bomb man's
$19, the mugger's $1B, Level 9's $22-$25) read K new quotes through z1rpg.quotes' ALIAS, dealt at random (each new
quote at least once); the words go in at the end (write), as the pay hint caves'. RPG on: they are stat old men."""
import random
from . import quotes
from .economy import RESERVE

OLD = (0x13, 0x14, 0x15, 0x16, 0x17, 0x18, 0x1A, 0x1C, 0x1D, 0x1E, 0x1F, 0x20, 0x21)
K = 10                                  # (the new quotes: bank 1's room - 72 bytes each)
_kept = {}


def reserve(rom: bytearray, seed) -> None:
    nums = [quotes.add(rom, RESERVE) for _ in range(K)]
    _kept["at"] = list(quotes._extra[id(rom)][-K:])
    deal = nums + [random.Random(f"z1rpg-oldhints-{seed}-{i}").choice(nums) for i in range(len(OLD) - K)]
    random.Random(f"z1rpg-oldhints-{seed}").shuffle(deal)
    for old, new in zip(OLD, deal):
        quotes.ALIAS[old] = new


def active() -> bool:
    return bool(_kept.get("at"))


def write(rom: bytearray, said: list) -> None:
    from . import rom as R
    from .trade import words, wrap
    for at, text in zip(_kept["at"], said):
        rows = wrap(text)
        data = words(rows)
        assert len(rows) <= 3 and len(data) <= len(words(RESERVE)), text
        o = R.off(1, at)
        rom[o:o + len(data)] = data


def clear() -> None:
    _kept.clear()
