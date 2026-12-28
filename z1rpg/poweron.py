"""Power-on: the stack page's bottom cleared (0.245, owner 2026-12-25: Link moved strangely at the start).

The game's own clear at power-on (bank 5 $B4E8 ClearRam, from the fixed bank's init with bank 5 in) zeroes $0000-$00EF
and $0300-$07FE only; Z1RPG's RAM at $0140-$019F (the stack never comes below $01A0) began as whatever the console
held - an emulator's zeroes, garbage on hardware and many emulators (the shrines' flag, the HUD's, the low HP beep's...).
The init's call -> CLR (bank 5): its call as it was (ClearRam, or z1rpg.save's boot), then $0110-$019F zeroed (the Mercury Boots: $0111-$0115).
"""
from . import rom as R, space
from .asm import Asm

FIRST, LAST = 0x0110, 0x019F                 # (from $0110: relics' Mercury Boots at $0111-$0115)
INIT = bytes.fromhex("a90520acff20acb420")      # (fixed bank) LDA #5 / JSR SwitchBank / JSR $B4AC / JSR (ClearRam)


def apply(rom: bytearray) -> None:
    c = R.find(rom, 7, INIT, "poweron: the game's init")
    at = R.off(7, c) + len(INIT)
    prev = rom[at] | rom[at + 1] << 8
    space.resume(rom, "bank5")                  # (a finished ROM's copy: past what is written)
    org = space.next_free(rom, "bank5")
    a = Asm(org)
    a.label("CLR").abs(0x20, prev).b(0xA9, 0x00, 0xA2, LAST - FIRST)
    a.label("cl_l").abs(0x9D, FIRST).b(0xCA).br(0xD0, "cl_l").abs(0x8D, FIRST).b(0x60)
    assert space.alloc(rom, "bank5", a.final()) == org
    R.patch(rom, 7, c + len(INIT), bytes([prev & 0xFF, prev >> 8]), bytes([org & 0xFF, org >> 8]),
            "poweron: the stack page's bottom")
    hi = R.HEADER + 15 * R.BANK_SIZE + (c + len(INIT) - 0xC000)     # (an expanded ROM: the fixed bank's copy as
    if len(rom) >= R.HEADER + 16 * R.BANK_SIZE:                     #  bank 15, made before this)
        rom[hi:hi + 2] = bytes([org & 0xFF, org >> 8])
