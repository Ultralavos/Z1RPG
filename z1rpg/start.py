"""(owner 2026-12-20) The start screen flag ("start", ZORA's C04): vanilla (H8), easy (one of ZORA's 51 start
screens), full (one of its 90) or wood (the wood sword cave's screen; one where Link can't start: the screen below).

The Gambitomizer's start screen pass (gambit.overworld: pick_start's lists and rows, set_start's write - the start
screen's monsters change places with H8's, then it has none), with one rule of Z1RPG's own: Link starts only where he
walks to H8 and back on foot, so the logic's walk from the start (z1rpg.rando, gambit.majors' Overworld) is the same
from either and every seed's check stands. A wood sword cave on land cut off from H8 (the overworld shuffle's): the
screen below if that one is H8's land, else H8. Done to the final game, last (after the enemy shuffle).
"""
import random

STARTS = ("vanilla", "easy", "full", "wood")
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
    pool = [s for s in (O.START_SCREENS if start == "easy" else O.FULL_START_SCREENS)
            if s not in MAZES and (h[O.A + s] >> 4 or s == O.H8) and row(s) is not None]
    s = random.Random(f"z1rpg-start-{seed}").choice(pool)
    return s, row(s)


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
