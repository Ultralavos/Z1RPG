"""Build Z1RPG from a clean Legend of Zelda (USA) ROM.

    python -m z1rpg.build zelda.nes z1rpg.nes [--ips z1rpg.ips]
"""
import argparse
import sys

from . import VERSION, rom as R, space, save, levels, stats, gate


def build(src: bytes, layout: dict = None) -> bytes:
    R.version(src)
    out = R.expand(src)
    space.reset(out)
    g = gate.Gate()
    code = stats.build(out, g)              # bank 8's routines (registered in g)
    save.apply(out, g)
    gate.install(out, g, code)
    stats.hooks(out, g)
    levels.apply(out, layout)
    return bytes(R.finish(out))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=f"Z1RPG {VERSION}")
    p.add_argument("rom")
    p.add_argument("out")
    p.add_argument("--ips")
    a = p.parse_args(argv)
    src = open(a.rom, "rb").read()
    out = build(src)
    open(a.out, "wb").write(out)
    if a.ips:
        open(a.ips, "wb").write(R.make_ips(src, out))
    print(f"Z1RPG {VERSION}: {a.out} ({R.version(src)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
