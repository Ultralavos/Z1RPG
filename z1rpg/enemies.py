"""Enemies' health (owner 2026-12-14), in raw units (a wood-sword hit of the original game is 16).

The game sets an enemy's health as it spawns (fixed bank $FD61: LDA $FB4E,Y (a nibble a type) / JSR $B000 (bank 4:
the nibble times 16) / STA $0485,X). The JSR goes to HP (bank 4, in at that moment): the game's value, then, for an
object type below $4B whose HEALTH entry isn't 0, that entry instead. Y kept.

The seed's values (z1rpg.build): red Octoroks 3-8 (the slow and the fast each their own roll), blue Octoroks 6-10,
red Leevers 8-12, blue Leevers 12-20, Zoras 14-25.
Every other enemy keeps the original game's health for now.
"""
from . import rom as R, space
from .asm import Asm
from .stats import TMP2

TYPES = 0x4B
RED_SLOW, RED_FAST, BLUE_SLOW, BLUE_FAST = 0x07, 0x08, 0x09, 0x0A
BLUE_LEEVER, RED_LEEVER = 0x0F, 0x10
ZORA = 0x11
NAMES = {RED_SLOW: "red Octorok (slow)", RED_FAST: "red Octorok (fast)",
         BLUE_SLOW: "blue Octorok (slow)", BLUE_FAST: "blue Octorok (fast)",
         RED_LEEVER: "red Leever", BLUE_LEEVER: "blue Leever", ZORA: "Zora"}


def roll(rng) -> dict:
    """The seed's health values: {object type: health}."""
    h = {RED_SLOW: rng.randint(3, 8), RED_FAST: rng.randint(3, 8),
         BLUE_SLOW: rng.randint(6, 10), BLUE_FAST: rng.randint(6, 10)}
    h[RED_LEEVER] = rng.randint(8, 12)                  # (owner 2026-12-14)
    h[BLUE_LEEVER] = rng.randint(12, 20)
    h[ZORA] = rng.randint(14, 25)
    return h


def apply(rom: bytearray, health: dict) -> None:
    table = [0] * TYPES
    for t, hp in health.items():
        assert 0 < t < TYPES and 1 <= hp <= 255
        table[t] = hp
    a = Asm(space.next_free(rom, "bank4"))
    a.label("hp").abs(0x20, 0xB000).b(0x48, 0x98, 0x48, 0xA4, 0x00, 0xC0, TYPES).br(0xB0, "keep")
    a.abs(0xB9, "tbl").br(0xF0, "keep").abs(0x8D, TMP2).b(0x68, 0xA8, 0x68).abs(0xAD, TMP2).b(0x60)
    a.label("keep").b(0x68, 0xA8, 0x68, 0x60)
    a.label("tbl").b(*table)
    code = a.final()
    assert space.alloc(rom, "bank4", code) == a.org
    c = R.find(rom, 7, bytes.fromhex("b94efb2000b09d8504"), "enemies: the spawn's health")
    R.patch(rom, 7, c + 3, bytes.fromhex("2000b0"), bytes([0x20]) + a.labels["hp"].to_bytes(2, "little"),
            "enemies: the spawn's health")
