"""The trade people (owner 2026-12-14): potion shops become people who want a quest item, one at a time.

The first: the potion shop on screen $64 (G5: a forest cave, open) becomes the letter cave's kind (dest $18: an old man,
one ware, gone once it is taken - the screen's own taken bit). Entering (InitCave, bank 1 $862F: LDA $03 / ASL /
ROL / ROL, the cave's flags - LDX #TCAVE / JSR GATE; TCAVE does them): his words are "BRING ME A BROOM AND I'LL
GIVE YOU THE FIRE ROD." (spare quote $1A - no one says it - its words in bank 1's free run $9EC4) and no ware,
or the Fire Rod (the wand's item, $10: taken on the overworld it is the Fire Rod, z1rpg.stick's TAKE) once traded.
B pressed there with the broom in use (stats' DRAW: z1rpg.quest's slot, QSEL 2) takes the broom (QOWN bit 2) and
marks the trade (QOWN bit 7, saved); the Fire Rod appears in the middle place for Link to grab.
"""
from . import rom as R
from .gate import GATE, ARG
from .quest import QOWN, BAIT_SLOT
from .stats import QSEL

SCREEN = 0x64
DEST = 0x18                             # the letter cave's: an old man, one ware, taken once
LEVEL_BLOCK_DEST = 0x8480               # bank 6: the overworld screens' cave dest (bits 2-7)
QUOTE = 0x1A
QUOTES = 0x8000                         # bank 1: the quotes' pointers
WORDS_AT = 0x9EC4                       # bank 1's free run
WARE_MID, NONE, ROD_ITEM = 0x0423, 0x3F, 0x10
BROOM_BIT, TRADED_BIT = 0x04, 0x80
WANT = 2                                # the broom (z1rpg.quest's item number)
REWARD = "FIRE ROD"
CHARS = {**{str(d): d for d in range(10)}, **{chr(65 + i): 10 + i for i in range(26)}, " ": 0x24, ",": 0x28,
         "!": 0x29, "'": 0x2A, ".": 0x2C, "?": 0x2E, "-": 0x2F}


def words(rows) -> bytes:
    """The game's quote text: each row centred in 24 ($25 skips), line ends $80 / $40, the last $C0."""
    out = []
    for k, row in enumerate(rows):
        line = [0x25] * ((24 - len(row)) // 2) + [CHARS[c] for c in row]
        line[-1] |= 0xC0 if k == len(rows) - 1 else (0x80 if k == 0 else 0x40)
        out += line
    return bytes(out)


TEXT = ["BRING ME A BROOM AND", "I'LL GIVE YOU THE", REWARD + "."]


def routines(a) -> None:
    """Bank 8: TCAVE (the cave's start) and trade(...) for DRAW."""
    a.label("TCAVE").b(0xA5, 0x10).br(0xD0, "tc_x").b(0xA5, 0xEB, 0xC9, SCREEN).br(0xD0, "tc_x")
    a.b(0xA9, 2 * QUOTE).abs(0x8D, 0x0415)
    a.b(0xA0, NONE).abs(0xAD, QOWN).br(0x10, "tc_w").b(0xA0, ROD_ITEM)
    a.label("tc_w").abs(0x8C, WARE_MID)
    a.label("tc_x").b(0xA5, 0x03, 0x0A, 0x2A, 0x2A, 0xBA).abs(0x9D, ARG).b(0x60)


def trade(a, done: str, sound: str) -> None:
    """In DRAW, B just pressed, no submenu: in the trade cave with the broom in use, the trade."""
    a.b(0xA5, 0x10).br(0xD0, "tr_x").b(0xA5, 0x12, 0xC9, 0x0B).br(0xD0, "tr_x").b(0xA5, 0xEB, 0xC9, SCREEN)
    a.br(0xD0, "tr_x").abs(0xAD, 0x0656).b(0xC9, BAIT_SLOT).br(0xD0, "tr_x").abs(0xAD, QSEL).b(0xC9, WANT)
    a.br(0xD0, "tr_x").abs(0xAD, QOWN).b(0x29, BROOM_BIT).br(0xF0, "tr_x")
    a.abs(0xAD, QOWN).b(0x29, 0xFF ^ BROOM_BIT, 0x09, TRADED_BIT).abs(0x8D, QOWN)
    a.b(0xA9, ROD_ITEM).abs(0x8D, WARE_MID).abs(0x4C, sound)
    a.label("tr_x").abs(0x4C, done)


def palette(a, attr: int) -> None:
    """In DRAW, after the rod's palette: in the trade cave the wand's item (its palette is the B item's, WRAM
    $72F4) red, the Fire Rod's."""
    a.b(0xA5, 0x10).br(0xD0, "tp_x").b(0xA5, 0x12, 0xC9, 0x0B).br(0xD0, "tp_x").b(0xA5, 0xEB, 0xC9, SCREEN)
    a.br(0xD0, "tp_x").b(0xA9, 0x02).abs(0x8D, attr)
    a.label("tp_x")


def apply(rom: bytearray, g) -> None:
    o = R.off(6, LEVEL_BLOCK_DEST + SCREEN)
    assert rom[o] >> 2 == 0x1A, f"trade: screen {SCREEN:#x} is no potion shop"
    rom[o] = (rom[o] & 0x03) | (DEST << 2)
    t = words(TEXT)
    w = R.off(1, WORDS_AT)
    assert all(x == 0xFF for x in rom[w:w + len(t)]), "trade: bank 1's free run"
    rom[w:w + len(t)] = t
    q = R.off(1, QUOTES + 2 * QUOTE)
    rom[q:q + 2] = bytes([WORDS_AT & 0xFF, WORDS_AT >> 8])
    old = bytes.fromhex("a5030a2a2a0500")
    c = R.find(rom, 1, old, "trade: the cave's flags")
    R.patch(rom, 1, c, old[:5], bytes([0xA2, g.fn("TCAVE"), 0x20, GATE & 0xFF, GATE >> 8]), "trade: the cave's flags")
