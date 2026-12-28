"""2Q dungeons' room shuffle (owner 2026-12-19): the "2Q" dungeon type (z1rpg.secondq) with dungeon rooms "within"
or "full". The levels keep the second quest's shapes (their cells, grids, maps); their rooms are dealt again.

The piles: every stair room (open stairs or a push block's) in one; Level 9's Zelda, Ganon and its two old men (the
guardian, the hint man or a mugger) set aside; each level keeps a way in, its old men and bomb upgrade men and the
hungry Goriya; every other room in one pile. Full: the stair pile and the room pile are shared by all the levels (a
room only to a level whose monster - and boss - pictures it can be drawn with: z1rpg.dshuffle's families), each level
drawing as many as it gave; within: each level its own.

Level by level (9 first, then 7, 6, 4, 8, 3, 1, 2, 5 - the first quest's full shuffle order): the way in on a cell
with no room of the level below it; in 9 the guardian just north of it, then Zelda with Ganon below her (unless
Shuffle Ganon and Zelda is on: then they are two more of 9's rooms); then the stair rooms on random cells, the old men
(on cells entered from the south, east or west), the hungry Goriya (a room north of him), then the rest.

The items (full): every room's item comes out into its level's pool and is dealt again over the item rooms the level
now has (as the first quest's full shuffle: z1rpg.dshuffle.full_deal); within: each item with its room.

The stairs: random stair rooms go down to the level's item cellars; the rest are joined in pairs by its two-way
transports; each one-way transport (the second quest's: Level 7 two, 8 one, 9 one) from a stair room to a random
room - not a way in, a stair room, a person's, the hungry Goriya's, Zelda's or Ganon's (z1rpg.dshuffle's _access
puts Link down on land he can walk out of the room from).

The walls: random shapes' door making (z1rpg.shapes): each wall to another of the level's rooms rolls 1-4 - open (a
shutter half the time where the room allows), locked, bomb wall (half the time a walk-through wall), solid (a bomb
wall once the level has as many solid walls as its second quest self) - with the second quest's extras, never more
in a level than its second quest self has (CAPS): walk-through walls, one-way walk-throughs (walk-through one side,
solid the other), one-way shutters (in a room whose shutters never open: no monsters, no trigger), open doors into
solid walls. Fixed: an old man's north solid (a mugger's shutters: his open doors, or one wall made one); the
corridor stair room's east; Zelda's north, east and west (her south an open door, Ganon's side a shutter); Ganon's
open and locked doors shutters; the hungry Goriya's north open or locked; a push block that opens shutters gets
some. A room left out: an open door from a room reached (Link's walk: z1rpg/gambit's, one-way walls one way).
"""
import copy
from dataclasses import replace

DRAW = (9, 7, 6, 4, 8, 3, 1, 2, 5)
# (walk-through walls, one-way walk-throughs, one-way shutters, open doors into solid walls) - the second quest's
CAPS = {1: (0, 0, 0, 0), 2: (0, 0, 0, 0), 3: (2, 1, 0, 0), 4: (1, 0, 0, 0), 5: (7, 2, 1, 1), 6: (2, 0, 0, 0),
        7: (3, 0, 5, 0), 8: (0, 0, 4, 0), 9: (10, 4, 8, 5)}
GUARDIAN_ROOM = 0x64
TRIES = 200
DEBUG = {}
GUARDS = set()


class Retry(Exception):
    pass


def shuffle(world, rng, full: bool, D, gz_shuffled: bool, tables) -> tuple:
    """The levels dealt (world changed in place). tables: (EXTRA, FLOOR_QUEST) - the 2Q dungeons'. Returns (where:
    {(level, old room): new cell}, items: {(level, old room): new cell} - the item tables' rooms, foreign:
    {level: rooms from other levels})."""
    from zora.model.enums import RoomType as T, Enemy, Item
    from .dshuffle import Card, _feasible, _item_kind
    extra, floor_quest = tables
    GUARDS.clear()
    quests = {(lv, rm) for lv, rm, _ in floor_quest}
    lvls = {lv.level_num: lv for lv in world.levels}
    nothing = int(Item.NOTHING)
    seen_e, seen_b = {}, {}
    for n, lv in lvls.items():
        for r in lv.rooms:
            if r.room_num in lv.room_nums:
                e = r.enemy_info.enemy
                seen_e.setdefault(e, set()).add(lv.enemy_sprite_set)
                if e.is_boss:
                    seen_b.setdefault(e, set()).add(lv.boss_sprite_set)

    def can(card, n):
        e = card.enemy_info.enemy
        if e == Enemy.NOTHING:
            return True
        lv = lvls[n]
        return lv.enemy_sprite_set in seen_e.get(e, ()) and (not e.is_boss or lv.boss_sprite_set in seen_b.get(e, ()))

    # the cards and their piles
    own, stair_pile, pile, need_st, tokens, compat, solids = {}, [], [], {}, {}, {}, {}
    vanilla = {}
    for n, lv in lvls.items():
        rooms = {r.room_num: r for r in lv.rooms if r.room_num in lv.room_nums}
        vanilla[n] = rooms
        solids[n] = _solid_pairs(rooms)
        own[n], tokens[n], need_st[n] = [], [], 0
        for c in sorted(rooms):
            card = Card(rooms[c], c, n, c == lv.entrance_room)
            card.kind = None
            special = card.room_type in (T.ZELDA_ROOM, T.GANON_ROOM)
            if full and not special:
                code = int(card.item_info.item)
                if code != nothing:
                    kind = _item_kind(code, extra.get((n, c)), (n, c) in quests, nothing)
                    tokens[n].append((kind, (n, c), code))
                    card.had_item = True
                    card.item_info = replace(card.item_info, item=Item(nothing))
            if card.entrance:
                card.kind = "entrance"
            elif n == 9 and c == GUARDIAN_ROOM:
                card.kind = "guardian"
            elif special and not gz_shuffled:
                card.kind = "zelda" if card.room_type == T.ZELDA_ROOM else "ganon"
            elif card.enemy_info.is_person:
                card.kind = "person"
            elif card.enemy_info.enemy == Enemy.HUNGRY_GORIYA:
                card.kind = "goriya"
            elif D.has_stairs(card):
                card.kind = "stairs"
            elif special:
                card.kind = "rest"
            if card.kind == "stairs":
                need_st[n] += 1
                (stair_pile if full else own[n]).append(card)
            elif card.kind is None and full:
                pile.append(card)
            else:
                own[n].append(card)
            if card.kind in (None, "stairs"):
                compat[id(card)] = frozenset(m for m in lvls if can(card, m)) if full else frozenset((n,))
    # the draws (full: from the shared piles, each level as many as it gave)
    sets = {n: list(own[n]) for n in lvls}
    if full:
        caps_r = {n: len(lvls[n].room_nums) - len(own[n]) - need_st[n] for n in lvls}
        caps_s = dict(need_st)
        for pl, caps in ((stair_pile, caps_s), (pile, caps_r)):
            if not _feasible(pl, caps, compat):
                raise Retry
            for n in DRAW:
                for _ in range(caps[n]):
                    cands = [c for c in pl if n in compat[id(c)]]
                    rng.shuffle(cands)
                    for card in cands:
                        pl.remove(card)
                        caps[n] -= 1
                        if _feasible(pl, caps, compat):
                            sets[n].append(card)
                            break
                        pl.append(card)
                        caps[n] += 1
                    else:
                        raise Retry
            assert not pl
        items = _items(lvls, sets, tokens, rng, compat)
    else:
        items = {}
    where, foreign = {}, {}
    for n in DRAW:
        w = _level(lvls[n], sets[n], rng, D, solids[n], vanilla[n], {k.level_num: k.qty_table for k in world.levels})
        where.update({(n, card.old): c for card, c in w.items() if card.lv == n})
        foreign[n] = sum(card.lv != n for card in w)
        for card, c in w.items():
            if card.token is not None:
                items[card.token[1]] = c
    return where, items, foreign


def _solid_pairs(rooms) -> int:
    from zora.model.enums import Side, WallType as WT
    from zora.model.room_grid import neighbor
    return sum(1 for c in rooms for sd in (Side.EAST, Side.SOUTH) if neighbor(c, sd) in rooms
               and rooms[c].walls[sd] == WT.SOLID_WALL and rooms[neighbor(c, sd)].walls[sd.opposite] == WT.SOLID_WALL)


def _items(lvls, sets, tokens, rng, compat) -> dict:
    """Each level's items over the item rooms it has now (z1rpg.dshuffle.full_deal's way). {(level, old room): None}
    (the new cells filled in as the rooms are placed)."""
    from zora.model.enums import Item
    need = {n: sum(k != "minor" for k, _, _ in tokens[n]) for n in lvls}
    spots = lambda n: sum(c.had_item for c in sets[n])
    movable = lambda c: c.kind in (None, "stairs")
    for n in lvls:                              # (short of item rooms: one traded with a level that has one to spare)
        while spots(n) < need[n]:
            for m in rng.sample(list(lvls), len(lvls)):
                if m == n or spots(m) <= need[m]:
                    continue
                pairs = [(x, y) for x in sets[m] if x.had_item and movable(x) and n in compat[id(x)]
                         for y in sets[n] if not y.had_item and movable(y) and y.kind == x.kind
                         and m in compat[id(y)]]
                if pairs:
                    x, y = rng.choice(pairs)
                    sets[m][sets[m].index(x)], sets[n][sets[n].index(y)] = y, x
                    break
            else:
                raise Retry
    spare, short, items = [], {}, {}
    order = {"major": 0, "heart": 0, "triforce": 1, "map": 2, "compass": 3, "minor": 4}
    for n in lvls:
        free = [c for c in sets[n] if c.had_item]
        rng.shuffle(free)
        toks = list(tokens[n])
        rng.shuffle(toks)
        toks.sort(key=lambda t: order[t[0]])
        for t in toks:
            if free:
                card = free.pop()
                card.token = t
                card.item_info = replace(card.item_info, item=Item(t[2]))
                items[t[1]] = None
            else:
                assert t[0] == "minor", t
                spare.append(t)
        short[n] = free
    rng.shuffle(spare)
    for n in rng.sample(list(lvls), len(lvls)):
        for card in short[n]:
            if not spare:
                break
            t = spare.pop()
            card.token = t
            card.item_info = replace(card.item_info, item=Item(t[2]))
    return items


def _level(level, cards, rng, D, vsolids, vrooms, qty) -> dict:
    """One level's cards over its cells, its stairs and walls. {card: cell}."""
    from zora.model.enums import RoomType as T, Side
    from zora.model.room_grid import neighbor
    N, E, S, W = Side.NORTH, Side.EAST, Side.SOUTH, Side.WEST
    n = level.level_num
    cells = sorted(level.room_nums)
    cs = set(cells)
    by = {}
    for card in cards:
        by.setdefault(card.kind, []).append(card)
    assert len(cards) == len(cells), (n, len(cards), len(cells))
    items_st = [s for s in level.staircase_rooms if s.room_type == T.ITEM_STAIRCASE]
    trans = [s for s in level.staircase_rooms if s.room_type == T.TRANSPORT_STAIRCASE]
    oneway = [s for s in trans if not (D.has_stairs(vrooms[s.left_exit]) and D.has_stairs(vrooms[s.right_exit]))]
    twoway = [s for s in trans if s not in oneway]
    for attempt in range(TRIES):
        deal = {}
        free = lambda: [c for c in cells if c not in deal]
        ents = [c for c in cells if neighbor(c, S) not in cs and (n != 9 or neighbor(c, N) in cs)]
        e = rng.choice(ents)
        deal[e] = by["entrance"][0]
        if n == 9:
            deal[neighbor(e, N)] = by["guardian"][0]
        if "zelda" in by and "ganon" in by:
            zs = [c for c in free() if neighbor(c, S) in cs and neighbor(c, S) not in deal]
            if not zs:
                continue
            z = rng.choice(zs)
            deal[z], deal[neighbor(z, S)] = by["zelda"][0], by["ganon"][0]
        ok = True
        for card in by.get("stairs", []):
            deal[rng.choice(free())] = card
        for card in by.get("person", []):
            fs = [c for c in free() if any(neighbor(c, sd) in cs for sd in (E, W, S))]
            if not fs:
                ok = False
                break
            deal[rng.choice(fs)] = card
        for card in by.get("goriya", []):
            fs = [c for c in free() if neighbor(c, N) in cs]
            if not fs:
                ok = False
                break
            deal[rng.choice(fs)] = card
        if not ok:
            continue
        rest = by.get(None, []) + by.get("rest", [])
        rest = rng.sample(rest, len(rest))
        for c in free():
            deal[c] = rest.pop()
        # the stairs
        st = [c for c in cells if deal[c].kind == "stairs"]
        rng.shuffle(st)
        saved = [(s, s.return_dest, s.return_dest_b, s.left_exit, s.right_exit) for s in level.staircase_rooms]
        for s in items_st:
            c = st.pop()
            s.return_dest = c
            if s.return_dest_b is not None:
                s.return_dest_b = c
        links = {}
        for s in twoway:
            a, b = st.pop(), st.pop()
            s.left_exit, s.right_exit = a, b
            links.setdefault(a, []).append(b)
            links.setdefault(b, []).append(a)
        arrive = [c for c in cells if deal[c].kind in (None, "rest") and deal[c].room_type not in
                  (T.ZELDA_ROOM, T.GANON_ROOM)]
        rng.shuffle(arrive)
        for s in oneway:
            a, b = st.pop(), arrive.pop()
            s.left_exit, s.right_exit = a, b
            links.setdefault(a, []).append(b)
        assert not st
        walls, quiet = None, set()
        for _ in range(20):
            got = _doors(n, cells, deal, e, links, rng, D, vsolids)
            if got is not None:
                walls, quiet = got
                break
        if walls is None:
            for s, a, b, l, r in saved:
                s.return_dest, s.return_dest_b, s.left_exit, s.right_exit = a, b, l, r
            continue
        return _write(level, deal, walls, quiet, e, qty)
    raise Retry


def _write(level, deal, walls, quiet, e, qty) -> dict:
    from zora.model.enums import RoomAction as A, Side, WallType as WT
    from .dshuffle import FIELDS
    rooms = {r.room_num: r for r in level.rooms if r.room_num in deal}
    where = {}
    for c, card in deal.items():
        r = rooms[c]
        for f in FIELDS:
            setattr(r, f, getattr(card, f))
        if card.lv != level.level_num:                  # its monster count, as near as this level has
            k0 = qty[card.lv][card.enemy_info.count_index]
            k = min(range(4), key=lambda i: (abs(qty[level.level_num][i] - k0), i))
            r.enemy_info = replace(r.enemy_info, count_index=k)
        for sd in Side:
            r.walls[sd] = walls[c][sd]
        if (level.level_num, c) in GUARDS and r.room_action == A.NONE:
            r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD)      # (Level 9's guardian: gone, they open)
        elif c not in quiet and any(walls[c][sd] == WT.SHUTTER_DOOR for sd in Side) and r.room_action == A.NONE \
                and r.enemy_info.enemy.value:
            r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD)      # (its monsters' deaths open them)
        where[card] = c
    level.entrance_room = e
    bosses = [c for c, card in deal.items() if getattr(card.enemy_info.enemy, "is_boss", False)]
    if bosses:
        level.boss_room = bosses[0]
    level.triforce_room_ptr = None
    return where


# (owner 2026-12-26) the second quest's walls level by level: of the pairs of rooms that touch - open, open / shutter,
# solid, locked, bomb, walk-through, shutter both, walk-through / solid, open / solid
WALLS_2Q = {1: (6, 2, 2, 2, 3, 0, 1, 0, 0), 2: (4, 2, 1, 3, 0, 0, 0, 0, 0), 3: (7, 6, 5, 4, 3, 1, 0, 1, 0),
            4: (6, 6, 6, 2, 0, 1, 0, 0, 0), 5: (11, 7, 13, 3, 4, 5, 2, 2, 1), 6: (11, 3, 2, 3, 5, 2, 1, 0, 0),
            7: (9, 9, 8, 5, 4, 3, 2, 0, 0), 8: (7, 13, 6, 2, 0, 0, 2, 0, 0), 9: (19, 11, 7, 5, 9, 6, 5, 4, 5)}
OPEN_SHUT = 1 / 3                               # (owner 2026-12-26: an open door's other side a shutter this often)
SOLID_SCALE = (6, 7, 8, 9)                      # (owner 2026-12-26: levels whose solid cap scales with their pairs)
# (owner 2026-12-26) the first quest's, the same way (it has no walk-through or one-way walls)
WALLS_1Q = {1: (7, 3, 0, 6, 2, 0, 0, 0, 0), 2: (10, 4, 0, 3, 5, 0, 1, 0, 0), 3: (9, 4, 0, 4, 2, 0, 2, 0, 0),
            4: (9, 4, 1, 5, 4, 0, 1, 0, 0), 5: (8, 4, 6, 6, 5, 0, 1, 0, 0), 6: (7, 10, 4, 5, 3, 0, 1, 0, 0),
            7: (11, 7, 13, 5, 10, 0, 2, 0, 0), 8: (7, 6, 6, 4, 6, 0, 3, 0, 0), 9: (16, 8, 34, 16, 19, 0, 3, 0, 0)}
SPLIT_1Q = 1 / 4                                # (owner 2026-12-26: 1Q logic's open / shutter share: 1/4 shutter both)
OPEN_SHUT_1Q = 1 / 4                            # (owner 2026-12-26: 1Q logic's open door's other side a shutter)
PER_LEVEL_1Q = True                             # (owner 2026-12-26: random shapes' 1Q logic by WALLS_1Q)
PER_LEVEL = True                                # (owner 2026-12-26: random shapes' 2Q logic by WALLS_2Q)


def _roll_q2_lv(n, c, q, rng, used, shut_ok, flip, WT, table=None):
    """(owner 2026-12-26) Random shapes' 2Q logic, level by level: the level's WALLS_2Q, its open / shutter share split
    evenly between open both and shutter both; an open door's other side rolled open or a shutter (half and half);
    solid, walk-through, walk-through / solid and open / solid capped at the level's second quest counts (a kind
    past its cap rolled again without it). (a, b)."""
    from .shapes import _pick
    OPEN, SHUT, LOCK, BOMB, SOLID = WT.OPEN_DOOR, WT.SHUTTER_DOOR, WT.LOCKED_DOOR_1, WT.BOMB_HOLE, WT.SOLID_WALL
    WALK = WT.WALK_THROUGH_WALL_1
    table = table or WALLS_2Q
    o, os_, sol, lk, bm, wk, sh, w1, osd = table[n]
    if n in SOLID_SCALE and used.get("pairs"):     # (owner 2026-12-26: 6-9's solid walls scale with their pairs)
        sol_cap = max(sol, round(sol * used["pairs"] / sum(table[n])))
    else:
        sol_cap = sol
    caps = {"solid": sol_cap, "walk": wk, "walk1": w1, "opensolid": osd}
    sp = SPLIT_1Q if table is WALLS_1Q else 0.5     # (owner 2026-12-26: the open / shutter share to shutter both)
    mix = [("open", o + os_ * (1 - sp)), ("shut", sh + os_ * sp), ("lock", lk), ("bomb", bm), ("solid", sol), ("walk", wk),
           ("walk1", w1), ("opensolid", osd)]
    mix = [(k, w) for k, w in mix if w > 0 and used.get("lv_" + k, 0) < caps.get(k, 10 ** 6)]
    kind = _pick(rng, mix)
    if kind in caps:
        used["lv_" + kind] = used.get("lv_" + kind, 0) + 1
    if kind == "open":
        x, y = (c, q) if flip else (q, c)       # (one side open, the other open or a shutter)
        other = SHUT if shut_ok(y) and rng.random() < (OPEN_SHUT_1Q if table is WALLS_1Q else OPEN_SHUT) else OPEN
        return (OPEN, other) if x == c else (other, OPEN)
    if kind == "shut":
        return (SHUT if shut_ok(c) else OPEN), (SHUT if shut_ok(q) else OPEN)
    if kind == "walk1":
        return (WALK, SOLID) if flip else (SOLID, WALK)
    if kind == "opensolid":
        return (OPEN, SOLID) if flip else (SOLID, OPEN)
    return ({"lock": LOCK, "bomb": BOMB, "solid": SOLID, "walk": WALK}[kind],) * 2


def _roll_q2(c, q, rng, used, solids, vsolids, caps, shut_ok, flip, WT):
    """(owner 2026-12-21) Random shapes' 2Q logic: a wall between c and q - open 28, shutter 24, locked 10, bomb 10,
    walk-through 9, solid 19 (of 100); a solid or walk-through past the level's second quest count rolled again
    without it and without locked; an open door or shutter's other side open or a shutter half and half; a walk-through
    one-way (solid the other side) half the time, and an open door into a solid wall half the time, while the level has
    fewer than the second quest's. (a, b, solids)."""
    from .shapes import DOORS_2Q, _pick
    OPEN, SHUT, LOCK, BOMB, SOLID = WT.OPEN_DOOR, WT.SHUTTER_DOOR, WT.LOCKED_DOOR_1, WT.BOMB_HOLE, WT.SOLID_WALL
    WALK = WT.WALK_THROUGH_WALL_1
    walk_all, walk_one, _shut_one, open_solid = caps
    kind = _pick(rng, DOORS_2Q)
    full = {"solid": solids >= vsolids, "walk": used["walk"] >= walk_all}
    if full.get(kind):
        kind = _pick(rng, [(k, w) for k, w in DOORS_2Q if k != "lock" and not full.get(k)])
    if kind in ("open", "shut"):
        a = SHUT if kind == "shut" and shut_ok(c) else OPEN
        b = SHUT if shut_ok(q) and rng.random() < 0.5 else OPEN
        if kind == "open" and used["opensolid"] < open_solid and rng.random() < 0.5:
            used["opensolid"] += 1
            a, b = (OPEN, SOLID) if flip else (SOLID, OPEN)
        return a, b, solids
    if kind == "walk":
        used["walk"] += 1
        if used["walk1"] < walk_one and rng.random() < 0.5:
            used["walk1"] += 1
            return ((WALK, SOLID) if flip else (SOLID, WALK)) + (solids,)
        return WALK, WALK, solids
    if kind == "solid":
        return SOLID, SOLID, solids + 1
    return ({"lock": LOCK, "bomb": BOMB}[kind],) * 2 + (solids,)


def _doors(n, cells, deal, e, links, rng, D, vsolids, shapes: bool = False, swap=None):
    """The level's walls ({cell: {side: wall}}, the one-way shutters' rooms) or None. shapes (z1rpg.shapes' 2Q
    logic): the rooms' monsters come after the walls - a shutter wherever a person, push block stairs, the hungry
    Goriya and the way in aren't (its room without monsters later: an open door); no one-way shutters."""
    from zora.model.enums import RoomAction as A, RoomType as T, Side, WallType as WT, Enemy
    from zora.model.room_grid import neighbor
    OPEN, SHUT, LOCK, BOMB, SOLID = WT.OPEN_DOOR, WT.SHUTTER_DOOR, WT.LOCKED_DOOR_1, WT.BOMB_HOLE, WT.SOLID_WALL
    WALK = WT.WALK_THROUGH_WALL_1
    N, E, S, W = Side.NORTH, Side.EAST, Side.SOUTH, Side.WEST
    cs = set(cells)
    walk_all, walk_one, shut_one, open_solid = CAPS[n]
    used = {"walk": 0, "walk1": 0, "shut1": 0, "opensolid": 0}
    walls = {c: {sd: (None if neighbor(c, sd) in cs else SOLID) for sd in Side} for c in cells}
    used["pairs"] = sum(1 for c in cells for sd in (Side.EAST, Side.SOUTH) if neighbor(c, sd) in cs)

    def walk_left():                            # (owner 2026-12-27) a walk-through wall past the roll (the push-block
        if PER_LEVEL:                           #  chute's way out, a cut-off part's door): the level's own cap
            return used.get("lv_walk", 0) < WALLS_2Q[n][5]
        return used["walk"] < walk_all

    def walk_take():
        used["lv_walk" if PER_LEVEL else "walk"] = used.get("lv_walk" if PER_LEVEL else "walk", 0) + 1
    walls[e][S] = OPEN
    quiet = set()

    def nb(c, sd):
        q = neighbor(c, sd)
        return q if q in cs else None

    def shut_ok(c):
        card = deal[c]
        if shapes:
            return not (c == e or card.room_action in (A.BLOCK_STAIRS, A.MONEY_OR_LIFE) or card.enemy_info.is_person
                        or card.enemy_info.enemy == Enemy.HUNGRY_GORIYA)
        if c == e or card.room_action in (A.BLOCK_STAIRS, A.MONEY_OR_LIFE) or card.enemy_info.is_person \
                or card.enemy_info.enemy == Enemy.HUNGRY_GORIYA:
            return False
        return card.room_action in (A.ALL_DEAD, A.ALL_DEAD_ITEM, A.BLOCK_DOOR, A.RINGLEADER, A.LAST_BOSS) or \
            (card.room_action == A.NONE and card.enemy_info.enemy != Enemy.NOTHING)

    def never_opens(c):                         # (a one-way shutter's room: no monsters, no trigger)
        card = deal[c]
        return (not shapes and c != e and card.room_action == A.NONE and card.enemy_info.enemy == Enemy.NOTHING
                and not card.enemy_info.is_person and card.room_type not in (T.ZELDA_ROOM, T.GANON_ROOM))

    def put(c, sd, a, b):
        walls[c][sd], walls[neighbor(c, sd)][sd.opposite] = a, b
    # the fixed walls
    for c in cells:
        card = deal[c]
        fixed = []
        if card.room_type == T.NARROW_STAIR_ROOM:
            fixed.append((E, SOLID, SOLID))
        if card.enemy_info.is_person and card.room_action != A.MONEY_OR_LIFE:   # (owner 2026-12-19: a mugger may
            fixed.append((N, SOLID, SOLID))                                         # have a door north)
        if card.room_type == T.ZELDA_ROOM:
            fixed += [(N, SOLID, SOLID), (E, SOLID, SOLID), (W, SOLID, SOLID), (S, OPEN, SHUT)]
        if card.enemy_info.enemy == Enemy.HUNGRY_GORIYA:
            t = rng.choice((OPEN, LOCK))
            fixed.append((N, t, t if t == LOCK else OPEN))
        for sd, a, b in fixed:
            if nb(c, sd) is not None:
                put(c, sd, a, b)
    for c in cells:                             # (0.216) the push-block vertical chute: Link comes up east of it -
        card = deal[c]                          #  its east a way out (open, a bomb wall or a walk-through), last
        if card.room_type == T.VERTICAL_CHUTE_ROOM and card.room_action == A.BLOCK_STAIRS and nb(c, E) is not None:
            walk_ok = walk_left()               # (owner 2026-12-27: a walk-through only while the level allows one)
            t = rng.choice((OPEN, BOMB, WT.WALK_THROUGH_WALL_1) if walk_ok else (OPEN, BOMB))
            if t == WT.WALK_THROUGH_WALL_1:
                walk_take()
            put(c, E, t, t)
    # (0.170: Level 9) the way in's only way on is north, through the triforce guardian's room: its east and west
    # solid, its north open; the guardian's other doors shutters (they open when he is gone - ALL_DEAD: the game leaves
    # him out once Link has the eight pieces of the triforce)
    guard = neighbor(e, N) if n == 9 and not shapes else None
    if guard is not None and guard in cs and deal[guard].enemy_info.is_person:
        for sd in (E, W):
            if nb(e, sd) is not None:
                put(e, sd, SOLID, SOLID)
        put(e, N, OPEN, OPEN)
        for sd in (N, E, W):
            if nb(guard, sd) is not None:
                put(guard, sd, SHUT, OPEN)
    else:
        guard = None
    solids = 0
    for c in cells:
        for sd in (N, E, S, W):
            q = nb(c, sd)
            if q is None or walls[c][sd] is not None:
                continue
            flip = rng.random() < 0.5
            if shapes:                          # (owner 2026-12-21: random shapes' 2Q logic - the quest's own mix)
                if PER_LEVEL:
                    a, b = _roll_q2_lv(n, c, q, rng, used, shut_ok, flip, WT)
                    solids += a == SOLID and b == SOLID
                else:
                    a, b, solids = _roll_q2(c, q, rng, used, solids, vsolids, CAPS[n], shut_ok, flip, WT)
                put(c, sd, a, b)
                continue
            roll = rng.randint(1, 4)
            if roll == 4 and solids >= vsolids:
                roll = 3
            if roll == 1:
                a = SHUT if shut_ok(c) and rng.random() < 0.5 else OPEN
                b = SHUT if shut_ok(q) and rng.random() < 0.5 else OPEN
                if used["shut1"] < shut_one and rng.random() < 0.15:
                    x, y = (c, q) if flip else (q, c)
                    if never_opens(x):          # (Link comes in, never goes out that way)
                        used["shut1"] += 1
                        quiet.add(x)
                        a, b = (SHUT, OPEN) if x == c else (OPEN, SHUT)
            elif roll == 2:
                a = b = LOCK
            elif roll == 3:
                a = b = BOMB
                if used["walk"] < walk_all and rng.random() < 0.5:
                    used["walk"] += 1
                    a = b = WALK
                    if used["walk1"] < walk_one and rng.random() < 0.3:
                        used["walk1"] += 1
                        a, b = (WALK, SOLID) if flip else (SOLID, WALK)
            else:
                a = b = SOLID
                solids += 1
                if used["opensolid"] < open_solid and rng.random() < 0.2:
                    used["opensolid"] += 1
                    a, b = (OPEN, SOLID) if flip else (SOLID, OPEN)
            put(c, sd, a, b)
    # Ganon: open and locked doors are shutters
    for c in cells:
        if deal[c].room_type == T.GANON_ROOM:
            for sd in Side:
                if walls[c][sd] in (OPEN, LOCK):
                    walls[c][sd] = SHUT

    class Tr:
        def __init__(self, rt, w):
            self.room_type, self.walls = rt, w

    def reach():
        return D._reach({c: Tr(deal[c].room_type, walls[c]) for c in cells}, links, e)
    # (owner 2026-12-19) a part cut off: a transport's end moves into it (swap: z1rpg.shapes'), else a bomb wall (a
    # walk-through wall while the level's allow one; was: an open door) into it
    for _ in range(len(cells) * 3):
        seen = reach()
        if seen == cs:
            break
        sw = swap(seen, reach) if swap is not None else None
        if sw:                                  # (the rooms trade places, the doors stay: a shutter the room can't
            for c in sw:                        #  have opens)
                if not shut_ok(c):
                    for sd in Side:
                        if walls[c][sd] == SHUT:
                            walls[c][sd] = OPEN
            continue
        trial = {c: Tr(deal[c].room_type, walls[c]) for c in cells}
        arr = D.arrivals(trial, links, e)       # (a side Link can get to inside the room: a moat may bar one)
        ok_side = lambda c, sd: any(D.passes(deal[c].room_type, a, sd) for a in arr.get(c, ()))
        cand = [(c, sd) for c in sorted(seen) for sd in Side if nb(c, sd) is not None and nb(c, sd) not in seen
                and deal[c].room_type != T.ZELDA_ROOM and deal[nb(c, sd)].room_type != T.ZELDA_ROOM
                and not (deal[c].enemy_info.is_person and sd == N and c != guard
                         and deal[c].room_action != A.MONEY_OR_LIFE)
                and not (guard is not None and c in (e, guard))]
        cand = [x for x in cand if ok_side(*x)] or cand
        if not cand:
            DEBUG["fail"] = (n, sorted(cs - seen), sorted(seen))
            return None
        c, sd = rng.choice(cand)
        if walk_left() and rng.random() < 0.3:
            walk_take()
            put(c, sd, WALK, WALK)
        else:
            put(c, sd, BOMB, BOMB)
        quiet.discard(c)
        quiet.discard(nb(c, sd))
    else:
        return None
    if reach() != cs:
        return None
    # (0.173) a room walled in on every side (a transport comes up in it) gets a bomb wall: Link walks out of every room
    for c in cells:
        mine = [sd for sd in Side if nb(c, sd) is not None]
        if c == e or not mine or any(walls[c][sd] != SOLID for sd in mine):
            continue
        ok = [sd for sd in mine if deal[nb(c, sd)].room_type != T.ZELDA_ROOM and deal[c].room_type != T.ZELDA_ROOM
              and not (deal[c].enemy_info.is_person and sd == N and deal[c].room_action != A.MONEY_OR_LIFE)
              and not (deal[nb(c, sd)].enemy_info.is_person and sd == S
                       and deal[nb(c, sd)].room_action != A.MONEY_OR_LIFE)
              and not (deal[c].room_type == T.NARROW_STAIR_ROOM and sd == E)
              and not (deal[nb(c, sd)].room_type == T.NARROW_STAIR_ROOM and sd == W)
              and not (guard is not None and {guard, e} & {c, nb(c, sd)})]
        if not ok:
            return None
        put(c, rng.choice(ok), BOMB, BOMB)
    # a push block that opens shutters, a mugger: shutters of their own (open doors made shutters; with none, one
    # locked door or bomb wall - an open door the other side)
    for c in cells:
        if deal[c].room_action not in (A.BLOCK_DOOR, A.MONEY_OR_LIFE):
            continue
        mine = [sd for sd in Side if nb(c, sd) is not None]
        if any(walls[c][sd] == SHUT for sd in mine):
            continue
        opens = [sd for sd in mine if walls[c][sd] == OPEN]
        if opens:
            for sd in opens:
                walls[c][sd] = SHUT
            continue
        others = [sd for sd in mine if walls[c][sd] in (LOCK, BOMB, WALK)]
        if others:
            put(c, rng.choice(others), SHUT, OPEN)
    if guard is not None:                       # (his shutters open as he goes)
        quiet.discard(guard)
        GUARDS.add((n, guard))
    return walls, quiet
