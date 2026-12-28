"""The room-item extension (owner 2026-12-14): a level room's item has 5 bits in the level block ($00-$1F); items
past $1F (the Fire Rod, the stat boosts, the quest items, numbered maps and compasses) go on a dungeon floor
through EXTRA - {(level, room): item code} - read where the game sets a room's item (bank 5 $B849: LDY $EB /
LDA $6A7E,Y / AND #$1F - JSR EXT, bank 5's free run): in that level and room, EXTRA's code; else the block's.
The room's own item bits should hold a placeholder (not $03: "no item"). Empty for now (the item shuffle fills it).
"""
from . import rom as R, space
from .asm import Asm
from .stats import SAVX2

EXTRA = {(1, 0x44): 0x3E,               # (owner 2026-12-28) Level 1's Goriyas: the broom (z1rpg.trade's QREWARD)
         (2, 0x15): 0x3E,               # (owner 2026-12-14) Level 2's cellar: the pineapple (2026-12-28; was the necklace)
         (5, 0x34): 0x3E,               # (owner 2026-12-14) Level 5's room south of Digdogger: the hibiscus (2026-12-28;
                                        #  was the red bomb upgrade)
         (6, 0x18): 0x1C,               # (owner 2026-12-14) Level 6's three-headed Gleeok: the magic shield (2026-12-28;
                                        #  was the hibiscus)
         (7, 0x39): 0x3E,               # (owner 2026-12-14) Level 7's triple Digdogger: the necklace (2026-12-28; was the
                                        #  magnifying lens)
         (8, 0x6F): 0x3E}               # (owner 2026-12-28) Level 8's book cellar: the magnifying lens               # (owner 2026-12-14) Level 7's triple Digdogger: the magnifying lens


def apply(rom: bytearray, extra: dict = None, savx: int = None) -> None:
    """savx: X kept there (RPG off: z1rpg.mapv's; else stats' SAVX2)."""
    SAVX2_ = SAVX2 if savx is None else savx
    extra = dict(EXTRA if extra is None else extra)
    items = sorted(extra.items())
    a = Asm(space.next_free(rom, "bank5"))
    a.label("ext").abs(0x8E, SAVX2_)
    if items:
        a.b(0xA2, len(items) - 1)
        a.label("ex_l").abs(0xBD, "ex_lv").b(0xC5, 0x10).br(0xD0, "ex_n").b(0x98).abs(0xDD, "ex_rm").br(0xD0, "ex_n")
        a.abs(0xBD, "ex_it").abs(0x4C, "ex_d")
        a.label("ex_n").b(0xCA).br(0x10, "ex_l")
    a.abs(0xB9, 0x6A7E).b(0x29, 0x1F)
    a.label("ex_d").abs(0xAE, SAVX2_).b(0x60)
    if items:
        a.label("ex_lv").b(*[lv for (lv, _), _ in items])
        a.label("ex_rm").b(*[rm for (_, rm), _ in items])
        a.label("ex_it").b(*[it for _, it in items])
    code = a.final()
    assert space.alloc(rom, "bank5", code) == a.org
    old = bytes.fromhex("a4ebb97e6a291fc903d0")
    c = R.find(rom, 5, old, "roomext: a room's item")
    t = a.labels["ext"]
    R.patch(rom, 5, c + 2, old[2:7], bytes([0x20, t & 0xFF, t >> 8]), "roomext: a room's item")
