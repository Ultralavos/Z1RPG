"""Random dungeon shapes (owner 2026-12-15): the build's --dungeons shapes (z1rpg.dshuffle's third choice).

Nine shapes across the four grids (z1rpg.levels: any level in any grid):
  each shape: a random grid and starting square (its way in) and a size class rolled 1-4 from those left -
  1: 15-25 rooms (twice), 2: 20-35 (twice), 3: 25-40 (three times), 4: 30-60 (twice): nine in all (0.219; was
  15-30, 20-35, 30-60 three times each).
  It grows from the way in: the way in rolls 1-x (x: its empty neighbors, its south never - the way out), every
  other room 0-x, in the order they were placed, until the shape has its rooms; a shape that runs out of rooms to
  grow from starts a new segment on an empty square of the grid on the other side of it, within the 8 columns the
  level's map shows (each segment joined to the last by a transport stairway). Squares left over - the holes in
  and around the shapes first - hold the grid's cellars.
  The three biggest shapes are levels 7, 8, 9 at random; the next two 5, 6; then 3, 4; the smallest two 1, 2.

The rooms: each level's people (old men, the bomb upgrade men) where they can be entered from the south, east or
west; the hungry Goriya (7) with a room above him and one east, west or south; a transport stair room in each
segment (open stairs or a push block's, 1Q or 2Q); Zelda (9) with Ganon below her; the stair rooms (1-4: 1, 5-7: 3,
8: 4, 9: 14) - 1-4's to their item cellars, one of 5-7's three, two of 8's and 9's; the rest joined in pairs by
transports. Then every other room of the first quest (not stairs, a way in, a person, the hungry Goriya, Ganon or
Zelda) in one pool, dealt to levels 7, 5, 9, 6, 4, 8, 1, 2, 3 at random; past the pool, random layouts (never a
turnstile, Ganon's or Zelda's; no stairs).
The doors, level by level, room by room from the top left (owner 2026-12-21): each wall to another of the level's
rooms rolls the quest's own mix - 1Q logic DOORS_1Q, 2Q logic DOORS_2Q (z1rpg.q2shuffle's _roll_q2: its walk-throughs
and open doors one-way into a solid wall half the time up to the second quest's count; shutters in push-block stair
rooms up to its count) - a solid or walk-through past the level's quest count rolled again without it and without
locked; locked, bomb and solid walls the same on the other side, an open door or shutter the other side open or a
shutter (half and half, where allowed). The corridor stair room's east,
an old man's north and Zelda's north, east and west are solid; the hungry Goriya's north is open or locked;
Ganon's open and locked doors are shutters, his north (to Zelda) a shutter. A room left out of the level gets an
open door through a solid wall.
The monsters: bosses first - (0.267, owner 2026-12-29) BOSSES_1Q / BOSSES_2Q each level's count (Level 9's
besides Ganon) - each a boss of the level's family (the families of monsters: z1rpg.dshuffle's full shuffle), in rooms that
can hold it; then (0.110 / 0.247, as ZORA's shapes) every other room a group drawn evenly from the first quest groups of the
levels sharing its sprite set, counts of 8 drawn as 6 (lag) - no empty rooms but the ways in and those no group fits.
A shutter in a room left without monsters becomes an open door.
The colors: each level one of ZORA's 23 dungeon color sets (levels 1-8's own, the first's raised clone, its 14
template variants), no two levels alike.
The items: each level's map first (owner 2026-12-21: within MAP_REACH's bomb / walk-through walls of the way in),
then its floor majors, heart container, compass and triforce in random rooms (an item a push block's stairs room holds
stands; else it drops when the room is cleared 80% of the time); then (owner 2026-12-21) the quest's keys, bombs and
rupees in one pool - the quest's own counts (0.246, owner 2026-12-26: no scaling by the shapes' rooms), dealt level
1 to 9 and round again, each empty
room that can hold one in turn by MINOR_DEAL (a kind run out: rolled again among what is left), dropping MINOR_DROP of
the time. The cellars keep their items.
"""
import copy

GRIDS = (1, 2, 3, 4)
# (owner 2026-12-21) the doors' mix by dungeon logic (of 100), as the quests have them
DOORS_1Q = [("open", 26), ("shut", 20), ("bomb", 17), ("lock", 17), ("solid", 20)]
PUSH_SHUT_2Q = {7: 4, 8: 3}             # (owner 2026-12-21: the second quest's shutters in push-block stair rooms)
DOORS_2Q = [("open", 28), ("shut", 24), ("lock", 10), ("bomb", 10), ("walk", 9), ("solid", 19)]
# (owner 2026-12-21) the minor items' deal: a room's chance of one, then its kind (None: nothing) - 1Q, 2Q logic
PUSH_STAIRS_EMPTY = True                # (owner 2026-12-26: 1Q logic - no item in a push-block stair room; 2Q and
LINEAR_Q2 = True                        # (owner 2026-12-26: 2Q logic only - levels 7 and 8 may be snake style)
LAST_SNAKE = set()                      # (the last geometry's snake-style levels: the spoiler / tests)
SNAKE_CHANCE = 0.075                    # (owner 2026-12-26, 2Q logic: 7 and 8 each roll for snake style - about 5% a level
                                        #  as built: a roll whose layout fails is rolled again)
KILL_SHUT_1Q = 1 / 4                    # (owner 2026-12-26, 1Q logic: the same)
KILL_SHUT = 1 / 3                       # (owner 2026-12-26, 2Q logic: a kill room's open door a shutter this often)
BIG3_MAX = 120                          # (owner 2026-12-26: levels 7-9's rooms together, at most)
TCHAOS = False                          #  Total chaos can have one - z1rpg.dshuffle sets TCHAOS)
MINOR_FIRST = 4                         # (owner 2026-12-26: the first sweep's minor items a level, then on)
MINOR_DEAL = {False: (0.50, [("key", 45), ("bomb", 20), ("rupee", 15), (None, 20)]),
              True: (0.40, [("key", 50), ("bomb", 15), ("rupee", 20), (None, 15)])}
MINOR_DROP = 0.80                       # (a dealt minor item drops when the room is cleared; else it stands)
# (owner 2026-12-21) the map, the first of a level's unique items, at most this many bomb / walk-through walls past
# the way in (its own count as open): (walk-throughs allowed, how many) - 1Q logic, 2Q logic
MAP_REACH = {False: {n: (False, 0 if n <= 6 else 1) for n in range(1, 10)},
             True: {**{n: (False, 0) for n in range(1, 5)}, **{n: (False, 1) for n in range(5, 9)}, 9: (True, 2)}}


def _pick(rng, kinds):
    """One of kinds ((kind, weight)) by weight."""
    x = rng.random() * sum(w for _, w in kinds)
    for k, w in kinds:
        x -= w
        if x < 0:
            return k
    return kinds[-1][0]


def _map_cost(cells, walls, links, starts, walk_ok, WT, Side, q2=False):
    """(owner 2026-12-21) Each cell's fewest bomb (and, walk_ok, walk-through) walls on the way from starts - a wall
    of a way in's own room counts as open; locked doors and shutters open. {cell: count} (a cell past a walk-through
    with walk_ok off: left out)."""
    import heapq
    OPENS = (WT.OPEN_DOOR, WT.SHUTTER_DOOR, WT.LOCKED_DOOR_1, WT.LOCKED_DOOR_2)
    WALKS = (WT.WALK_THROUGH_WALL_1, WT.WALK_THROUGH_WALL_2)
    lk = {}
    for ln in links:
        lk.setdefault(ln[0], set()).add(ln[1])
        if len(ln) == 2 or not q2:             # (2Q logic: a longer link is a one-way transport)
            lk.setdefault(ln[1], set()).add(ln[0])
    best = {c: 0 for c in starts}
    todo = [(0, c) for c in starts]
    while todo:
        d, c = heapq.heappop(todo)
        if d > best.get(c, 99):
            continue
        steps = [(q, 0) for q in lk.get(c, ())]
        for sd in Side:
            q = _nb(c).get({Side.NORTH: "N", Side.EAST: "E", Side.SOUTH: "S", Side.WEST: "W"}[sd])
            if q not in cells:
                continue
            w = walls[c][sd]
            if w in OPENS:
                steps.append((q, 0))
            elif w == WT.BOMB_HOLE or (walk_ok and w in WALKS):
                steps.append((q, 0 if c in starts or q in starts else 1))
        for q, k in steps:
            if q in cells and d + k < best.get(q, 99):
                best[q] = d + k
                heapq.heappush(todo, (d + k, q))
    return best
FILL_MAX = 2                            # (0.110) a drawn group's count index at most (the counts 3, 5, 6, 8: 6)
# ---- (0.267, owner 2026-12-29) enemy variety (with the enemy shuffle: "variety"; set by z1rpg.dshuffle):
#  - the dungeon mixed lists (12-30) written again each seed: each picture set (A 1/2/7, B 3/5/8, C 4/6/9) its own
#    six or seven, two or three of the set's kinds each (some with corner traps or bubbles), each list its old length;
#  - an empty room's group dealt from a shuffled deck (every group once before any again), the second quest levels'
#    groups of the set in it too;
#  - the lag cap only where the monsters that lag would be more than LAG_CAP: traps, bubbles, keese and the other
#    light ones (z1rpg.lag's LIGHT) not counted.
VARIETY = False
VANILLA_MIXES = {}                      # (code: the game's list - z1rpg.dshuffle reads them)
Q2_GROUPS = {}                          # (sprite set name: the second quest levels' groups)
FRESH = {}                              # (code: this build's list)
MIX_SET = {}                            # (code: its sprite set name)
MIX_CODES = range(0x6D, 0x80)           # (mixed groups 12-30: the dungeons')
MIX_KINDS = {0x05, 0x06, 0x0B, 0x0C, 0x12, 0x13, 0x15, 0x16, 0x17, 0x1B, 0x1C, 0x1D, 0x23, 0x24, 0x27, 0x28,
             0x2A, 0x30}                # (Goriyas, Darknuts, Vire, Zol, Gel, Pols Voice, Like Like, Keese, Wizzrobes,
                                        #  Wallmaster, Rope, Stalfos, Gibdo)
HEAVY = {0x05, 0x06, 0x0B, 0x0C, 0x12, 0x13, 0x17, 0x28, 0x2A, 0x30}     # (z1rpg.lag's: the ones that lag)
TRAPS, BUBBLES, KEESE = 0x4A, (0x2B, 0x2C, 0x2D), (0x1B, 0x1C, 0x1D)
LAG_CAP = 6
MIX_SPLIT = {"A": 6, "B": 6, "C": 7}


def heavy_in(members) -> int:
    return sum(1 for m in members if m in HEAVY)


def fresh_mixes(rng, kinds: dict) -> None:
    """FRESH, MIX_SET: the dungeon lists dealt to the sets and written again. kinds: {set name: [codes]}."""
    FRESH.clear()
    MIX_SET.clear()
    codes = list(MIX_CODES)
    rng.shuffle(codes)
    at = 0
    for s in ("A", "B", "C"):
        for code in codes[at:at + MIX_SPLIT[s]]:
            MIX_SET[code] = s
            n = len(VANILLA_MIXES.get(code, b"\0" * 8))
            ks = list(kinds.get(s, ()))
            if not ks:
                FRESH[code] = VANILLA_MIXES.get(code, bytes(n))
                continue
            pick = rng.sample(ks, min(len(ks), rng.choice((2, 2, 3))))
            roll = rng.random()
            if n == 8 and roll < 0.2:           # (corner traps: their four slots first, never with a Wallmaster)
                pick = [k for k in pick if k != 0x27] or [k for k in ks if k != 0x27][:1] or pick
                body = [TRAPS, 0, 0, 0] + [rng.choice(pick) for _ in range(4)]
            elif n >= 6 and roll < 0.45:        # (bubbles first, two or three)
                b = rng.choice((2, 3))
                body = [BUBBLES[0]] * b + [rng.choice(pick) for _ in range(n - b)]   # (plain bubbles only)
            else:
                body = [pick[i % len(pick)] for i in range(n)]
                rng.shuffle(body)
            FRESH[code] = bytes(_grouped_last(body[:n]))
        at += MIX_SPLIT[s]


def _grouped_last(body: list) -> list:
    """(0.280, Chaos Reigns seed 555: a Like Like in Level 6 drawn as half Tektite, half Wizzrobe; Darknuts in Level 3
    drawn from the boss's tiles) the enemy shuffle (ZORA's PS-EGRP-04) redraws a mixed list from the group of its last
    shuffled monster - but leaves the list alone when a Zol comes after that one, so its monsters stayed while their
    pictures moved to another set. A Zol after the last shuffled monster trades places with it."""
    from .rando import _paths
    _paths()
    from zora.generate.steps.shuffle_enemy_groups import GROUPED_VALUES
    zol = 0x13
    last = max((i for i, v in enumerate(body) if v in GROUPED_VALUES), default=None)
    if last is None:
        return body
    after = [i for i in range(last + 1, len(body)) if body[i] == zol]
    if after:
        j = after[-1]
        body[last], body[j] = body[j], body[last]
    return body
SIZES = (12, 17), (13, 18), (14, 21), (14, 23), (17, 27), (24, 43), (20, 37), (29, 43), (39, 61)  # (owner 2026-12-26:
                                        #  ZORA's per-level rooms, nine rolls - labelled by size as before)
WIDTH = 8                                   # (the level map's window)
MAX_SEGMENTS = 3                            # (a level's stairways: at most 10)
STAIRS = {1: 1, 2: 1, 3: 1, 4: 1, 5: 3, 6: 3, 7: 3, 8: 4, 9: 14}
DEAL_ORDER = (4, 3, 2, 1, 5, 6, 7, 8, 9)    # (owner 2026-12-26: the pool dealt in this order)
# (0.267, owner 2026-12-29) each level's bosses, at least / at most (Level 9: Ganon not counted) - 1Q logic, and 2Q
# logic by the level the game shows (z1rpg.secondq's LABELS)
BOSSES_1Q = {1: (1, 3), 2: (1, 3), 3: (1, 3), 4: (2, 4), 5: (2, 4), 6: (2, 5), 7: (5, 8), 8: (5, 8), 9: (5, 8)}
BOSSES_2Q = {1: (2, 4), 2: (2, 4), 3: (1, 3), 4: (4, 6), 5: (3, 5), 6: (3, 5), 7: (4, 7), 8: (6, 9), 9: (5, 8)}
_Q2 = [False]                           # (make's q2, for _monsters)


NORTH_OK = set()                        # (0.273, z1rpg.dshuffle: (level, content room) of the people who may have a
                                        #  door north - the stat old men; the guardian and the muggers always)


def blocks_north(r) -> bool:
    """(0.273, owner 2026-12-29) A person whose room's north is no way on: hint old men and bomb upgrade men - not the
    stat old men (z1_north), the muggers or Level 9's guardian (gone once taken from / paid / the triforces had)."""
    from zora.model.enums import RoomAction as A
    from zora.model.levels import L9_ENTRY_PERSON
    return bool(r.enemy_info.is_person) and not getattr(r, "z1_north", False) \
        and r.room_action != A.MONEY_OR_LIFE and r.enemy_info.enemy != L9_ENTRY_PERSON


LAST_FOREIGN = {}
LAST_DEAL = {}                          # (0.273: the last deal's stair cards - for the tests)
PUSH_REROLL = 0.75                      # (0.273, owner 2026-12-29: 2Q push blocks - a push block shutter or stair room
                                        #  placed rolls a new one this often, else it stays as it is)
LEVEL_TRIES = 25                        # (0.272: a level's walls dealt again, alone, this often - then its shape grown
REGROWS = 6                             #  again, alone, up to REGROWS times - before all nine start over)


class Retry(Exception):
    pass


def _nb(c):
    r, k = c >> 4, c & 15
    out = {}
    if r > 0:
        out["N"] = c - 16
    if r < 7:
        out["S"] = c + 16
    if k > 0:
        out["W"] = c - 1
    if k < 15:
        out["E"] = c + 1
    return out


def _span_ok(cols, c):
    cs = cols | {c & 15}
    return max(cs) - min(cs) < WIDTH


def way_in_ok(cells, c, nine=False):
    """(0.272, owner 2026-12-29) A room that can be a level's way in: no room of the level south of it (the way out).
    Level 9's also a room north of it for the entry old man (the guardian), and that room leading on - 1 to 3 more
    rooms past him (north, east or west)."""
    if c + 16 in cells:
        return False
    if not nine:
        return True
    g = c - 16
    return c >= 16 and g in cells and any(q in cells for k, q in _nb(g).items() if k != "S")


def pick_way_in(n, segs, rng):
    """(0.272, owner 2026-12-29) The shape has its level number: its way in, at random from every room that can be
    one (way_in_ok) - first in its part, and its part first. With none the shape stays as it was (make's Retry)."""
    cells = {c for sg in segs for c in sg}
    ok = [c for c in sorted(cells) if way_in_ok(cells, c, n == 9)]
    if not ok:
        return
    c = rng.choice(ok)
    k = next(i for i, sg in enumerate(segs) if c in sg)
    sg = segs.pop(k)
    sg.remove(c)
    segs.insert(0, [c] + sg)


def grow(n, taken, rng, cols0=(), max_seg=None, free_start=False):
    """One shape on a grid (taken: its squares in use): [segments: [cells]], its way in first. (0.160) cols0: columns
    another part of the level already uses (the shape stays within the map's 8 with them); max_seg: its segments.
    (0.272) free_start: the first square only where the growing starts, nothing kept free south of it (the way in
    picked later, once the shape has its level: pick_way_in)."""
    max_seg = MAX_SEGMENTS if max_seg is None else max_seg
    cols0 = set(cols0)
    free = [c for c in range(128) if c not in taken and (not cols0 or _span_ok(cols0, c))]
    if not free or max_seg < 1:
        raise Retry
    start = rng.choice(free)
    placed, cols = [start], cols0 | {start & 15}
    out = set() if free_start else {start + 16}    # (the way in's south: the way out, never a room)
    seg = [[start]]
    order, i, seeds = [start], 0, {start}
    while len(placed) < n:
        if i < len(order):
            c = order[i]
            i += 1
            e = [q for sd, q in _nb(c).items() if q not in taken and q not in placed and _span_ok(cols, q)
                 and q not in out]
            if not e:
                continue
            k = rng.randint(1 if c in seeds else 0, len(e))
            k = min(k, n - len(placed))
            for q in rng.sample(e, k):
                placed.append(q)
                cols.add(q & 15)
                order.append(q)
                seg[-1].append(q)
            continue
        if len(seg) >= max_seg:
            raise Retry
        lo, hi = min(cols), max(cols)
        mid = (lo + hi) / 2
        near = lambda q: any(x in placed for x in _nb(q).values())
        cand = [q for q in range(128) if q not in taken and q not in placed and not near(q) and _span_ok(cols, q)
                and q not in out]
        # (the other side of the shape: past its middle from where it has grown most)
        far = [q for q in cand if ((q & 15) - mid) * (1 if (start & 15) <= mid else -1) > 0]
        cand = far or cand
        if not cand:
            raise Retry
        q = rng.choice(cand)
        placed.append(q)
        cols.add(q & 15)
        order.append(q)
        seeds.add(q)
        seg.append([q])
    # (owner 2026-12-15) the segments as they ended up: pieces that grew into each other are one (no transport
    # between rooms that touch); the way in's piece first, the others by where they started
    cells = set(placed)
    pieces, seen = [], set()
    for s in seg:
        if s[0] in seen:
            continue
        piece, todo = [], [s[0]]
        while todo:
            c = todo.pop(0)
            if c in seen or c not in cells:
                continue
            seen.add(c)
            piece.append(c)
            todo += list(_nb(c).values())
        piece.sort(key=lambda c: placed.index(c))
        pieces.append(piece)
    return pieces


def grow_linear(n, taken, rng, parts=None):
    """(owner 2026-12-26, 2Q logic) Snake style: clusters joined by snakes a room wide, with branches: each part (2-3, none
    touching another - the stairways join them) grows a cluster of 3-6 rooms, then from one of its rooms a snake of
    2-4 rooms - to a new cluster, or a dead-end branch. [segments], its way in first."""
    parts = parts or 1
    cuts = sorted(rng.sample(range(8, n - 7), parts - 1)) if parts > 1 and n >= 8 * parts else []
    sizes = [b - a for a, b in zip([0] + cuts, cuts + [n])]
    placed, segs, out = set(), [], set()
    for si, size in enumerate(sizes):
        own, mine = set(), []
        cols = lambda extra=(): {x & 15 for x in placed | own | set(extra)}

        def free(q):
            return (q not in taken and q not in placed and q not in own and q not in out and _span_ok(cols(), q)
                    and not any(x in placed for x in _nb(q).values()))
        starts = [c for c in range(128) if free(c) and (si or c + 16 not in placed)]
        if not starts:
            raise Retry
        if si:                                  # (the next part: away from where the last one ended)
            last = segs[-1][-1]
            starts.sort(key=lambda c: -abs((c & 15) - (last & 15)) - abs((c >> 4) - (last >> 4)))
            starts = starts[:max(1, len(starts) // 3)]
        start = rng.choice(starts)
        if not si:
            out.add(start + 16)                 # (the way in's south: the way out, never a room)

        def add(q):
            own.add(q)
            mine.append(q)

        def hug(q, skip=()):                # (owner 2026-12-26: snake style - rooms a wall's width from the others)
            r, k = q >> 4, q & 15
            ring = [(r + dr, k + dk) for dr in range(-2, 3) for dk in range(-2, 3) if 0 < abs(dr) + abs(dk) <= 2]
            return sum(1 for rr, kk in ring if 0 <= rr < 8 and 0 <= kk < 16 and rr * 16 + kk in own
                       and rr * 16 + kk not in skip)

        def pick(cand, skip=()):
            cand = sorted(set(cand))
            if rng.random() < 0.25:
                return rng.choice(cand)
            best = max(hug(q, skip) for q in cand)
            return rng.choice([q for q in cand if hug(q, skip) >= best - 1])

        def cluster(seed, k):
            grp = {seed}
            add(seed)
            for _ in range(k - 1):
                if len(mine) >= size:
                    return grp
                cand = [q for c in grp for q in _nb(c).values() if free(q)
                        and all(x in grp or x not in own for x in _nb(q).values())]   # (touches its cluster only)
                if not cand:
                    return grp
                q = max(set(cand), key=lambda q: (sum(x in grp for x in _nb(q).values()), rng.random()))
                grp.add(q)
                add(q)
            return grp
        groups = [cluster(start, rng.randint(3, 5))]
        tries = 0
        while len(mine) < size:
            tries += 1
            if tries > 200:
                raise Retry
            g = rng.choice(groups)
            c = rng.choice(sorted(g))
            path, cur = [], c
            for _ in range(rng.randint(3, 7)):
                cand = [q for q in _nb(cur).values() if free(q) and q not in path
                        and all(x == cur or (x not in own and x not in path) for x in _nb(q).values())]
                if not cand:
                    break
                cur = pick(cand, {c})
                path.append(cur)
            path = path[:size - len(mine)]
            if not path or (len(path) < 2 and size - len(mine) > 1):
                continue
            cur = path[-1]
            for q in path:
                add(q)
            left = size - len(mine)
            if left >= 3 and rng.random() < 0.5:   # (a new cluster at the snake's end; else a dead-end branch)
                cand = [q for q in _nb(cur).values() if free(q)
                        and all(x == cur or x not in own for x in _nb(q).values())]
                if cand:
                    groups.append(cluster(pick(cand), min(left, rng.randint(3, 5))) | {cur})
        placed |= own
        segs.append(mine)
    return segs


def geometry(rng, q2=False):
    """The nine shapes: {level: (grid, [segments])}."""
    for attempt in range(400):
        try:
            taken = {g: set() for g in GRIDS}
            while True:                         # (owner 2026-12-26: levels 7-9 - the biggest three - 120 rooms at most)
                sizes = [rng.randint(lo, hi) for lo, hi in SIZES]
                if sum(sorted(sizes)[-3:]) <= BIG3_MAX:
                    break
            rng.shuffle(sizes)
            shapes = []
            for n in sizes:
                for _try in range(30):
                    g = rng.choice(GRIDS)
                    if 128 - len(taken[g]) < n + 20:
                        continue
                    try:
                        seg = grow(n, taken[g], rng, free_start=True)
                    except Retry:
                        continue
                    break
                else:
                    raise Retry
                for s in seg:
                    taken[g] |= set(s)
                shapes.append((n, rng.random(), g, seg))
            shapes.sort(key=lambda t: (-t[0], t[1]))
            levels = []
            for group in ((7, 8, 9), (5, 6), (3, 4), (1, 2)):
                levels += rng.sample(group, len(group))
            out = {lv: (g, seg) for lv, (n, _r, g, seg) in zip(levels, shapes)}
            LAST_SNAKE.clear()
            if q2 and LINEAR_Q2:                # (owner 2026-12-26, 2Q logic only: 7 and 8 snake style, each its own roll)
                for lv in (7, 8):
                    if rng.random() >= SNAKE_CHANCE:     # (each level its own roll)
                        continue
                    g, seg = out[lv]
                    n = sum(len(x) for x in seg)
                    for x in seg:
                        taken[g] -= set(x)
                    for _try in range(300):
                        try:
                            seg2 = grow_linear(n, taken[g], rng)
                            break
                        except Retry:
                            continue
                    else:
                        seg2 = None             # (no room for one: the shape it had)
                    if seg2 is None:
                        for x in seg:
                            taken[g] |= set(x)
                        continue
                    for x in seg2:
                        taken[g] |= set(x)
                    out[lv] = (g, seg2)
                    LAST_SNAKE.add(lv)
            # room for the cellars: 9's segments are at most 3 (10 stairways)
            for g in GRIDS:
                need = sum(len(seg) - 1 + (STAIRS[lv] + 1) // 2 + (1 if lv in (8, 9) else 0)
                           for lv, (gg, seg) in out.items() if gg == g) + 2
                if 128 - len(taken[g]) < need:
                    raise Retry
            return out, taken
        except Retry:
            continue
    raise RuntimeError("shapes: no geometry")


# ---- (owner 2026-12-16) mixed chaos: each level rolls 1-3 - 1 a first quest level's shape, 2 a second quest
# level's, 3 a random shape; Level 9 first (any level of that quest; random: 32-60 rooms), then 1-8 (each vanilla shape
# at most once; 15-35 rooms a random one; owner 2026-12-21: a vanilla shape too small for the level takes a partner). The vanilla shapes go down first,
# where they were when that square is free (two from the same vanilla grid together), else moved along their rows
# or into another grid, each with its way in a random room of it with none of its rooms south; then the random shapes - Level 9's first, then the others from the largest down.
LAST_CHAOS = {}                         # level -> ("1Q" / "2Q", level) or None (a random shape): the last make's
COUNT_CONTENT = False                   # (z1rpg.ichaos: a level's stair rooms counted from its content)
EXTRA_STAIRS = {}       # (z1rpg.ichaos: {level: new item cellars} - the content's block has no square spare for them)


def _stairs(lv) -> list:
    """The level's stairways as the content has them: its own, then z1rpg.ichaos' new item cellars."""
    return list(lv.staircase_rooms) + EXTRA_STAIRS.get(lv.level_num, [])


LAST_NEED = {}                          # (mixed chaos: each level's fewest rooms, the last build's)
CHAOS_SPARE = 0                         # (a vanilla shape's rooms past what the level must hold)
NINE_SIZE, OTHER_SIZE = (32, 60), (15, 35)      # mixed chaos's random shapes' rooms (owner 2026-12-21: 1-8 15-35)
# (owner 2026-12-21) any level whose vanilla shape has too few rooms (its people, stairs, floor items' rooms...: need)
# takes a partner, rolled from a pool of the vanilla shapes left that fit beside it (the two within the map's 8
# columns, no room of one beside a room of the other) and a random shape: Level 9's random partner max(the rooms still
# needed with the two transport rooms joining them, 4) up to what fits, 1-8's max(that, 5) to 15 - 16-30 when 15 is
# still too few; at most MAX_SEGMENTS pieces
NINE_TOTAL = (30, 60)                   # (Level 9 with a vanilla partner: at most 60 rooms; 1-8: PAIR_CAP)
PAIR_CAP = 45
PART_MIN = {9: 4}                       # (a random partner's fewest rooms: 9 4, 1-8 5)
PART_SMALL, PART_BIG = (5, 15), (16, 30)
PARTNER_Q2 = {9: 20, 7: 25, 8: 22}       # (owner 2026-12-19) 2Q logic: a vanilla shape under this many rooms takes a
                                        #  partner (Level 9's treatment)
NINE_ALONE = 15                         # (owner 2026-12-19) Level 9 alone: at least 15 rooms, else a partner
NINE_RANDOM = "R"
CHAOS_RAND = {}                         # level -> (fewest, most) rooms of its random partner (the last roll's)
_PAIRS_CACHE = {}


def _box(cells):
    """A shape's squares as (column, row), its top left (0, 0)."""
    xs, ys = [c & 15 for c in cells], [c >> 4 for c in cells]
    return {((c & 15) - min(xs), (c >> 4) - min(ys)) for c in cells}


def _pieces(pts):
    left, n = set(pts), 0
    while left:
        todo = [left.pop()]
        n += 1
        while todo:
            x, y = todo.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in left:
                    left.discard(q)
                    todo.append(q)
    return n


def _ring(pts):
    return {(x + dx, y + dy) for x, y in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}


def nine_pairs(src, small_under=60):
    """{(quest, level): {(quest, level): [(its squares, the partner's squares) - (column, row), the left column 0]}}
    for the shapes under small_under rooms (those that may be too small for a level), and {(quest, level): the most
    rooms a random partner beside it can have (the squares left in the map's 8 columns, not touching it)}."""
    key = (small_under, tuple(sorted((pk, tuple(sorted(src[pk].room_nums))) for pk in src)))
    if key in _PAIRS_CACHE:
        return _PAIRS_CACHE[key]
    smalls = sorted(pk for pk in src if len(src[pk].room_nums) < small_under)
    box = {pk: _box(sorted(src[pk].room_nums)) for pk in src}
    pairs, spare_ = {}, {}
    for a in smalls:
        A = box[a]
        wa, ha = max(x for x, y in A) + 1, max(y for x, y in A) + 1
        pairs[a] = {}
        for b in sorted(src):
            if b == a:
                continue
            B = box[b]
            if len(A) + len(B) > NINE_TOTAL[1] or _pieces(A) + _pieces(B) > MAX_SEGMENTS:
                continue
            wb, hb = max(x for x, y in B) + 1, max(y for x, y in B) + 1
            ways = []
            for ay in range(9 - ha):
                As = {(x, y + ay) for x, y in A}
                near = As | _ring(As)
                for bx in range(-8, 9):
                    for by in range(9 - hb):
                        Bs = {(x + bx, y + by) for x, y in B}
                        xs = [x for x, y in As | Bs]
                        if max(xs) - min(xs) >= WIDTH or Bs & near:
                            continue
                        m = min(xs)
                        ways.append(({(x - m, y) for x, y in As}, {(x - m, y) for x, y in Bs}))
            if ways:
                pairs[a][b] = ways
        spare = max(len({(x, y) for x in range(lo, lo + WIDTH) for y in range(8)} - A - _ring(A))
                    for lo in range(-(WIDTH - wa), 1))
        spare_[a] = int(spare * 0.6) if _pieces(A) < MAX_SEGMENTS else 0
    _PAIRS_CACHE.clear()
    _PAIRS_CACHE[key] = (pairs, spare_)
    return pairs, spare_


def chaos_roll(rng, sizes=None, need=None, pairs=None, q2=False) -> dict:
    """(owner 2026-12-21) Each level rolls 1-3, Level 9 first: 1 a first quest level's shape, 2 a second quest level's
    (each vanilla shape at most once), 3 a random shape (9: 32-60 rooms, 1-8: 15-35). A vanilla shape with too few
    rooms for the level takes a partner (see NINE_TOTAL's note); none that fits - not drawn for it; none left of
    that quest - a random shape."""
    out, left = {}, {"1Q": list(range(1, 10)), "2Q": list(range(1, 10))}
    pr, spare = pairs or ({}, {})
    need = need or {}
    CHAOS_RAND.clear()

    def thr(n):                                 # (fewer rooms than this: a partner)
        return max(need.get(n, 0), NINE_ALONE if n == 9 else 0, PARTNER_Q2.get(n, 0) if q2 else 0)

    def small(n, q, k):
        return bool(sizes) and sizes[(q, k)] < thr(n)

    def total(n):                               # (the pair's fewest rooms: the two transport rooms joining them)
        return max(thr(n), need.get(n, 0) + 2)

    def vparts(n, q, k):
        a = sizes[(q, k)]
        return sorted(b for b in pr.get((q, k), {}) if b[1] in left[b[0]]
                      and total(n) <= a + sizes[b] <= (NINE_TOTAL[1] if n == 9 else PAIR_CAP))

    def rrange(n, q, k):
        lo = max(total(n) - sizes[(q, k)], PART_MIN.get(n, PART_SMALL[0]))
        most = spare.get((q, k), 0)
        if n == 9:
            hi = most
        elif lo <= PART_SMALL[1]:
            hi = min(PART_SMALL[1], most)
        else:
            lo, hi = max(lo, PART_BIG[0]), min(PART_BIG[1], most)
        return (lo, hi) if lo <= hi else None

    def fits(n, q, k):
        return not small(n, q, k) or bool(vparts(n, q, k)) or rrange(n, q, k) is not None

    def take(n, q, k):
        left[q].remove(k)
        out[n] = (q, k)
        if small(n, q, k):
            opts = vparts(n, q, k) + ([NINE_RANDOM] if rrange(n, q, k) else [])
            b = rng.choice(opts)
            if b == NINE_RANDOM:
                out[n] = (q, k, NINE_RANDOM)
                CHAOS_RAND[n] = rrange(n, q, k)
            else:
                left[b[0]].remove(b[1])
                out[n] = (q, k) + b

    for n in [9] + list(range(1, 9)):
        r = rng.randint(1, 3)
        if r == 3:
            out[n] = None
            continue
        q = "1Q" if r == 1 else "2Q"
        ok = [k for k in left[q] if fits(n, q, k)]
        if not ok:
            out[n] = None
            continue
        take(n, q, rng.choice(ok))
    return dict(sorted(out.items()))


def _segments(cells, ent):
    """A vanilla shape's parts (squares joined side to side), the way in's first and the way in first in it."""
    left, out = set(cells), []
    while left:
        c = ent if ent in left else min(left)
        todo, part = [c], []
        while todo:
            q = todo.pop(0)
            if q in part or q not in left:
                continue
            part.append(q)
            todo += sorted(_nb(q).values())
        left -= set(part)
        out.append(part)
    return out


def geometry_mixed(rng, world, picks, pairs=None):
    """Mixed chaos's nine shapes: {level: (grid, [segments])}."""
    src = {("1Q", lv.level_num): lv for lv in getattr(world, "levels_1q", world.levels)}
    src.update({("2Q", lv.level_num): lv for lv in getattr(world, "levels_2q", [])})
    vanilla = {n: pk for n, pk in picks.items() if pk is not None}
    randoms = sorted(n for n, pk in picks.items() if pk is None)
    pr = (pairs or ({}, {}))[0]
    for attempt in range(400):
        try:
            taken = {g: set() for g in GRIDS}
            home = {}                               # (quest, vanilla grid) -> the grid its shapes went into
            out = {}
            order = list(vanilla)
            rng.shuffle(order)
            for n in sorted((n for n in order if len(vanilla[n]) > 2), reverse=True):   # (0.160: two shapes first -
                order.remove(n)                                                          #  they want room)
                order.insert(0, n)
            for n in order:
                q, k = vanilla[n][:2]
                lv = src[(q, k)]
                cells, ent = sorted(lv.room_nums), lv.entrance_room
                vg = (q, 0 if k <= 6 else 1)
                part = None                         # (0.160) Level 9's partner: a small shape's squares, or "R"
                if len(vanilla[n]) == 4:
                    As, Bs = rng.choice(pr[(q, k)][tuple(vanilla[n][2:])])
                    cells = sorted(y * 16 + x for x, y in As | Bs)
                    vg = None
                elif len(vanilla[n]) == 3:
                    part = NINE_RANDOM
                cols = [c & 15 for c in cells]
                shifts = [d for d in range(-min(cols), 16 - max(cols))]
                tries = []
                grids = list(GRIDS)
                rng.shuffle(grids)
                if vg is not None and vg in home:
                    grids.remove(home[vg])
                    grids.insert(0, home[vg])
                for g in grids:                     # (where it was first, then moved along its rows)
                    tries.append((g, 0))
                for g in grids:
                    sh = [d for d in shifts if d]
                    rng.shuffle(sh)
                    tries += [(g, d) for d in sh]
                for g, d in tries:
                    moved = [c + d for c in cells]
                    if not any(c in taken[g] for c in moved) and 128 - len(taken[g]) - len(moved) >= 12:
                        break
                else:
                    raise Retry
                if vg is not None:
                    home.setdefault(vg, g)
                taken[g] |= set(moved)
                # (owner 2026-12-16) the way in: a random room of the shape with none of its rooms south of it
                ways = [c for c in moved if c + 16 not in set(moved)]
                if n == 9:                          # (0.160) Level 9's: a room north of it (the guardian's), and
                    mv = set(moved)                 #  its piece still whole without it (reached past the guardian)
                    good = [c for c in ways if c - 16 in mv and _pieces({(q & 15, q >> 4) for q in mv - {c}})
                            == _pieces({(q & 15, q >> 4) for q in mv})]
                    ways = good or ways
                segs = _segments(moved, rng.choice(ways))
                if len(segs) > MAX_SEGMENTS:
                    raise Retry
                if part == NINE_RANDOM:             # (0.160) a random shape beside it, not touching it
                    lo, hi = CHAOS_RAND[n]
                    near = set(moved) | {x for c in moved for x in _nb(c).values()}
                    for _try in range(30):
                        try:
                            more = grow(rng.randint(lo, hi), taken[g] | near, rng, {c & 15 for c in moved},
                                        MAX_SEGMENTS - len(segs))
                        except Retry:
                            continue
                        break
                    else:
                        raise Retry
                    for s_ in more:
                        taken[g] |= set(s_)
                    segs += more
                out[n] = (g, segs)
            # the random shapes (owner 2026-12-16): Level 9's 32-60 rooms, built first; the others 15-35 each, its
            # own roll, built from the largest down
            plan_ = [(n, rng.randint(*OTHER_SIZE)) for n in randoms if n != 9]
            plan_.sort(key=lambda t: -t[1])
            if 9 in randoms:
                plan_.insert(0, (9, rng.randint(*NINE_SIZE)))
            for n, size in plan_:
                for _try in range(30):
                    g = rng.choice(GRIDS)
                    if 128 - len(taken[g]) < size + 20:
                        continue
                    try:
                        seg = grow(size, taken[g], rng)
                    except Retry:
                        continue
                    break
                else:
                    raise Retry
                for s_ in seg:
                    taken[g] |= set(s_)
                out[n] = (g, seg)
            for g in GRIDS:                         # (room for the cellars, as geometry's)
                need = sum(len(seg) - 1 + (STAIRS[lv] + 1) // 2 + (1 if lv in (8, 9) else 0)
                           for lv, (gg, seg) in out.items() if gg == g) + 2
                if 128 - len(taken[g]) < need:
                    raise Retry
            return out, taken
        except Retry:
            continue
    raise Retry


def _holes_first(g, taken, rng):
    """The grid's free squares, the holes (pockets of fewer than 3 free squares, or squares against the map's edge
    beside a level) first."""
    free = {c for c in range(128) if c not in taken}
    seen, holes, rest = set(), [], []
    for c in sorted(free):
        if c in seen:
            continue
        piece, todo = set(), [c]
        while todo:
            q = todo.pop()
            if q in piece or q not in free:
                continue
            piece.add(q)
            todo += list(_nb(q).values())
        seen |= piece
        edge = [q for q in piece if (q >> 4) in (0, 7) or (q & 15) in (0, 15)]
        (holes if len(piece) < 3 else rest).extend(sorted(piece))
    rng.shuffle(holes)
    rng.shuffle(rest)
    edge = [q for q in rest if ((q >> 4) in (0, 7) or (q & 15) in (0, 15))
            and any(x in taken for x in _nb(q).values())]
    rest = [q for q in rest if q not in edge]
    return holes + edge + rest


# ---- the plan ---------------------------------------------------------------------------------------------------
def make(world, rng, pushq: bool, D, base_tables, more_ways: int = 0, chaos: bool = False, geo=None, q2: bool = False,
         within: bool = False):
    """Build the nine levels into world (four new blocks). base_tables: (EXTRA, FLOOR_QUEST rooms).
    more_ways: how many more ways in the levels may have in all (0: none - the extra dungeon entrances option off).
    Returns (layout {level: grid}, where {(level, old room): new room} for people, items {(level, old room): new
    cell} for tagged items and cellars, geo, starts {level: {"more": [ways in past the first], "tri": the way in
    the triforce is reached from}}).
    (owner 2026-12-19, the dungeon logic flag) geo: the shapes given ({level: (grid, [[cells, the way in first]])} -
    the vanilla shapes of the other quest's logic); q2: world's levels are the second quest's (z1rpg.secondq - its
    rooms, people, cellars and transports, one-way ones too; its walls: z1rpg.q2shuffle's); within: each level's
    rooms only to its own shape (past them, random layouts)."""
    from dataclasses import replace
    from zora.model.enums import RoomType as T, RoomAction as A, Enemy, Item, WallType as WT, Side, ItemPosition
    from zora.model.levels import LevelBlock
    from zora.model.rooms import Room, WallSet, SecretInfo, ItemInfo, LayoutInfo, EnemyInfo
    from zora.generate.shapes.minimap import command_block, synthesize_minimap
    from gambit.items import BARRED_TYPES
    from .dshuffle import _consts, _barred, Card
    from .rando import MAJOR, HEART, TRIFORCE, MAP, COMPASS
    from . import q2shuffle as q2shuffle_mod
    extra, quests = base_tables
    push, open_stairs = _consts()
    stair_types = [(t, False) for t in (T.NARROW_STAIR_ROOM, T.SPIRAL_STAIR_ROOM)] + \
        [(T.DIAMOND_STAIR_ROOM, True)] + [(t, True) for t in push]
    lvls = {lv.level_num: lv for lv in world.levels}
    # (an empty room reads as Item.NOTHING, $7F; the level block writes it as the dungeons' "no item", $03 - which
    # as a room's item to drop is the magical sword: never deal $7F out as an item, or $03 in as "no item")
    nothing = int(Item.NOTHING)
    SIDES = {"N": Side.NORTH, "E": Side.EAST, "S": Side.SOUTH, "W": Side.WEST}

    # ---- what the first quest has, level by level
    base = {}
    seen_e, seen_b, boss_tpl = {}, {}, {}
    pool, stair_pool = [], []
    minors = []
    for n, lv in lvls.items():
        rooms = {r.room_num: r for r in lv.rooms if r.room_num in lv.room_nums}
        info = dict(people=[], goriya=None, zelda=None, ganon=None, entrance=copy.deepcopy(rooms[lv.entrance_room]),
                    groups=[], majors=[], solids=0, cellars=[copy.deepcopy(s) for s in _stairs(lv)], rooms=len(rooms),
                    qty=lv.qty_table, table=list(lv.item_position_table))
        for c, r in rooms.items():
            e = r.enemy_info.enemy
            seen_e.setdefault(e, set()).add(lv.enemy_sprite_set)
            if e.is_boss:
                seen_b.setdefault(e, set()).add(lv.boss_sprite_set)
                boss_tpl.setdefault(e, (r, n))
            for sd in (Side.EAST, Side.SOUTH):
                q = c + (1 if sd == Side.EAST else 16)
                if q in rooms and (sd != Side.EAST or (c & 15) < 15) and r.walls[sd] == WT.SOLID_WALL:
                    info["solids"] += 1
            code = int(r.item_info.item)
            special = r.room_type in (T.ZELDA_ROOM, T.GANON_ROOM)
            if code != nothing and not special:
                tag = (n, c)
                if extra.get(tag) is not None or tag in quests or code in MAJOR:
                    info["majors"].append(("major", tag, code))
                elif code in (HEART, TRIFORCE, MAP, COMPASS):
                    info["majors"].append(({HEART: "heart", TRIFORCE: "triforce", MAP: "map", COMPASS: "compass"}[code],
                                           tag, code))
                else:
                    minors.append(code)
            if r.is_person:
                pr = copy.deepcopy(r)
                if (n, c) in NORTH_OK:          # (0.273: a stat old man - a door north allowed)
                    pr.z1_north = True
                info["people"].append((c, pr))
            elif e == Enemy.HUNGRY_GORIYA:
                info["goriya"] = (c, copy.deepcopy(r))
            elif r.room_type == T.ZELDA_ROOM:
                info["zelda"] = (c, copy.deepcopy(r))
            elif r.room_type == T.GANON_ROOM:
                info["ganon"] = (c, copy.deepcopy(r))
            elif c != lv.entrance_room:
                # (0.273, owner 2026-12-29) every room a card - the stair rooms too, in their own pile
                stair = D.has_stairs(r)
                card = Card(r, c, n)
                card.item_info = replace(r.item_info, item=Item(nothing), boss_sound=r.item_info.boss_sound.__class__(0))
                act = A.BLOCK_DOOR if r.room_action == A.BLOCK_DOOR else \
                    A.BLOCK_STAIRS if stair and r.room_action == A.BLOCK_STAIRS else A.NONE
                card.secret_info = replace(r.secret_info, trigger=act)
                card.enemy_info = EnemyInfo(Enemy.NOTHING)
                (stair_pool if stair else pool).append(card)
            if e != Enemy.NOTHING and (not e.is_boss or e == Enemy.RUPEE_BOSS) and not r.is_person \
                    and e != Enemy.HUNGRY_GORIYA \
                    and r.room_type not in (T.ZELDA_ROOM, T.GANON_ROOM):
                info["groups"].append(r.enemy_info)
        base[n] = info
    palettes = [(c.palette_0, c.palette_1) for c in pool + stair_pool]
    # (2Q logic) each level's stair rooms: its item cellars, two per two-way transport, one per one-way one
    nstairs, oneways = dict(STAIRS), {n: 0 for n in lvls}
    from . import mode
    if q2 or not mode.RPG or COUNT_CONTENT:     # (RPG off: the game's own counts - 1Q Level 2 has no cellar;
                                                #  1Q chaos: the rolled cellars - z1rpg.ichaos)
        for n, lv in lvls.items():
            rooms = {r.room_num: r for r in lv.rooms if r.room_num in lv.room_nums}
            its = [s for s in _stairs(lv) if s.room_type == T.ITEM_STAIRCASE]
            trs = [s for s in _stairs(lv) if s.room_type == T.TRANSPORT_STAIRCASE]
            ow = [s for s in trs if not (D.has_stairs(rooms[s.left_exit]) and D.has_stairs(rooms[s.right_exit]))]
            oneways[n] = len(ow)
            nstairs[n] = len(its) + 2 * len(trs) - len(ow)
            if n == 2 and q2:                   # (owner 2026-12-19: 2Q Level 2's transport is its segment's)
                nstairs[n] -= 2 * (len(trs) - len(ow))

    colors = None
    from zora.generate.steps.shuffle_dungeon_palettes import color_candidates
    colors = color_candidates(world)            # (from the levels' own, before any change)
    geo_given = geo is not None
    regrow = False                              # (0.272: a level's shape grown again alone - geometry's shapes only)
    reseat = False
    if geo is not None:                         # (the dungeon logic flag: the shapes given)
        geo = dict(geo)
        taken = {g: set() for g in GRIDS}
        for n, (g, segs) in geo.items():
            taken[g] |= {c for s in segs for c in s}
            # (0.173) a level's stairways are at most 10: too many pieces, and the smallest joins a neighbor
            its = sum(1 for s in base[n]["cellars"] if s.room_type == T.ITEM_STAIRCASE)
            room = 10 - its - oneways[n] - (nstairs[n] - its - oneways[n]) // 2
            segs = [list(s) for s in segs]
            while len(segs) - 1 > max(room, 0):
                touch = lambda a, b: any(abs(x - y) == 16 or (abs(x - y) == 1 and x // 16 == y // 16)
                                         for x in a for y in b)
                k = min((i for i in range(1, len(segs)) if any(touch(segs[i], segs[j])
                                                                for j in range(len(segs)) if j != i)),
                        key=lambda i: len(segs[i]), default=None)
                if k is None:
                    break
                j = next(j for j in range(len(segs)) if j != k and touch(segs[k], segs[j]))
                piece = segs.pop(k)
                segs[j - (j > k)] += piece
            geo[n] = (g, segs)
            pick_way_in(n, segs, rng)           # (0.275, owner 2026-12-29: the game's own shapes too - shape rules)
        reseat = True
    elif chaos:                                 # (owner 2026-12-16: mixed chaos)
        LAST_CHAOS.clear()
        sizes = {("1Q", lv.level_num): len(lv.room_nums) for lv in getattr(world, "levels_1q", world.levels)}
        sizes.update({("2Q", lv.level_num): len(lv.room_nums) for lv in getattr(world, "levels_2q", [])})
        need = {n: 1 + len(base[n]["people"]) + (1 if base[n]["goriya"] else 0) + (2 if base[n]["zelda"] else 0)
                + nstairs[n] + len(base[n]["majors"]) + CHAOS_SPARE for n in lvls}   # (way in, people, stairs,
        # the floor items' rooms - owner 2026-12-19: 2Q logic's counts with 2Q logic - and some to spare)
        LAST_NEED.clear()
        LAST_NEED.update(need)
        src = {("1Q", lv.level_num): lv for lv in getattr(world, "levels_1q", world.levels)}
        src.update({("2Q", lv.level_num): lv for lv in getattr(world, "levels_2q", [])})
        pairs = nine_pairs(src, max(list(need.values()) + [NINE_ALONE] + (list(PARTNER_Q2.values()) if q2 else [])))
        LAST_CHAOS.update(chaos_roll(rng, sizes, need, pairs, q2))
        geo, taken = geometry_mixed(rng, world, LAST_CHAOS, pairs)
        for n in sorted(geo):                   # (0.273, owner 2026-12-29: mixed chaos too - the way in picked now
            pick_way_in(n, geo[n][1], rng)      #  each shape has its level)
        reseat = True                           # (a level failing its walls: its way in picked again, its shape kept)
    else:
        geo, taken = geometry(rng, q2)
        regrow = True
        for n in sorted(geo):                   # (0.272, owner 2026-12-29: the way in picked now each shape has its
            if n not in LAST_SNAKE:             #  level - Level 9's with the entry old man's room north of it; was
                pick_way_in(n, geo[n][1], rng)  #  a shape's first square, and a quarter of all tries thrown out)
    layout = {n: geo[n][0] for n in lvls}
    # ---- (0.273, owner 2026-12-29) the deal: the shapes' sizes known, each level's pile gets its way in, its
    # people (kept as they were), its stair rooms (its count, from the stair rooms' pile - two more made a segment past
    # the first), then the rest of the cards one by one: a random card to a random level with room left
    deal_st, deal = {}, {n: [] for n in lvls}
    # (a made stair room - a segment's, or a level short of stair cards: the quest's own stair rooms' layouts; every
    #  stair and push block stair room with 2Q logic or 2Q push blocks)
    seg_types = stair_types if (q2 or pushq) else \
        sorted({(k.room_type, bool(k.movable_block)) for k in stair_pool}, key=lambda t: (int(t[0]), t[1])) or stair_types
    spile = list(stair_pool)
    rng.shuffle(spile)
    slots = {}
    for n in rng.sample(sorted(lvls), len(lvls)):
        segs = geo[n][1]
        size = sum(len(sg) for sg in segs)
        fixed = 1 + len(base[n]["people"]) + (1 if base[n]["goriya"] else 0) \
            + (2 if base[n]["zelda"] and base[n]["ganon"] else 0) + 2 * (len(segs) - 1)
        mine = [k for k in spile if k.lv == n] if within else spile
        # (the 2Q chute: one a level, only with a two-way transport of the level's own - else another card)
        two_way = nstairs[n] - sum(1 for x in base[n]["cellars"] if x.room_type == T.ITEM_STAIRCASE) - oneways[n]
        chutes = 1 if two_way >= 2 else 0
        deal_st[n] = []
        for k in list(reversed(mine)):
            if len(deal_st[n]) >= nstairs[n]:
                break
            if k.room_type == T.VERTICAL_CHUTE_ROOM:
                if not chutes:
                    continue
                chutes -= 1
            deal_st[n].append(k)
        for k in deal_st[n]:
            spile.remove(k)
        slots[n] = max(0, size - fixed - nstairs[n])
    deal_seg = {}                               # (stair cards left: a segment's stair rooms first - 2Q Level 2's own
    for n in rng.sample(sorted(lvls), len(lvls)):   #  transport is its segment's - made only past them)
        mine = [k for k in spile if (k.lv == n or not within) and k.room_type != T.VERTICAL_CHUTE_ROOM]
        deal_seg[n] = mine[:2 * (len(geo[n][1]) - 1)]   # (never the chute: a segment's transport is two-way)
        for k in deal_seg[n]:
            spile.remove(k)
    LAST_DEAL.clear()                           # (the stair cards: dealt, left over; the stair rooms made)
    LAST_DEAL.update(cards=len(stair_pool), need=sum(nstairs.values()), left=len(spile) if not within else None)
    left = list(pool)
    rng.shuffle(left)
    for card in left:
        open_ = [n for n in sorted(lvls) if len(deal[n]) < slots[n] and (not within or n == card.lv)]
        if not open_:
            if within:
                continue
            break
        deal[rng.choice(open_)].append(card)

    LAST_FOREIGN.clear()                        # (0.275: each level's rooms dealt from another level)
    LAST_FOREIGN.update({n: sum(1 for k in deal[n] if k.lv != n) for n in lvls})

    def room_of(card, c):                       # (a dealt card as a room on square c)
        if pushq and (card.action == A.BLOCK_DOOR or D.has_stairs(card)) and rng.random() < PUSH_REROLL:
            from .dshuffle import _pushq        # (2Q push block rooms: all push blocks for a shutter one, all stair
            card = copy.deepcopy(card)          #  rooms - 2Q push block stairs too - for a stair one)
            _pushq(card, rng, D)
        return Room(room_num=c, walls=WallSet(north=WT.SOLID_WALL, east=WT.SOLID_WALL, south=WT.SOLID_WALL,
                                              west=WT.SOLID_WALL),
                    enemy_info=card.enemy_info, layout_info=card.layout_info, item_info=card.item_info,
                    secret_info=card.secret_info, palette_0=card.palette_0, palette_1=card.palette_1)

    def plain_room(c):                          # (no card left: a new plain room)
        ok = [t for t in T if t not in (T.TURNSTILE_ROOM, T.GANON_ROOM, T.ZELDA_ROOM, T.ENTRANCE_ROOM,
                                         T.DIAMOND_STAIR_ROOM, T.NARROW_STAIR_ROOM, T.SPIRAL_STAIR_ROOM)
              and int(t) < 0x2A]
        return _plain(c, rng.choice(ok), False, rng.choice(palettes), Room, WallSet, SecretInfo, ItemInfo,
                      LayoutInfo, EnemyInfo, A, Enemy, Item, nothing, WT)

    def fill_for(n):                            # (the level's dealt cards on its squares left, at random)
        rs = rooms_of[n]
        free = [c for sg in geo[n][1] for c in sg if c not in rs]
        rng.shuffle(free)
        cards = list(deal[n])
        for c in free:
            rs[c] = room_of(cards.pop(), c) if cards else plain_room(c)
    # (owner 2026-12-19) a shape's every part past the first (a part touching no other side to side) gets a transport
    # of its own; the level's own transports are its quest's (2Q Level 2's one only reached its separate part: none)
    blocks = {g: LevelBlock([Room.blank(i) for i in range(128)]) for g in GRIDS}
    for b in blocks.values():                   # (an unused square holds no item)
        for i in range(128):
            b[i].item_info = ItemInfo(Item(nothing))
    for b in world.blocks:
        b.levels.clear()
    where, items = {}, {}
    rooms_of = {}                               # level -> {cell: Room}
    # ---- the special rooms and the stairs, level by level
    stairs_of, links = {}, {}
    special = {}                                # level -> its cells dealt before the pool (people, stairs ...)
    def special_for(n):                     # (0.272: one level's - make's rebuild of a level uses it too)
        g, segs = geo[n]
        cells = [c for s in segs for c in s]
        cellset = set(cells)
        ent = segs[0][0]
        rs = {}
        fixed = {ent}
        rs[ent] = base[n]["entrance"]
        rs[ent].room_num = ent

        def free_cells(pred=lambda c: True):
            return [c for c in cells if c not in rs and pred(c)]
        nb = lambda c: {k: q for k, q in _nb(c).items() if q in cellset}
        from zora.model.levels import L9_ENTRY_PERSON
        # (0.272: Level 9's entry old man first - his one room, before another person can take it)
        for old, r in sorted(base[n]["people"], key=lambda p_: p_[1].enemy != L9_ENTRY_PERSON):
            # (owner 2026-12-19: rooms north of a person are fine - a cut-off part gets a transport's end or a bomb
            # wall; was: never where the north door was the only way on)
            ok = free_cells(lambda c: any(k in nb(c) for k in ("EWS" if blocks_north(r) else "NEWS")))
            if n == 9 and r.enemy == L9_ENTRY_PERSON:   # (0.135, owner 2026-12-17: directly north of the way in)
                ok = [c for c in ok if c == ent - 16 and ent >= 16]
            if not ok:
                raise Retry
            c = rng.choice(ok)
            r.room_num = c
            rs[c] = r
            where[(n, old)] = c
        if base[n]["goriya"]:
            old, r = base[n]["goriya"]
            ok = free_cells(lambda c: "N" in nb(c) and any(k in nb(c) for k in "EWS"))
            if not ok:
                raise Retry
            c = rng.choice(ok)
            r.room_num = c
            rs[c] = r
            where[(n, old)] = c
        # the segments' transports: segment i to segment i + 1
        seg_ends = []
        sdealt = list(deal_seg[n])
        for a, b in zip(segs, segs[1:]):
            ea = [c for c in a if c not in rs]
            eb = [c for c in b if c not in rs]
            if not ea or not eb:
                raise Retry
            pair = [rng.choice(ea), rng.choice(eb)]
            for c in pair:
                if sdealt:
                    rs[c] = room_of(sdealt.pop(), c)
                    continue
                t, blk = rng.choice(seg_types)
                rs[c] = _plain(c, t, blk, rng.choice(palettes), Room, WallSet, SecretInfo, ItemInfo, LayoutInfo,
                               EnemyInfo, A, Enemy, Item, nothing, WT)
            seg_ends.append(pair)
        if base[n]["zelda"] and base[n]["ganon"]:
            ok = free_cells(lambda c: "S" in nb(c) and nb(c)["S"] not in rs and nb(c)["S"] != ent)
            if not ok:
                raise Retry
            z = rng.choice(ok)
            (oz, zr), (og, gr) = base[n]["zelda"], base[n]["ganon"]
            zr.room_num, gr.room_num = z, z + 16
            rs[z], rs[z + 16] = zr, gr
        st = []
        # (0.216, owner 2026-12-21: 2Q logic) a stair room may be the second quest's push-block vertical chute (2Q
        # Level 9's $15): one end of a two-way transport for the counts, one way for the logic - Link comes up east of
        # the chute and leaves east (its east wall open, a bomb wall or a walk-through: z1rpg.q2shuffle), never
        # reaching its stairs; one a level at most, only with a two-way transport of the level's own to be
        # (0.273, owner 2026-12-29: the chute from the pile, dealt only to a level that can have one - placed
        #  first, where it fits: a room of the level east of it, not the way in, Zelda's or Ganon's)
        dealt = sorted(deal_st[n], key=lambda k: k.room_type == T.VERTICAL_CHUTE_ROOM)   # (the chute popped first)
        for _ in range(nstairs[n]):
            if dealt:
                r = room_of(dealt.pop(), 0)
            else:                               # (short of stair cards: one made)
                t, blk = rng.choice(seg_types)
                r = _plain(0, t, blk, rng.choice(palettes), Room, WallSet, SecretInfo, ItemInfo, LayoutInfo,
                           EnemyInfo, A, Enemy, Item, nothing, WT)
            if r.room_type == T.VERTICAL_CHUTE_ROOM:
                ok = free_cells(lambda c: nb(c).get("E") is not None and nb(c)["E"] != ent
                                and not (nb(c)["E"] in rs and rs[nb(c)["E"]].room_type in (T.ZELDA_ROOM, T.GANON_ROOM)))
            else:
                ok = free_cells()
            if not ok:
                raise Retry
            c = rng.choice(ok)
            r.room_num = c
            rs[c] = r
            st.append(c)
        stairs_of[n] = (st, seg_ends)
        rooms_of[n] = rs
        special[n] = set(rs)
    for n in sorted(lvls):
        special_for(n)
    # ---- the pool (0.273: each level's dealt cards)
    for n in sorted(lvls):
        fill_for(n)
    # ---- the cellars
    def cellars_for(n):                     # (0.272: one level's - make's rebuild of a level uses it too)
        g, segs = geo[n]
        st, seg_ends = stairs_of[n]
        cells = set(c for s in segs for c in s)
        cel = base[n]["cellars"]
        item_c = [s for s in cel if s.room_type == T.ITEM_STAIRCASE]
        trans_c = [s for s in cel if s.room_type == T.TRANSPORT_STAIRCASE]
        tpl = trans_c[0] if trans_c else next(s for lv in lvls.values() for s in lv.staircase_rooms
                                              if s.room_type == T.TRANSPORT_STAIRCASE)
        order = list(st)
        rng.shuffle(order)
        order.sort(key=lambda c: rooms_of[n][c].room_type != T.VERTICAL_CHUTE_ROOM)   # (the chute first: popped last)
        out = []
        for s in item_c:
            c = order.pop()
            ns = copy.deepcopy(s)
            ns.return_dest = c
            if ns.return_dest_b is not None:
                ns.return_dest_b = c
            out.append(ns)
        pairs, ones = [], []
        if oneways[n]:                          # (2Q: a one-way transport comes up in a plain room)
            arrive = [c for c in sorted(cells) if c not in special[n] and c != segs[0][0]
                      and rooms_of[n][c].room_type not in (T.ZELDA_ROOM, T.GANON_ROOM)]
            rng.shuffle(arrive)
            for _ in range(oneways[n]):
                if not arrive or not order:
                    raise Retry
                ones.append((order.pop(), arrive.pop()))
        while len(order) >= 2:
            pairs.append((order.pop(), order.pop()))
        assert not order, (n, order)
        pairs += [tuple(p) for p in seg_ends]
        for a, b in pairs + ones:
            ns = copy.deepcopy(tpl)
            ns.left_exit, ns.right_exit = a, b
            if T.VERTICAL_CHUTE_ROOM in (rooms_of[n][a].room_type, rooms_of[n][b].room_type):
                ns.exit_x, ns.exit_y = 0x0C, 0x05       # (east of the chute, as 2Q Level 9's)
            out.append(ns)
            links.setdefault(n, []).append((a, b) if (a, b) not in ones else (a, b, "one"))
        if len(out) > 10:
            raise Retry
        stairs_of[n] = out
    for n in sorted(lvls):
        cellars_for(n)
    # cellar squares on each grid
    for g in GRIDS:
        used = set().union(*[set(c for s in geo[n][1] for c in s) for n in lvls if geo[n][0] == g] or [set()])
        spots = _holes_first(g, used, rng)
        for n in sorted(lvls):
            if geo[n][0] != g:
                continue
            for ns in stairs_of[n]:
                if not spots:
                    raise Retry
                old = ns.room_num
                ns.room_num = spots.pop(0)
                if ns.room_type == T.ITEM_STAIRCASE:
                    items[(n, old)] = ns.room_num
    def rebuild_level(n, new_shape=True):
        """(0.272, owner 2026-12-29) Level n alone again: its shape grown anew on its grid, the same rooms (the
        other levels' squares and cellars kept), its way in, people, stairs, its own dealt rooms back in, its cellars
        and their squares - the other eight as they were."""
        g, segs = geo[n]
        size = sum(len(sg) for sg in segs)
        others = set()
        for m in lvls:
            if m != n and geo[m][0] == g:
                others |= {c for sg in geo[m][1] for c in sg} | {ns.room_num for ns in stairs_of[m]}
        if new_shape:
            for _t in range(30):
                try:
                    seg = grow(size, others, rng, free_start=True)
                except Retry:
                    continue
                break
            else:
                raise Retry
        else:                                   # (mixed chaos: the same shape, another way in)
            seg = [list(sg) for sg in segs]
        pick_way_in(n, seg, rng)
        geo[n] = (g, seg)
        links.pop(n, None)
        special_for(n)
        fill_for(n)
        cellars_for(n)
        used = others | {c for sg in seg for c in sg}
        spots = [c for c in _holes_first(g, used, rng)]
        for ns in stairs_of[n]:
            if not spots:
                raise Retry
            old = ns.room_num
            ns.room_num = spots.pop(0)
            if ns.room_type == T.ITEM_STAIRCASE:
                items[(n, old)] = ns.room_num
    # ---- the doors
    budget = [more_ways] if more_ways and not q2 else None
    sections = {}
    swaps = []
    for n in sorted(lvls):
        # (0.272, owner 2026-12-29) a level whose walls can't be made is dealt its walls again, alone - the others
        # kept (was: all nine shapes thrown out)
        for _try in range(LEVEL_TRIES * (1 + (REGROWS if regrow or reseat else 0))):
            if _try and _try % LEVEL_TRIES == 0:        # (0.272, owner 2026-12-29: still none - the level's shape
                rebuild_level(n, regrow)                #  grown again, alone - mixed chaos: its way in picked again)
            keep = copy.deepcopy((rooms_of[n], special[n], links.get(n), budget))
            try:
                if q2:                          # (2Q logic: the walls as z1rpg.q2shuffle makes them)
                    sections[n] = _doors_q2(n, geo[n][1], rooms_of[n], links.get(n, []), base[n]["solids"], rng, D,
                                            special[n], swaps)
                else:
                    sections[n] = _doors(n, geo[n][1], rooms_of[n], links.get(n, []), base[n]["solids"], rng, D, A,
                                         T, WT, Side, Enemy, budget, special[n],
                                         lambda c, n=n: _way_in(base[n]["entrance"], c), swaps)
                break
            except Retry:
                rooms_of[n], special[n], ln, b = keep
                if ln is not None:
                    links[n] = ln
                if budget is not None:
                    budget[:] = b
                swaps.clear()
        else:
            raise Retry
        # (owner 2026-12-19) an old man moved: where he is; a transport's end moved into a cut-off part: its stairway
        # and link follow
        for sw in [x for x in swaps if x[0] == "person"]:
            for key, c in list(where.items()):
                if key[0] == n and c in sw[1:]:
                    where[key] = sw[2] if c == sw[1] else sw[1]
        for a, y in [x for x in swaps if x[0] != "person"]:
            for ns in stairs_of[n]:
                if ns.room_type == T.TRANSPORT_STAIRCASE:
                    if ns.left_exit == a:
                        ns.left_exit = y
                    elif ns.right_exit == a:
                        ns.right_exit = y
            links[n] = [tuple(y if c == a else c for c in ln[:2]) + tuple(ln[2:]) for ln in links.get(n, [])]
        swaps.clear()
    ways = {n: set(sections[n]) for n in lvls}
    _guardian(lvls, rooms_of, sections, special, where, rng, A, T, WT, Side)
    _guardian_north(lvls, rooms_of, sections, special, where, A, T, WT, Side)
    _people_doors(rooms_of, A, Enemy, WT, Side)
    for n0 in lvls:                             # (0.269) no narrow stair room with a way in from the east: its stairs
        for r0 in rooms_of[n0].values():        #  fill the square inside that door (Link can't pass)
            if r0.room_type == T.NARROW_STAIR_ROOM and r0.walls[Side.EAST] != WT.SOLID_WALL:
                raise Retry
    # ---- the monsters
    _Q2[0] = q2
    if VARIETY:                                 # (each set's kinds - both quests' rooms)
        kinds = {}
        for e, sets in seen_e.items():
            for st in sets:
                if int(e) in MIX_KINDS:
                    kinds.setdefault(st.name, set()).add(int(e))
        for st, eis in Q2_GROUPS.items():
            kinds.setdefault(st, set()).update(int(ei.enemy) for ei in eis if int(ei.enemy) in MIX_KINDS)
        fresh_mixes(rng, {st: sorted(v) for st, v in kinds.items()})
    for n in sorted(lvls):
        _monsters(n, lvls[n], rooms_of[n], ways[n], base, seen_e, seen_b, boss_tpl, lvls, rng, A, T, WT,
                  Side, Enemy, replace)
    if VARIETY:                                 # (a room still naming a dungeon list of another set - a kept room's
        for n in sorted(lvls):                  #  own: a group of its level's set instead, or none)
            st = lvls[n].enemy_sprite_set.name
            pool = [ei for ei in _variety_pool(n, lvls[n], base, lvls, replace)]
            for c, r in rooms_of[n].items():
                v = int(r.enemy_info.enemy)
                if v in MIX_CODES and MIX_SET.get(v) != st:
                    ok = [ei for ei in pool if ei.count_index == r.enemy_info.count_index] or pool
                    r.enemy_info = rng.choice(ok) if ok else r.enemy_info.__class__(Enemy.NOTHING)
    # (owner 2026-12-26, 2Q logic) a room whose shutters open as its monsters die or with its push block: its open
    # doors shutters too; the way in's shutters open doors
    if (q2 and q2shuffle_mod.PER_LEVEL) or (not q2 and q2shuffle_mod.PER_LEVEL_1Q):
        for n in sorted(lvls):
            for c, r in rooms_of[n].items():
                if r.room_action in (A.ALL_DEAD, A.BLOCK_DOOR) and c not in ways[n] \
                        and r.room_type not in (T.ZELDA_ROOM, T.GANON_ROOM) \
                        and not r.enemy_info.is_person:     # (owner 2026-12-27 bug: Level 9's guardian old man)
                    for sd in Side:             # (owner 2026-12-26: a kill room's 1 in 3, a push block's all)
                        if r.walls[sd] == WT.OPEN_DOOR and _nb(c).get(sd.name[0]) in rooms_of[n] \
                                and (r.room_action == A.BLOCK_DOOR or rng.random() < (KILL_SHUT if q2 else KILL_SHUT_1Q)):
                            r.walls[sd] = WT.SHUTTER_DOOR
            for c in ways[n]:
                if c in rooms_of[n]:
                    for sd in Side:
                        if rooms_of[n][c].walls[sd] == WT.SHUTTER_DOOR:
                            rooms_of[n][c].walls[sd] = WT.OPEN_DOOR
    # ---- the items
    elig = lambda c, r, n: (r.item_info.item == Item(nothing) and c not in ways[n] and not r.is_person
                            and r.room_type not in BARRED_TYPES and r.room_type not in (T.ZELDA_ROOM, T.GANON_ROOM)
                            and r.enemy_info.enemy != Enemy.HUNGRY_GORIYA and r.room_action != A.MONEY_OR_LIFE
                            and not (r.room_type == T.VERTICAL_CHUTE_ROOM and r.room_action == A.BLOCK_STAIRS)
                            and not (PUSH_STAIRS_EMPTY and not q2 and not TCHAOS and r.room_action == A.BLOCK_STAIRS))

    def put(r, code):
        r.item_info = replace(r.item_info, item=Item(code))
        if r.room_action == A.BLOCK_STAIRS or r.room_action == A.BLOCK_DOOR:
            return
        if rng.random() < 0.8 and r.enemy_info.enemy != Enemy.NOTHING:   # (no monsters: nothing to clear)
            r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD_ITEM)
    for n in sorted(lvls):
        rs = rooms_of[n]
        # (owner 2026-12-21) the map first, within MAP_REACH's bomb / walk-through walls of the way in (none in
        # reach: the fewest); then the majors, heart container, compass, triforce
        order_k = {"map": -1, "major": 0, "heart": 1, "compass": 3, "triforce": 4}
        for kind, tag, code in sorted(base[n]["majors"], key=lambda t: order_k[t[0]]):
            ok = [c for c, r in rs.items() if elig(c, r, n)]
            if not ok:
                raise Retry
            if kind == "map":
                walk_ok, most = MAP_REACH[bool(q2)][n]
                cost = _map_cost(set(rs), {c: rs[c].walls for c in rs}, links.get(n, []), ways[n], walk_ok, WT,
                                 Side, bool(q2))
                near = [c for c in ok if cost.get(c, 99) <= most]
                if not near:
                    low = min(cost.get(c, 99) for c in ok)
                    near = [c for c in ok if cost.get(c, 99) == low]
                ok = near
            c = rng.choice(ok)
            put(rs[c], code)
            items[tag] = c
    # (owner 2026-12-21) the minor items: the quest's keys, bombs and rupees in one pool (0.246: their own counts);
    # dealt level 1 to 9 (mixed chaos: smallest level first) and round again till dealt, each empty room that can hold
    # one in turn - MINOR_DEAL's chance of one, then its kind (a kind the pool is out of: rolled again among what is
    # left); it drops when the room is cleared MINOR_DROP of the time (push-block rooms, rooms without monsters: it
    # stands)
    from collections import Counter
    KIND = {"key": int(Item.KEY), "bomb": int(Item.BOMBS), "rupee": int(Item.FIVE_RUPEES)}
    have = Counter(minors)                      # (0.246, owner 2026-12-26: the quest's own counts - no scaling by
    ratio = 1.0                                 #  the shapes' rooms against the quest's; mixed chaos's can be huge:
    if chaos:                                   #  scaled up there, never down)
        ratio = max(1.0, sum(len(rooms_of[n]) for n in lvls) / max(1, sum(base[n]["rooms"] for n in lvls)))
    left = {k: round(have[code] * ratio) for k, code in KIND.items()}
    chance, kinds = MINOR_DEAL[bool(q2)]
    # (owner 2026-12-26) the first sweep moves on to the next level once a level has MINOR_FIRST; the rooms it
    # skipped are rolled from level 1 the normal way, then the rounds as before
    skipped = set()
    # (0.265, owner 2026-12-29) mixed chaos: the levels dealt smallest first (rooms; then level number)
    order = sorted(lvls, key=lambda n: (len(rooms_of[n]), n)) if chaos else sorted(lvls)
    for _round in range(301):
        if not any(left.values()):
            break
        for n in order:
            got = 0
            for c in sorted(rooms_of[n]):
                r = rooms_of[n][c]
                if not any(left.values()):
                    break
                if _round == 0 and got >= MINOR_FIRST:
                    skipped.add((n, c))
                    continue
                if _round == 1 and (n, c) not in skipped:
                    continue
                if not elig(c, r, n) or rng.random() >= chance:
                    continue
                k = _pick(rng, kinds)
                if k is not None and not left[k]:
                    k = _pick(rng, [(x, w) for x, w in kinds if x is None or left[x]])
                if k is None:
                    continue
                left[k] -= 1
                got += 1
                r.item_info = replace(r.item_info, item=Item(KIND[k]))
                if r.room_action in (A.BLOCK_STAIRS, A.BLOCK_DOOR) or r.enemy_info.enemy == Enemy.NOTHING:
                    continue
                if rng.random() < MINOR_DROP:
                    r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD_ITEM)
        if not any(elig(c, r, n) for n in lvls for c, r in rooms_of[n].items()):
            break
    minors.clear()
    # ---- into the blocks and the levels
    for n, lv in lvls.items():
        g, segs = geo[n]
        blk = blocks[g]
        for c, r in rooms_of[n].items():
            r.room_num = c
            blk[c] = r
        for ns in stairs_of[n]:
            blk[ns.room_num] = ns
        lv.block = blk
        blk.levels.append(lv)
        cells = sorted(c for s in segs for c in s)
        lv.room_nums = cells
        sts = [ns.room_num for ns in stairs_of[n]]
        lv.staircase_nums = sorted(sts)
        lv.staircase_room_pool = list(sts)
        lv.stairway_data_raw = bytes(sts) + b"\xFF" * (10 - len(sts))
        lv.entrance_room = segs[0][0]
        bosses = [c for c, r in rooms_of[n].items() if r.enemy_info.enemy.is_boss
                  and r.enemy_info.enemy != Enemy.HUNGRY_GORIYA]
        lv.boss_room = bosses[0] if bosses else lv.entrance_room
        md, cmds, ms, mc = synthesize_minimap(set(cells))
        lv.map_data, lv.map_start, lv.map_cursor_offset = md, ms, mc
        lv.map_ppu_commands = command_block(cmds, lv.map_ppu_commands)
        lv.triforce_room_ptr = None
    world.blocks = [blocks[g] for g in GRIDS]
    # (owner 2026-12-15) the levels' colors, drawn last (the shapes the same as without them): nine of ZORA's 23
    # color sets (levels 1-8's own, the first's raised clone and 14 template variants of it:
    # zora.generate.steps.shuffle_dungeon_palettes), each once
    for n, k in zip(range(1, 10), rng.sample(range(len(colors)), 9)):
        lvls[n].set_color_sets(*colors[k])
    starts = {}
    for n in sorted(lvls):
        ent = geo[n][1][0][0]
        more = [c for c in sections[n] if c != ent]
        tri = next((c for c, r in rooms_of[n].items() if int(r.item_info.item) == TRIFORCE), None)
        starts[n] = {"more": more, "tri": next((w for w, cs in sections[n].items() if tri in cs), ent)}
    return layout, where, items, geo, starts


def _guardian(lvls, rooms_of, sections, special, where, rng, A, T, WT, Side):
    """(owner 2026-12-15) Level 9 with more than one way in: its triforce guardian (the old man above the way in,
    $4B) stands in the section Ganon is in - his room changes places with one there that can hold him (no way in,
    stairs or person; a solid north; a way in from the south, east or west), each keeping its cell's walls."""
    from zora.model.levels import L9_ENTRY_PERSON
    secs = sections.get(9, {})
    if len(secs) < 2:
        return
    rs = rooms_of[9]
    sec_of = {c: w for w, cs in secs.items() for c in cs}
    g = next((c for c, r in rs.items() if r.is_person and r.enemy == L9_ENTRY_PERSON), None)
    ganon = next((c for c, r in rs.items() if r.room_type == T.GANON_ROOM), None)
    if g is None or ganon is None or sec_of.get(g) == sec_of.get(ganon):
        return
    ok = [c for c in sorted(secs[sec_of[ganon]]) if c not in special and c not in secs
          and not rs[c].is_person and rs[c].room_action not in (A.BLOCK_STAIRS, A.BLOCK_DOOR)
          and rs[c].room_type not in (T.ZELDA_ROOM, T.GANON_ROOM)
          and any(rs[c].walls[sd] != WT.SOLID_WALL for sd in Side)     # (0.273: his north may be a door)
          and not (rs[c].room_type == T.NARROW_STAIR_ROOM and rs[g].walls[Side.EAST] != WT.SOLID_WALL)]   # (0.269:
          # its stairs block its east - Static Scenery seed 1094887483's Level 9: an east door Link couldn't pass)
    if not ok:
        raise Retry
    _swap_person(rs, g, rng.choice(ok), where, WT, Side)


def _swap_person(rs, g, c, where, WT, Side):
    """Level 9's person in g and the room in c change places, each keeping its cell's walls."""
    a, b = rs[g], rs[c]
    wa, wb = {sd: a.walls[sd] for sd in Side}, {sd: b.walls[sd] for sd in Side}
    rs[g], rs[c] = b, a
    a.room_num, b.room_num = c, g
    for sd in Side:
        a.walls[sd], b.walls[sd] = wb[sd], wa[sd]
        if a.walls[sd] == WT.SHUTTER_DOOR:      # (a person's room has no shutters)
            a.walls[sd] = WT.OPEN_DOOR
    for k, v in list(where.items()):
        if k[0] == 9 and v == g:
            where[k] = c


def _guardian_north(lvls, rooms_of, sections, special, where, A, T, WT, Side):
    """(0.135, owner 2026-12-17) Level 9's triforce guardian stands directly north of his section's way in (Ganon's
    section with more than one): his room changes places with the room there (the way in's north opened if it was
    a wall); his room's other doors (up to 3) are shutters, opened when he is gone (ALL_DEAD: the game leaves him
    out once Link has the 8 triforces - nothing left to kill). No room there (or stairs, a person, Ganon or Zelda,
    another way in): Retry."""
    from dataclasses import replace
    from zora.model.levels import L9_ENTRY_PERSON
    from zora.model.room_grid import neighbor
    if 9 not in lvls:
        return
    rs, secs = rooms_of[9], sections.get(9, {})
    g = next((c for c, r in rs.items() if r.is_person and r.enemy == L9_ENTRY_PERSON), None)
    w = next((w for w, cs in secs.items() if g in cs), None)
    if g is None or w is None:
        return
    c = neighbor(w, Side.NORTH)
    if c != g:
        r = rs.get(c)
        if c is None or r is None or c not in secs[w] or c in secs or (c in special.get(9, ()) and c != g) \
                or r.is_person or r.room_action in (A.BLOCK_STAIRS, A.BLOCK_DOOR) \
                or r.room_type in (T.ZELDA_ROOM, T.GANON_ROOM) \
                or (r.room_type == T.NARROW_STAIR_ROOM and rs[g].walls[Side.EAST] != WT.SOLID_WALL):
            raise Retry
        _swap_person(rs, g, c, where, WT, Side)
    r = rs[c]
    r.walls[Side.SOUTH] = rs[w].walls[Side.NORTH] = WT.OPEN_DOOR      # (0.142: open, as the game's)
    # (0.142, owner 2026-12-17) the way in's only door the north one: east and west walled up (both sides) - every
    # room of the section still reached through the guardian's room (a wall opened elsewhere if not; else Retry)
    for sd in (Side.EAST, Side.WEST):
        m = neighbor(w, sd)
        rs[w].walls[sd] = WT.SOLID_WALL
        if m in rs:
            rs[m].walls[sd.opposite] = WT.SOLID_WALL
    cells = set(secs[w])
    # (0.160) only the way in's own piece of the level (rooms side by side): the others are reached by their stairs
    piece, todo = {w}, [w]
    while todo:
        x = todo.pop()
        for sd in Side:
            m = neighbor(x, sd)
            if m in cells and m not in piece:
                piece.add(m)
                todo.append(m)
    cells = piece

    def reached():
        seen, todo = {w}, [w]
        while todo:
            x = todo.pop()
            for sd in Side:
                m = neighbor(x, sd)
                if m in cells and m not in seen and rs[x].walls[sd] != WT.SOLID_WALL \
                        and rs[m].walls[sd.opposite] != WT.SOLID_WALL:
                    seen.add(m)
                    todo.append(m)
        return seen

    def can_open(x, sd):                        # (not the way in's own sides; no person's north)
        m = neighbor(x, sd)
        return x != w and m != w and not (blocks_north(rs[x]) and sd == Side.NORTH) \
            and not (blocks_north(rs[m]) and sd == Side.SOUTH) \
            and not (rs[x].room_type == T.NARROW_STAIR_ROOM and sd == Side.EAST) \
            and not (rs[m].room_type == T.NARROW_STAIR_ROOM and sd == Side.WEST) \
            and T.ZELDA_ROOM not in (rs[x].room_type, rs[m].room_type)    # (0.273: Zelda's only door: Ganon's)
    seen = reached()
    while not cells <= seen:                    # the rooms cut off: a wall to the reached ones opened
        pair = next(((x, sd) for x in sorted(seen) for sd in Side
                     if neighbor(x, sd) in cells - seen and can_open(x, sd)), None)
        if pair is None:
            raise Retry
        x, sd = pair
        m = neighbor(x, sd)
        rs[x].walls[sd] = WT.SHUTTER_DOOR if x == c or rs[x].room_type == T.GANON_ROOM else WT.OPEN_DOOR
        rs[m].walls[sd.opposite] = WT.SHUTTER_DOOR if m == c or rs[m].room_type == T.GANON_ROOM else WT.OPEN_DOOR
        seen = reached()                        # (0.273: Ganon's doors shutters, as everywhere)
    for sd in (Side.NORTH, Side.EAST, Side.WEST):
        if r.walls[sd] != WT.SOLID_WALL:
            r.walls[sd] = WT.SHUTTER_DOOR
            m = neighbor(c, sd)                 # (0.215, owner 2026-12-21) the room beyond: an open door to his
            if m in rs:                         #  shutter (was whatever it rolled - a locked door, a bomb wall)
                rs[m].walls[sd.opposite] = WT.OPEN_DOOR
    r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD)


def _people_doors(rooms_of, A, Enemy, WT, Side):
    """(0.273, owner 2026-12-29) The people's doors, last: no shutter in a stat old man's or a hungry Goriya's room
    (open doors); every door of a mugger's room a shutter (they open once he is paid); no shutter south in Level 9's
    guardian's room; a stat old man's or a mugger's north no bomb wall or walk-through (an open door / a shutter -
    the room beyond's side open)."""
    from zora.model.levels import L9_ENTRY_PERSON
    from zora.model.room_grid import neighbor
    BOMBISH = (WT.BOMB_HOLE, WT.WALK_THROUGH_WALL_1, WT.WALK_THROUGH_WALL_2)
    for n, rs in rooms_of.items():
        for c, r in rs.items():
            stat = getattr(r, "z1_north", False)
            mugger = r.room_action == A.MONEY_OR_LIFE
            goriya = r.enemy_info.enemy == Enemy.HUNGRY_GORIYA
            if (stat or mugger) and r.walls[Side.NORTH] in BOMBISH:
                m = neighbor(c, Side.NORTH)
                r.walls[Side.NORTH] = WT.OPEN_DOOR
                if m in rs:
                    rs[m].walls[Side.SOUTH] = WT.OPEN_DOOR
            for sd in Side:
                w = r.walls[sd]
                if w == WT.SOLID_WALL:
                    continue
                if mugger:                      # (a mugger first: 2Q's stat list holds his room too)
                    r.walls[sd] = WT.SHUTTER_DOOR
                elif (stat or goriya) and w == WT.SHUTTER_DOOR:
                    r.walls[sd] = WT.OPEN_DOOR
                elif r.enemy_info.enemy == L9_ENTRY_PERSON and sd == Side.SOUTH and w == WT.SHUTTER_DOOR:
                    r.walls[sd] = WT.OPEN_DOOR


def _way_in(tpl, c):
    """(owner 2026-12-15) a cut-off section's own way in: the level's way in room, at c."""
    r = copy.deepcopy(tpl)
    r.room_num = c
    return r


def _plain(c, t, blk, pal, Room, WallSet, SecretInfo, ItemInfo, LayoutInfo, EnemyInfo, A, Enemy, Item, nothing, WT):
    """A new room of layout t (blk: its push block; a push block layout that isn't an open stair room's shows
    stairs)."""
    from .dshuffle import _consts
    push, _s = _consts()
    from zora.model.enums import RoomType as T
    act = A.BLOCK_STAIRS if (blk and (t in push or t == T.VERTICAL_CHUTE_ROOM)) else A.NONE
    return Room(room_num=c, walls=WallSet(north=WT.SOLID_WALL, east=WT.SOLID_WALL, south=WT.SOLID_WALL,
                                          west=WT.SOLID_WALL),
                enemy_info=EnemyInfo(Enemy.NOTHING), layout_info=LayoutInfo(t, blk), item_info=ItemInfo(Item(nothing)),
                secret_info=SecretInfo(act), palette_0=pal[0], palette_1=pal[1])


def _swap_stair(rs, pairs, special, seen, cells, reach, rng, T, keep=()):
    """(owner 2026-12-19) a part of the level cut off once the walls are up: one end of a two-way transport (its stair
    room in reach, not the narrow one) trades places with a plain room of the cut-off part - kept only if more rooms
    are in reach then. pairs: the transports, [a, b] lists (changed in place); reach(): the cells in reach. Returns
    (old cell, new cell) or None."""
    if not pairs:
        return None
    ends = [(p, i) for p in pairs for i in (0, 1) if p[i] in seen and p[i] in rs
            and rs[p[i]].room_type not in (T.NARROW_STAIR_ROOM, T.VERTICAL_CHUTE_ROOM)]
    away = [c for c in sorted(cells - seen) if c not in special and c not in keep and not rs[c].is_person
            and rs[c].room_type not in (T.ZELDA_ROOM, T.GANON_ROOM)]
    tries = [(p, i, y) for p, i in ends for y in away]
    rng.shuffle(tries)
    have = len(seen)
    for p, i, y in tries[:40]:
        a = p[i]
        rs[a], rs[y] = rs[y], rs[a]
        rs[a].room_num, rs[y].room_num = a, y
        p[i] = y
        if len(reach()) > have:
            if isinstance(special, set):
                special.discard(a)
                special.add(y)
            return a, y
        p[i] = a
        rs[a], rs[y] = rs[y], rs[a]
        rs[a].room_num, rs[y].room_num = a, y
    return None


def _doors(n, segs, rs, links, vanilla_solids, rng, D, A, T, WT, Side, Enemy, budget=None, special=(), way_in=None,
           swaps=None):
    """The level's walls. budget: [ways in left to give] (the extra dungeon entrances option; None: off); special:
    the cells that can't be a way in. Returns {way in: the cells it reaches}."""
    OPEN, SHUT, LOCK, BOMB, SOLID = WT.OPEN_DOOR, WT.SHUTTER_DOOR, WT.LOCKED_DOOR_1, WT.BOMB_HOLE, WT.SOLID_WALL
    S2 = {"N": Side.NORTH, "E": Side.EAST, "S": Side.SOUTH, "W": Side.WEST}
    cells = set(rs)
    ent = segs[0][0]
    walls = {c: {sd: None for sd in Side} for c in cells}

    def nbr(c, k):
        q = _nb(c).get(k)
        return q if q in cells else None

    def shut_ok(c):
        r = rs[c]
        return (c != ent and r.room_action != A.BLOCK_STAIRS and not r.is_person
                and r.enemy_info.enemy != Enemy.HUNGRY_GORIYA)

    def put(c, k, a, b):
        q = nbr(c, k)
        walls[c][S2[k]] = a
        walls[q][S2[k].opposite] = b
    opp = {"N": "S", "S": "N", "E": "W", "W": "E"}
    for c in cells:
        for k, sd in S2.items():
            if nbr(c, k) is None:
                walls[c][sd] = SOLID
    walls[ent][Side.SOUTH] = OPEN
    # the fixed walls
    for c in sorted(cells):
        r = rs[c]
        fixed = []
        if r.room_type == T.NARROW_STAIR_ROOM:
            fixed.append(("E", SOLID, SOLID))
        if blocks_north(r):                     # (0.273: hint old men, bomb upgrade men)
            fixed.append(("N", SOLID, SOLID))
        if r.room_type == T.ZELDA_ROOM:
            fixed += [("N", SOLID, SOLID), ("E", SOLID, SOLID), ("W", SOLID, SOLID), ("S", OPEN, SHUT)]
        if r.enemy_info.enemy == Enemy.HUNGRY_GORIYA:
            t = rng.choice((OPEN, LOCK))
            fixed.append(("N", t, t if t == LOCK else OPEN))
        for k, a, b in fixed:
            if nbr(c, k) is not None:
                put(c, k, a, b)
    solids = 0
    from . import q2shuffle as _q2s
    used = {"pairs": sum(1 for c in cells for k in ("E", "S") if nbr(c, k) is not None)}
    for c in sorted(cells):                     # (top left: rows, then columns - the room numbers' order)
        for k in ("N", "E", "S", "W"):
            if nbr(c, k) is None or walls[c][S2[k]] is not None:
                continue
            q = nbr(c, k)
            if _q2s.PER_LEVEL_1Q:               # (owner 2026-12-26: the level's own first quest mix and caps)
                a, b = _q2s._roll_q2_lv(n, c, q, rng, used, shut_ok, rng.random() < 0.5, WT, _q2s.WALLS_1Q)
                put(c, k, a, b)
                continue
            # (owner 2026-12-21) the first quest's own mix: open 26, shutter 20, bomb 17, locked 17, solid 20; a solid
            # past the level's first quest count rolled again without solid or locked; the other side of an open
            # door or shutter open or a shutter, half and half (where allowed)
            kind = _pick(rng, DOORS_1Q)
            if kind == "solid" and solids >= vanilla_solids:
                kind = _pick(rng, [(k, w) for k, w in DOORS_1Q if k not in ("solid", "lock")])
            if kind in ("open", "shut"):
                a = SHUT if kind == "shut" and shut_ok(c) else OPEN
                b = SHUT if shut_ok(q) and rng.random() < 0.5 else OPEN
            else:
                a = b = {"lock": LOCK, "bomb": BOMB, "solid": SOLID}[kind]
                solids += kind == "solid"
            put(c, k, a, b)
    # Ganon: open and locked doors are shutters
    for c in cells:
        if rs[c].room_type == T.GANON_ROOM:
            for sd in Side:
                if walls[c][sd] in (OPEN, LOCK):
                    walls[c][sd] = SHUT
    # a room left out: an open door through a solid wall
    pairs = [list(p[:2]) for p in links]
    link = {}

    def relink():
        link.clear()
        for a, b in pairs:
            link.setdefault(a, []).append(b)
            link.setdefault(b, []).append(a)
    relink()

    came = {}                                   # (the last dflood's sides Link came into each room from)

    def leaves(c, k):                           # (the last dflood: Link leaves room c by side k)
        return any(D.passes(rs[c].room_type, a, S2[k]) for a in came.get(c, ()))

    def flood(seeds):                           # (room by room: the extra ways in's parts)
        seen, todo = set(), list(seeds)
        while todo:
            c = todo.pop()
            if c in seen:
                continue
            seen.add(c)
            for k, sd in S2.items():
                q = nbr(c, k)
                if q is not None and walls[c][sd] != SOLID and walls[q][sd.opposite] != SOLID:
                    todo.append(q)
            todo += link.get(c, [])
        return seen

    def dflood(seeds):
        # (0.221) by the side Link came in from: a chute or a T room lets him through only some of its sides (D.passes
        # - Static Scenery seed 555's Level 3: the east half of a vertical chute led to two rooms no one could reach)
        states, seen, todo = set(), set(), [(c, None) for c in seeds]
        came.clear()
        while todo:
            c, a = todo.pop()
            if (c, a) in states:
                continue
            states.add((c, a))
            seen.add(c)
            came.setdefault(c, set()).add(a)
            for k, sd in S2.items():
                q = nbr(c, k)
                if q is not None and walls[c][sd] != SOLID and walls[q][sd.opposite] != SOLID \
                        and D.passes(rs[c].room_type, a, sd):
                    todo.append((q, sd.opposite))
            todo += [(t, None) for t in link.get(c, [])]
        return seen
    ways = [ent]
    # (owner 2026-12-15) the extra dungeon entrances: a section cut off from the way in gets its own (a room there
    # with no room of the level below it, in a section of two rooms or more, not a person's, a stair room or another dealt before the pool) - up to
    # one more for levels 1-6, two for 7-9; the sections apart from each other (a wall opened below only joins a
    # cut-off room to one section)
    if budget is not None:
        limit = 2 if n >= 7 else 1
        tried = set()
        while budget[0] > 0 and len(ways) - 1 < limit:
            left = cells - flood(ways) - tried
            if not left:
                break
            part = flood([min(left)])
            tried |= part
            ok = [c for c in sorted(part) if c not in special and c + 16 not in cells
                  and rs[c].room_action not in (A.BLOCK_STAIRS, A.BLOCK_DOOR) and not rs[c].is_person
                  and rs[c].room_type not in (T.ZELDA_ROOM, T.GANON_ROOM)]
            if not ok or len(part) < 2:         # (a lone room: joined as before, not a way in to nothing)
                continue
            c = rng.choice(ok)
            rs[c] = way_in(c)
            walls[c][Side.SOUTH] = OPEN
            ways.append(c)
            budget[0] -= 1
    def _move_person(seen):
        blk = [c for c in sorted(seen) if blocks_north(rs[c])
               and nbr(c, "N") is not None and nbr(c, "N") not in seen]
        to = [t for t in sorted(seen) if t not in special and t not in ways and not rs[t].is_person
              and rs[t].room_type not in (T.ZELDA_ROOM, T.GANON_ROOM) and rs[t].enemy_info.enemy != Enemy.HUNGRY_GORIYA
              and rs[t].room_action != A.BLOCK_STAIRS and any(k in S2 and nbr(t, k) is not None for k in "EWS")]
        tries = [(p_, t) for p_ in blk for t in to]
        rng.shuffle(tries)
        for p_, t in tries[:40]:
            keep = {c: dict(walls[c]) for c in cells}
            rs[p_], rs[t] = rs[t], rs[p_]
            rs[p_].room_num, rs[t].room_num = p_, t
            if nbr(t, "N") is not None:
                put(t, "N", SOLID, SOLID)
            now = dflood(ways)
            pof = {c: w for w in ways for c in flood([w])} if len(ways) > 1 else {}
            cand = [(c, k) for c in sorted(now) for k in S2 if nbr(c, k) is not None and nbr(c, k) not in now
                    and leaves(c, k) and pof.get(nbr(c, k)) in (None, pof.get(c))
                    and not (blocks_north(rs[c]) and k == "N") and not (blocks_north(rs[nbr(c, k)]) and k == "S") and not (blocks_north(rs[nbr(c, k)]) and k == "S")
                    and rs[c].room_type != T.ZELDA_ROOM and rs[nbr(c, k)].room_type != T.ZELDA_ROOM
                    and not (rs[c].room_type == T.NARROW_STAIR_ROOM and k == "E")
                    and not (rs[nbr(c, k)].room_type == T.NARROW_STAIR_ROOM and k == "W")]
            if now >= seen and cand:
                if isinstance(special, set):
                    special.discard(p_)
                    special.add(t)
                swaps.append(("person", p_, t))
                return cand
            rs[p_], rs[t] = rs[t], rs[p_]
            rs[p_].room_num, rs[t].room_num = p_, t
            for c in cells:
                walls[c].update(keep[c])
        return []

    # (owner 2026-12-19) a part still cut off: a transport's end moves into it (if the level has one to spare), else
    # a bomb wall (was: an open door) into it
    def reach_now():
        relink()
        return dflood(ways)
    for _ in range(len(cells) * 2):
        seen = dflood(ways)
        if seen == cells:
            break
        sw = _swap_stair(rs, pairs, special, seen, cells, reach_now, rng, T) if swaps is not None else None
        relink()
        if sw:
            swaps.append(sw)
            for c in sw:                        # (the rooms trade places, the doors stay: a shutter the room
                if not shut_ok(c):              #  can't have opens)
                    for sd in Side:
                        if walls[c][sd] == SHUT:
                            walls[c][sd] = OPEN
            continue
        partof = {c: w for w in ways for c in flood([w])} if len(ways) > 1 else {}
        cand = [(c, k) for c in sorted(seen) for k in S2 if nbr(c, k) is not None and nbr(c, k) not in seen
                and leaves(c, k) and partof.get(nbr(c, k)) in (None, partof.get(c))   # (0.221: the ways in's parts
                # apart - 0.272, owner 2026-12-29: a room no way in reaches joins any one part)
                and not (rs[c].room_type == T.ZELDA_ROOM) and not (rs[nbr(c, k)].room_type == T.ZELDA_ROOM)
                and not (blocks_north(rs[c]) and k == "N") and not (blocks_north(rs[nbr(c, k)]) and k == "S")
                and not (rs[c].room_type == T.NARROW_STAIR_ROOM and k == "E")       # (its stairs block the east)
                and not (rs[nbr(c, k)].room_type == T.NARROW_STAIR_ROOM and k == "W")]
        if not cand and swaps is not None:      # (owner 2026-12-19) only an old man's north leads on: he trades rooms
            cand = _move_person(seen)           #  with a plain room in reach (everything in them moves, the doors stay)
        if not cand:
            raise Retry
        c, k = rng.choice(cand)
        # (0.272, owner 2026-12-29) a bomb wall into the cut-off room, or a shutter (the reached room's monsters
        # cleared opens it)
        if shut_ok(c) and rs[c].enemy_info.enemy != Enemy.NOTHING and rng.random() < 0.5:
            put(c, k, SHUT, OPEN)
        else:
            put(c, k, BOMB, BOMB)
    if dflood(ways) != cells:                   # (0.221: never a room no one reaches)
        raise Retry
    _p = [flood([w]) for w in ways]             # (the ways in's parts still apart)
    if any(a & b for i, a in enumerate(_p) for b in _p[i + 1:]):
        raise Retry
    # (0.173) a room walled in on every side (one a transport comes up in: the way in is the stairs) gets a bomb wall:
    # Link walks out of every room
    own = {}                                    # (each way in's part its own: extra entrances)
    for w in ways:
        for c in flood([w]):
            own.setdefault(c, w)
    for c in sorted(cells):
        if c in ways or any(walls[c][S2[k]] != SOLID for k in S2 if nbr(c, k) is not None):
            continue
        ok = [k for k in S2 if nbr(c, k) is not None and own.get(nbr(c, k)) == own.get(c)
              and rs[nbr(c, k)].room_type != T.ZELDA_ROOM
              and not (blocks_north(rs[c]) and k == "N") and not (blocks_north(rs[nbr(c, k)]) and k == "S")
              and not (rs[c].room_type == T.NARROW_STAIR_ROOM and k == "E")
              and not (rs[nbr(c, k)].room_type == T.NARROW_STAIR_ROOM and k == "W")]
        if not ok:
            raise Retry
        put(c, rng.choice(ok), BOMB, BOMB)
    # (owner 2026-12-15) a room whose push block opens shutters has some: with none, its open doors are shutters;
    # with no open door, one of its key doors or bomb walls is (an open door the other side)
    for c in sorted(cells):
        if rs[c].room_action != A.BLOCK_DOOR:
            continue
        mine = [k for k in S2 if nbr(c, k) is not None]
        if any(walls[c][S2[k]] == SHUT for k in mine):
            continue
        opens = [k for k in mine if walls[c][S2[k]] == OPEN]
        if opens:
            for k in opens:
                walls[c][S2[k]] = SHUT
            continue
        others = [k for k in mine if walls[c][S2[k]] in (LOCK, BOMB)]
        if others:
            put(c, rng.choice(others), SHUT, OPEN)
    for c, r in rs.items():
        for sd in Side:
            r.walls[sd] = walls[c][sd]
    parts = {w: flood([w]) for w in ways}
    assert all(not (parts[a] & parts[b]) for a in ways for b in ways if a < b), (n, ways)
    return parts


def _doors_q2(n, segs, rs, links, vsolids, rng, D, special=(), swaps=None):
    """(the dungeon logic flag, 2Q logic) z1rpg.q2shuffle's walls over a shape's rooms. {way in: the cells it
    reaches}."""
    from zora.model.enums import Side
    from . import q2shuffle
    cells = sorted(c for s in segs for c in s)
    ent = segs[0][0]
    from zora.model.enums import RoomType as T
    pairs = [list(ln) for ln in links if len(ln) == 2]          # (the two-way transports: an end can move)
    ones = [ln for ln in links if len(ln) != 2]
    lk = {}

    def relink():
        lk.clear()
        for a, b in pairs:
            lk.setdefault(a, []).append(b)
            lk.setdefault(b, []).append(a)
        for ln in ones:
            lk.setdefault(ln[0], []).append(ln[1])
    relink()

    def swap(seen, reach):
        def again():
            relink()
            return reach()
        sw = _swap_stair(rs, pairs, special, seen, set(cells), again, rng, T, {c for ln in ones for c in ln[:2]})
        relink()
        if sw and swaps is not None:
            swaps.append(sw)
        return sw
    for _ in range(20):
        got = q2shuffle._doors(n, cells, rs, ent, lk, rng, D, vsolids, shapes=True,
                               swap=swap if swaps is not None else None)
        if got is not None:
            break
    else:
        raise Retry
    walls, _quiet = got
    # (owner 2026-12-21) shutters in push-block stair rooms, as many as the level has in the second quest: the block
    # opens only the stairs, so they never open (Link comes in, never goes out that way) - only where every room is
    # still reached and left again with them shut
    from zora.model.enums import RoomAction as A, WallType as WT
    cap = PUSH_SHUT_2Q.get(n, 0)
    if cap:
        class Tr:
            def __init__(self, rt, w):
                self.room_type, self.walls = rt, w

        def trial():
            out = {}
            for c in cells:
                w = dict(walls[c])
                if rs[c].room_action == A.BLOCK_STAIRS:
                    w = {sd: (WT.SOLID_WALL if t == WT.SHUTTER_DOOR else t) for sd, t in w.items()}
                out[c] = Tr(rs[c].room_type, w)
            return out
        cand = [(c, sd) for c in cells if rs[c].room_action == A.BLOCK_STAIRS for sd in Side
                if not (rs[c].room_type == rs[c].room_type.VERTICAL_CHUTE_ROOM and sd == Side.EAST)
                and walls[c][sd] == WT.OPEN_DOOR and _nb(c).get({Side.NORTH: "N", Side.EAST: "E", Side.SOUTH: "S",
                                                                Side.WEST: "W"}[sd]) in walls]
        rng.shuffle(cand)
        for c, sd in cand:
            if cap <= 0:
                break
            walls[c][sd] = WT.SHUTTER_DOOR
            t = trial()
            if D._reach(t, lk, ent) == set(cells) and D._back(t, lk, ent):
                cap -= 1
            else:
                walls[c][sd] = WT.OPEN_DOOR
    for c in cells:
        for sd in Side:
            rs[c].walls[sd] = walls[c][sd]
    return {ent: set(cells)}


def _variety_pool(n, lv, base, lvls, replace) -> list:
    """(enemy variety) The level's groups: the set's single kinds from both quests (a lagging kind's count capped,
    a light one's kept) and the set's fresh mixed lists at each count the list holds (and the cap allows)."""
    from zora.model.enums import Enemy
    s = lv.enemy_sprite_set.name
    qty = base[n]["qty"]
    out = []
    singles = [ei for m, lm in lvls.items() if lm.enemy_sprite_set == lv.enemy_sprite_set for ei in base[m]["groups"]]
    singles += Q2_GROUPS.get(s, [])
    for ei in singles:
        v = int(ei.enemy)
        if 0x62 <= v:                           # (the mixed lists: this build's own below)
            continue
        if v in HEAVY:
            ei = replace(ei, count_index=min(ei.count_index, FILL_MAX))
        if ei not in out:
            out.append(ei)
    tpl = next((ei for ei in singles), None)
    for code, st in sorted(MIX_SET.items()):
        if st != s or tpl is None:
            continue
        body = FRESH[code]
        for k in range(4):
            sp = body[:qty[k]]                  # (owner 2026-12-29: bubbles only with 3 or more other monsters;
            if any(m in BUBBLES for m in sp) and sum(1 for m in sp if m in MIX_KINDS) < 3:    # traps alone ok)
                continue
            if 3 <= qty[k] <= len(body) and heavy_in(sp) <= LAG_CAP:
                ei = replace(tpl, enemy=Enemy(code), count_index=k)
                if ei not in out:
                    out.append(ei)
    return out


def _monsters(n, lv, rs, ent, base, seen_e, seen_b, boss_tpl, lvls, rng, A, T, WT, Side, Enemy, replace):
    from .dshuffle import _barred, Card
    from zora.model.enums import BossSound
    free = lambda: [c for c, r in rs.items() if c not in ent and r.enemy_info.enemy == Enemy.NOTHING
                    and not r.is_person and r.room_type not in (T.ZELDA_ROOM, T.GANON_ROOM)]

    def fits(r, ei):
        was = r.enemy_info
        r.enemy_info = ei
        bad = _barred(r)
        r.enemy_info = was
        return not bad
    can = lambda e: (lv.enemy_sprite_set in seen_e.get(e, ()) and lv.boss_sprite_set in seen_b.get(e, ()))
    bosses = [e for e in boss_tpl if can(e) and e not in (Enemy.HUNGRY_GORIYA, Enemy.THE_BEAST, Enemy.THE_KIDNAPPED,
                                                         Enemy.RUPEE_BOSS)]   # (the rupee stash: with the groups)
    if _Q2[0]:
        from .secondq import LABELS
        lo, hi = BOSSES_2Q[LABELS.get(n, n)]
    else:
        lo, hi = BOSSES_1Q[n]
    want = rng.randint(lo, hi)
    for _ in range(want if bosses else 0):
        e = rng.choice(bosses)
        tpl, src = boss_tpl[e]
        qty = base[src]["qty"][tpl.enemy_info.count_index]
        k = min(range(4), key=lambda i: (abs(base[n]["qty"][i] - qty), i))
        ei = replace(tpl.enemy_info, count_index=k)
        ok = [c for c in free() if fits(rs[c], ei)]
        if not ok:
            continue
        c = rng.choice(ok)
        r = rs[c]
        r.enemy_info = ei
        r.item_info = replace(r.item_info, boss_sound=tpl.item_info.boss_sound)
        if r.room_action == A.NONE:
            r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD)
    # (0.247, owner 2026-12-26: as ZORA's shapes, SH-ENEMY-03 - no longer the level's own groups first)
    # (0.110, owner 2026-12-15: ZORA's shapes fill, lag in mind) every empty room: a group drawn evenly from
    # the pool - every distinct group (monster and count) of the first quest levels sharing this level's sprite set
    # (ZORA: A 1, 2, 7; B 3, 5, 8; C 4, 6, 9) - redrawn while the room can't hold it; a drawn group's count at most
    # FILL_MAX (the 8s to 6: lag)
    pool = []
    if VARIETY:
        pool = _variety_pool(n, lv, base, lvls, replace)
    else:
        for m, lm in lvls.items():
            if lm.enemy_sprite_set == lv.enemy_sprite_set:
                for ei in base[m]["groups"]:
                    ei = replace(ei, count_index=min(ei.count_index, FILL_MAX))
                    if ei not in pool:
                        pool.append(ei)
    pool.sort(key=lambda ei: (int(ei.enemy), ei.count_index))
    deck = []
    for c in sorted(free()) if pool else ():
        if VARIETY:                             # (a shuffled deck: every group once before any again)
            for _ in range(2 * len(pool) + 2):
                if not deck:
                    deck = pool[:]
                    rng.shuffle(deck)
                ei = deck.pop()
                if fits(rs[c], ei):
                    rs[c].enemy_info = ei
                    break
            continue
        for _ in range(100):
            ei = pool[rng.randrange(len(pool))]
            if fits(rs[c], ei):
                rs[c].enemy_info = ei
                break
    # shutters: an empty room's are open doors; a room with monsters and shutters opens them as they die
    from zora.model.room_grid import neighbor
    for c, r in rs.items():
        shut = [sd for sd in Side if r.walls[sd] == WT.SHUTTER_DOOR]
        if not shut:
            continue
        if r.enemy_info.enemy == Enemy.NOTHING and r.room_action != A.BLOCK_DOOR \
                and r.room_type != T.GANON_ROOM:
            for sd in shut:
                r.walls[sd] = WT.OPEN_DOOR
        elif r.room_action == A.NONE:
            r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD)
