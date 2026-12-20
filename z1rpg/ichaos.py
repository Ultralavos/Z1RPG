"""1Q chaos and 2Q chaos dungeon logic (owner 2026-12-19; the "dlogic" flag's "1qchaos" / "2qchaos"): the quest's
logic, but a level's item places are rolled again - each of its shuffled items (the major items; heart containers,
maps and compasses when their shuffle is on) the same number per level, each with an even chance to lie on the
floor (dropped or standing) or in an item cellar. A level with fewer cellar items than its cellars loses those
cellars; with more, it gains new ones (a random eligible stair room: z1rpg.shapes deals the stair rooms).

Done to the content (the logic's quest's levels, before z1rpg.shapes deals them): a floor item to a cellar - the
room's item gone, a new item cellar (a copy of the level's, or any level's) holding it; a cellar's item to the floor
- the cellar gone, the item in a room of the level with none (no way in, person, stair, Zelda's, Ganon's or the
hungry Goriya's room). Z1RPG's own extras (a floor item past $1F, a quest item, the 2Q tables') stay where they are.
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
    hearts = options.get("hearts", "no") != "no"
    mapcomp = options.get("mapcomp", "no") != "no"
    ok_code = lambda c: c in MAJOR or (hearts and c == HEART) or (mapcomp and c in (MAP, COMPASS))
    tpl = next((s for L in world.levels for s in L.staircase_rooms if s.room_type == T.ITEM_STAIRCASE), None)
    nothing = int(Item.NOTHING)
    out = {}
    # (owner 2026-12-20) a map's free squares: a new cellar takes one (z1rpg.shapes deals stair rooms into the squares
    # its levels leave; 2Q's maps are nearly full) - two kept back
    spare = {}
    for L in world.levels:
        k = id(L.block)
        spare[k] = spare.get(k, 128 - 2) - len(L.room_nums) - len(L.staircase_nums)
    for L in world.levels:
        n = L.level_num
        rooms = {r.room_num: r for r in L.rooms if r.room_num in L.room_nums}
        floor = [(c, int(r.item_info.item)) for c, r in sorted(rooms.items())
                 if int(r.item_info.item) != nothing and ok_code(int(r.item_info.item)) and (n, c) not in keep
                 and r.room_type not in (T.ZELDA_ROOM, T.GANON_ROOM)]
        cel = [s for s in L.staircase_rooms if s.room_type == T.ITEM_STAIRCASE
               and (n, s.return_dest) not in keep and (n, s.room_num) not in keep and ok_code(int(s.item))]
        slots = [("floor", c, code) for c, code in floor] + [("cellar", s, int(s.item)) for s in cel]
        if not slots:
            continue
        rolls = [rng.random() < 0.5 for _ in slots]        # (True: a cellar)
        to_cellar = [code for (k, _x, code), r in zip(slots, rolls) if r]
        to_floor = [code for (k, _x, code), r in zip(slots, rolls) if not r]
        before = len(cel)
        # take every rolled item out of its place, then put each in its new kind of place
        for k, x, code in slots:
            if k == "floor":
                rooms[x].item_info = replace(rooms[x].item_info, item=Item(nothing))
            else:
                L.staircase_nums = [c for c in L.staircase_nums if c != x.room_num]
        free = [c for c, r in sorted(rooms.items())
                if c != L.entrance_room and int(r.item_info.item) == nothing and not r.is_person
                and not D.has_stairs(r) and r.enemy_info.enemy != Enemy.HUNGRY_GORIYA
                and r.room_type not in (T.ZELDA_ROOM, T.GANON_ROOM)]
        rng.shuffle(free)
        for code in to_floor:
            if not free:                                    # (no room for it on the floor: a cellar after all)
                to_cellar.append(code)
                continue
            c = free.pop()
            rooms[c].item_info = replace(rooms[c].item_info, item=Item(code))
        # (a level's stairways: ten at most - one kept for a cut-off part's transport; the rest to the floor after all)
        room_for = max(0, min(9 - len(L.staircase_nums),    # (after the removals)
                              before + spare[id(L.block)]))  # (the map's free squares)
        while len(to_cellar) > room_for and free:
            c = free.pop()
            rooms[c].item_info = replace(rooms[c].item_info, item=Item(to_cellar.pop()))
        src = cel[0] if cel else tpl
        for k, code in enumerate(to_cellar):
            s = copy.deepcopy(src)
            s.room_num = 0x80 + k                       # (no square yet - z1rpg.shapes gives it one; its own tag)
            shapes.EXTRA_STAIRS.setdefault(n, []).append(s)
            s.item = Item(code)
            s.cleared_a_bits = s.cleared_b_bits = 0
            s.return_dest = L.entrance_room             # (z1rpg.shapes deals the stair rooms: any room here)
            if getattr(s, "return_dest_b", None) is not None:
                s.return_dest_b = L.entrance_room
            L.staircase_rooms.append(s)
        spare[id(L.block)] -= len(to_cellar) - before
        out[n] = (before, len(to_cellar))
    return out
