"""Dungeon Room Shuffle (owner 2026-12-15). Options (build's --dungeons, --pushq):

  dungeons  off / within: each level's rooms are taken out and dealt again over the level's own cells (its shape on
            the map stays). Everything moves with its room: the layout, the monsters and their count, the item and
            whether it stands or drops, the room's trigger (a push block and what it does), its palettes, darkness
            and boss sound.
            full: the rooms are pooled between the levels and their items dealt again in each level (full_deal),
            then each level's rooms dealt over its cells as within.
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

Extra dungeon entrances (owner 2026-12-15; random shapes only): a section of a level cut off from its way in gets
a way in of its own (z1rpg.shapes) instead of an opened wall - up to one more for levels 1-6, two more for 7-9, the
sections apart from each other - each at a Door Repair cave's screen (it is that level's entrance now; the overworld
shuffle moves it as any other). Going in there starts Link in that section's way in (entrances: $6012 holds it while Link is in the level, $FF for the level's own); the
recorder
takes Link to the way in the level's triforce is reached from; the Lost Hills old man (B13) names the levels.

Room-keyed tables follow their rooms (z1rpg.roomext's EXTRA, z1rpg.trade's FLOOR_QUEST, z1rpg.counter's ROOMS, the
stat old men).
"""
from . import rom as R

MODES = ("off", "within", "full", "shapes", "mixed")   # (mixed: owner 2026-12-16, mixed chaos)
DRAW_ORDER = (7, 6, 4, 8, 3, 1, 2, 5, 9)     # (owner 2026-12-15) the full shuffle's draws; 9 takes what's left
OPTIONS = {"dungeons": "off", "pushq": False, "extra": False, "bosses": False, "ganonzelda": "no", "secondq": False,
           "dlogic": "default", "q2": None, "bombmen": "no", "goriya": "no",
           "ichaos": False, "classic": False, "tchaos": False, "majors_on": False,
           "ow_changed": False, "droptiles": False, "variety": False}   # (the test branch, owner 2026-12-26: random drop tiles)             # (z1rpg.ichaos also reads the plan's "hearts" and "mapcomp", the build's)   # (owner 2026-12-19: z1rpg.people)
GZ_MODES = ("no", "linked", "unlinked")     # (owner 2026-12-15, ZORA's: Shuffle Ganon and Zelda; linked: Ganon
                                            #  must be beaten - ZORA's Force Ganon Fight)
BOSS_SETS = 0x8014                          # bank 3: the boss-set pointers (0 the overworld, 1-9 the levels)
DOOR_REPAIR = 0x17                      # (the extra dungeon entrances' screens: these caves')
EXTRA_STARTS = {}                       # level -> its extra ways in (set while a plan is in place: setup)
TRIES = 60


LABELS = {}                             # (z1rpg.secondq's 2Q dungeons: a level's shown number, while a plan is in place)


def label(n: int) -> int:
    """The number the player sees for level n (2Q dungeons: 2-3, 4-5 and 7-8 swap, as the second quest's)."""
    return LABELS.get(n, n)


def type_2q(o: dict) -> bool:
    """(owner 2026-12-18) The "2Q" dungeon type (z1rpg.secondq): second quest set, dungeon rooms off (as the game has
    them) or within / full (owner 2026-12-19: z1rpg.q2shuffle) - the second quest's shapes."""
    return bool(o.get("secondq")) and o.get("dungeons", "off") in ("off", "within", "full")


def is_2q(o: dict) -> bool:
    """(owner 2026-12-19) The dungeons run the second quest's logic (its rooms, items, people, monsters, numbers):
    the dungeon logic flag ("q2", resolved by the build: default - the type's own; random - once a seed)."""
    return bool(o["q2"]) if o.get("q2") is not None else type_2q(o)


def _z():
    from .rando import _paths
    _paths()
    from gambit import dungeons as D
    parse_exits()
    _turnstile(D)
    return D


def _turnstile(D) -> None:
    """(owner 2026-12-20) The turnstile room: Link coming in from the north or south only turns west or east, from the
    west or east only north or south - never straight through (as the emulator measured it: zora.generate.dungeon_walk's
    MEASURED_TURNSTILE_ROW, the logic's walk). Straight on, it is a block: the walls' cut-off part repair then moves a
    transport's end past it (else a bomb wall around it). gambit.dungeons.passes gains the rule (its walks call it)."""
    if getattr(D.passes, "turnstile", False):
        return
    from zora.model.enums import RoomType, Side
    base = D.passes
    ns = {Side.NORTH, Side.SOUTH}

    def passes(room_type, a, b):
        if a is not None and room_type == RoomType.TURNSTILE_ROOM:
            return a == b or ((a in ns) != (b in ns))
        if a is None and room_type == RoomType.VERTICAL_CHUTE_ROOM:
            return b == Side.EAST               # (owner 2026-12-27 bug: rooms cut off past a chute) only the
        return base(room_type, a, b)            #  push-block chute has stairs: Link comes up east of the chute
    passes.turnstile = True
    D.passes = passes


def parse_world(h: bytes, src: bytes = None, grids: dict = None):
    """ZORA's reading of the game, each level from the grid it lives in (z1rpg.levels: bank 6 $8000's pointers;
    ZORA itself reads levels 1-6 from one block and 7-9 from another)."""
    from . import levels as LV
    D = _z()
    grids = grids or {n: LV.grid_of(h, n) for n in range(1, 10)}
    if all(grids[n] == LV.FIRST_QUEST[n] for n in grids) and not EXTRA_STARTS:
        return D.parse(h)
    plain = bytearray(h)                        # (ZORA's own read first: the clean ROM's levels; then each level
    if src is not None:                         #  read again from its own grid)
        for a, n in ((LV.BLOCK_TABLE, 0x14), (0x8700, 0xC00), (0x9300, 0xFC * 10)):
            plain[R.off(6, a):R.off(6, a) + n] = src[R.off(6, a):R.off(6, a) + n]
    world = D.parse(bytes(plain))
    from zora.rom.revision import finished_in_prg0_layout
    from zora.rom.parse.bin_files import load_bin_files_from_rom
    from zora.rom.parse.enemies import _parse_mixed_enemy_groups
    from zora.rom.parse.levels import _parse_block, _parse_level
    from zora.rom.layout import LEVEL_1_6_DATA_ADDRESS
    image = finished_in_prg0_layout(h)
    bins = load_bin_files_from_rom(image)
    mixed = _parse_mixed_enemy_groups(bins)
    code = getattr(world.dungeon_nothing_code, "value", world.dungeon_nothing_code)
    data = {g: bytes(image[LEVEL_1_6_DATA_ADDRESS + 0x300 * (g - 1):LEVEL_1_6_DATA_ADDRESS + 0x300 * g])
            for g in (1, 2, 3, 4)}
    blocks = {g: _parse_block(data[g], mixed, code) for g in data}
    world.levels = [_parse_extra(n, lambda n=n: _parse_level(n, data[grids[n]], blocks[grids[n]], bins,
                                                             level_info=bins.level_info))
                    for n in range(1, 10)]
    world.blocks = [blocks[g] for g in (1, 2, 3, 4)]
    return world


def _parse_extra(n, parse):
    """A level read with its extra ways in (EXTRA_STARTS): ZORA's flood fill from each of them too (each way in's
    room below is the way out, as the first's)."""
    more = EXTRA_STARTS.get(n, [])
    if not more:
        return parse()
    from zora.rom.parse import levels as PL
    from zora.model.enums import Side
    from zora.model.room_grid import neighbor
    orig = PL._flood_fill_level_rooms

    def flood(entrance_room, staircase_slots, t, exit_room=None):
        out = orig(entrance_room, staircase_slots, t, exit_room)
        for r in more:
            out |= orig(r, staircase_slots, t, neighbor(r, Side.SOUTH))
        return out
    PL._flood_fill_level_rooms = flood
    try:
        lv = parse()
    finally:
        PL._flood_fill_level_rooms = orig
    lv.extra_entrances = list(more)
    return lv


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
        return neighbor(info[0x2F], Side.SOUTH)     # (z1rpg has no exit room byte: its exit_hook instead)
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
    def __init__(self, room, old, lv=0, entrance=False):
        self.old, self.lv, self.entrance = old, lv, entrance
        self.had_item, self.token = False, None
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
    from zora.generate.shapes.tables import LANMOLA_BAD_LAYOUTS
    from zora.model.enums import Enemy, RoomType
    rt = int(card.room_type)
    if card.room_type == RoomType.TURNSTILE_ROOM and card.enemy_info.enemy != Enemy.NOTHING:
        return True                             # (owner 2026-12-20: a turnstile room's monsters freeze the game as
                                                #  they appear - the game's own are all empty; ZORA's SH-ENEMY-03)
    if card.enemy_info.enemy in (Enemy.RED_LANMOLA, Enemy.BLUE_LANMOLA) and card.room_type in LANMOLA_BAD_LAYOUTS:
        return True                             # (owner 2026-12-15: the rooms Lanmolas crash the game in)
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
def _cards(level, rng, pushq: bool, D) -> list:
    """The level's rooms as cards (the 2Q push block rooms rolled)."""
    cells = sorted(level.room_nums)
    rooms = {r.room_num: r for r in level.rooms if r.room_num in cells}
    cards = [Card(rooms[c], c, level.level_num, c == level.entrance_room) for c in cells]
    if pushq:
        for card in cards:
            _pushq(card, rng, D)
    return cards


def _deal(level, cards, rng):
    """The cards over the level's cells: {cell: card}."""
    from zora.model.enums import RoomType as T, Side
    from zora.model.room_grid import neighbor
    N, E, S, W = Side.NORTH, Side.EAST, Side.SOUTH, Side.WEST
    cells = sorted(level.room_nums)
    rooms = set(cells)
    cards = {k: card for k, card in enumerate(cards)}
    left = dict(cards)
    deal = {}
    zelda = next((k for k in cards if cards[k].room_type == T.ZELDA_ROOM), None)
    ganon = next((k for k in cards if cards[k].room_type == T.GANON_ROOM), None)
    if zelda is not None and ganon is not None:
        z = rng.choice([c for c in cells if neighbor(c, S) in rooms])
        deal[z], deal[neighbor(z, S)] = left.pop(zelda), left.pop(ganon)
    ents = [c for c in cells if c not in deal and neighbor(c, S) not in rooms]
    # (0.274, owner 2026-12-29) Level 9: the way in with a room north of it for the guardian, his room leading on (1 to
    # 3 more rooms north, east or west) - he is dealt there
    from zora.model.levels import L9_ENTRY_PERSON
    guard = next((k for k in left if cards[k].enemy_info.is_person and cards[k].enemy_info.enemy == L9_ENTRY_PERSON),
                 None) if level.level_num == 9 else None
    if guard is not None:
        g_ents = [c for c in ents if neighbor(c, N) in rooms and neighbor(c, N) not in deal
                  and any(neighbor(neighbor(c, N), sd) in rooms for sd in (N, E, W))]
        if g_ents:
            ents = g_ents
        else:
            guard = None
    e = rng.choice(ents)
    deal[e] = left.pop(next(k for k in cards if cards[k].entrance))
    if guard is not None:
        deal[neighbor(e, N)] = left.pop(guard)
    rest = list(left.values())
    for c in cells:                              # the top row first, left to right
        if c not in deal:
            deal[c] = rest.pop(rng.randrange(len(rest)))
    # an old man with no east, west or south neighbor in the level changes places with a random room
    fixed = {e} | ({neighbor(z, S), z} if zelda is not None and ganon is not None else set()) \
        | ({neighbor(e, N)} if guard is not None else set())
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
    # a solid wall north of every old man (0.274: not Level 9's guardian - his room leads on, maybe north)
    from zora.model.levels import L9_ENTRY_PERSON
    for c in sorted(cells):
        if deal[c].enemy_info.is_person and walls[c][N] is None \
                and not (level.level_num == 9 and deal[c].enemy_info.enemy == L9_ENTRY_PERSON):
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


def shuffle_level(level, rng, pushq: bool, D, cards=None, qty=None) -> dict:
    """One level dealt (the model changed in place): its own cards, or the cards given (full: some from other
    levels; qty: each level's monster counts). Returns {card: new cell}."""
    from zora.model.enums import Side
    from dataclasses import replace
    if cards is None:
        cards = _cards(level, rng, pushq, D)
    for attempt in range(200):
        deal, e = _deal(level, cards, rng)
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
            if qty is not None and card.lv != level.level_num:      # its monster count, as near as this level has
                n = qty[card.lv][card.enemy_info.count_index]
                k = min(range(4), key=lambda i: (abs(qty[level.level_num][i] - n), i))
                r.enemy_info = replace(r.enemy_info, count_index=k)
            for sd in Side:
                r.walls[sd] = walls[c][sd]
            where[card] = c
        level.entrance_room = e
        own = {card.old: c for card, c in where.items() if card.lv == level.level_num}
        if level.boss_room in own and deal[own[level.boss_room]].lv == level.level_num:
            level.boss_room = own[level.boss_room]
        else:                                   # (the boss's roar: a boss room this level has, if any)
            bosses = [c for c, card in deal.items() if getattr(card.enemy_info.enemy, "is_boss", False)]
            if bosses:
                level.boss_room = bosses[0]
        level.triforce_room_ptr = None
        return where
    raise RuntimeError(f"dshuffle: level {level.level_num}: no deal")


WATER = "~"


def _squares(layout):
    """(land, water) squares of a layout, as (column, row)."""
    from zora.generate.item_spots import FLOORS, LAYOUT_ID_MASK
    rows = FLOORS[layout & LAYOUT_ID_MASK]
    land = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch in ".:_"}
    water = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == WATER}
    return land, water


def _spread(starts, land, water, ladder: bool) -> set:
    """The land Link walks to from starts (with the ladder: across one square of water)."""
    seen, todo = set(), [q for q in starts if q in land]
    while todo:
        q = todo.pop()
        if q in seen:
            continue
        seen.add(q)
        x, y = q
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n in land:
                todo.append(n)
            elif ladder and n in water and (x + 2 * dx, y + 2 * dy) in land:
                todo.append((x + 2 * dx, y + 2 * dy))
    return seen


def _ups(level) -> dict:
    """room -> the squares Link comes up stairs onto (column, row)."""
    from zora.generate.item_spots import FIRST_COLUMN_X, FIRST_ROW_Y
    out = {}
    for st in level.staircase_rooms:
        for c in (st.return_dest, st.left_exit, st.right_exit):
            if c is not None:
                out.setdefault(c, set()).add((st.exit_x - FIRST_COLUMN_X, st.exit_y + 1 - FIRST_ROW_Y))
    return out


def _sq(spot):
    from zora.generate.item_spots import FIRST_COLUMN_X, FIRST_ROW_Y, SPOT_X_SHIFT, SPOT_Y_MASK
    return (spot >> SPOT_X_SHIFT) - FIRST_COLUMN_X, (spot & SPOT_Y_MASK) - FIRST_ROW_Y


def item_reach(level, D) -> dict:
    """(owner 2026-12-15) Each item room: "foot" (Link walks to its square), "ladder" (across water), None (not at
    all: a block, water, a statue or stairs, or walled-in land)."""
    from zora.model.enums import Item
    rooms = {r.room_num: r for r in level.rooms}
    own = {c: rooms[c] for c in level.room_nums if c in rooms}
    arr = D.arrivals(own, D._dlinks(level, own), level.entrance_room)
    ups = _ups(level)
    out = {}
    for c, r in own.items():
        if r.item_info.item == Item.NOTHING:
            continue
        out[c] = _reach_kind(r, arr.get(c, set()), ups.get(c, set()), level.item_position_table[int(r.item_position)], D)
    return out


def _reach_kind(r, came, ups, spot, D):
    land, water = _squares(r.layout_code)
    starts = {q for sd in came if sd is not None for q in D.DOOR_SQUARES[sd]} | set(ups)
    q = _sq(spot)
    if q not in land:
        return None
    if q in _spread(starts, land, water, False):
        return "foot"
    if q in _spread(starts, land, water, True):
        return "ladder"
    return None


def _ldests(game) -> dict:
    """(0.257) The logic's dests as z1rpg.rando's: a trade's screen is ("trade", k), so what a trade gives counts
    (owner 2026-12-28: arrows and rings now come from trades)."""
    from . import trade
    out = dict(game.dests)
    for k, t in enumerate(trade.TRADES):
        s = getattr(game, "where", {}).get(t[0]) or owquest_where(t[0])     # (not trade.WHERE: a build before's)
        if out.get(s) == trade.DEST:            # (only where the trade's cave is: a shuffled overworld's screen
            out[s] = ("trade", k)               #  holding another cave keeps it)
    return out


def owquest_where(screen: int) -> int:
    from . import owquest
    return owquest.FULL_WHERE.get(screen, screen)


def _access(world, D, items: dict) -> list:
    """(owner 2026-12-15) Every room item stands on land Link can get to (the ladder allowed; never on a block or
    water): another of the level's four item squares if need be, else it goes to the nearest empty room that has
    one (items: the item tables' rooms follow). And every stairway brings Link up onto land he can walk out of the
    room from (the ladder allowed). Returns what has no place (none expected)."""
    from dataclasses import replace
    from zora.model.enums import Item, ItemPosition, RoomAction as A, Side, WallType as WT
    from zora.model.room_grid import neighbor
    from gambit.items import BARRED_TYPES
    bad = []
    for level in world.levels:
        n = level.level_num
        rooms = {r.room_num: r for r in level.rooms}
        own = {c: rooms[c] for c in level.room_nums if c in rooms}
        arr = D.arrivals(own, D._dlinks(level, own), level.entrance_room)
        ups = _ups(level)
        table = level.item_position_table
        rank = {"foot": 0, "ladder": 1}

        def best(r, c):
            ks = [(rank[kd], int(table[k] not in D.drop_squares(r.layout_code)), k != int(r.item_position), k)
                  for k in range(4) for kd in [_reach_kind(r, arr.get(c, set()), ups.get(c, set()), table[k], D)]
                  if kd is not None]
            return min(ks)[3] if ks else None
        from zora.model.enums import Enemy as _E
        for c, r in sorted(own.items()):
            if r.item_info.item == Item.NOTHING:
                continue
            # (0.260, owner 2026-12-28) a room by Zelda's door (z1rpg.ganonzelda's gate: its trigger LAST_BOSS, which
            # hides a room's item at load - only Ganon's death shows it) has its item moved to the nearest room
            # empty and fit for a drop, dropping there when its monsters die
            gated = r.room_action == A.LAST_BOSS and r.enemy != _E.THE_BEAST
            k = None if gated else best(r, c)
            if k is not None:
                r.item_position = ItemPosition(k)
                continue
            dist = lambda d: abs((d & 15) - (c & 15)) + abs((d >> 4) - (c >> 4))
            for d in sorted(own, key=lambda d: (dist(d), d)):
                t = own[d]
                if d == c or t.item_info.item != Item.NOTHING or t.is_person or t.room_type in BARRED_TYPES \
                        or t.room_action in (A.BLOCK_STAIRS, A.MONEY_OR_LIFE, A.LAST_BOSS) or d not in arr \
                        or t.enemy in (_E.THE_BEAST, _E.THE_KIDNAPPED) or (gated and d == level.entrance_room):
                    continue
                k = best(t, d)
                if k is None:
                    continue
                t.item_info = replace(t.item_info, item=r.item_info.item)
                t.item_position = ItemPosition(k)
                r.item_info = replace(r.item_info, item=Item.NOTHING)
                if r.room_action == A.ALL_DEAD_ITEM or gated:   # (it dropped: it drops in its new room)
                    if not gated:
                        shut = WT.SHUTTER_DOOR in [r.walls[sd] for sd in Side]
                        r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD if shut else A.NONE)
                    if t.room_action in (A.NONE, A.ALL_DEAD) and t.enemy_info.enemy.value:
                        t.secret_info = replace(t.secret_info, trigger=A.ALL_DEAD_ITEM)
                for key, v in list(items.items()):
                    if key[0] == n and v == c:
                        items[key] = d
                level.triforce_room_ptr = None
                break
            else:
                bad.append(("item", n, c))
        # the stairs' way out
        for st in level.staircase_rooms:
            rs = [x for x in (st.return_dest, st.left_exit, st.right_exit) if x is not None and x in own]
            if not rs:
                continue
            if len(rs) > 1 and any(not D.has_stairs(own[x]) for x in rs):     # (a one-way transport: the room
                rs = [x for x in rs if not D.has_stairs(own[x])]               #  it comes up in, only)
            chute = [x for x in rs if own[x].room_type == own[x].room_type.VERTICAL_CHUTE_ROOM
                     and own[x].room_action == A.BLOCK_STAIRS]
            if chute:                           # (0.216: the push-block chute - Link comes up east of it, leaves east)
                rs = chute

            def out_ok(x, y):
                for c in rs:
                    r = own[c]
                    land, water = _squares(r.layout_code)
                    sides = [sd for sd in Side if r.walls[sd] != WT.SOLID_WALL
                             and (neighbor(c, sd) in own or (c == level.entrance_room and sd == Side.SOUTH))
                             and (not chute or sd == Side.EAST)]
                    goal = {q for sd in sides for q in D.DOOR_SQUARES[sd]}
                    if not (_spread({(x - 2, y + 1 - 6)}, land, water, True) & goal):
                        return False
                return True
            if out_ok(st.exit_x, st.exit_y):
                continue
            cand = [(xx, yy) for xx in range(0x2, 0xE) for yy in range(0x5, 0xC) if out_ok(xx, yy)]
            if not cand:
                bad.append(("stairs", n, st.room_num))
                continue
            st.exit_x, st.exit_y = min(cand, key=lambda q: (abs(q[0] - st.exit_x) + abs(q[1] - st.exit_y), q))
    return bad


# ---- the full shuffle -----------------------------------------------------------------------------------------------
class Retry(Exception):
    pass


def _feasible(pool, caps, compat) -> bool:
    """Can every card left go to a level with room for it (each to one its monsters can be drawn in)?"""
    groups = {}
    for card in pool:
        groups[compat[id(card)]] = groups.get(compat[id(card)], 0) + 1
    levels = [n for n, c in caps.items() if c > 0]
    # max flow: groups -> levels (Edmonds-Karp on a small graph)
    gs = list(groups)
    src, snk = "s", "t"
    cap = {}
    def add(a, b, c):
        cap[(a, b)] = cap.get((a, b), 0) + c
        cap.setdefault((b, a), 0)
    for g in gs:
        add(src, ("g", g), groups[g])
        for n in g:
            if caps.get(n, 0) > 0:
                add(("g", g), ("l", n), groups[g])
    for n in levels:
        add(("l", n), snk, caps[n])
    adj = {}
    for (a, b) in cap:
        adj.setdefault(a, []).append(b)
    flow, need = 0, len(pool)
    while True:
        prev, q = {src: None}, [src]
        while q and snk not in prev:
            a = q.pop(0)
            for b in adj.get(a, ()):
                if b not in prev and cap[(a, b)] > 0:
                    prev[b] = a
                    q.append(b)
        if snk not in prev:
            break
        f, b = need, snk
        while prev[b] is not None:
            f = min(f, cap[(prev[b], b)])
            b = prev[b]
        b = snk
        while prev[b] is not None:
            cap[(prev[b], b)] -= f
            cap[(b, prev[b])] += f
            b = prev[b]
        flow += f
    return flow == need


def _item_kind(code, extra, quest, nothing):
    """major / heart / triforce / map / compass / minor (None: no item)."""
    from .rando import MAJOR, HEART, TRIFORCE, MAP, COMPASS
    if code == nothing:
        return None
    if extra is not None or quest or code in MAJOR:
        return "major"
    return {HEART: "heart", TRIFORCE: "triforce", MAP: "map", COMPASS: "compass"}.get(code, "minor")


def full_deal(world, rng, pushq: bool, D):
    """(owner 2026-12-15) Full dungeon shuffle. Each level's rooms come out as cards; all but its stair rooms, its
    way in, its people (old men, the bomb upgrade man), the hungry Goriya's room and Zelda's and Ganon's go in one
    pool. Levels 7, 6, 4, 8, 3, 1, 2, 5 draw as many as they put in (at random, only rooms whose monsters - and boss -
    the level can draw: a monster can go to a level of a family it is found in, levels 1/2/7, 3/5/8 and 4/6/9 being
    the families, a boss to one with its boss pictures too), 9 takes what is left. Every room's item comes out into
    its level's item pool; then each level's items are dealt over the rooms it now has that held an item: the floor
    majors and heart containers first, then the triforce, the map, the compass, the minor items; minor items left
    over go to the levels short of them. A level with fewer item rooms than majors, heart containers, triforce, map
    and compass trades a room without an item for one with, from a level with one to spare.
    Returns ({level: cards}, {(level, old room): None}) (the items' new cells filled in by the deal)."""
    from dataclasses import replace
    from zora.model.enums import RoomType as T, Enemy, Item
    from . import roomext, trade
    lvls = {lv.level_num: lv for lv in world.levels}
    # (an empty room reads as Item.NOTHING, $7F; the level block writes it as the dungeons' "no item", $03 - which
    # as a room's item to drop is the magical sword: never deal $7F out as an item, or $03 in as "no item")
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

    quests = {(lv, rm) for lv, rm, n in trade.FLOOR_QUEST}
    tokens, own, pool, compat = {}, {}, [], {}
    for n, lv in lvls.items():
        tokens[n] = []
        own[n] = []
        for card in _cards(lv, rng, pushq, D):
            special = card.room_type in (T.ZELDA_ROOM, T.GANON_ROOM)
            code = int(card.item_info.item)
            if not special and code != nothing:
                kind = _item_kind(code, roomext.EXTRA.get((n, card.old)), (n, card.old) in quests, nothing)
                tokens[n].append((kind, (n, card.old), code))
                card.had_item = True
                card.item_info = replace(card.item_info, item=Item(nothing))
            keep = (D.has_stairs(card) or card.entrance or card.enemy_info.is_person or special
                    or card.enemy_info.enemy == Enemy.HUNGRY_GORIYA)
            (own[n] if keep else pool).append(card)
            if not keep:
                compat[id(card)] = frozenset(m for m in lvls if can(card, m))
    caps = {n: len(lv.room_nums) - len(own[n]) for n, lv in lvls.items()}
    if not _feasible(pool, caps, compat):
        raise Retry
    sets = {n: list(own[n]) for n in lvls}
    drawn = {n: [] for n in lvls}
    for n in DRAW_ORDER:
        for _ in range(caps[n]):
            cands = [c for c in pool if n in compat[id(c)]]
            rng.shuffle(cands)
            for card in cands:
                pool.remove(card)
                caps[n] -= 1
                if _feasible(pool, caps, compat):
                    drawn[n].append(card)
                    break
                pool.append(card)
                caps[n] += 1
            else:
                raise Retry
    assert not pool
    # enough item rooms for each level's majors, heart containers, triforce, map and compass
    need = {n: sum(k != "minor" for k, _, _ in tokens[n]) for n in lvls}
    spots = lambda n: sum(c.had_item for c in own[n] + drawn[n])
    for n in lvls:
        while spots(n) < need[n]:
            done = False
            for m in rng.sample(list(lvls), len(lvls)):
                if m == n or spots(m) <= need[m]:
                    continue
                xs = [x for x in drawn[m] if x.had_item and n in compat[id(x)]]
                ys = [y for y in drawn[n] if not y.had_item and m in compat[id(y)]]
                if xs and ys:
                    x, y = rng.choice(xs), rng.choice(ys)
                    drawn[m][drawn[m].index(x)], drawn[n][drawn[n].index(y)] = y, x
                    done = True
                    break
            if not done:
                raise Retry
    # the items
    spare, short = [], {}
    order = {"major": 0, "heart": 0, "triforce": 1, "map": 2, "compass": 3, "minor": 4}
    items = {}
    for n in lvls:
        sets[n] = own[n] + drawn[n]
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
    assert not spare, "dshuffle: items left over"
    return sets, items


# ---- the seed's plan ------------------------------------------------------------------------------------------------
REGIONS = ((0x8700, 0x600), (0x9300 + 0xFC, 0xFC * 9))     # bank 6: grids 1-2's blocks, levels 1-9's information


SPREAD = {1: 1, 2: 1, 3: 1, 4: 3, 5: 3, 6: 3, 7: 2, 8: 2, 9: 2}   # (owner 2026-12-19) the first quest's levels: 4-6 grid 3
HIDDEN = (5, 0x15)                      # (Level 5's room off the map, behind the bomb wall north of $25)
_vanilla = {}


def spread_1q(world, src: bytes) -> None:
    """(owner 2026-12-19) The first quest's Levels 4-6 into grid 3 (a new block, the same squares; the old squares
    in grid 1 emptied): room in the grids for the extras, and Level 5's room off the map back as the game has it
    (grid 1's $15 stays Level 2's item cellar - z1rpg.tweaks), its bomb wall north of $25 again."""
    import copy
    from zora.model.levels import LevelBlock
    from zora.model.rooms import Room
    from zora.model.enums import Side, WallType as WT
    if "w" not in _vanilla:
        _vanilla["w"] = _z().parse(R.prepare(src))
    lv = {L.level_num: L for L in world.levels}
    b1 = lv[1].block
    g3, g4 = LevelBlock.blank(), LevelBlock.blank()
    keep = {c for n in (1, 2, 3) for c in list(lv[n].room_nums) + list(lv[n].staircase_nums)}
    moved = set()
    for n in (4, 5, 6):
        L = lv[n]
        for c in list(L.room_nums) + list(L.staircase_nums):
            g3[c] = L.block[c]
            moved.add(c)
        b1.levels.remove(L)
        L.block = g3
        g3.levels.append(L)
    for c in moved - keep:
        b1[c] = Room.blank(c)
    n, c = HIDDEN
    g3[c] = copy.deepcopy(_vanilla["w"].levels[n - 1].block.room(c))
    if c not in lv[n].room_nums:
        lv[n].room_nums = sorted(list(lv[n].room_nums) + [c])
    lv[n].block.room(c + 16).walls[Side.NORTH] = WT.BOMB_HOLE
    world.blocks = [b1, world.blocks[1], g3, g4]


MOVED = {}      # (the test branch: z1rpg.gambitize) the room shuffle's rooms: (level, old room) -> (level, new room)
PEOPLE = {}     # (and the people shuffle's old men, before it: their room -> the room they went to)


def plan(src: bytes, out: bytes, options: dict, rng, pieces) -> dict:
    """The seed's dungeons: {"bank6": [(cpu, bytes)], "where": {(level, old room): new room}}."""
    from . import rando
    o = dict(OPTIONS, **(options or {}))
    D = _z()
    game0 = rando.Game(src, out)
    doors = [s_ for s_ in game0.entrances if game0.dests[s_] == DOOR_REPAIR]
    left0 = set(rando.Logic(game0).check(dict(game0.items), _ldests(game0), pieces)[0])
    from zora.rom.layout import LEVEL_INFO_ADDRESS, LEVEL_INFO_SIZE, LEVEL_1_6_DATA_ADDRESS
    from zora.rom.serialize.levels import encode_level_block, _serialize_level_info
    for attempt in range(TRIES * (3 if o["dungeons"] == "mixed" else 1)):     # (mixed chaos: more tries)
        world = D.parse(rando.hybrid(src, out))
        MOVED.clear()
        PEOPLE.clear()
        where, ways, stairs, items, foreign = {}, {}, {}, None, {}
        layout = None
        starts = {}
        cellars, muggers = None, []
        q2, t2 = is_2q(o), type_2q(o)
        vanilla_type = o["dungeons"] in ("off", "within", "full")
        cross = vanilla_type and (q2 != t2 or bool(o.get("ichaos")) or o["dungeons"] in ("within", "full"))
        # (0.275, owner 2026-12-29: the room shuffles on the game's own shapes follow the shapes' rules - z1rpg.shapes
        #  with the vanilla shapes given; full: the rooms pooled; the dungeon logic flag: the other quest's
        # logic in these shapes; 1Q / 2Q chaos: the cellars rolled again - the shapes deal the stair rooms)
        from . import ichaos as _ic
        shapes_mod = __import__("z1rpg.shapes", fromlist=["x"])
        shapes_mod.COUNT_CONTENT = bool(o.get("ichaos"))
        shapes_mod.TCHAOS = bool(o.get("tchaos"))

        def north_ok():                         # (0.273, owner 2026-12-29: the stat old men - RPG on - may have a
            from . import mode as _m            #  door north: taken from, they are gone)
            if not _m.RPG:
                return set()
            return {x for x in ppl["stat"] if x} if ppl else set(people.stat_list("2Q" if q2 else "1Q"))
        shapes_mod.EXTRA_STAIRS.clear()
        ic_info = {}
        ppl = None
        from . import people

        def shuffle_people(muggers):            # (owner 2026-12-19: the content's people trade rooms first)
            nonlocal ppl
            if not (o["bombmen"] or o["goriya"]):
                return muggers
            ppl = people.apply(world, rng, "2Q" if q2 else "1Q", bool(o["bombmen"]), bool(o["goriya"]), muggers)
            PEOPLE.update({p_: s_ for p_, s_ in zip(people.stat_list("2Q" if q2 else "1Q"), ppl["stat"]) if s_})
            return ppl["muggers"]
        from . import mode
        if not q2 and mode.RPG:
            spread_1q(world, src)               # (owner 2026-12-19: Levels 4-6 in grid 3, Level 5's room off the map)
        if not q2:
            shuffle_people([])
        from . import shapes as _sh
        _sh.VARIETY = False
        _sh.FRESH.clear()
        _sh.MIX_SET.clear()
        if o.get("variety"):                    # (0.267, owner 2026-12-29: enemy variety, with the enemy shuffle - z1rpg.shapes)
            _variety_setup(_sh, src, world)
        if cross or (q2 and not vanilla_type):
            from . import secondq, shapes, roomext, trade
            geo = secondq.vanilla_geo(world, "2Q" if t2 else "1Q") if cross else None
            if q2:                              # (the second quest's rooms, people, items into the shapes)
                _lay, cellars, muggers = secondq.make(world, rng)
                muggers = shuffle_people(muggers)
                ex, fq, rms = secondq.tables(cellars)
                tables = (ex, {(lv, rm) for lv, rm, _n in fq})
            else:
                tables = (dict(roomext.EXTRA), {(lv, rm) for lv, rm, _n in trade.FLOOR_QUEST})
            if o.get("ichaos"):                 # (owner 2026-12-19: 1Q / 2Q chaos - the items' places rolled again)
                kept = set(tables[0]) | set(tables[1])
                if q2:
                    kept |= {(lv, rm) for lv, rms_ in rms.items() for rm in rms_}
                ic_info = _ic.apply(world, rng, options, kept)
            try:
                shapes.NORTH_OK = north_ok()
                layout, where_s, items, geo, starts = shapes.make(
                    world, rng, o["pushq"] and not q2, D, tables, len(doors) if o["extra"] and not cross else 0,
                    chaos=o["dungeons"] == "mixed", geo=geo, q2=q2, within=cross and o["dungeons"] != "full")
            except shapes.Retry:
                continue
            where = {k: v for k, v in where_s.items()}
            MOVED.update({k: (k[0], v) for k, v in where_s.items()})   # (people stay in their level)
            if o["dungeons"] == "full":         # (0.275: the full room shuffle's rooms from other levels)
                foreign = dict(shapes.LAST_FOREIGN)
            muggers = [(n, where.get((n, c), c), st, am) for n, c, st, am in muggers]
            if q2:                              # (the 2Q tables' rooms: cellars and floor items as dealt)
                keys = set(ex) | {(lv, rm) for lv, rms_ in rms.items() for rm in rms_}
                items = {**{k: k[1] for k in keys}, **items}
        elif q2:
            from . import secondq
            layout, cellars, muggers = secondq.make(world, rng)
            muggers = shuffle_people(muggers)
            ex, fq, rms = secondq.tables(cellars)
            keys = set(ex) | {(lv, rm) for lv, rms_ in rms.items() for rm in rms_}
            items = {k: k[1] for k in keys}
            if o["dungeons"] in ("within", "full"):         # (owner 2026-12-19: the 2Q room shuffle)
                from . import q2shuffle
                try:
                    where, moved, foreign = q2shuffle.shuffle(world, rng, o["dungeons"] == "full", D,
                                                              o["ganonzelda"] != "no", (ex, fq))
                except q2shuffle.Retry:
                    continue
                MOVED.update({k: (k[0], v) for k, v in where.items()})   # (the test branch: people keep their level)
                for k in keys:                  # (a floor item: with its room - within - or dealt - full)
                    if k in moved:
                        items[k] = moved[k]
                    elif o["dungeons"] == "within" and k in where:
                        items[k] = where[k]
                muggers = [(n, where.get((n, c), c), st, am) for n, c, st, am in muggers]
        elif o["dungeons"] in ("shapes", "mixed"):
            from . import shapes, roomext, trade
            if o.get("ichaos"):                 # (owner 2026-12-19: 1Q / 2Q chaos - the items' places rolled again)
                ic_info = _ic.apply(world, rng, options, set(roomext.EXTRA) |
                                    {(lv, rm) for lv, rm, _n in trade.FLOOR_QUEST})
            try:
                shapes.NORTH_OK = north_ok()
                layout, where_s, items, geo, starts = shapes.make(
                    world, rng, o["pushq"], D,
                    (dict(roomext.EXTRA), {(lv, rm) for lv, rm, _n in trade.FLOOR_QUEST}),
                    len(doors) if o["extra"] else 0, chaos=o["dungeons"] == "mixed")
            except shapes.Retry:
                continue
            where = {k: v for k, v in where_s.items()}
            MOVED.update({k: (k[0], v) for k, v in where_s.items()})   # (people stay in their level)
        elif o["dungeons"] == "full":
            try:
                sets, items = full_deal(world, rng, o["pushq"], D)
            except Retry:
                continue
        for level in (world.levels if layout is None and o["dungeons"] in ("within", "full") else []):
            n = level.level_num
            qty = {lv.level_num: lv.qty_table for lv in world.levels}
            w = shuffle_level(level, rng, o["pushq"], D, sets[n] if items is not None else None, qty)
            where.update({(n, card.old): c for card, c in w.items() if card.lv == n})
            MOVED.update({(card.lv, card.old): (n, c) for card, c in w.items()})
            foreign[n] = sum(card.lv != n for card in w)
            if items is not None:
                for card, c in w.items():
                    if card.token is not None and card.token[1][0] == n:
                        items[card.token[1]] = c
        if layout is None and not q2 and mode.RPG:     # (the first quest's own shapes: spread_1q's grids)
            layout = dict(SPREAD)
        # (owner 2026-12-15) the boss shuffle and Shuffle Ganon and Zelda, ZORA's, after the rooms
        tiers = _shuffle_bosses(world, rng) if o["bosses"] else {}
        if o.get("bossdeal") is not None:       # (gambit-test, owner 2026-12-29: the enemy shuffle's boss groups)
            redraw_bosses(world, o["bossdeal"], rng)
        if o["ganonzelda"] != "no":
            from . import ganonzelda
            try:
                ganonzelda.ganon_zelda(world, rng, o["ganonzelda"])
            except RuntimeError:
                continue
        if o["ganonzelda"] != "unlinked":       # (0.273, owner 2026-12-29: every door into Zelda's room the final
            zelda_doors(world)                  #  boss shutter - a last scan, every build)
        if not zelda_reached(world):            # (0.282: and she can still be reached)
            continue
        _bubbles(world, rng)
        roar(world)
        _light(world)
        for level in world.levels:
            ways[level.level_num] = level.entrance_room
            stairs[level.level_num] = [(s.room_type.name, s.return_dest, s.left_exit, s.right_exit)
                                       for s in level.staircase_rooms]
        bad = D.fix_spots(world)
        if items is None:                       # (within: each item went with its room)
            items = {k: v for k, v in where.items()}
        acc = _access(world, D, items)
        if q2 and t2 and o["dungeons"] == "off":  # (the second quest's own stairways: as the game has them - Level
            acc = [b for b in acc if b[0] != "stairs"]  # 9's $06 comes up in a walled-in room)
        if bad or acc:
            continue
        # (classic: the first quest's rules - ZORA's table is its; 2Q dungeons keep the game's own squares)
        if o.get("tchaos") and tchaos_fix(world, D, items):
            continue
        if o.get("classic") and not q2 and classic(world, D, items, rng, o["dungeons"] in ("shapes", "mixed")):
            continue
        if o.get("droptiles") and droptiles(world, D, items, rng, bool(q2 or o.get("tchaos")),
                                            {n: set(v.get("more", [])) for n, v in starts.items()}):
            continue
        _no_empty_drops(world)
        _empty_turnstiles(world)
        person_doors(world)
        cellar_squares(world)
        h = bytearray(rando.hybrid(src, out))
        code = getattr(world.dungeon_nothing_code, "value", world.dungeon_nothing_code)
        for slot, block in enumerate(world.blocks):
            enc = encode_level_block(block, code)
            at = LEVEL_1_6_DATA_ADDRESS + 0x300 * slot
            h[at:at + len(enc)] = enc
        for lv in world.levels:
            at = LEVEL_INFO_ADDRESS + lv.level_num * LEVEL_INFO_SIZE
            blk = bytearray(h[at:at + LEVEL_INFO_SIZE])
            _serialize_level_info(lv, blk)
            h[at:at + LEVEL_INFO_SIZE] = blk
        regions = REGIONS if layout is None else ((0x8700, 0xC00),) + REGIONS[1:]
        # (owner 2026-12-15) the extra ways in: each at a Door Repair cave's screen, now its level's
        more = [(n, r) for n in sorted(starts) for r in starts[n]["more"]]
        extras = [(s_, n, r) for s_, (n, r) in zip(rng.sample(doors, len(more)), more)]
        dest_bytes = [(rando.LEVEL_BLOCK_DEST + s_, bytes([(out[R.off(6, rando.LEVEL_BLOCK_DEST + s_)] & 3) | (n << 2)]))
                      for s_, n, r in extras]
        sets = {"A": 0x9FDB, "B": 0xA3DB, "C": 0xA7DB}      # (bank 3: the boss pattern blocks)
        boss_ptrs = [(BOSS_SETS + 2 * lv.level_num, sets[lv.boss_sprite_set.name].to_bytes(2, "little"))
                     for lv in world.levels] if o["bosses"] else []
        p = {"bank5": _variety_bytes(src) if o.get("variety") else [],
             "bank6": [(a, bytes(h[R.off(6, a):R.off(6, a) + n])) for a, n in regions] + dest_bytes,
             "bank3": boss_ptrs, "tiers": tiers, "bossdeal": o.get("bosscommon") if o.get("bossdeal") is not None else None,
             "extras": extras, "tri": {n: v["tri"] for n, v in starts.items()}, "where": where,
             "options": {k: v for k, v in o.items() if k not in ("bossdeal", "bosscommon")}, "ways": ways, "stairs": stairs, "layout": layout, "cellars": cellars, "muggers": muggers,
             "chaos": dict(shapes.LAST_CHAOS) if o["dungeons"] == "mixed" else None, "people": ppl,
             "hidden": not q2 and mode.RPG,                  # (spread_1q: Level 5's room off the map, his own stat old man)
             "goriya_tiles": people.tiles_for({L.level_num: L.enemy_sprite_set.name for L in world.levels},
                                              [(n, where.get((n, c), c)) for n, c in ppl["goriya"]], rng)
             if ppl and o["goriya"] else None,
             "goriya_sets": {L.level_num: L.enemy_sprite_set.name for L in world.levels},
             "used": _used(world, layout),
             "sizes": {lv.level_num: len(lv.room_nums) for lv in world.levels},
             "items": {k: v for k, v in (items or {}).items() if v is not None}, "foreign": foreign}
        if is_2q(o) and mode.RPG:               # (z1rpg.secondq: the shops' new wares, the hibiscus' shop screens)
            p["wares"] = [(rando.WARES + 3 * (dd - 0x10) + slot, code) for dd, slot, code in secondq.WARES]
            p["screen_quest"] = [(s_, n) for (dd, slot), n in secondq.SHOP_QUEST.items() for s_ in range(128)
                                 if out[R.off(6, rando.LEVEL_BLOCK_DEST + s_)] >> 2 == dd]
        # beatable with the seed's own items (z1rpg.rando's logic)
        trial = bytearray(out)
        install(trial, p)
        if layout is not None:
            from . import levels as LV
            for n, g in layout.items():
                LV.set_grid(trial, n, g)
        saved = setup(p)
        try:
            game = rando.Game(src, bytes(trial))
            logic = rando.Logic(game)
            # (owner 2026-12-20) the major item shuffle on and the overworld not the game's own (the overworld quest's
            # or its shuffle's dungeons put a level behind what it holds): what the places leave out with every item
            # - z1rpg.rando's plan then deals the items and checks the seed
            every = bool(o.get("majors_on") and o.get("ow_changed"))
            left, win = logic.check(dict(game.items), _ldests(game), pieces, everything=every)
        finally:
            restore(saved)
        # (0.106, owner 2026-12-15) the trades in the logic as everywhere: a trade counts once its wanted quest item
        # can be had (z1rpg.rando's check); a deal fails only on a spot it leaves out of reach, or Zelda not reached
        # - something needed behind itself or a chain of such (the old second check, the trades left out, threw out
        # deals that only a trade made whole)
        if not (set(left) - left0) and logic.zelda:
            return p
        # (owner 2026-12-16) a needed item out of reach (behind itself, or a chain of such): swap it with the shops'
        # pool items - shop D's, C's, B's, A's - then the Armos', and check again
        if _swap_fix(src, out, p, layout, set(left) - left0, left0, pieces):
            return p
    raise RuntimeError("dshuffle: no deal passed the logic check")


def _used(world, layout) -> dict:
    """{grid: the squares its levels' rooms and cellars take}."""
    from . import levels as LV
    out = {g: set() for g in (1, 2, 3, 4)}
    for lv in world.levels:
        g = (layout or LV.FIRST_QUEST)[lv.level_num]
        out[g] |= set(lv.room_nums) | {s.room_num for s in lv.staircase_rooms}
    return {g: sorted(v) for g, v in out.items()}


# (owner 2026-12-16) where a stuck level item may go, in order: the shops' pool items (shop D's two, C's, B's, A's),
# then the Armos' item
SWAP_ORDER = (("shop", 0x20, 1), ("shop", 0x20, 2), ("shop", 0x1F, 0), ("shop", 0x1E, 2), ("shop", 0x1D, 2), ("armos",))


def _trial(out, p, layout):
    trial = bytearray(out)
    install(trial, p)
    if layout is not None:
        from . import levels as LV
        for n, g in layout.items():
            LV.set_grid(trial, n, g)
    return trial


def _swap_fix(src, out, p, layout, stuck, left0, pieces) -> bool:
    """A deal the logic check failed: a level room's or cellar's item it left out of reach (its own code in the
    room's table 4, not z1rpg.roomext's) swapped with the first spot of SWAP_ORDER (a ware or the Armos' item under
    $20) that makes the deal pass. On success p carries the swap (install's "wares" / "armos")."""
    from . import rando, roomext
    saved = setup(p)
    try:
        trial = _trial(out, p, layout)
        movable = sorted(sp for sp in stuck if sp[0] in ("room", "cellar") and (sp[1], sp[2]) not in roomext.EXTRA
                         and (trial[rando.t4(sp[1], sp[2])] & 0x1F) in rando.MAJOR)
        armos = rando.armos_hook(src)
        for sp in movable:
            at = rando.t4(sp[1], sp[2])
            code = trial[at] & 0x1F
            for tgt in SWAP_ORDER:
                if tgt[0] == "shop":
                    wa = rando.WARES + 3 * (tgt[1] - 0x10) + tgt[2]
                    other = trial[R.off(6, wa)] & 0x3F
                else:
                    other = trial[R.off(4, armos)]
                if other >= 0x20 or other == code:
                    continue
                t2 = bytearray(trial)
                t2[at] = (t2[at] & 0xE0) | other
                if tgt[0] == "shop":
                    t2[R.off(6, wa)] = (t2[R.off(6, wa)] & 0xC0) | code
                else:
                    t2[R.off(4, armos)] = code
                lg = rando.Logic(rando.Game(src, bytes(t2)))
                left, _win = lg.check(dict(lg.g.items), _ldests(lg.g), pieces)
                if not (set(left) - left0) and lg.zelda:
                    p["bank6"].append((at - R.off(6, 0x8000) + 0x8000, bytes([t2[at]])))   # (the room's own byte)
                    if tgt[0] == "shop":
                        p.setdefault("wares", []).append((wa, code))
                    else:
                        p["armos"] = (armos, code)
                    p.setdefault("swaps", []).append((sp, code, tgt, other))
                    return True
        return False
    finally:
        restore(saved)


def _shuffle_bosses(world, rng) -> dict:
    """(owner 2026-12-15) ZORA's Shuffle Bosses (B34, PS-BOSS-01 to -04): levels 1-8 in order each draw a boss tier -
    its boss pictures (with w = 4, 4, 8, 8, 9, 9, 27, 27: tiers 0 and 1 each w/(2w+1), Patra's 1/(2w+1)); every room
    of the level whose boss is of the level's tier till now gets a boss of the new one at random (count bits 0),
    drawn again while its layout bars it. Level 9 stays. Returns {level: tier}."""
    from zora.generate.steps.shuffle_bosses import BOSS_TIERS, BOSS_TIER_WEIGHT
    from zora.generate.shapes.bosses import boss_barred
    from zora.model.enums import BossSpriteSet, Enemy
    from zora.model.rooms import EnemyInfo
    from dataclasses import replace
    sets = [BossSpriteSet.A, BossSpriteSet.B, BossSpriteSet.C]
    out = {}
    for lv in sorted(world.levels, key=lambda x: x.level_num):
        n = lv.level_num
        if n not in BOSS_TIER_WEIGHT:
            continue
        w = BOSS_TIER_WEIGHT[n]
        was = sets.index(lv.boss_sprite_set)
        tier = rng.randrange(2 * w + 1) // w
        out[n] = tier
        lv.boss_sprite_set = sets[tier]
        rooms = {r.room_num: r for r in lv.rooms}
        for c in lv.room_nums:
            r = rooms[c]
            if int(r.enemy_info.enemy) not in BOSS_TIERS[was]:
                continue
            ok = [b for b in BOSS_TIERS[tier] if not boss_barred(int(r.room_type), r.movable_block, b)]
            boss = rng.choice(ok)
            r.enemy_info = EnemyInfo(Enemy(boss), 0)
    return out


def redraw_bosses(world, deal, rng) -> int:
    """(gambit-test, owner 2026-12-29) ZORA's PS-BGRP-03 on the dungeon plan's rooms: every boss room of the levels
    (count bits 0) draws again from the bosses the seed's deal (z1rpg.enemymix.boss_deal) put in its old boss's set,
    and the special in the common set - drawn again while the layout bars it (ZORA's bars, and _barred's).
    Before the logic's check, so a Gohma (the bow) or a Digdogger (the recorder) where it lands is read."""
    import zora.generate.steps.randomize_boss_groups as RBG
    from zora.model.rooms import EnemyInfo
    n = 0
    for lv in world.levels:
        rooms = {r.room_num: r for r in lv.rooms}
        for c in lv.room_nums:
            r = rooms[c]
            g = RBG.OLD_BOSS_GROUPS.get(r.enemy_info.enemy.value)
            if g is None:
                continue
            choices = deal.widened(g)
            was = r.enemy_info
            for _ in range(200):
                pick = choices[rng.randrange(len(choices))]
                if RBG.is_boss_pick_barred(pick, int(r.room_type), r.movable_block):
                    continue
                r.enemy_info = EnemyInfo(pick)
                if not _barred(r):
                    break
            else:
                r.enemy_info = was
            n += 1
    return n


def roar(world) -> None:
    """(owner 2026-12-15, as the Gambitomizer's gambit.roar) Ganon's roar: Level 9's boss room is Ganon's, and the
    rooms next to it roar while he lives (the game's boss sound, the rooms' item bytes bits 6-5); no other room roars.
    The status bar shows ROAR in the XP number's place in a roaring room (z1rpg.stats' ROARQ)."""
    from zora.model.enums import Enemy
    from gambit import roar as GR
    lv = world.levels[8]
    g = next((r.room_num for r in lv.rooms if r.room_num in lv.room_nums and r.enemy == Enemy.THE_BEAST), None)
    if g is not None:
        lv.boss_room = g
    GR.set_levels(world)


def vanilla_roar(out: bytearray, src: bytes) -> None:
    """The dungeons as the game has them (no dungeon plan): only the rooms' sound bits Ganon's roar changes."""
    from zora.rom.serialize.levels import encode_level_block
    from zora.rom.layout import LEVEL_1_6_DATA_ADDRESS
    from . import rando
    D = _z()
    world = D.parse(rando.hybrid(src, out))
    code = getattr(world.dungeon_nothing_code, "value", world.dungeon_nothing_code)
    before = [encode_level_block(b, code) for b in world.blocks]
    roar(world)
    for slot, (x, y) in enumerate(zip(before, [encode_level_block(b, code) for b in world.blocks])):
        at = LEVEL_1_6_DATA_ADDRESS + 0x300 * slot
        for i, (p, q) in enumerate(zip(x, y)):
            if p != q:
                assert (p ^ q) & ~0x60 == 0 and out[at + i] == p, (slot, i)
                out[at + i] = q


def _light(world) -> None:
    """(owner 2026-12-15) No dark rooms but Ganon's: his stays dark (the fight starts as the game's does, in the
    dark till the Triforce of Power is held up)."""
    from zora.model.enums import Enemy
    for lv in world.levels:
        rooms = {r.room_num: r for r in lv.rooms}
        for c in lv.room_nums:
            r = rooms.get(c)
            if r is not None:
                r.is_dark = r.enemy_info.enemy == Enemy.THE_BEAST


def _bubbles(world, rng) -> None:
    """(owner 2026-12-19) A room may hold all red bubbles (they take the sword away) or all blue ones (they give it
    back), but a mix of monsters with red bubbles always has a blue one too, as the game's mixes do ($7D-$7F: three
    red, one blue). The rooms carry the game's mixes as they are, so this only checks it."""
    from zora.model.enums import Enemy
    groups = getattr(getattr(world, "enemies", None), "mixed_groups", {}) or {}
    for code, members in groups.items():
        assert Enemy.RED_BUBBLE not in members or Enemy.BLUE_BUBBLE in members, f"dshuffle: mix ${code:02X}"


# (the test branch, owner 2026-12-26) Random drop tiles: each level's item cellar square (the centre, $89) kept, its
# three others rolled; a room item on one of the four its room allows, at random - never a tile in front of a door,
# water, a block, a statue or a stair, the top right corner of a layout that can be a push-block stair (where those
# stairs show), or a push block's square and the four it slides into; a tile Link walks to from a door he can come in
# by (chutes: the side a door opens on). Zelda's room, the single block, circle wall and turnstile rooms, the ways in
# and the people's rooms hold none; an item in the triforce room (its layout) always on the centre. A room
# none of the four suits: its item moves to the nearest room that has one (bombs and rupees with none: left out).
DROP_CENTRE = 0x89
DROP_DOOR_FRONT = {(5, 0), (6, 0), (5, 6), (6, 6), (0, 3), (11, 3)}      # (column, row)
DROP_NEVER = ("ZELDA_ROOM", "SINGLE_BLOCK_ROOM", "CIRCLE_WALL", "TURNSTILE_ROOM")
TRIFORCE_CENTRE = []                            # (the tests: levels whose triforce room took none of the four)
DROP_CORNER = (11, 0)                           # ($D6: a push block's stairs)


def drop_ok(r, spot) -> bool:
    """The tile $XY can hold room r's item (Link's way to it apart)."""
    from zora.generate.drop_squares import push_block_square
    push, _stairs = _consts()
    if r.room_type.name in DROP_NEVER:
        return False
    q = _sq(spot)
    land, _water = _squares(r.layout_code)
    if q not in land or q in DROP_DOOR_FRONT:
        return False
    if q == DROP_CORNER and (r.room_type in push or r.room_action.name == "BLOCK_STAIRS"):
        return False
    if r.layout_code & 0x40:                    # (a push block: its square and where it slides)
        b = _sq(push_block_square(r.layout_code & 0x3F))
        if abs(q[0] - b[0]) + abs(q[1] - b[1]) <= 1:
            return False
    return True


def droptiles(world, D, items: dict, rng, push_items: bool, more: dict = None) -> list:
    """Random drop tiles (see DROP_CENTRE). push_items: 2Q / Total chaos logic - a push-block stair room may hold an
    item. Returns what found no place (none: a room that can't hold one gives way)."""
    from dataclasses import replace
    from zora.model.enums import Item, ItemPosition, RoomAction as A, Side, WallType as WT
    from gambit.items import BARRED_TYPES
    SMALL = (Item.BOMBS, Item.FIVE_RUPEES)
    every = [(x + 2) << 4 | (y + 6) for y in range(7) for x in range(12)
             if (x, y) not in DROP_DOOR_FRONT and (x + 2) << 4 | (y + 6) != DROP_CENTRE]
    bad = []
    for level in world.levels:
        n = level.level_num
        t = list(level.item_position_table)
        k0 = t.index(DROP_CENTRE) if DROP_CENTRE in t else 0
        others = rng.sample(every, 3)
        table = [DROP_CENTRE if i == k0 else others.pop() for i in range(4)]
        level.item_position_table = table
        rooms = {r.room_num: r for r in level.rooms}
        own = {c: rooms[c] for c in level.room_nums if c in rooms}
        arr = D.arrivals(own, D._dlinks(level, own), level.entrance_room)
        ups = _ups(level)

        ways = {level.entrance_room} | set((more or {}).get(n, ())) | set(EXTRA_STARTS.get(n, ()))

        def slots(r, c):
            if r.room_action == A.BLOCK_STAIRS and not push_items or c in ways or r.is_person \
                    or r.enemy_info.enemy.name in ("THE_BEAST", "THE_KIDNAPPED") or r.room_action == A.LAST_BOSS:
                return []                               # (0.260: a room by Zelda's door hides its item - none)
            if r.room_type.name == "TRIFORCE_ROOM":     # (owner 2026-12-26: the centre - the cellars' and the
                return [k0]                             #  game's triforces' square)
            return [k for k in range(4) if drop_ok(r, table[k])
                    and _reach_kind(r, arr.get(c, set()), ups.get(c, set()), table[k], D) == "foot"]
        homeless = []
        for c, r in sorted(own.items()):
            if r.item_info.item == Item.NOTHING:
                continue
            if r.room_type.name == "GANON_ROOM" or r.enemy_info.enemy.name in ("THE_BEAST", "THE_KIDNAPPED") \
                    or r.item_info.item == Item.TRIFORCE_OF_POWER:
                continue                        # (owner 2026-12-27 bug: Ganon's room - any layout - keeps his own)
            if r.item_info.item == Item.TRIFORCE:       # (its room stays: one of the four it allows, else the centre)
                ks = slots(r, c)
                r.item_position = ItemPosition(rng.choice(ks) if ks else k0)
                if not ks:
                    TRIFORCE_CENTRE.append(n)
                continue
            ks = slots(r, c)
            if ks:
                r.item_position = ItemPosition(rng.choice(ks))
            else:
                homeless.append(c)
        rank = lambda c: (own[c].item_info.item in SMALL, own[c].item_info.item != Item.KEY, c)
        for c in sorted(homeless, key=rank):
            r = own[c]
            dist = lambda d: abs((d & 15) - (c & 15)) + abs((d >> 4) - (c >> 4))
            tracked = lambda d: any(key[0] == n and v == d for key, v in items.items())
            order = sorted(own, key=lambda d: (own[d].item_info.item != Item.NOTHING, dist(d), d))
            for d in order:
                t_ = own[d]
                free = t_.item_info.item == Item.NOTHING or (
                    t_.item_info.item in SMALL and r.item_info.item not in SMALL and not tracked(d))
                if d == c or not free or t_.is_person or t_.room_type in BARRED_TYPES \
                        or t_.room_action == A.MONEY_OR_LIFE or d not in arr:
                    continue
                kt = slots(t_, d)
                if not kt:
                    continue
                t_.item_info = replace(t_.item_info, item=r.item_info.item)
                t_.item_position = ItemPosition(rng.choice(kt))
                r.item_info = replace(r.item_info, item=Item.NOTHING)
                if r.room_action == A.ALL_DEAD_ITEM:
                    shut = WT.SHUTTER_DOOR in [r.walls[sd] for sd in Side]
                    r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD if shut else A.NONE)
                    if t_.room_action in (A.NONE, A.ALL_DEAD) and t_.enemy_info.enemy.value:
                        t_.secret_info = replace(t_.secret_info, trigger=A.ALL_DEAD_ITEM)
                for key, v in list(items.items()):
                    if key[0] == n and v == c:
                        items[key] = d
                level.triforce_room_ptr = None
                break
            else:
                if r.item_info.item in SMALL and not tracked(c):
                    r.item_info = replace(r.item_info, item=Item.NOTHING)
                    if r.room_action == A.ALL_DEAD_ITEM:
                        r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD)
                else:
                    bad.append(("droptiles", n, c))
    return bad
def person_doors(world) -> None:
    """(owner 2026-12-27 bug: Level 9's guardian behind a shutter) A person's room (a mugger's apart: paying opens his)
    has no shutter of its own: nothing
    there opens it (the walls' kill-room shutters, a person moved in later - bomb upgrade men, the hungry Goriya). Its
    shutters are open doors - Level 9's guardian (the person north of the way in) keeps its others (2Q: they open when
    he is gone), the one from the way in open."""
    from zora.model.enums import Side, WallType as WT
    from zora.model.room_grid import neighbor
    for level in world.levels:
        rooms = {r.room_num: r for r in level.rooms}
        for c in level.room_nums:
            r = rooms.get(c)
            if r is None or not r.enemy_info.is_person or r.room_action.name == "MONEY_OR_LIFE":
                continue                        # (owner 2026-12-27: a mugger's shutters stay - they open once paid)
            guard = level.level_num == 9 and neighbor(level.entrance_room, Side.NORTH) == c
            for sd in Side:
                if r.walls[sd] == WT.SHUTTER_DOOR and (not guard or sd == Side.SOUTH):
                    r.walls[sd] = WT.OPEN_DOOR


def cellar_squares(world) -> None:
    """(owner 2026-12-27 bug: a map and compass in a cellar off its spot) An item cellar's item square is an index into
    its level's four ($T5 bits 4-5); a cellar copied from another level (1Q / 2Q / Total chaos, random shapes) kept
    that level's index. Every item cellar: the index of its level's centre square ($89, the cellars' spot)."""
    for level in world.levels:
        t = list(level.item_position_table)
        if 0x89 not in t:
            continue
        k = t.index(0x89)
        for s in level.staircase_rooms:
            if s.return_dest is not None:
                s.t5_raw = (s.t5_raw & ~0x30) | k << 4


def classic(world, D, items: dict, rng, shaped: bool) -> list:
    """(owner 2026-12-20) Classic dungeon logic (RPG off, "same as dungeons"; 1Q dungeons, random shapes and mixed chaos -
    2Q dungeons keep the game's own squares): ZORA's room items. A room item stands
    only on one of its level's four item squares that ZORA's table allows for the room's layout (zora's T5_BASE rows,
    zora.generate.shapes.t5_positions.item_slots_for - some layouts take none in some levels), and Link must reach it;
    one with no such square goes to the nearest empty room that has one (bombs and rupees with none: left out, as ZORA's
    shapes do). Random shapes and mixed chaos (ZORA's shapes)
    also: no item in a push-block stair room, each item's square drawn from the allowed ones, and an item room whose
    monsters' trigger is plain drops its item two times in three (ZORA's SH-ROOM-13). Returns what found no place."""
    from dataclasses import replace
    from zora.generate.shapes.t5_positions import item_slots_for
    from zora.model.enums import Item, ItemPosition, RoomAction as A, Side, WallType as WT
    from gambit.items import BARRED_TYPES
    SMALL = (Item.BOMBS, Item.FIVE_RUPEES)
    bad = []
    for level in world.levels:
        n = level.level_num
        rooms = {r.room_num: r for r in level.rooms}
        own = {c: rooms[c] for c in level.room_nums if c in rooms}
        arr = D.arrivals(own, D._dlinks(level, own), level.entrance_room)
        ups = _ups(level)
        table = list(level.item_position_table)

        def slots(r, c):
            if shaped and r.room_action == A.BLOCK_STAIRS:
                return []
            return [k for k in item_slots_for(r.layout_code, table, False)
                    if _reach_kind(r, arr.get(c, set()), ups.get(c, set()), table[k], D) is not None]
        homeless = []
        for c, r in sorted(own.items()):
            if r.item_info.item in (Item.NOTHING, Item.TRIFORCE):
                continue
            ks = slots(r, c)
            if ks:
                if shaped:
                    r.item_position = ItemPosition(rng.choice(ks))
                elif int(r.item_position) not in ks:
                    r.item_position = ItemPosition(ks[0])
            else:
                homeless.append(c)
        # (the ones no square holds: the dungeon items first, then keys - their doors need them - then bombs and
        # rupees, which ZORA's shapes leave out when no room seats them, SH-ROOM-12 rule 2)
        rank = lambda c: (own[c].item_info.item in SMALL, own[c].item_info.item != Item.KEY, c)
        for c in sorted(homeless, key=rank):
            r = own[c]
            if shaped and _redraw(r, c, arr, ups, table, rng, D):      # (ZORA's SH-ROOM-12 rule 2: the room redrawn)
                continue
            dist = lambda d: abs((d & 15) - (c & 15)) + abs((d >> 4) - (c >> 4))
            tracked = lambda d: any(key[0] == n and v == d for key, v in items.items())
            # (an empty room, nearest first; else - not for bombs or rupees - one holding bombs or rupees, which
            #  give way: ZORA's shapes draw a room's one item)
            order = sorted(own, key=lambda d: (own[d].item_info.item != Item.NOTHING, dist(d), d))
            for d in order:
                t = own[d]
                free = t.item_info.item == Item.NOTHING or (
                    t.item_info.item in SMALL and r.item_info.item not in SMALL and not tracked(d))
                if d == c or not free or t.is_person or t.room_type in BARRED_TYPES \
                        or t.room_action == A.MONEY_OR_LIFE or d not in arr:
                    continue
                kt = slots(t, d)
                if not kt:
                    continue
                t.item_info = replace(t.item_info, item=r.item_info.item)
                t.item_position = ItemPosition(rng.choice(kt) if shaped else kt[0])
                r.item_info = replace(r.item_info, item=Item.NOTHING)
                if r.room_action == A.ALL_DEAD_ITEM:
                    shut = WT.SHUTTER_DOOR in [r.walls[sd] for sd in Side]
                    r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD if shut else A.NONE)
                    if t.room_action in (A.NONE, A.ALL_DEAD) and t.enemy_info.enemy.value:
                        t.secret_info = replace(t.secret_info, trigger=A.ALL_DEAD_ITEM)
                for key, v in list(items.items()):
                    if key[0] == n and v == c:
                        items[key] = d
                level.triforce_room_ptr = None
                break
            else:
                if r.item_info.item in SMALL and not tracked(c):
                    r.item_info = replace(r.item_info, item=Item.NOTHING)
                    if r.room_action == A.ALL_DEAD_ITEM:
                        r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD)
                else:
                    bad.append(("classic", n, c))
        if not shaped:
            continue
        for c, r in sorted(own.items()):        # (ZORA's drops: two in three)
            if r.item_info.item in (Item.NOTHING, Item.TRIFORCE) or r.is_person \
                    or r.room_action not in (A.NONE, A.ALL_DEAD, A.ALL_DEAD_ITEM) or not r.enemy_info.enemy.value:
                continue
            r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD_ITEM if rng.random() < 2 / 3 else A.ALL_DEAD)
    return bad


REDRAW_BARRED = (0x1A, 0x1B, 0x1C, 0x21, 0x26, 0x27, 0x28, 0x29)   # (ZORA's reserved layouts, SH-ROOM-08, and the
                                                                    #  old man's)


def _redraw(r, c, arr, ups, table, rng, D) -> bool:
    """(owner 2026-12-20, classic) ZORA's shapes erase a room whose layout seats no item and draw it again: a plain room
    (no push block, stairs or trigger of its own, no stairway up into it) takes a random plain layout of ZORA's table
    that seats one of its level's four squares on foot, keeps every door's floor joined and suits its monsters.
    True when it did (the item on a drawn square)."""
    from dataclasses import replace
    from zora.generate.shapes.t5_positions import T5_BASE, item_slots_for
    from zora.model.enums import Enemy, ItemPosition, RoomAction as A, RoomType
    if r.layout_code >= 0x40 or int(r.room_type) in REDRAW_BARRED or r.is_person or c in ups \
            or r.enemy_info.enemy in (Enemy.HUNGRY_GORIYA, Enemy.THE_BEAST) \
            or r.room_action not in (A.NONE, A.ALL_DEAD, A.ALL_DEAD_ITEM) or D.has_stairs(r):
        return False
    came = arr.get(c, set())
    old = r.layout_info
    pool = [lay for lay in T5_BASE if lay < 0x40 and lay not in REDRAW_BARRED]
    rng.shuffle(pool)
    for lay in pool:
        land, water = _squares(lay)
        doors = [set(D.DOOR_SQUARES[sd]) for sd in D.DOOR_SQUARES]
        reach = _spread(doors[0], land, water, False)
        if not all(q & land and q <= reach for q in doors):
            continue
        r.layout_info = replace(old, room_type=RoomType(lay))
        ks = [k for k in item_slots_for(lay, table, False)
              if _reach_kind(r, came, set(), table[k], D) == "foot"]
        if ks and not _barred(r):
            r.item_position = ItemPosition(rng.choice(ks))
            return True
        r.layout_info = old
    return False


def tchaos_fix(world, D, items: dict) -> list:
    """(owner 2026-12-20) Total chaos: a dungeon item (a major item, heart container, map or compass) never in the way
    in, an old man's or the hungry Goriya's room, Zelda's, a turnstile, circle block or single block room - it goes to
    the nearest empty room that holds it on a square Link reaches (z1rpg.dshuffle._access has seen to the squares).
    Returns what found no place."""
    from dataclasses import replace
    from zora.model.enums import Enemy, Item, ItemPosition, RoomAction as A, RoomType as T, Side, WallType as WT
    from gambit.items import BARRED_TYPES
    from .rando import MAJOR, HEART, MAP, COMPASS
    NO = (T.ZELDA_ROOM, T.TURNSTILE_ROOM, T.CIRCLE_WALL, T.SINGLE_BLOCK_ROOM)
    bad = []
    for level in world.levels:
        n = level.level_num
        rooms = {r.room_num: r for r in level.rooms}
        own = {c: rooms[c] for c in level.room_nums if c in rooms}
        arr = D.arrivals(own, D._dlinks(level, own), level.entrance_room)
        ups = _ups(level)
        table = level.item_position_table
        barred = lambda c, r: (c == level.entrance_room or r.is_person or r.enemy_info.enemy == Enemy.HUNGRY_GORIYA
                               or r.room_type in NO)
        for c, r in sorted(own.items()):
            code = int(r.item_info.item)
            if not (code in MAJOR or code in (HEART, MAP, COMPASS)) or not barred(c, r):
                continue
            dist = lambda d: abs((d & 15) - (c & 15)) + abs((d >> 4) - (c >> 4))
            for d in sorted(own, key=lambda d: (dist(d), d)):
                t = own[d]
                if d == c or t.item_info.item != Item.NOTHING or barred(d, t) or t.room_type in BARRED_TYPES \
                        or t.room_action in (A.MONEY_OR_LIFE, A.BLOCK_STAIRS) or d not in arr:
                    continue
                ks = [k for k in range(4) if _reach_kind(t, arr.get(d, set()), ups.get(d, set()), table[k], D)]
                if not ks:
                    continue
                t.item_info = replace(t.item_info, item=r.item_info.item)
                t.item_position = ItemPosition(ks[0])
                r.item_info = replace(r.item_info, item=Item.NOTHING)
                if r.room_action == A.ALL_DEAD_ITEM:
                    shut = WT.SHUTTER_DOOR in [r.walls[sd] for sd in Side]
                    r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD if shut else A.NONE)
                    if t.room_action in (A.NONE, A.ALL_DEAD) and t.enemy_info.enemy.value:
                        t.secret_info = replace(t.secret_info, trigger=A.ALL_DEAD_ITEM)
                for key, v in list(items.items()):
                    if key[0] == n and v == c:
                        items[key] = d
                level.triforce_room_ptr = None
                break
            else:
                bad.append(("tchaos", n, c))
    return bad


def zelda_doors(world) -> None:
    """(0.273, owner 2026-12-29) The last scan: every door into Zelda's room is the final boss shutter - her side open,
    the room before it a shutter, its trigger LAST_BOSS (open once the Triforce of Power is taken: z1rpg.ganonzelda's
    gate); Ganon's own room as it is (his shutters, his trigger). A room that can't be the gate - a person's, stairs,
    a push block's, an item's - is walled from her instead (the walks after it check she is still reached)."""
    from dataclasses import replace
    from zora.model.enums import RoomAction as A, Enemy, Item, Side, WallType as WT
    from zora.model.room_grid import neighbor
    D = _z()
    for level in world.levels:
        rooms = {r.room_num: r for r in level.rooms if r.room_num in level.room_nums}
        z = next((c for c, r in rooms.items() if r.enemy == Enemy.THE_KIDNAPPED), None)
        if z is None:
            continue
        for sd in Side:
            m = neighbor(z, sd)
            if m not in rooms or (rooms[z].walls[sd] == WT.SOLID_WALL and rooms[m].walls[sd.opposite] == WT.SOLID_WALL):
                continue
            rm, back = rooms[m], sd.opposite
            if rm.enemy == Enemy.THE_BEAST:
                rooms[z].walls[sd], rm.walls[back] = WT.OPEN_DOOR, WT.SHUTTER_DOOR
                continue
            # (0.282, owner 2026-12-31 bug: Zelda walled in on every side after Ganon - her only gate had an item and
            # was walled here; a gate's item moves to another room anyway: _access's gated)
            if rm.is_person or D.has_stairs(rm) or rm.room_action in (A.BLOCK_STAIRS, A.BLOCK_DOOR, A.MONEY_OR_LIFE):
                rooms[z].walls[sd] = rm.walls[back] = WT.SOLID_WALL
                continue
            rooms[z].walls[sd], rm.walls[back] = WT.OPEN_DOOR, WT.SHUTTER_DOOR
            for o in Side:                      # (its trigger opens its shutters only once Ganon is beaten: its
                if o != back and rm.walls[o] == WT.SHUTTER_DOOR:    # other shutters open doors)
                    rm.walls[o] = WT.OPEN_DOOR
            rm.secret_info = replace(rm.secret_info, trigger=A.LAST_BOSS)


def zelda_reached(world) -> bool:
    """(0.282, owner 2026-12-31 bug: Zelda walled in on every side) Level 9's Zelda reached from a way in, with
    everything open (no Zelda: true)."""
    from zora.model.enums import Enemy
    from . import ganonzelda as GZ
    lv = world.levels[8]
    rooms = {r.room_num: r for r in lv.rooms if r.room_num in lv.room_nums}
    z = next((c for c, r in rooms.items() if r.enemy == Enemy.THE_KIDNAPPED), None)
    if z is None:
        return True
    ents = [lv.entrance_room] + [w for w in getattr(lv, "extra_entrances", ()) if w in rooms]
    links = GZ._dlinks(lv, rooms)
    return any(z in GZ._reach(rooms, links, w) for w in ents)


def _empty_turnstiles(world) -> None:
    """(owner 2026-12-20) No monsters in a turnstile room, whatever put them there: the game hangs as they appear
    (seen: a 2Q chaos seed's Level 4, entered from the south). Its trigger then fires as Link comes in."""
    from dataclasses import replace
    from zora.model.enums import Enemy, RoomType
    for lv in world.levels:
        rooms = {r.room_num: r for r in lv.rooms}
        for c in lv.room_nums:
            r = rooms.get(c)
            if r is not None and r.room_type == RoomType.TURNSTILE_ROOM and r.enemy_info.enemy != Enemy.NOTHING:
                r.enemy_info = replace(r.enemy_info, enemy=Enemy.NOTHING, count_index=0)


def _no_empty_drops(world) -> None:
    """(owner 2026-12-15) A room set to drop its item when its monsters die but holding none would drop the
    dungeons' "no item" code, $03 - the magical sword: it opens its shutters as they die instead."""
    from dataclasses import replace
    from zora.model.enums import Item, RoomAction as A
    for lv in world.levels:
        rooms = {r.room_num: r for r in lv.rooms}
        for c in lv.room_nums:
            r = rooms.get(c)
            if r is not None and r.room_action == A.ALL_DEAD_ITEM and r.item_info.item == Item.NOTHING:
                r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD)


def spoiler(p: dict) -> list:
    """The dealt levels: each way in, its item stairs and transport pairs (rooms as column, row)."""
    at = lambda c: f"${c:02X} ({chr(ord('A') + (c >> 4))}{(c & 15) + 1})"
    full = p["options"]["dungeons"] == "full"
    if p.get("layout"):
        lines = ["Dungeon rooms (2Q dungeons):" if is_2q(p["options"]) else
                 "Dungeon rooms (random shapes" + (", 2Q push block rooms" if p["options"]["pushq"] else "") + "):"]
        for lv in sorted(p["ways"]):
            items = [at(r) for t, r, a, b in p["stairs"][lv] if t == "ITEM_STAIRCASE"]
            trans = [f"{at(a)} <-> {at(b)}" for t, r, a, b in p["stairs"][lv] if t == "TRANSPORT_STAIRCASE"]
            lines.append(f"  Level {label(lv)}: grid {p['layout'][lv]}, {p['sizes'][lv]} rooms; way in {at(p['ways'][lv])}; "
                         f"item stairs {', '.join(items) or '-'}" + (f"; transports {', '.join(trans)}" if trans else ""))
        if is_2q(p["options"]):                 # (z1rpg.secondq's muggers)
            from .statmen import NAMES
            muggers = p.get("muggers", ())
            lines.append("  Muggers: " + ("; ".join(
                f"Level {label(n)} room ${c:02X} (" + ", ".join(f"{NAMES[k]} -{v}" for k, v in zip(st, am)) + ")"
                for n, c, st, am in muggers) or "none"))
        return lines
    lines = [("Dungeon rooms (full shuffle" if full else "Dungeon rooms (within each level")
             + (", 2Q push block rooms" if p["options"]["pushq"] else "") + "):"]
    for lv in sorted(p["ways"]):
        items = [at(r) for t, r, a, b in p["stairs"][lv] if t == "ITEM_STAIRCASE"]
        trans = [f"{at(a)} <-> {at(b)}" for t, r, a, b in p["stairs"][lv] if t == "TRANSPORT_STAIRCASE"]
        lines.append(f"  Level {lv}: way in {at(p['ways'][lv])}; item stairs {', '.join(items) or '-'}"
                     + (f"; transports {', '.join(trans)}" if trans else "")
                     + (f"; {p['foreign'][lv]} rooms from other levels" if full else ""))
    return lines


MIXED_PTRS = 0x873F                     # (bank 5: the mixed lists' pointers, groups 1-30)


def _variety_setup(sh, src, world) -> None:
    """(enemy variety) z1rpg.shapes's switch, the game's mixed lists and the second quest levels' groups by set."""
    from zora.model.enums import Enemy
    sh.VARIETY = True
    sh.VANILLA_MIXES.clear()
    ptr = [src[R.off(5, MIXED_PTRS + 2 * i)] | src[R.off(5, MIXED_PTRS + 2 * i + 1)] << 8 for i in range(30)]
    order = sorted(range(30), key=lambda i: ptr[i])
    for a, b in zip(order, order[1:] + [None]):
        end = ptr[b] if b is not None else MIXED_PTRS
        sh.VANILLA_MIXES[0x62 + a] = bytes(src[R.off(5, ptr[a]):R.off(5, end)])
    sh.Q2_GROUPS.clear()
    for L in _z().parse(src).levels_2q:        # (the game's own second quest levels)
        for r in L.rooms:
            e = r.enemy_info.enemy
            if r.room_num in L.room_nums and e != Enemy.NOTHING and not e.is_boss and not r.is_person \
                    and int(e) < 0x62 and int(e) not in (0x2C, 0x2D):     # (no blue / red bubbles)
                sh.Q2_GROUPS.setdefault(L.enemy_sprite_set.name, [])
                if r.enemy_info not in sh.Q2_GROUPS[L.enemy_sprite_set.name]:
                    sh.Q2_GROUPS[L.enemy_sprite_set.name].append(r.enemy_info)


def _variety_bytes(src) -> list:
    """(enemy variety) The fresh mixed lists into their own places: [(cpu, bytes)]."""
    from . import shapes as sh
    out = []
    for code, body in sorted(sh.FRESH.items()):
        i = code - 0x62
        a = src[R.off(5, MIXED_PTRS + 2 * i)] | src[R.off(5, MIXED_PTRS + 2 * i + 1)] << 8
        assert len(body) == len(sh.VANILLA_MIXES[code])
        out.append((a, bytes(body)))
    return out


def install(rom: bytearray, p: dict) -> None:
    """The dealt levels' bytes (after z1rpg.tweaks, which reads the first quest's)."""
    for a, data in p.get("bank5", ()):         # (0.267: enemy variety's mixed lists)
        rom[R.off(5, a):R.off(5, a) + len(data)] = data
    for a, data in p["bank6"]:
        rom[R.off(6, a):R.off(6, a) + len(data)] = data
    for a, data in p.get("bank3", ()):
        rom[R.off(3, a):R.off(3, a) + len(data)] = data
    from .rando import price, QUEST_PRICE
    for a, code in p.get("wares", ()):                  # (owner 2026-12-16: _swap_fix's - at the item's base price,
        rom[R.off(6, a)] = (rom[R.off(6, a)] & 0xC0) | code     # z1rpg.rando's; z1rpg.economy's +-20% after)
        rom[R.off(6, a) + 0x3C] = QUEST_PRICE if code == 0x3E else price(code)
    if p.get("armos"):
        a, code = p["armos"]
        rom[R.off(4, a)] = code


def move(p: dict, lv: int, room: int) -> int:
    return p["where"].get((lv, room), room)


def move_item(p: dict, lv: int, room: int) -> int:
    """Where the item that was in the room is now (full: items are dealt apart from their rooms)."""
    if p.get("items"):
        return p["items"].get((lv, room), room)
    return move(p, lv, room)


def setup(p: dict) -> dict:
    """The room-keyed tables to the rooms' new cells. Returns what to restore."""
    from . import trade, roomext, counter
    from . import rando
    saved = {"FLOOR_QUEST": list(trade.FLOOR_QUEST), "EXTRA": dict(roomext.EXTRA), "ROOMS": dict(counter.ROOMS),
             "LAYOUT": dict(rando.LAYOUT), "STARTS": dict(rando.STARTS), "EXTRA_STARTS": dict(EXTRA_STARTS),
             "HINT": trade.HINT[:], "TRADES": trade.TRADES, "SCREEN_QUEST": list(trade.SCREEN_QUEST)}
    base = saved
    from . import mode
    if is_2q(p["options"]) and not mode.RPG:    # (RPG off: the second quest's own - only its level names)
        from . import secondq
        LABELS.update(secondq.LABELS)
        if secondq.GAMBIT:                      # (the test branch: gambitomize's old men and the hint men made muggers
            at = lambda q: MOVED.get(PEOPLE.get(q, q), PEOPLE.get(q, q))     # (the people and room shuffles)
            rando.PASS_PEOPLE[:] = [at(q) for q in secondq.GAMBIT_MEN] + [at(q) for q in secondq.GAMBIT_MUGGERS]
    elif is_2q(p["options"]):                   # (z1rpg.secondq: the second quest's tables, not the first's)
        from . import secondq
        ex, fq, rms = secondq.tables(p["cellars"])
        base = {"FLOOR_QUEST": fq, "EXTRA": ex, "ROOMS": rms}
        trade.TRADES = secondq.trades(trade.TRADES)
        rando.PASS_PEOPLE[:] = [(lv, move(p, lv, rm)) for lv, rm in secondq.SLOTS] + \
            [(n, c) for n, c, _, _ in p.get("muggers", ())]
        LABELS.update(secondq.LABELS)
        trade.SCREEN_QUEST[:] = list(trade.SCREEN_QUEST) + list(p.get("screen_quest", ()))
    elif mode.RPG and p.get("layout"):          # (0.273: random shapes - a 1Q stat old man may have a door north)
        from . import people as _pp
        stat = p["people"]["stat"] if p.get("people") else _pp.stat_list("1Q")
        rando.PASS_PEOPLE[:] = [(x[0], move(p, x[0], x[1])) for x in stat if x]
    if p.get("people"):                         # (owner 2026-12-19: a stat old man in a hungry Goriya's old room)
        rando.PASS_PEOPLE.extend((lv, move(p, lv, rm)) for lv, rm in p["people"]["pass"])
    rando.LAYOUT.update(p.get("layout") or {})
    for s_, n, r in p.get("extras", ()):
        rando.STARTS[s_] = r
        EXTRA_STARTS.setdefault(n, []).append(r)
    if p["options"].get("extra") and p.get("layout"):
        trade.HINT[:] = [hint(p)]
    trade.FLOOR_QUEST[:] = [(lv, move_item(p, lv, rm), n) for lv, rm, n in base["FLOOR_QUEST"]]
    roomext.EXTRA.clear()
    roomext.EXTRA.update({(lv, move_item(p, lv, rm)): c for (lv, rm), c in base["EXTRA"].items()})
    counter.ROOMS.clear()
    counter.ROOMS.update({lv: tuple(move_item(p, lv, rm) for rm in rms) for lv, rms in base["ROOMS"].items()})
    return saved


def restore(saved: dict) -> None:
    from . import trade, roomext, counter, rando
    rando.LAYOUT.clear()
    rando.LAYOUT.update(saved.get("LAYOUT", {}))
    rando.STARTS.clear()
    rando.STARTS.update(saved.get("STARTS", {}))
    EXTRA_STARTS.clear()
    EXTRA_STARTS.update(saved.get("EXTRA_STARTS", {}))
    trade.HINT[:] = saved.get("HINT", [])
    rando.PASS_PEOPLE.clear()
    LABELS.clear()
    if "TRADES" in saved:
        trade.TRADES = saved["TRADES"]
        trade.SCREEN_QUEST[:] = saved["SCREEN_QUEST"]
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


def exit_hook(rom: bytearray, more: bool = False) -> None:
    """(the Gambitomizer's gambit.dungeons) South out of a level's way in leaves the level wherever on the map it
    is (the game leaves only south off the bottom row); and only the overworld's load takes the way back (a way in
    numbered as the overworld screen Link came from put him at the start screen)."""
    from . import space
    from .asm import Asm
    a = Asm(space.next_free(rom, "bank5"))
    a.b(0xA5, 0x10).br(0xF0, "van").b(0xE0, 0x01).br(0xD0, "van")             # a level, going south (X 1)
    a.b(0xA5, 0xEB).abs(0xCD, START_ROOM).br(0xF0, "out")                     # from the way in: leave
    if more:                                                                    # (or this visit's: entrances)
        a.abs(0xCD, WAY_IN).br(0xF0, "out")
    a.abs(0x4C, "van")
    a.label("out").abs(0x4C, 0xB547)
    a.label("van").b(0xA5, 0xEC).br(0x10, "ret").abs(0x4C, 0xB547)
    a.label("ret").abs(0x4C, 0xB559)
    assert space.alloc(rom, "bank5", a.bytes()) == a.org
    R.patch(rom, 5, EXIT_HOOK, EXIT_BYTES, bytes([0x4C, a.org & 0xFF, a.org >> 8, 0xEA]), "dshuffle: the level exit")
    R.patch(rom, 7, RETURN_AT, RETURN_BYTES, RETURN_NEW, "dshuffle: the way back")


# ---- the extra dungeon entrances (owner 2026-12-15) -------------------------------------------------------------------
ENTER_AT = 0xB4A3                       # bank 5: going into a level, "LDA $EB / STA $0526" (the screen to come back to)
ENTER_BYTES = bytes.fromhex("a5eb8d2605")
WAY_IN = 0x6012                         # (save RAM: file 2's name, free) this visit's way in ($FF: the level's own)


def hint(p: dict) -> str:
    """The Lost Hills old man's words: the levels with more than one way in."""
    lv = sorted({n for _s, n, _r in p.get("extras", ())})
    if not lv:
        return "NO DUNGEON HAS MORE THAN ONE ENTRANCE."
    names = ",".join(str(n) for n in lv)
    return f"DUNGEON {names} HAS MORE THAN ONE ENTRANCE." if len(lv) == 1 else \
        f"DUNGEONS {names} HAVE MORE THAN ONE ENTRANCE."


def entrances(rom: bytearray, p: dict, plan: dict = None) -> None:
    """After the build (and z1rpg.rando's write): going in at an extra way in's screen starts Link at its room (it
    stands in for the level's way in, $6BAD, while he is in the level: the way out is there too); the recorder's
    warp for a level with more than one way in goes to the one its triforce is reached from."""
    extras = p.get("extras") or []
    if not extras:
        return
    from . import space, rando
    from .asm import Asm
    sw = rando.start_where(plan)
    final = [(sw.get(s, s), n, r) for s, n, r in extras]
    a = Asm(space.next_free(rom, "bank5"))
    a.b(0xA5, 0xEB).abs(0x8D, 0x0526).b(0x8A, 0x48).b(0xA2, len(final) - 1)
    a.label("ei_l").b(0xA5, 0xEB).abs(0xDD, "ei_s").br(0xF0, "ei_f").b(0xCA).br(0x10, "ei_l")
    a.b(0xA9, 0xFF).br(0xD0, "ei_w")
    a.label("ei_f").abs(0xBD, "ei_r")
    a.label("ei_w").abs(0x8D, WAY_IN).b(0x68, 0xAA, 0x60)
    a.label("ei_s").b(*[s for s, n, r in final])
    a.label("ei_r").b(*[r for s, n, r in final])
    assert space.alloc(rom, "bank5", a.bytes()) == a.org
    R.patch(rom, 5, ENTER_AT, ENTER_BYTES, bytes([0x20, a.org & 0xFF, a.org >> 8, 0xEA, 0xEA]),
            "dshuffle: going into a level")
    b = Asm(space.next_free(rom, "fixed2"))
    b.abs(0xAD, WAY_IN).br(0x10, "ws").abs(0xAD, START_ROOM).label("ws").b(0x60)
    assert space.alloc(rom, "fixed2", b.bytes()) == b.org
    # the load (RETURN_NEW's 26 bytes again): a level starts at this visit's way in, the overworld as before
    c = Asm(RETURN_AT)
    c.b(0xA5, 0x10).br(0xD0, "lvl").abs(0xAD, 0x0526).br(0x30, "ow")
    c.b(0xA0, 0xFF).abs(0x8C, 0x0526).br(0xD0, "st")
    c.label("ow").abs(0xAD, START_ROOM).br(0x10, "st")
    c.label("lvl").abs(0x20, b.org)
    c.label("st").b(0x85, 0xEB)
    new = c.bytes()
    assert len(new) == len(RETURN_NEW), new.hex()
    R.patch(rom, 7, RETURN_AT, RETURN_NEW, new, "dshuffle: a level's way in")
    # the recorder
    # (0.141, owner 2026-12-17: the whirlwind took Link to D1 and B12, second quest screens) the first quest's
    # entrances only (gambit.overworld.ways_in: none on a second quest screen)
    rando._paths()
    from gambit import overworld as O
    dests = {s: rom[R.off(6, rando.LEVEL_BLOCK_DEST + s)] >> 2 for s in range(128) if O.ways_in(rom, s, 1, True)}
    more = {s: r for s, n, r in final}
    for lvl in range(1, 9):
        screens = [s for s, d in dests.items() if d == lvl]
        if len(screens) < 2:
            continue
        want = p["tri"].get(lvl)
        main = [s for s in screens if s not in more]
        pick = next((s for s in screens if more.get(s) == want), main[0] if main else screens[0])
        prev, y = rando.recorder_bytes(pick)
        rom[R.off(1, rando.RECORDER_ROOMS + lvl - 1)] = prev
        rom[R.off(1, rando.RECORDER_YS_AT + lvl - 1)] = y
