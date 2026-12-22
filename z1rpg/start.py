"""(owner 2026-12-20) The start screen flag ("start", ZORA's C04): vanilla (H8), easy (one of ZORA's 51 start
screens), full (one of its 90) or wood (the wood sword cave's screen; one where Link can't start: the screen below).

The Gambitomizer's start screen pass (gambit.overworld: pick_start's lists and rows, set_start's write - the start
screen's monsters change places with H8's, then it has none), with one rule of Z1RPG's own: Link starts only where he
walks to H8 and back on foot, so the logic's walk from the start (z1rpg.rando, gambit.majors' Overworld) is the same
from either and every seed's check stands. A wood sword cave on land cut off from H8 (the overworld shuffle's): the
screen below if that one is H8's land, else H8. Done to the final game, last (after the enemy shuffle).
"""
import random

STARTS = ("vanilla", "easy", "full", "wood", "anyroad")
MAZES = (0x1B, 0x61)                    # (the Lost Hills and the Lost Woods: their walk loops back)


def pick(h: bytes, start: str, seed: int) -> tuple:
    """(screen, row) for the option, from the hybrid ROM (z1rpg.rando.hybrid: the built game's overworld)."""
    from gambit import overworld as O
    if start == "vanilla":
        return O.H8, 8
    w = O.walk(h)
    home = O.start_node(w, O.H8, 8)
    land = O.reach(w, home)

    def row(s):
        r = O.start_row(h, s, w, {home})        # (he walks off the screen and to H8 from it ...)
        if r is None:
            return None
        node = O.start_node(w, s, r)
        return r if node in land else None      # (... and from H8 to it)
    if start == "wood":
        wood = O.wood_sword_screen(h, 1)
        for t in ((wood + 16,) if wood in O.REDIRECTED else (wood, wood + 16)):
            if t < 128 and row(t) is not None:
                return t, row(t)
        return O.H8, 8
    pool = [s for s in (O.START_SCREENS if start in ("easy",) else O.FULL_START_SCREENS)
            if s not in MAZES and (h[O.A + s] >> 4 or s == O.H8) and row(s) is not None]
    rows = {s: row(s) for s in pool}
    rows.update(road_starts(h, w, home, land))  # (0.239, owner 2026-12-22: E6 / C16 with an any road)
    if start == "anyroad":                      # (0.239, owner 2026-12-22: one of the any roads' screens full allows)
        roads = {s for s in range(128) if h[O.F + s] >> 6 in (0, 1) and h[O.B + s] >> 2 == ANY_ROAD}
        rows = {s: r for s, r in rows.items() if s in roads}
        if not rows:
            return O.H8, 8
    pool = sorted(rows)
    s = random.Random(f"z1rpg-start-{seed}").choice(pool)
    return s, rows[s]


# (0.239, owner 2026-12-22) E6 and C16 (ZORA's lists leave them out) join easy and full when an any road is there: Link
# starts beside it and walks into it with nothing (an open door, a gravestone or an Armos), and through it comes out on
# the other three's screens (whatever their ways in want) - from at least one of them he walks to H8. So all the
# logic's walk from H8 reaches is his from the start: every seed's check stands (the start's screen holds nothing but
# that any road). "anyroad" (owner 2026-12-22): the start one of the any roads' screens full allows, these two too.
ROAD_STARTS = (0x45, 0x2F)              # (E6, C16)
ANY_ROAD = 0x14


def road_starts(h: bytes, w, home, land) -> dict:
    """{screen: row} of E6 / C16 where Link can start (none without an any road there)."""
    from gambit import overworld as O
    dest = lambda s: h[O.B + s] >> 2
    shown = lambda s: h[O.F + s] >> 6 in (0, 1)
    roads = [s for s in range(128) if shown(s) and dest(s) == ANY_ROAD]
    out = {}
    for s in ROAD_STARTS:
        if s not in roads:
            continue
        door = O.entrance_nodes(h, w, s)
        if not door:
            continue
        back = False                            # (owner 2026-12-22: out of an any road onto its screen whatever its
        for t in roads:                         #  way in wants - a bomb wall, a bush: he walks to H8 from there)
            if t != s and any(home in O.reach(w, n) for n in exit_nodes(h, w, t)):
                back = True
                break
        if not back:
            continue
        rg = w["regions"][s]
        want = O.START_ROWS.get(s, 8)
        for row in sorted(range(3, 14), key=lambda r: (abs(r - want), r)):
            r = rg.positions.get((2 * (row - 3) + 1, O.START_COLUMN))
            if r is not None and O.reach(w, (s, r)) & door:
                out[s] = row
                break
    return out


def apply(out: bytearray, src: bytes, start: str, seed: int) -> int:
    """The start screen into the built game; returns it."""
    if start in (None, "vanilla"):
        return 0x77
    from gambit import overworld as O
    from . import rando
    s, r = pick(rando.hybrid(src, bytes(out)), start, seed)
    O.set_start(out, s, r)
    return s


def screen(out: bytes) -> int:
    """The built game's start screen."""
    from gambit import overworld as O
    return out[O.START_SCREEN]


def exit_nodes(h: bytes, w, t: int) -> set:
    """The (screen, region)s beside the screen's way in - where Link comes out of its cave, whatever it wants going in."""
    from gambit import overworld as O
    rg = w["regions"][t]
    lay = O.layout(h, t)
    kinds = (O.SQ_OPEN, O.SQ_GRAVE, O.SQ_BOMB, O.SQ_TREE, O.SQ_ROCK, O.SQ_STAIRS, O.SQ_ARMOS)
    out = set()
    for c, squares in enumerate(lay):
        for r, sq in enumerate(squares):
            if sq in kinds:
                for dr in range(2 * r - 1, 2 * r + 4):
                    for dc in range(2 * c - 2, 2 * c + 3):
                        if (dr, dc) in rg.positions:
                            out.add((t, rg.positions[(dr, dc)]))
    return out
