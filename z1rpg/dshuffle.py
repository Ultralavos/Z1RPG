"""Dungeon Room Shuffle (owner 2026-12-15). Options (build's --dungeons, --pushq):

  dungeons  off / within: each level's rooms are taken out and dealt again over the level's own cells (its shape on
            the map stays). Everything moves with its room: the layout, the monsters and their count, the item and
            whether it stands or drops, the room's trigger (a push block and what it does), its palettes, darkness
            and boss sound. (Full: rules later.)
  pushq     no / yes (2Q push block rooms): as the rooms are dealt, every room whose push block opens shutters takes
            one of PUSH_LAYOUTS (the second quest's push block rooms), and every stair room - open stairs or a push
            block's - one of PUSH_LAYOUTS + STAIR_LAYOUTS. A room whose stairs a push block now shows stops dropping
            its item: it stands (the trigger is the block's).

The deal: the way in first (the entrance room's card, to a cell whose south side isn't one of the level's rooms: the
door south leaves the level - exit_hook); Level 9's Zelda first of all, to a cell with one of the level's below it,
where Ganon goes. Then the cells from the top row, left to right, each a random card of those left.

The stairs: the level's stair rooms (as dealt) in a random order; the first go down to the level's item cellars (its
own count: levels 1-4 every stair room, 5-7 one of three, 8 two of four, 9 two of fourteen), the rest are joined in
pairs by its transport stairways.

The doors: every wall between two of the level's rooms goes in a pile (each room's side of it). Then: a solid wall
north of every old man (a person: an old man or the bomb upgrade man; one with no east, west or south neighbor in
the level first changes places with a random room); a narrow (corridor) stair room's east side solid; Zelda's north,
west and east solid (her door south to Ganon as it was). Each room whose push block opens shutters: one shutter on
a random side toward another of the level's rooms. Then from the way in, room by room as they are reached, sides
north, west, east, south: a random wall from the pile - a key door: a key door on the other side too; a solid wall:
solid both sides, but never one that leaves a room out (another is drawn); an open door or a shutter: the other
side an open door or a shutter; a bomb wall: a bomb wall the other side (walk-through walls likewise); an open door
in a room whose push block doesn't show stairs: a shutter 25% of the time. A shutter only goes in a room whose
monsters' deaths open it (as ZORA's walk reads the triggers) - never in a push
block room, the hungry Goriya's or a person's. A pile out of a kind: an open door (or the kind asked for).
Then the whole game must still be beatable (z1rpg.rando's logic, with the seed's items); else deal again.

Room-keyed tables follow their rooms (z1rpg.roomext's EXTRA, z1rpg.trade's FLOOR_QUEST, z1rpg.counter's ROOMS, the
stat old men).
"""
from . import rom as R

MODES = ("off", "within")
OPTIONS = {"dungeons": "off", "pushq": False}
TRIES = 60


def _z():
    from .rando import _paths
    _paths()
    from gambit import dungeons as D
    parse_exits()
    return D


def parse_exits() -> None:
    """ZORA's reading of a level's rooms (a flood fill from its way in) stops at the room below the way in: south
    out of the way in leaves the level (exit_hook; the clean game's ways in are on the bottom row, with none below)."""
    from zora.rom.parse import levels as PL
    if getattr(PL._exit_room, "z1rpg", False):
        return
    from zora.model.enums import Side
    from zora.model.room_grid import neighbor
    orig = PL._exit_room

    def exit_room(info):
        r = orig(info)
        return r if r is not None else neighbor(info[0x2F], Side.SOUTH)
    exit_room.z1rpg = True
    PL._exit_room = exit_room


def _consts():
    from zora.model.enums import RoomType as T
    push = (T.SINGLE_BLOCK_ROOM, T.DOUBLE_BLOCK, T.REVERSE_C, T.FIVE_PAIR_ROOM, T.GOHMA_ROOM, T.SPIKE_TRAP_ROOM,
            T.MAZE_ROOM, T.GRID_ROOM, T.THREE_ROWS)
    stairs = (T.DIAMOND_STAIR_ROOM, T.NARROW_STAIR_ROOM, T.SPIRAL_STAIR_ROOM)
    return push, stairs


# ---- the cards ------------------------------------------------------------------------------------------------------
FIELDS = ("enemy_info", "layout_info", "item_info", "secret_info", "palette_0", "palette_1")


class Card:
    def __init__(self, room, old):
        self.old = old
        for f in FIELDS:
            setattr(self, f, getattr(room, f))

    @property
    def room_type(self):
        return self.layout_info.room_type

    @property
    def action(self):
        return self.secret_info.trigger

    room_action = action

    @property
    def movable_block(self):
        return self.layout_info.movable_block

    def set_action(self, a):
        from dataclasses import replace
        self.secret_info = replace(self.secret_info, trigger=a)

    def set_layout(self, rt, block):
        from dataclasses import replace
        self.layout_info = replace(self.layout_info, room_type=rt, movable_block=block)


def _barred(card) -> bool:
    from zora.generate.shapes.enemies import monster_barred
    from zora.generate.shapes.bosses import boss_barred
    rt = int(card.room_type)
    return monster_barred(card.enemy_info.monster_value, rt) or \
        boss_barred(rt, card.layout_info.movable_block, card.enemy_info.enemy.value)


def _pushq(card, rng, D) -> None:
    """(owner 2026-12-15) The 2Q push block rooms: a push-block-shutter room or a stair room rolls a new layout."""
    from zora.model.enums import RoomAction as A, RoomType as T
    push, stairs = _consts()
    was = (card.layout_info, card.secret_info)
    if card.action == A.BLOCK_DOOR:
        choices = push
    elif D.has_stairs(card):
        choices = push + stairs
    else:
        return
    door = card.action == A.BLOCK_DOOR
    for _ in range(30):
        card.layout_info, card.secret_info = was
        rt = rng.choice(choices)
        if door:
            card.set_layout(rt, True)
        elif rt in push:                        # the block shows the stairs (an item it dropped now stands)
            card.set_layout(rt, True)
            card.set_action(A.BLOCK_STAIRS)
        else:                                   # open stairs (the diamond's block always on)
            card.set_layout(rt, rt == T.DIAMOND_STAIR_ROOM)
            if card.action == A.BLOCK_STAIRS:
                card.set_action(A.NONE)
        if not _barred(card):
            return
    card.layout_info, card.secret_info = was


# ---- one level ------------------------------------------------------------------------------------------------------
def _deal(level, rng, pushq: bool, D):
    """The cards over the level's cells: {cell: card}."""
    from zora.model.enums import RoomType as T, Side
    from zora.model.room_grid import neighbor
    N, E, S, W = Side.NORTH, Side.EAST, Side.SOUTH, Side.WEST
    cells = sorted(level.room_nums)
    rooms = {r.room_num: r for r in level.rooms if r.room_num in cells}
    cards = {c: Card(rooms[c], c) for c in cells}
    if pushq:
        for c in cells:
            _pushq(cards[c], rng, D)
    left = dict(cards)
    deal = {}
    zelda = next((c for c in cells if cards[c].room_type == T.ZELDA_ROOM), None)
    ganon = next((c for c in cells if cards[c].room_type == T.GANON_ROOM), None)
    if zelda is not None and ganon is not None:
        z = rng.choice([c for c in cells if neighbor(c, S) in rooms])
        deal[z], deal[neighbor(z, S)] = left.pop(zelda), left.pop(ganon)
    ents = [c for c in cells if c not in deal and neighbor(c, S) not in rooms]
    e = rng.choice(ents)
    deal[e] = left.pop(level.entrance_room)
    rest = list(left.values())
    for c in cells:                              # the top row first, left to right
        if c not in deal:
            deal[c] = rest.pop(rng.randrange(len(rest)))
    # an old man with no east, west or south neighbor in the level changes places with a random room
    fixed = {e} | ({neighbor(z, S), z} if zelda is not None and ganon is not None else set())
    for c in cells:
        if deal[c].enemy_info.is_person and not any(neighbor(c, sd) in rooms for sd in (E, W, S)):
            others = [d for d in cells if d not in fixed and d != c and not deal[d].enemy_info.is_person
                      and any(neighbor(d, sd) in rooms for sd in (E, W, S))]
            d = rng.choice(others)
            deal[c], deal[d] = deal[d], deal[c]
    return deal, e


def _stairs(level, deal, rng, D) -> dict:
    """The stair rooms to the level's cellars: {cellar: rooms}."""
    from zora.model.enums import RoomType as T
    st_rooms = [c for c in sorted(deal) if D.has_stairs(deal[c])]
    items = [s for s in level.staircase_rooms if s.room_type == T.ITEM_STAIRCASE]
    trans = [s for s in level.staircase_rooms if s.room_type == T.TRANSPORT_STAIRCASE]
    assert len(st_rooms) == len(items) + 2 * len(trans), (level.level_num, st_rooms, len(items), len(trans))
    rng.shuffle(st_rooms)
    order = list(items)
    rng.shuffle(order)
    out = {}
    for s in order:
        c = st_rooms.pop()
        s.return_dest = c
        if s.return_dest_b is not None:
            s.return_dest_b = c
        out[s.room_num] = [c]
    for s in trans:
        a, b = st_rooms.pop(), st_rooms.pop()
        s.left_exit, s.right_exit = a, b
        out[s.room_num] = [a, b]
    return out


def _shutter_ok(card) -> bool:
    from zora.model.enums import RoomAction as A, Enemy
    if card.enemy_info.is_person or card.enemy_info.enemy == Enemy.HUNGRY_GORIYA:
        return False
    if card.action in (A.BLOCK_DOOR, A.BLOCK_STAIRS):
        return False
    if card.action in (A.ALL_DEAD, A.ALL_DEAD_ITEM):
        return True
    return card.action == A.NONE and card.enemy_info.enemy != Enemy.NOTHING   # (NONE with monsters: becomes ALL_DEAD)


def _doors(level, deal, e, links, rng, D):
    """The walls between the level's cells, dealt from its pile. {cell: {side: wall}} or None (no way through)."""
    from zora.model.enums import RoomAction as A, RoomType as T, Side, WallType as WT
    from zora.model.room_grid import neighbor
    N, E, S, W = Side.NORTH, Side.EAST, Side.SOUTH, Side.WEST
    OPEN, SOLID, SHUT, BOMB = WT.OPEN_DOOR, WT.SOLID_WALL, WT.SHUTTER_DOOR, WT.BOMB_HOLE
    KEYS = (WT.LOCKED_DOOR_1, WT.LOCKED_DOOR_2)
    WALKS = (WT.WALK_THROUGH_WALL_1, WT.WALK_THROUGH_WALL_2)
    cells = set(deal)
    rooms = {r.room_num: r for r in level.rooms if r.room_num in cells}
    pile = [rooms[c].walls[sd] for c in sorted(cells) for sd in Side if neighbor(c, sd) in cells]
    walls = {c: {sd: (None if neighbor(c, sd) in cells else SOLID) for sd in Side} for c in cells}
    walls[e][S] = OPEN                          # the way in and out
    action = {c: deal[c].action for c in cells}

    def take(want):
        """One of want's kinds from the pile (the one found); out of them, an open door (else any wall) goes."""
        for k, t in enumerate(pile):
            if t in want:
                return pile.pop(k)
        if OPEN in pile:
            pile.remove(OPEN)
        elif pile:
            pile.pop()
        return want[0]

    def shut_ok(c):
        return action[c] != A.BLOCK_DOOR and _shutter_ok(deal[c])

    def put(c, sd, a, b):
        n = neighbor(c, sd)
        walls[c][sd], walls[n][sd.opposite] = a, b

    def reach():
        class Tr:
            def __init__(self, rt, w):
                self.room_type, self.walls = rt, {sd: (OPEN if t is None else t) for sd, t in w.items()}
        trial = {c: Tr(deal[c].room_type, walls[c]) for c in cells}
        return D._reach(trial, links, e)

    def solid_pair(c, sd):
        n = neighbor(c, sd)
        if n not in cells:
            return
        put(c, sd, take((SOLID,)), take((SOLID,)))

    # Zelda's door to Ganon as it was; her north, west and east solid
    for c in cells:
        if deal[c].room_type == T.ZELDA_ROOM:
            n = neighbor(c, S)
            if n in cells:
                a = rooms[deal[c].old].walls[S]
                b = rooms[deal[n].old].walls[N] if deal[n].room_type == T.GANON_ROOM else OPEN
                pile_rm = [a, b]
                for t in pile_rm:
                    if t in pile:
                        pile.remove(t)
                put(c, S, a, b)
    # a solid wall north of every old man
    for c in sorted(cells):
        if deal[c].enemy_info.is_person and walls[c][N] is None:
            solid_pair(c, N)
    # the corridor stair room's east, Zelda's north, west and east
    for c in sorted(cells):
        sides = [E] if deal[c].room_type == T.NARROW_STAIR_ROOM else \
            ([N, W, E] if deal[c].room_type == T.ZELDA_ROOM else [])
        for sd in sides:
            if walls[c][sd] is None:
                solid_pair(c, sd)
            elif neighbor(c, sd) in cells and walls[c][sd] != SOLID:
                walls[c][sd] = walls[neighbor(c, sd)][sd.opposite] = SOLID
    # each push-block-shutter room: one shutter toward another of the level's rooms
    for c in sorted(cells):
        if action[c] == A.BLOCK_DOOR:
            free = [sd for sd in Side if walls[c][sd] is None]
            if free:
                sd = rng.choice(free)
                put(c, sd, take((SHUT,)), take((OPEN,)))
    # from the way in, room by room
    todo, seen = [e], {e}
    while todo:
        c = todo.pop(0)
        for sd in (N, W, E, S):
            n = neighbor(c, sd)
            if walls[c][sd] is None:
                k = rng.randrange(len(pile)) if pile else None
                t = pile[k] if k is not None else OPEN
                if t == SOLID:
                    put(c, sd, SOLID, SOLID)
                    if reach() == cells:
                        pile.pop(k)
                        take((SOLID,))
                    else:                           # it would leave rooms out: another wall from the pile
                        walls[c][sd] = walls[n][sd.opposite] = None
                        other = [j for j, x in enumerate(pile) if x != SOLID]
                        if other:
                            k = rng.choice(other)
                            t = pile.pop(k)
                        else:
                            pile.pop(k)
                            t = OPEN
                elif k is not None:
                    pile.pop(k)
                if t != SOLID:
                    if t in KEYS:
                        put(c, sd, t, take(KEYS))
                    elif t == BOMB:
                        put(c, sd, BOMB, take((BOMB,)))
                    elif t in WALKS:
                        put(c, sd, t, take(WALKS))
                    else:                           # an open door or a shutter
                        mine = t if t in (OPEN, SHUT) else OPEN
                        if mine == SHUT and not shut_ok(c):
                            mine = OPEN
                        if mine == OPEN and action[c] != A.BLOCK_STAIRS and shut_ok(c) and rng.randrange(4) == 0:
                            mine = SHUT
                        other = take((OPEN, SHUT))
                        if other == SHUT and not shut_ok(n):
                            other = OPEN
                        put(c, sd, mine, other)
            if n in cells and n not in seen and walls[c][sd] != SOLID:
                seen.add(n)
                todo.append(n)
        for t in links.get(c, ()):
            if t not in seen:
                seen.add(t)
                todo.append(t)
    if any(walls[c][sd] is None for c in cells for sd in Side):
        return None
    if reach() != cells:
        return None
    for c in cells:                             # a shutter's room opens it as its monsters die
        if any(walls[c][sd] == SHUT for sd in Side) and deal[c].action == A.NONE:
            deal[c].set_action(A.ALL_DEAD)
    return walls


def shuffle_level(level, rng, pushq: bool, D) -> dict:
    """One level dealt (the model changed in place). Returns {old cell: new cell}."""
    from zora.model.enums import Side
    for attempt in range(200):
        deal, e = _deal(level, rng, pushq, D)
        saved = [(s, s.return_dest, s.return_dest_b, s.left_exit, s.right_exit) for s in level.staircase_rooms]
        _stairs(level, deal, rng, D)
        links = {}
        for s in level.staircase_rooms:
            if s.left_exit is not None and s.right_exit is not None and s.room_type.name == "TRANSPORT_STAIRCASE":
                links.setdefault(s.left_exit, []).append(s.right_exit)
                links.setdefault(s.right_exit, []).append(s.left_exit)
        walls = None
        for _ in range(20):
            walls = _doors(level, deal, e, links, rng, D)
            if walls is not None:
                break
        if walls is None:
            for s, a, b, l, r in saved:
                s.return_dest, s.return_dest_b, s.left_exit, s.right_exit = a, b, l, r
            continue
        rooms = {r.room_num: r for r in level.rooms if r.room_num in deal}
        where = {}
        for c, card in deal.items():
            r = rooms[c]
            for f in FIELDS:
                setattr(r, f, getattr(card, f))
            for sd in Side:
                r.walls[sd] = walls[c][sd]
            where[card.old] = c
        level.entrance_room = e
        if level.boss_room in where:
            level.boss_room = where[level.boss_room]
        level.triforce_room_ptr = None
        return where
    raise RuntimeError(f"dshuffle: level {level.level_num}: no deal")


# ---- the seed's plan ------------------------------------------------------------------------------------------------
REGIONS = ((0x8700, 0x600), (0x9300 + 0xFC, 0xFC * 9))     # bank 6: grids 1-2's blocks, levels 1-9's information


def plan(src: bytes, out: bytes, options: dict, rng, pieces) -> dict:
    """The seed's dungeons: {"bank6": [(cpu, bytes)], "where": {(level, old room): new room}}."""
    from . import rando
    o = dict(OPTIONS, **(options or {}))
    D = _z()
    game0 = rando.Game(src, out)
    left0 = set(rando.Logic(game0).check(dict(game0.items), dict(game0.dests), pieces)[0])
    from zora.rom.layout import LEVEL_INFO_ADDRESS, LEVEL_INFO_SIZE, LEVEL_1_6_DATA_ADDRESS
    from zora.rom.serialize.levels import encode_level_block, _serialize_level_info
    for attempt in range(TRIES):
        world = D.parse(rando.hybrid(src, out))
        where, ways, stairs = {}, {}, {}
        for level in world.levels:
            w = shuffle_level(level, rng, o["pushq"], D)
            where.update({(level.level_num, a): b for a, b in w.items()})
            ways[level.level_num] = level.entrance_room
            stairs[level.level_num] = [(s.room_type.name, s.return_dest, s.left_exit, s.right_exit)
                                       for s in level.staircase_rooms]
        bad = D.fix_spots(world)
        if bad:
            continue
        h = bytearray(rando.hybrid(src, out))
        code = getattr(world.dungeon_nothing_code, "value", world.dungeon_nothing_code)
        for slot, block in zip((0, 1), world.blocks):
            enc = encode_level_block(block, code)
            at = LEVEL_1_6_DATA_ADDRESS + 0x300 * slot
            h[at:at + len(enc)] = enc
        for lv in world.levels:
            at = LEVEL_INFO_ADDRESS + lv.level_num * LEVEL_INFO_SIZE
            blk = bytearray(h[at:at + LEVEL_INFO_SIZE])
            _serialize_level_info(lv, blk)
            h[at:at + LEVEL_INFO_SIZE] = blk
        p = {"bank6": [(a, bytes(h[R.off(6, a):R.off(6, a) + n])) for a, n in REGIONS], "where": where,
             "options": o, "ways": ways, "stairs": stairs}
        # beatable with the seed's own items (z1rpg.rando's logic)
        trial = bytearray(out)
        install(trial, p)
        saved = setup(p)
        try:
            game = rando.Game(src, bytes(trial))
            logic = rando.Logic(game)
            left, win = logic.check(dict(game.items), dict(game.dests), pieces)
        finally:
            restore(saved)
        if not (set(left) - left0) and _zelda(logic, game, pieces):
            return p
    raise RuntimeError("dshuffle: no deal passed the logic check")


def _zelda(logic, game, pieces) -> bool:
    """Ganon beaten with the seed's items (the trades aside: z1rpg.rando's check wants their quest items too)."""
    items = {sp: it for sp, it in game.items.items() if sp[0] != "trade"}
    left, win = logic.check(items, dict(game.dests), pieces)
    return win


def spoiler(p: dict) -> list:
    """The dealt levels: each way in, its item stairs and transport pairs (rooms as column, row)."""
    at = lambda c: f"${c:02X} ({chr(ord('A') + (c >> 4))}{(c & 15) + 1})"
    lines = ["Dungeon rooms (within each level" + (", 2Q push block rooms" if p["options"]["pushq"] else "") + "):"]
    for lv in sorted(p["ways"]):
        items = [at(r) for t, r, a, b in p["stairs"][lv] if t == "ITEM_STAIRCASE"]
        trans = [f"{at(a)} <-> {at(b)}" for t, r, a, b in p["stairs"][lv] if t == "TRANSPORT_STAIRCASE"]
        lines.append(f"  Level {lv}: way in {at(p['ways'][lv])}; item stairs {', '.join(items) or '-'}"
                     + (f"; transports {', '.join(trans)}" if trans else ""))
    return lines


def install(rom: bytearray, p: dict) -> None:
    """The dealt levels' bytes (after z1rpg.tweaks, which reads the first quest's)."""
    for a, data in p["bank6"]:
        rom[R.off(6, a):R.off(6, a) + len(data)] = data


def move(p: dict, lv: int, room: int) -> int:
    return p["where"].get((lv, room), room)


def setup(p: dict) -> dict:
    """The room-keyed tables to the rooms' new cells. Returns what to restore."""
    from . import trade, roomext, counter
    saved = {"FLOOR_QUEST": list(trade.FLOOR_QUEST), "EXTRA": dict(roomext.EXTRA), "ROOMS": dict(counter.ROOMS)}
    trade.FLOOR_QUEST[:] = [(lv, move(p, lv, rm), n) for lv, rm, n in saved["FLOOR_QUEST"]]
    roomext.EXTRA.clear()
    roomext.EXTRA.update({(lv, move(p, lv, rm)): c for (lv, rm), c in saved["EXTRA"].items()})
    counter.ROOMS.clear()
    counter.ROOMS.update({lv: tuple(move(p, lv, rm) for rm in rms) for lv, rms in saved["ROOMS"].items()})
    return saved


def restore(saved: dict) -> None:
    from . import trade, roomext, counter
    trade.FLOOR_QUEST[:] = saved["FLOOR_QUEST"]
    roomext.EXTRA.clear()
    roomext.EXTRA.update(saved["EXTRA"])
    counter.ROOMS.clear()
    counter.ROOMS.update(saved["ROOMS"])


# ---- the way out ----------------------------------------------------------------------------------------------------
EXIT_HOOK = 0xB543                      # bank 5: a room change's "LDA $EC / BPL" (past the map: leave the level)
EXIT_BYTES = bytes.fromhex("a5ec1012")
START_ROOM = 0x6BAD                     # the level information's way in (RAM)
RETURN_AT = 0xEA11                      # bank 7: the room's load (the overworld's way back, $0526)
RETURN_BYTES = bytes.fromhex("a510d007ad2605c9ffd003adad6b85ebcd2605d005a9ff8d2605")
RETURN_NEW = bytes.fromhex("a510d010ad2605c9fff00985eba9ff8d2605d006adad6b85ebea")


def exit_hook(rom: bytearray) -> None:
    """(the Gambitomizer's gambit.dungeons) South out of a level's way in leaves the level wherever on the map it
    is (the game leaves only south off the bottom row); and only the overworld's load takes the way back (a way in
    numbered as the overworld screen Link came from put him at the start screen)."""
    from . import space
    from .asm import Asm
    a = Asm(space.next_free(rom, "bank5"))
    a.b(0xA5, 0x10).br(0xF0, "van").b(0xE0, 0x01).br(0xD0, "van")             # a level, going south (X 1)
    a.b(0xA5, 0xEB).abs(0xCD, START_ROOM).br(0xD0, "van").abs(0x4C, 0xB547)    # from the way in: leave
    a.label("van").b(0xA5, 0xEC).br(0x10, "ret").abs(0x4C, 0xB547)
    a.label("ret").abs(0x4C, 0xB559)
    assert space.alloc(rom, "bank5", a.bytes()) == a.org
    R.patch(rom, 5, EXIT_HOOK, EXIT_BYTES, bytes([0x4C, a.org & 0xFF, a.org >> 8, 0xEA]), "dshuffle: the level exit")
    R.patch(rom, 7, RETURN_AT, RETURN_BYTES, RETURN_NEW, "dshuffle: the way back")
