"""-ROAR- (0.244, owner 2026-12-25; the Gambitomizer's gambit.roar.apply), RPG off: while a dungeon room roars (the
rooms next to Ganon's; the test branch: a shrine's guardian's too) the status bar's -LIFE- reads -ROAR-, for players
who can't hear it. As a room's item is set up (bank 5 $B842: JSR $7314, the item's taken bit - every room) the
game's own test is made again (CheckBossSoundEffectUW: the level's boss room's memory not cleared, the room's sound
bits) and ROAR - or LIFE back, if ROAR is up - goes into the tile buffer. With RPG on z1rpg.stats shows ROAR in the
XP number's place instead."""
from . import rom as R, space
from .asm import Asm

ROARF = 0x0191                          # RAM (the stack page's unused bottom - the stack never comes below $01A0): ROAR up
HUD_AT = 0x2078
ROAR, LIFE = (0x1B, 0x18, 0x0A, 0x1B), (0x15, 0x12, 0x0F, 0x0E)
ITEM_SETUP = bytes.fromhex("a510f047201473d01ca4eb")   # (bank 5 $B83E: LDA $10 / BEQ / JSR $7314 / BNE / LDY $EB)


def apply(rom: bytearray) -> None:
    def make(org):
        a = Asm(org)
        a.label("boss").b(0xA4, 0xEB).abs(0x20, "chk").abs(0x4C, 0x7314)
        a.label("chk").b(0xA5, 0x10).br(0xD0, "lv").b(0x60)
        a.label("lv").b(0x98, 0x48, 0x8A, 0x48, 0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48)
        a.abs(0xAD, 0x6BAF).b(0x85, 0x00).abs(0xAD, 0x6BB0).b(0x85, 0x01)
        a.abs(0xAC, 0x6BBC).b(0xB1, 0x00, 0x29, 0xC0, 0xC9, 0xC0).br(0xF0, "no")
        a.b(0xBA).abs(0xBD, 0x0104).b(0xA8).abs(0xB9, 0x6A7E).b(0x29, 0x60).br(0xF0, "no")   # (Y from the stack)
        a.b(0xA9, 0x01).abs(0x8D, ROARF).b(0xA0, 0x00).br(0xF0, "wr")
        a.label("no").abs(0xAD, ROARF).br(0xF0, "end").b(0xA9, 0x00).abs(0x8D, ROARF).b(0xA0, 0x04)
        a.label("wr").abs(0xAE, 0x0301)
        for k, v in enumerate((HUD_AT >> 8, HUD_AT & 0xFF, 4)):
            a.b(0xA9, v).abs(0x9D, 0x0302 + k)
        a.label("wl").abs(0xB9, "words").abs(0x9D, 0x0305).b(0xE8, 0xC8, 0x98, 0x29, 0x03).br(0xD0, "wl")
        a.b(0xA9, 0xFF).abs(0x9D, 0x0305).b(0xE8, 0xE8, 0xE8).abs(0x8E, 0x0301)
        a.label("end").b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00, 0x68, 0xAA, 0x68, 0xA8, 0x60)
        a.label("words").b(*ROAR, *LIFE)
        return a
    b5 = bytes(rom[R.off(5, 0x8000):R.off(5, 0x8000) + 0x4000])
    k = b5.find(ITEM_SETUP)
    if k < 0 or b5.count(ITEM_SETUP) != 1:
        return                                  # (something else has the room's item setup)
    a = make(space.next_free(rom, "bank5"))
    a.final()
    a = make(space.next_free(rom, "bank5"))
    assert space.alloc(rom, "bank5", a.final()) == a.org
    at = R.off(5, 0x8000) + k + 4
    rom[at:at + 3] = bytes([0x20, a.labels["boss"] & 0xFF, a.labels["boss"] >> 8])
