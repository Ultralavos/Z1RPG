"""The four grids and the levels in them (owner 2026-12-14): no second quest; any level can live in any grid.

The game picks a level's room block from a table (bank 6 $8000: the first quest's, a word per level) and its
room memory from the level's information (bank 6 $8014's pointers; the info's bytes $31/$32, copied to $6BAF/$6BB0).
Both are data, so a level's grid is set by two writes, no code:

  grid 1  block $8700 (the old 1Q levels 1-6)   room memory $06FF (RAM, the game's own, saved with the file)
  grid 2  block $8A00 (the old 1Q levels 7-9)   room memory $077F (RAM, likewise)
  grid 3  block $8D00 (the old 2Q levels 1-6)   room memory $6212 (save RAM: z1rpg.save's working copy)
  grid 4  block $9000 (the old 2Q levels 7-9)   room memory $6292 (likewise)

For now every level stays where the first quest has it (grids 1 and 2); grids 3 and 4 are free to build into.

No second quest: QuestNumbers ($062D) is never set to 1 - registering ZELDA and finishing the game both leave it
at the first quest (bank 2 $A7A7 and $AF8A), and the file always saves the first quest (z1rpg.save).
"""
from . import rom as R
from .save import GRID_WORK

BLOCKS = {1: 0x8700, 2: 0x8A00, 3: 0x8D00, 4: 0x9000}
MEMORY = {1: 0x06FF, 2: 0x077F, 3: GRID_WORK[3], 4: GRID_WORK[4]}
BLOCK_TABLE, INFO_TABLE, INFO_MEMORY = 0x8000, 0x8014, 0x31       # bank 6
FIRST_QUEST = {n: (1 if n <= 6 else 2) for n in range(1, 10)}       # level -> grid, as the first quest has them


def _word(rom, bank, cpu):
    o = R.off(bank, cpu)
    return rom[o] | rom[o + 1] << 8


def set_grid(rom: bytearray, level: int, grid: int) -> None:
    """Level 1-9 into grid 1-4: its room block and its room memory."""
    assert 1 <= level <= 9 and grid in BLOCKS
    R.put(rom, 6, BLOCK_TABLE + 2 * level, BLOCKS[grid].to_bytes(2, "little"))
    info = _word(rom, 6, INFO_TABLE + 2 * level)
    R.put(rom, 6, info + INFO_MEMORY, MEMORY[grid].to_bytes(2, "little"))


def grid_of(rom: bytes, level: int) -> int:
    blk = _word(rom, 6, BLOCK_TABLE + 2 * level)
    return next(g for g, b in BLOCKS.items() if b == blk)


def apply(rom: bytearray, layout: dict = None) -> None:
    # the clean ROM's tables, checked
    for n in range(1, 10):
        g = FIRST_QUEST[n]
        R.expect(rom, R.off(6, BLOCK_TABLE + 2 * n), BLOCKS[g].to_bytes(2, "little"), f"levels: {n}'s block")
        info = _word(rom, 6, INFO_TABLE + 2 * n)
        R.expect(rom, R.off(6, info + INFO_MEMORY), MEMORY[g].to_bytes(2, "little"), f"levels: {n}'s memory")
    for n, g in (layout or FIRST_QUEST).items():
        set_grid(rom, n, g)
    # no second quest: registering (a name's quest: ZELDA's 1) and the ending (the next quest) store nothing / 0
    R.patch(rom, 2, 0xA7A7, bytes.fromhex("992d06"), bytes.fromhex("2c2d06"), "levels: register's quest")
    R.patch(rom, 2, 0xAF8A, bytes.fromhex("a901992d06"), bytes.fromhex("a900992d06"), "levels: the ending's next quest")
    # (owner 2026-12-27 bug: a file named ZELDA played the second quest's levels - the name check stores quest 1 in
    # the file itself, a third store) its quest 0
    R.patch(rom, 2, 0x9F68, bytes.fromhex("a000a90191cc"), bytes.fromhex("a000a90091cc"), "levels: ZELDA's quest")
    # (owner 2026-12-27) the ending only saves the game as it is: SwitchProfileToSecondQuest (wipe the world flags and
    # items, three hearts, the next quest) returns at once - the save mode ($0D) that jumps to it stores the file
    R.patch(rom, 2, 0xAF5A, bytes.fromhex("a204"), bytes.fromhex("6004"), "levels: the ending keeps the file")
