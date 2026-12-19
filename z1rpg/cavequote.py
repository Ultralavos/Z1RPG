"""The wood sword cave's and the letter cave's words (owner 2026-12-16): picked when the seed is made, by the item
each cave holds.

Two quotes are kept while the game is built (reserve: before bank 8's TCAVE is built, which gives the caves'
people - $6A the wood sword cave's, $72 the letter cave's - these quote numbers) and filled at the end (write,
from the build's items: the shuffle's plan, else the game's own).
"""
from . import rom as R, quotes

CAVES = {0x10: 0x6A, 0x18: 0x72}        # dest: its person ($6A + dest - $10)
ORIGINAL = {0x10: "IT'S DANGEROUS TO GO ALONE! TAKE THIS.", 0x18: "SHOW THIS TO THE OLD WOMAN."}
RESERVE = ["X" * 24] * 3                # (the most one quote holds)
# (owner 2026-12-16) the words by item code
WORDS = {
    0x01: "THIS SHOULD MAKE IT A LITTLE LESS DANGEROUS.", 0x02: "THIS SHOULD MAKE IT A LITTLE LESS DANGEROUS.",
    0x03: "THIS SHOULD MAKE IT A LITTLE LESS DANGEROUS.",
    0x1D: "THIS STUNS AND PICKS UP ENEMY DROPS.", 0x1E: "THIS STUNS AND PICKS UP ENEMY DROPS.",
    0x06: "USES MP BUT BURNS BUSHES AND THE UNDEAD.", 0x07: "USES MP BUT BURNS BUSHES AND THE UNDEAD.",
    0x08: "THE BOW IS USELESS WITHOUT THESE.", 0x09: "THE BOW IS USELESS WITHOUT THESE.",
    0x0A: "GOHMA DON'T STAND A CHANCE NOW!",
    0x05: "FAST TRAVEL AND DIGDOGGER'S FOIL!",
    0x0C: "YAY! YOU CAN CHECK TWO MORE SCREENS!",
    0x14: "EXTRA STRENGTH AND CAN PUSH ROCKS!",
    0x1C: "EXTRA DEFENSE AND BLOCKS WIZZY SHOTS!",
    0x10: "THIS WAND CAN FREEZE WATER WITH THE BOOK.",
    0x24: "THIS FIRE THE BOOK GIVES THIS WAND WON'T HURT YOU.",
    0x0D: "NO MORE LADDER BLOCKS FOR YOU!",
    0x0B: "KEYS WON'T BE AN ISSUE ANY MORE!",
    0x12: "YOU'LL EITHER LOVE OR HATE SEEING THIS HERE!", 0x13: "YOU'LL EITHER LOVE OR HATE SEEING THIS HERE!",
    0x15: "HERE IS YOUR MEDICINAL PRESCRIPTION.",
    0x04: "IT'S ACTUALLY GORIYA MEAT... GROSS!",
    0x2B: "EXTRA BOMBS AND THEY DEAL MORE DAMAGE!",
    0x1A: "I BET YOU'D LIKE MORE HP!",
    0x11: "MORE INT AND MP, AND STRONGER ROD SHOTS!",      # (not the owner's words: the book was not on the list)
}
# the quest items (z1rpg.quest's numbers): "FOR <cost> MP THIS WILL <what>" (z1rpg.abilities)
QUEST_DOES = {2: "FREEZE EVERY MONSTER IN THE ROOM.", 3: "DOUBLE YOUR DEF FOR THE ROOM.", 4: "HEAL 50 HP.",
              5: "HALVE EVERY MONSTER'S HEALTH IN THE ROOM.", 6: "SHOW THE ROOM'S SECRET WALLS."}
_kept = {}


def reserve(rom: bytearray) -> None:
    """The two caves' quotes kept (before bank 8 and z1rpg.quotes.finish)."""
    _kept.clear()
    for d in CAVES:
        n = quotes.add(rom, RESERVE)
        assert 2 * n < 0x100
        _kept[d] = (n, quotes._extra[id(rom)][-1])


def tcave(a) -> None:
    """In TCAVE (bank 8, an overworld cave's start; past the trades): the two caves' people's quote numbers."""
    for d, person in CAVES.items():
        if d not in _kept:
            continue
        a.abs(0xAD, 0x0350).b(0xC9, person).br(0xD0, f"cq_n{d}").b(0xA9, 2 * _kept[d][0]).abs(0x8D, 0x0415)
        a.abs(0x4C, "tc_x")
        a.label(f"cq_n{d}")


def _item(src, out, plan, d):
    from . import rando, trade
    if plan is not None and ("cave", d) in plan["items"]:
        return plan["items"][("cave", d)]
    c = out[R.off(6, rando.WARES + 3 * (d - 0x10) + 1)] & 0x3F      # (the cave's ware: no parse of the levels)
    if rando.MAPS <= c < rando.MAPS + 9:
        return ("map", c - rando.MAPS + 1)
    if rando.COMPASSES <= c < rando.COMPASSES + 9:
        return ("compass", c - rando.COMPASSES + 1)
    if c == trade.QREWARD:
        hit = [n for s, n in trade.SCREEN_QUEST if out[R.off(6, rando.LEVEL_BLOCK_DEST + s)] >> 2 == d]
        return (trade.QREWARD, hit[0]) if hit else None
    return c


def text(src, out, plan, d) -> str:
    """The cave's words for what it holds (the game's own words for anything else)."""
    from . import rando, counter
    from .abilities import COSTS
    from .spoiler import SCREEN_ROWS
    it = _item(src, out, plan, d)
    from . import bonus
    if bonus.CUR and it == bonus.HEART:
        return bonus.WORDS[0][0]
    if isinstance(it, tuple):
        kind, n = it
        if kind == "map":
            from .l9hints import entrance, _SRC
            _SRC[:] = [src]
            way = entrance(out, n, plan)
            if way is not None:
                row, col = divmod(way, 16)
                from .dshuffle import label
                return f"LEVEL {label(n)} IS AT {SCREEN_ROWS[row]}{col + 1}."
        elif kind == "compass":
            k = len(counter.ROOMS.get(n, ()))             # (the item counter's total: major items, no hearts)
            from .dshuffle import label
            return f"LEVEL {label(n)} HAS {k} ITEM{'' if k == 1 else 'S'}."
        elif n in QUEST_DOES:
            return f"FOR {COSTS[n]} MP THIS WILL {QUEST_DOES[n]}"
    elif it in WORDS:
        return WORDS[it]
    return ORIGINAL[d]


def write(rom: bytearray, src, plan) -> dict:
    """The two caves' words into their kept quotes. Returns {dest: words} (for the spoiler)."""
    from .trade import words, wrap
    said = {}
    for d, (_n, at) in _kept.items():
        t = text(src, bytes(rom), plan, d)
        rows = wrap(t)
        assert len(rows) <= 3, t
        data = words(rows)
        assert len(data) <= len(words(RESERVE))
        o = R.off(1, at)
        rom[o:o + len(data)] = data
        said[d] = t
    return said
