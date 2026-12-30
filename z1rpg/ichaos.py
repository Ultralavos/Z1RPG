"""1Q chaos and 2Q chaos dungeon logic (owner 2026-12-19; the "dlogic" flag's "1qchaos" / "2qchaos"): the quest's
logic, but a level's item places are rolled again - each of its shuffled items (the major items; heart containers,
maps and compasses when their shuffle is on) the same number per level, each with an even chance to lie on the
floor (dropped or standing) or in an item cellar. A level with fewer cellar items than its cellars loses those
cellars; with more, it gains new ones (a random eligible stair room: z1rpg.shapes deals the stair rooms).

Done to the content (the logic's quest's levels, before z1rpg.shapes deals them): a floor item to a cellar - the
room's item gone, a new item cellar (a copy of the level's, or any level's) holding it; a cellar's item to the floor
- the cellar gone, the item in a room of the level with none (no way in, person, stair, Zelda's, Ganon's or the
hungry Goriya's room). Z1RPG's own extras (a floor item past $1F, a quest item, the 2Q tables') stay where they are.

Total chaos (owner 2026-12-20; "dlogic" "tchaos": the dungeon type's own quest otherwise): with the major item shuffle
on, the dungeons' items of the mix (the major items; heart containers shuffled anywhere - "yes") are
dealt to the levels again: level 1 to 9 and round again, each a 50/50 roll for one more (seven a level at most), until
all are dealt; items kept to their own level ("inside") stay in it. Every item then rolls floor or cellar as above. Each
level also rolls its item squares: the centre one ($89, the Triforce's) stays, the other three are random squares of
the room but the ones in front of the doors (z1rpg.dshuffle.tchaos_fix then keeps every one of these items on a square
Link reaches and out of the rooms that can't hold one).
"""
import copy


def apply(world, rng, options: dict, keep=frozenset()) -> dict:
    """The content's item places rolled again. Returns {level: (cellars before, cellars after)} (the spoiler's)."""
    from zora.model.enums import RoomType as T, Enemy, Item
    from dataclasses import replace
    from .rando import MAJOR, HEART, MAP, COMPASS
    from . import dshuffle, shapes
    shapes.EXTRA_STAIRS.clear()
    D = dshuffle._z()
    total = bool(options.get("tchaos"))
    hearts, mapcomp = options.get("hearts", "no"), options.get("mapcomp", "no")
    ok_code = lambda c: c in MAJOR or (hearts != "no" and c == HEART) or (mapcomp != "no" and c in (MAP, COMPASS))
    # (0.277, SirLinkalot 2026-12-30: never the maps and compasses - their code is the level's own, so one dealt to another level was read as
    #  that level's: duplicates, and some missing. They stay in their level here; z1rpg.rando's shuffle ("yes") still
    #  deals them anywhere)
    in_mix = lambda c: total and options.get("majors_on") and (c in MAJOR or (hearts == "yes" and c == HEART))
    tpl = next((s for L in world.levels for s in L.staircase_rooms if s.room_type == T.ITEM_STAIRCASE), None)
    nothing = int(Item.NOTHING)
    out = {}
    # (owner 2026-12-20) a map's free squares: a new cellar takes one (z1rpg.shapes deals stair rooms into the squares
    # its levels leave; 2Q's maps are nearly full) - two kept back
    spare = {}
    for L in world.levels:
        k = id(L.block)
        spare[k] = spare.get(k, 128 - 2) - len(L.room_nums) - len(L.staircase_nums)
    # every rolled item out of its place: {level: [codes]} (the mix's in a pool)
    codes, before, pool = {}, {}, []
    for L in world.levels:
        n = L.level_num
        rooms = {r.room_num: r for r in L.rooms if r.room_num in L.room_nums}
        floor = [(c, int(r.item_info.item)) for c, r in sorted(rooms.items())
                 if int(r.item_info.item) != nothing and ok_code(int(r.item_info.item)) and (n, c) not in keep
                 and r.room_type not in (T.ZELDA_ROOM, T.GANON_ROOM)]
        cel = [s for s in L.staircase_rooms if s.room_type == T.ITEM_STAIRCASE
               and (n, s.return_dest) not in keep and (n, s.room_num) not in keep and ok_code(int(s.item))]
        before[n] = (len(cel), cel[0] if cel else None)
        codes[n] = []
        for c, code in floor:
            rooms[c].item_info = replace(rooms[c].item_info, item=Item(nothing))
            (pool if in_mix(code) else codes[n]).append(code)
        for x in cel:
            L.staircase_nums = [c for c in L.staircase_nums if c != x.room_num]
            (pool if in_mix(int(x.item)) else codes[n]).append(int(x.item))
    if pool:                                    # (Total chaos: levels 1-9 round and round, 50/50 one more each)
        rng.shuffle(pool)
        levels = sorted(codes)
        got = {n: 0 for n in levels}
        while pool:
            for n in levels:
                if pool and got[n] < 7 and rng.random() < 0.5:
                    got[n] += 1
                    codes[n].append(pool.pop())
    if total:
        _squares(world, rng)
    for L in world.levels:
        n = L.level_num
        rooms = {r.room_num: r for r in L.rooms if r.room_num in L.room_nums}
        if not codes[n] and not before[n][0]:
            continue
        rolls = [rng.random() < 0.5 for _ in codes[n]]       # (True: a cellar)
        to_cellar = [code for code, r in zip(codes[n], rolls) if r]
        to_floor = [code for code, r in zip(codes[n], rolls) if not r]
        bad = (T.ZELDA_ROOM, T.GANON_ROOM) + ((T.TURNSTILE_ROOM, T.CIRCLE_WALL, T.SINGLE_BLOCK_ROOM) if total else ())
        free = [c for c, r in sorted(rooms.items())
                if c != L.entrance_room and int(r.item_info.item) == nothing and not r.is_person
                and not D.has_stairs(r) and r.enemy_info.enemy != Enemy.HUNGRY_GORIYA and r.room_type not in bad]
        rng.shuffle(free)
        for code in to_floor:
            if not free:                                    # (no room for it on the floor: a cellar after all)
                to_cellar.append(code)
                continue
            c = free.pop()
            rooms[c].item_info = replace(rooms[c].item_info, item=Item(code))
        # (a level's stairways: ten at most - one kept for a cut-off part's transport; the rest to the floor after all)
        room_for = max(0, min(9 - len(L.staircase_nums),    # (after the removals)
                              before[n][0] + spare[id(L.block)]))  # (the map's free squares)
        while len(to_cellar) > room_for and free:
            c = free.pop()
            rooms[c].item_info = replace(rooms[c].item_info, item=Item(to_cellar.pop()))
        src = before[n][1] or tpl
        for k, code in enumerate(to_cellar):
            s = copy.deepcopy(src)
            s.room_num = 0x80 + k                       # (no square yet - z1rpg.shapes gives it one; its own tag)
            shapes.EXTRA_STAIRS.setdefault(n, []).append(s)
            s.item = Item(code)
            s.cleared_a_bits = s.cleared_b_bits = 0
            s.return_dest = L.entrance_room             # (z1rpg.shapes deals the stair rooms: any room here)
            if getattr(s, "return_dest_b", None) is not None:
                s.return_dest_b = L.entrance_room
        spare[id(L.block)] -= len(to_cellar) - before[n][0]
        out[n] = (before[n][0], len(to_cellar), len(codes[n]))
    return out


CENTRE = 0x89                                   # (the Triforce's square, the cellars' item: column 8, row 9)
DOOR_FRONT = {(5, 0), (6, 0), (5, 6), (6, 6), (0, 3), (11, 3)}      # (column, row: in front of N, S, W, E)


def _squares(world, rng) -> None:
    """(Total chaos) Each level's four item squares: the centre kept, three random others, none in front of a door."""
    sq = lambda x, y: (x + 2) << 4 | (y + 6)
    every = [sq(x, y) for y in range(7) for x in range(12) if (x, y) not in DOOR_FRONT and sq(x, y) != CENTRE]
    for L in world.levels:
        t = list(L.item_position_table)
        k = t.index(CENTRE) if CENTRE in t else 0
        others = rng.sample(every, 3)
        t = [CENTRE if i == k else others.pop() for i in range(4)]
        L.item_position_table = t
