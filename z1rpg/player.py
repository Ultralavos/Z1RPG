"""Player options (owner 2026-12-14, the Gambitomizer's: gambit.player): choices that don't change the seed's game,
only how it looks and plays for this player. The build's --player; the page's Player tab.

  noflash        the bomb's grey flash, the Triforce of Power's flash, the ending's flashing colors and a level's
                 end flash off (ZORA's reduce flashing)
  ctrl1          the item screen's Up + A (Continue / Save / Retry) on controller 1, not 2 (bank 5 $80DA reads
                 $FA, controller 1's held buttons, for $FB)
  selectswap     Select moves the B item to the next one Link can use (the item screen's own cursor routine,
                 bank 5 $B7C8, silently: z1rpg.quest's stops included), instead of pausing (bank 7 $EC3C); the bank
                 that was in comes back after (z1rpg.banksafe's lesson: WRAM code runs next)
  nobeep         (owner 2026-12-21) no low-health beep (RPG on: at 5% of max HP; off: a heart or less): its ORA #$40
                 into $0604 an ORA #$00
  tunic=AA,BB,CC Link's tunic with no ring, the blue ring and the red ring (NES colors; both copies of the table)
  levelword=WORD (owner 2026-12-20) the word over the minimap in place of LEVEL: four to six letters, the number
                 always in its own column - six letters start a column left, four leave a blank before the dash
                 (the game's own record, bank 6 $9D07, and z1rpg.counter's)

Custom graphics (a ROM whose only changes are its pictures and Link's colors: z1rpg.rom.custom) need no option:
the build takes the ROM as it is."""
from . import rom as R, space
from .asm import Asm

FLASH = ((0x06A5B, "85fe", "eaea"), (0x061A3, "8414", "eaea"), (0x0AA2F, "0f12162a", "0f0f0f0f"),
         (0x16895, "8414", "eaea"))
CTRL1 = (0x140EA, "a5fb", "a5fa")
PAUSE = 0xEC3C                          # bank 7: LDA $E0 / EOR #1 / STA $E0 / BNE / LDA #$0F / STA $4015
PAUSE_BYTES = bytes.fromhex("a5e0490185e0d005a90f8d1540")
CURSOR, SWITCH, BANK_NO = 0xB7C8, 0xFFAC, 0xBFD2    # (BANK_NO: every switchable bank's own number, z1rpg.gate)
OPTIONS = ("noflash", "ctrl1", "selectswap", "nobeep")
BEEP = bytes.fromhex("ad040609408d0406a510")   # (fixed bank: LDA $0604 / ORA #$40 / STA $0604 - the beep's sound)
TUNIC_DEFAULT = (0x29, 0x32, 0x16)


def _swap(rom, at, old, new):
    old, new = bytes.fromhex(old), bytes.fromhex(new)
    R.expect(rom, at, old, hex(at))
    rom[at:at + len(new)] = new


LEVEL_RECORD = 0x9D07                   # bank 6: the game's "LEVEL-" (20 42 07: its six tiles, then the number)
LETTER = {**{chr(65 + i): 10 + i for i in range(26)}, " ": 0x24}


def level_word(options) -> str:
    """The levelword option's word (upper case, 4-6 letters), else LEVEL."""
    for o in options or ():
        if o.startswith("levelword="):
            w = o[10:].strip().upper()
            if 4 <= len(w) <= 6 and all("A" <= c <= "Z" for c in w):
                return w
    return "LEVEL"


def level_tiles(word: str) -> bytes:
    """The tiles before the dash, as they stand left of it: four letters and a blank, five, or six (a column left)."""
    return bytes(LETTER[c] for c in (word + " " if len(word) == 4 else word))


def parse(options) -> tuple:
    """(flags, tunic colors or None) from a list like ["noflash", "tunic=29,32,16"]."""
    flags, tunic = set(), None
    for o in options or ():
        if o.startswith("levelword="):
            continue
        if o.startswith("tunic="):
            tunic = tuple(int(c, 16) for c in o[6:].split(","))
            assert len(tunic) == 3 and all(0 <= c < 0x40 for c in tunic), o
        else:
            assert o in OPTIONS, o
            flags.add(o)
    return flags, tunic


def apply(rom: bytearray, options=()) -> None:
    flags, tunic = parse(options)
    word = level_word(options)
    if word != "LEVEL":                         # (the game's own record: its five letter places - a six-letter
        at = R.off(6, LEVEL_RECORD)             #  word's first is z1rpg.counter's, a column left)
        R.expect(rom, at - 3, bytes.fromhex("204207"), "player: the game's LEVEL- record")
        if rom[at:at + 6] == bytes.fromhex("150e1f0e1562"):      # (RPG on blanks it: z1rpg.counter writes the name)
            rom[at:at + 5] = level_tiles(word)[-5:]
    if tunic:
        for at in R.TUNIC_COPIES:
            rom[at:at + 3] = bytes(tunic)
    if "noflash" in flags:
        for at, old, new in FLASH:
            _swap(rom, at, old, new)
    if "ctrl1" in flags:
        _swap(rom, *CTRL1)
    if "nobeep" in flags:
        c = R.find(rom, 7, BEEP, "player: the low-health beep")
        R.patch(rom, 7, c + 3, bytes.fromhex("0940"), bytes([0x09, 0x00]), "player: the low-health beep")
    if "selectswap" in flags:
        # bank 5: the next B item (the menu's last direction kept), then the caller's bank back: the return address
        # moves up over the pushed bank number, which goes to the bank switch (its RTS returns to the caller)
        a = Asm(space.next_free(rom, "bank5"))
        a.b(0xA5, 0xEF, 0x48).abs(0xAC, 0x0656).b(0xA9, 0x01).abs(0x20, CURSOR).b(0x68, 0x85, 0xEF)
        a.b(0xBA).abs(0xBD, 0x0102).abs(0xBC, 0x0103).abs(0x9D, 0x0103)     # TSX / LDA hi / LDY bank / STA hi up
        a.abs(0xBD, 0x0101).abs(0x9D, 0x0102).b(0xE8, 0x9A, 0x98)          # lo up / INX / TXS / TYA
        a.abs(0x4C, SWITCH)
        sel = space.alloc(rom, "bank5", a.bytes())
        R.expect(rom, R.off(7, PAUSE), PAUSE_BYTES, "the pause toggle")
        new = bytes([0xAD, BANK_NO & 0xFF, BANK_NO >> 8, 0x48, 0xA9, 0x05, 0x20, SWITCH & 0xFF, SWITCH >> 8,
                     0x20, sel & 0xFF, sel >> 8])                          # (its RTS lands on the NOP after: $EC49)
        rom[R.off(7, PAUSE):R.off(7, PAUSE) + len(PAUSE_BYTES)] = new + b"\xEA" * (len(PAUSE_BYTES) - len(new))
