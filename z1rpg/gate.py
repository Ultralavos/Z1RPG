"""The gate into bank 8 (as the Gambitomizer's gambit.relics gate): new code lives in bank 8 and is called from code
running with any bank mapped (the WRAM copy of bank 1, the fixed bank, banks 0-6).

Every switchable bank (0-6, 8-14) holds the same block at GATE ($BFD0; free in both clean ROMs), its own number
its only difference:

  GATE  PHA (the argument) / LDA #this bank / PHA / LDA #8 / JSR $FFAC
        -> in bank 8: JSR DISPATCH (X = the routine) / PLA / JSR $FFAC (the caller's bank back)
        -> in the caller's: PLA / RTS

A comes back as the argument, or what the routine stored in its place ($0104 + S inside the routine: ARG). X is
lost (the routine's number); Y is the routine's to keep or not. Usage: LDA #arg / LDX #routine / JSR GATE.
"""
from . import rom as R, space
from .asm import Asm

GATE = 0xBFD0
SWITCH = 0xFFAC                         # the fixed bank's bank switch (A = the bank)
BANKS = list(range(0, 7)) + list(range(8, 15))
ARG = 0x0104                            # inside a routine: LDA/STA ARG,X after TSX


class Gate:
    def __init__(self):
        self.routines = []              # (name, label in bank 8's code)

    def fn(self, name: str) -> int:
        """The routine's number (registered on first use)."""
        if name not in self.routines:
            self.routines.append(name)
        return self.routines.index(name)


def install(rom: bytearray, g: Gate, a: Asm) -> None:
    """The dispatcher and its table into bank 8 (with a, the bank's code, already holding every routine's label);
    the gate block into every switchable bank."""
    d = Asm(space.next_free(rom, "bank8"))
    d.label("dispatch").b(0x8A, 0x0A, 0xAA).abs(0xBD, "tbl1").b(0x48).abs(0xBD, "tbl").b(0x48, 0x60)
    d.label("tbl")
    for name in g.routines:
        t = a.labels[name] - 1
        d.b(t & 0xFF, t >> 8)
    d.label("tbl1").labels["tbl1"] = d.labels["tbl"] + 1
    code = d.final()
    assert space.alloc(rom, "bank8", code) == d.org
    disp = d.labels["dispatch"]
    for b in BANKS:
        blk = bytes([0x48, 0xA9, b, 0x48, 0xA9, 0x08, 0x20, SWITCH & 0xFF, SWITCH >> 8, 0x20, disp & 0xFF, disp >> 8,
                     0x68, 0x20, SWITCH & 0xFF, SWITCH >> 8, 0x68, 0x60])
        o = R.off(b, GATE)
        assert all(x == 0xFF for x in rom[o:o + len(blk)]), f"gate: bank {b} ${GATE:04X} not free"
        rom[o:o + len(blk)] = blk


def call(fn: int) -> bytes:
    """LDX #fn / JSR GATE (A: the argument)."""
    return bytes([0xA2, fn, 0x20, GATE & 0xFF, GATE >> 8])
