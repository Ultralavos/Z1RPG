"""The horseshoe (owner 2026-12-16): every seed with random shapes or mixed chaos, after the dungeons are made, one
level gets one more room - off its
map, as Level 4's rupee room is in the first quest: a black room (layout BLACK_ROOM), no enemies, its item the
horseshoe (item $40: taken, luck + LUCK_UP, at most 255 - stats' BOOST). The way in: a wall of one of the level's
rooms, by a coin toss a wall to bomb or a wall to walk through (both rooms' sides alike).

plan:  (the final build only, before stats' bank 8 code) the level, room, side and wall (its own stream, from the
       seed): the level picked at random among those with a place; a free square of the level's grid (no level's room
       or cellar, no square of the stairway pools or of z1rpg.bonus') beside one of its rooms, within the level's
       columns, the room's wall there solid and reached from the way in (gambit's _reach, the new room added)
write: (the end of the final build, after the enemy shuffle) the room's six bytes into the grid's block, the side's
       walls; the map's bits are left alone (not on the map). The item through z1rpg.roomext (its EXTRA).
draw:  the picture (two tiles, three colors - the blue palette) has no spare tiles: the second of z1rpg.mapcomp's
       number slots (tiles $58/$59) holds it while Link is in the room (SLOTD $FE: its refresh writes the picture's
       halves in turn); away, the slot's top tile is blanked again and the slot freed.
"""
import random

from . import rom as R

ITEM = 0x40
LUCK_UP = 10
PAL = 1                                 # (owner 2026-12-16: the top palette of the pictures shown - the blue items')
SLOT = 1                                # z1rpg.mapcomp's second number slot
BUSY = 0xFE                             # (SLOTD: no level's number)
CUR = {}
# (owner 2026-12-16: design C of the pictures shown, upside down)
ART = """
........
........
........
11....11
33....33
23....32
21....12
23....32
23....32
21....12
23....32
231..132
.233332.
..2222..
........
........"""


def tiles() -> tuple:
    from .stats import _tile
    rows = ART.strip("\n").split("\n")
    return _tile(rows[:8]), _tile(rows[8:])


def plan(seed, src: bytes, dungeons: dict = None, layout: dict = None) -> dict:
    """CUR: {level, room, cell, side, wall, grid} or {} (no place)."""
    CUR.clear()
    # (owner 2026-12-16) random shapes and mixed chaos only: the game's own shapes fill both grids (no square free)
    if dungeons is None or dungeons.get("options", {}).get("dungeons") not in ("shapes", "mixed"):
        return CUR
    from . import rando, dshuffle, bonus, levels as LV
    from zora.model.enums import Side, WallType as WT, RoomType as T
    from zora.model.room_grid import neighbor
    D = dshuffle._z()
    h = bytearray(R.expand(src))
    if dungeons is not None:
        dshuffle.install(h, dungeons)
    grids = {n: (layout or LV.FIRST_QUEST)[n] for n in range(1, 10)}
    world = dshuffle.parse_world(rando.hybrid(src, bytes(h)), src, grids=grids)
    busy = {g: set() for g in (1, 2, 3, 4)}
    for lv in world.levels:
        g = grids[lv.level_num]
        busy[g] |= set(lv.room_nums) | {s.room_num for s in lv.staircase_rooms} | set(lv.staircase_room_pool)
    if bonus.CUR:
        busy[bonus.CUR["grid"]] |= set(bonus.CUR["cells"]) | {bonus.CUR["count_cell"]}
    rng = random.Random(f"z1rpg-horseshoe-{seed}")

    class Tr:
        def __init__(self, rt, walls):
            self.room_type, self.walls = rt, walls

    places = {}
    for lv in world.levels:
        n, g = lv.level_num, grids[lv.level_num]
        rooms = {r.room_num: r for r in lv.rooms if r.room_num in lv.room_nums}
        cols = [c & 15 for c in rooms]
        links = {k: [v] for k, v in D._links(lv).items()}
        for c in sorted(rooms):
            r = rooms[c]
            if r.is_person or r.room_type in (T.ZELDA_ROOM, T.GANON_ROOM):
                continue
            for sd in Side:
                m = neighbor(c, sd)
                if m is None or m in busy[g] or not min(cols) <= (m & 15) <= max(cols):
                    continue
                if r.walls[sd] != WT.SOLID_WALL or (c == lv.entrance_room and sd == Side.SOUTH):
                    continue
                trial = {k: Tr(v.room_type, {s: v.walls[s] for s in Side}) for k, v in rooms.items()}
                trial[c].walls[sd] = WT.BOMB_HOLE
                trial[m] = Tr(T.BLACK_ROOM, {s: (WT.BOMB_HOLE if s == sd.opposite else WT.SOLID_WALL) for s in Side})
                if m in D._reach(trial, links, lv.entrance_room):
                    places.setdefault(n, []).append((c, sd, m))
    if not places:
        return CUR
    n = rng.choice(sorted(places))
    c, sd, m = rng.choice(places[n])
    wall = rng.choice((WT.BOMB_HOLE, WT.WALK_THROUGH_WALL_1))
    lv = world.levels[n - 1]
    near = next(r for r in lv.rooms if r.room_num == c)
    table = lv.item_position_table
    pos = min(range(4), key=lambda k: abs((table[k] >> 4) - 8) + abs((table[k] & 15) - 9))
    CUR.update(level=n, room=m, cell=c, side=sd, wall=wall, grid=grids[n], pos=pos, pal0=near.palette_0)
    return CUR


def extra() -> dict:
    """z1rpg.roomext's EXTRA entry."""
    return {(CUR["level"], CUR["room"]): ITEM} if CUR else {}


def write(rom: bytearray) -> None:
    """The room and its way in, into the grid's block (its square and the neighbor's side only)."""
    if not CUR:
        return
    from . import dshuffle
    dshuffle._z()
    from zora.model.enums import Enemy, WallType as WT, RoomAction as A, RoomType as T, Item, ItemPosition
    from zora.model.levels import LevelBlock
    from zora.model.rooms import Room, ItemInfo, SecretInfo, EnemyInfo, LayoutInfo, WallSet
    from zora.rom.serialize.levels import encode_level_block
    from zora.model.enums import Side
    from .levels import BLOCKS
    m, c, sd, wall = CUR["room"], CUR["cell"], CUR["side"], CUR["wall"]
    walls = {s.name.lower(): (wall if s == sd.opposite else WT.SOLID_WALL) for s in Side}
    r = Room(room_num=m, walls=WallSet(**walls), enemy_info=EnemyInfo(Enemy.NOTHING),
             layout_info=LayoutInfo(T.BLACK_ROOM), item_info=ItemInfo(Item(0)),      # (the item: roomext's EXTRA)
             secret_info=SecretInfo(A.NONE, ItemPosition(CUR["pos"])), palette_0=CUR["pal0"], palette_1=2)
    blk = LevelBlock([Room.blank(i) for i in range(128)])
    blk[m] = r
    enc = encode_level_block(blk, 0x03)
    at = R.off(6, BLOCKS[CUR["grid"]])
    for t in range(6):
        rom[at + 0x80 * t + m] = enc[0x80 * t + m]
    # the neighbor's side: table 0 north (bits 7-5) / south (4-2), table 1 west / east
    t, shift = {Side.NORTH: (0, 5), Side.SOUTH: (0, 2), Side.WEST: (1, 5), Side.EAST: (1, 2)}[sd]
    o = at + 0x80 * t + c
    assert (rom[o] >> shift) & 7 == WT.SOLID_WALL, "horseshoe: the neighbor's side is not a wall"
    rom[o] = (rom[o] & ~(7 << shift) & 0xFF) | (int(wall) << shift)


def refresh(a, buf: int) -> None:
    """In z1rpg.mapcomp's refresh (an odd call, X the tile buffer's next record): in the room the slot is the
    picture's - one half each call (TOGGLE bit 1), then past the record (rf_x); away, a slot still held: its top
    tile blanked and the slot freed. Else on to the numbers (hz_n)."""
    from .mapcomp import SLOTD, TOGGLE, SLOT_TILES
    if not CUR:
        return
    top = 0x1000 + 16 * SLOT_TILES[SLOT]
    a.b(0xA5, 0x10, 0xC9, CUR["level"]).br(0xD0, "hz_o").b(0xA5, 0xEB, 0xC9, CUR["room"]).br(0xD0, "hz_o")
    a.b(0xA9, BUSY).abs(0x8D, SLOTD + SLOT)
    a.b(0xA0, 0x00).abs(0xAD, TOGGLE).b(0x29, 0x02).br(0xF0, "hz_h").b(0xA0, 0x10)
    a.label("hz_h").b(0x98).b(0x18, 0x69, top & 0xFF).abs(0x9D, buf + 1).b(0xA9, top >> 8).abs(0x9D, buf)
    a.b(0xA9, 0x10).abs(0x9D, buf + 2)
    a.label("hz_c").abs(0xB9, "hz_t").abs(0x9D, buf + 3).b(0xE8, 0xC8, 0x98, 0x29, 0x0F).br(0xD0, "hz_c")
    a.b(0xE8, 0xE8, 0xE8).abs(0x4C, "rf_x")
    a.label("hz_o").abs(0xAD, SLOTD + SLOT).b(0xC9, BUSY).br(0xD0, "hz_n")
    a.b(0xA9, 0xFF).abs(0x8D, SLOTD + SLOT)
    a.b(0xA9, top >> 8).abs(0x9D, buf).b(0xA9, top & 0xFF).abs(0x9D, buf + 1).b(0xA9, 0x10).abs(0x9D, buf + 2)
    a.b(0xA0, 0x10, 0xA9, 0x00).label("hz_z").abs(0x9D, buf + 3).b(0xE8, 0x88).br(0xD0, "hz_z")
    a.b(0xE8, 0xE8, 0xE8).abs(0x4C, "rf_x")
    t0, t1 = tiles()
    a.label("hz_t").b(*(t0 + t1))
    a.label("hz_n")


def take(a) -> None:
    """Bank 8, stats' BOOST (A: the code - $25): the horseshoe - luck + LUCK_UP, at most 255."""
    from .luck import LUCK
    a.label("bo_hs").abs(0xAD, LUCK).b(0x18, 0x69, LUCK_UP).br(0x90, "bo_h1").b(0xA9, 0xFF)
    a.label("bo_h1").abs(0x8D, LUCK).b(0x60)


def spoiler() -> str:
    if not CUR:
        return ""
    from zora.model.enums import WallType as WT
    way = "a wall to bomb" if CUR["wall"] == WT.BOMB_HOLE else "a wall to walk through"
    from .dshuffle import label
    return (f"\n  Horseshoe: Level {label(CUR['level'])}, room {CUR['room']:#04x} (hidden; {way} on the "
            f"{CUR['side'].name.lower()} of room {CUR['cell']:#04x})")
