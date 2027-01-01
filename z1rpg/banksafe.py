"""Bank-safe calls from the game's WRAM code (owner 2026-12-14: the old man rooms froze).

The game's WRAM copy of bank 1 (the weapons' hit checks) runs with whatever bank is in: bank 4 while monsters
update, bank 1 in a person's room (the old men's flames). A JSR there into new code living in bank 4 landed in
another bank's bytes. The stubs (the fixed bank's free runs, always mapped): every switchable bank holds its own
number at GATE + 2 (z1rpg.gate's block: LDA #bank); with bank 4 in, JMP to the routine; else the game's own
instructions that the JSR replaced (nothing the new code does matters there).

  fixed2 ($FFC0): B4 (Z set: bank 4 in), BD (a boomerang's hit: LDA #0 / STA $07), CD (0.145: a flame's or bomb's hit - JSR $7C16: CDMG first)
  fixed1 ($FF43): DH (a monster hurt: LDA $0485,X / CMP $07 - that part in fixed5 ($EB2A): 0.283, fixed1 one byte shorter)
"""
from . import space, rom as R
from .asm import Asm
from .gate import GATE


def stubs(rom: bytearray, bdmg: int, cdmg: int, dh: int) -> dict:
    a = Asm(space.next_free(rom, "fixed2"))
    a.label("b4").abs(0xAD, GATE + 2).b(0xC9, 0x04, 0x60)
    a.label("bd").abs(0x20, "b4").br(0xF0, "bdj").b(0xA9, 0x00).br(0xF0, "st")
    a.label("st").b(0x85, 0x07, 0x60)
    a.label("bdj").abs(0x4C, bdmg)
    # (0.145) CD: at a flame's or bomb's hit (its JSR $7C16): bank 4 in, CDMG first (a flame's damage); then the hit
    a.label("cd").abs(0x20, "b4").br(0xD0, "cdo").abs(0x20, cdmg)
    a.label("cdo").abs(0x4C, 0x7C16)
    code = a.final()
    assert space.alloc(rom, "fixed2", code) == a.org
    f = Asm(space.next_free(rom, "fixed5"))
    f.label("f").abs(0xBD, 0x0485).b(0xC5, 0x07, 0x60)
    assert space.alloc(rom, "fixed5", f.final()) == f.org
    b = Asm(space.next_free(rom, "fixed1"))
    b.label("dh").abs(0x20, a.labels["b4"]).br(0xF0, "dj").abs(0x4C, f.labels["f"])
    b.label("dj").abs(0x4C, dh)
    code = b.final()
    assert space.alloc(rom, "fixed1", code) == b.org
    return {"bd": a.labels["bd"], "cd": a.labels["cd"], "dh": b.labels["dh"]}


def apply(rom: bytearray, ab: dict, en: dict) -> None:
    """The three WRAM JSRs (bank 1's copy) into bank 4 go through the stubs instead."""
    st = stubs(rom, ab["bdmg"], ab["cdmg"], en["dh"])
    for key, stub in (("bdmg", st["bd"]), ("cdmg", st["cd"]), ("dh", st["dh"])):
        t = ab.get(key, en.get(key))
        old = bytes([0x20, t & 0xFF, t >> 8])
        lo, hi = R.off(1, 0xA500), R.off(1, 0xBFFF) + 1   # (0.236: past bank1d's run)
        i = bytes(rom).find(old, lo, hi)
        assert i >= 0 and bytes(rom).find(old, i + 1, hi) < 0, f"banksafe: {key}'s JSR"
        rom[i + 1:i + 3] = stub.to_bytes(2, "little")
