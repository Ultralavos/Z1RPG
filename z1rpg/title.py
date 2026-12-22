"""(owner 2026-12-21, the Gambitomizer's gambit.title) The file code: four of the game's own item pictures
(CODE_ICONS: 28, its sprite tiles, palette 3 - the file select's cursor heart's red, orange and white) above the first
file, where "- S E L E C T -" was (its text blanked: bank 6's record at $20A8), drawn every frame of the file select
(bank 2 $A5D9's JMP $A638, the cursor's draw done, becomes JMP fsel: the icons into OAM entries FIRST.., then $A638).
The four come from a hash of the version and the seed the rolls use (z1rpg.build's mixed: the seed and every flag -
not the player's own options), so two players with the same four play the same game; the website shows the same
four (code())."""
import hashlib
from . import VERSION, rom as R, space
from .asm import Asm

# (name, sprite tile) - each a picture of its own (owner 2026-12-21: no two that are one sprite in other colors - one
# stick, one sword, one magic sword, one candle...). The game draws a tile
# under $20 or in $62-$7B as a mirrored pair, $7C up as two tiles (t, t + 2), the rest one narrow sprite.
CODE_ICONS = (("Ring", 0x46), ("Wand", 0x4A), ("Sword", 0x20), ("Magic Sword", 0x48), ("Candle", 0x26),
              ("Heart", 0xF3), ("Heart Container", 0x68), ("Bomb", 0x34), ("Fairy", 0x50), ("Potion", 0x40),
              ("Beam", 0x7C), ("Raft", 0x6C), ("Ladder", 0x76), ("Triforce", 0x6E), ("Compass", 0x6A),
              ("Book", 0x42), ("Key", 0x2E), ("Magic Key", 0x2C), ("Map", 0x4C), ("Recorder", 0x24),
              ("Boomerang", 0x36), ("Bait", 0x22), ("Magic Shield", 0x56), ("Clock", 0x66), ("Bow", 0x2A),
              ("Arrow", 0x28), ("Rupee", 0x32), ("Bracelet", 0x4E),
              # (owner 2026-12-21) Z1RPG's own pictures, one each: the stick, the quest items, the MP jar (the
              # background table's odd tiles, there on the file select)
              ("Stick", 0x3B), ("Broom", 0x3D), ("Necklace", 0x3F), ("Pineapple", 0x41), ("Hibiscus", 0x43),
              ("Magnifying Lens", 0x45), ("MP Jar", 0x5D))
N_ICONS, FIRST, ICON_Y, ICON_GAP = 4, 40, 35, 24
FSEL_AT, FSEL_BYTES = 0xA5D9, bytes.fromhex("4c38a6")      # bank 2: the file select's frame, on to $A638
SELECT_REC = bytes.fromhex("20a80f62241c240e2415240e240c241d2462")   # bank 6: "- S E L E C T -" at $20A8


VANILLA_ICONS = 28                      # (the game's own: RPG off has none of Z1RPG's pictures loaded)


def code(seed: int, rpg: bool = True) -> list:
    """The file code: N_ICONS indexes into CODE_ICONS (RPG off: the game's own, the first VANILLA_ICONS), from the
    version and the rolls' seed."""
    h = int.from_bytes(hashlib.sha256(f"z1rpg|{VERSION}|{seed}".encode()).digest()[:8], "big")
    n = len(CODE_ICONS) if rpg else VANILLA_ICONS
    out = []
    for _ in range(N_ICONS):
        h, i = divmod(h, n)
        out.append(i)
    return out


def names(icons) -> list:
    return [CODE_ICONS[i][0] for i in icons]


def sprites(t: int) -> list:
    """An icon's two sprites as the game draws its item: (dx, tile, flip bits, dy); a narrow one's second off screen."""
    if t == 0xF3:                       # (the heart: its 8 high in a 16 high sprite's top, down to the middle)
        return [(4, t, 0x00, 4), (None, t, 0x00, 0)]
    if 0x20 <= t < 0x62:
        return [(4, t, 0x00, 0), (None, t, 0x00, 0)]
    if t < 0x7C:
        return [(0, t, 0x00, 0), (8, t, 0x40, 0)]
    return [(0, t, 0x00, 0), (8, t + 2, 0x00, 0)]


def apply(rom: bytearray, icons) -> None:
    """The file code's icons (icons: code()'s indexes) above the first file."""
    lo = R.off(6, 0x8000)
    s = bytes(rom[lo:lo + 0x4000]).find(SELECT_REC)
    assert s >= 0, "the file select's - S E L E C T -"
    s += lo
    rom[s + 3:s + len(SELECT_REC)] = b"\x24" * (len(SELECT_REC) - 3)
    space.resume(rom, "bank2")
    a = Asm(space.next_free(rom, "bank2"))
    x0 = 128 - (N_ICONS * ICON_GAP - ICON_GAP + 16) // 2
    a.label("fsel").b(0xA2, 8 * N_ICONS - 1)
    a.label("fs_l").abs(0xBD, "tbl").abs(0x9D, 0x0200 + 4 * FIRST).b(0xCA).br(0x10, "fs_l").abs(0x4C, 0xA638)
    tbl = []
    for k, i in enumerate(icons):
        for dx, t, fl, dy in sprites(CODE_ICONS[i][1]):
            tbl += [ICON_Y + dy if dx is not None else 0xF8, t, 0x03 | fl, x0 + k * ICON_GAP + (dx or 0)]
    a.label("tbl").b(*tbl)
    assert space.alloc(rom, "bank2", a.bytes()) == a.org
    R.expect(rom, R.off(2, FSEL_AT), FSEL_BYTES, "the file select's frame")
    rom[R.off(2, FSEL_AT):R.off(2, FSEL_AT) + 3] = bytes([0x4C, a.org & 0xFF, a.org >> 8])


# (0.229, owner 2026-12-22) The title screen: the version on the blank row under the logo's bottom, the seed number
# (the one the player typed - not the rolls' mixed one) where "(C)1986 NINTENDO" was (ZORA's rows, FP-TITLE-01: PRG0's
# title transfer buffer, 24 tiles each, file offsets)
VERSION_ROW, SEED_ROW, ROW_LEN = 0x1AB19, 0x1AAD3, 24
_CH = {**{str(i): i for i in range(10)}, **{chr(65 + i): 0x0A + i for i in range(26)}, " ": 0x24, ",": 0x28,
       ".": 0x2C, "-": 0x62}


def _row(text: str) -> bytes:
    text = text.upper()[:ROW_LEN]
    pad = ROW_LEN - len(text)
    return bytes(_CH.get(c, 0x24) for c in " " * (pad // 2) + text + " " * (pad - pad // 2))


COPYRIGHT = bytes.fromhex("f001090806241712171d0e170d18")    # "(C)1986 NINTENDO" (9 blanks before it in the row)


def title_rows(rom: bytearray, shown: int) -> None:
    """Found by the copyright line itself (PRG1's bank 6 has the rows 139 bytes on); left alone if not there."""
    at = rom.find(COPYRIGHT, SEED_ROW - 0x200, SEED_ROW + 0x200)
    if at < 0:
        return
    seed = at - 9
    ver = seed + (VERSION_ROW - SEED_ROW)
    if rom[ver:ver + ROW_LEN] == bytes([0x24]) * ROW_LEN:
        rom[ver:ver + ROW_LEN] = _row(f"Z1RPG V{VERSION}")
    rom[seed:seed + ROW_LEN] = _row(f"SEED {shown}")
