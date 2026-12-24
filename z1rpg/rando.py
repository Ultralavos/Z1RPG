"""The randomizer (owner 2026-12-14). Options (build's --overworld, --majors, --mapcomp, --hearts):

  overworld  yes / no: every overworld entrance (caves, shops, levels) shuffled among the screens - but the Armos'
             at C5, D5, E15, D14 and B13 and the any roads (B14, C4, E10, H10), which stay. A screen keeps its way
             in (a bomb wall, a bush to burn, a rock, a lake ...); what is behind it moves. The trades, the take-any
             caves and the pool shops follow theirs (z1rpg.trade's WHERE).
  majors     yes / no: every major item changes places with another (POOL_ITEMS' spots: the levels' items, the
             caves', the trades' rewards, the Armos', the coast's heart container, the pool shop slots).
  mapcomp    no / yes / inside: yes, the 18 maps and compasses join the major items; inside, after the major
             items are dealt each level's map, then its compass, 50/50 changes places with one of the level's
             other major items.
  hearts     no / yes / inside: yes, the 8 levels' heart containers join the major items; inside, after the maps
             and compasses (or the major items), each level's heart container 50/50 changes places with one of its
             major items.

The logic (every seed beatable): from the start, Link walks the overworld (the ladder crosses water, the raft goes
north from a dock); a screen's way in needs what its secret needs (a bush a candle, a rock the power bracelet, a
lake the recorder; bomb walls bombs, which are always to be had); a level's rooms as ZORA's walk reaches them with
what Link holds (Gohma the bow and arrows, Digdogger the recorder, a hungry Goriya the bait, moats the ladder,
Ganon the bow and silver arrows; the Ice Rod with the book crosses a level's water as the ladder does, and on
the overworld the water z1rpg.rods' OW_FREEZE names); Level 9 needs the 8 triforces; a level's triforce counts once its map and compass are had, Zelda once Level 9's are
(owner 2026-12-16); the white and magical sword caves their triforce
pieces (the seed's); a trade its quest item; a pool shop slot any shop of its kind. Spots Link can't reach: their
item changes places with another spot's, at random, and the check runs again (a fresh deal after FIX_TRIES).

Gambitomizer (overworld walk, ways in) and ZORA (the level walk) do the walking: GAMBIT_PATH, or the Gambitomizer
beside this repository (it finds ZORA itself: ZORA_PATH, or beside it).
"""
import os
import sys

from . import rom as R

OPTIONS = {"overworld": False, "majors": False, "mapcomp": "no", "hearts": "no", "armos": False, "anyroads": False,
           "enemies": False}
MODES = ("no", "yes", "inside")
KEEP = "C5 D5 E15 D14 B13".split()      # (owner 2026-12-14) the Armos' entrances stay (with Shuffle Armos: shuffled, 2026-12-16)
ANY_ROADS = "B14 C4 E10 H10".split()    # (owner 2026-12-14) the any roads stay
GRID1, GRID2, LEVEL_BLOCK_DEST, WARES = 0x8700, 0x8A00, 0x8480, 0x8600
RECORDER_ROOMS, RECORDER_YS_AT = 0xA010, 0xA119   # bank 1: levels 1-8's whirlwind start rooms, drop ys
RECORDER_SCREEN_14_STORED, RECORDER_Y_DEFAULT = 29, 0x8D   # (ZORA's recorder_to_new_dungeons)
RECORDER_YS = ((frozenset({82, 92, 109, 114}), 0x5D), (frozenset({9, 16, 17, 110, 117, 118, 121}), 0x7D),
               (frozenset({10, 11, 44, 57, 60, 66, 67}), 0xAD))
NO_ITEM, PLACEHOLDER = 0x03, 0x1D       # (a level room's "no item"; z1rpg.roomext's placeholder)
SWORD, MAP, COMPASS, HEART, TRIFORCE = 0x01, 0x17, 0x16, 0x1A, 0x1B
MAPS, COMPASSES = 0x2C, 0x35            # (z1rpg.mapcomp: maps 1-9 $2C-$34, compasses $35-$3D)
PROGRESSIVE = ((0x08, 0x09), (0x12, 0x13), (0x06, 0x07), (0x1D, 0x1E))   # arrows, rings, candles, boomerangs
SWORDS = (0x01, 0x02, 0x03)
# the items that are major (a level's room or cellar holding one is a spot): equipment, quest items (QREWARD)
MAJOR = {0x01, 0x02, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x10, 0x11, 0x12, 0x13, 0x14, 0x15,
         0x1C, 0x1D, 0x1E, 0x24, 0x2B}
CAVES = (0x10, 0x12, 0x13, 0x18)        # the wood sword cave, the white and magical sword caves, the letter cave
WHITE_CAVE, MAGICAL_CAVE = 0x12, 0x13
STAY_HOME = (("cave", 0x10), ("cave", 0x13), ("cave", 0x18))   # (owner 2026-12-19: RPG off - the wood and magical
                                                                 #  swords and the letter aren't shuffled)
FIX_TRIES, DEALS = 300, 60
FIRE_ROD, ENCHANTED = 0x24, 0x125       # (the logic's held: the Fire Rod; the blue candle enchanted - no item's code)
_OW_CACHE = {}                          # (Logic: the overworld's walk graphs by its bytes)
# (owner 2026-12-14) a pool shop slot's price by what lands there
PRICES = {0x06: 60, 0x07: 60, 0x08: 80, 0x09: 80, 0x12: 225, 0x13: 225, 0x01: 225, 0x02: 225, 0x03: 225,
          0x0C: 60, 0x14: 60, 0x05: 80, 0x0D: 80, 0x1D: 75, 0x1E: 75, 0x11: 150, 0x0B: 200, 0x10: 150, 0x24: 150,
          0x0A: 100, 0x04: 50, 0x15: 50, 0x2B: 150, 0x1C: 90}
QUEST_PRICE = 50
OTHER_PRICES = {HEART: 100, "map": 30}  # (not the owner's: a heart container, a map or compass in a shop)
NAMES = {0x01: "SWORD", 0x02: "SWORD", 0x03: "SWORD", 0x04: "BAIT", 0x05: "RECORDER", 0x06: "BLUE CANDLE",
         0x07: "RED CANDLE", 0x08: "ARROWS", 0x09: "SILVER ARROWS", 0x0A: "BOW", 0x0B: "MAGIC KEY", 0x0C: "RAFT",
         0x0D: "LADDER", 0x10: "ICE ROD", 0x11: "BOOK OF MAGIC", 0x12: "BLUE RING", 0x13: "RED RING",
         0x14: "POWER BRACELET", 0x15: "LETTER", 0x1A: "HEART CONTAINER", 0x1C: "MAGIC SHIELD",
         0x1D: "BOOMERANG", 0x1E: "MAGICAL BOOMERANG", 0x24: "FIRE ROD", 0x2B: "RED BOMBS",
         0x1F: "BLUE POTION"}          # (the test branch: z1rpg.gambitize's blue potions)


def _paths():
    here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    g = os.environ.get("GAMBIT_PATH", os.path.join(here, "zelda1gambitomizer"))
    if g not in sys.path:
        sys.path.insert(0, g)


def name(item) -> str:
    from .trade import ITEM_NAMES
    if isinstance(item, tuple):
        if item[0] in ("map", "compass"):
            from .dshuffle import label
            return f"LEVEL {label(item[1])} {item[0].upper()}"
        return ITEM_NAMES[item[1]]
    return NAMES.get(item, hex(item))


def price(item) -> int:
    if isinstance(item, tuple):
        return OTHER_PRICES["map"] if item[0] in ("map", "compass") else QUEST_PRICE
    return PRICES.get(item, OTHER_PRICES.get(item, 100))


# ---- the game as built ----------------------------------------------------------------------------------------------
LAYOUT = {}                             # (z1rpg.dshuffle's random shapes: level -> grid 1-4)
STARTS = {}                             # (z1rpg.dshuffle's extra dungeon entrances: overworld screen -> its way in room)
PASS_PEOPLE = []                        # (z1rpg.dshuffle's 2Q dungeons: (level, room) of old men Link walks past)


def grid(level: int) -> int:
    if level in LAYOUT:
        from .levels import BLOCKS
        return BLOCKS[LAYOUT[level]]
    return GRID1 if level <= 6 else GRID2


def t4(level: int, room: int) -> int:
    return R.off(6, grid(level) + 4 * 0x80 + room)


def hybrid(src: bytes, out: bytes) -> bytes:
    """The clean ROM with the built game's overworld and level tables (bank 6): what ZORA and the Gambitomizer read
    (the built game's code they can't)."""
    h = bytearray(src)
    for a, n in ((0x8000, 0x14), (0x8400, 0x300), (0x8700, 0xC00), (0x9300, 0xFC * 10)):
        h[R.off(6, a):R.off(6, a) + n] = out[R.off(6, a):R.off(6, a) + n]
    # (0.106) the Armos table too (bank 4 $8CB2: seven screens, their Xs - Shuffle Armos changes it): without it the
    # logic saw the old Armos, and the cave moved to C5 under one of them had no way in
    o = R.off(4, 0x8CB2)
    h[o:o + 14] = out[o:o + 14]
    return bytes(h)


COAST_SCREEN = 0x5F                     # (owner 2026-12-14) the coast's heart container joins the major items


def coast_hook(rom) -> int:
    """The coast's item (bank 5: LDA #$1A / STA $AB - a heart container): its operand."""
    return R.find(rom, 5, bytes.fromhex("a91a85ab"), "rando: the coast's item") + 1


def armos_hook(rom) -> int:
    """The Armos' item (bank 4: LDA #$14 / STA $AB - the power bracelet): its operand."""
    return R.find(rom, 4, bytes.fromhex("a91485ab"), "rando: the Armos' item") + 1


class Game:
    """The built game (no shuffle): its spots and their items."""

    def __init__(self, src: bytes, out: bytes):
        _paths()
        from gambit import dungeons as D, overworld as O
        from zora.model.enums import RoomType
        from . import trade, roomext, dshuffle
        dshuffle.parse_exits()
        self.O = O
        self.src, self.out = src, out
        self.h = hybrid(src, out)
        self.world = dshuffle.parse_world(self.h, src)
        extra = dict(roomext.EXTRA)
        quest = {(lv, rm): n for lv, rm, n in trade.FLOOR_QUEST}

        def item_at(lv, rm):
            c = out[t4(lv, rm)] & 0x1F
            if (lv, rm) in extra:
                c = extra[(lv, rm)]
                if c == trade.QREWARD:
                    return (trade.QREWARD, quest[(lv, rm)])
            if c == MAP:
                return ("map", lv)
            if c == COMPASS:
                return ("compass", lv)
            return c
        self.items = {}                                 # spot -> item
        self.majors, self.mapcomp, self.hearts = [], [], []
        self.level_rooms = {}
        self.ladder_spots = set()                       # (owner 2026-12-15) items Link reaches across water only
        for lvo in self.world.levels:
            lv = lvo.level_num
            self.level_rooms[lv] = set(lvo.room_nums)
            self.ladder_spots |= {("room", lv, c) for c, k in dshuffle.item_reach(lvo, D).items() if k == "ladder"}
            for rm in sorted(lvo.room_nums):
                it = item_at(lv, rm)
                sp = ("room", lv, rm)
                if isinstance(it, tuple) and it[0] in ("map", "compass"):
                    self.mapcomp.append(sp)
                elif it == HEART and lv <= 8:
                    self.hearts.append(sp)
                elif isinstance(it, tuple) or it in MAJOR:
                    self.majors.append(sp)
                else:
                    continue
                self.items[sp] = it
            for st in lvo.block.staircases:
                if st.room_type == RoomType.ITEM_STAIRCASE and st.return_dest in lvo.room_nums:
                    it = item_at(lv, st.room_num)
                    sp = ("cellar", lv, st.room_num)
                    if isinstance(it, tuple) and it[0] in ("map", "compass"):     # (z1rpg.ichaos: a cellar can hold
                        self.mapcomp.append(sp)                                     #  its level's map, compass or
                    elif it == HEART and lv <= 8:                                   #  heart container)
                        self.hearts.append(sp)
                    elif isinstance(it, tuple) or it in MAJOR:
                        self.majors.append(sp)
                    else:
                        continue
                    self.items[sp] = it
        for d in CAVES:
            sp = ("cave", d)
            self.majors.append(sp)
            self.items[sp] = out[R.off(6, WARES + 3 * (d - 0x10) + 1)] & 0x3F
        for k, tr in enumerate(trade.TRADES):
            sp = ("trade", k)
            self.majors.append(sp)
            self.items[sp] = tr[4]
        sp = ("armos",)
        self.majors.append(sp)
        self.items[sp] = out[R.off(4, armos_hook(src))]
        sp = ("coast",)
        self.majors.append(sp)
        self.items[sp] = out[R.off(5, coast_hook(src))]
        dests = {s: out[R.off(6, LEVEL_BLOCK_DEST + s)] >> 2 for s in range(128)}
        sq = dict(trade.SCREEN_QUEST)
        for d, slot in trade.POOL_SLOTS:
            sp = ("shop", d, slot)
            self.majors.append(sp)
            self.items[sp] = out[R.off(6, WARES + 3 * (d - 0x10) + slot)] & 0x3F
            if self.items[sp] == trade.QREWARD:         # (a quest item: SCREEN_QUEST names it by the shop's screens)
                q = [sq[s] for s in range(128) if dests[s] == d and s in sq]
                if q:
                    self.items[sp] = (trade.QREWARD, q[0])
        from . import mode
        for sp, it in self.items.items():               # (progressive: every sword is "a sword"; RPG off: none -
            if it in SWORDS and mode.RPG:               #  the game's own items, each itself)
                self.items[sp] = SWORD
        self.dests = {s: out[R.off(6, LEVEL_BLOCK_DEST + s)] >> 2 for s in range(128)}
        self.wares = {d: bytes(out[R.off(6, WARES + 3 * (d - 0x10)):R.off(6, WARES + 3 * (d - 0x10)) + 3])
                      for d in range(0x10, 0x24)}           # (z1rpg.gambitize: the shops' wares)
        self.ways = {s: O.ways_in(self.h, s, 1, False) for s in range(128)}
        from . import owquest                           # (owner 2026-12-20: the overworld quest - the lakes the
        rec = owquest.recorder_screens(out)             #  recorder opens are its list's, as turned round)
        for s, ks in self.ways.items():
            ks = [k for k in ks if k != "recorder"]
            if s in rec and self.dests[s] and out[O.F + s] >> 6 in (0, 1):
                ks.append("recorder")
            self.ways[s] = ks
        self.entrances = [s for s in range(128) if self.dests[s] and self.ways[s]]
        keep = {O.screen(n) for n in KEEP + ANY_ROADS}
        self.movable = [s for s in self.entrances if s not in keep]
        arm = list(self.h[O.ARMOS_SCREENS:O.ARMOS_SCREENS + 14])
        self.armos_screen, self.armos_x = arm[0], arm[7]


# ---- the logic ------------------------------------------------------------------------------------------------------
class Logic:
    def __init__(self, game: Game):
        _paths()
        from gambit import majors as M
        self.g = game
        from . import mode
        self.gambit = False                     # (z1rpg.gambitize: progressive with RPG off; its spots)
        self.heart_debt = 0                     # (z1rpg.gambitize: heart containers the old men may cost)
        self.shop_screens = None                # (z1rpg.gambitize: a shop's wares only on its kept screen)
        self.rpg = mode.RPG                     # (owner 2026-12-19: off - the game's own rules: no Ice Rod freeze, no
                                                #  progressive items, the sword caves' hearts)
        # (0.213) the overworld's walk graphs kept for the next Logic of the same overworld (z1rpg.dshuffle's plan
        # builds one a try, ~5 s each): the key its layouts (bank 5), screen tables (not the monsters'), Armos and recorder
        import hashlib
        h, O_ = game.h, M.O
        key = (self.rpg, hashlib.sha1(b"".join((bytes(h[R.off(5, 0x8000):R.off(5, 0x8000) + 0x4000]),
                                                 bytes(h[O_.LEVEL_BLOCK:O_.LEVEL_BLOCK + 0x200]),
                                                 bytes(h[O_.F:O_.F + 0x80]),     # (not E - the monsters)
                                                 bytes(h[O_.ARMOS_SCREENS:O_.ARMOS_SCREENS + 14]),
                                                 bytes(h[R.off(7, 0xEF66):R.off(7, 0xEFA3)])))).digest())
        if key in _OW_CACHE:
            self.ow, self.graph_sets = _OW_CACHE[key]
        else:
            self._overworld(game, M)
            if len(_OW_CACHE) > 3:
                _OW_CACHE.clear()
            _OW_CACHE[key] = (self.ow, self.graph_sets)
        from zora.generate.dungeon_walk import walk_level, is_family_blocked, LOGIC_WALK
        from zora.model.enums import Item, Enemy
        self.walk_level, self.rules, self.I, self.E = walk_level, LOGIC_WALK, Item, Enemy
        # (owner 2026-12-24, the test branch's New Enemies: the frost Gleeok - a head on its neck hurt only by fire)
        # every Gleeok wants a fire: RPG off the red candle or the wand; RPG on the red candle, the Fire Rod (FIRE_ROD,
        # $24) or the blue candle the upgrade woman enchants (ENCHANTED: hers the candle, her cave reached)
        from zora.generate.dungeon_walk import FAMILY_LISTS, FamilyList
        from . import newenemies
        fams = FAMILY_LISTS
        if newenemies.ON:
            fire = ((frozenset({int(Item.RED_CANDLE)}), frozenset({FIRE_ROD}), frozenset({ENCHANTED})) if self.rpg
                    else (frozenset({int(Item.RED_CANDLE)}), frozenset({int(Item.WAND)})))
            fams = FAMILY_LISTS + (FamilyList("fire", frozenset({0x82, 0x83, 0x84, 0x85}), fire),)
        self.families = fams
        self.blocked = lambda room, held: is_family_blocked(room, held, fams)
        self.starts = dict(STARTS)      # (the extra dungeon entrances: screen -> way in room; rando.plan moves them)
        self.full = self._full()

    def _overworld(self, game, M):
        from .rods import OW_FREEZE
        self.ow = M.Overworld(game.h)
        # (owner 2026-12-14) the Ice Rod with the book freezes OW_FREEZE's water (z1rpg.rods): the walk's graphs
        # with those squares as ground
        plain = dict(self.ow.graphs)
        lay = M.O.layout

        def frozen(rom, s):
            L = [list(col) for col in lay(rom, s)]
            for r, c in OW_FREEZE.get(s, ()):
                L[c][r] = M.O.GROUND
            return L
        M.O.layout = frozen
        try:
            iced = {ladder: self.ow._graph(ladder) for ladder in (False, True)}
        finally:
            M.O.layout = lay
        self.graph_sets = {False: plain, True: iced if self.rpg else plain}

    def walk(self, lvo, rooms, held, **kw):
        """ZORA's walk from each of the level's ways in that Link came in by (rooms), as one. (owner 2026-12-18) A
        stat old man's room (PASS_PEOPLE: z1rpg.secondq's) doesn't hold Link back north: taken from, he is gone."""
        from zora.generate import dungeon_walk as DW
        kw.setdefault("family_lists", self.families)
        mine = {c for lv, c in PASS_PEOPLE if lv == lvo.level_num}
        if not mine:
            return self._walk(lvo, rooms, held, **kw)
        orig = DW.entry_row

        def row(room, *a, **k):
            return None if room.room_num in mine else orig(room, *a, **k)
        DW.entry_row = row
        try:
            return self._walk(lvo, rooms, held, **kw)
        finally:
            DW.entry_row = orig

    def _walk(self, lvo, rooms, held, **kw):
        from zora.generate.dungeon_walk import Walk
        rooms = sorted(rooms)
        if rooms == [lvo.entrance_room]:
            return self.walk_level(lvo, held, **kw)
        out, keep = Walk(), lvo.entrance_room
        try:
            for r in rooms:
                lvo.entrance_room = r
                wk = self.walk_level(lvo, held, **kw)
                for c, sides in wk.reached.items():
                    out.reached.setdefault(c, set()).update(sides)
                out.cellars |= wk.cellars
                out.ladder_moats = wk.ladder_moats
        finally:
            lvo.entrance_room = keep
        return out

    def ways(self, lvo) -> list:
        return [lvo.entrance_room] + list(getattr(lvo, "extra_entrances", ()))

    def _ok(self, s, held) -> bool:
        I = self.I
        for k in self.g.ways[s]:
            if k in ("open", "waterfall", "armos", "grave", "bomb", "stairs"):
                return True
            if k == "bracelet" and I.POWER_BRACELET in held:
                return True
            if k == "recorder" and I.RECORDER in held:
                return True
            if k == "candle" and (I.BLUE_CANDLE in held or I.RED_CANDLE in held):
                return True
        return False

    def entered(self, s, held, reached) -> bool:
        O, I, ow = self.g.O, self.I, self.ow
        kinds = self.g.ways[s]
        if not kinds or not self._ok(s, held):
            return False
        gr = ow.graphs[I.LADDER in held]
        if set(kinds) <= {"recorder", "waterfall"}:
            return any((s, r) in reached for r in range(gr["regions"][s].count))
        L = O.layout(self.g.h, s)
        sq = [(c, r) for c in range(16) for r in range(11)
              if L[c][r] in (O.SQ_OPEN, O.SQ_BOMB, O.SQ_TREE, O.SQ_ROCK, O.SQ_GRAVE, O.SQ_STAIRS)]
        arm = list(self.g.h[O.ARMOS_SCREENS:O.ARMOS_SCREENS + 14])
        if s in arm[1:7]:
            sq.append((arm[7 + arm.index(s)] >> 4, 4))
        nodes = ow.near(gr, s, sq) or {(s, r) for r in range(gr["regions"][s].count)}
        return bool(nodes & reached)

    def _walk_held(self, held) -> frozenset:
        I = self.I
        h = {int(x) for x in held}
        if I.WOOD_ARROWS not in held and I.SILVER_ARROWS not in held:
            h.discard(int(I.BOW))                       # (a bow shoots nothing without arrows)
        if I.WAND in held and I.BOOK in held and self.rpg:     # (owner 2026-12-14) the Ice Rod with the book freezes
            h.add(int(I.LADDER))                        #  a level's water (z1rpg.rods' ICE): the ladder's way across
        return frozenset(h)

    def _full(self) -> dict:
        I = self.I
        held = frozenset(int(x) for x in I if int(x) < 0x20)
        out = {}
        for lv in self.g.world.levels:
            wk = self.walk(lv, self.ways(lv), held, is_last_boss_open=False, uses_families=True, walk_rules=self.rules)
            cells = set(wk.reached) | set(wk.cellars)
            out[lv.level_num] = {"cells": cells}
        return out

    def check(self, items: dict, dests: dict, pieces, everything: bool = False) -> tuple:
        """(spots Link can't reach, beatable). everything: Link holds every item from the start (what the places
        themselves leave out of reach, whatever the items' places)."""
        I, E = self.I, self.E
        held = {I.WOOD_SWORD, I.BOMBS} if self.rpg else {I.BOMBS}   # (RPG off: no stick at the start)
        if everything:
            held = {i for i in I if int(i) < 0x20}
        hearts = [3]                            # (RPG off: the sword caves want hearts - 5 and 12)
        ice = (lambda h: I.WAND in h and I.BOOK in h) if self.rpg else (lambda h: False)
        quest = set()
        got = set()
        triforces = set()
        extra = set()
        by_dest = {}
        for s in self.g.entrances:
            by_dest.setdefault(dests[s], []).append(s)
        zelda = False
        spots = list(items)
        # (owner 2026-12-16) a level's map and compass count as needed for it: its triforce counts once both are
        # had (Level 9's: Zelda) - those the deal holds
        mc, mc_all = set(), {it for it in items.values() if isinstance(it, tuple) and it[0] in ("map", "compass")}

        def mc_ok(n):
            return all((k, n) in mc or (k, n) not in mc_all for k in ("map", "compass"))
        while True:
            self.ow.graphs = self.graph_sets[ice(held)]
            reached = self.ow.reach(held)
            entered = {s for s in self.g.entrances if self.entered(s, held, reached)}
            open_dests = {dests[s] for s in entered}
            walks = {}
            wh = self._walk_held(held)
            if self.rpg:                        # (the Fire Rod; the blue candle enchanted - the frost Gleeok's fire)
                from . import upgrade
                if FIRE_ROD in extra:
                    wh = wh | {FIRE_ROD}
                if (upgrade.CUR and upgrade.kind() == "candle" and I.BLUE_CANDLE in held
                        and any(dests[s] == upgrade.DEST for s in entered)):
                    wh = wh | {ENCHANTED}
            for lvo in self.g.world.levels:
                n = lvo.level_num
                if n not in open_dests or (n == 9 and len(triforces) < 8):
                    continue
                rooms = {self.starts.get(s, lvo.entrance_room) for s in entered if dests[s] == n}
                wk = self.walk(lvo, rooms, wh, is_last_boss_open=False, uses_families=True, walk_rules=self.rules,
                               goriya_hungry=I.BAIT not in held)
                walks[n] = wk
                for c in wk.reached:
                    if c in lvo.room_nums:
                        room = lvo.block.room(c)
                        if room.item_info.item == I.TRIFORCE and n <= 8 and not self.blocked(room, wh) and mc_ok(n):
                            triforces.add(n)
                        if room.enemy == E.THE_BEAST and not self.blocked(room, wh) and mc_ok(9):
                            zelda = True
            new = False
            for sp in spots:
                if sp in got:
                    continue
                kind = sp[0]
                ok = False
                if kind in ("room", "cellar"):
                    wk = walks.get(sp[1])
                    if wk is not None:
                        lvo = self.g.world.levels[sp[1] - 1]
                        if sp[2] not in self.full[sp[1]]["cells"]:
                            ok = True
                        elif kind == "cellar":
                            ok = sp[2] in wk.cellars
                        else:
                            ok = sp[2] in wk.reached and not self.blocked(lvo.block.room(sp[2]), wh) and \
                                (sp not in self.g.ladder_spots or I.LADDER in held or ice(held))
                elif kind == "cave":
                    d = sp[1]
                    if self.rpg:
                        ok = d in open_dests and (d != WHITE_CAVE or len(triforces) >= pieces[0]) and \
                            (d != MAGICAL_CAVE or len(triforces) >= pieces[1])
                    else:
                        hd = hearts[0] - self.heart_debt    # (the test branch: z1rpg.gambitize's heart container men)
                        ok = d in open_dests and (d != WHITE_CAVE or hd >= 5) and \
                            (d != MAGICAL_CAVE or hd >= 12)
                elif kind == "shop":
                    ok = sp[1] in open_dests if self.shop_screens is None else self.shop_screens.get(sp[1]) in entered
                elif kind == "gshop":                   # (z1rpg.gambitize: a gambitomized shop's screen)
                    ok = sp[1] in entered
                elif kind == "oldman":                  # (z1rpg.gambitize: an old man's choice in his room)
                    wk = walks.get(sp[1])
                    ok = wk is not None and sp[2] in wk.reached and \
                        not self.blocked(self.g.world.levels[sp[1] - 1].block.room(sp[2]), wh)
                elif kind == "trade":
                    from .trade import TRADES
                    ok = ("trade", sp[1]) in open_dests and TRADES[sp[1]][2] in quest
                elif kind == "coast":
                    ok = (I.LADDER in held or ice(held)) and \
                        any(nd[0] == COAST_SCREEN for nd in reached)
                elif kind == "armos":
                    s = self.g.armos_screen
                    gr = self.ow.graphs[I.LADDER in held]
                    near = self.ow.near(gr, s, [(self.g.armos_x >> 4, 4)])
                    ok = bool(near & reached) or (not near and any(nd[0] == s for nd in reached))
                if ok:
                    got.add(sp)
                    it = items[sp]
                    if isinstance(it, tuple):
                        if it[0] not in ("map", "compass"):
                            quest.add(it[1])
                        else:
                            mc.add(it)
                    elif it == FIRE_ROD:
                        extra.add(FIRE_ROD)
                    elif it < 0x20:
                        if it == HEART:
                            hearts[0] += 1
                        for lo, hi in (PROGRESSIVE if self.rpg or self.gambit else ()):    # (0.113, 0.114: progressive - the
                            if it in (lo, hi):                      #  first reached the lower, the second the higher)
                                it = hi if I(lo) in held else lo
                        if self.gambit and it in SWORDS:    # (z1rpg.gambitize: a sword upgrade the next sword)
                            it = next((x for x in SWORDS if I(x) not in held), SWORDS[-1])
                        held.add(I(it))
                    new = True
            if len(triforces) == 8 and 9 not in walks and 9 in open_dests:
                new = True
            if not new:
                break
        left = [sp for sp in spots if sp not in got]
        self.zelda = zelda                      # (z1rpg.economy's hints: Zelda reached, whatever is left)
        return left, zelda and not left


# ---- the deal -------------------------------------------------------------------------------------------------------
def _screens_of(entrances, ldests, armos, sp) -> list:
    """The overworld screens a spot's item shows on (for the quest items' places). ldests: the logic's dests (a
    trade's screen ("trade", k), the letter cave's $18)."""
    kind = sp[0]
    if kind in ("cave", "shop"):
        return [s for s in entrances if ldests[s] == sp[1]]
    if kind == "trade":
        return [s for s in entrances if ldests[s] == sp]
    if kind == "armos":
        return [armos]
    if kind == "coast":
        return [COAST_SCREEN]
    return []


def _quest_clash(game, items, ldests) -> list:
    """Spots whose quest item shares an overworld screen with another quest item (one per screen: z1rpg.trade's TQ)."""
    seen, bad = {}, []
    for sp, it in items.items():
        if isinstance(it, tuple) and it[0] not in ("map", "compass"):
            for s in _screens_of(game.entrances, ldests, game.armos_screen, sp):
                if s in seen:
                    bad.append(sp)
                seen[s] = sp
    return bad


def _open18(game, mv, rng):
    """(owner 2026-12-20, the overworld shuffle's "1-8 open") The shuffle's order with levels 1-8 on entrances that need no
    item to get to or go in (z1rpg.owquest.open_screens); the rest anywhere. None if too few such entrances."""
    from . import owquest
    opens = [s for s in mv if s in owquest.open_screens(game.h, tuple(mv))]
    lv = [k for k, s in enumerate(mv) if 1 <= game.dests[s] <= 8]
    if len(opens) < len(lv):
        return None
    rng.shuffle(opens)
    order = [None] * len(mv)
    for k, s in zip(lv, opens):
        order[k] = s
    rest = [s for s in mv if s not in order]
    rng.shuffle(rest)
    for k in range(len(mv)):
        if order[k] is None:
            order[k] = rest.pop()
    return order


def _wood_open(game, mv, order, rng):
    """(owner 2026-12-20, RPG off) The shuffle's order with the wood sword cave (dest $10) on an entrance that needs no
    item to get to or go in (z1rpg.owquest.open_screens) - swapped with one there that holds no level 1-8 the
    "1-8 open" put there."""
    from . import owquest
    k = next((k for k, s in enumerate(mv) if game.dests[s] == 0x10), None)
    opens = owquest.open_screens(game.h, tuple(mv))
    if k is None or order[k] in opens:
        return order
    cand = [j for j, s in enumerate(order) if s in opens and not 1 <= game.dests[mv[j]] <= 8]
    if not cand:
        return order
    j = rng.choice(cand)
    order = list(order)
    order[k], order[j] = order[j], order[k]
    return order


def needed_quests(src: bytes, out: bytes, p: dict, pieces) -> set:
    """(0.217, owner 2026-12-21) The quest items whose trade is needed to beat the seed (Zelda not reached with that
    trade's prize taken away): the plan's items (p: rando.plan's) or, with none, the built game's own."""
    from .trade import TRADES
    if not TRADES:
        return set()
    try:
        game = Game(src, out)
    except RuntimeError:                        # (a layout given by hand the logic can't read - the tests': no rule)
        return set()
    logic = Logic(game)
    if p:
        items, ldests = dict(p["items"]), dict(p["ldests"])
        logic.starts = {start_where(p).get(s, s): r for s, r in STARTS.items()}
    else:
        items, ldests = dict(game.items), dict(game.dests)
        for k, t in enumerate(TRADES):
            ldests[t[0]] = ("trade", k)
    logic.check(items, ldests, pieces)
    if not logic.zelda:
        return set()
    out_ = set()
    for k, t in enumerate(TRADES):
        if ("trade", k) not in items:
            continue
        less = dict(items)
        less[("trade", k)] = 0x3F
        logic.check(less, ldests, pieces)
        if not logic.zelda:
            out_.add(t[2])
    return out_


def start_where(p) -> dict:
    """(0.238) The where an extra way in's screen (STARTS, z1rpg.dshuffle's extras) moves by: none after the full deal
    (they were picked off the dealt overworld), else the plan's."""
    if not p or p.get("full"):
        return {}
    return p.get("where", {})


def _full_dealt() -> bool:
    """(0.237/0.238) the overworld's full shuffle was dealt by z1rpg.owquest.full_deal (the build's every quest)."""
    from . import owquest
    return bool(owquest.FULL_WHERE)


def plan(src: bytes, out: bytes, options: dict, rng, pieces) -> dict:
    """The seed's shuffle: {"where": {screen: new screen}, "dests": {screen: dest}, "items": {spot: item}}."""
    o = dict(OPTIONS, **(options or {}))
    game = Game(src, out)
    logic = Logic(game)
    from .trade import TRADES
    for attempt in range(DEALS):
        # the overworld
        dests = dict(game.dests)
        game.where = {}
        ows = o.get("owshuffle") or ("all" if o["overworld"] else "none")
        if ows == "dungeons" and o.get("owquest") in ("1qmix", "2qmix"):
            pass                                # (z1rpg.owquest put the levels on both quests' door screens)
        elif ows == "all" and _full_dealt():
            from . import owquest               # (0.237: the mixed overworld's full shuffle dealt them -
            game.where = dict(owquest.FULL_WHERE)   #  owquest.full_deal; each cave's quest screen -> its new one)
            if o["anyroads"]:
                _road_fix(out, dests, game.where)
        elif ows == "dungeons":                 # (owner 2026-12-20: the levels' doors among themselves)
            mv = [s for s in game.entrances if 1 <= game.dests[s] <= 9]
            order = list(mv)
            rng.shuffle(order)
            for s_old, s_new in zip(mv, order):
                dests[s_new] = game.dests[s_old]
                game.where[s_old] = s_new
        elif o["overworld"]:
            mv = list(game.movable)
            if o["anyroads"]:                   # (owner 2026-12-15: ZORA's take any road caves in the shuffle)
                roads = {game.O.screen(n) for n in ANY_ROADS}
                mv = sorted(mv + [s for s in game.entrances if s in roads])
            if o.get("armos"):                  # (owner 2026-12-16) with Shuffle Armos, the Armos' caves too (the
                armos = {game.O.screen(n) for n in KEEP}        # item's Armos holds no cave: not an entrance)
                mv = sorted(set(mv) | {s for s in game.entrances if s in armos})
            order = list(mv)
            rng.shuffle(order)
            if ows == "open18":                 # (owner 2026-12-20: levels 1-8 onto entrances that need no item)
                order = _open18(game, mv, rng) or order
            from . import mode
            if not mode.RPG:                    # (owner 2026-12-20) RPG off: the wood sword cave on an entrance that
                order = _wood_open(game, mv, order, rng)    #  needs no item (Link has no stick)
            for s_old, s_new in zip(mv, order):
                dests[s_new] = game.dests[s_old]
                game.where[s_old] = s_new
            if o["anyroads"]:
                _road_fix(out, dests, game.where)
        logic.starts = {game.where.get(s, s): r for s, r in STARTS.items()}     # (they move with their screens)
        if ows == "all" and _full_dealt():
            logic.starts = dict(STARTS)         # (0.237: read off the dealt overworld - already where they are)
        # the logic's dests: a trade's screen (dest $18, as the letter cave's) is ("trade", k)
        ldests = dict(dests)
        for k, t in enumerate(TRADES):
            ldests[game.where.get(t[0], t[0])] = ("trade", k)
        # the items
        items = dict(game.items)
        from . import mode
        if o.get("gambit") == "on" and not mode.RPG:    # (the test branch: z1rpg.gambitize's deal and its logic)
            from . import gambitize
            logic.gambit = True
            gitems, gdeal = gambitize.plan(game, logic, ldests, pieces, rng, items, bool(o["majors"]))
            return {"where": dict(game.where), "full": _full_dealt(), "dests": dests, "ldests": ldests,
                    "items": gitems, "options": o, "entrances": list(game.entrances), "armos": game.armos_screen,
                    "base": dict(game.items), "orig": dict(game.dests), "gambit": gdeal}
        if o.get("gambit") == "on" and mode.RPG:        # (the test branch: z1rpg.gambit_rpg - RPG on)
            from . import gambit_rpg
            logic.gambit = True
            gitems, gdeal = gambit_rpg.plan(game, logic, ldests, pieces, rng, items, bool(o["majors"]))
            return {"where": dict(game.where), "full": _full_dealt(), "dests": dests, "ldests": ldests,
                    "items": gitems, "options": o, "entrances": list(game.entrances), "armos": game.armos_screen,
                    "base": dict(game.items), "orig": dict(game.dests), "gambit": gdeal}
        live = [sp for sp in game.majors if mode.RPG or (sp not in STAY_HOME and sp[0] != "shop")] \
            if o["majors"] else []              # (RPG off: the shops' wares stay theirs too)
        if o["mapcomp"] == "yes":
            live += game.mapcomp
        if o["hearts"] == "yes":
            live += game.hearts
        pool = [items[sp] for sp in live]
        rng.shuffle(pool)
        for sp, it in zip(live, pool):
            items[sp] = it
        frozen = set()
        for kind, spots_ in (("mapcomp", game.mapcomp), ("hearts", game.hearts)):
            if o[kind] != "inside":
                continue
            order = sorted(spots_, key=lambda sp: (sp[1], 0 if isinstance(items[sp], tuple) and items[sp][0] == "map" else 1))
            for sp in order:
                if rng.random() < 0.5:
                    mine = [m for m in game.majors if m[0] in ("room", "cellar") and m[1] == sp[1]
                            and m not in frozen]
                    if mine:
                        m = rng.choice(mine)
                        items[sp], items[m] = items[m], items[sp]
                        frozen.add(m)
                        if live:
                            live = [sp if x == m else x for x in live]
        for _ in range(FIX_TRIES):
            left, win = logic.check(items, ldests, pieces)
            clash = _quest_clash(game, items, ldests)
            if win and not clash:
                return {"where": dict(game.where), "full": _full_dealt(), "dests": dests, "ldests": ldests, "items": items, "options": o,
                        "entrances": list(game.entrances), "armos": game.armos_screen, "base": dict(game.items),
                        "orig": dict(game.dests)}
            if not live:
                break
            bad = clash or left or [sp for sp in live if items[sp] in (0x0A, 0x09)] or live[:1]
            a = rng.choice([sp for sp in bad if sp in live] or live)
            b = rng.choice([sp for sp in live if sp != a and sp not in left] or [sp for sp in live if sp != a])
            items[a], items[b] = items[b], items[a]
        if not live and ows == "dungeons" and o.get("owquest") in ("1qmix", "2qmix"):
            break                               # (nothing a deal changes: z1rpg.owquest's levels rolled again)
    raise RuntimeError("rando: no deal passed the logic check")


# ---- the write ------------------------------------------------------------------------------------------------------
def code_at(sp, item) -> int:
    """The item's code for this spot (a map or compass in its own level: the game's; elsewhere numbered)."""
    from .trade import QREWARD
    if isinstance(item, tuple):
        if item[0] == "map":                    # (0.225, owner 2026-12-22: RPG on - its own level's too, numbered: the
            from . import mode                  #  game's map shares its picture with the letter's, the quest items')
            return MAP if sp[0] in ("room", "cellar") and sp[1] == item[1] and not mode.RPG else MAPS + item[1] - 1
        if item[0] == "compass":
            return COMPASS if sp[0] in ("room", "cellar") and sp[1] == item[1] else COMPASSES + item[1] - 1
        return QREWARD
    return item


def own_maps(src: bytes, out: bytes) -> dict:
    """(0.225) With no item shuffle (RPG on): every level's map in its own level as its numbered code (z1rpg.roomext's
    EXTRA: {(level, room): code}) - drawn from a picture of its own, not the letter's (the quest item in use)."""
    try:
        game = Game(src, out)
    except RuntimeError:
        return {}
    return {(sp[1], sp[2]): code_at(sp, it) for sp, it in game.items.items()
            if sp[0] in ("room", "cellar") and isinstance(it, tuple) and it[0] == "map"}


def setup(p: dict) -> dict:
    """Before the build: the modules' tables from the plan. Returns what to restore."""
    from . import trade, roomext, counter
    saved = {"TRADES": trade.TRADES, "FLOOR_QUEST": list(trade.FLOOR_QUEST), "SCREEN_QUEST": list(trade.SCREEN_QUEST),
             "WHERE": dict(trade.WHERE), "EXTRA": dict(roomext.EXTRA), "ROOMS": dict(counter.ROOMS)}
    items, dests = p["items"], p["dests"]
    trade.WHERE.clear()
    trade.WHERE.update(p["where"])
    trades = []
    for k, t in enumerate(trade.TRADES):
        it = items.get(("trade", k), t[4])
        rw = (trade.QREWARD, it[1]) if isinstance(it, tuple) and it[0] not in ("map", "compass") else \
            code_at(("trade", k), it)
        trades.append(t[:4] + (rw, name(it)) + t[6:])
    trade.TRADES = tuple(trades)
    floor, screen = [], []
    extra = {}
    for sp, it in items.items():
        if sp[0] in ("room", "cellar"):
            c = code_at(sp, it)
            if c > 0x1F:
                extra[(sp[1], sp[2])] = c
            if c == trade.QREWARD:
                floor.append((sp[1], sp[2], it[1]))
        elif sp[0] in ("cave", "shop", "armos", "coast") and isinstance(it, tuple) and it[0] not in ("map", "compass"):
            for s in _screens_of(p["entrances"], p["ldests"], p["armos"], sp):
                screen.append((s, it[1]))
    trade.FLOOR_QUEST[:] = floor
    trade.SCREEN_QUEST[:] = screen
    roomext.EXTRA.clear()
    roomext.EXTRA.update(extra)
    rooms = {}
    for sp, it in items.items():
        if sp[0] in ("room", "cellar") and not (isinstance(it, tuple) and it[0] in ("map", "compass")) \
                and it != HEART:                # (owner 2026-12-15: the counter counts major items only)
            rooms.setdefault(sp[1], []).append(sp[2])
    counter.ROOMS.clear()
    counter.ROOMS.update({lv: tuple(rooms.get(lv, ())) for lv in range(1, 10)})
    return saved


def restore(saved: dict) -> None:
    from . import trade, roomext, counter
    trade.TRADES = saved["TRADES"]
    trade.FLOOR_QUEST[:] = saved["FLOOR_QUEST"]
    trade.SCREEN_QUEST[:] = saved["SCREEN_QUEST"]
    trade.WHERE.clear()
    trade.WHERE.update(saved["WHERE"])
    roomext.EXTRA.clear()
    roomext.EXTRA.update(saved["EXTRA"])
    counter.ROOMS.clear()
    counter.ROOMS.update(saved["ROOMS"])


def write(rom: bytearray, p: dict) -> None:
    """After the build: the items' bytes and the overworld's dests."""
    for sp, it in p["items"].items():
        c = code_at(sp, it)
        if sp[0] in ("room", "cellar"):
            o = t4(sp[1], sp[2])
            rom[o] = (rom[o] & 0xE0) | (c if c <= 0x1F else PLACEHOLDER)
        elif sp[0] == "cave":
            o = R.off(6, WARES + 3 * (sp[1] - 0x10) + 1)
            rom[o] = (rom[o] & 0xC0) | c
        elif sp[0] == "shop":
            o = R.off(6, WARES + 3 * (sp[1] - 0x10) + sp[2])
            rom[o] = (rom[o] & 0xC0) | c
            rom[o + 0x3C] = price(it)
        elif sp[0] == "armos":
            rom[R.off(4, armos_hook(rom))] = c
        elif sp[0] == "coast":
            rom[R.off(5, coast_hook(rom))] = c
    for s, d in p["dests"].items():
        o = R.off(6, LEVEL_BLOCK_DEST + s)
        rom[o] = (rom[o] & 0x03) | (d << 2)
    recorder(rom, {s: p["dests"][s] for s in p["entrances"]})
    if p["options"].get("anyroads") and p["options"].get("overworld"):
        any_roads(rom, p)


def _road_fix(out: bytes, dests: dict, where: dict) -> None:
    """(owner 2026-12-15) The any roads where the deal put them: the Gambitomizer's fix_any_roads on a trial of the
    deal (an any road with no stairs spot on its screen changes places with a plain cave behind a door): dests and
    where as the fix leaves them, so the logic and the write agree."""
    _paths()
    from gambit import overworld as O
    trial = bytearray(out)
    for s, d in dests.items():
        o = R.off(6, LEVEL_BLOCK_DEST + s)
        trial[o] = (trial[o] & 0x03) | (d << 2)
    O.fix_any_roads(trial, 1)
    after = {s: trial[R.off(6, LEVEL_BLOCK_DEST + s)] >> 2 for s in dests}
    moved = [s for s in dests if after[s] != dests[s]]
    if not moved:
        return
    assert len(moved) == 2, moved
    a, b = moved
    for k, v in list(where.items()):
        where[k] = b if v == a else a if v == b else v
    dests[a], dests[b] = dests[b], dests[a]


def any_roads(rom: bytearray, p: dict) -> None:
    """After the write: the any road table, stairs and ways out where the deal put them (the Gambitomizer's)."""
    _paths()
    from gambit import overworld as O
    O.fix_any_roads(rom, 1)


def shuffle_armos(rom: bytearray, seed) -> tuple:
    """(owner 2026-12-15) ZORA's Shuffle Armos (OW-CAVE-05, the Gambitomizer's gambit.overworld.shuffle_armos): the
    item's Armos (C5) changes places with one of B13's, D5's, D14's or E15's (or stays), each at a random Armos of its
    screen; that screen's cave moves to C5. Returns (the item's screen, its X)."""
    import random
    _paths()
    from gambit import overworld as O
    return O.shuffle_armos(rom, 1, random.Random(f"z1rpg-armos-{seed}"))


def recorder_bytes(screen: int) -> tuple:
    """(owner 2026-12-14, as ZORA's recorder_to_new_dungeons) the recorder's warp to a level at an overworld screen:
    the room before it the whirlwind starts from (screen 14's: 29) and the y it drops Link at."""
    prev = RECORDER_SCREEN_14_STORED if screen == 14 else (screen - 1) % 256
    return prev, next((y for screens, y in RECORDER_YS if screen in screens), RECORDER_Y_DEFAULT)


def recorder(rom: bytearray, dests: dict) -> None:
    """Levels 1-8's recorder warps to the screens they are at now (bank 1's WhirlwindPrevRoomIdList, TeleportYs).
    dests: the first quest's entrances' (a second quest screen shares the dest table)."""
    for lvl in range(1, 9):
        screens = sorted(s for s, d in dests.items() if d == lvl)
        assert len(screens) >= 1, (lvl, screens)
        if len(screens) > 1:                    # (the extra dungeon entrances: z1rpg.dshuffle.entrances' choice)
            continue
        prev, y = recorder_bytes(screens[0])
        rom[R.off(1, RECORDER_ROOMS + lvl - 1)] = prev
        rom[R.off(1, RECORDER_YS_AT + lvl - 1)] = y


def whirl_mazes(rom: bytearray) -> None:
    """(0.155, owner 2026-12-18: the whirlwind to a level at B13 set Link down at B12) The mazes' check (bank 5 $B540:
    JSR $752F - the Lost Hills and Lost Woods) skipped while the recorder's whirlwind carries Link ($0522): it starts a
    screen west of the level and scrolls east, which the Lost Hills sent back to their own screen."""
    from . import space
    from .asm import Asm
    at = R.find(rom, 5, bytes.fromhex("202f75"), "rando: the mazes' check")
    a = Asm(space.next_free(rom, "bank5"))
    a.abs(0xAD, 0x0522).br(0xD0, "wm_x").abs(0x4C, 0x752F)
    a.label("wm_x").b(0x60)
    assert space.alloc(rom, "bank5", a.final()) == a.org
    R.patch(rom, 5, at, bytes.fromhex("202f75"), bytes([0x20, a.org & 0xFF, a.org >> 8]), "rando: the mazes' check")


def push_again(rom: bytearray) -> list:
    """(0.155, owner 2026-12-18: H10's rock would not move again after Link went down to Level 2) The Gambitomizer's
    push_again in our own space: on the four any road screens with a rock or a gravestone to push (and any push whose
    stairs the found look boxes in), as each loads, its found bit ($20) off - the block to push again, every visit,
    as the game does. The screens."""
    _paths()
    from gambit import overworld as O
    from . import space
    from .asm import Asm
    roads = {O.screen(n) for n in ANY_ROADS}
    pushes = {s for s in roads if set(O.ways_in(rom, s, 1, True)) & {"bracelet", "grave"}}
    screens = sorted(pushes | set(O.boxed_pushes(rom, 1)))
    if not screens:
        return []
    a = Asm(space.next_free(rom, "bank5"))
    a.b(0xA5, 0xEB)
    for sc in screens:
        a.b(0xC9, sc).br(0xF0, "pa_c")
    a.abs(0x4C, O.ROOM_FLAGS_AT)
    a.label("pa_c").abs(0x20, O.ROOM_FLAGS_AT).b(0x29, 0xDF, 0x91, 0x00, 0x60)
    assert space.alloc(rom, "bank5", a.final()) == a.org
    R.patch(rom, 5, O.OW_FOUND_TEST, bytes([0x20, O.ROOM_FLAGS_AT & 0xFF, O.ROOM_FLAGS_AT >> 8]),
            bytes([0x20, a.org & 0xFF, a.org >> 8]), "rando: a screen's found test")
    return screens


def recorder_safe(rom: bytearray) -> dict:
    """(0.141, owner 2026-12-17: the whirlwind set Link down in odd places) Where the recorder's warps go (levels 1-8:
    the screen its table scrolls in to), the drop row the Gambitomizer's way (gambit.overworld.fix_recorder): the
    row the table has if Link can stand there and walk to the level's entrance, else the nearest such row (else the
    nearest he can leave the screen from). Returns {level: (screen, row)}."""
    _paths()
    from gambit import overworld as O
    w = O.walk(rom)
    out = {}
    for lv in range(1, 9):
        prev = rom[R.off(1, RECORDER_ROOMS + lv - 1)]
        d = (prev + 1) & 0xFF
        s = next((a for a, b in O.RECORDER_BELOW.items() if b == d and rom[O.B + a] >> 2 == lv), d)
        rg = w["regions"][d]
        target = O._secret_nodes(rom, w, s)
        leaves = {r for side in rg.edges.values() for r in side.values() if r is not None}
        want = (rom[R.off(1, RECORDER_YS_AT + lv - 1)] - 13) // 16

        def ok(row, need_target):
            r = rg.positions.get((2 * (row - 3) + 1, O.RECORDER_COLUMN))
            if r is None:
                return False
            return bool(O.reach(w, (d, r)) & target) if need_target else r in leaves
        rows = sorted(range(3, 14), key=lambda r: (abs(r - want), r))
        row = next((r for r in rows if ok(r, True)), None) if target else None
        if row is None:
            row = next((r for r in rows if ok(r, False)), want)
        rom[R.off(1, RECORDER_YS_AT + lv - 1)] = (16 * row + 13) & 0xFF
        out[lv] = (d, row)
    return out


def spot_name(sp) -> str:
    from .trade import TRADES
    _paths()
    from gambit import overworld as O
    if sp[0] in ("room", "cellar"):
        return f"Level {sp[1]} {sp[0]} ${sp[2]:02X}"
    if sp[0] == "cave":
        return {0x10: "wood sword cave", 0x12: "white sword cave", 0x13: "magical sword cave",
                0x18: "letter cave"}[sp[1]]
    if sp[0] == "trade":
        return f"trade {O.name(TRADES[sp[1]][0])}"
    if sp[0] == "shop":
        return f"shop {'ABCD'[sp[1] - 0x1D]} slot {sp[2] + 1}"
    return "Armos" if sp[0] == "armos" else "coast"


def spoiler(p: dict) -> list:
    _paths()
    from gambit import overworld as O
    lines = []
    for s_old, s_new in sorted(p["where"].items()):
        d = p["dests"].get(s_new, 0) if p.get("full") else p['orig'][s_old]     # (0.238: the full deal's cave)
        lines.append(f"  entrance {O.name(s_old)} (dest ${d:02X}) -> {O.name(s_new)}")
    for sp, it in sorted(p["items"].items(), key=lambda kv: spot_name(kv[0])):
        lines.append(f"  {spot_name(sp)}: {name(it)}")
    return lines
