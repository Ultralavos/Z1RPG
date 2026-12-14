"""The quest item slot (owner 2026-12-14): the bait's slot in the submenu ($0656 6) holds the quest items - the bait
(it keeps its use: thrown, the hungry Goriya) and the letter (moved from the potion's slot, which now holds only
potions). B in the submenu with the slot chosen switches the item in use once both are owned (stats' QSEL: 0 the
bait, 1 the letter; DRAW keeps it to an owned one). More quest items come with the quests.

The game knows the letter as B item $0F (the potion's slot when there is no potion). Now $0656 stays 6 and the
helpers below (save RAM, after z1rpg.stick's: they run with any bank in) give the game $0F where it asks for the B
item and the letter is in use:
  QX  the B box's item (fixed bank $E78A, the HUD; bank 5 $B726, the submenu's): LDX $0656, flags as X
  QY  the old woman's check (bank 1 $86F8: LDY $0656 / CPY #$0F); her STA $0656 #7 afterwards becomes #6
  QA  the item's use (bank 5 $8E1C: LDA $0656 / CMP #$0F - the letter does nothing; QY's, Y lost)
  QM  the cursor's stop (bank 5 $B7D7, $B7BF: LDA $0657,Y): the bait's slot stops for the bait or the letter
  QD  the submenu's items (bank 5 $B6DD: the letter drawn in the potion's slot when no potion): the bait drawn only
      in use, the letter only in use - at the bait's place (the letter's x, bank 5's $B697 + $0F, the bait's)
and the potion's slot no longer turns into the letter (fixed $E798, $E7EE; bank 5 $B742, $B7DC).
"""
from . import rom as R
from .asm import Asm
from .stats import QSEL

BAIT_SLOT, LETTER = 6, 0x0F


def helpers(a: Asm) -> None:
    a.label("QX").abs(0xAE, 0x0656).b(0xE0, BAIT_SLOT).br(0xD0, "qx_r").abs(0xAD, QSEL).br(0xF0, "qx_r")
    a.b(0xA2, LETTER)
    a.label("qx_r").b(0xE0, 0x00, 0x60)
    a.label("QY").abs(0xAC, 0x0656).b(0xC0, BAIT_SLOT).br(0xD0, "qy_r").abs(0xAD, QSEL).br(0xF0, "qy_r")
    a.b(0xA0, LETTER)
    a.label("qy_r").b(0x60)
    a.label("QA").abs(0x20, "QY").b(0x98, 0x60)                                 # (Y free there: the table jump's)
    a.label("QM").abs(0xB9, 0x0657).b(0xC0, BAIT_SLOT).br(0xD0, "qm_r").abs(0x0D, 0x0666)
    a.label("qm_r").b(0x09, 0x00, 0x60)
    # QD: X the item; Z set: not drawn
    a.label("QD").b(0xE0, BAIT_SLOT).br(0xD0, "qd_l").abs(0xAD, QSEL).b(0x49, 0x01, 0x60)
    a.label("qd_l").b(0xE0, LETTER).br(0xD0, "qd_n").abs(0xAD, QSEL).b(0x60)
    a.label("qd_n").b(0xA9, 0x01, 0x60)


def _jsr(h, name):
    t = h.labels[name]
    return bytes([0x20, t & 0xFF, t >> 8])


def apply(rom: bytearray, h: Asm) -> None:
    """h: the save RAM helpers (z1rpg.stick.helpers), assembled with these."""
    # the HUD's B box (fixed bank)
    old = bytes.fromhex("ae5606f026bd5706f05ae00fd008ac5e06")
    c = R.find(rom, 7, old, "quest: the B box")
    R.patch(rom, 7, c, old[:3], _jsr(h, "QX"), "quest: the B box")
    R.patch(rom, 7, c + 14, old[14:], bytes([0xA0, 0x00]), "quest: the B box's potion")
    c = R.find(rom, 7, bytes.fromhex("e007d0d4ad6606"), "quest: the potion's slot's letter")
    R.patch(rom, 7, c, bytes.fromhex("e007"), bytes([0xE0, 0xFF]), "quest: the potion's slot's letter")
    # the submenu (bank 5)
    old = bytes.fromhex("e00fd005ad5e06d031")
    c = R.find(rom, 5, old, "quest: the submenu's items")
    R.patch(rom, 5, c, old, _jsr(h, "QD") + bytes([0xF0, (c + 9 + 0x31) - (c + 5)]), "quest: the submenu's items")
    tab = bytes.fromhex("8098acb4c88098b0c88094a0b0c0ccb0a21e")
    c = R.find(rom, 5, tab, "quest: the items' places")
    R.patch(rom, 5, c + LETTER, bytes([tab[LETTER]]), bytes([tab[BAIT_SLOT]]), "quest: the letter's place")
    old = bytes.fromhex("ae5606d00e")
    c = R.find(rom, 5, old, "quest: the submenu's B box")
    R.patch(rom, 5, c, old[:3], _jsr(h, "QX"), "quest: the submenu's B box")
    old = bytes.fromhex("ad5e06d00fa901")
    c = R.find(rom, 5, old, "quest: the submenu's B box's potion")
    R.patch(rom, 5, c, old[:3], bytes([0xA9, 0x00]), "quest: the submenu's B box's potion")
    old = bytes.fromhex("b95706d009c007f028")
    c = R.find(rom, 5, old, "quest: the cursor's stops")
    R.patch(rom, 5, c, old[:3], _jsr(h, "QM"), "quest: the cursor's stops")
    R.patch(rom, 5, c + 5, old[5:7], bytes([0xC0, 0xFF]), "quest: the cursor's potion")
    old = bytes.fromhex("ac5606b95706d003")
    c = R.find(rom, 5, old, "quest: the cursor's choice")
    R.patch(rom, 5, c + 3, old[3:6], _jsr(h, "QM"), "quest: the cursor's choice")
    old = bytes.fromhex("ad5606c90f")
    c = R.find(rom, 5, old, "quest: the item's use")
    R.patch(rom, 5, c, old[:3], _jsr(h, "QA"), "quest: the item's use")
    # the old woman (bank 1)
    old = bytes.fromhex("ac5606c00f")
    c = R.find(rom, 1, old, "quest: the old woman's letter")
    R.patch(rom, 1, c, old[:3], _jsr(h, "QY"), "quest: the old woman's letter")
    old = bytes.fromhex("a9078d5606")
    c = R.find(rom, 1, old, "quest: the letter shown")
    R.patch(rom, 1, c, old[:2], bytes([0xA9, BAIT_SLOT]), "quest: the letter shown")
