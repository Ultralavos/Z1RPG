"""The trade people (owner 2026-12-14): caves become people who want a quest item, one at a time.

Each trade's cave becomes the letter cave's kind (dest $18: a person - the old man, $72 - one ware, gone once it is
taken: the screen's own taken bit). Entering (InitCave, bank 1 $862F: LDA $03 / ASL / ROL / ROL, the cave's flags -
LDX #TCAVE / JSR GATE; TCAVE does them): the trade's words and no ware, or the reward once traded. B pressed there
with the wanted quest item in use (stats' DRAW: z1rpg.quest's slot, QSEL) takes the item (its QOWN bit) and marks
the trade (its own saved bit); the reward appears in the middle place for Link to grab.

The words are built from what the trade holds (owner 2026-12-14: "BRING ME A <wanted> AND I'LL GIVE YOU THE
<reward>." - by seed once rewards are placed), each its own quote (z1rpg.quotes).

  G5 ($64, the potion shop): an old man; the broom for the Fire Rod (its own item, z1rpg.stick's FIRE_ROD_ITEM).
     Traded: QOWN bit 7.
  A11 ($0A, the white sword cave): a Peahat; the pineapple for (owner 2026-12-14: for now) a sword - item 1, the next
     weapon tier: the blue stick after the stick. Traded: QOWN bit 0. The Peahat: while Link is in that cave, DRAW
     (upkeep) gives the old man's sprite ($72: WRAM FRAMES $7594 + $73) the Peahat's first frame (FRAMES + $1B);
     anywhere else, the old man's own.
"""
from . import rom as R
from .gate import GATE, ARG
from .quest import QOWN, BAIT_SLOT
from .stats import QSEL
from .stick import FIRE_ROD_ITEM

DEST = 0x18                             # the letter cave's: an old man, one ware, taken once
LEVEL_BLOCK_DEST = 0x8480               # bank 6: the overworld screens' cave dest (bits 2-7)
WARE_MID, NONE = 0x0423, 0x3F
FRAMES, OLD_MAN, PEAHAT = 0x7594, 0x72, 0x1A
SWORD = 0x01
CHARS = {**{str(d): d for d in range(10)}, **{chr(65 + i): 10 + i for i in range(26)}, " ": 0x24, ",": 0x28,
         "!": 0x29, "'": 0x2A, ".": 0x2C, "?": 0x2E, "-": 0x2F}

# (screen, its dest before, wanted quest item (z1rpg.quest's number), traded bit (QOWN), reward item, reward's name,
#  the person: None the old man, else an enemy type whose first frame he wears)
TRADES = (
    (0x64, 0x1A, 2, 0x80, FIRE_ROD_ITEM, "FIRE ROD", None),
    (0x0A, 0x12, 4, 0x01, SWORD, "BLUE STICK", PEAHAT),
)
ITEM_NAMES = {2: "BROOM", 3: "NECKLACE", 4: "PINEAPPLE", 5: "HIBISCUS", 6: "MAGNIFYING LENS"}
_quotes = {}
_orig = {}


def words(rows) -> bytes:
    """The game's quote text: each row centred in 24 ($25 skips), line ends $80 / $40, the last $C0."""
    out = []
    for k, row in enumerate(rows):
        assert len(row) <= 24, row
        line = [0x25] * ((24 - len(row)) // 2) + [CHARS[c] for c in row]
        line[-1] |= 0xC0 if k == len(rows) - 1 else (0x80 if k == 0 else 0x40)
        out += line
    return bytes(out)


def text(want: int, reward: str):
    return [f"BRING ME A {ITEM_NAMES[want]} AND", "I'LL GIVE YOU THE", reward + "."]


def routines(a) -> None:
    """Bank 8: TCAVE (the cave's start). The quote numbers: quotes_for's, set before bank 8 is built."""
    a.label("TCAVE").b(0xA5, 0x10).br(0xD0, "tc_x")
    for k, (screen, _, _, bit, item, _, _) in enumerate(TRADES):
        a.b(0xA5, 0xEB, 0xC9, screen).br(0xD0, f"tc_n{k}")
        a.b(0xA9, 2 * _quotes.get(k, 0)).abs(0x8D, 0x0415)
        a.b(0xA0, NONE).abs(0xAD, QOWN).b(0x29, bit).br(0xF0, f"tc_w{k}").b(0xA0, item)
        a.label(f"tc_w{k}").abs(0x8C, WARE_MID).abs(0x4C, "tc_x")
        a.label(f"tc_n{k}")
    a.label("tc_x").b(0xA5, 0x03, 0x0A, 0x2A, 0x2A, 0xBA).abs(0x9D, ARG).b(0x60)


def trade(a, done: str, sound: str) -> None:
    """In DRAW, B just pressed, no submenu: in a trade cave with its wanted item in use, the trade."""
    a.b(0xA5, 0x10).br(0xD0, "tr_x").b(0xA5, 0x12, 0xC9, 0x0B).br(0xD0, "tr_x")
    a.abs(0xAD, 0x0656).b(0xC9, BAIT_SLOT).br(0xD0, "tr_x")
    for k, (screen, _, want, bit, item, _, _) in enumerate(TRADES):
        own = 1 << want
        a.b(0xA5, 0xEB, 0xC9, screen).br(0xD0, f"tr_n{k}").abs(0xAD, QSEL).b(0xC9, want).br(0xD0, "tr_x")
        a.abs(0xAD, QOWN).b(0x29, own).br(0xF0, "tr_x")
        a.abs(0xAD, QOWN).b(0x29, 0xFF ^ own, 0x09, bit).abs(0x8D, QOWN)
        a.b(0xA9, item).abs(0x8D, WARE_MID).abs(0x4C, sound)
        a.label(f"tr_n{k}")
    a.label("tr_x").abs(0x4C, done)


def upkeep(a) -> None:
    """In DRAW: the old man wears his trade's person's frame in that trade's cave, else his own."""
    a.b(0xA9, _orig.get("frame", 0x58)).abs(0x8D, FRAMES + OLD_MAN + 1)
    a.b(0xA5, 0x10).br(0xD0, "tu_x").b(0xA5, 0x12, 0xC9, 0x0B).br(0xD0, "tu_x")
    for k, (screen, _, _, _, _, _, person) in enumerate(TRADES):
        if person is None:
            continue
        a.b(0xA5, 0xEB, 0xC9, screen).br(0xD0, f"tu_n{k}").abs(0xAD, FRAMES + person + 1)
        a.abs(0x8D, FRAMES + OLD_MAN + 1)
        a.label(f"tu_n{k}")
    a.label("tu_x")


def quotes_for(rom: bytearray) -> None:
    """The trades' words: their quote numbers (before bank 8's routines are built)."""
    from . import quotes
    _orig["frame"] = wram(rom, FRAMES + OLD_MAN + 1)
    for k, (_, _, want, _, _, reward, _) in enumerate(TRADES):
        _quotes[k] = quotes.add(rom, text(want, reward))


def wram(rom, addr) -> int:
    return rom[R.off(1, addr + 0x3870)]


def apply(rom: bytearray, g) -> None:
    for screen, was, *_ in TRADES:
        o = R.off(6, LEVEL_BLOCK_DEST + screen)
        assert rom[o] >> 2 == was, f"trade: screen {screen:#x} is not dest {was:#x}"
        rom[o] = (rom[o] & 0x03) | (DEST << 2)
    old = bytes.fromhex("a5030a2a2a0500")
    c = R.find(rom, 1, old, "trade: the cave's flags")
    R.patch(rom, 1, c, old[:5], bytes([0xA2, g.fn("TCAVE"), 0x20, GATE & 0xFF, GATE >> 8]), "trade: the cave's flags")
