"""Level 9's old men (owner 2026-12-16): the guardian (type $4B, "ONES WHO DOES NOT HAVE TRIFORCE CAN'T GO IN.")
says "USUALLY I'M NOT HERE. MOST WAIT UNTIL THEY HAVE 8 TRIFORCES." (NINE_PIECES); the other three get words worked
out from the finished game:

  type $4C ("PATRA HAS THE MAP.")            the quarter of Level 9 Ganon is in
  type $4D ("GO TO THE NEXT ROOM.")           the quarter of Level 9 Zelda is in
  type $4E ("EYES OF SKULL HAS A SECRET.")    the arrows (ARROW_WORDS)

Quarters of the level (owner 2026-12-16): as its map shows it, centred on the HUD and in the submenu (the level's
map_start shift, 16 columns): west the columns under "LEVE", east under "L-9" and the blank; north rows 1-4; Ganon's and
Zelda's rooms wherever the dungeon and boss shuffles put them. Quarters of Hyrule: the overworld's columns 1-8 / 9-16, rows A-D / E-H.

Level 9's people's words are a table by type (bank 1 $8A80: quote x 2 for $4B-$4E); three quotes are kept while the
game is built (reserve) and filled at the end (write).
"""
from . import rom as R, quotes

TABLE = bytes.fromhex("44464 84aa978a080".replace(" ", ""))   # (the table, then the routine's start)
RESERVE = ["X" * 24] * 3
GUARDIAN, GANON_MAN, ZELDA_MAN, ARROW_MAN = 0x4B, 0x4C, 0x4D, 0x4E
NINE_PIECES = 8                         # the triforces Level 9 wants (a flag may set it later)
ORIGINAL = {GUARDIAN: "ONES WHO DOES NOT HAVE TRIFORCE CAN'T GO IN.", GANON_MAN: "PATRA HAS THE MAP.", ZELDA_MAN: "GO TO THE NEXT ROOM.",
            ARROW_MAN: "EYES OF SKULL HAS A SECRET."}
ARROWS = (0x08, 0x09)
SWORD_CAVES = (0x10, 0x12, 0x13, 0x18)  # (the wood, white and magical sword caves, the letter cave)
_kept = {}


def reserve(rom: bytearray) -> None:
    """Three quotes kept (before z1rpg.quotes.finish); the table points the three old men at them."""
    _kept.clear()
    c = R.find(rom, 1, TABLE, "l9hints: Level 9's people's words")
    for k, t in enumerate((GUARDIAN, GANON_MAN, ZELDA_MAN, ARROW_MAN)):
        n = quotes.add(rom, RESERVE)
        assert 2 * n < 0x100
        _kept[t] = quotes._extra[id(rom)][-1]
        rom[R.off(1, c + t - GUARDIAN)] = 2 * n


def _quarter(row, col, mid_row, mid_col) -> str:
    """NORTHWEST ... SOUTHEAST of a middle point (on a line: north, west)."""
    return ("NORTH" if row <= mid_row else "SOUTH") + ("WEST" if col <= mid_col else "EAST")


def entrance(out, n, plan=None) -> int:
    """The level's own way in (not an extra entrance: rando.STARTS', moved as the overworld shuffle moved them)."""
    from . import rando
    dests = {s: out[R.off(6, rando.LEVEL_BLOCK_DEST + s)] >> 2 for s in range(128)}
    where = plan["where"] if plan else {}
    extra = {where.get(s, s) for s in rando.STARTS}
    try:                                                # (a screen with the level's number but no way in: none)
        real = set(rando.Game(_SRC[0], bytes(out)).entrances) if _SRC else None
    except Exception:
        real = None
    ok = (lambda s: s in real) if real is not None else (lambda s: True)
    ways = sorted(s for s, v in dests.items() if v == n and ok(s) and s not in extra) or \
        sorted(s for s, v in dests.items() if v == n and ok(s))
    return ways[0] if ways else None


_SRC = []                               # (the clean ROM, for the overworld's ways in: write and cavequote set it)


def arrow_words(out, items: dict, dests: dict, plan=None) -> str:
    """The arrow old man's words (owner 2026-12-16)."""
    from . import trade
    spots = [sp for sp, it in items.items() if it in ARROWS]
    l9 = [sp for sp in spots if sp[0] in ("room", "cellar") and sp[1] == 9]
    if len(spots) >= 2:
        if all(sp[0] == "shop" for sp in spots):
            return "I HOPE YOU BOUGHT SILVERS!"
        if all(sp[0] == "trade" for sp in spots):
            return "DID YOU TRADE FOR THE SILVERS?"
        if len(l9) == len(spots):
            return "WOW! GANON STASHED ALL THE ARROWS HERE!"
        if all(sp[0] == "cave" and sp[1] in SWORD_CAVES for sp in spots):
            return "YOU HAVE NO EXCUSE FOR NOT HAVING SILVERS!!"
    if l9:
        return "DID YOU FIND THE ARROWS HERE?"
    # (no arrows in Level 9) the arrows in the highest level, else in a trade cave, else any with a screen
    levels = sorted((sp for sp in spots if sp[0] in ("room", "cellar")), key=lambda sp: -sp[1])
    screen = None
    if levels:
        screen = entrance(out, levels[0][1], plan)
    if screen is None:
        tr = [sp for sp in spots if sp[0] == "trade"]
        if tr:
            screen = trade.where(trade.TRADES[tr[0][1]][0])
    if screen is None:
        for sp in spots:
            if sp[0] in ("cave", "shop"):
                hit = sorted(s for s, d in dests.items() if d == sp[1])
                if hit:
                    screen = hit[0]
                    break
    if screen is None:
        return ORIGINAL[ARROW_MAN]
    row, col = divmod(screen, 16)
    return f"THERE IS AN ENTRANCE IN THE {_quarter(row, col, 3.5, 7.5)} OF HYRULE WITH ARROWS INSIDE."


def texts(src, out, plan) -> dict:
    """{type: words} for the three old men (the game's own words for any that can't be worked out)."""
    from . import rando
    said = dict(ORIGINAL)
    # (owner 2026-12-16) the guardian (the owner's words, "TO COME HERE" left out: three rows of 24)
    said[GUARDIAN] = (f"USUALLY I'M NOT HERE. MOST WAIT UNTIL THEY HAVE {NINE_PIECES} "
                      f"TRIFORCE{'' if NINE_PIECES == 1 else 'S'}.")
    try:
        game = rando.Game(src, out)
    except Exception:                                   # (a level layout given by hand: the tests')
        return said
    lv9 = game.world.levels[8]
    shift = lv9.map_start                               # (the HUD's and the submenu's map: the level centred)
    for who, enemy, words in ((GANON_MAN, "THE_BEAST", "GANON WAITS IN THE {} OF THIS LEVEL."),
                              (ZELDA_MAN, "THE_KIDNAPPED", "ZELDA IS HELD IN THE {} OF THIS LEVEL.")):
        room = next((r.room_num for r in lv9.rooms if getattr(r.enemy, "name", "") == enemy), None)
        if room is not None:
            said[who] = words.format(_quarter(room >> 4, (room + shift) & 15, 3.5, 7.5))
    items, dests = (dict(plan["items"]), dict(plan["ldests"])) if plan else (dict(game.items), dict(game.dests))
    said[ARROW_MAN] = arrow_words(out, items, dests, plan)
    return said


def write(rom: bytearray, src, plan) -> dict:
    from .trade import words, wrap
    _SRC[:] = [src]
    said = texts(src, bytes(rom), plan) if _kept else {}
    for t, at in _kept.items():
        rows = wrap(said[t])
        assert len(rows) <= 3, said[t]
        data = words(rows)
        assert len(data) <= len(words(RESERVE))
        o = R.off(1, at)
        rom[o:o + len(data)] = data
    return said
