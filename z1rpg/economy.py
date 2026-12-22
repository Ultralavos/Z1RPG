"""The seed's prices and the pay hint caves' hints (owner 2026-12-15), all rolled when the seed is made.

Prices (the cave table, bank 6 $8600: three wares then three prices per cave dest $10-$23 - every screen with that
dest shares them):
  secrets     small (dest $23) 1-20, medium ($21) 21-49, large ($22) 50-150 rupees
  door repair 15-25 (bank 1 $8890: ADC #20, the charge added to the rupees to take)
  shops       every price in the potion shop and shops A-D (dests $1A, $1D-$20) +-20%, at least 1, at most 255 -
              after z1rpg.rando's prices for what it put there
  bomb man    the levels' bomb upgrade man: 75-125 rupees (bank 1 $8B72: LDA #100) for 2-6 more bombs ($8B8B: ADC #4);
              his price shown (bank 6 $A2A2-$A2A4: hundreds - a space when 0 - tens, ones)
  hint caves  each of the two pay hint caves' three prices (dests $1B, $1C) 1-60, each its own

The hints (six, all different; the pay hint caves' quotes by price: bank 1 $893B, three for $1B then three for
$1C): a kind at random (of those with something true to say), then one of its true statements at random -
  look        "LOOK FOR A <item> IN LEVEL <n>."     a weapon (a stick or sword), candle, ring, arrow, bow, raft,
                                                    recorder, power bracelet, ladder or magic key on level n's floor
  not here    "YOU WON'T FIND A <item> IN LEVEL <n>."   an arrow, weapon, recorder, ladder or bow: none in level n
  no need     "YOU DON'T NEED TO TRADE AWAY THE <quest item>."  the trade that wants it gives nothing Link needs to
                                                    reach Zelda (z1rpg.rando's logic, its reward left out)
  trade       "A GOOD TRADE CAN GET YOU A <item>."  (the look items) a trade's reward
  no trade    "YOU WON'T GET A <item> BY TRADING."  (the not here items) no trade's reward
  horseshoe   "DID YOU FIND THE LUCK HORSESHOE IN LEVEL <n>?"  (0.140, owner 2026-12-17) the hidden horseshoe room's
                                                    level (z1rpg.horseshoe); its price always HORSESHOE_PRICE
  chain       "THE <x> WILL LEAD TO <y>."  (owner 2026-12-21) y, needed to beat the seed, can't be had without x (any two in order on a chain: x's
                                                    spot emptied, y's no longer reached); x an item or a quest item
  levels      "LEVEL <n> IS <area>."   (owner 2026-12-21) the Gambitomizer's areas and words (gambit.secret's REGION,
                                                    HEAD): each level's area
With no extra dungeon entrances (owner 2026-12-21), the dead-end tree old man (B13, dest $15: quote $03) says a seventh
hint of the pool, free.
Their words are known only once the build's items are (the shuffles): six quotes are kept (RESERVE, the most a
quote can hold) while the game is built, and filled at the end (write).
"""
import random

from . import rom as R, quotes

WARES = 0x8600
SECRETS = {0x23: (1, 20), 0x21: (21, 49), 0x22: (50, 150)}
DOOR_AT, DOOR_WAS, DOOR = 0x8890, 20, (15, 25)
SHOPS, SHOP_SPREAD = (0x1A, 0x1D, 0x1E, 0x1F, 0x20), 0.20
BOMB_COST_AT, BOMB_COUNT_AT, BOMB_SHOW_AT = 0x8B72, 0x8B8B, 0xA2A2
BOMB_COST, BOMB_COUNT, SPACE = (75, 125), (2, 6), 0x24
HINT_CAVES, HINT_PRICE = (0x1B, 0x1C), (1, 60)
PAY_TABLE, PAY_WAS = 0x893B, bytes.fromhex("14141614181a")
N_HINTS = 6
LOST_HILLS_QUOTE = 0x03                 # (B13's old man (dest $15, bank 1 $85A2's $06): "SECRET IS IN THE TREE AT THE DEAD-END.")
HORSESHOE_HINT = "DID YOU FIND THE LUCK HORSESHOE IN LEVEL {}?"
HORSESHOE_CHANCE = 0.25                 # (owner 2026-12-17: the seeds whose hints may say it)
HORSESHOE_PRICE = 75                    # (0.140, owner 2026-12-17: that hint's price, whatever was rolled)

# the hints' items: (codes - z1rpg.rando's, every sword item "a sword" 1), words)
ITEMS = {"weapon": ({0x01, 0x02, 0x03}, "A WEAPON"), "candle": ({0x06, 0x07}, "A CANDLE"),
         "ring": ({0x12, 0x13}, "A RING"), "arrow": ({0x08, 0x09}, "AN ARROW"), "bow": ({0x0A}, "A BOW"),
         "raft": ({0x0C}, "A RAFT"), "recorder": ({0x05}, "A RECORDER"),
         "bracelet": ({0x14}, "A POWER BRACELET"), "ladder": ({0x0D}, "A LADDER"),
         "key": ({0x0B}, "A MAGIC KEY")}
LOOK = tuple(ITEMS)
OPTIONAL = (("POWER BRACELET", {0x14}), ("RECORDER", {0x05}), ("LADDER", {0x0D}), ("RAFT", {0x0C}),
            ("CANDLE", {0x06, 0x07}), ("BAIT", {0x04}))       # (0.233: the items a hint may call optional)
NOT_HERE = ("arrow", "weapon", "recorder", "ladder", "bow")
LEVELS = range(1, 10)


def roll(seed) -> dict:
    """The seed's prices (its own random stream: the other rolls stay as they were)."""
    rng = random.Random(f"z1rpg-economy-{seed}")
    out = {"secrets": {d: rng.randint(*r) for d, r in sorted(SECRETS.items())},
           "door": rng.randint(*DOOR),
           "shop": [rng.uniform(1 - SHOP_SPREAD, 1 + SHOP_SPREAD) for _ in range(3 * len(SHOPS))],
           "bomb_cost": rng.randint(*BOMB_COST), "bomb_count": rng.randint(*BOMB_COUNT),
           "hint_prices": [rng.randint(*HINT_PRICE) for _ in range(3 * len(HINT_CAVES))]}
    return out


def _price_at(d: int, slot: int) -> int:
    return R.off(6, WARES + 0x3C + 3 * (d - 0x10) + slot)


def apply(rom: bytearray, seed) -> dict:
    """The prices into the built game (after z1rpg.rando's). Returns what was set (for the spoiler)."""
    e = roll(seed)
    shown = {"shops": {}}
    for d, amount in e["secrets"].items():
        o = _price_at(d, 1)
        assert rom[o] in (10, 30, 100), f"economy: secret {d:#x}"
        rom[o] = amount
    o = R.off(1, DOOR_AT)
    assert rom[o] == DOOR_WAS and rom[o - 1] == 0x69, "economy: the door repair's charge"
    rom[o] = e["door"]
    k = 0
    for d in SHOPS:
        row = []
        for slot in range(3):
            o = _price_at(d, slot)
            if rom[o]:
                rom[o] = max(1, min(255, round(rom[o] * e["shop"][k])))
            row.append(rom[o])
            k += 1
        shown["shops"][d] = row
    o = R.off(1, BOMB_COST_AT)
    assert rom[o - 1:o + 1] == bytes([0xA9, 100]), "economy: the bomb upgrade's price"
    rom[o] = e["bomb_cost"]
    o = R.off(1, BOMB_COUNT_AT)
    assert rom[o - 1:o + 1] == bytes([0x69, 4]), "economy: the bomb upgrade's bombs"
    rom[o] = e["bomb_count"]
    o = R.off(6, BOMB_SHOW_AT)
    assert rom[o:o + 3] == bytes([1, 0, 0]), "economy: the bomb upgrade's price shown"
    c = e["bomb_cost"]
    rom[o:o + 3] = bytes([c // 100 or SPACE, c // 10 % 10, c % 10])
    for i, d in enumerate(HINT_CAVES):
        for slot in range(3):
            rom[_price_at(d, slot)] = e["hint_prices"][3 * i + slot]
    shown.update(e)
    return shown


def apply_vanilla(rom: bytearray, seed) -> dict:
    """(owner 2026-12-19) RPG off: the shops' prices spread (+-20%, its own roll) and the pay hint caves' prices
    Z1RPG's; secrets, the door repair and the bomb upgrade the game's own."""
    e = roll(seed)
    shown = {"shops": {}}
    k = 0
    for d in SHOPS:
        row = []
        for slot in range(3):
            o = _price_at(d, slot)
            if rom[o]:
                rom[o] = max(1, min(255, round(rom[o] * e["shop"][k])))
            row.append(rom[o])
            k += 1
        shown["shops"][d] = row
    for i, d in enumerate(HINT_CAVES):
        for slot in range(3):
            rom[_price_at(d, slot)] = e["hint_prices"][3 * i + slot]
    return shown


# ---- the hints ------------------------------------------------------------------------------------------------------
RESERVE = ["X" * 24] * 3                # (the most one quote holds: three full rows)
_kept = {}


def reserve(rom: bytearray) -> None:
    """Six quotes kept for the hints (before z1rpg.quotes.finish); the pay hint caves' table points at them."""
    o = R.off(1, PAY_TABLE)
    assert bytes(rom[o:o + 6]) == PAY_WAS, "economy: the pay hint caves' quotes"
    nums = [quotes.add(rom, RESERVE) for _ in range(N_HINTS)]
    assert all(2 * n < 0x100 for n in nums)
    rom[o:o + 6] = bytes(2 * n for n in nums)
    _kept["at"] = list(quotes._extra[id(rom)][-N_HINTS:])
    # (owner 2026-12-21) the dead-end tree old man (B13, the Lost Hills old man): with no extra dungeon entrances to name (z1rpg.trade's HINT), a
    # hint of the pool - his game quote ($03) reads a kept one
    from . import trade
    quotes.ALIAS.pop(LOST_HILLS_QUOTE, None)
    _kept.pop("tree", None)
    if not trade.HINT:
        n = quotes.add(rom, RESERVE)
        quotes.ALIAS[LOST_HILLS_QUOTE] = n
        _kept["tree"] = quotes._extra[id(rom)][-1]


def statements(game, items: dict, logic, ldests: dict, pieces) -> dict:
    """{kind: [words]}: everything true to say about these items."""
    from .trade import TRADES, ITEM_NAMES
    kind_of = {c: k for k, (codes, _) in ITEMS.items() for c in codes}
    in_level = {lv: set() for lv in LEVELS}
    traded = set()
    for sp, it in items.items():
        if isinstance(it, tuple) or it not in kind_of:
            continue
        if sp[0] in ("room", "cellar") and sp[1] in in_level:
            in_level[sp[1]].add(kind_of[it])
        elif sp[0] == "trade":
            traded.add(kind_of[it])
    out = {"look": [], "not here": [], "no need": [], "trade": [], "no trade": []}
    from .dshuffle import label                 # (the number the player sees: 2Q dungeons swap 2-3, 4-5, 7-8)
    for k in LOOK:
        for lv in LEVELS:
            if k in in_level[lv]:
                out["look"].append(f"LOOK FOR {ITEMS[k][1]} IN LEVEL {label(lv)}.")
    for k in NOT_HERE:
        for lv in LEVELS:
            if k not in in_level[lv]:
                out["not here"].append(f"YOU WON'T FIND {ITEMS[k][1]} IN LEVEL {label(lv)}.")
    for k in LOOK:
        if k in traded:
            out["trade"].append(f"A GOOD TRADE CAN GET YOU {ITEMS[k][1]}.")
    for k in (NOT_HERE if TRADES else ()):     # (RPG off: no trades - nothing to say of them)
        if k not in traded:
            out["no trade"].append(f"YOU WON'T GET {ITEMS[k][1]} BY TRADING.")
    # (owner 2026-12-21) where the levels are: the Gambitomizer's areas and words (gambit.secret's REGION, HEAD) -
    # "LEVEL 5 IS UP ON DEATH MOUNTAIN."
    out["levels"] = levels_said(game.out if hasattr(game, "out") else None)
    from . import horseshoe                     # (0.140, owner 2026-12-17: the hidden horseshoe's level)
    if horseshoe.CUR:
        out["horseshoe"] = [HORSESHOE_HINT.format(label(horseshoe.CUR["level"]))]
    out["chain"] = chains(items, logic, ldests, pieces, kind_of)
    logic.check(items, ldests, pieces)
    if logic.zelda:
        for k, t in enumerate(TRADES):
            sp = ("trade", k)
            if sp not in items:
                continue
            less = dict(items)
            less[sp] = 0x3F                     # (nothing)
            logic.check(less, ldests, pieces)
            if logic.zelda:
                out["no need"].append(f"YOU DON'T NEED TO TRADE AWAY THE {ITEM_NAMES[t[2]]}.")
        # (0.233, owner 2026-12-22) "THE RAFT IS OPTIONAL TODAY!": an item the seed has whose every copy can go and
        # Zelda is still rescued
        out["optional"] = []
        for name, codes in OPTIONAL:
            if not any(it in codes for it in items.values()):
                continue
            less = {sp: (0x3F if it in codes else it) for sp, it in items.items()}
            logic.check(less, ldests, pieces)
            if logic.zelda:
                out["optional"].append(f"THE {name} IS OPTIONAL TODAY!")
        logic.check(items, ldests, pieces)
    return out


# (owner 2026-12-21) item chains: "THE RECORDER WILL LEAD TO THE BOW." - without the first, the second can't be had
# (a chain of any length: the first's spot emptied, the second's spot no longer reached)
LEAD_NAMES = {"weapon": "A WEAPON", "candle": "A CANDLE", "ring": "A RING", "arrow": "SOME ARROWS", "bow": "THE BOW",
              "raft": "THE RAFT", "recorder": "THE RECORDER", "bracelet": "THE POWER BRACELET",
              "ladder": "THE LADDER", "key": "THE MAGIC KEY"}


SAME = {"SOME ARROWS": "THE ARROWS WILL LEAD TO MORE ARROWS.", "A CANDLE": "ONE CANDLE WILL LEAD TO ANOTHER.",
        "A RING": "ONE RING WILL LEAD TO ANOTHER.", "A WEAPON": "ONE WEAPON WILL LEAD TO ANOTHER."}


def chains(items: dict, logic, ldests, pieces, kind_of) -> list:
    """Every "X WILL LEAD TO Y." that is true: X an item (or a quest item) whose spot, emptied, leaves Y's out of
    reach, Y one needed to beat the seed (two in order on a chain to Zelda)."""
    from .trade import ITEM_NAMES

    def name(it):
        if isinstance(it, tuple):
            return "THE " + ITEM_NAMES[it[1]] if it[0] not in ("map", "compass") and it[1] in ITEM_NAMES else None
        k = kind_of.get(it)
        return LEAD_NAMES[k] if k else None
    left0, _ = logic.check(items, ldests, pieces)
    left0 = set(left0)
    if not logic.zelda:
        return []
    # (owner 2026-12-21) y needed to beat the seed: its spot emptied, Zelda out of reach - any two in order on such a
    # chain, not only its ends
    needed = set()
    for sp, it in items.items():
        if name(it) is None or sp in left0:
            continue
        less = dict(items)
        less[sp] = 0x3F
        logic.check(less, ldests, pieces)
        if not logic.zelda:
            needed.add(sp)
    out = []
    for sp, it in sorted(items.items(), key=str):
        x = name(it)
        if x is None or sp in left0:
            continue
        less = dict(items)
        less[sp] = 0x3F                         # (nothing)
        left, _ = logic.check(less, ldests, pieces)
        for y_sp in sorted((set(left) - left0 - {sp}) & needed, key=str):
            y = name(items[y_sp])
            if y and y == x and x in SAME:      # (owner 2026-12-21: one of a kind leading to another - arrows past
                out.append(SAME[x])             #  a Gohma to the silver arrows)
                continue
            if y and y != x:
                lead = x[2:] if x.startswith("A ") else x[5:] if x.startswith("SOME ") else x
                out.append(f"{'THE ' + lead if not x.startswith('THE ') else x} WILL LEAD TO {y}.")
    return sorted(set(out))


def levels_said(rom) -> list:
    """Each level's area, the Gambitomizer's words (a level with ways in in more than one area: each)."""
    if rom is None:
        return []
    from .rando import _paths
    _paths()
    from gambit.secret import REGION, HEAD
    from .owquest import screens_of
    from .dshuffle import label
    out = []
    for lv in range(1, 10):
        for a in sorted({REGION[s] for s in screens_of(rom, lv)}):
            out.append(f"LEVEL {label(lv)} IS {HEAD[a]}")
    return out


def pick(said: dict, seed, extra: int = 0) -> list:
    """Six hints: a kind at random (one with something left to say), then one of its statements. (0.230) extra:
    that many more after them (and the Lost Hills old man's), none said twice - z1rpg.oldhints'."""
    rng = random.Random(f"z1rpg-hints-{seed}")
    left = {k: list(v) for k, v in said.items() if v}
    if "horseshoe" in left and random.Random(f"z1rpg-hs-hint-{seed}").random() >= HORSESHOE_CHANCE:
        del left["horseshoe"]                   # (owner 2026-12-17: a lower chance - in the pool only so often)
    n = N_HINTS + (1 if _kept.get("tree") else 0)          # (owner 2026-12-21: the Lost Hills old man's, last)
    out = []
    while len(out) < n and left:
        k = rng.choice(sorted(left))
        out.append(left[k].pop(rng.randrange(len(left[k]))))
        if not left[k]:
            del left[k]
    while len(out) < n:
        out.append("IT'S A SECRET TO EVERYBODY.")
    if n > N_HINTS and out[N_HINTS].startswith(HORSESHOE_HINT.split("{")[0]):   # (the horseshoe's: a paid one)
        out[0], out[N_HINTS] = out[N_HINTS], out[0]
    more = []
    left.pop("horseshoe", None)                 # (the horseshoe's hint is a paid one only)
    while len(more) < extra and left:
        k = rng.choice(sorted(left))
        more.append(left[k].pop(rng.randrange(len(left[k]))))
        if not left[k]:
            del left[k]
    while len(more) < extra:
        more.append("IT'S A SECRET TO EVERYBODY.")
    return out + more


def hints(src: bytes, out: bytes, plan: dict, seed, pieces, extra: int = 0) -> list:
    """The seed's six hints for this build (plan: z1rpg.rando's, or None: the build's own items)."""
    from . import rando
    from .trade import TRADES
    game = rando.Game(src, out)
    logic = rando.Logic(game)
    if plan is not None:
        items, ldests = plan["items"], plan["ldests"]
        where = plan["where"]
    else:
        items, where = dict(game.items), {}
        ldests = dict(game.dests)
        for k, t in enumerate(TRADES):
            ldests[t[0]] = ("trade", k)
    sw = rando.start_where(plan)
    logic.starts = {sw.get(s, s): r for s, r in rando.STARTS.items()}
    return pick(statements(game, items, logic, ldests, pieces), seed, extra)


def write(rom: bytearray, said: list) -> None:
    """The hints' words into the kept quotes; the horseshoe's hint at HORSESHOE_PRICE."""
    from .trade import words, wrap
    for i, text in enumerate(said):
        if text.startswith(HORSESHOE_HINT.split("{")[0]):
            rom[_price_at(HINT_CAVES[i // 3], i % 3)] = HORSESHOE_PRICE
    for at, text in zip(_kept["at"] + ([_kept["tree"]] if _kept.get("tree") else []), said):
        rows = wrap(text)
        assert len(rows) <= 3, text
        data = words(rows)
        assert len(data) <= len(words(RESERVE))
        o = R.off(1, at)
        rom[o:o + len(data)] = data


def spoiler(rom: bytes, seed, said: list) -> str:
    """The prices and the hints, for the spoiler log."""
    from .spoiler import heading, CAVES
    e = roll(seed)
    price = lambda d, s: rom[_price_at(d, s)]
    lines = ["", *heading("Prices")]
    lines += [f"  {CAVES[d]}: {price(d, 1)} rupees" for d in (0x23, 0x21, 0x22)]
    lines.append(f"  Door Repair: {e['door']} rupees")
    lines.append(f"  Bomb upgrade (levels): {e['bomb_cost']} rupees for {e['bomb_count']} more bombs")
    from . import upgrade, mode
    if mode.RPG:                                # (RPG off: no upgrade woman - H6 the game's own cave)
        u = upgrade.roll(seed)
        lines.append(f"  Upgrade woman (H6's cave): the {upgrade.name(u).title()}, {u['price']} rupees")
    for d in SHOPS:
        lines.append(f"  {CAVES[d]}: " + ", ".join(str(price(d, s)) for s in range(3) if price(d, s)))
    lines += ["", *heading("Pay hint caves")]
    for i, d in enumerate(HINT_CAVES):
        for s in range(3):
            lines.append(f"  {CAVES[d]}, {price(d, s)} rupees: {said[3 * i + s]}")
    if len(said) > N_HINTS:
        t = tree_screen(rom)
        lines.append(f"  Dead-end tree old man, {screen_name(t) if t is not None else 'nowhere'} (free): {said[N_HINTS]}")
    return "\n".join(lines) + "\n"


# (0.236, owner 2026-12-22) the dead-end tree old man (the Lost Hills hint cave, dest $15) giving a hint of the pool
# (extra entrances off): on these screens - wherever the overworld shuffle puts his cave - his own words instead
TREE_DEST = 0x15
_TREE = {
    ("C16",): "WELCOME TO KING ISLAND. ENJOY YOUR STAY!",
    ("E12",): "MCLEAN HAS NOTHING HERE TODAY!",
    ("C12",): "ALL SHAPES DUNGEONS ARE BASICALLY CACTUSES",
    ("C7",): "YOU SHOULD HAVE FORGOTTEN THIS SPOT TODAY",
    ("A1", "A6"): "GANON MOVED OUT!",
    ("H2", "D4"): "YOU WASTED A BOMB FOR THIS",
    ("E3",): "I ALREADY RESCUED ANNIE. YOU'RE NO GOONIE!",
    ("C1", "C2", "D1"): "GRAVE ROBBER!",
    ("E6",): "DID THAT RAFT SEND YOU ON A WILD GOOSE CHASE?",
    ("B2",): "I HOPE YOU DIDN'T MAKE A 2ND DM TRIP JUST TO SEE ME!",
    ("B11",): "WERE YOU EXPECTING OCTOMAMMOTH?",
    ("B10",): "SOUTH OF ARROW MARK WAS NOT THE SECRET",
    ("G14",): "I'M AT THE TREE AT THE DEAD END NOW!",
    ("G16",): "YOU'RE SO CLOSE. DON'T FORGET TO CHECK THE COAST ITEM!",
    ("B16",): "I CAN'T FEED YOUR GAMBLING ADDICTION ANY MORE!",
    ("A16",): "YOUR ROCK CLIMBING SKILLS ARE TOP NOTCH!",
    ("H6",): "I LOST MY VAN, NOW I LIVE IN A CAVE DOWN BY THE RIVER",
    ("G3", "F4", "G12"): "I FOUND 100 RUPEES HERE ONCE",
    ("A12",): "I HOPE YOU SCREEN SCROLLED HERE",
    ("C5", "D5", "B12", "D14", "E15"): "SORRY LINK BUT YOUR ITEM IS UNDER ANOTHER ARMOS.",
}


def screen_name(s: int) -> str:
    return f"{'ABCDEFGH'[s >> 4]}{(s & 15) + 1}"


def screen_of(name: str) -> int:
    return "ABCDEFGH".index(name[0]) * 16 + int(name[1:]) - 1


TREE_SAYS = {screen_of(n): t for names, t in _TREE.items() for n in names}


def tree_screen(rom):
    """The screen his cave is on (None: no screen has it)."""
    from .rando import LEVEL_BLOCK_DEST
    for s in range(128):
        if rom[R.off(6, LEVEL_BLOCK_DEST + s)] >> 2 == TREE_DEST:
            return s
    return None


def tree_words(rom, said: list) -> list:
    """said with his hint swapped for his screen's words (when he gives one and his screen has words)."""
    if not _kept.get("tree") or len(said) <= N_HINTS:
        return said
    s = tree_screen(rom)
    if s in TREE_SAYS:
        said = list(said)
        said[N_HINTS] = TREE_SAYS[s]
    return said
