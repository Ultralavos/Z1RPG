"""Gambitomize with RPG off (owner 2026-12-23; the test branch): the item deck, the old men's choices and the
gambitomized shops - all dealt when the seed is made (not as Link reaches them, the Gambitomizer's way). First: the
first quest's overworld and dungeons.

The pool (22 cards): sword, candle, ring, arrow and boomerang upgrades (two each), then the bow, raft, ladder, recorder,
wand, book, magic key, heart container (the coast's), power bracelet, letter, bait and magic shield. An upgrade is the
next of its line Link lacks (taken: TakeItem's table read for that code made the next level - GTAKE).

  deck      one draw of 10-16 cards, blue potions to 16, shuffled: the 12 level items' spots, the coast, the Armos,
            the letter cave, the white sword cave (the coast never the ladder). The magical sword cave: a sword
            upgrade, always (its own rule as ever).
  old men   one draw of 16 more (the full pool), shuffled, dealt in pairs to one old man in each of levels 1-8 (as
            the Gambitomizer's "Choose wisely" old men): a pair never two of one upgrade (the card skipped, the next
            taken). Link takes one; the other vanishes, the old man with it (the take-any way).
  shops     Shop D, Shop A on E11, Shop B on G7 and Shop C on E7 stay shops; every other shop A-D is gambitomized:
            three cards of its own (no two of one upgrade), RPG prices, "YOU CAN ONLY BUY 1"; one bought, the others
            gone and the shop empty for good (the screen's taken bit, as a take-any cave's).
  swaps     the four shops' bait (C), blue ring (D), wood arrows (A) and blue candle (B) become: first what the deck
            lacks of arrow upgrades (two less the deck's), a candle upgrade (none in the deck), the bow, ladder,
            recorder, power bracelet, raft; then random pool cards not in those shops yet. Too many: the rest take
            blue potions' places in the deck.
  taken     an item Link has at its line's top (or a second of a one-of): a blue potion - in a shop a bomb pack.
  logic     each choice (an old man, a gambitomized shop) the weakest by WEAKEST; the four shops all theirs. Not
            beatable: a dungeon item Link can't reach changes places with a swapped shop slot's, the Armos' or the white
            sword cave's, then the check again; still not: a new deal.
"""
import random

from . import rom as R, space
from .asm import Asm

SWORD_UP, CANDLE_UP, RING_UP, ARROW_UP, BOOM_UP = 0x02, 0x06, 0x12, 0x08, 0x1D
BOW, RAFT, LADDER, RECORDER, WAND, BOOK, MAGIC_KEY, HEART, BRACELET, LETTER, BAIT, SHIELD = (
    0x0A, 0x0C, 0x0D, 0x05, 0x10, 0x11, 0x0B, 0x1A, 0x14, 0x15, 0x04, 0x1C)
POTION, BOMBS, NONE = 0x1F, 0x00, 0x3F
POOL = (SWORD_UP, SWORD_UP, CANDLE_UP, CANDLE_UP, RING_UP, RING_UP, ARROW_UP, ARROW_UP, BOOM_UP, BOOM_UP,
        BOW, RAFT, LADDER, RECORDER, WAND, BOOK, MAGIC_KEY, HEART, BRACELET, LETTER, BAIT, SHIELD)
LINES = {0x01: "sword", 0x02: "sword", 0x03: "sword", 0x06: "candle", 0x07: "candle", 0x12: "ring", 0x13: "ring",
         0x08: "arrow", 0x09: "arrow", 0x1D: "boom", 0x1E: "boom"}
# (owner 2026-12-23) the logic's choice at an old man or a gambitomized shop: the weakest first
WEAKEST = [(POTION,), (0x12, 0x13), (SHIELD,), (BOOK,), (MAGIC_KEY,), (0x1D, 0x1E), (0x01, 0x02, 0x03), (WAND,),
           (HEART,), (LETTER,), (BAIT,), (RAFT,), (BRACELET,), (RECORDER,), (0x06, 0x07), (0x08, 0x09), (LADDER,),
           (BOW,)]
RANK = {c: k for k, codes in enumerate(WEAKEST) for c in codes}
RANK.update({c: -1 for c in range(0x2C, 0x33)})     # (the test branch: z1rpg.relics' codes - the logic's weakest)
LINES.update({0x101: "relic", 0x102: "relic"})      # (its "relic 1" / "relic 2" cards: one a pair, one a shop)
# one old man a level (the Gambitomizer's gambit.oldman: 5 and 6 by the start, 7 the tip-of-the-nose one, 8 D14)
OLD_MEN = ((1, 0x41), (2, 0x1F), (3, 0x2B), (4, 0x00), (5, 0x67), (6, 0x6A), (7, 0x5B), (8, 0x3D))
SHOPS = (0x1D, 0x1E, 0x1F, 0x20)        # A, B, C, D
SWAP = {0x1F: BAIT, 0x20: RING_UP, 0x1D: ARROW_UP, 0x1E: CANDLE_UP}   # the four shops' wares that go
PRIORITY = (BOW, LADDER, RECORDER, BRACELET, RAFT)
DEALS, FIXES = 40, 200
WHITE_CAVE, MAGICAL_CAVE, LETTER_CAVE = 0x12, 0x13, 0x18


def _pairs(rng, cards, n):
    """n pairs from cards (in order), never two of one line in a pair: a clash's card waits for the next."""
    cards = list(cards)
    out = []
    while len(out) < n and cards:
        a = cards.pop(0)
        k = next((i for i, c in enumerate(cards) if not (LINES.get(c) and LINES.get(c) == LINES.get(a))), None)
        if k is None:
            break
        out.append((a, cards.pop(k)))
    return out


def _three(rng, pool=POOL):
    """A gambitomized shop's three: drawn one at a time from the pool, no two of one line."""
    idx = list(range(len(pool)))
    rng.shuffle(idx)
    got = []
    for i in idx:
        c = pool[i]
        if any(c == g or (LINES.get(c) and LINES.get(c) == LINES.get(g)) for g in got):
            continue
        got.append(c)
        if len(got) == 3:
            break
    return got


def weakest(codes) -> int:
    return min(codes, key=lambda c: RANK.get(c, 99))


def deal(game, rng, shuffle: bool = True, items0: dict = None) -> dict:
    """One deal: {"deck": {spot: code}, "men": [(level, room, a, b)], "gshops": {screen: [3 codes]},
    "swaps": {(dest, slot): code}}."""
    from . import relics                        # (the test branch: the Relics flag - the deck's up to 2 first, then
    dealer = relics.Dealer(rng) if relics.ON else None      #  the old men's and the shops' "relic" cards)
    if dealer:
        relics.names_prices()
    deck_relics = [dealer.take("deck") for _ in range(relics.DECK_MAX)] if dealer and shuffle else []
    deck_relics = [c for c in deck_relics if c is not None]
    if dealer:
        dealer.dealt.clear()
    pool_r = POOL + (relics.CARDS if dealer else ())
    plain = [c for c in POOL if LINES.get(c) is None]
    spots = [sp for sp in game.majors if sp[0] in ("room", "cellar")]
    spots += [("coast",), ("armos",), ("cave", LETTER_CAVE), ("cave", WHITE_CAVE)]
    if shuffle:
        n = rng.randint(10, 16)
        cards = [POOL[i] for i in rng.sample(range(len(POOL)), n)]
        rl = deck_relics[:max(0, len(spots) - n)]       # (relics before the blue potions)
        for c in deck_relics[len(rl):]:
            dealer.used.discard(relics.key_of(c))
        deck_relics = rl
        deck_cards = cards + rl + [POTION] * (len(spots) - n - len(rl))
        rng.shuffle(deck_cards)
        deck = dict(zip(spots, deck_cards))
        for sp, c in deck.items():
            if relics.is_relic(c):
                dealer.dealt.append((f"the deck: {relics._spot(sp)}", relics.key_of(c)))
        if deck[("coast",)] == LADDER:          # (the coast never the ladder)
            k = rng.choice([sp for sp in spots if deck[sp] != LADDER])
            deck[("coast",)], deck[k] = deck[k], deck[("coast",)]
        deck[("cave", MAGICAL_CAVE)] = SWORD_UP
    else:                                       # (owner 2026-12-23: no item shuffle - the items stay where they are)
        deck = {sp: items0[sp] for sp in spots + [("cave", MAGICAL_CAVE)] if sp in items0}
    # the old men
    draw = [pool_r[i] for i in rng.sample(range(len(pool_r)), 16)]
    rng.shuffle(draw)
    from .dshuffle import MOVED, PEOPLE         # (the people and room shuffles: each old man where he went)
    at = lambda p: MOVED.get(PEOPLE.get(p, p), PEOPLE.get(p, p))
    from . import secondq
    olds = secondq.GAMBIT_MEN if secondq.GAMBIT else OLD_MEN    # (the 2Q dungeons: our five, the muggers' three)
    pairs = _pairs(rng, draw, len(olds))
    while len(pairs) < len(olds):               # (the last two one line: shuffled again - every old man two cards)
        rng.shuffle(draw)
        pairs = _pairs(rng, draw, len(olds))
    if dealer:
        pairs = [tuple(relics.resolve(list(p), dealer, "old man", f"the old man in level {lv}",
                                      lambda: rng.choice(plain))) for (lv, _rm), p in zip(olds, pairs)]
    men = [(*at((lv, rm)), a, b) for (lv, rm), (a, b) in zip(olds, pairs)]
    # (owner 2026-12-23, the 2Q dungeons) each old man 1-4: a 1 - whichever he gives costs a heart container
    hc = [rng.randint(1, 4) == 1 for _ in men] if secondq.GAMBIT else [False] * len(men)
    # the shops
    dests = game.dests
    shop_screens = [s for s in game.entrances if dests[s] in SHOPS]
    keep = keep_map(game, rng)
    gshops = {s: _three(rng, pool_r) for s in shop_screens if s not in keep}
    if dealer:
        for s_ in sorted(gshops):
            gshops[s_] = relics.resolve(gshops[s_], dealer, "shop", f"the shop on screen ${s_:02X}",
                                        lambda: rng.choice([c for c in plain if c not in gshops[s_]]))
    # the swaps
    slots = []
    for d in (0x1F, 0x20, 0x1D, 0x1E):
        ware = SWAP[d]
        slot = next((k for k in range(3) if game.wares[d][k] & 0x3F == ware),     # (moved by another flag: a
                    next((k for k in range(3) if game.wares[d][k] & 0x3F in POOL), 1))  # pool item's slot)
        slots.append((d, slot))
    if not shuffle:                             # (owner 2026-12-23, no item shuffle: the four slots keep their own
        return _finish(rng, deck, men, gshops,  #  items - bait, blue ring, wood arrows, blue candle - sold once)
                       {(d, k): game.wares[d][k] & 0x3F for d, k in slots}, keep, hc, dealer)
    have = list(deck.values())
    want = [ARROW_UP] * max(0, 2 - have.count(ARROW_UP))
    if CANDLE_UP not in have:
        want.append(CANDLE_UP)
    want += [c for c in PRIORITY if c not in have]
    rng.shuffle(slots)
    swaps = {}
    for sl in slots:
        if want:
            swaps[sl] = want.pop(0)
    shop_has = {c & 0x3F for d in SHOPS for c in game.wares[d]}
    for sl in slots:
        if sl not in swaps:
            left = [c for c in POOL if c not in shop_has and c not in swaps.values()]
            swaps[sl] = rng.choice(left or list(POOL))
    pots = [sp for sp, c in deck.items() if c == POTION and sp != ("cave", MAGICAL_CAVE)]
    rng.shuffle(pots)
    for c in want:                              # (too many: the rest in blue potions' places)
        if not pots:
            break
        sp = pots.pop()
        if sp == ("coast",) and c == LADDER:
            if not pots:
                break
            sp = pots.pop()
        deck[sp] = c
    return _finish(rng, deck, men, gshops, swaps, keep, hc, dealer)


def _finish(rng, deck, men, gshops, swaps, keep, hc=None, dealer=None) -> dict:
    # (owner 2026-12-23) the gambitomized shops' prices: Z1RPG's ranges - each item's price spread as the shops'
    # (z1rpg.economy: +-20%)
    from .rando import price
    from .economy import SHOP_SPREAD
    gprices = {s: [max(1, min(255, round(price(c) * rng.uniform(1 - SHOP_SPREAD, 1 + SHOP_SPREAD)))) for c in three]
               for s, three in sorted(gshops.items())}
    from . import secondq
    return {"deck": deck, "men": men, "gshops": gshops, "swaps": swaps, "keep": keep, "gprices": gprices,
            "hc": list(hc or [False] * len(men)), "muggers": list(secondq.GAMBIT_MUGGERS),
            "relics": list(dealer.dealt) if dealer else []}


def logic_items(g: dict) -> dict:
    """The logic's items: the deck's, each old man's and gambitomized shop's weakest, the swapped shops' slots."""
    items = dict(g["deck"])
    for (lv, rm, a, b), hc in zip(g["men"], g.get("hc") or [False] * len(g["men"])):
        if not hc:                              # (a heart container's price: Link may say no - nothing counted)
            items[("oldman", lv, rm)] = weakest((a, b))
    for s, three in g["gshops"].items():
        items[("gshop", s)] = weakest(three)
    for (d, slot), c in g["swaps"].items():
        items[("shop", d, slot)] = c
    return items


def plan(game, logic, ldests, pieces, rng, items0: dict, shuffle: bool = True) -> tuple:
    """(items for rando.write, the deal) - a beatable deal, or RuntimeError. shuffle False (major items not
    shuffled): the items where they are, the kept shops as they are - only the old men and gambitomized shops dealt."""
    for _ in range(DEALS):
        g = deal(game, rng, shuffle, items0)
        for lv, rm, _a, _b in g["men"]:         # (where the shuffles left him: a person's room)
            if not game.world.levels[lv - 1].block.room(rm).enemy_info.is_person:
                raise RuntimeError(f"gambitize: no old man in level {lv} room ${rm:02X}")
        logic.shop_screens = {k: s for s, k in g["keep"].items()}     # (the kept shops: always open)
        logic.heart_debt = sum(g["hc"])         # (each such old man may cost a heart container: the sword caves' hearts)
        for _ in range(FIXES):
            items = dict(items0)
            for sp in [sp for sp in items if sp[0] == "shop" and shuffle]:
                del items[sp]
            items.update(logic_items(g))
            left, win = logic.check(items, ldests, pieces)
            if win:
                out = {sp: c for sp, c in items.items() if sp[0] in ("room", "cellar", "cave", "armos", "coast", "shop")}
                return out, g
            bad = [sp for sp in left if sp in g["deck"] and sp[0] in ("room", "cellar")]
            if not bad or not shuffle:
                break
            a = rng.choice(bad)
            pool = [sp for sp in g["swaps"]] + [("armos",), ("cave", WHITE_CAVE)]
            b = rng.choice(pool)
            if b in g["swaps"]:
                g["deck"][a], g["swaps"][b] = g["swaps"][b], g["deck"][a]
            else:
                g["deck"][a], g["deck"][b] = g["deck"][b], g["deck"][a]
            if g["deck"].get(("coast",)) == LADDER:
                break
    raise RuntimeError("gambitize: no deal passed the logic check")


def keep_map(game, rng) -> dict:
    """The kept shops, screen -> kind (owner 2026-12-23): Shop D wherever it is; one random screen of each of Shops
    A, B and C (after any overworld shuffle). The other shops are gambitomized."""
    dests, keep = game.dests, {}
    screens = sorted(s for s in game.entrances if dests[s] in SHOPS)
    for s in screens:
        if dests[s] == 0x20:
            keep[s] = 0x20
    for want in (0x1D, 0x1E, 0x1F):
        at = [s for s in screens if dests[s] == want]
        if at:
            keep[rng.choice(at)] = want
    return keep


# ---- the game -------------------------------------------------------------------------------------------------------
OLD_QUOTE = "CHOOSE WISELY"
SHOP_QUOTE = "YOU CAN ONLY BUY 1"
HC_QUOTE = "THESE ITEMS ARE PAID FOR WITH YOUR LIFE!"     # (owner 2026-12-23: the 2Q dungeons' heart container men)
TABLE = 0x8A07                          # bank 1: InitUnderworldPerson's jump table (entry = level)
INIT_CAVE = 0x85D0
WARES, PRICES = 0x6A81, 0x6ABD          # cave 1's three items and prices (RAM), as InitCave reads them
CAVE_WARES, CAVE_PRICES = 0x6A7E, 0x6ABA    # (RAM: the cave table's copy - 3 a cave, cave = person - $6A)
TAKE_ANY = 0x6B
PERSON0, BOUGHT = 0x6A, 0x0679          # (a cave's person: $6A + its dest - $10); the kept shops' swapped items bought
                                        # (bit k: the k-th swap; an inventory byte the game never uses, saved with the
                                        # file - z1rpg.trade's POOL in RPG builds, which gambitize never is)
SAVX, GT_C, GT_FB, GT_Y, GX_X = 0x0152, 0x0153, 0x0154, 0x0155, 0x0156
GT_G, GT_S = 0x0157, 0x0158               # (this cave a gambitomized shop; the purchase a swapped slot's)
GM_OFF = 0x0159                          # (the old man here: his number in the deal's men - $FF once he charged)     # RAM (the stack page's unused bottom, past z1rpg.mapv's)
TAKE_TEST = bytes.fromhex("c97bb004c96eb00f")   # bank 1 $85E2: CMP #$7B / BCS / CMP #$6E / BCS $85F9
TAKE_START = bytes.fromhex("a2088e0206c90e")    # TakeItem's start (WRAM; bank 1's copy)
HAVE = {0x01: 0x0657, 0x02: 0x0657, 0x03: 0x0657, 0x06: 0x065B, 0x07: 0x065B, 0x08: 0x0659, 0x09: 0x0659,
        0x12: 0x0662, 0x13: 0x0662}
TOP = {0x0657: 3, 0x065B: 2, 0x0659: 2, 0x0662: 2}
ONE_OFFS = {BOW: 0x065A, RAFT: 0x0660, LADDER: 0x0663, RECORDER: 0x065C, WAND: 0x065F, BOOK: 0x0661,
            MAGIC_KEY: 0x0664, BRACELET: 0x0665, LETTER: 0x0666, SHIELD: 0x0676}
VALUES = 0x72C8                         # (WRAM) TakeItem's value by code ($2n: level n, if more)


def _shops8(a, gt) -> None:
    """GS, GB, GX in bank 8 (z1rpg.build's gate block; a bank 1 stub calls GS through the gate: wram)."""
    g = _kept["deal"]
    gs = sorted(g["gshops"])
    swaps = sorted(g["swaps"])
    from .gate import GATE
    if True:
        # GS (z1rpg.shopquote's SQ calls it first): a shop's wares and prices into the cave table's RAM copy - a
        # gambitomized one's own (its quote, take-one flag), else the kind's (each visit: the RAM copy shared)
        a.label("GS")                           # (X, Y: the bank 1 stub keeps them)
        # (owner 2026-12-23) Link never sees an item he has: an old man's (person $6B in a level) and the deck's
        # caves' (the sword caves, the letter cave) wares as he would get them - at the top a blue potion
        a.abs(0xAD, 0x0350).b(0xA4, 0x10).br(0xF0, "gs_ow").b(0xC9, TAKE_ANY).br(0xD0, "gs_x").br(0xF0, "gs_v")
        a.label("gs_ow")
        for per in sorted(PERSON0 + d - 0x10 for d in (0x10, 0x12, 0x13, LETTER_CAVE)):
            a.b(0xC9, per).br(0xF0, "gs_v")
        a.b(0xC9, 0x77).br(0x90, "gs_x").b(0xC9, 0x7B).br(0x90, "gs_s")
        a.label("gs_x").b(0x60)
        a.label("gs_v").b(0x38, 0xE9, PERSON0, 0x85, 0x00, 0x0A, 0x18, 0x65, 0x00, 0xAA)     # X = 3 x the cave
        a.abs(0x20, "GV").b(0xE8).abs(0x20, "GV").b(0xE8).abs(0x20, "GV").b(0x60)
        a.label("gs_s").b(0xA0, 0x00).abs(0x8C, GT_G).b(0x38, 0xE9, 0x6A, 0x85, 0x00, 0x0A, 0x18, 0x65, 0x00, 0xAA)     # X = 3 x the cave
        a.abs(0xAD, 0x0350).b(0x38, 0xE9, 0x77, 0x85, 0x00, 0x0A, 0x18, 0x65, 0x00, 0xA8)  # Y = 3 x the kind
        a.b(0xA9, 0x03, 0x85, 0x01)
        a.label("gs_k").abs(0xB9, "k_w").abs(0x9D, CAVE_WARES).abs(0xB9, "k_p").abs(0x9D, CAVE_PRICES)
        a.b(0xE8, 0xC8, 0xC6, 0x01).br(0xD0, "gs_k")
        a.b(0xCA, 0xCA, 0xCA)
        a.abs(0x20, "GB")                       # (owner 2026-12-23) a kept shop's swapped item, once bought: gone
        a.b(0xA0, len(gs) - 1)
        a.label("gs_l").abs(0xB9, "gs8_s").b(0xC5, 0xEB).br(0xF0, "gs_g").b(0x88).br(0x10, "gs_l").abs(0x4C, "gs_x")
        # (owner 2026-12-27 bug: bought again) the screen's taken bit set (one bought): no shopkeeper, no wares - as a
        # take-any cave's InitCave does (a shop's kind never checks it)
        a.label("gs_g").b(0x98, 0x48, 0xA4, 0xEB).abs(0xB9, 0x067F).b(0x29, 0x10).br(0xF0, "gs_go")
        a.b(0x68, 0xA9, 0x00).abs(0x8D, 0x0350).b(0x85, 0xAC, 0x60)
        a.label("gs_go").b(0x68, 0xA8).abs(0xEE, GT_G)
        for k in range(3):
            a.abs(0xBD, CAVE_WARES + k).b(0x29, 0xC0).abs(0x19, f"g_w{k}")
            if k == 2:
                a.b(0x09, 0x40)
            a.abs(0x9D, CAVE_WARES + k).abs(0xB9, f"g_p{k}").abs(0x9D, CAVE_PRICES + k)
        a.abs(0x20, "GX").b(0xE8).abs(0x20, "GX").b(0xE8).abs(0x20, "GX")   # (each: had at the top - bombs)
        a.b(0xA9, 2 * _Q["shop"]).abs(0x8D, 0x0415).abs(0x4C, "gs_x")

    if True:
        # GB (GS, X = 3 x the cave): each swap of this shop kind - bought: NONE, no price; else GX
        a.label("GB")
        if swaps:                               # (no item shuffle: no swaps)
            a.b(0xA0, len(swaps) - 1)
            a.label("gb_l").abs(0xAD, 0x0350).abs(0xD9, "gb8_p").br(0xD0, "gb_n")
            a.b(0x8A, 0x18).abs(0x79, "gb8_s").b(0xAA)                      # (X + the slot)
            a.abs(0xAD, BOUGHT).abs(0x39, "gb8_b").br(0xF0, "gb_g")
            a.abs(0xBD, CAVE_WARES).b(0x29, 0xC0, 0x09, NONE).abs(0x9D, CAVE_WARES).b(0xA9, 0x00)
            a.abs(0x9D, CAVE_PRICES).br(0xF0, "gb_r")                      # (A 0: always)
            a.label("gb_g").abs(0x20, "GX")
            a.label("gb_r").b(0x8A, 0x38).abs(0xF9, "gb8_s").b(0xAA)        # (X back)
            a.label("gb_n").b(0x88).br(0x10, "gb_l")
        a.b(0x60)
        # GX (X: a cave table slot): its item one Link has at the top (bank 8's GTAKE says bombs) - a bomb pack at
        # the seed's bomb price (owner 2026-12-23)
        a.label("GX").b(0x98, 0x48).abs(0xBD, CAVE_WARES).b(0x29, 0x3F, 0xC9, NONE).br(0xF0, "gx_o")
        a.abs(0x20, "dspc").b(0xC9, POTION).br(0xF0, "gx_b")            # (the one Link would get; at the top: bombs)
        a.label("gx_s").abs(0x8D, GX_X).abs(0xBD, CAVE_WARES).b(0x29, 0xC0).abs(0x0D, GX_X).abs(0x9D, CAVE_WARES)
        a.label("gx_o").b(0x68, 0xA8, 0x60)                                # (Y kept: GB's)
        a.label("gx_b").abs(0xBD, CAVE_WARES).b(0x29, 0xC0).abs(0x9D, CAVE_WARES)
        a.label("gx_bp").b(0xA9, 0x00).abs(0x9D, CAVE_PRICES).br(0xD0, "gx_o")   # (the price: wram sets it, not 0)
        # GV (X: a cave table slot): its item as Link would get it - the next of its line, at the top a blue potion
        a.label("GV").b(0x98, 0x48).abs(0xBD, CAVE_WARES).b(0x29, 0x3F, 0xC9, NONE).br(0xF0, "gx_o").abs(0x20, "dspc")
        a.abs(0x4C, "gx_s")

    a.label("gs8_s").b(*gs)
    for k in range(3):
        a.label(f"g_w{k}").b(*[g["gshops"][s][k] for s in gs])
        a.label(f"g_p{k}").b(*[g["gprices"][s][k] for s in gs])
    a.label("gb8_p").b(*[PERSON0 + d - 0x10 for d, _ in swaps])
    a.label("gb8_s").b(*[slot for _, slot in swaps])
    a.label("gb8_b").b(*[1 << k for k in range(len(swaps))])
    a.label("k_w").b(*([0] * 12))               # (wram: the kinds' wares and prices as the build finally set them)
    a.label("k_p").b(*([0] * 12))
    _kept["a8"] = a


def gtake(a8: Asm, gt) -> None:
    """GTAKE (bank 8; A the item taken -> the item given): a line's code the next level Link lacks (its TakeItem
    value made $2n), at the top the fallback; the boomerangs the next of the two; a one-of he has (the heart
    container: sixteen) the fallback - a blue potion, in a shop (a cave, its person $77-$7A) a bomb pack."""
    gt.fn("GTAKE")
    a8.label("GTAKE")
    hcs = (_kept.get("deal") or {}).get("hc") or []
    if any(hcs):                                # (owner 2026-12-23) a heart container man's: one container less
        a8.abs(0xAD, 0x0010).br(0xF0, "gh_x").abs(0xAD, 0x0350).b(0xC9, TAKE_ANY).br(0xD0, "gh_x")
        a8.abs(0xAC, GM_OFF).b(0xC0, len(hcs)).br(0xB0, "gh_x").abs(0xB9, "gh_t").br(0xF0, "gh_x")
        a8.b(0xA9, 0xFF).abs(0x8D, GM_OFF)
        a8.abs(0xAD, 0x066F).b(0x29, 0xF0).br(0xF0, "gh_x").b(0x38, 0xE9, 0x10, 0x85, 0x00)   # (one container: kept)
        a8.abs(0xAD, 0x066F).b(0x29, 0x0F).b(0x85, 0x01, 0xA5, 0x00, 0x4A, 0x4A, 0x4A, 0x4A, 0xC5, 0x01)
        a8.br(0xB0, "gh_f").b(0x85, 0x01)       # (the hearts filled: at most the containers)
        a8.label("gh_f").b(0xA5, 0x00, 0x05, 0x01).abs(0x8D, 0x066F).abs(0x4C, "gh_x")
        a8.label("gh_t").b(*[1 if h else 0 for h in hcs])
        a8.label("gh_x")
    a8.b(0xBA).abs(0xBD, 0x0104).abs(0x8D, GT_C)
    a8.b(0xA9, POTION).abs(0xAC, 0x0010).br(0xD0, "gt_f").abs(0xAC, 0x0350).b(0xC0, 0x77).br(0x90, "gt_f")
    a8.b(0xC0, 0x7B).br(0xB0, "gt_f").b(0xA9, BOMBS)
    # (owner 2026-12-23) a kept shop's own item (not a swapped slot's): the game's - as it is, no upgrade or bombs
    a8.abs(0xAC, GT_G).br(0xD0, "gt_f").abs(0xAC, GT_S).br(0xD0, "gt_f").b(0x60)
    a8.label("gt_f").abs(0x8D, GT_FB).abs(0xAD, GT_C)
    from . import relics as _rl
    if _rl.ON:                                  # (the test branch: a relic owned, or 3 held - the fallback)
        a8.abs(0x20, "rl_fb").br(0x90, "gt_rl").abs(0x4C, "gt_fall")
        a8.label("gt_rl")
    for code, have in sorted(HAVE.items()):     # lines: the next level, at the top the fallback
        a8.b(0xC9, code).br(0xD0, f"gt_n{code}").abs(0xAD, have).b(0xC9, TOP[have]).br(0x90, f"gt_u{code}")
        a8.abs(0x4C, "gt_fall")
        a8.label(f"gt_u{code}").b(0x18, 0x69, 0x21).abs(0x8D, VALUES + code).b(0x60)
        a8.label(f"gt_n{code}")
    a8.b(0xC9, 0x1D).br(0xF0, "gt_bm").b(0xC9, 0x1E).br(0xD0, "gt_o")
    a8.label("gt_bm").abs(0xAD, 0x0675).br(0xF0, "gt_b0").abs(0x4C, "gt_fall")
    a8.label("gt_b0").abs(0xAD, 0x0674).br(0xF0, "gt_b1").b(0xA9, 0x1E).abs(0x4C, "gt_set")
    a8.label("gt_b1").b(0xA9, 0x1D).abs(0x4C, "gt_set")
    a8.label("gt_o")
    for code, have in sorted(ONE_OFFS.items()):
        a8.b(0xC9, code).br(0xD0, f"gt_m{code}").abs(0xAD, have).br(0xD0, f"gt_j{code}").b(0x60)
        a8.label(f"gt_j{code}").abs(0x4C, "gt_fall")
        a8.label(f"gt_m{code}")
    a8.b(0xC9, HEART).br(0xD0, "gt_r").abs(0xAD, 0x066F).b(0xC9, 0xF0).br(0x90, "gt_r")
    a8.label("gt_fall").abs(0xAD, GT_FB)
    a8.label("gt_set").b(0xBA).abs(0x9D, 0x0104)
    a8.label("gt_r").b(0x60)
    gt.fn("GS")
    _shops8(a8, gt)
    # dspc (A an item -> the item Link would get: the next of its line, at the top - or a one-of he has - a blue
    # potion; X kept, Y lost); DSP (the gate's: a room's item as the game sets it - z1rpg.roomext's hook)
    gt.fn("DSP")
    a8.label("DSP").b(0x98, 0x48, 0xBA).abs(0xBD, 0x0105).abs(0x20, "dspc").b(0xBA).abs(0x9D, 0x0105)
    a8.b(0x68, 0xA8, 0x60)                      # (Y kept: the room's item code's caller's)
    a8.label("ds_p").b(0xA9, POTION, 0x60)
    a8.label("dspc")
    if _rl.ON:                                  # (the test branch: a relic Link can't get - a blue potion)
        a8.abs(0x20, "rl_fb").br(0x90, "ds_rl").abs(0x4C, "ds_p")
        a8.label("ds_rl")
    a8.b(0xC9, 0x01).br(0x90, "ds_l").b(0xC9, 0x04).br(0xB0, "ds_l")
    a8.abs(0xAD, 0x0657).b(0xC9, 0x03).br(0xB0, "ds_p").b(0x69, 0x01, 0x60)          # (a sword: the next)
    a8.label("ds_l")
    for codes, have in (((0x08, 0x09), 0x0659), ((0x06, 0x07), 0x065B), ((0x12, 0x13), 0x0662)):
        lab = f"ds_n{codes[0]}"
        a8.b(0xC9, codes[0]).br(0xF0, lab + "y").b(0xC9, codes[1]).br(0xD0, lab)
        a8.label(lab + "y").abs(0xAD, have).b(0xC9, 0x02).br(0xB0, "ds_p").b(0x18, 0x69, codes[0], 0x60)
        a8.label(lab)
    a8.b(0xC9, 0x1D).br(0xF0, "ds_b").b(0xC9, 0x1E).br(0xD0, "ds_o")
    a8.label("ds_b").abs(0xAD, 0x0675).br(0xD0, "ds_p").abs(0xAD, 0x0674).br(0xD0, "ds_m").b(0xA9, 0x1D, 0x60)
    a8.label("ds_m").b(0xA9, 0x1E, 0x60)
    a8.label("ds_o")
    for code, have in sorted(ONE_OFFS.items()):
        a8.b(0xC9, code).br(0xD0, f"ds_q{code}").abs(0xAC, have).br(0xF0, "ds_r").abs(0x4C, "ds_p")
        a8.label(f"ds_q{code}")
    a8.b(0xC9, HEART).br(0xD0, "ds_r").abs(0xAC, 0x066F).b(0xC0, 0xF0).br(0x90, "ds_r").abs(0x4C, "ds_p")
    a8.label("ds_r").b(0x60)
    if _rl.ON:
        _rl.fb8(a8)


def apply(rom: bytearray, g: dict, src: bytes = None) -> dict:
    """The old men's choice and the shops (bank 1), the TakeItem hook (WRAM). Returns the quotes' numbers. After
    z1rpg.rando.write; quotes added before quotes.finish (z1rpg.build: reserve)."""
    from .rando import price
    b1 = lambda x: R.off(1, x)
    men = g["men"]
    _kept["deal"] = g
    vanilla = {lv: rom[b1(TABLE) + 2 * lv] | rom[b1(TABLE) + 2 * lv + 1] << 8 for lv in range(1, 10)}
    gs = sorted(g["gshops"])
    tb = Asm(space.next_free(rom, "bank1q"))
    # the tables (bank 1's quotes run), then the code (its other free runs)
    tb.label("m_lv").b(*[lv for lv, _, _, _ in men])
    tb.label("m_rm").b(*[rm for _, rm, _, _ in men])
    tb.label("m_a").b(*[x for _, _, x, _ in men])
    tb.label("m_b").b(*[x for _, _, _, x in men])
    tb.label("m_q").b(*[2 * (_Q["hc"] if hc else _Q["old"]) for hc in g.get("hc") or [False] * len(men)])
    tb.label("v_hi").b(0, *[(vanilla[lv] - 1) >> 8 for lv in range(1, 10)])
    tb.label("v_lo").b(0, *[(vanilla[lv] - 1) & 0xFF for lv in range(1, 10)])
    tb.label("g_s").b(*gs)
    td = tb.final()
    assert space.alloc(rom, "bank1q", td) == tb.org
    def place(build_fn, labels):
        """Into the first bank 1 run with room for it."""
        for region in ("bank1", "bank1b", "bank1d", "bank1q"):
            x = Asm(space.next_free(rom, region))
            x.labels.update(labels)
            build_fn(x)
            n = len(x.bytes())
            if space.left(rom, region) >= n:
                x = Asm(space.next_free(rom, region))
                x.labels.update(labels)
                build_fn(x)
                code = x.final()
                assert space.alloc(rom, region, code) == x.org
                return x.labels
        raise ValueError("gambitize: no room in bank 1")
    def p1(a):
        # the old men: in his room the choice, else the level's own routine
        a.label("om").b(0xA0, len(men) - 1)
        a.label("om_l").abs(0xB9, "m_lv").b(0xC5, 0x10).br(0xD0, "om_n").abs(0xB9, "m_rm").b(0xC5, 0xEB).br(0xF0, "om_c")
        a.label("om_n").b(0x88).br(0x10, "om_l")
        a.b(0xA4, 0x10).abs(0xB9, "v_hi").b(0x48).abs(0xB9, "v_lo").b(0x48, 0x60)
        a.label("om_c").abs(0x8E, SAVX).abs(0x8C, GM_OFF).b(0xA9, TAKE_ANY).abs(0x8D, 0x0350)
        a.b(0xA2, 0x02).label("om_s").abs(0xBD, WARES).b(0x48).abs(0xBD, PRICES).b(0x48)
        a.b(0xA9, 0x00).abs(0x9D, PRICES).b(0xCA).br(0x10, "om_s")
        a.abs(0xB9, "m_a").abs(0x8D, WARES).b(0xA9, NONE).abs(0x8D, WARES + 1)
        a.abs(0xB9, "m_b").b(0x09, 0x40).abs(0x8D, WARES + 2)
        a.abs(0xAE, SAVX).abs(0x20, INIT_CAVE)
        a.abs(0xAC, GM_OFF).abs(0xB9, "m_q").abs(0x8D, 0x0415)   # (his words - Y his number again: InitCave's)
        a.b(0xA2, 0x00).label("om_r").b(0x68).abs(0x9D, PRICES).b(0x68).abs(0x9D, WARES).b(0xE8, 0xE0, 0x03)
        a.br(0xD0, "om_r").abs(0xAE, SAVX).b(0x60)
        # the take test (bank 1 $85E2): a gambitomized shop's screen remembers its taking, as a take-any cave
        a.label("tt").b(0xC9, 0x7B).br(0xB0, "tt_y").b(0xC9, 0x6E).br(0x90, "tt_y").b(0xC9, 0x77).br(0x90, "tt_n")
        a.b(0xA0, len(gs) - 1)
        a.label("tt_l").abs(0xB9, "g_s").b(0xC5, 0xEB).br(0xF0, "tt_y").b(0x88).br(0x10, "tt_l")
        a.label("tt_n").b(0x18, 0x60)
        a.label("tt_y").b(0x38, 0x60)

    def p3(a):
        # PB (a shop's purchase, bank 1: LDA $0422,X / AND #$3F - X the slot): a kept shop's swapped slot bought -
        # its BOUGHT bit (saved with the file)
        a.label("PB").b(0xA9, 0x00).abs(0x8D, GT_S)
        if swaps:
            a.b(0xA0, len(swaps) - 1)
            a.label("pb_l").abs(0xAD, 0x0350).abs(0xD9, "pb_p").br(0xD0, "pb_n").b(0x8A).abs(0xD9, "pb_s")
            a.br(0xD0, "pb_n").abs(0xAD, BOUGHT).abs(0x19, "pb_b").abs(0x8D, BOUGHT).abs(0xEE, GT_S)
            a.label("pb_n").b(0x88).br(0x10, "pb_l")
        a.abs(0xBD, 0x0422).b(0x29, 0x3F, 0x60)
        a.label("pb_p").b(*[PERSON0 + d - 0x10 for d, _ in swaps])
        a.label("pb_s").b(*[slot for _, slot in swaps])
        a.label("pb_b").b(*[1 << k for k in range(len(swaps))])

    swaps = sorted(g["swaps"])
    t = dict(tb.labels)
    t.update(place(p3, t))
    t.update(place(p1, t))
    old = bytes.fromhex("bd2204293f48a9ff9d2204")
    c = R.find(rom, 1, old, "gambitize: a shop's purchase")
    R.patch(rom, 1, c, old[:5], bytes([0x20, t["PB"] & 0xFF, t["PB"] >> 8, 0xEA, 0xEA]), "gambitize: a shop's purchase")
    for lv in range(1, 10):                     # (level 9 too: a shuffle can put an old man there)
        R.put(rom, 1, TABLE + 2 * lv, t["om"].to_bytes(2, "little"))
    # (owner 2026-12-23) the Armos' and the coast's items as Link would get them (bank 8's DSP: wram sets its number)
    from .rando import armos_hook, coast_hook
    from .gate import GATE
    _kept["ac"] = []
    for bank, at in ((4, armos_hook(src)), (5, coast_hook(src))) if src else ():
        code = rom[R.off(bank, at)]
        x = Asm(space.next_free(rom, f"bank{bank}"))
        x.label("ac").b(0x8A, 0x48, 0xA9, code).label("ac_x").b(0xA2, 0x00).abs(0x20, GATE).b(0x85, 0xAB, 0x68, 0xAA, 0x60)
        xc = x.final()
        assert space.alloc(rom, f"bank{bank}", xc) == x.org
        R.patch(rom, bank, at - 1, bytes([0xA9, code, 0x85, 0xAB]), bytes([0x20, x.org & 0xFF, x.org >> 8, 0xEA]),
                "gambitize: the Armos' / coast's item")
        _kept["ac"].append((bank, x.labels["ac_x"] + 1))
    c = R.find(rom, 1, TAKE_TEST, "gambitize: the take test")
    R.patch(rom, 1, c, TAKE_TEST, bytes([0x20, t["tt"] & 0xFF, t["tt"] >> 8, 0x90, 0x12, 0xEA, 0xEA, 0xEA]),
            "gambitize: the take test")
    return t


_Q = {}
_kept = {}


def reserve(rom: bytearray) -> None:
    """The two quotes (before quotes.finish)."""
    from . import quotes
    from .trade import wrap
    _Q["old"] = quotes.add(rom, wrap(OLD_QUOTE), "bank1q")
    _Q["shop"] = quotes.add(rom, wrap(SHOP_QUOTE), "bank1q")
    _Q["hc"] = quotes.add(rom, wrap(HC_QUOTE), "bank1q")


def wram(rom: bytearray, gt) -> None:
    """TakeItem's start (WRAM; bank 1's copy: LDX #8 / STX $0602) -> JSR GT ("wram2"): bank 8's GTAKE (A the item),
    then the game's two. The WRAM copy run to $7FFF (z1rpg.mapv's, if it has not)."""
    from .gate import GATE
    from . import mapv
    c = R.find(rom, 1, mapv.COPY[:6], "gambitize: the WRAM copy's end")
    o = R.off(1, c) + 7
    if rom[o] == 0x7F:                          # (z1rpg.mapv may have run it to $7FFF already)
        rom[o] = 0x80
    org = space.next_free(rom, "wram2")
    a = Asm(org - 0x3870)
    for bank, at in _kept.get("ac", ()):        # (the Armos' and the coast's items: DSP too)
        assert rom[R.off(bank, at) - 1] == 0xA2 and rom[R.off(bank, at)] == 0x00
        rom[R.off(bank, at)] = gt.fn("DSP")
    from . import roomext
    if roomext._kept.get("dsp_at"):             # (a room's item as Link would get it: roomext's gate call)
        o = R.off(5, roomext._kept["dsp_at"]) + 1
        assert rom[o - 1] == 0xA2 and rom[o] == 0x00
        rom[o] = gt.fn("DSP")
    L = _kept["a8"].labels                      # (bank 8's GS, GB, GX: their tables and the bomb price now)
    for region in ("bank1d", "bank1b", "bank1", "bank1q"):
        if space.left(rom, region) >= 13:
            break
    st = Asm(space.next_free(rom, region))
    st.label("st").b(0x8A, 0x48, 0x98, 0x48, 0xA2, gt.fn("GS")).abs(0x20, GATE).b(0x68, 0xA8, 0x68, 0xAA, 0x60)
    sc = st.final()
    assert space.alloc(rom, region, sc) == st.org
    from . import shopquote
    R.patch(rom, 1, shopquote._kept["gs_at"], bytes([0xEA] * 3), bytes([0x20, st.org & 0xFF, st.org >> 8]),
            "gambitize: the shops")
    # (owner 2026-12-23) the kept shops' wares and prices as the build finally set them (z1rpg.economy's spread
    # came after apply), and the seed's bomb price (Shop A's bombs) for GX's bomb packs
    from .rando import WARES as ROM_WARES, price
    kw, kp = [], []
    for d in SHOPS:
        for k in range(3):
            kw.append(rom[R.off(6, ROM_WARES + 3 * (d - 0x10) + k)])
            kp.append(rom[R.off(6, ROM_WARES + 3 * (d - 0x10) + k + 0x3C)])
    R.put(rom, 8, L["k_w"], bytes(kw))
    R.put(rom, 8, L["k_p"], bytes(kp))
    bp = next((p for w, p in zip(kw, kp) if w & 0x3F == BOMBS), min(255, price(BOMBS)))
    o = R.off(8, L["gx_bp"]) + 1
    assert rom[o] == 0x00 and rom[o - 1] == 0xA9
    rom[o] = bp
    a.label("GT").abs(0x8C, GT_Y).b(0xA2, gt.fn("GTAKE")).abs(0x20, GATE).abs(0xAC, GT_Y)   # (Y kept: TakeItem's)
    a.b(0xA2, 0x08).abs(0x8E, 0x0602).b(0x60)
    code = a.final()
    assert space.alloc(rom, "wram2", code) == org
    c = R.find(rom, 1, TAKE_START, "gambitize: TakeItem's start")
    R.patch(rom, 1, c, TAKE_START[:5], bytes([0x20, a.labels["GT"] & 0xFF, a.labels["GT"] >> 8, 0xEA, 0xEA]),
            "gambitize: TakeItem's start")


def spoiler(g: dict) -> str:
    from .rando import name
    from .economy import screen_name as O_name
    nm = lambda c: "BLUE POTION" if c == POTION else name(c)
    lines = ["", "Gambitomize (RPG off):", "  Old men (take one):"]
    from .dshuffle import label as _lb
    for (lv, rm, x, y), hc in zip(g["men"], g.get("hc") or [False] * len(g["men"])):
        lines.append(f"    Level {_lb(lv)}, room ${rm:02X}: {nm(x)} or {nm(y)}" + (" (costs a heart container)" if hc else ""))
    if g.get("muggers"):
        lines.append("  Hint men made muggers: " + ", ".join(f"Level {_lb(lv)} room ${rm:02X}" for lv, rm in g["muggers"]))
    lines.append("  Gambitomized shops (buy one):")
    for s, three in sorted(g["gshops"].items()):
        lines.append(f"    {O_name(s)}: " + ", ".join(f"{nm(c)} ({p})" for c, p in zip(three, g["gprices"][s])))
    lines.append("  Kept shops: " + ", ".join(f"Shop {'ABCD'[k - 0x1D]} at {O_name(s)}"
                                              for s, k in sorted(g["keep"].items(), key=lambda x: x[1])))
    lines.append("  Shop swaps (sold once):")
    for (d, slot), c in sorted(g["swaps"].items()):
        lines.append(f"    Shop {'ABCD'[d - 0x1D]} slot {slot + 1}: {nm(c)}")
    return "\n".join(lines) + "\n"
