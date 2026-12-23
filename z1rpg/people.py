"""Shuffle bomb upgrade men and Shuffle hungry Goriya (owner 2026-12-19): the levels' people trade rooms.

Bomb upgrade men ("bombmen": no / yes / random): two rolls of levels 1-8. A rolled level that has a bomb man keeps
him; each bomb man left takes the place of an old man of a rolled level, the old man his (the same level rolled twice:
two bomb men there). A level with one person's room (an old man's or a bomb man's) can't be rolled twice.

Hungry Goriya ("goriya": no / yes / random): one roll of levels 1-9 for each hungry Goriya (the first quest's logic
one, the second's two), the same way: a rolled level with one keeps it, else it takes an old man's room (Level 9:
the hint man's or the mugger's, never the guardian's) and the old man its - there a stat old man (Level 9's man too).
In a level whose monster pictures have no Goriya it's a hungry something else (its first sprite tile, the level's
pictures': HUNGRY_TILES - put in WRAM's frame heap in the level, z1rpg.mapcomp's refresh).

The rooms are the content's (the logic's quest, before any room shuffle): the person's monster byte and the room's
layout byte travel together (ZORA's Shuffle Hungry Goriya). The stat old men follow (statmen's list, in the same
order: a man keeps his boosts), the bomb men's levels get the bomb man's routine (bank 1 $8A23), and a stat old man
in a hungry Goriya's old room doesn't hold Link back north (taken from, he is gone: rando.PASS_PEOPLE).
"""



BOMB = {"1Q": ((5, 0x17), (7, 0x48)), "2Q": ((5, 0x4E), (7, 0x6B))}
GORIYA = {"1Q": ((7, 0x28),), "2Q": ((2, 0x25), (7, 0x2F))}
HINTS9 = {"1Q": ((9, 0x02), (9, 0x06), (9, 0x43), (9, 0x66)), "2Q": ((9, 0x13),)}
BOMB_ROUTINE = 0x8A23                   # bank 1: levels 1, 2, 5 and 7's person routine (the bomb man's, type $4F)
GORIYA_SLOT = 0x37                      # the draw's object slot (the hungry Goriya $36, + 1)
# (ZORA's PS-GRUM-03) each monster picture set's first tiles for a hungry one: A the Goriya's ($B0) and the set's
# others, B and C theirs
HUNGRY_TILES = {"A": (0xB0, 0xA0, 0xA8, 0xAC), "B": (0xA4, 0xB0), "C": (0xB4,)}
HEAP_TILE = 0x7613 + 171               # WRAM: ObjAnimFrameHeap + 171 (ZORA's GORIYA_TILE_INDEX) - the draw reads it
VANILLA_TILE = 0xB0


def stat_list(q: str) -> list:
    from . import statmen, secondq
    from .dshuffle import HIDDEN
    return list(secondq.SLOTS) if q == "2Q" else list(statmen.CANDIDATES) + [HIDDEN]


GROUPS = ((1, 2, 5, 7), (3, 4, 6, 8))     # (levels sharing a person-words table by type: bank 1 $8A1B / $8A61)


def _same_group(lv, n) -> list:
    """Every room with a person in the levels that read the same words table as level n."""
    g = next((g for g in GROUPS if n in g), (n,))
    return [(m, r.room_num) for m in g for r in lv[m].rooms
            if r.room_num in lv[m].room_nums and r.enemy_info.is_person]


def apply(world, rng, q: str, bombmen: bool, goriya: bool, muggers: list) -> dict:
    """The content's people trade rooms (world's levels, vanilla cells). Returns {"stat": each stat old man's room
    (stat_list's order, then the new ones), "bomb": the bomb men's rooms, "goriya": the hungry Goriyas', "muggers":
    those still muggers, "pass": the stat old men Link walks past, "moves": [(what, from, to)] for the spoiler}."""
    from zora.model.enums import RoomType
    lv = {L.level_num: L for L in world.levels}
    room = lambda p: lv[p[0]].block.room(p[1])
    mug = {(n, c) for n, c, _, _ in muggers}
    # original room -> where that man is now (RPG off: only the game's own old men - z1rpg.secondq's new ones
    # aren't there)
    stat = {p: p for p in stat_list(q) if p not in mug and room(p).enemy_info.is_person}
    bombs, gors = list(BOMB[q]), list(GORIYA[q])
    out = {"pass": [], "moves": [], "extra": [], "left9": []}
    guard = lv[9].entrance_room - 16

    def swap(a, b):
        ra, rb = room(a), room(b)
        ra.enemy_info, rb.enemy_info = rb.enemy_info, ra.enemy_info
        if ra.enemy_info.is_person != rb.enemy_info.is_person:     # (the person flag: the layout byte's)
            # (0.221) the room the person left takes the other's layout - unless that one lets Link through only
            # some of its sides (a chute, a T room: its doors were never laid out for it - Static Scenery seed 555's
            # Level 3 lost two rooms): then both keep the person's open one
            to_old = ra if rb.enemy_info.is_person else rb          # (the room the person left)
            new = rb if to_old is ra else ra
            if new.room_type in (RoomType.HORIZONTAL_CHUTE_ROOM, RoomType.VERTICAL_CHUTE_ROOM, RoomType.T_ROOM):
                new.layout_info = to_old.layout_info
            else:
                ra.layout_info, rb.layout_info = rb.layout_info, ra.layout_info

    from . import secondq
    # (the test branch, owner 2026-12-23: 2Q dungeons as they are, gambitomize, RPG off - a bomb man trades only with
    # a hint man's spot, a hungry Goriya only with a mugger's or a gambitomize old man's: the game's muggers' spots
    # never a hint man's - he would block the way north)
    only = [None]
    g2 = bool(secondq.GAMBIT) and bool(secondq.FIXED) and q == "2Q"     # (a room shuffle: all move freely)

    def men_in(n):
        return [p for p in stat.values() if p[0] == n and (only[0] is None or p in only[0])]

    def shuffle(pieces, levels, nine=False):
        """Rolls for pieces (rooms): a rolled level with one keeps it, the others take an old man's room there."""
        spots = {n: len(men_in(n)) + sum(p[0] == n for p in pieces) + (len(nine_men()) if nine and n == 9 else 0)
                 for n in levels}
        rolls = []
        for _ in pieces:
            ok = [n for n in levels if spots[n] - rolls.count(n) > 0]
            rolls.append(rng.choice(ok))
        kept = []
        for n in list(rolls):
            p = next((p for p in pieces if p[0] == n and p not in kept), None)
            if p is not None:
                kept.append(p)
                rolls.remove(n)
        left = [p for p in pieces if p not in kept]
        rng.shuffle(left)
        moved = {}
        for p, n in zip(left, rolls):
            if n == 9:
                t = rng.choice(nine_men())
            else:
                t = rng.choice(men_in(n))
            swap(p, t)
            moved[p] = t
            for k, v in stat.items():           # (the old man: to the piece's room)
                if v == t:
                    stat[k] = p
                    break
            else:                               # (Level 9's man: a stat old man now)
                out["extra"].append(p)
                taken9.append(t)
                # (owner 2026-12-23) out of Level 9: words of his own - type $52, whose quote ($1A in levels 1, 2, 5
                # and 7, $1E in 3, 4, 6 and 8) no one else there says (RPG off: one of z1rpg.oldhints' own hints)
                from zora.model.enums import Enemy
                from dataclasses import replace as _rp
                r_ = room(p)
                out["left9"].append(int(r_.enemy_info.enemy))
                if not any(room(x).enemy_info.enemy == Enemy.ELDER_6 for x in _same_group(lv, p[0])):
                    r_.enemy_info = _rp(r_.enemy_info, enemy=Enemy.ELDER_6)
        return moved

    taken9 = []

    def nine_men():
        return [p for p in HINTS9[q] if p != (9, guard) and p not in taken9]

    if g2:
        only[0] = set(secondq.HINT_MEN)
    if bombmen:
        for p, t in shuffle(bombs, range(1, 9)).items():
            bombs[bombs.index(p)] = t
            out["moves"].append(("bomb upgrade man", p, t))
    if g2:
        only[0] = set(secondq.GAMBIT_MEN) | set(secondq.GAMBIT_MUGGERS)
    if goriya:
        for p, t in shuffle(gors, range(1, 9) if g2 else range(1, 10), nine=not g2).items():
            gors[gors.index(p)] = t
            out["moves"].append(("hungry Goriya", p, t))
            out["pass"].append(p)
            if t in mug:                        # (Level 9's mugger: a stat old man in the Goriya's old room)
                from zora.model.enums import RoomAction as A
                from dataclasses import replace
                room(t).secret_info = replace(room(t).secret_info, trigger=A.NONE)
                muggers = [m for m in muggers if (m[0], m[1]) != t]
    out["stat"] = [stat.get(p, None) for p in stat_list(q)] + out["extra"]
    out["bomb"], out["goriya"], out["muggers"] = bombs, gors, muggers
    return out


CUR = {}                                # the build's hungry Goriyas' tiles (level -> first tile): refresh's


def refresh(a) -> None:
    """In z1rpg.mapcomp's refresh (stats' DRAW, bank 8; every other call): the frame heap's hungry Goriya tile (WRAM
    $76BE, its frame list's first - the rupee boss's too, as ZORA's) the level's ($10). Y free."""
    if not CUR:
        return
    a.b(0xA4, 0x10).abs(0xB9, "hg_t").abs(0x8D, HEAP_TILE).abs(0x4C, "hg_x")
    a.label("hg_t").b(*[CUR.get(n, 0xB0) for n in range(10)])
    a.label("hg_x")


def tiles_for(sprites: dict, gors: list, rng) -> dict:
    """Each hungry Goriya's level: its first tile from its level's pictures."""
    out = {}
    for n, _c in gors:
        opts = HUNGRY_TILES.get(sprites.get(n, "A"), HUNGRY_TILES["A"])
        out[n] = opts[0] if sprites.get(n, "A") == "A" else opts[rng.randrange(len(opts))]
    return out


def spoiler(moves) -> str:
    return "".join(f"\n  {what[0].upper() + what[1:]}: Level {a[0]} room ${a[1]:02X} -> Level {b[0]} room ${b[1]:02X}"
                   for what, a, b in moves)


BOMB_LEVELS_VANILLA = (1, 2, 5, 7)
UPDATE_AT = 0x8AD9                      # bank 1: the person's frame routine - levels 1, 2, 5 and 7 to the bomb man's
UPDATE_OLD = bytes.fromhex("a510c9039008c905f004c907d0034c118b")   # (LDA $10 / the four levels / JMP $8B11)


def bomb_update(rom, levels) -> None:
    """(0.222, owner 2026-12-22 - Static Scenery seed 555: Level 3's bomb man said his line, no rupee) The game sends
    a person's every frame to the bomb man's handling ($8B11: the rupee and price) only in levels 1, 2, 5 and 7 - a
    bomb man moved elsewhere showed nothing to buy. Now a table of the levels (levels: those whose people the bomb
    man's routine starts - the game's four and where the shuffle put one)."""
    from . import rom as R, space
    from .asm import Asm
    if rom[R.off(1, UPDATE_AT)] == 0x20:        # (done already: z1rpg.statmen's call, then the build's)
        return
    tbl = bytes(1 if lv in levels else 0 for lv in range(10))
    at = space.alloc(rom, "bank1", tbl)
    a = Asm(space.next_free(rom, "bank1"))      # (TYA/PHA - Y kept; the level's byte's bit 0 to carry)
    a.b(0x98, 0x48, 0xA4, 0x10).abs(0xB9, at).b(0x4A, 0x68, 0xA8, 0x60)
    code = a.final()
    chk = space.alloc(rom, "bank1", code)
    new = bytes([0x20, chk & 0xFF, chk >> 8, 0x90, 0x0C, 0x4C, 0x11, 0x8B]) + b"\xea" * 9
    R.patch(rom, 1, UPDATE_AT, UPDATE_OLD, new, "people: the bomb man's frame routine")
