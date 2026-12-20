"""The HUD flags with RPG off (owner 2026-12-19; z1rpg.mode): the item counter (the "compass" flag) and the level's
name once its map is had (the "mapname" flag) on the game's own HUD - z1rpg.counter's records, drawn the same way.

The hook: the status bar's update (bank 1 $A57B, WRAM $6D0B: its hearts - LDY #3 / LDA $066F / STA $0E / LDA $0670
/ STA $0F / JSR $6E79) becomes LDX #VDRAW / JSR GATE: bank 8's VDRAW does the hearts as the game did, then
counter.draw's records into the tile buffer past the game's ($0302 + $28: its terminator) and a terminator. The
records only when what they show changed (counter's MSIG), forced on a change of the game's mode and every 32nd
call (the game's own redraws of the bar made good).

Scratch: the stack page's unused bottom ($0140-$0146; the stack stays above $01A0 - z1rpg.stats' HSIG beside).
"""
from . import rom as R, space, counter, gate
from .asm import Asm

SCR = 0x0140
CTX, NUML, TMP, TMP2, MSIG, LASTMD, REF = (SCR + k for k in range(7))
BUF, END = 0x0302, 0x28
HOOK = bytes.fromhex("a003ad6f06850ead7006850f20796e")


def apply(rom: bytearray, g: gate.Gate, a: Asm) -> bool:
    """VDRAW into a (bank 8's code; registered in g) and the hook - when a HUD flag is on. True if so."""
    if not (counter.COMPASS_COUNT or counter.MAP_NAME or counter.SUBMENU):
        return False
    a.label("VDRAW").b(0xA0, 0x03).abs(0xAD, 0x066F).b(0x85, 0x0E).abs(0xAD, 0x0670).b(0x85, 0x0F).abs(0x20, 0x6E79)
    a.b(0xA5, 0x12).abs(0xCD, LASTMD).br(0xF0, "vd_m").abs(0x8D, LASTMD).br(0xD0, "vd_f")
    a.label("vd_m").abs(0xEE, REF).abs(0xAD, REF).b(0x29, 0x1F).br(0xD0, "vd_go")
    a.label("vd_f").abs(0xAD, MSIG).b(0x49, 0xFF).abs(0x8D, MSIG)
    a.label("vd_go").b(0xA2, END)
    counter.draw(a, BUF, TMP, TMP2, ram=(CTX, NUML, MSIG))
    a.b(0xA9, 0xFF).abs(0x9D, BUF).b(0x60)
    g.fn("VDRAW")
    return True


def hook(rom: bytearray, g: gate.Gate) -> None:
    c = R.find(rom, 1, HOOK, "hudv: the status bar's hearts")
    R.patch(rom, 1, c, HOOK, gate.call(g.fn("VDRAW")) + b"\xEA" * (len(HOOK) - 5), "hudv: the status bar's hearts")
    counter.apply(rom)
