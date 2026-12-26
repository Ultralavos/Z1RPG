"""Shrines A-D (owner 2026-12-24; the test branch, the Gambitomizer's gambit.shrines): four small dungeons of 8-12
rooms in grid squares nobody uses, each a way in, rooms, a guardian and its prize behind the guardian's shutter.

plan   (the final build, after z1rpg.bonus and z1rpg.horseshoe: their squares and the levels' taken) four hosts of
       Levels 1-8 (their monsters' and bosses' pictures, palettes, level code: Link is "in" that level), each shrine a
       shape (gambit.shapes.grow) in a grid's free squares - never a square the host itself has elsewhere (a room
       of the host's with that number would be the shrine's for the code keyed by level and room) - its way in a
       room with none of its own south, the prize a dead end behind the guardian's room (gambit.shrines._lay), and
       its prize rolled from the mode's pool (PRIZES).
apply  (the end of the final build, after the enemy shuffle) the rooms, from the built game's own levels that load
       the host's pictures (its enemy set; the guardian a boss of its boss set), doors by gambit.shrines._doors,
       written into the grid's block (only the shrine's squares); its room memory the grid's (the squares are its).
       Bank 6: the load wrappers (the block: the shrine's grid; the information: the host's, then the shrine's way
       in, prize room, guardian room, map, its grid's room memory, no stairs). Bank 5: the overworld's door into a
       level (destinations $0A-$0D: SHRINE 1-4, the level number the host's) and the label (SHRINE-A..D). The
       overworld: two door repair caves, a money making game and a small secret become shrines A-D.
The prize: an item standing in the prize room (z1rpg.roomext's EXTRA for codes past $1F and the magical sword), taken the game's way
(progressive with RPG on; z1rpg.gambitize's GTAKE with Gambitomize). Not in the logic (for now)."""
import copy
import random
from dataclasses import replace

from . import rom as R, space
from .asm import Asm

ON = []                                 # (z1rpg.build: [1] with the Shrines flag on)
Q2 = []                                 # (z1rpg.build: [1] with the dungeons' 2Q logic - walk-through walls)
# (owner 2026-12-24) the walls: z1rpg.shapes' mix (DOORS_1Q / DOORS_2Q) over every two rooms side by side, at most
# CAPS of a kind (a pair of locked doors one; an open door both sides open), a kind past its cap rolled again
CAPS = {"bomb": 2, "lock": 2, "open": 2, "walk": 2}
SHRINE = 0x0190                         # RAM (the stack page's unused bottom): 1-4 in shrine A-D, else 0
DESTS = (0x0A, 0x0B, 0x0C, 0x0D)
DOOR_REPAIR, GAMBLE, SMALL_SECRET = 0x17, 0x16, 0x23
COUNT = (8, 12)
LOAD_TABLE, BLOCK_SRC, COPY = 0x8043, 0x80A4, 0x80D7        # bank 6
ENTRY_HOOK, ENTRY_BYTES = 0xB49F, bytes.fromhex("4a4a8510")  # bank 5: the overworld's door into a level
LABEL_HOOK, LABEL_BYTES = 0xB02A, bytes.fromhex("adb16bf0eb")
LETTER_TILES = (0x0A, 0x0B, 0x0C, 0x0D)
WORD = (0x1C, 0x11, 0x1B, 0x12, 0x17, 0x0E)                  # SHRINE
DASH = 0x62
# (owner 2026-12-24) the prize pools: (code, weight)
SWORD_UP, ARROW_UP, RING_UP, CANDLE_UP = 0x02, 0x08, 0x12, 0x06
MAGIC_KEY, ICE_ROD, FIRE_ROD, BOOK, LADDER, RECORDER, BOW, WAND = 0x0B, 0x10, 0x24, 0x11, 0x0D, 0x05, 0x0A, 0x10
RED_RING, MAGIC_SWORD, SILVER = 0x13, 0x03, 0x09
PRIZES = {
    ("on", False): ((SWORD_UP, 40), (ARROW_UP, 20), (RING_UP, 20), (MAGIC_KEY, 10), (ICE_ROD, 4), (FIRE_ROD, 4),
                    (BOOK, 2)),
    ("off", False): tuple((c, 1) for c in (RED_RING, MAGIC_SWORD, SILVER, WAND, LADDER, MAGIC_KEY)),
    ("off", True): tuple((c, 1) for c in (SWORD_UP, RING_UP, ARROW_UP, CANDLE_UP, MAGIC_KEY, BOW, RECORDER, LADDER,
                                          WAND)),
    ("on", True): tuple((c, 1) for c in (SWORD_UP, SWORD_UP, ARROW_UP, RING_UP, ICE_ROD, FIRE_ROD, CANDLE_UP, LADDER,
                                         MAGIC_KEY, RECORDER)),
}
# (owner 2026-12-25) with Relics on: "relic 1" / "relic 2" (z1rpg.relics' cards: a relic not dealt yet)
_R1, _R2 = 0x101, 0x102
PRIZES_RELICS = {
    ("on", False): ((SWORD_UP, 30), (ARROW_UP, 15), (RING_UP, 15), (MAGIC_KEY, 5), (ICE_ROD, 4), (FIRE_ROD, 4),
                    (BOOK, 2), (_R1, 20), (_R2, 5)),
    ("off", False): ((_R1, 280),) + tuple((c, 60) for c in (_R2, RED_RING, MAGIC_SWORD, SILVER, WAND, LADDER,
                                                             MAGIC_KEY)),     # (relic 1 40%; the other 7 equal)
    ("off", True): PRIZES[("off", True)] + ((_R1, 1), (_R2, 1)),
    ("on", True): PRIZES[("on", True)] + ((_R1, 1), (_R2, 1)),
}
NAMES = {SWORD_UP: "sword upgrade", ARROW_UP: "arrow upgrade", RING_UP: "ring upgrade", CANDLE_UP: "candle upgrade",
         MAGIC_KEY: "magic key", FIRE_ROD: "Fire Rod", BOOK: "book", LADDER: "ladder", RECORDER: "recorder",
         BOW: "bow", RED_RING: "red ring", MAGIC_SWORD: "magical sword", SILVER: "silver arrows"}
CUR = {}
_kept = {}
TAKE_CALL, TAKE_ITEM = 0x891E, 0x7370     # bank 1: the one JSR TakeItem (WRAM) - an item Link touches
HELD, HELD_BYTES = 0xA850, bytes.fromhex("a91b")   # bank 5: the triforce's exit: LDA #$1B / STA HeldItem
TRI_EXIT = 0xEBA3                       # (fixed bank: $11 and $13 to 0) then mode $12: out as with the triforce
ROW_SITE, ROW_BYTES = 0xB28E, bytes.fromhex("b925b28514")   # bank 5: the item screen's row cue
TRI_SEL, TRI_ROW = 0x5A, 0xA235         # the triforce frame's bottom row's selector; its record (bank 6)
# (owner 2026-12-24) RPG on: each shrine's prize also gives 1-8 of a stat, the seed's for each
from .stats import STR as _STR, INT as _INT, DEF as _DEF
from .luck import LUCK as _LUCK
STAT_AT = {"STR": _STR, "INT": _INT, "DEF": _DEF, "LUCK": _LUCK}
STAT_GAIN = (1, 8)


def _name(code, rpg):
    from . import relics
    if relics.is_relic(code):
        return relics.RELICS[relics.key_of(code)][0]
    if code == ICE_ROD:
        return "Ice Rod" if rpg else "wand"
    return NAMES.get(code, f"item ${code:02X}")


def _world(src, h, grids):
    """The built game's levels. (owner 2026-12-26: a garbled guardian) Each level's boss set as the game loads it -
    bank 3's pointers (the boss shuffle's), which rando.hybrid leaves out: without them every level read as its
    vanilla set, and a guardian of the wrong set drew with the host's other pictures."""
    from . import rando, dshuffle
    from zora.model.enums import BossSpriteSet
    world = dshuffle.parse_world(rando.hybrid(src, bytes(h)), src, grids=grids)
    sets = {0x9FDB: BossSpriteSet.A, 0xA3DB: BossSpriteSet.B, 0xA7DB: BossSpriteSet.C}  # (bank 3's pattern blocks)
    for lv in world.levels:
        o = R.off(3, dshuffle.BOSS_SETS + 2 * lv.level_num)
        lv.boss_sprite_set = sets.get(h[o] | h[o + 1] << 8, lv.boss_sprite_set)
    return world


def _cells(lv) -> set:
    return set(lv.room_nums) | {s.room_num for s in lv.staircase_rooms} | set(lv.staircase_room_pool)


def _dist(cs, start, passes) -> dict:
    """Rooms walked from start: {cell: steps}; passes(c, q): Link goes from c to q, side by side."""
    d, todo = {start: 0}, [start]
    for c in todo:
        for q in (c - 16, c + 16, c - 1, c + 1):
            if q in cs and q not in d and (abs(q - c) == 16 or q // 16 == c // 16) and passes(c, q):
                d[q] = d[c] + 1
                todo.append(q)
    return d


DEEP = 0.6                              # (owner 2026-12-24) the prize at least this of the farthest room's walk


def _deep(top) -> int:
    """The fewest rooms walked to the prize: DEEP of the farthest room's, at least 2 (the guardian between)."""
    import math
    return max(2, math.ceil(DEEP * top))


def _lay(cells, rng):
    """(owner 2026-12-24) The way in (a room with none of the shrine's south of it), the prize a room not too near it
    (walked room by room: _deep of the farthest), the guardian's room next to it one step nearer. None: no such."""
    cs = set(cells)
    ways = [c for c in cells if c + 16 not in cs]
    rng.shuffle(ways)
    for ent in ways:
        d = _dist(cs, ent, lambda c, q: True)
        top = max(d.values())
        far = [c for c in cells if d[c] >= _deep(top) and c != ent]
        rng.shuffle(far)
        for prize in far:
            rest = cs - {prize}                 # (the prize a dead end: the others still joined without it)
            if len(_dist(rest, ent, lambda c, q: True)) != len(rest):
                continue
            guards = [q for q in (prize - 16, prize + 16, prize - 1, prize + 1) if q in cs and d.get(q) == d[prize] - 1
                      and (abs(q - prize) == 16 or q // 16 == prize // 16) and q != ent]
            if guards:
                return ent, rng.choice(guards), prize, None
    return None


def plan(seed, src, dungeons, layout, rpg: bool, gamb: bool) -> dict:
    """The shrines' places and prizes (CUR), or {} with the flag off."""
    CUR.clear()
    if not ON:
        return CUR
    from . import dshuffle, bonus, horseshoe, levels as LV
    D = dshuffle._z()
    from gambit.shapes import grow, STYLES
    h = bytearray(R.expand(src))
    if dungeons is not None:
        dshuffle.install(h, dungeons)
    grids = {n: (layout or LV.FIRST_QUEST)[n] for n in range(1, 10)}
    world = _world(src, h, grids)
    busy = {g: set() for g in (1, 2, 3, 4)}
    for lv in world.levels:
        busy[grids[lv.level_num]] |= _cells(lv)
    if bonus.CUR:
        busy[bonus.CUR["grid"]] |= set(bonus.CUR["cells"]) | {bonus.CUR["count_cell"]}
    if horseshoe.CUR:
        busy[horseshoe.CUR["grid"]].add(horseshoe.CUR["room"])
    rng = random.Random(f"z1rpg-shrines-{seed}")
    from . import relics
    pool = (PRIZES_RELICS if relics.ON else PRIZES)[("on" if rpg else "off", gamb)]
    codes, weights = [c for c, _ in pool], [w for _, w in pool]
    for attempt in range(200):
        hosts = rng.sample(range(1, 9), 4)
        taken = {g: set(v) for g, v in busy.items()}
        out = []
        for k, host in enumerate(hosts):
            mine = _cells(world.levels[host - 1])
            n = rng.randint(*COUNT)
            got = None
            for _ in range(300):
                g = rng.choice((1, 2, 3, 4))
                bar = taken[g] | mine
                free = [c for c in range(128) if c not in bar]
                if len(free) < n:
                    continue
                st = rng.choice(free)
                col = st % 16
                lo = rng.randint(max(0, col - 7), min(col, 8))
                cells = grow(n, st, bar, rng.choice(STYLES), rng, lo)
                if not cells:
                    continue
                lay = _lay(sorted(cells), rng)
                if lay:
                    got = (g, sorted(cells), lay)
                    break
            if got is None:
                break
            g, cells, (ent, guard, prize, tree) = got
            taken[g] |= set(cells)
            out.append(dict(letter="ABCD"[k], host=host, grid=g, cells=cells, entrance=ent, guardian=guard,
                            prize=prize, tree=tree, item=rng.choices(codes, weights)[0]))
        if len(out) == 4:
            if relics.ON and relics.CUR:        # (the relic cards: a relic not dealt yet; none left - a roll again
                rrng = random.Random(f"z1rpg-shrines-relic-{seed}")     #  without them)
                plain = [(c, w) for c, w in pool if c not in (_R1, _R2)]
                for sh in out:
                    if sh["item"] in (_R1, _R2):
                        k = relics.take(rrng, "shrine", f"shrine {sh['letter']}")
                        sh["item"] = relics.code(k) if k else rrng.choices([c for c, _ in plain],
                                                                           [w for _, w in plain])[0]
            if rpg:                             # (its own stream: the rest of the plan as it was)
                srng = random.Random(f"z1rpg-shrines-stat-{seed}")
                for sh in out:
                    sh["stat"] = (srng.choice(sorted(STAT_AT)), srng.randint(*STAT_GAIN))
            CUR.update(shrines=out, rpg=rpg, seed=seed, gamb=gamb)
            return CUR
    raise RuntimeError("shrines: no room for four")


def extra() -> dict:
    """z1rpg.roomext's EXTRA entries: the prizes past $1F and the magical sword."""
    return {(sh["host"], sh["prize"]): sh["item"] for sh in CUR.get("shrines", ()) if _ext(sh["item"])}


def _ext(code) -> bool:
    """A prize the room's own item bits can't hold: past $1F, or $03 (the magical sword: a room's "no item")."""
    return code > 0x1F or code == 0x03


def _rooms(lv):
    return {r.room_num: r for r in lv.rooms if r.room_num in lv.room_nums}


def _qty(src_lv, host_lv, ei):
    from zora.model.rooms import EnemyInfo
    q = src_lv.qty_table[ei.count_index]
    k = min(range(len(host_lv.qty_table)), key=lambda i: (abs(host_lv.qty_table[i] - q), i))
    return EnemyInfo(ei.enemy, k)


def _walls(rooms: dict, cells, ent, guard, prize, rng, deep: bool = True) -> bool:
    """(owner 2026-12-24) z1rpg.shapes' door mix with CAPS; the prize behind the guardian's shutter (its other sides
    solid), the way in's south open. Every room reached, and left again (gambit.dungeons' _reach / _back); a room
    with a shutter opens it when its monsters die. False: no walls that work."""
    from gambit import dungeons as GD
    from zora.model.enums import Enemy, RoomAction, Side, WallType as WT
    from zora.model.rooms import SecretInfo
    from . import shapes as SH
    OPEN, SHUT, LOCK, BOMB, SOLID, WALK = (WT.OPEN_DOOR, WT.SHUTTER_DOOR, WT.LOCKED_DOOR_1, WT.BOMB_HOLE,
                                           WT.SOLID_WALL, WT.WALK_THROUGH_WALL_1)
    cs = set(cells)
    SIDES = ((Side.NORTH, -16), (Side.SOUTH, 16), (Side.WEST, -1), (Side.EAST, 1))

    def nbr(c, d):
        q = c + d
        if d in (-1, 1) and q // 16 != c // 16:
            return None
        return q if q in cs else None

    def shut_ok(c):
        r = rooms[c]
        return (c not in (ent, prize) and r.enemy_info.enemy != Enemy.NOTHING and not r.is_person
                and r.enemy_info.enemy != Enemy.HUNGRY_GORIYA)
    kinds0 = SH.DOORS_2Q if Q2 else SH.DOORS_1Q
    for _ in range(1500):
        walls = {c: {sd: (SOLID if nbr(c, d) is None else None) for sd, d in SIDES} for c in cs}
        walls[ent][Side.SOUTH] = OPEN
        for sd, d in SIDES:                     # the prize: open toward the guardian (its side a shutter), else solid
            q = nbr(prize, d)
            if q is not None:
                walls[prize][sd], walls[q][sd.opposite] = (OPEN, SHUT) if q == guard else (SOLID, SOLID)
        used = dict.fromkeys(CAPS, 0)
        for c in sorted(cs):
            for sd, d in SIDES:
                q = nbr(c, d)
                if q is None or walls[c][sd] is not None:
                    continue
                kinds = list(kinds0)
                while True:
                    k = SH._pick(rng, kinds)
                    if k in ("open", "shut"):
                        a = SHUT if k == "shut" and shut_ok(c) else OPEN
                        b = SHUT if shut_ok(q) and rng.random() < 0.5 else OPEN
                        k2 = "open" if a == b == OPEN else None
                    else:
                        a = b = {"lock": LOCK, "bomb": BOMB, "solid": SOLID, "walk": WALK}[k]
                        k2 = k
                    if k2 in CAPS and used[k2] >= CAPS[k2]:
                        kinds = [(x, w) for x, w in kinds if x not in (k, k2)]     # (solid always left)
                        continue
                    break
                if k2 in CAPS:
                    used[k2] += 1
                walls[c][sd], walls[q][sd.opposite] = a, b
        trial = {c: GD._Trial(rooms[c].room_type, walls[c]) for c in cs}
        if GD._reach(trial, {}, ent) != cs or not GD._back(trial, {}, ent):
            continue
        side = {-16: Side.NORTH, 16: Side.SOUTH, -1: Side.WEST, 1: Side.EAST}
        d = _dist(cs, ent, lambda c, q: walls[c][side[q - c]] != SOLID and walls[q][side[c - q]] != SOLID)
        if deep and d[prize] < _deep(max(d.values())):
            continue                            # (owner 2026-12-24: the prize not too near the way in)
        for c in cs:
            for sd in Side:
                rooms[c].walls[sd] = walls[c][sd]
            if SHUT in walls[c].values() and rooms[c].room_action == RoomAction.NONE:
                rooms[c].secret_info = SecretInfo(RoomAction.ALL_DEAD, rooms[c].item_position)
        return True
    return False


def _drops(rooms: dict, skip, rng) -> None:
    """(owner 2026-12-24) z1rpg.shapes' minor items, its pool endless: each room once (not the way in, the guardian's,
    the prize's) - MINOR_DEAL's chance of one, then its kind; it drops when the room is cleared MINOR_DROP of the time
    (rooms without monsters: it stands)."""
    from dataclasses import replace as rp
    from zora.model.enums import Enemy, Item, RoomAction as A, RoomType as T
    from gambit.items import BARRED_TYPES
    from . import shapes as SH
    KIND = {"key": Item.KEY, "bomb": Item.BOMBS, "rupee": Item.FIVE_RUPEES}
    chance, kinds = SH.MINOR_DEAL[bool(Q2)]
    for c in sorted(rooms):
        r = rooms[c]
        if (c in skip or r.is_person or r.room_type in BARRED_TYPES or r.enemy_info.enemy == Enemy.HUNGRY_GORIYA
                or r.room_action == A.MONEY_OR_LIFE or rng.random() >= chance):
            continue
        k = SH._pick(rng, kinds)
        if k is None:
            continue
        r.item_info = rp(r.item_info, item=KIND[k])
        if r.enemy_info.enemy != Enemy.NOTHING and rng.random() < SH.MINOR_DROP:
            r.secret_info = rp(r.secret_info, trigger=A.ALL_DEAD_ITEM)


def _spots(rooms: dict, ent, table, prize) -> None:
    """(gambit.shrines' _spots) Each item on a square it may stand on (gambit.dungeons.spot_for); none: the item goes
    - the prize stays where it is."""
    from gambit import dungeons as D
    from zora.model.enums import Item, ItemPosition, RoomAction
    from zora.model.rooms import ItemInfo, SecretInfo
    arr = D.arrivals(rooms, {}, ent)
    for c, r in rooms.items():
        if r.item_info.item == Item.NOTHING and c != prize:
            continue
        k = D.spot_for(r.layout_code, table, r.item_position, r.room_type, arr.get(c, set()))
        if k is not None:
            r.item_position = ItemPosition(k)
        elif c != prize:
            r.item_info = replace(ItemInfo(Item.NOTHING), is_dark=r.item_info.is_dark)
            if r.room_action == RoomAction.ALL_DEAD_ITEM:
                r.secret_info = SecretInfo(RoomAction.ALL_DEAD, r.item_position)


def _build_rooms(world, sh, rng):
    """{cell: Room} for one shrine from the built game's levels (the host's enemy set; the guardian its boss set)."""
    from zora.model.enums import Enemy, Item, RoomAction, RoomType
    from zora.model.rooms import ItemInfo, SecretInfo, EnemyInfo
    from gambit.shrines import _usable, GUARDS
    host = world.levels[sh["host"] - 1]
    same = [lv for lv in world.levels if lv.level_num != 9 and lv.enemy_sprite_set == host.enemy_sprite_set]
    bosses = [(lv, r) for lv in world.levels if lv.boss_sprite_set == host.boss_sprite_set
              for r in _rooms(lv).values() if r.enemy in GUARDS and _usable(r)]
    if not bosses:
        raise RuntimeError(f"shrine {sh['letter']}: no guardian for level {sh['host']}")
    cards = [(lv, r) for lv in same for r in _rooms(lv).values()
             if _usable(r) and r.enemy not in GUARDS and r.enemy != Enemy.HUNGRY_GORIYA]
    plain = [(lv, r) for lv, r in cards if r.enemy == Enemy.NOTHING or r.room_type == RoomType.TRIFORCE_ROOM]
    ent0 = next(r for r in host.rooms if r.room_num == host.entrance_room)
    cells, ent, guard, prize = sh["cells"], sh["entrance"], sh["guardian"], sh["prize"]
    for tries in range(100):
        glv, groom = rng.choice(bosses)
        others = [c for c in cells if c not in (ent, guard, prize)]
        picks = rng.sample(cards, min(len(cards), len(others)))
        while len(picks) < len(others):
            picks.append(rng.choice(cards))
        src = {ent: (host, ent0), guard: (glv, groom), prize: rng.choice(plain or cards)}
        src.update(zip(others, picks))
        rooms = {}
        for c, (lv, r0) in src.items():
            r = copy.deepcopy(r0)
            r.room_num = c
            r.enemy_info = _qty(lv, host, r.enemy_info)
            item = r.item_info.item
            keep = Item.NOTHING                 # (the drops: dealt after the walls, _drops)
            dark = r.item_info.is_dark
            r.item_info = replace(ItemInfo(keep), is_dark=dark)
            act = r.room_action if r.room_action in (RoomAction.ALL_DEAD, RoomAction.ALL_DEAD_ITEM) else RoomAction.NONE
            if act == RoomAction.ALL_DEAD_ITEM and keep == Item.NOTHING:
                act = RoomAction.ALL_DEAD
            r.secret_info = SecretInfo(act, r.item_position)
            if r.movable_block:
                r.layout_info = replace(r.layout_info, movable_block=False)
            rooms[c] = r
        code = sh["item"]
        rooms[prize].item_info = replace(ItemInfo(Item(0 if _ext(code) else code)), is_dark=False)
        rooms[prize].enemy_info = EnemyInfo(Enemy.NOTHING)
        rooms[prize].secret_info = SecretInfo(RoomAction.NONE, rooms[prize].item_position)
        rooms[guard].secret_info = SecretInfo(RoomAction.ALL_DEAD, rooms[guard].item_position)
        if not _walls(rooms, cells, ent, guard, prize, rng, deep=tries < 60):   # (late: any depth - it still
                                                                               #  waits behind the guardian)
            continue
        _drops(rooms, (ent, guard, prize), rng)
        from gambit.roar import sound_of        # (owner 2026-12-25: the rooms next to the guardian's roar while it
        snd = sound_of(rooms[guard].enemy)      #  lives - as Ganon's; the level's boss room the guardian's, $6BBC)
        for q in (guard - 16, guard + 16, guard - 1, guard + 1):
            if q in rooms and (abs(q - guard) == 16 or q // 16 == guard // 16):
                rooms[q].item_info = replace(rooms[q].item_info, boss_sound=snd)
        _spots(rooms, ent, list(host.item_position_table), prize)
        sh["guardian_from"] = glv.level_num
        sh["boss"] = groom.enemy.name
        return rooms
    raise RuntimeError(f"shrine {sh['letter']}: no doors")


def apply(out: bytearray, src: bytes) -> None:
    """The shrines into the built game (see the module's docstring)."""
    if not CUR.get("shrines"):
        return
    from . import dshuffle, levels as LV
    dshuffle._z()
    from zora.model.levels import LevelBlock
    from zora.model.rooms import Room
    from zora.rom.serialize.levels import encode_level_block
    from zora.generate.shapes.minimap import synthesize_minimap
    shrines = CUR["shrines"]
    grids = {n: LV.grid_of(out, n) for n in range(1, 10)}
    world = _world(src, out, grids)
    rng = random.Random(f"z1rpg-shrines-rooms-{CUR['seed']}")
    for sh in shrines:
        rooms = _build_rooms(world, sh, rng)
        blk = LevelBlock([Room.blank(i) for i in range(128)])
        for c, r in rooms.items():
            blk[c] = r
        enc = encode_level_block(blk, 0x03)
        at = R.off(6, LV.BLOCKS[sh["grid"]])
        for t in range(6):
            for c in sh["cells"]:
                out[at + 0x80 * t + c] = enc[0x80 * t + c]
    # the overworld: two door repair caves, a money making game and a small secret
    from .rando import LEVEL_BLOCK_DEST
    B = R.off(6, LEVEL_BLOCK_DEST)
    orng = random.Random(f"z1rpg-shrines-ow-{CUR['seed']}")
    by = lambda d: [s for s in range(128) if out[B + s] >> 2 == d]
    picks = []
    for d, n in ((DOOR_REPAIR, 2), (GAMBLE, 1), (SMALL_SECRET, 1)):
        opts = by(d)
        picks += orng.sample(opts, min(n, len(opts)))
    spare = [s for d in (DOOR_REPAIR, GAMBLE, SMALL_SECRET) for s in by(d) if s not in picks]
    while len(picks) < 4:                       # (too few of one kind: another of the three)
        picks.append(spare.pop(orng.randrange(len(spare))))
    orng.shuffle(picks)
    for k, s in enumerate(picks):
        out[B + s] = (out[B + s] & 0x03) | (DESTS[k] << 2)
        shrines[k]["screen"] = s
    from . import smuggler                     # (owner 2026-12-24: the smuggler, one seed in three; the hint)
    smuggler.plan(out, CUR["seed"], shrines, CUR["rpg"], CUR.get("gamb", False))
    # bank 6: the load wrappers (chained to what the table holds: z1rpg.bonus' may be there)
    t = R.off(6, LOAD_TABLE)
    prev_blk, prev_inf = out[t] | out[t + 1] << 8, out[t + 2] | out[t + 3] << 8
    recs = []
    for sh in shrines:
        md, cmds, ms, mc = synthesize_minimap(set(sh["cells"]))
        mem = LV.MEMORY[sh["grid"]]
        recs.append(bytes([sh["entrance"], sh["prize"], sh["guardian"], ms, mc, mem & 0xFF, mem >> 8]) + bytes(md)
                    + bytes([len(cmds)]) + bytes(cmds))

    def build6(org):
        a = Asm(org)
        a.label("blk").b(0xA5, 0x10).br(0xD0, "b_lv").abs(0x8D, SHRINE)
        if "on" in smuggler.CUR:                # (the overworld: then the smuggler's screen, once open)
            a.abs(0x20, prev_blk)
            smuggler.unlock(a, shrines)
            a.b(0x60)
        else:
            a.abs(0x4C, prev_blk)
        a.label("b_lv").abs(0xAE, SHRINE).br(0xF0, "b_v")
        a.abs(0xBD, "blo").b(0x85, 0x00).abs(0xBD, "bhi").b(0x85, 0x01).abs(0x20, BLOCK_SRC).abs(0x4C, COPY)
        a.label("b_v").abs(0x4C, prev_blk)
        a.label("inf").abs(0x20, prev_inf).b(0xA5, 0x10).br(0xF0, "i_x").abs(0xAE, SHRINE).br(0xD0, "i_s")
        a.label("i_x").b(0x60)
        a.label("i_s").abs(0xBD, "rlo").b(0x85, 0x00).abs(0xBD, "rhi").b(0x85, 0x01).b(0xA0, 0x00)
        for at in (0x6BAD, 0x6BAE, 0x6BBC, 0x6BAB, 0x6BAC, 0x6BAF, 0x6BB0):  # way in, prize, guardian, map, memory
            a.b(0xB1, 0x00).abs(0x8D, at).b(0xC8)
        a.b(0xA2, 0x00).label("i_m").b(0xB1, 0x00).abs(0x9D, 0x6BBD).b(0xC8, 0xE8, 0xE0, 16).br(0xD0, "i_m")
        a.b(0xB1, 0x00, 0x85, 0x02, 0xC8, 0xA2, 0x00)                               # the map's drawing
        a.label("i_c").b(0xB1, 0x00).abs(0x9D, 0x6BCD).b(0xC8, 0xE8, 0xE4, 0x02).br(0xD0, "i_c")
        a.b(0xA9, 0xFF, 0xA2, 0x09).label("i_st").abs(0x9D, 0x6BB2).b(0xCA).br(0x10, "i_st")   # no stairs
        a.b(0x60)
        a.label("blo").b(0, *[LV.BLOCKS[sh["grid"]] & 0xFF for sh in shrines])
        a.label("bhi").b(0, *[LV.BLOCKS[sh["grid"]] >> 8 for sh in shrines])
        a.label("rlo").b(0)
        a.out += [("lo", f"r{k}") for k in range(4)]
        a.label("rhi").b(0)
        a.out += [("hi", f"r{k}") for k in range(4)]
        for k, r in enumerate(recs):
            a.label(f"r{k}").b(*r)
        return a
    a = build6(space.next_free(out, "bank6"))
    a.final()
    a = build6(space.next_free(out, "bank6"))
    assert space.alloc(out, "bank6", a.final()) == a.org
    out[t:t + 4] = bytes([a.labels["blk"] & 0xFF, a.labels["blk"] >> 8, a.labels["inf"] & 0xFF, a.labels["inf"] >> 8])
    # bank 5: the overworld's door into a level, the label
    hosts = [sh["host"] for sh in shrines]

    def build5(org):
        e = Asm(org)
        e.label("e").b(0x4A, 0x4A, 0xC9, DESTS[0]).br(0x90, "lv").b(0xE9, DESTS[0] - 1).abs(0x8D, SHRINE)
        e.b(0xAA).abs(0xBD, "host").b(0x85, 0x10, 0x60)
        e.label("lv").b(0x85, 0x10, 0xA9, 0x00).abs(0x8D, SHRINE).b(0x60)
        e.label("host").b(0, *hosts)
        e.label("lab").abs(0xAD, SHRINE).br(0xD0, "shr").abs(0xAD, 0x6BB1).br(0xD0, "has").abs(0x4C, 0xB01A)
        e.label("has").abs(0x4C, 0xB02F)
        e.label("shr").abs(0xAE, 0x0301).b(0xA0, 0x00)
        e.label("cp").abs(0xB9, "rec").abs(0x9D, 0x0302).b(0xE8, 0xC8, 0xC0, 10).br(0xD0, "cp")
        e.abs(0xAD, SHRINE).b(0x18, 0x69, LETTER_TILES[0] - 1).abs(0x9D, 0x0302).b(0xE8)
        e.b(0xA9, 0xFF).abs(0x9D, 0x0302).abs(0x8E, 0x0301).b(0xA9, 0x00).abs(0x4C, 0xB018)
        e.label("rec").b(0x20, 0x41, 0x08, *WORD, DASH)        # ($2041: as z1rpg.counter writes it)
        return e
    e = build5(space.next_free(out, "bank5"))
    e.final()
    e = build5(space.next_free(out, "bank5"))
    assert space.alloc(out, "bank5", e.final()) == e.org
    R.patch(out, 5, ENTRY_HOOK, ENTRY_BYTES, bytes([0x20, e.labels["e"] & 0xFF, e.labels["e"] >> 8, 0xEA]),
            "shrines: the overworld's level door")
    lab = e.labels["lab"]
    if out[R.off(5, LABEL_HOOK):R.off(5, LABEL_HOOK) + 5] == LABEL_BYTES:
        out[R.off(5, LABEL_HOOK):R.off(5, LABEL_HOOK) + 5] = bytes([0x4C, lab & 0xFF, lab >> 8, 0xEA, 0xEA])
    if out[R.off(5, dshuffle.EXIT_HOOK):R.off(5, dshuffle.EXIT_HOOK) + 4] == dshuffle.EXIT_BYTES:
        dshuffle.exit_hook(out, False)          # (a shrine's way in can be anywhere)
    _take(out, shrines)
    _letters(out, shrines)
    smuggler.hooks(out)
    smuggler.place_hint(out)
    if any(sh["grid"] in (3, 4) for sh in shrines):
        from . import mode, save
        if not mode.RPG and not save.VANILLA_ON[0]:
            save.apply_vanilla(out)             # (grids 3 and 4's room memory kept with RPG off)


def code8(a, g) -> None:
    """(bank 8; z1rpg.gate's SH_TAKE) The room's item taken in a shrine's prize room (z1rpg.shrines' _take): RPG on its
    stat (1-8, at most 255); out of the shrine as with the triforce ($11 and $13 to 0, mode $12)."""
    shrines = CUR.get("shrines")
    if not shrines:
        return
    a.label("SH_TAKE").abs(0x20, 0x730C)                          # (the game's own JSR $730C first, from here)
    a.abs(0xAE, SHRINE).br(0xF0, "sht_x").b(0xA5, 0x10).br(0xF0, "sht_x")
    a.b(0xA5, 0xEB).abs(0xDD, "sht_pr").br(0xD0, "sht_x")
    _kept["fn"] = g.fn("SH_TAKE")
    for k, sh in enumerate(shrines):
        if "stat" not in sh:
            continue
        at, n = STAT_AT[sh["stat"][0]], sh["stat"][1]
        a.b(0xE0, k + 1).br(0xD0, f"sht_s{k}").abs(0xAD, at).b(0x18, 0x69, n).br(0x90, f"sht_c{k}").b(0xA9, 0xFF)
        a.label(f"sht_c{k}").abs(0x8D, at)
        a.label(f"sht_s{k}")
    a.abs(0x20, TRI_EXIT).b(0xA9, 0x12, 0x85, 0x12)
    a.label("sht_x").b(0x60)
    a.label("sht_pr").b(0, *[sh["prize"] for sh in shrines])


ROOM_TAKE = bytes.fromhex("e013d003200c73a504")     # (WRAM; bank 1's copy) the room's item (slot $13): JSR $730C,
                                                    #  then into TakeItem


def _take(out: bytearray, shrines, g=None) -> None:
    """(owner 2026-12-24, as the Gambitomizer's) The room's item taken (slot $13) -> also SH_TAKE (bank 8, through the
    gate from a stub in the fixed bank); Link holds the room's item as he leaves (bank 5's held item: the room's, $AB -
    the triforce's own too)."""
    from .gate import GATE
    fn = _kept["fn"]
    st = bytes([0xA2, fn, 0x4C, GATE & 0xFF, GATE >> 8])
    for region in ("fixed2", "fixed3", "fixed4", "fixed1", "wram1", "bank4"):   # (bank 4: the room item's check's
                                                                                #  caller's bank, $B148)
        if space.left(out, region) >= len(st):
            break
    org = space.alloc(out, region, st)
    c = R.find(out, 1, ROOM_TAKE, "shrines: the room's item taken")
    R.patch(out, 1, c + 4, bytes([0x20, 0x0C, 0x73]), bytes([0x20, org & 0xFF, org >> 8]), "shrines: the prize")
    if out[R.off(5, HELD):R.off(5, HELD) + 2] == HELD_BYTES:
        out[R.off(5, HELD):R.off(5, HELD) + 2] = bytes([0xA5, 0xAB])


def _letters(out: bytearray, shrines) -> None:
    """(owner 2026-12-24, the Gambitomizer's gambit.shrines.letters) The overworld item screen's TRIFORCE gets A B to
    its left and C D to its right, each shrine's letter once its prize is taken (its prize room's memory, bit $10:
    the room memory of its grid). The submenu's row cue for the triforce frame's bottom row writes that row and the
    letters' row into the tile buffer instead (selector 0)."""
    from .levels import MEMORY
    if out[R.off(5, ROW_SITE):R.off(5, ROW_SITE) + 5] != ROW_BYTES:
        return                                  # (something else has the row cue: no letters)
    enc = lambda c: 0x24 if c == " " else ord(c) - 55
    b6 = R.off(6, TRI_ROW)
    bottom = bytes(out[b6:b6 + 15])
    assert bottom[:3] == bytes([0x2B, 0x6A, 0x0C]) and out[b6 + 15] == 0xFF, bottom.hex()
    text = list(bottom) + [0x2B, 0xA9, 0x0E] + [enc(c) for c in "AB TRIFORCE CD"] + [0xFF]
    spots = tuple(15 + 3 + x for x in (0, 1, 12, 13))

    def build(org):
        a = Asm(org)
        a.label("row").b(0xB9, 0x25, 0xB2, 0xC9, TRI_SEL).br(0xF0, "t_go").b(0x60)
        a.label("t_go").b(0xA2, len(text) - 1)
        a.label("t_cp").abs(0xBD, "rec").abs(0x9D, 0x0302).b(0xCA).br(0x10, "t_cp")
        for k, sp in enumerate(spots):
            mem = MEMORY[shrines[k]["grid"]] + shrines[k]["prize"]
            a.abs(0xAD, mem).b(0x29, 0x10).br(0xD0, f"t_k{k}").b(0xA9, 0x24).abs(0x8D, 0x0302 + sp)
            a.label(f"t_k{k}")
        a.b(0xA9, len(text) - 1).abs(0x8D, 0x0301).b(0xA9, 0x00, 0x60)
        a.label("rec").b(*text)
        return a
    a = build(space.next_free(out, "bank5"))
    a.final()
    a = build(space.next_free(out, "bank5"))
    assert space.alloc(out, "bank5", a.final()) == a.org
    r = a.labels["row"]
    out[R.off(5, ROW_SITE):R.off(5, ROW_SITE) + 3] = bytes([0x20, r & 0xFF, r >> 8])


def spoiler() -> str:
    if not CUR.get("shrines"):
        return ""
    from .spoiler import screen_name
    s = "\nShrines:\n"
    for sh in CUR["shrines"]:
        boss = sh.get("boss", "?").replace("_", " ").title()
        s += (f"  Shrine {sh['letter']}: {screen_name(sh['screen'])} - host Level {sh['host']}, {len(sh['cells'])} rooms "
              f"(grid {sh['grid']}), guardian {boss}, prize {_name(sh['item'], CUR['rpg'])}"
              + (f" and {sh['stat'][1]} {sh['stat'][0]}" if "stat" in sh else "") + "\n")
    from . import smuggler
    return s + smuggler.spoiler()
