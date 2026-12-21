"""Shuffle Ganon and Zelda (owner 2026-12-04 in the Gambitomizer, owner 2026-12-15 here): the Gambitomizer's
gambit.dungeons.ganon_zelda (ZORA's Shuffle Ganon and Zelda, B33, and Force Ganon Fight, B18), adapted:

  - every way in to Level 9 counts (z1rpg's extra dungeon entrances): the walks start from each; with more than one,
    Ganon goes only to a room of the section the triforce guardian is in (he gates Ganon), Zelda to any;
  - the guardian is the $4B old man wherever he stands (random shapes put him anywhere);
  - linked (Ganon must be beaten): Zelda's bars are only that her room has no push block and a door of hers on land
    reaches her squares (ZORA's layout bars dropped, owner 2026-12-15: "she just cannot have any item needed to
    defeat Ganon or to get to Ganon or her locked behind her"); every door into her room is a shutter on the other
    side (that room's trigger LAST_BOSS: they open once the Triforce of Power is taken), so every other room must be
    reached before Ganon dies - nothing Link needs is ever behind her.

The rest as the Gambitomizer's (its docstring below).
"""
from dataclasses import replace  # noqa: F401


def _imports():
    from .rando import _paths
    _paths()


_imports()
from gambit.dungeons import (_dlinks, _ends, _fits, _passable, _reach, _sides, _Trial, has_stairs,  # noqa: E402
                             zelda_sides, GZ_MODES, OPEN, SOLID, SHUTTER, PUSH)
from zora.model.enums import Enemy, RoomAction, RoomType, Side, WallType  # noqa: E402
from zora.model.room_grid import neighbor  # noqa: E402
from zora.model.levels import L9_ENTRY_PERSON  # noqa: E402


def ganon_zelda(world, rng, mode: str) -> None:
    """(owner 2026-12-04; ZORA's Shuffle Ganon and Zelda and Ganon Must Be Beaten, B33 / B18) Level 9's Ganon and Zelda
    each go to a room of the level (their monsters, item and trigger: the room's own go to theirs), anywhere but the
    way in, the gate, a person's room, a push block's or a stair room (or a stairway's end), on a layout ZORA allows
    them:
      Ganon     not on GANON_BAD_LAYOUTS; his room keeps its dark, his Triforce of Power and his trigger (LAST_BOSS):
                every door of his is a shutter on his side, opened by the Triforce of Power
      linked    Zelda not on ZELDA_BAD_LAYOUTS; each door into her room: her side open, the room before it a shutter
                (its only one, its trigger LAST_BOSS: open once the Triforce of Power is taken); Ganon's own room may
                be that room (his shutters)
      unlinked  Zelda only off ZELDA_BARRED_WITHOUT_FIGHT (ZORA's Force Ganon Fight off); her doors open; Ganon need not
                die
    Every room but his (and, linked, hers) reached before he dies: through his room only by a bomb wall of his
    (owner 2026-12-04: kept, his other doors shutters); every room left again with everything open. The rooms they leave: their shutters open."""
    from zora.generate.steps.shuffle_dungeon_monsters import (GANON_BAD_LAYOUTS, ZELDA_BAD_LAYOUTS,
                                                              ZELDA_BARRED_WITHOUT_FIGHT, PUSH_BLOCK_BIT)
    from zora.model.rooms import SecretInfo
    if mode == "no":
        return
    assert mode in GZ_MODES, mode
    level = world.levels[8]
    rooms = {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}
    links = _dlinks(level, rooms)
    ends = _ends(level)
    e = level.entrance_room
    ents = [e] + [w for w in getattr(level, "extra_entrances", ()) if w in rooms]
    # (z1rpg) the triforce guardian wherever he stands (random shapes: anywhere in Level 9)
    gate = next((c for c, r in rooms.items() if r.is_person and r.enemy == L9_ENTRY_PERSON), None)
    # (owner 2026-12-15) with more than one way in, Ganon only in the guardian's section; Zelda in any
    if len(ents) > 1 and gate is not None:
        own = {w: _reach(rooms, links, w) for w in ents}
        g_section = next((cs for cs in own.values() if gate in cs), set(rooms))
    else:
        g_section = set(rooms)
    g0 = next(c for c, r in rooms.items() if r.enemy == Enemy.THE_BEAST)
    z0 = next(c for c, r in rooms.items() if r.enemy == Enemy.THE_KIDNAPPED)

    def part(r):
        return dict(enemy_info=r.enemy_info, item_info=r.item_info, secret_info=r.secret_info)

    def free(c) -> bool:
        r = rooms[c]
        return (c not in ents and c != gate and not (r.is_person and c not in (g0, z0)) and r.room_action not in PUSH
                and not has_stairs(r) and c not in ends and r.enemy != Enemy.HUNGRY_GORIYA)
    table = level.item_position_table
    lay = {c: dict(layout_info=rooms[c].layout_info) for c in rooms}
    for attempt in range(400):
        parts = {c: part(r) for c, r in rooms.items()}
        walls = {c: _sides(r) for c, r in rooms.items()}
        gs = [c for c in rooms if free(c) and c in g_section
              and rooms[c].room_type not in GANON_BAD_LAYOUTS - {RoomType.GANON_ROOM}]
        g = rng.choice(gs)
        if mode == "linked":
            # (owner 2026-12-15: fewer bars) any free room without a push block whose doors reach her (below)
            zs = [c for c in rooms if free(c) and c != g and not rooms[c].movable_block]
        else:
            zs = [c for c in rooms if free(c) and c != g
                  and (rooms[c].layout_code | (PUSH_BLOCK_BIT if rooms[c].movable_block else 0))
                  not in ZELDA_BARRED_WITHOUT_FIGHT]
        if not zs:
            continue
        z = rng.choice(zs)
        # the swaps: Ganon's part to g (g's to his old room), then Zelda's to z (z's to wherever she was)
        for who, to in ((g0, g), (None, z)):
            src = who if who is not None else next(c for c, p in parts.items() if p["enemy_info"].enemy
                                                     == Enemy.THE_KIDNAPPED)
            if src != to:
                parts[src], parts[to] = parts[to], parts[src]
        moved = [c for c in (g0, z0) if c not in (g, z)]
        if any(not _fits(lay[c], dict(parts[c]), table) for c in moved):
            continue
        for c in moved:                     # (the rooms they left: plain doors)
            for sd in Side:
                if walls[c][sd] == SHUTTER:
                    walls[c][sd] = OPEN
        for sd in Side:                     # Ganon's doors: shutters, his side (owner 2026-12-04: a bomb wall stays
            if _passable(walls, g, sd, rooms) and walls[g][sd] != WallType.BOMB_HOLE:   # one: a way past him alive)
                walls[g][sd] = SHUTTER
        for sd in Side:                     # Zelda's: open, her side
            if walls[z][sd] == SHUTTER:
                walls[z][sd] = OPEN
        gated, ok = [], True
        if mode == "linked":
            for sd in Side:
                n = neighbor(z, sd)
                if n not in rooms or walls[z][sd] == SOLID and walls[n][sd.opposite] == SOLID:
                    continue
                if n == g:
                    walls[z][sd] = OPEN
                    continue
                if not free(n):
                    walls[z][sd] = walls[n][sd.opposite] = SOLID       # (a room that can't hold the gate: a wall)
                    continue
                walls[z][sd] = OPEN
                walls[n][sd.opposite] = SHUTTER
                for s2 in Side:
                    if s2 != sd.opposite and walls[n][s2] == SHUTTER:
                        walls[n][s2] = OPEN
                gated.append((n, sd.opposite))
        # (her room: a door of hers on land that reaches her)
        if not any(walls[z][sd] != SOLID and neighbor(z, sd) in rooms for sd in zelda_sides(rooms[z].layout_code)):
            continue
        # Link's walks: before Ganon dies (his room a dead end, the gates shut), then with everything open
        before = {c: _Trial(rooms[c].room_type, dict(walls[c])) for c in rooms}
        for sd in Side:
            if before[g].walls[sd] != WallType.BOMB_HOLE:
                before[g].walls[sd] = SOLID
        for n, sd in gated:
            before[n].walls[sd] = SOLID
        got = set().union(*(_reach(before, links, w) for w in ents))
        want = set(rooms) - ({z} if mode == "linked" else set())
        if got != want:
            continue
        after = {c: _Trial(rooms[c].room_type, walls[c]) for c in rooms}
        if set().union(*(_reach(after, links, w) for w in ents)) != set(rooms) or \
                not all(any(w in _reach(after, links, c, None) for w in ents) for c in rooms):
            continue
        if mode == "linked" and not gated and not any(neighbor(z, sd) == g and walls[g][sd] != SOLID for sd in Side):
            continue
        # write it
        for c, r in rooms.items():
            for k, v in parts[c].items():
                setattr(r, k, v)
            for sd in Side:
                r.walls[sd] = walls[c][sd]
        for n, sd in gated:
            rooms[n].secret_info = SecretInfo(RoomAction.LAST_BOSS, rooms[n].item_position)
        # (owner 2026-12-21) a room they left keeps no Zelda or Ganon layout: plain (as open as any - the walks stand;
        # it showed Zelda's room with an east door and a monster)
        from dataclasses import replace as _rp
        for c in moved:
            if rooms[c].room_type in (RoomType.ZELDA_ROOM, RoomType.GANON_ROOM):
                rooms[c].layout_info = _rp(rooms[c].layout_info, room_type=RoomType.PLAIN_ROOM)
        level.boss_room = g
        level.triforce_room_ptr = None
        return
