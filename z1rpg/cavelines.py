"""(0.262, owner 2026-12-28: the owner's lines) The overworld caves' everyday words: each seed, one line from each
list below (each list its own roll), its words where the game's quotes' were (apply).
Both RPG on and off (a line marked rpg: RPG on only).

  $05 the door repair             ({door}: the seed's charge)
  $10 the take-any caves
  $11 the secrets                 (poverty / rich: a seed whose three secret amounts all roll that low / high says that
                                   line)
  $02 the any roads
  $04 the money making game
  $09 the pay hint caves ("PAY ME AND I'LL TALK.")
"""
import random

from . import quotes

# quote: [(line, when)] - "/" a line break of my own (else wrapped at 24); when: None always; "rpg" RPG on only; "poverty" / "rich" the secrets' amounts
LINES = {
    0x05: [("PAY THE TROLL TOLL", None),
           ("{door} RUPEES LITTLE MAN", None),
           ("ACTS LIKE THESE WILL NOT HELP YOU ATTAIN AVATARHOOD", None),
           ("YOUR DONATION IS MUCH APPRECIATED", None),
           ("...AND IT'S GONE", None)],
    0x10: [("POTION, MP, OR HP? CHOOSE WISELY!", "rpg"),
           ("WHAT WERE YOU EXPECTING? AN EXTRA CANDLE?", None),
           ("DON'T JUST STAND THERE/LIKE CHIDI!/CHOOSE ONE ALREADY!", None),
           ("THE POTION IS A LIE!", None)],
    0x11: [("I NO WANT TROUBLE!/TAKE IT AND LEAVE!", None),
           ("THIS IS FROM DONGO!", None),
           ("I'LL PAY THE REST BACK TUESDAY, I SWEAR!", None),
           ("SORRY, IT'S A/POVERTY SEED.", "poverty"),
           ("I BET YOU WISH YOU HAD A BIGGER WALLET!", "rich")],
    0x02: [("WELCOME TO THE WARP ZONE", None),
           ("YOUR DESTINY AWAITS", None),
           ("IT'S LIKE A PRIMITIVE FORM OF FAST TRAVEL", None),
           ("MOST PEOPLE CHECK THE LEFT ONE FIRST!", None)],
    0x04: [("YOU KNOW YOU WANT TO. DON'T RESIST!!", None),
           ("I'M TIRED OF ALL THE SCUM SAVING ABUSE!", None),
           ("GIVE ME HALF, SOMETHING SOMETHING, CALL IT A DAY", None)],
    0x09: [("HINTS FOR SALE!", None),
           ("THESE WILL BE TRUE, BUT WILL THEY BE HELPFUL?", None),
           ("PAY ME AND I'LL TELL YOU SOMETHING POSSIBLY USEFUL", None)],
}
HOLES = []                                      # (what the old quotes' places have left: [start, end))
POVERTY = {0x23: 5, 0x21: 25, 0x22: 60}         # (small, medium, large: each below)
RICH = {0x23: 15, 0x21: 40, 0x22: 130}          # (each above)


def facts(seed, rpg: bool) -> dict:
    """What the conditional lines read: the door charge and the secrets' amounts (RPG off: the game's own)."""
    from . import economy
    if not rpg:
        return {"door": economy.DOOR_WAS, "secrets": {0x23: 10, 0x21: 30, 0x22: 100}}
    e = economy.roll(seed)
    return {"door": e["door"], "secrets": e["secrets"]}


def choices(seed, rpg: bool) -> dict:
    """{quote: the line} for this seed."""
    f = facts(seed, rpg)
    sec = f["secrets"]
    ok = {None: True, "rpg": rpg,
          "poverty": all(sec[d] < v for d, v in POVERTY.items()),
          "rich": all(sec[d] > v for d, v in RICH.items())}
    out = {}
    for q, lines in LINES.items():
        pool = [t for t, when in lines if when in ("poverty", "rich") and ok[when]] or \
            [t for t, when in lines if when not in ("poverty", "rich") and ok[when]]   # (a poverty / rich seed: its line)
        out[q] = random.Random(f"z1rpg-cavelines-{q}-{seed}").choice(pool).format(door=f["door"])
    return out


def _span(rom, q) -> tuple:
    """A game quote's words in bank 1: (address, length) - its last letter has bits 6 and 7 set."""
    from . import rom as R
    t = R.off(1, quotes.QUOTES + 2 * q)
    at = rom[t] | rom[t + 1] << 8
    o = R.off(1, at)
    n = next(k for k in range(100) if rom[o + k] & 0xC0 == 0xC0) + 1
    return at, n


def apply(rom: bytearray, seed, rpg: bool) -> dict:
    """Before quotes.finish: each chosen line's words written where the game's quotes' own were (their places merged
    where they touch; the rest of bank 1's free runs after) and the game's pointer for it set there - no new quote
    numbers (bank 1 is all but full)."""
    from . import rom as R, space
    from .trade import wrap, words
    said = choices(seed, rpg)
    data = {}
    for q, text in said.items():
        rows = text.split("/") if "/" in text else wrap(text)     # ("/": the owner's own line breaks)
        assert len(rows) <= 3 and all(len(r) <= 24 for r in rows), text
        data[q] = words(rows)
    from .goriyaquote import GORIYA_QUOTE
    freed = [GORIYA_QUOTE] + ([0x00, 0x06] if rpg else [])     # (RPG on: the wood sword and letter caves' own
    spans = sorted(_span(rom, q) for q in list(said) + freed)  #  words are never said - z1rpg.cavequote's instead)    # (0.266: the Goriya's old words' place
                                                                           #  too - z1rpg.goriyaquote takes from HOLES)
    free = []                                   # [start, end) - the old words' places, touching ones merged
    for at, n in spans:
        if free and free[-1][1] == at:
            free[-1][1] = at + n
        else:
            free.append([at, at + n])
    for q in sorted(data, key=lambda q: -len(data[q])):
        d = data[q]
        hole = next((h for h in free if h[1] - h[0] >= len(d)), None)
        if hole is not None:
            at = hole[0]
            hole[0] += len(d)
        else:                                   # ("bank1q" keeps room for z1rpg.quotes' table)
            from .goriyaquote import table_room
            region = next(r for r in ("bank1d", "bank1q") if space.left(rom, r) >= len(d) + table_room(rom, r))
            at = space.alloc(rom, region, d)
        o = R.off(1, at)
        rom[o:o + len(d)] = d
        t = R.off(1, quotes.QUOTES + 2 * q)
        rom[t:t + 2] = bytes([at & 0xFF, at >> 8])
    HOLES[:] = [h for h in free if h[1] > h[0]]
    return said
