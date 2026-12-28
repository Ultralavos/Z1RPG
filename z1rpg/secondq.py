"""The "2Q" dungeon type (owner 2026-12-18): the second quest's nine levels, rebuilt as the game has them, with
16 major items (as the first quest's logic has).

Grids (z1rpg.levels): Levels 1 and 2 move to grid 1, on the same squares (room for their new item cellars without
taking anything away); Levels 3-6 stay in grid 3 (the second quest's first block), 7-9 in grid 4 (its second).
Grid 2 is left blank. Each level's information is the second quest's (its colors, map, ways in, stairways, item
squares, and its shown number: LEVEL-3 is the game's Level 2 and so on - 2-3, 4-5 and 7-8 swap).

Changes to the rooms (before the item shuffle):

  Level 1  $57 (five pairs, the compass): the compass stands (there at load); a push block (the middle row's west
           block) shows stairs down to a new item cellar - the pineapple. $78 (red Goriyas): the wooden arrows in
           place of the boomerang.
  Level 2  $55 (zigzag, Ropes): the bombs stand; a push block shows stairs down to a new item cellar - the blue
           stick.
  Level 5  the book's cellar ($7F): the magnifying lens.
  Level 6  $23 (the double moat south-west of the lava moat, Vires): clearing it drops the necklace.
  Level 8  $3E (blue Gohma): his death drops the broom.
  People   ten old man rooms in Levels 1-8 (SLOTS): five new - Level 1's $38, 2's $65, 3's $29, 4's $50, 7's $0E -
           and the second quest's own ($0C, $0D in 5; $42 in 6; $3B, $4C in 8). 0-3 muggers (roll_muggers: "A
           SACRIFICE IS REQUIRED TO PASS!" - three stat losses, one to take; his shutters open after); the rest stat
           old men (z1rpg.statmen), their doors open. Level 9: the guardian, and a hint man whose words are one of
           three (Ganon's part, Zelda's part, the silver arrows - z1rpg.l9hints), unless a mugger is there.

Elsewhere: the hibiscus in shop A's pool slot (the arrows'); the book in shop D's (the blue ring's); bait in shop C
in place of its pity heart (0.172: the second quest has two hungry Goriyas); the trades'
prizes - the broom's (G5) the red bomb upgrade, the lens' (G9) the Fire Rod, the necklace's (H7) the blue ring.
"""
import copy
from dataclasses import replace

GRID_OF = {1: 1, 2: 1, 3: 3, 4: 3, 5: 3, 6: 3, 7: 4, 8: 4, 9: 4}
LABELS = {1: 1, 2: 3, 3: 2, 4: 5, 5: 4, 6: 6, 7: 8, 8: 7, 9: 9}   # (each level's shown number: its information's $33)
PLACEHOLDER = 0x1D                      # (a room item z1rpg.roomext's EXTRA stands in for: not $03, "no item")
QREWARD = 0x3E
PINEAPPLE, NECKLACE, BROOM, HIBISCUS, LENS = 4, 3, 2, 5, 6      # (z1rpg.quest's numbers)
WOOD_SWORD, WOOD_ARROWS, BOOK, BLUE_RING, RED_BOMB = 0x01, 0x08, 0x11, 0x12, 0x2B

# (level, room, its stairs' template: a second quest item cellar under a room of the same layout - its way back
#  up, where the stairs show)
NEW_CELLARS = ((1, 0x57, (8, 0x70)), (2, 0x55, (7, 0x2C)))
CELLAR_ITEMS = {1: PLACEHOLDER, 2: WOOD_SWORD}  # (Level 1's: the pineapple, through EXTRA)
CELLAR_EXIT = (13, 5)                   # (a push block's stairs show in the top right corner: z1rpg.tweaks' CELLAR_EXIT)
LENS_CELLAR = (5, 0x7F)
NECKLACE_ROOM, BROOM_ROOM = (6, 0x23), (8, 0x3E)
ARROWS_ROOM = (1, 0x78)
STANDING = ((1, 0x57), (2, 0x55))       # (their items stand: the trigger the push block's stairs)
# (level, room) of the ten old man rooms; NEW_PEOPLE the rooms that become theirs
SLOTS = ((1, 0x38), (2, 0x65), (3, 0x29), (4, 0x50), (5, 0x0C), (5, 0x0D), (6, 0x42), (7, 0x0E), (8, 0x3B),
         (8, 0x4C))
NEW_PEOPLE = ((1, 0x38), (2, 0x65), (3, 0x29), (4, 0x50), (7, 0x0E))
PERSON_TEMPLATE = (6, 0x42)             # (the second quest's Level 6 old man: his room's look and person)
# (a mugger's shutters - owner 2026-12-18 - in the new rooms; in the second quest's own, his shutters as the game has
#  them; a stat old man's doors there open)
MUGGER_SHUTTERS = {(1, 0x38): ("SOUTH",), (2, 0x65): ("NORTH",), (3, 0x29): ("NORTH",), (4, 0x50): ("NORTH", "SOUTH"),
                   (7, 0x0E): ("EAST", "WEST")}
HINT_ROOM = (9, 0x13)                   # (Level 9's hint man: person $4C-$4E - Ganon's, Zelda's, the arrows' words)

# the room-keyed tables (z1rpg.dshuffle's setup puts them in place of the first quest's); the cellars' rooms are
# filled in by make (NEW_ROOMS)
NEW_ROOMS = {}
EXTRA = {}
FLOOR_QUEST = []
ROOMS = {}
# shops: (dest, ware slot, item); trades: (TRADES index, prize, its name)
WARES = ((0x1D, 2, QREWARD), (0x20, 1, BOOK), (0x1F, 0, 0x1C),     # (shop C: the magic shield - the first quest's
                                                                   #  book there since 2026-12-28)
         (0x1F, 2, 0x04))     # (owner 2026-12-19: two hungry Goriyas - shop C sells bait, the pity heart's slot; not
                              #  a pool slot: bought again and again, as the game's)
SHOP_QUEST = {(0x1D, 2): HIBISCUS}
TRADE_PRIZES = ((0, RED_BOMB, "RED BOMBS"), (1, WOOD_SWORD, "WOOD SWORD"), (2, 0x03, "MAGICAL SWORD"),
                (3, None, "FIRE ROD"), (4, BLUE_RING, "BLUE RING"))   # (all five: the first quest's changed 2026-12-28)


def tables(cellars: dict) -> tuple:
    """(EXTRA, FLOOR_QUEST, ROOMS) with the new cellars' rooms (level -> room). RPG off: none."""
    if not cellars:
        return {}, [], {}
    extra = {(1, cellars[1]): QREWARD, LENS_CELLAR: QREWARD, NECKLACE_ROOM: QREWARD, BROOM_ROOM: QREWARD}
    floor = [(1, cellars[1], PINEAPPLE), (LENS_CELLAR[0], LENS_CELLAR[1], LENS),
             (NECKLACE_ROOM[0], NECKLACE_ROOM[1], NECKLACE), (BROOM_ROOM[0], BROOM_ROOM[1], BROOM)]
    rooms = {1: (ARROWS_ROOM[1], cellars[1]),   # wooden arrows, the pineapple (cellar)
             2: (0x15, cellars[2]),             # magical boomerang, the blue stick (cellar)
             3: (0x0B,),                        # recorder (cellar)
             4: (0x7A,),                        # bow (cellar)
             5: (0x6A, 0x7F),                   # raft, the lens (cellars)
             6: (0x46, 0x23),                   # ladder (cellar), the necklace (Vires)
             7: (0x2B, 0x2C),                   # Ice Rod, magic key (cellars)
             8: (0x70, 0x3E),                   # red candle (cellar), the broom (blue Gohma)
             9: (0x76, 0x77)}                   # silver arrows, red ring (cellars)
    return extra, floor, rooms


def roll_muggers(rng) -> list:
    """(owner 2026-12-18) 0-3 muggers: each in a level 1-9 (5 and 8 hold two, the rest one; a full level is rolled
    again) - one of its old man slots, in 9 the hint man's room. [(level, room, three stat numbers 0-4, their three
    amounts - the stat boosts' ranges)]."""
    from .statmen import BOOST_RANGES
    out = []
    for _ in range(rng.randint(0, 3)):
        while True:
            n = rng.randint(1, 9)
            rooms = [HINT_ROOM[1]] if n == 9 else [c for lv, c in SLOTS if lv == n]
            rooms = [c for c in rooms if (n, c) not in [(m[0], m[1]) for m in out]]
            if rooms:
                break
        stats = tuple(rng.sample(range(5), 3))
        out.append((n, rng.choice(rooms), stats, tuple(rng.randint(*BOOST_RANGES[k]) for k in stats)))
    return sorted(out)


def trades(old: tuple) -> tuple:
    from .stick import FIRE_ROD_ITEM
    out = list(old)
    for k, item, name in TRADE_PRIZES:
        t = out[k]
        out[k] = t[:4] + (FIRE_ROD_ITEM if item is None else item, name) + t[6:]
    return tuple(out)


# (the dungeon logic flag) the vanilla shapes spread over the four grids, each level on its own squares, so the other
# quest's cellars find room: the first quest's levels 1-3, 7-8, 4-6, 9; the second's 1-2, 3-4, 5-6, 7-9
GEO_GRIDS = {"1Q": {1: 1, 2: 1, 3: 1, 7: 2, 8: 2, 4: 3, 5: 3, 6: 3, 9: 4},
             "2Q": {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 4, 8: 4, 9: 4}}


def vanilla_geo(world, quest: str) -> dict:
    """(owner 2026-12-19, the dungeon logic flag) The vanilla shapes as z1rpg.shapes takes them: {level: (grid,
    [segments])} - each segment a piece of the shape whose rooms touch side to side (0.174 as before 0.173: a
    vanilla wall doesn't split it), the way in's first, the way in first in it; z1rpg.shapes joins each to the one
    before by a transport."""
    from zora.model.enums import Side
    levels = getattr(world, "levels_1q", world.levels) if quest == "1Q" else world.levels_2q
    out = {}
    for lv in levels:
        n = lv.level_num
        left = set(lv.room_nums)
        segs = []
        start = lv.entrance_room
        while left:
            seg, todo = [], [start]
            left.discard(start)
            while todo:
                c = todo.pop(0)
                seg.append(c)
                for q, sd in (([(c - 1, Side.WEST)] if c & 15 else []) + ([(c + 1, Side.EAST)] if (c & 15) < 15
                              else []) + [(c - 16, Side.NORTH), (c + 16, Side.SOUTH)]):
                    if q in left:
                        left.discard(q)
                        todo.append(q)
            segs.append(seg)
            start = min(left) if left else None
        out[n] = (GEO_GRIDS[quest][n], segs)
    return out


GAMBIT = []                             # (the test branch: z1rpg.build - non-empty when gambitomize, RPG off, is on)
FIXED = []                              # (and the dungeon rooms not shuffled: the people stay in their kinds' spots)
HINT_MEN = ((5, 0x0C), (6, 0x42))       # (the second quest's two hint men in levels 1-8: game Levels 5 and 6)
GAMBIT_MEN = tuple(sl for sl in SLOTS if sl not in HINT_MEN)    # (our five and the game's three muggers' rooms)
GAMBIT_MUGGERS = []                     # (the hint men made muggers this build)
GAMBIT_RPG = []                         # (non-empty: gambitomize with RPG on - z1rpg.build)
ITEM_MUGGERS = []                       # (their (stats, amounts): the muggers whose stats carry items)


def _gambit_people(lv, rng) -> None:
    """(owner 2026-12-23) RPG off, gambitomize: our five old men's rooms as RPG on has them, the game's three muggers'
    rooms old men (their doors open) - eight gambitomize old men; 0-2 of the two hint men muggers (the game's "LEAVE
    YOUR LIFE OR MONEY": his room's money or life)."""
    from zora.model.enums import Enemy, Item, RoomAction as A, Side, WallType as WT
    room = lambda n, c: lv[n].block.room(c)
    tpl = room(*PERSON_TEMPLATE)
    for n, c in GAMBIT_MEN:
        r = room(n, c)
        if (n, c) in NEW_PEOPLE:
            r.enemy_info, r.layout_info = copy.deepcopy(tpl.enemy_info), copy.deepcopy(tpl.layout_info)
            r.palette_0, r.palette_1 = tpl.palette_0, tpl.palette_1
            r.item_info = replace(r.item_info, item=Item.NOTHING)
        else:
            r.enemy_info = copy.deepcopy(tpl.enemy_info)
        r.secret_info = replace(r.secret_info, trigger=A.NONE)
        for sd in Side:
            if r.walls[sd] == WT.SHUTTER_DOOR:
                r.walls[sd] = WT.OPEN_DOOR
    GAMBIT_MUGGERS[:] = sorted(rng.sample(list(HINT_MEN), rng.randint(0, 2)))
    for n, c in GAMBIT_MUGGERS:
        r = room(n, c)
        r.enemy_info = replace(r.enemy_info, enemy=Enemy.MUGGER)
        r.secret_info = replace(r.secret_info, trigger=A.MONEY_OR_LIFE)


def make(world, rng) -> tuple:
    """The second quest's levels into world (its levels and four blocks). Returns (layout, cellars: level -> the
    new item cellar's room, muggers: roll_muggers')."""
    from zora.model.enums import Enemy, Item, RoomAction as A, Side, WallType as WT
    from zora.model.levels import LevelBlock
    from zora.model.rooms import Room
    levels, blocks = copy.deepcopy((world.levels_2q, world.blocks_2q))
    lv = {L.level_num: L for L in levels}
    old = {L.level_num: L for L in world.levels}
    g1, g2 = LevelBlock.blank(), LevelBlock.blank()
    g3, g4 = blocks
    for n in (1, 2):                            # Levels 1 and 2 to grid 1, the same squares
        L = lv[n]
        for c in list(L.room_nums) + list(L.staircase_nums):
            g1[c] = L.block[c]
            g3[c] = Room.blank(c)
        g3.levels.remove(L)
        L.block = g1
        g1.levels.append(L)
    for L in levels:
        L.is_second_quest = False               # (read and written as the first quest's slots)
        L.screen_status_ram_offset = old[L.level_num].screen_status_ram_offset   # (z1rpg.levels sets it)
    from . import mode
    if not mode.RPG and GAMBIT:                 # (the test branch, owner 2026-12-23: gambitomize with RPG off)
        _gambit_people(lv, rng)
        return _finish(world, levels, g1, g2, g3, g4), {}, []
    if not mode.RPG:                            # (owner 2026-12-19: RPG off - the second quest as it is: its own
        return _finish(world, levels, g1, g2, g3, g4), {}, []   #  cellars, items and old men)
    # the new item cellars
    used = {c for n in (1, 2) for c in list(lv[n].room_nums) + list(lv[n].staircase_nums)}
    free = [c for c in range(0x7F, -1, -1) if c not in used]
    cellars = {}
    for n, room, (tn, tc) in NEW_CELLARS:
        st = copy.deepcopy(lv[tn].block.staircase(tc))
        st.room_num = free.pop(0)
        st.return_dest, st.return_dest_b = room, None
        st.cleared_a_bits = st.cleared_b_bits = 0
        st.item = Item(CELLAR_ITEMS[n])
        st.exit_x, st.exit_y = CELLAR_EXIT     # (Link comes back up where the block's stairs show)
        L = lv[n]
        L.block[st.room_num] = st
        L.staircase_nums = sorted(L.staircase_nums + [st.room_num])
        L.staircase_room_pool = list(L.staircase_room_pool) + [st.room_num]
        raw = bytearray(L.stairway_data_raw)
        raw[raw.index(0xFF)] = st.room_num
        L.stairway_data_raw = bytes(raw)
        r = L.block.room(room)
        r.layout_info = replace(r.layout_info, movable_block=True)
        r.secret_info = replace(r.secret_info, trigger=A.BLOCK_STAIRS)
        cellars[n] = st.room_num
    room = lambda n, c: lv[n].block.room(c)
    r = room(*ARROWS_ROOM)
    r.item_info = replace(r.item_info, item=Item(WOOD_ARROWS))
    lv[LENS_CELLAR[0]].block.staircase(LENS_CELLAR[1]).item = Item(PLACEHOLDER)
    for n, c in (NECKLACE_ROOM, BROOM_ROOM):
        r = room(n, c)
        r.item_info = replace(r.item_info, item=Item(PLACEHOLDER))
        r.secret_info = replace(r.secret_info, trigger=A.ALL_DEAD_ITEM)
    # the old men: muggers first (their rooms), the rest stat old men
    muggers = roll_muggers(rng)
    ITEM_MUGGERS.clear()
    if GAMBIT_RPG:                              # (the test branch, owner 2026-12-23: gambitomize, RPG on - each old man
        from .statmen import BOOST_RANGES       #  left a 1 in 3 to be a mugger whose stats each may carry an item)
        taken = {(n, c) for n, c, _, _ in muggers}
        for n, c in SLOTS:
            if (n, c) not in taken and rng.randrange(3) == 0:
                st = tuple(rng.sample(range(5), 3))
                am = tuple(rng.randint(*BOOST_RANGES[k]) for k in st)
                muggers.append((n, c, st, am))
                ITEM_MUGGERS.append((st, am))
        muggers.sort()
    mug = {(n, c) for n, c, _, _ in muggers}
    tpl = room(*PERSON_TEMPLATE)
    for n, c in SLOTS:
        r = room(n, c)
        if (n, c) in NEW_PEOPLE:
            r.enemy_info, r.layout_info = copy.deepcopy(tpl.enemy_info), copy.deepcopy(tpl.layout_info)
            r.palette_0, r.palette_1 = tpl.palette_0, tpl.palette_1
            r.item_info = replace(r.item_info, item=Item.NOTHING)
        elif r.enemy_info.enemy == Enemy.MUGGER:
            r.enemy_info = copy.deepcopy(tpl.enemy_info)
        if (n, c) in mug:                       # (his sacrifice opens the shutters: the game's money or life)
            r.secret_info = replace(r.secret_info, trigger=A.MONEY_OR_LIFE)
            for sd in MUGGER_SHUTTERS.get((n, c), ()):
                r.walls[getattr(Side, sd)] = WT.SHUTTER_DOOR
        else:
            r.secret_info = replace(r.secret_info, trigger=A.NONE)
            for sd in Side:
                if r.walls[sd] == WT.SHUTTER_DOOR:
                    r.walls[sd] = WT.OPEN_DOOR
    r = room(*HINT_ROOM)
    if HINT_ROOM in mug:
        r.secret_info = replace(r.secret_info, trigger=A.MONEY_OR_LIFE)
    else:
        r.enemy_info = replace(r.enemy_info, enemy=Enemy(Enemy.ELDER_2 + rng.randrange(3)))
    for L in levels:
        L.triforce_room_ptr = None
    return _finish(world, levels, g1, g2, g3, g4), cellars, muggers


def _finish(world, levels, g1, g2, g3, g4) -> dict:
    for L in levels:
        L.triforce_room_ptr = None
    world.levels_1q = world.levels             # (the first quest's shapes: z1rpg.shapes' mixed chaos, the logic flag)
    world.levels = levels
    world.blocks = [g1, g2, g3, g4]
    return dict(GRID_OF)
