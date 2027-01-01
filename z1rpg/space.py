"""The build's one map of the room it uses in the ROM. Every region is $FF in both clean ROMs (checked when first
used); a region belongs to one purpose, and nothing is placed anywhere else.

  bank 1 $9EC4-$9FFF (316 bytes)   "bank1": bank 1's free run (z1rpg.statmen's old men)
  bank 1 $B751-$B76F (31 bytes)    "wram1": copied to WRAM $7EE1-$7EFF at power-on (code run with any bank in)
  bank 1 $B870-$BF4F (1760 bytes)  "bank1q": past the game's WRAM copy of bank 1 (z1rpg.quotes: the words, their table)
  bank 1 $8CAE-$8CFF (82 bytes)    "bank1b": free in bank 1's code (z1rpg.statmen's tables; then "bank1q", "bank1")
  bank 5 $B8A0-$BF4F (1712 bytes)  "bank5": code run with bank 5 in (z1rpg.roomext: a room's item)
  bank 5 $AC2A-$AFFF (982 bytes)   "bank5b": the test branch's Mercury Boots when "bank5" is short
  bank 2 $B100-$BF2E (3631 bytes)  "bank2": the file menus' and the save's code (z1rpg.save)
  bank 4 $B480-$BEFF (2688 bytes)  "bank4": code run with bank 4 in (z1rpg.enemies' health at a spawn)
  bank 6 $AE00-$BF2E (4399 bytes)  "bank6": code run with bank 6 in (the level loads)
  bank 7 $FF43-$FF4F, $FFC0-$FFEA, $ED94-$ED9F, $FAE4-$FAEF, $EB2A-$EB2F  "fixed1", "fixed2": the fixed bank's (z1rpg.banksafe: bank-safe stubs)
  banks 8-14 $8000-$BF4F           the 256 KB build's new banks (z1rpg.rom; bank 8: the gate's routines)
"""
from . import rom as R

REGIONS = {
    "bank1": (1, 0x9EC4, 0xA000),
    "bank1q": (1, 0xB870, 0xBF50),
    "bank1b": (1, 0x8CAE, 0x8D00),      # (0.168: a free run in bank 1's code - z1rpg.statmen's tables)
    "bank1d": (1, 0xA423, 0xA500),      # (0.236: $FF fill before $A500's code, both PRGs - z1rpg.shopquote)
    "wram1": (1, 0xB751, 0xB770),       # (bank 1's tail inside the game's WRAM copy: $7EE1-$7EFF, any bank in)
    "wram2": (1, 0xB770, 0xB86F),       # (RPG off only - z1rpg.mapv: the power-on copy made to run to $7FFF: WRAM
                                        #  $7F00-$7FFE, any bank in)
    "bank2": (2, 0xB100, 0xBF2F),
    "bank5": (5, 0xB8A0, 0xBF50),
    "bank5b": (5, 0xAC2A, 0xB000),      # (the test branch: $FF fill in both PRGs, the Gambitomizer's bank5b and stubs -
                                        #  z1rpg.relics' Mercury Boots when "bank5" is short)
    "bank4": (4, 0xB480, 0xBF00),
    "bank4b": (4, 0xA895, 0xA8C0),     # (the test branch: bank 4's other $FF runs, both PRGs - the Gambitomizer's
    "bank4c": (4, 0x9B01, 0x9B20),     #  gambit.space bank4b-f; z1rpg.relics' effects when "bank4" is short)
    "bank4d": (4, 0x9087, 0x90A0),
    "bank4e": (4, 0xAFBA, 0xAFF5),
    "bank4f": (4, 0xB46F, 0xB480),
    "bank6": (6, 0xAE00, 0xBF2F),       # (bank 6's free run past what the builds write: code run with bank 6 in)
    "fixed1": (7, 0xFF43, 0xFF50),      # (the fixed bank's free runs: z1rpg.banksafe's stubs. 0.283, owner 2026-12-31
                                        #  bug: leaving the lake's screen after the recorder drained it froze the game -
                                        #  $FF42 is the $FF of the drain's JMP $FF0A, not free)
    "fixed2": (7, 0xFFC0, 0xFFEB),
    "fixed3": (7, 0xED94, 0xEDA0),      # (padding between routines in both PRGs)
    "fixed4": (7, 0xFAE4, 0xFAF0),
    "fixed5": (7, 0xEB2A, 0xEB30),      # (0.283: past a JMP $A121, both PRGs - z1rpg.banksafe's DH tail)
    **{f"bank{b}": (b, 0x8000, 0xBF50) for b in range(8, 15)},
}
_next = {}


def reset(rom) -> None:
    """A new ROM to fill: forget what was allocated in one before at the same address."""
    for k in [k for k in _next if k[0] == id(rom)]:
        del _next[k]


def next_free(rom, region: str) -> int:
    return _next.get((id(rom), region), REGIONS[region][1])


def resume(rom, region: str) -> None:
    """(0.204) A finished ROM's copy (a new object): the region's next free byte past what is already written."""
    bank, lo, hi = REGIONS[region]
    o = R.off(bank, lo)
    used = [i for i, x in enumerate(rom[o:o + hi - lo]) if x != 0xFF]
    # (owner 2026-12-27 bug: Select swap froze the game) code written last can end in $FF bytes - a JMP $FFxx's high
    # byte (z1rpg.player's Select swap): two bytes' gap past the last non-$FF one
    _next[(id(rom), region)] = lo + (used[-1] + 3 if used else 0)


def alloc(rom: bytearray, region: str, data: bytes) -> int:
    """Put data in the region's next free bytes (checked $FF); its CPU address."""
    bank, lo, hi = REGIONS[region]
    at = next_free(rom, region)
    if at + len(data) > hi:
        raise ValueError(f"{region}: no room for {len(data)} bytes ({hi - at} left)")
    o = R.off(bank, at)
    if any(x != 0xFF for x in rom[o:o + len(data)]):
        raise ValueError(f"{region}: {at:#x} is not free")
    rom[o:o + len(data)] = bytes(data)
    _next[(id(rom), region)] = at + len(data)
    return at


def left(rom, region: str) -> int:
    return REGIONS[region][2] - next_free(rom, region)
