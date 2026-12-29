"""The HUD flags with RPG off (owner 2026-12-19; z1rpg.mode): the item counter (the "compass" flag) and the level's
name once its map is had (the "mapname" flag) on the game's own HUD - z1rpg.counter's records, drawn the same way.

The hook: the status bar's update (bank 1 $A57B, WRAM $6D0B: its hearts - LDY #3 / LDA $066F / STA $0E / LDA $0670
/ STA $0F / JSR $6E79) becomes LDX #VDRAW / JSR GATE: bank 8's VDRAW does the hearts as the game did, then
counter.draw's records into the tile buffer past the game's ($0302 + $28: its terminator) and a terminator. The
records only when what they show changed (counter's MSIG), forced on a change of the game's mode and every 32nd
call (the game's own redraws of the bar made good).

Scratch: the stack page's unused bottom ($0140-$0146; the stack stays above $01A0 - z1rpg.stats' HSIG beside).
The tile buffer: the game's records to $0329, ours from $032A - at most 19 bytes a call (the buffer ends at $0340:
$0341 on is the game's).
"""
from . import rom as R, space, counter, gate
from .asm import Asm

SCR = 0x0140
CTX, NUML, TMP, TMP2, MSIG, LASTMD, REF = (SCR + k for k in range(7))
BUF, END = 0x0302, 0x28
HOOK = bytes.fromhex("a003ad6f06850ead7006850f20796e")


def apply(rom: bytearray, g: gate.Gate, a: Asm, maps: bool = False) -> bool:
    """VDRAW into a (bank 8's code; registered in g) and the hook - when a HUD flag is on, or (maps) z1rpg.mapv's
    numbered maps and compasses (their number slots' digits). True if so."""
    from . import markers
    if not (counter.COMPASS_COUNT or counter.MAP_NAME or counter.SUBMENU or maps or len(counter.WORD) == 6
            or markers.CUR.get("marks")):       # (the test branch: z1rpg.markers' pictures and squares)
        # (owner 2026-12-20: a six-letter word's first letter is ours, a column left of the game's record)
        return False
    a.label("VDRAW").b(0xA0, 0x03).abs(0xAD, 0x066F).b(0x85, 0x0E).abs(0xAD, 0x0670).b(0x85, 0x0F).abs(0x20, 0x6E79)
    a.b(0xA5, 0x12).abs(0xCD, LASTMD).br(0xF0, "vd_m").abs(0x8D, LASTMD).br(0xD0, "vd_f")
    a.label("vd_m").abs(0xEE, REF).abs(0xAD, REF).b(0x29, 0x1F).br(0xD0, "vd_go")
    a.label("vd_f").abs(0xAD, MSIG).b(0x49, 0xFF).abs(0x8D, MSIG)
    a.label("vd_go").b(0xA2, END)
    markers.frame(a, BUF, "vd_e")               # (the test branch: an overworld marker's picture, its square)
    if maps:                                    # (one call the number slot's digit, the next the counter's records:
        from . import mapv, mapcomp             #  the tile buffer ends at $0340 - the game's $0341 on)
        a.abs(0xEE, mapv.TOGGLE).abs(0xAD, mapv.TOGGLE).b(0x29, 0x01).br(0xD0, "vd_rf").abs(0x4C, "vd_cn")
        a.label("vd_rf")
        mapv.refresh(a, BUF, mapcomp.glyphs(rom))
        a.abs(0x4C, "vd_e")
        mapv.mcg(a)                             # (MCG: bank 8 too - jumped over)
        a.label("vd_cn")
    counter.draw(a, BUF, TMP, TMP2, ram=(CTX, NUML, MSIG))
    a.label("vd_e").b(0xA9, 0xFF).abs(0x9D, BUF).b(0x60)
    g.fn("VDRAW")
    return True


def hook(rom: bytearray, g: gate.Gate) -> None:
    c = R.find(rom, 1, HOOK, "hudv: the status bar's hearts")
    R.patch(rom, 1, c, HOOK, gate.call(g.fn("VDRAW")) + b"\xEA" * (len(HOOK) - 5), "hudv: the status bar's hearts")
    counter.apply(rom)
