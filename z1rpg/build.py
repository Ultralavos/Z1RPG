"""Build Z1RPG from a clean Legend of Zelda (USA) ROM.

    python -m z1rpg.build zelda.nes z1rpg.nes [--seed N] [--ips z1rpg.ips]

The seed decides the randomized parts (so far Link's start: HP 1-16, MP 1-16, STR, INT and DEF 1-5 each). The web page will run this same build.
"""
import argparse
import random
import sys

from . import VERSION, rom as R, space, save, levels, stats, gate, stick, enemies, rods, quest, trade, quotes, abilities, statmen, tweaks, drops, redbomb, counter, roomext, mapcomp


def roll(seed: int) -> dict:
    """The seed's choices (the web build and this one make the same game from the same seed)."""
    rng = random.Random(seed)
    return {"start_hp": rng.randint(1, 16),             # (owner 2026-12-14)
            "str": rng.randint(1, 5), "int": rng.randint(1, 5), "def": rng.randint(1, 5),
            "start_mp": rng.randint(1, 16),
            # (owner 2026-12-14) each level's gains, levels 2-30: HP 4-16, STR 1-4, MP 2-6, INT 1-4, DEF 1-4
            "gains": [(rng.randint(4, 16), rng.randint(1, 4), rng.randint(2, 6), rng.randint(1, 4), rng.randint(1, 4))
                      for _ in range(29)],
            "health": enemies.roll(rng),
            "statmen": statmen.roll(rng),                # (owner 2026-12-14)
            # (owner 2026-12-14) the triforce pieces the white / magical sword caves want
            "sword_pieces": (rng.randint(3, 5), rng.randint(6, 8))}


def build(src: bytes, layout: dict = None, seed: int = 0) -> bytes:
    R.version(src)
    choices = roll(seed)
    out = R.expand(src)
    space.reset(out)
    quotes.reset(out)
    trade.quotes_for(out, choices["sword_pieces"])                               # (the trades' quote numbers: TCAVE's, bank 8)
    g = gate.Gate()
    code = stats.build(out, g, choices["gains"], choices["statmen"]["amounts"])   # bank 8's routines (registered in g)
    sw = R.find(out, 7, bytes.fromhex("a000e00df002a008201579"), "stick: the swing's draw")
    save.apply(out, g, choices, [stick.helpers(sw + 11), quest.helpers2(), mapcomp.helpers3()])
    gate.install(out, g, code)
    stats.hooks(out, g)
    stick.apply(out, g)
    rods.apply(out, g)
    quest.apply(out, stick.helpers(0))
    trade.apply(out, g)
    statmen.apply(out, choices["statmen"])
    quotes.finish(out)
    tweaks.apply(out, choices["sword_pieces"])
    drops.apply(out)
    redbomb.apply(out)
    counter.apply(out)
    roomext.apply(out)
    abilities.apply(out)
    enemies.apply(out, choices["health"])
    levels.apply(out, layout)
    return bytes(R.finish(out))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=f"Z1RPG {VERSION}")
    p.add_argument("rom")
    p.add_argument("out")
    p.add_argument("--ips")
    p.add_argument("--seed", type=int, help="the seed (default: a random one)")
    a = p.parse_args(argv)
    src = open(a.rom, "rb").read()
    seed = a.seed if a.seed is not None else random.randrange(1 << 31)
    out = build(src, seed=seed)
    open(a.out, "wb").write(out)
    if a.ips:
        open(a.ips, "wb").write(R.make_ips(src, out))
    print(f"Z1RPG {VERSION}: {a.out} ({R.version(src)}), seed {seed}: {dict((k, v) for k, v in roll(seed).items() if k not in ('gains', 'health'))}")
    for t, hp in roll(seed)["health"].items():
        if t in enemies.NAMES:
            print(f"  {enemies.NAMES[t]}: {hp} HP")
    return 0


if __name__ == "__main__":
    sys.exit(main())
