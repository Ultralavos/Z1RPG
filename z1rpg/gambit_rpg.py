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
RANK.update({c: -1 for c in range(0x35, 0x3C)})     # (the test branch: z1rpg.relics' codes, RPG on - the logic's weakest)
LINES = dict(G.LINES)                   # (with z1rpg.gambitize's "relic" cards' line)
DECK_MIN, DECK_MAX = 18, 26
STAT_MEN = []                           # (z1rpg.build) the stat old men this build: [(level, room, (three boosts))]
MUGGERS = []                            # (z1rpg.build) the muggers whose stats carry items: [(level, room, (three
                                        # stats), their number among the muggers - z1rpg.statmen's MUGA)]


MUG_N = [0]                             # (how many muggers in all: z1rpg.statmen's MUGA runs over them)


def item_muggers(dp, ch) -> list:
    """The item muggers (z1rpg.secondq's ITEM_MUGGERS: their stats and amounts) where the plan put them."""
    from . import secondq
    keys = set(secondq.ITEM_MUGGERS)
    return [(n, c, st, k) for k, (n, c, st, am) in enumerate(ch["statmen"].get("muggers", ())) if (st, am) in keys]


def rank(c) -> int:
    return RANK[QUEST] if isinstance(c, tuple) else RANK.get(c, 99)


def weakest(codes):
    return min(codes, key=rank)


def line(c):
    return None if isinstance(c, tuple) else LINES.get(c)


def _clash(c, got) -> bool:
    """Never two of one upgrade line - nor two quest items (one quest item a room or screen: z1rpg.trade's TQ)."""
    return any(c == g or (line(c) and line(c) == line(g)) or (isinstance(c, tuple) and isinstance(g, tuple))
               for g in got)


def pool_of(game) -> list:
    from . import secondq                       # (owner 2026-12-23, the 2Q levels: Shop D's bait stays - not dealt)
    q2 = bool(secondq.GAMBIT_RPG)
    return [game.items[sp] for sp in game.majors if not (q2 and sp == ("shop", 0x20, 2))]


def deck_spots(game) -> list:
    return [sp for sp in game.majors if sp[0] != "shop"]


def deal(game, rng, items0: dict, shuffle: bool = True) -> dict:
    pool = pool_of(game)
    spots = deck_spots(game)
    from . import relics                        # (the test branch: the Relics flag - the deck's up to 2 first, then
    dealer = relics.Dealer(rng) if relics.ON else None      #  the old men's and the shops' "relic" cards)
    if dealer:
        relics.names_prices()
    deck_relics = [c for c in ([dealer.take("deck") for _ in range(relics.DECK_MAX)] if dealer and shuffle else [])
                   if c is not None]
    if dealer:
        dealer.dealt.clear()
    pool_r = pool + list(relics.CARDS if dealer else ())
    plain = [c for c in pool if not isinstance(c, tuple) and line(c) is None]
    if shuffle:
        n = rng.randint(DECK_MIN, min(DECK_MAX, len(pool)))
        cards = [pool[i] for i in rng.sample(range(len(pool)), n)]
        rl = deck_relics[:max(0, len(spots) - len(cards))]     # (relics before the blue potions)
        for c in deck_relics[len(rl):]:
            dealer.used.discard(relics.key_of(c))
        deck_relics = rl
        cards += rl + [POTION] * (len(spots) - len(cards) - len(rl))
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
    every = list(STAT_MEN) + [(lv, rm, st) for lv, rm, st, _k in MUGGERS]     # (the item muggers deal too)
    counts = [rng.randint(1, 3) for _ in every]
    while sum(counts) > len(pool):              # (more than the pool: fewer, at random)
        k = rng.choice([i for i, c in enumerate(counts) if c > 1])
        counts[k] -= 1
    for _ in range(500):
        left = [pool_r[i] for i in rng.sample(range(len(pool_r)), sum(counts))]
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
    if dealer:
        given = [relics.resolve(got, dealer, "old man", f"the old man in level {lv} room ${rm:02X}",
                                lambda: rng.choice(plain)) for (lv, rm, _o), got in zip(every, given)]
    men = []
    for (lv, rm, offer), got in zip(every, given):
        slots = sorted(rng.sample(range(3), len(got)))
        wares = [("stat", s) for s in offer]
        for slot, c in zip(slots, got):
            wares[slot] = c
        men.append((lv, rm, tuple(offer), wares))
    imug = [m + (k,) for m, (_l, _r, _s, k) in zip(men[len(STAT_MEN):], MUGGERS)]   # (lv, rm, stats, wares, number)
    men = men[:len(STAT_MEN)]
    # the shops (Shop D and one each of A-C kept; the rest three cards, no two of one line)
    dests = game.dests
    shop_screens = [s for s in game.entrances if dests[s] in G.SHOPS]
    keep = G.keep_map(game, rng)

    def three():
        idx = list(range(len(pool_r)))
        rng.shuffle(idx)
        got = []
        for i in idx:
            if not _clash(pool_r[i], got):
                got.append(pool_r[i])
            if len(got) == 3:
                break
        return got
    gshops = {s: three() for s in shop_screens if s not in keep}
    if dealer:
        for s_ in sorted(gshops):
            gshops[s_] = relics.resolve(gshops[s_], dealer, "shop", f"the shop on screen ${s_:02X}",
                                        lambda: rng.choice([c for c in plain if c not in gshops[s_]]))
    # the kept shops' four swaps (as with RPG off)
    slots = [(0x1F, 0), (0x20, 1), (0x1D, 2), (0x1E, 2)]   # (z1rpg.trade's pool slots: sold once already)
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
    if dealer:
        for sp, c in sorted(deck.items(), key=str):
            if relics.is_relic(c):
                dealer.dealt.insert(0, (f"the deck: {relics._spot(sp)}", relics.key_of(c)))
    from .rando import price
    from .economy import SHOP_SPREAD
    gprices = {s: [max(1, min(255, round(price(c) * rng.uniform(1 - SHOP_SPREAD, 1 + SHOP_SPREAD)))) for c in t]
               for s, t in sorted(gshops.items())}
    return {"rpg": True, "deck": deck, "men": men, "gshops": gshops, "swaps": swaps, "keep": keep,
            "gprices": gprices, "imug": imug, "mug_n": MUG_N[0], "relics": list(dealer.dealt) if dealer else []}


def logic_items(g: dict) -> dict:
    items = dict(g["deck"])
    for lv, rm, _offer, wares in g["men"]:
        if all(not (isinstance(w, tuple) and w[0] == "stat") for w in wares):
            items[("oldman", lv, rm)] = weakest(wares)      # (a boost left: the logic takes the boost - nothing)
    for lv, rm, _st, wares, _k in g.get("imug", ()):
        if all(not (isinstance(w, tuple) and w[0] == "stat") for w in wares):
            items[("oldman", lv, rm)] = weakest(wares)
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
            from . import secondq
            for sp in [sp for sp in items if sp[0] == "shop" and shuffle
                       and not (secondq.GAMBIT_RPG and sp == ("shop", 0x20, 2))]:   # (2Q: Shop D's bait stays)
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
    if g.get("imug"):
        lines.append("  Item muggers (each column costs its stat):")
        from .dshuffle import label as _lb
        for lv, rm, st, wares, _k in g["imug"]:
            lines.append(f"    Level {_lb(lv)}, room ${rm:02X}: " + ", ".join(
                f"-{SN[s_]}" + ("" if isinstance(w, tuple) and w[0] == "stat" else f" {nm(w)}") for s_, w in zip(st, wares)))
    lines.append("  Gambitomized shops (buy one):")
    for s, t in sorted(g["gshops"].items()):
        lines.append(f"    {O_name(s)}: " + ", ".join(f"{nm(c)} ({p})" for c, p in zip(t, g["gprices"][s])))
    lines.append("  Kept shops: " + ", ".join(f"Shop {'ABCD'[k - 0x1D]} at {O_name(s)}"
                                              for s, k in sorted(g["keep"].items(), key=lambda x: x[1])))
    lines.append("  Shop swaps (sold once):")
    for (d, slot), c in sorted(g["swaps"].items()):
        lines.append(f"    Shop {'ABCD'[d - 0x1D]} slot {slot + 1}: {nm(c)}")
    return "\n".join(lines) + "\n"


# ---- the game (RPG on) ----------------------------------------------------------------------------------------------
CUR = None                              # (z1rpg.build's _build: the plan's deal while the game is built)
TEXT = ["THANK YOU FOR RESCUING", "ME! CHOOSE WISELY!"]   # (owner 2026-12-23: the old men's words)
ITEM_MUG_TEXT = ["THIS IS GONNA COST YOU,", "BUDDY!"]       # (owner 2026-12-23: the 2Q item muggers')
GM, GR_C = 0x0172, 0x0173               # RAM (the stack page's bottom, past z1rpg.statmen's PST): the stat old man's
                                        # number (CHOICE's Y); the item taken
GT_G, GT_S = 0x0174, 0x0175             # (this cave a gambitomized shop; the purchase a swapped slot's)
ONE_OFFS = {0x0A: 0x065A, 0x0C: 0x0660, 0x0D: 0x0663, 0x05: 0x065C, 0x11: 0x0661, 0x0B: 0x0664, 0x14: 0x0665,
            0x15: 0x0666, 0x1C: 0x0676}
TOPS = {0x08: (0x0659, 2), 0x09: (0x0659, 2), 0x12: (0x0662, 2), 0x13: (0x0662, 2), 0x06: (0x065B, 2),
        0x07: (0x065B, 2)}


def ware(w) -> int:
    """A stat old man's ware: an item's code (a quest item: the quest reward ware), a boost's $25 + its stat."""
    from .statmen import FIRST_ITEM
    from .trade import QREWARD
    if isinstance(w, tuple) and w[0] == "stat":
        return FIRST_ITEM + w[1]
    return QREWARD if isinstance(w, tuple) else w


def men_wares() -> dict:
    """{(level, room): [three wares]} of the deal (z1rpg.statmen's tables): the stat old men's and item muggers'."""
    out = {(lv, rm): [ware(w) for w in wares] for lv, rm, _o, wares in (CUR or {}).get("men", ())}
    out.update({(lv, rm): [ware(w) for w in wares] for lv, rm, _s, wares, _k in (CUR or {}).get("imug", ())})
    return out


def quest_places() -> list:
    """(level, room or screen, quest item) of the old men's and gambitomized shops' quest items (z1rpg.trade's TQ)."""
    out = []
    for lv, rm, _o, wares in (CUR or {}).get("men", ()):
        out += [(lv, rm, w[1]) for w in wares if isinstance(w, tuple) and w[0] != "stat"]
    for lv, rm, _s, wares, _k in (CUR or {}).get("imug", ()):
        out += [(lv, rm, w[1]) for w in wares if isinstance(w, tuple) and w[0] != "stat"]
    for s, t in (CUR or {}).get("gshops", {}).items():
        out += [(0, s, c[1]) for c in t if isinstance(c, tuple)]
    return out


def routine(a) -> None:
    """GTR (bank 8; stick's TAKE calls it first, A the item -> the item given): an item Link has at its top (gr_chk)
    - in a stat old man's room the boost it replaced, in a gambitomized shop a bomb pack, a kept shop's own as it
    is, elsewhere a blue potion; else as it is, with the rods' bits and the sword's tier (TAKE's, moved here).
    GSR (bank 8, a shop's InitCave before its wares are copied): the shops (shops)."""
    a.label("GTR")
    if not CUR:
        a.b(0x60)
        a.label("GSR").b(0x60)
        a.label("GTD").b(0x60)
        a.label("PRW").b(0x60)
        return
    from .gate import ARG
    from .stick import TIER, WAND, BASES, WSEL
    from .redbomb import RED
    from .gambitize import BOMBS
    men = CUR["men"]
    a.b(0xBA).abs(0xBD, ARG).abs(0x8D, GR_C)
    imug = CUR.get("imug") or []
    if imug:                                    # (an item mugger's item - its column's stat lost first: stats' mug)
        from .stats import MUGR, MUGA
        a.b(0xA5, 0x10).br(0xF0, "gm_x").abs(0xAD, 0x0350).b(0xC9, 0x6B).br(0xD0, "gm_x")
        a.abs(0xAD, MUGR).b(0xC5, 0xEB).br(0xD0, "gm_x")
        a.abs(0xAD, GR_C).b(0xC9, 0x3E).br(0xF0, "gm_i").b(0xC9, 0x25).br(0xB0, "gm_x")
        a.label("gm_i").abs(0xAC, MUGA).b(0xC0, max(1, CUR.get("mug_n", 0))).br(0xB0, "gm_x")
        for k in range(3):
            a.abs(0xB9, f"gm_w{k}").abs(0xCD, GR_C).br(0xD0, f"gm_n{k}")
            a.abs(0xB9, f"gm_s{k}").b(0xA8).abs(0x20, "mug").abs(0x4C, "gm_x")
            a.label(f"gm_n{k}")
        a.label("gm_x").abs(0xAD, GR_C)
    a.abs(0x20, "gr_chk").br(0xB0, "gr_top")
    # as it is: the rods' bits and the sword's tier (z1rpg.stick's TAKE's, moved here with gambitomize)
    a.label("gr_r").abs(0xAD, GR_C).b(0xA2, 0x02, 0xC9, FIRE_ROD).br(0xF0, "gr_rod").b(0xCA, 0xC9, ICE_ROD).br(0xD0, "gr_sw")
    a.label("gr_rod").b(0x8A).abs(0x0D, WAND).abs(0x8D, WAND).abs(0xAD, WSEL).br(0xD0, "gr_x").abs(0x8E, WSEL).b(0x60)
    a.label("gr_sw").b(0xC9, 0x04).br(0xB0, "gr_x").b(0xC9, 0x01).br(0x90, "gr_x")
    a.abs(0xAD, TIER).b(0xC9, len(BASES) - 1).br(0xB0, "gr_x").abs(0xEE, TIER)
    a.label("gr_x").b(0x60)
    # at the top: where is he?
    a.label("gr_top").b(0xA5, 0x10).br(0xF0, "gr_ow").abs(0xAD, 0x0350).b(0xC9, 0x6B).br(0xD0, "gr_pot")
    a.abs(0xAC, GM).b(0xC0, len(men)).br(0xB0, "gr_pot")                        # (a stat old man: his boost)
    for k in range(3):
        a.abs(0xB9, f"gr_w{k}").abs(0xCD, GR_C).br(0xD0, f"gr_m{k}").abs(0xB9, f"gr_f{k}").br(0xD0, "gr_set")
        a.label(f"gr_m{k}")
    a.abs(0x4C, "gr_pot")
    a.label("gr_ow").abs(0xAD, 0x0350).b(0xC9, 0x77).br(0x90, "gr_pot").b(0xC9, 0x7B).br(0xB0, "gr_pot")
    a.abs(0xAD, GT_G).br(0xF0, "gr_r").b(0xA9, BOMBS).br(0xF0, "gr_set")       # (a kept shop's own: as it is)
    a.label("gr_pot").b(0xA9, POTION)
    a.label("gr_set").b(0xBA).abs(0x9D, ARG).b(0x60)
    # gr_chk (A the item; X kept): C set - Link has it at its top (Y and $00-$01 lost)
    a.label("gr_chk")
    from . import relics as _rl
    if _rl.ON:                                  # (the test branch: a relic owned, or 3 held: as one he has)
        a.abs(0x20, "rl_fb").br(0x90, "gc_rl").b(0x60)
        a.label("gc_rl")
    a.b(0xC9, 0x01).br(0x90, "gc_l").b(0xC9, 0x04).br(0xB0, "gc_l")
    a.abs(0xAD, TIER).b(0xC9, len(BASES) - 1).b(0x60)                          # (a sword: C set at the top)
    a.label("gc_l")
    for code, (addr, top) in sorted(TOPS.items()):
        a.b(0xC9, code).br(0xD0, f"gc_n{code}").abs(0xAD, addr).b(0xC9, top, 0x60)
        a.label(f"gc_n{code}")
    a.b(0xC9, 0x1D).br(0xF0, "gc_bm").b(0xC9, 0x1E).br(0xD0, "gc_rd")
    a.label("gc_bm").abs(0xAD, 0x0675).abs(0x4C, "gc_z")
    a.label("gc_rd").b(0xC9, ICE_ROD).br(0xD0, "gc_fr").abs(0xAD, WAND).b(0x29, 0x01).abs(0x4C, "gc_z")
    a.label("gc_fr").b(0xC9, FIRE_ROD).br(0xD0, "gc_rb").abs(0xAD, WAND).b(0x29, 0x02).abs(0x4C, "gc_z")
    a.label("gc_rb").b(0xC9, RED_BOMBS).br(0xD0, "gc_o").abs(0xAD, RED).abs(0x4C, "gc_z")
    a.label("gc_o").b(0xA0, len(ONE_OFFS) - 1)
    a.label("gc_ol").abs(0xD9, "gr_oc").br(0xF0, "gc_of").b(0x88).br(0x10, "gc_ol").b(0x18, 0x60)   # (none: no)
    a.label("gc_of").abs(0xB9, "gr_lo").b(0x85, 0x00).abs(0xB9, "gr_hi").b(0x85, 0x01, 0xA0, 0x00, 0xB1, 0x00)
    a.label("gc_z").b(0x18).br(0xF0, "gc_zr").b(0x38)                          # (not 0: he has it)
    a.label("gc_zr").b(0x60)
    a.label("gr_oc").b(*sorted(ONE_OFFS))
    a.label("gr_lo").b(*[ONE_OFFS[c] & 0xFF for c in sorted(ONE_OFFS)])
    a.label("gr_hi").b(*[ONE_OFFS[c] >> 8 for c in sorted(ONE_OFFS)])
    from .statmen import FIRST_ITEM
    for k in range(3):
        a.label(f"gr_w{k}").b(*[ware(m[3][k]) for m in men])
        a.label(f"gr_f{k}").b(*[0 if (isinstance(m[3][k], tuple) and m[3][k][0] == "stat") else FIRST_ITEM + m[2][k]
                                for m in men])
    n = max(1, CUR.get("mug_n", 0))
    byk = {k_: (st, wares) for _l, _r, st, wares, k_ in CUR.get("imug") or []}
    for k in range(3):                          # (by the mugger's number: his column's ware (0: none) and stat)
        a.label(f"gm_w{k}").b(*[ware(byk[i][1][k]) if i in byk else 0 for i in range(n)])
        a.label(f"gm_s{k}").b(*[byk[i][0][k] if i in byk else 0 for i in range(n)])
    shops(a)
    prices(a)


def shops(a) -> None:
    """GSR (a shop's InitCave, before its wares are copied - z1rpg.shopquote's SQ through a bank 1 stub): the shop
    kind's own wares and prices into the cave table's RAM copy (a gambitomized one of the kind may have changed it),
    then a gambitomized shop's three (its quote, the take-one flag; GT_G 1) - each item Link has at its top a bomb
    pack at the seed's bomb price, a kept shop's swapped slots the same (bought: z1rpg.trade's pool slots)."""
    from .gambitize import CAVE_WARES, CAVE_PRICES, BOMBS
    from .trade import PERSON0
    g = CUR
    gs = sorted(g["gshops"])
    # (owner 2026-12-23) Link never sees an item he has: a stat old man's at the top shows the boost it replaced; the
    # deck's caves' (the sword caves, the letter cave and the trades) a blue potion
    men = g["men"]
    a.label("gs_r0").b(0x60)
    a.label("GSR").abs(0xAD, 0x0350).b(0xA4, 0x10).br(0xD0, "gs_lv").abs(0x4C, "gs_ow")
    a.label("gs_lv").b(0xC9, 0x6B).br(0xD0, "gs_r0")
    if g.get("imug"):                           # (an item mugger: an item Link has - his column the stat alone)
        from .stats import MUGR, MUGA
        a.abs(0xAD, MUGR).b(0xC5, 0xEB).br(0xD0, "gs_nm").b(0xA2, 0x03)
        for k in range(3):
            a.abs(0xAC, MUGA).abs(0xB9, f"gm_w{k}").br(0xF0, f"gs_q{k}")
            a.abs(0xBD, 0x6A7E + k).b(0x29, 0x3F).abs(0x20, "gr_chk").br(0x90, f"gs_q{k}")
            a.abs(0xBD, 0x6A7E + k).b(0x29, 0xC0, 0x85, 0x00).abs(0xAC, MUGA).abs(0xB9, f"gm_s{k}")
            a.b(0x18, 0x69, 0x25, 0x05, 0x00).abs(0x9D, 0x6A7E + k)
            a.label(f"gs_q{k}")
        a.b(0x60)
        a.label("gs_nm").abs(0xAD, 0x0350)
    a.abs(0xAC, GM).b(0xC0, len(men)).br(0x90, "gs_sm").b(0x60)                # (not a stat old man: none)
    a.label("gs_sm").b(0xA2, 0x03)                                             # (cave 1: X 3)
    for k in range(3):
        a.abs(0xAC, GM).abs(0xB9, f"gr_f{k}").br(0xF0, f"gs_m{k}")              # (a boost there: as it is)
        a.abs(0xBD, 0x6A7E + k).b(0x29, 0x3F).abs(0x20, "gr_chk").br(0x90, f"gs_m{k}")
        a.abs(0xBD, 0x6A7E + k).b(0x29, 0xC0, 0x85, 0x00).abs(0xAC, GM).abs(0xB9, f"gr_f{k}").b(0x05, 0x00)
        a.abs(0x9D, 0x6A7E + k)                 # (its flags kept: the take-one $40)
        a.label(f"gs_m{k}")
    a.b(0x60)
    a.label("gs_ow")
    from .gambitize import MAGICAL_CAVE, WHITE_CAVE, LETTER_CAVE
    for per in sorted(PERSON0 + d - 0x10 for d in (0x10, WHITE_CAVE, MAGICAL_CAVE, LETTER_CAVE)):
        a.b(0xC9, per).br(0xF0, "gs_v")
    a.b(0xC9, 0x77).br(0x90, "gs_x").b(0xC9, 0x7B).br(0x90, "gs_s")
    a.label("gs_x").b(0x60)
    a.label("gs_v").b(0x38, 0xE9, PERSON0, 0x85, 0x00, 0x0A, 0x18, 0x65, 0x00, 0xAA)   # X = 3 x the cave
    for k in range(3):
        a.abs(0xBD, CAVE_WARES + k).b(0x29, 0x3F).abs(0x20, "gr_chk").br(0x90, f"gs_vn{k}")
        a.abs(0xBD, CAVE_WARES + k).b(0x29, 0xC0, 0x09, POTION).abs(0x9D, CAVE_WARES + k)
        a.label(f"gs_vn{k}")
    a.b(0x60)
    # GTD (the gate's; a room's item as the game sets it - z1rpg.roomext - and the Armos' and the coast's): at the
    # top a blue potion (Y kept)
    a.label("GTD").b(0x98, 0x48, 0xBA).abs(0xBD, 0x0105).abs(0x20, "gr_chk").br(0x90, "gd_x")
    a.b(0xBA, 0xA9, POTION).abs(0x9D, 0x0105)
    a.label("gd_x").b(0x68, 0xA8, 0x60)
    a.label("gs_s").b(0xA9, 0x00).abs(0x8D, GT_G)
    a.abs(0xAD, 0x0350).b(0x38, 0xE9, PERSON0, 0x85, 0x00, 0x0A, 0x18, 0x65, 0x00, 0xAA)     # X = 3 x the cave
    a.abs(0xAD, 0x0350).b(0x38, 0xE9, 0x77, 0x85, 0x00, 0x0A, 0x18, 0x65, 0x00, 0xA8)        # Y = 3 x the kind
    a.b(0xA9, 0x03, 0x85, 0x01)
    a.label("gs_k").abs(0xB9, "gs_kw").abs(0x9D, CAVE_WARES).abs(0xB9, "gs_kp").abs(0x9D, CAVE_PRICES)
    a.b(0xE8, 0xC8, 0xC6, 0x01).br(0xD0, "gs_k").b(0xCA, 0xCA, 0xCA)
    for k, (d, slot) in enumerate(sorted(g["swaps"])):      # (a kept shop's swapped slot: at the top, bombs)
        a.abs(0xAD, 0x0350).b(0xC9, PERSON0 + d - 0x10).br(0xD0, f"gs_sw{k}").abs(0x20, f"gx{slot}")
        a.label(f"gs_sw{k}")
    a.b(0xA0, len(gs) - 1)
    a.label("gs_l").abs(0xB9, "gs_scr").b(0xC5, 0xEB).br(0xF0, "gs_g").b(0x88).br(0x10, "gs_l").b(0x60)
    # (owner 2026-12-27 bug: bought again) the screen's taken bit set (one bought): no shopkeeper, no wares - as a
    # take-any cave's InitCave does (a shop's kind never checks it)
    a.label("gs_g").b(0x98, 0x48, 0xA4, 0xEB).abs(0xB9, 0x067F).b(0x29, 0x10).br(0xF0, "gs_go")
    a.b(0x68, 0xA9, 0x00).abs(0x8D, 0x0350).b(0x85, 0xAC, 0x60)
    a.label("gs_go").b(0x68, 0xA8).abs(0xEE, GT_G)
    for k in range(3):
        a.abs(0xBD, CAVE_WARES + k).b(0x29, 0xC0).abs(0x19, f"gs_w{k}")
        if k == 2:
            a.b(0x09, 0x40)
        a.abs(0x9D, CAVE_WARES + k).abs(0xB9, f"gs_p{k}").abs(0x9D, CAVE_PRICES + k)
    for k in range(3):
        a.abs(0x20, f"gx{k}")
    a.label("gs_q").b(0xA9, 2 * _Q.get("shop", 0)).abs(0x8D, 0x0415).b(0x60)
    for k in range(3):                          # gx<k>: slot k (X: 3 x the cave; X kept, Y lost)
        a.label(f"gx{k}").abs(0xBD, CAVE_WARES + k).b(0x29, 0x3F).abs(0x20, "gr_chk").br(0x90, f"gx_n{k}")
        a.abs(0xBD, CAVE_WARES + k).b(0x29, 0xC0).b(0x09, BOMBS).abs(0x9D, CAVE_WARES + k)
        a.label(f"gx_bp{k}").b(0xA9, 0x00).abs(0x9D, CAVE_PRICES + k)           # (the bomb price: finish sets it)
        a.label(f"gx_n{k}").b(0x60)
    a.label("gs_scr").b(*gs)
    for k in range(3):
        a.label(f"gs_w{k}").b(*[ware(g["gshops"][s][k]) for s in gs])
        a.label(f"gs_p{k}").b(*[g["gprices"][s][k] for s in gs])
    a.label("gs_kw").b(*([0] * 12))             # (finish: the kinds' wares and prices as the build set them)
    a.label("gs_kp").b(*([0] * 12))


_Q = {}
LABELS = {}                             # (z1rpg.build: bank 8's labels once stats.build is done)


def reserve(rom) -> None:
    """The gambitomized shops' words (before z1rpg.quotes.finish and bank 8's code)."""
    from . import quotes
    _Q.clear()
    if CUR:
        _Q["shop"] = quotes.add(rom, [G.SHOP_QUOTE])


def hook(rom) -> None:
    """z1rpg.shopquote's placeholder (after InitCave's STA $0415) -> a bank 1 stub: GSR through the gate."""
    if not CUR:
        return
    from . import shopquote, space
    from .asm import Asm
    from .gate import GATE
    from .stats import ROUTINES
    for region in ("bank1d", "bank1b", "bank1q", "bank1"):
        if space.left(rom, region) >= 13:
            break
    a = Asm(space.next_free(rom, region))
    a.label("st").b(0x8A, 0x48, 0x98, 0x48, 0xA2, ROUTINES.index("GSR")).abs(0x20, GATE).b(0x68, 0xA8, 0x68, 0xAA, 0x60)
    code = a.final()
    assert space.alloc(rom, region, code) == a.org
    from . import rom as R
    R.patch(rom, 1, shopquote._kept["gs_at"], b"\xea\xea\xea", bytes([0x20, a.org & 0xFF, a.org >> 8]),
            "gambit_rpg: the shops")


def finish(rom) -> None:
    """The kinds' wares and prices as the build finally set them (z1rpg.economy came after bank 8), the bomb price."""
    if not CUR:
        return
    from . import rom as R
    from .rando import WARES as ROM_WARES, price
    kw, kp = [], []
    for d in G.SHOPS:
        for k in range(3):
            kw.append(rom[R.off(6, ROM_WARES + 3 * (d - 0x10) + k)])
            kp.append(rom[R.off(6, ROM_WARES + 3 * (d - 0x10) + k + 0x3C)])
    R.put(rom, 8, LABELS["gs_kw"], bytes(kw))
    R.put(rom, 8, LABELS["gs_kp"], bytes(kp))
    bp = next((p for w, p in zip(kw, kp) if w & 0x3F == G.BOMBS), min(255, price(G.BOMBS)))
    for k in range(3):
        o = R.off(8, LABELS[f"gx_bp{k}"]) + 1
        assert rom[o - 1] == 0xA9
        rom[o] = bp


def display_hooks(rom, src) -> None:
    """(owner 2026-12-23) The Armos' and the coast's items through GTD (bank 4 / 5 stubs), and z1rpg.roomext's gate
    call (a room's item) set to GTD."""
    if not CUR:
        return
    from . import rom as R, space, roomext
    from .asm import Asm
    from .gate import GATE
    from .stats import ROUTINES
    from .rando import armos_hook, coast_hook
    fn = ROUTINES.index("GTD")
    for bank, at in ((4, armos_hook(src)), (5, coast_hook(src))):
        code = rom[R.off(bank, at)]
        x = Asm(space.next_free(rom, f"bank{bank}"))
        x.label("ac").b(0x8A, 0x48, 0xA9, code, 0xA2, fn).abs(0x20, GATE).b(0x85, 0xAB, 0x68, 0xAA, 0x60)
        xc = x.final()
        assert space.alloc(rom, f"bank{bank}", xc) == x.org
        R.patch(rom, bank, at - 1, bytes([0xA9, code, 0x85, 0xAB]), bytes([0x20, x.org & 0xFF, x.org >> 8, 0xEA]),
                "gambit_rpg: the Armos' / coast's item")
    if roomext._kept.get("dsp_at"):
        o = R.off(5, roomext._kept["dsp_at"]) + 1
        assert rom[o - 1] == 0xA2 and rom[o] == 0x00
        rom[o] = fn


def prices(a) -> None:
    """PRW (bank 8; the cave's price row, a column's price just written - bank 1 $87D4 through a stub): an item
    mugger's column with an item shows the stat it costs, "-HP" and so on, in place of the amount."""
    a.label("PRW")
    if not (CUR and CUR.get("imug")):
        a.b(0x60)
        return
    from .stats import MUGR, MUGA
    from .trade import CHARS
    from .statmen import NAMES
    a.b(0xA5, 0x10).br(0xF0, "pw_x").abs(0xAD, 0x0350).b(0xC9, 0x6B).br(0xD0, "pw_x")
    a.abs(0xAD, MUGR).b(0xC5, 0xEB).br(0xD0, "pw_x")
    a.abs(0xAE, 0x042E).abs(0xBD, 0x0422).b(0x29, 0x3F, 0xC9, 0x3E).br(0xF0, "pw_i").b(0xC9, 0x25).br(0xB0, "pw_x")
    a.label("pw_i").abs(0xAC, MUGA)
    for k in range(3):                          # (the column's stat: gm_s<k>[his number])
        a.b(0xE0, k).br(0xD0, f"pw_n{k}").abs(0xB9, f"gm_s{k}").abs(0x4C, "pw_s")
        a.label(f"pw_n{k}")
    a.label("pw_x").b(0x60)
    a.label("pw_s").b(0xAA).abs(0xAC, 0x042F).b(0xA9, 0x62).abs(0x99, 0x0307)
    a.abs(0xBD, "pw_a").abs(0x99, 0x0308).abs(0xBD, "pw_b").abs(0x99, 0x0309).b(0x60)
    a.label("pw_a").b(*[CHARS[n[0]] for n in NAMES])
    a.label("pw_b").b(*[CHARS[n[1]] for n in NAMES])


def price_hook(rom) -> None:
    """Bank 1 $87D4 (the price row: LDA $03 / STA $0309,Y - a column's ones) -> a stub: that, then PRW."""
    if not (CUR and CUR.get("imug")):
        return
    from . import rom as R, space
    from .asm import Asm
    from .gate import GATE
    from .stats import ROUTINES
    old = bytes.fromhex("a50399090 3".replace(" ", ""))
    c = R.find(rom, 1, bytes.fromhex("a5039909 03ad2f04".replace(" ", "")), "gambit_rpg: the price row")
    for region in ("bank1d", "bank1b", "bank1q", "bank1"):
        if space.left(rom, region) >= 11:
            break
    x = Asm(space.next_free(rom, region))
    x.label("pr").b(0xA5, 0x03).abs(0x99, 0x0309).b(0xA2, ROUTINES.index("PRW")).abs(0x20, GATE).b(0x60)
    xc = x.final()
    assert space.alloc(rom, region, xc) == x.org
    R.patch(rom, 1, c, old, bytes([0x20, x.org & 0xFF, x.org >> 8, 0xEA, 0xEA]), "gambit_rpg: the price row")
