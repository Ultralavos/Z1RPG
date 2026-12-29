"""(0.263, owner 2026-12-28) The hungry Goriya's words name where the bait is (the game's quote $12, "GRUMBLE,
GRUMBLE...", read through quotes.ALIAS from a quote kept while the game is built and filled at the end):

  a shop sells it                     "BUY ME A NICE CUT OF MEAT"
  in his own level                    "I KNOW I SMELL MEAT AROUND HERE SOMEWHERE"
  in another level                    "BRING ME SOME SUCCULENT MEAT FROM LEVEL N"
  a trade's prize                     "I'M SURE SOMEONE WOULD TRADE SOME MEAT AWAY"
  the white / magical sword cave      "I KNOW I AIN'T EATING TIL YOU FIND N TRIFORCES" (RPG on: the cave's pieces)
  the wood sword or letter cave, the Armos   "I'M OK WITH TAKING CHARITY MEAT" (owner 2026-12-28: the Armos too)
  the coast                           "I PREFER SALTED, SUN-DRIED MEAT"
  anywhere else (the sword caves with RPG off): the game's own words.
A shop first (the second quest's shop C sells it again and again). "His own level" only when every hungry Goriya is
in that level (two in different levels: the other words, true for both); a full room shuffle never says it."""
from . import rom as R, quotes

GORIYA_QUOTE, BAIT = 0x12, 0x04
SHOPS = (0x1D, 0x1E, 0x1F, 0x20)
ORIGINAL = "GRUMBLE,GRUMBLE..."
_kept = {}
CANDIDATES = ("BUY ME A NICE CUT OF MEAT", "I KNOW I SMELL MEAT AROUND HERE SOMEWHERE",
              "BRING ME SOME SUCCULENT MEAT FROM LEVEL 9", "I'M SURE SOMEONE WOULD TRADE SOME MEAT AWAY",
              "I KNOW I AIN'T EATING TIL YOU FIND 8 TRIFORCES", "I'M OK WITH TAKING CHARITY MEAT", "I PREFER SALTED, SUN-DRIED MEAT",
              "GRUMBLE,GRUMBLE...")


def table_room(rom, region: str) -> int:
    """What "bank1q" must keep for z1rpg.quotes' table (every quote so far and one more), and a little."""
    if region != "bank1q":
        return 0
    from . import bonus                         # (0.266: and the bonus people's routine, after the table)
    return 2 * (quotes.COUNT + len(quotes._extra.get(id(rom), [])) + 1) + 8 + (96 if bonus.CUR else 0)


def reserve(rom: bytearray) -> None:
    """Before quotes.finish: the kept quote (the most a quote holds), read for $12."""
    from . import space
    from .cavelines import HOLES
    from .trade import words, wrap
    _kept.clear()
    rows = max((wrap(t) for t in CANDIDATES), key=lambda r: len(words(r)))     # (room for the longest)
    need = len(words(rows))
    data = words(rows)
    hole = next((h for h in sorted(HOLES, key=lambda h: h[1] - h[0]) if h[1] - h[0] >= need), None)
    if hole is not None:                        # (0.266: the old quotes' places z1rpg.cavelines left - no new quote)
        at = hole[0]
        hole[0] += need
        o = R.off(1, at)
        rom[o:o + need] = data
    else:
        region = next(r for r in ("bank1d", "bank1q") if space.left(rom, r) >= need + table_room(rom, r))
        at = space.alloc(rom, region, data)
    t = R.off(1, quotes.QUOTES + 2 * GORIYA_QUOTE)
    rom[t:t + 2] = bytes([at & 0xFF, at >> 8])
    _kept["at"], _kept["n"] = at, need


def goriya_levels(src, dp) -> set:
    """The hungry Goriyas' levels (None: not to be trusted - a full room shuffle)."""
    from . import dshuffle
    if dp is not None:
        if dp["options"].get("dungeons") == "full":
            return None
        ppl = dp.get("people") or {}
        if ppl.get("goriya"):
            return {n for n, _c in ppl["goriya"]}
    from zora.model.enums import Enemy
    w = dshuffle._z().parse(src)
    q2 = dp is not None and dshuffle.is_2q(dp["options"])
    return {L.level_num for L in (w.levels_2q if q2 else w.levels) for r in L.rooms
            if r.room_num in L.room_nums and r.enemy == Enemy.HUNGRY_GORIYA}


def where(out, plan) -> tuple:
    """Where the bait is: ("shop",) / ("level", n) / ("trade",) / ("cave", dest) / None."""
    from . import rando
    for d in SHOPS:
        for slot in range(3):
            if out[R.off(6, rando.WARES + 3 * (d - 0x10) + slot)] & 0x3F == BAIT:
                return ("shop",)
    if plan is None:
        return None
    for sp, it in plan["items"].items():
        if it != BAIT:
            continue
        if sp[0] in ("room", "cellar"):
            return ("level", sp[1])
        if sp[0] == "trade":
            return ("trade",)
        if sp[0] == "cave":
            return ("cave", sp[1])
        if sp[0] == "shop":
            return ("shop",)
        if sp[0] in ("armos", "coast"):
            return (sp[0],)
    return None


def text(src, out, plan, dp, pieces, rpg: bool) -> str:
    from .dshuffle import label
    w = where(out, plan)
    if w is None:
        return ORIGINAL
    if w[0] == "shop":
        return "BUY ME A NICE CUT OF MEAT"
    if w[0] == "trade":
        return "I'M SURE SOMEONE WOULD TRADE SOME MEAT AWAY"
    if w[0] == "level":
        gl = goriya_levels(src, dp)
        if gl and gl == {w[1]}:
            return "I KNOW I SMELL MEAT AROUND HERE SOMEWHERE"
        return f"BRING ME SOME SUCCULENT MEAT FROM LEVEL {label(w[1])}"
    if w[0] == "coast":
        return "I PREFER SALTED, SUN-DRIED MEAT"
    if w[0] == "armos":
        return "I'M OK WITH TAKING CHARITY MEAT"
    d = w[1]
    if d in (0x10, 0x18):
        return "I'M OK WITH TAKING CHARITY MEAT"
    if d in (0x12, 0x13) and rpg:
        n = pieces[0] if d == 0x12 else pieces[1]
        return f"I KNOW I AIN'T EATING TIL YOU FIND {n} TRIFORCES"
    return ORIGINAL


def write(rom: bytearray, src, plan, dp, pieces, rpg: bool) -> str:
    from .trade import words, wrap
    if "at" not in _kept:
        return ""
    t = text(src, bytes(rom), plan, dp, pieces, rpg)
    rows = wrap(t)
    assert len(rows) <= 3 and all(len(r) <= 24 for r in rows), t
    data = words(rows)
    assert len(data) <= _kept["n"], t
    o = R.off(1, _kept["at"])
    rom[o:o + len(data)] = data
    return t
