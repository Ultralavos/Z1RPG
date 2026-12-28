"""(0.261, owner 2026-12-28) The door repair's words: one of LINES each seed (the game's own among them).

The game's quote $05 ("PAY ME FOR THE DOOR REPAIR CHARGE.") is the door repair's alone; the seed's line is added as
a new quote (z1rpg.quotes) and $05 reads it (quotes.ALIAS). Both RPG on and off."""
import random

from . import quotes

DOOR_QUOTE = 0x05
LINES = (                               # (each line's rows, 24 letters at most)
    ("PAY ME FOR THE DOOR", "REPAIR CHARGE."),
    ("YOU BREAK IT,", "YOU BUY IT."),
    ("THAT DOOR WAS AN", "ANTIQUE!"),
    ("WHO DO YOU THINK PAYS", "FOR THESE DOORS?"),
    ("BOMBS AREN'T KEYS!", "PAY UP."),
    ("KNOCKING IS FREE.", "BLASTING ISN'T."),
    ("MY INSURANCE WON'T", "COVER THIS."),
    ("THAT'S THE THIRD DOOR", "THIS WEEK!"),
    ("HERE'S YOUR BILL", "FOR THE DOOR."),
    ("IT'S A SECRET TO", "EVERYBODY... EXCEPT", "MY WALLET."),
    ("EVER HEARD OF A", "DOORBELL?"),
    ("NEXT TIME,", "TRY KNOCKING."),
)


def pick(seed) -> tuple:
    return random.Random(f"z1rpg-doorquote-{seed}").choice(LINES)


def apply(rom: bytearray, seed) -> tuple:
    """Before quotes.finish: the seed's line as a new quote, read for $05."""
    rows = pick(seed)
    assert len(rows) <= 3 and all(len(r) <= 24 for r in rows), rows
    from . import space
    from .trade import words
    region = next(r for r in ("bank1q", "bank1d") if space.left(rom, r) >= len(words(list(rows))))
    quotes.ALIAS[DOOR_QUOTE] = quotes.add(rom, list(rows), region)
    return rows
