"""A rare extra (owner 2026-12-16). Details are the owner's; kept short here on purpose.

plan:  rolled per seed (its own stream); where its rooms go (free squares of a grid, in a row)
rooms: written into that grid's block (only its squares)
bank 6: the level loads (the load table, bank 6 $8043: the block, the information) - while ACTIVE (RAM), the rooms'
        grid and its own way in, no map, no stairs, the grid's room memory
"""
import random

from . import rom as R, space
from .asm import Asm

CHANCE = 0.01
FORCE = False                           # (tests: always)
ACTIVE = 0x0166                         # RAM (the stack page's unused bottom): 1 while inside
LEFT = 0x0167                           # RAM: 1 from leaving till Link is set down on the shore
SHORE_X, SHORE_Y = 0x80, 0x8D           # (E16's sand beside the bridge)
HOST = 8                                # the level number Link is in meanwhile (its palettes, people's routine)
LOAD_TABLE, BLOCK_LOAD, INFO_LOAD = 0x8043, 0x8047, 0x8070     # bank 6
BLOCK_SRC, COPY = 0x80A4, 0x80D7        # bank 6: the copy's destination set up; the copy ($300 bytes)
DOCK, DOCK_X, DOCK_Y = 0x4F, 0xA0, 0x90  # (E16's broken bridge, its first plank) where the way shows
NEED = 9                                # heart containers taken
CUR = {}
WORDS = (["GOTTA HAVE HEART!"], ["CJ WOULD BE PROUD!"])
HEART = 0x1A                            # the ware (a heart container: its taking is CONT's - here the price, or the prize)


def roll(seed) -> bool:
    return FORCE or random.Random(f"z1rpg-bonus-{seed}").random() < CHANCE


def plan(seed, used: dict) -> dict:
    """used: {grid: squares in use}. {} when not rolled or no room."""
    CUR.clear()
    if not roll(seed):
        return CUR
    rng = random.Random(f"z1rpg-bonus-plan-{seed}")
    n = rng.randint(6, 8)
    length = n + 2
    cands = []
    for g in (3, 4, 1, 2):
        busy = set(used.get(g, ()))
        for row in range(7, -1, -1):
            for c0 in range(0, 17 - length):
                cells = [row * 16 + c0 + k for k in range(length)]
                if any(c in busy for c in cells):
                    continue
                spare = [c for c in range(128) if c not in busy and c not in cells]
                if spare:
                    cands.append((g, cells, spare))
        if cands:
            break
    if not cands:
        return CUR
    g, cells, spare = rng.choice(cands)
    busy = set(used.get(g, ()))
    ends = [e for e in (cells, cells[::-1]) if e[0] + 16 >= 128 or e[0] + 16 not in busy]
    cells = rng.choice(ends) if ends else cells       # (the way in: no level's room south of it)
    CUR.update(grid=g, cells=cells, way_in=cells[0], men=cells[1:-1], last=cells[-1], count_cell=rng.choice(spare))
    return CUR


def memory(cell: int) -> int:
    from .levels import MEMORY
    return MEMORY[CUR["grid"]] + cell


def rooms(rom: bytearray, src: bytes) -> None:
    """The rooms into the grid's block (its squares only)."""
    if not CUR:
        return
    import copy
    from . import rando, dshuffle
    from .levels import BLOCKS
    rando._paths()
    D = dshuffle._z()
    from zora.model.enums import Enemy, WallType as WT, RoomAction as A, Item
    from zora.model.levels import LevelBlock
    from zora.model.rooms import Room, ItemInfo
    from zora.rom.serialize.levels import encode_level_block
    world = D.parse(rando.hybrid(src, R.expand(src)))
    lv1, lv8q2 = world.levels[0], world.levels_2q[7]
    way_t = next(r for r in lv1.rooms if r.room_num == lv1.entrance_room)
    mug_t = next(r for r in lv8q2.rooms if r.room_num in lv8q2.room_nums and r.enemy == Enemy.MUGGER)
    old_t = next(r for r in lv1.rooms if r.room_num in lv1.room_nums and r.is_person)
    blk = LevelBlock([Room.blank(i) for i in range(128)])
    cells = CUR["cells"]
    east = cells[1] > cells[0]
    fwd, back = ("east", "west") if east else ("west", "east")

    def walls(r, **kw):
        w = {k: WT.SOLID_WALL for k in ("north", "east", "south", "west")}
        w.update(kw)
        r.walls = type(r.walls)(**w)
    for k, c in enumerate(cells):
        if k == 0:
            r = copy.deepcopy(way_t)
            walls(r, south=WT.OPEN_DOOR, **{fwd: WT.OPEN_DOOR})
        elif k == len(cells) - 1:
            r = copy.deepcopy(old_t)
            walls(r, **{back: WT.OPEN_DOOR})
            r.secret_info = type(r.secret_info)(A.NONE)
        else:
            r = copy.deepcopy(mug_t)                                # (the money or life room: its shutters)
            r.enemy_info = copy.deepcopy(old_t.enemy_info)          # (an old man: the take-any one, PERSON)
            walls(r, **{back: WT.OPEN_DOOR, fwd: WT.SHUTTER_DOOR})
        r.room_num = c
        r.item_info = ItemInfo(Item(0x7F))
        blk[c] = r
    enc = encode_level_block(blk, 0x03)
    at = R.off(6, BLOCKS[CUR["grid"]])
    for t in range(6):
        for c in cells:
            rom[at + 0x80 * t + c] = enc[0x80 * t + c]


def apply(rom: bytearray) -> None:
    """Bank 6: the load wrappers."""
    if not CUR:
        return
    from .levels import BLOCKS, MEMORY
    a = Asm(space.next_free(rom, "bank6"))
    a.label("blk").b(0xA5, 0x10).br(0xD0, "b_lv").abs(0xAD, ACTIVE).abs(0x8D, LEFT)
    a.b(0xA9, 0x00).abs(0x8D, ACTIVE).abs(0x4C, BLOCK_LOAD)
    a.label("b_lv").abs(0xAD, ACTIVE).br(0xF0, "b_v")
    src = BLOCKS[CUR["grid"]]
    a.b(0xA9, src & 0xFF, 0x85, 0x00, 0xA9, src >> 8, 0x85, 0x01).abs(0x20, BLOCK_SRC).abs(0x4C, COPY)
    a.label("b_v").abs(0x4C, BLOCK_LOAD)
    a.label("inf").abs(0x20, INFO_LOAD).b(0xA5, 0x10).br(0xF0, "i_x").abs(0xAD, ACTIVE).br(0xD0, "i_s")
    a.label("i_x").b(0x60)
    mem = MEMORY[CUR["grid"]]
    a.label("i_s").b(0xA9, CUR["way_in"]).abs(0x8D, 0x6BAD).b(0xA9, CUR["last"]).abs(0x8D, 0x6BAE)
    a.b(0xA9, 0xFF).abs(0x8D, 0x6BBC).b(0xA9, mem & 0xFF).abs(0x8D, 0x6BAF).b(0xA9, mem >> 8).abs(0x8D, 0x6BB0)
    a.b(0xA9, 0x00, 0xA2, 0x0F).label("i_m").abs(0x9D, 0x6BBD).b(0xCA).br(0x10, "i_m")
    a.b(0xA9, 0xFF).abs(0x8D, 0x6BCD).b(0xA2, 0x09).label("i_st").abs(0x9D, 0x6BB2).b(0xCA).br(0x10, "i_st")
    a.b(0x60)
    code = a.final()
    assert space.alloc(rom, "bank6", code) == a.org
    t = R.off(6, LOAD_TABLE)
    assert rom[t:t + 4] == bytes.fromhex("47807080"), rom[t:t + 4].hex()
    rom[t:t + 4] = bytes([a.labels["blk"] & 0xFF, a.labels["blk"] >> 8, a.labels["inf"] & 0xFF, a.labels["inf"] >> 8])


def quotes(rom: bytearray) -> None:
    """The two quotes (before z1rpg.quotes.finish)."""
    if not CUR:
        return
    from . import quotes as Q
    CUR["q"] = [Q.add(rom, w) for w in WORDS]


def person(rom: bytearray) -> None:
    """Bank 1: the host level's people's routine (bank 1 $8A07 + 2 * level, after z1rpg.statmen's) - while ACTIVE
    each person is a take-any one with one ware (as z1rpg.statmen's CHOICE) and the quote by room."""
    if not CUR:
        return
    from .statmen import TABLE, WARES, PRICES, INIT_CAVE, TAKE_ANY
    from .stats import SAVX
    from .trade import NONE
    o = R.off(1, TABLE + 2 * HOST)
    prev = rom[o] | rom[o + 1] << 8

    def build(org):
        a = Asm(org)
        a.label("scan").abs(0xAD, ACTIVE).br(0xD0, "act").abs(0x4C, prev)
        a.label("act").abs(0x8E, SAVX).b(0xA9, TAKE_ANY).abs(0x8D, 0x0350)
        a.b(0xA2, 0x02).label("sv").abs(0xBD, WARES).b(0x48).abs(0xBD, PRICES).b(0x48)
        a.b(0xA9, 0x00).abs(0x9D, PRICES).b(0xCA).br(0x10, "sv")
        a.b(0xA9, NONE).abs(0x8D, WARES).b(0xA9, HEART).abs(0x8D, WARES + 1).b(0xA9, NONE | 0x40).abs(0x8D, WARES + 2)
        a.abs(0xAE, SAVX).abs(0x20, INIT_CAVE)
        a.b(0xA9, 2 * CUR["q"][0], 0xA4, 0xEB, 0xC0, CUR["last"]).br(0xD0, "q").b(0xA9, 2 * CUR["q"][1])
        a.label("q").abs(0x8D, 0x0415)
        a.b(0xA2, 0x00).label("rs").b(0x68).abs(0x9D, PRICES).b(0x68).abs(0x9D, WARES).b(0xE8, 0xE0, 0x03)
        a.br(0xD0, "rs").abs(0xAE, SAVX).b(0x60)
        return a
    a = build(space.next_free(rom, "bank1q"))                       # (bank 1's quote run: bank 1 is in)
    a.final()
    a = build(space.next_free(rom, "bank1q"))
    assert space.alloc(rom, "bank1q", a.final()) == a.org
    rom[o:o + 2] = bytes([a.labels["scan"] & 0xFF, a.labels["scan"] >> 8])


def cont(a, mhl, mhh, hpl, hph, tmp) -> None:
    """In stats' CONT (a heart container taken), first: while ACTIVE - in the last room the prize (max HP and HP the
    most), else the price (max HP less a tenth of itself, rounded down; HP at most that); "cn_go" the usual."""
    from .stats import MAX_HP
    if not CUR:
        return
    a.abs(0xAD, ACTIVE).br(0xD0, "cn_a").abs(0x4C, "cn_go")
    a.label("cn_a").b(0xA5, 0xEB, 0xC9, CUR["last"]).br(0xD0, "cn_p")
    a.b(0xA9, MAX_HP & 0xFF).abs(0x8D, mhl).abs(0x8D, hpl).b(0xA9, MAX_HP >> 8).abs(0x8D, mhh).abs(0x8D, hph)
    a.abs(0x4C, "sync")
    # the price: tmp:tmp+1 = max HP / 10 (by subtraction), max HP -= it
    a.label("cn_p").abs(0xAD, mhl).abs(0x8D, tmp).abs(0xAD, mhh).abs(0x8D, tmp + 1)
    a.b(0xA9, 0x00).b(0x48)                                         # (the tenth's low byte on the stack: <= 99)
    a.label("cn_d").abs(0xAD, tmp).b(0x38, 0xE9, 10).abs(0x8D, tmp).abs(0xAD, tmp + 1).b(0xE9, 0x00)
    a.br(0x90, "cn_e").abs(0x8D, tmp + 1).b(0x68, 0x18, 0x69, 0x01, 0x48).br(0x90, "cn_d")
    a.label("cn_e").b(0x68).abs(0x8D, tmp).abs(0xAD, mhl).b(0x38).abs(0xED, tmp).abs(0x8D, mhl)
    a.br(0xB0, "cn_h").abs(0xCE, mhh)
    a.label("cn_h").abs(0x20, "hpcap").abs(0x4C, "sync")
    a.label("cn_go").abs(0xEE, memory(CUR["count_cell"])).br(0xD0, "cn_c").abs(0xCE, memory(CUR["count_cell"]))
    a.label("cn_c")


REGEN = 10                              # HP back every room or screen, once owned
HEART_TILE = 0xF2                       # (the HUD's heart, background tile $F2)


def owned(a, no: str) -> None:
    """Branch to `no` unless the prize is had (its room's taken bit in the grid's memory). A lost."""
    a.abs(0xAD, memory(CUR["last"])).b(0x29, 0x10).br(0xF0, no)


def regen(a) -> None:
    """In stats' DRAW at a room or screen change: HP + REGEN once owned."""
    if not CUR:
        return
    owned(a, "bn_rg")
    a.b(0xA9, REGEN).abs(0x20, "hpadd").abs(0x20, "sync")
    a.label("bn_rg")


def hud(a) -> None:
    """In stats' HP row, after max HP: the heart once owned."""
    if not CUR:
        return
    owned(a, "bn_hd")
    a.b(0xA9, HEART_TILE).abs(0x20, "putc")
    a.label("bn_hd")


def show(a) -> None:
    """In stats' DRAW: on the dock's screen, NEED heart containers taken and the prize not had - the heart on the
    dock (the screen's room item, shown)."""
    if not CUR:
        return
    a.b(0xA5, 0x10).br(0xD0, "bn_sx").b(0xA5, 0xEB, 0xC9, DOCK).br(0xD0, "bn_sx")
    # (back out: Link set down on the sand once the screen is in play)
    a.abs(0xAD, LEFT).br(0xF0, "bn_sl").b(0xA5, 0x12, 0xC9, 0x05).br(0xD0, "bn_sl")
    a.b(0xA9, SHORE_X, 0x85, 0x70, 0xA9, SHORE_Y, 0x85, 0x84, 0xA9, 0x00).abs(0x8D, LEFT)
    a.label("bn_sl").b(0xA5, 0xBF).br(0xF0, "bn_sx")
    a.abs(0xAD, memory(CUR["count_cell"])).b(0xC9, NEED).br(0x90, "bn_sx")
    a.abs(0xAD, memory(CUR["last"])).b(0x29, 0x10).br(0xD0, "bn_sx")
    a.b(0xA9, HEART, 0x85, 0xAB, 0xA9, DOCK_X, 0x85, 0x83, 0xA9, DOCK_Y, 0x85, 0x97, 0xA9, 0x00, 0x85, 0xBF)
    a.label("bn_sx")


def catch(a) -> None:
    """In z1rpg.upgrade's RCATCH, touched (X the slot): the dock's heart - the way in (as the overworld's level
    door: bank 5 $B49F-$B461), not taken (back with X + $80)."""
    if not CUR:
        return
    a.b(0xE0, 0x13).br(0xD0, "bn_cx").b(0xA5, 0x10).br(0xD0, "bn_cx").b(0xA5, 0xEB, 0xC9, DOCK).br(0xD0, "bn_cx")
    a.b(0xA5, 0xAB, 0xC9, HEART).br(0xD0, "bn_cx")
    a.b(0xA9, 0x01).abs(0x8D, ACTIVE).b(0xA9, HOST, 0x85, 0x10, 0xA9, DOCK).abs(0x8D, 0x0526)
    a.b(0xA9, 0x02, 0x85, 0x5B, 0xA5, 0xFE, 0x29, 0xFE, 0x85, 0xFE, 0xA9, 0xFF, 0x85, 0xBF, 0xA9, 0x00)
    for z in (0x13, 0x11, 0x0F, 0xAC, 0xC0, 0xD3):
        a.b(0x85, z)
    a.abs(0x8D, 0x04F0).b(0xA9, 0x10, 0x85, 0x12)
    a.b(0x8A, 0x09, 0x80).abs(0x4C, "rc_r")
    a.label("bn_cx")


def shop_words(a) -> None:
    """In z1rpg.trade's TCAVE (past the trades): a shop selling a heart container says the muggers' words."""
    if not CUR or not CUR.get("shops"):
        return
    from .trade import PERSON0
    for d in sorted(set(CUR["shops"])):
        a.abs(0xAD, 0x0350).b(0xC9, PERSON0 + d - 0x10).br(0xD0, f"bn_s{d}")
        a.b(0xA9, 2 * CUR["q"][0]).abs(0x8D, 0x0415).abs(0x4C, "tc_x")
        a.label(f"bn_s{d}")
