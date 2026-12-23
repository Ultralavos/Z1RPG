"""Gambitomize with RPG on (owner 2026-12-23; the test branch): the deal and its logic. The pool is the RPG game's
own 32 major items (its every major spot's: the levels' 16, the coast, the Armos, the wood, white and magical sword
caves, the letter cave, the five trades' rewards, the five pool shop slots) - five swords (the tiers), the
quest items, the Fire Rod, the red bombs, and the rest as with RPG off.

  deck      one draw of 18-26 cards, blue potions to the 27 spots (the levels', the coast, the Armos, the four sword /
            letter caves, the trades' rewards), shuffled; the magical sword cave never a blue potion, the coast never
            the ladder.
  old men   every stat old man (z1rpg.statmen) rolls 1-3: that many of his three boosts become items (which ones at
            random). One draw of that many more cards (the full pool), dealt out - never two of one upgrade line to one
            man. "THANK YOU FOR RESCUING ME! CHOOSE WISELY!"; Link takes one. An item he has at its line's top (a
            one-of he has): the boost it replaced.
  shops     as with RPG off (z1rpg.gambitize): one each of Shops A-D kept, the rest three cards (no two of one line),
            buy one; the kept shops' four swaps from the same priority list (the deck's lacks first).
  logic     a choice is the weakest (WEAKEST); an old man with a boost left: the boost (no item at all).
Elsewhere an item at its top is a blue potion (a bomb pack in a shop)."""
from . import gambitize as G
from .gambitize import POTION, LADDER, RAFT, BAIT, BOOK, MAGIC_KEY, HEART, BRACELET, LETTER, RECORDER, BOW, SHIELD

FIRE_ROD, ICE_ROD, RED_BOMBS = 0x24, 0x10, 0x2B
QUEST = "quest"
# (owner 2026-12-23) the weakest first: the Fire Rod in the wand's place, the red bombs after the letter, the quest
# items before the raft, the wand (Ice Rod) and book just before the ladder
WEAKEST = [(POTION,), (0x12, 0x13), (SHIELD,), (MAGIC_KEY,), (0x1D, 0x1E), (0x01, 0x02, 0x03), (FIRE_ROD,),
           (HEART,), (LETTER,), (RED_BOMBS,), (BAIT,), (QUEST,), (RAFT,), (BRACELET,), (RECORDER,), (0x06, 0x07),
           (0x08, 0x09), (ICE_ROD,), (BOOK,), (LADDER,), (BOW,)]
RANK = {c: k for k, codes in enumerate(WEAKEST) for c in codes}
LINES = dict(G.LINES)
DECK_MIN, DECK_MAX = 18, 26
STAT_MEN = []                           # (z1rpg.build) the stat old men this build: [(level, room, (three boosts))]


def rank(c) -> int:
    return RANK[QUEST] if isinstance(c, tuple) else RANK.get(c, 99)


def weakest(codes):
    return min(codes, key=rank)


def line(c):
    return None if isinstance(c, tuple) else LINES.get(c)


def _clash(c, got) -> bool:
    return any(c == g or (line(c) and line(c) == line(g)) for g in got)


def pool_of(game) -> list:
    return [game.items[sp] for sp in game.majors]


def deck_spots(game) -> list:
    return [sp for sp in game.majors if sp[0] != "shop"]


def deal(game, rng, items0: dict, shuffle: bool = True) -> dict:
    pool = pool_of(game)
    spots = deck_spots(game)
    if shuffle:
        n = rng.randint(DECK_MIN, min(DECK_MAX, len(pool)))
        cards = [pool[i] for i in rng.sample(range(len(pool)), n)]
        cards += [POTION] * (len(spots) - len(cards))
        rng.shuffle(cards)
        deck = dict(zip(spots, cards))
        magic = ("cave", G.MAGICAL_CAVE)
        if deck.get(magic) == POTION:           # (the magical sword cave never a blue potion)
            k = rng.choice([sp for sp in spots if deck[sp] != POTION])
            deck[magic], deck[k] = deck[k], deck[magic]
        if deck.get(("coast",)) == LADDER:      # (the coast never the ladder)
            k = rng.choice([sp for sp in spots if deck[sp] != LADDER and sp != magic])
            deck[("coast",)], deck[k] = deck[k], deck[("coast",)]
    else:                                       # (major items not shuffled: where they are)
        deck = {sp: items0[sp] for sp in spots if sp in items0}
    # the old men: 1-3 items each, one draw for them all
    counts = [rng.randint(1, 3) for _ in STAT_MEN]
    while sum(counts) > len(pool):              # (more than the pool: fewer, at random)
        k = rng.choice([i for i, c in enumerate(counts) if c > 1])
        counts[k] -= 1
    for _ in range(500):
        left = [pool[i] for i in rng.sample(range(len(pool)), sum(counts))]
        given = []
        for k in counts:
            got = []
            for _ in range(k):
                c = next((c for c in left if not _clash(c, got)), None)
                if c is None:
                    break
                left.remove(c)
                got.append(c)
            given.append(got)
        if not left:
            break
    else:
        raise RuntimeError("gambit_rpg: the old men's items")
    men = []
    for (lv, rm, offer), got in zip(STAT_MEN, given):
        slots = sorted(rng.sample(range(3), len(got)))
        wares = [("stat", s) for s in offer]
        for slot, c in zip(slots, got):
            wares[slot] = c
        men.append((lv, rm, tuple(offer), wares))
    # the shops (Shop D and one each of A-C kept; the rest three cards, no two of one line)
    dests = game.dests
    shop_screens = [s for s in game.entrances if dests[s] in G.SHOPS]
    keep = G.keep_map(game, rng)

    def three():
        idx = list(range(len(pool)))
        rng.shuffle(idx)
        got = []
        for i in idx:
            if not _clash(pool[i], got):
                got.append(pool[i])
            if len(got) == 3:
                break
        return got
    gshops = {s: three() for s in shop_screens if s not in keep}
    # the kept shops' four swaps (as with RPG off)
    slots = []
    for d in (0x1F, 0x20, 0x1D, 0x1E):
        ware = G.SWAP[d]
        slot = next((k for k in range(3) if game.wares[d][k] & 0x3F == ware),
                    next((k for k in range(3) if game.wares[d][k] & 0x3F in pool), 1))
        slots.append((d, slot))
    if not shuffle:
        swaps = {(d, k): game.wares[d][k] & 0x3F for d, k in slots}
    else:
        have = list(deck.values())
        want = [G.ARROW_UP] * max(0, 2 - sum(1 for c in have if line(c) == "arrow"))
        if not any(line(c) == "candle" for c in have):
            want.append(G.CANDLE_UP)
        want += [c for c in G.PRIORITY if c not in have]
        rng.shuffle(slots)
        swaps = {}
        for sl in slots:
            if want:
                swaps[sl] = want.pop(0)
        shop_has = {c & 0x3F for d in G.SHOPS for c in game.wares[d]}
        for sl in slots:
            if sl not in swaps:
                left_ = [c for c in pool if not isinstance(c, tuple) and c not in shop_has
                         and c not in swaps.values() and (line(c) or c not in have)]   # (no second one-of)
                swaps[sl] = rng.choice(left_ or [c for c in pool if not isinstance(c, tuple)])
        pots = [sp for sp, c in deck.items() if c == POTION]
        rng.shuffle(pots)
        for c in want:                          # (too many: the rest in blue potions' places)
            sp = next((p for p in pots if not (p == ("coast",) and c == LADDER)), None)
            if sp is None:
                break
            pots.remove(sp)
            deck[sp] = c
    from .rando import price
    from .economy import SHOP_SPREAD
    gprices = {s: [max(1, min(255, round(price(c) * rng.uniform(1 - SHOP_SPREAD, 1 + SHOP_SPREAD)))) for c in t]
               for s, t in sorted(gshops.items())}
    return {"rpg": True, "deck": deck, "men": men, "gshops": gshops, "swaps": swaps, "keep": keep,
            "gprices": gprices}


def logic_items(g: dict) -> dict:
    items = dict(g["deck"])
    for lv, rm, _offer, wares in g["men"]:
        if all(not (isinstance(w, tuple) and w[0] == "stat") for w in wares):
            items[("oldman", lv, rm)] = weakest(wares)      # (a boost left: the logic takes the boost - nothing)
    for s, t in g["gshops"].items():
        items[("gshop", s)] = weakest(t)
    for (d, slot), c in g["swaps"].items():
        items[("shop", d, slot)] = c
    return items


def plan(game, logic, ldests, pieces, rng, items0: dict, shuffle: bool = True) -> tuple:
    for _ in range(G.DEALS):
        g = deal(game, rng, items0, shuffle)
        for lv, rm, _o, _w in g["men"]:
            if not game.world.levels[lv - 1].block.room(rm).enemy_info.is_person:
                raise RuntimeError(f"gambit_rpg: no old man in level {lv} room ${rm:02X}")
        logic.shop_screens = {k: s for s, k in g["keep"].items()}
        for _ in range(G.FIXES):
            items = dict(items0)
            for sp in [sp for sp in items if sp[0] == "shop" and shuffle]:
                del items[sp]
            items.update(logic_items(g))
            left, win = logic.check(items, ldests, pieces)
            if win:
                out = {sp: c for sp, c in items.items()
                       if sp[0] in ("room", "cellar", "cave", "armos", "coast", "shop", "trade")}
                return out, g
            bad = [sp for sp in left if sp in g["deck"] and sp[0] in ("room", "cellar")]
            if not bad or not shuffle:
                break
            a = rng.choice(bad)
            b = rng.choice(list(g["swaps"]) + [("armos",), ("cave", G.WHITE_CAVE)])
            if b in g["swaps"]:
                if isinstance(g["deck"][a], tuple):
                    continue                    # (a quest item never into a shop slot)
                g["deck"][a], g["swaps"][b] = g["swaps"][b], g["deck"][a]
            else:
                g["deck"][a], g["deck"][b] = g["deck"][b], g["deck"][a]
            if g["deck"].get(("coast",)) == LADDER:
                break
    raise RuntimeError("gambit_rpg: no deal passed the logic check")


def spoiler(g: dict) -> str:
    from .rando import name
    from .economy import screen_name as O_name
    from .statmen import NAMES as SN

    def nm(c):
        if c == POTION:
            return "BLUE POTION"
        if isinstance(c, tuple) and c[0] == "stat":
            return f"+{SN[c[1]]}"
        if isinstance(c, tuple):
            from .trade import ITEM_NAMES
            return ITEM_NAMES.get(c[1], "QUEST ITEM")
        return name(c)
    lines = ["", "Gambitomize (RPG on):", "  Item deck:"]
    for sp, c in g["deck"].items():
        lines.append(f"    {sp}: {nm(c)}")
    lines.append("  Old men (take one):")
    for lv, rm, _o, wares in g["men"]:
        lines.append(f"    Level {lv}, room ${rm:02X}: " + ", ".join(nm(w) for w in wares))
    lines.append("  Gambitomized shops (buy one):")
    for s, t in sorted(g["gshops"].items()):
        lines.append(f"    {O_name(s)}: " + ", ".join(f"{nm(c)} ({p})" for c, p in zip(t, g["gprices"][s])))
    lines.append("  Kept shops: " + ", ".join(f"Shop {'ABCD'[k - 0x1D]} at {O_name(s)}"
                                              for s, k in sorted(g["keep"].items(), key=lambda x: x[1])))
    lines.append("  Shop swaps (sold once):")
    for (d, slot), c in sorted(g["swaps"].items()):
        lines.append(f"    Shop {'ABCD'[d - 0x1D]} slot {slot + 1}: {nm(c)}")
    return "\n".join(lines) + "\n"
