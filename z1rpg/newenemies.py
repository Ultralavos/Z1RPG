"""New enemies (owner 2026-12-23, the test branch; the "New Enemies" flag): the Gambitomizer's, one at a time, in
both modes.

The threat value (owner 2026-12-23), worked out as each new enemy's kind is made (InitObject):
  RPG off   heart containers Link got (past the start's 3) + 2 a triforce piece + the sword (wood 1, white 2,
            magical 3) + the ring (blue 1, red 2)
  RPG on    (LV - 1) / 2 (a point every 2 levels gained) + 2 a triforce piece + the sword (the weapon tier past the
            sticks: wood 1, white 2, magical 3, the recolored one 4) + the ring (blue 1, red 2)

Dark Octoroks (owner 2026-12-23): both red Octoroks ($07, $08) from the seed's value (OFF_AT: 11-13 RPG off; ON_AT:
13-17 RPG on); they drop as the blue Octoroks (group C: NDROP, bank 4 $B0AB):
  - drawn in the overworld's blue Moblin's colors (their six frames on sprite palette 3, the blue Moblin's and the
    Zora's there; owner 2026-12-23: on a screen with a rock or gravestone to push too - its palette record, sent
    the frame before, made the overworld's own again: a pushed block moves in the dark colors);
  - their rocks are red bombs (type $54, unused in the game: the rock's own update, drawn as a bomb) blasting at a
    wall, the room's edge, Link or his shield (the blast: type $29, the game's DoNothing - its update BOMB);
  - RPG off: 4 wood-sword hits of health ($40), a touch of 1 heart, the bomb's 3 hearts;
  - RPG on: the seed's health (18-25), touch (5-7), bomb (25-35) and XP (9-13, the blue Lynel's 11 +/- 2);
    weak to fire (the candles' flames and the Fire Rod's shot x2, the Ice Rod's shot 0, as FIRE_WEAK).
DARKF (each red Octorok's init sets it: 1 dark, 0 not) is what the other parts read; every red Octorok in a room is
made with the same value. Hooks (bank 4): the walkers' shot ($8832, once a shot), a rock's draw ($832A), a shot's
end ($833B); RPG off the spawn's health (fixed bank $FD64: JSR $B000); RPG on z1rpg.enemies' HP calls NDARK.
"""
import random

from . import rom as R, space
from .asm import Asm

ON = []                                 # [1]: the flag on (z1rpg.build)
DARKF = 0x0176                          # (RAM, the stack page's unused bottom) 1: the red Octoroks dark
OFF_AT, ON_AT = (11, 13), (13, 17)      # (owner 2026-12-23) the threat value they turn dark at: the seed's, 12 +/- 1
                                        #  (RPG off), 15 +/- 2 (RPG on)
OCT_SLOW, OCT_FAST, OCT_BLUE, ROCK, ROCKB, BOMB = 0x07, 0x08, 0x09, 0x53, 0x54, 0x29
OFF_HP, OFF_TOUCH, OFF_BOMB = 0x40, 0x01, 0x03   # (RPG off: health; whole hearts)
CUR = {}                                # this seed's: at (the value), and RPG on hp, touch, bomb, xp
DROP_AT, DROP_BYTES = 0xB0AB, bytes.fromhex("a401b93ab0")    # bank 4: the drop group's table read (LDY $01, A the type)

DMG, PALT, FRAMES = 0x7A4A, 0x76DF, 0x7594      # WRAM: damage by type; each frame's palette; each type's frames
WRITE_ITEM_SPRITES, CHECK_COLLISIONS = 0x7915, 0x79D0
UPDATE_TABLE = 0xFBB4                   # bank 7: UpdateObject's table
SPAWN = 0xB179
SHOT_AT, SHOT_BYTES = 0x8832, bytes.fromhex("2079b1")
RDRAW_AT, RDRAW_BYTES = 0x832A, bytes.fromhex("a003e6008810fba900")
REND_AT, REND_BYTES = 0x833B, bytes.fromhex("bd4f03c955f007c956f003ce4c034cb1fe")
PUSHED, PUSH_TYPES = 0x035A, (0x62, 0x65, 0x66)
PUSH_RED = False                        # (owner 2026-12-23: False - dark there too) a screen with a rock or gravestone
                                        #  to push: True the Octoroks red (palette 3 the block's); False the overworld's
                                        #  palettes sent again as a dark one is made (a pushed block moving: dark too)
OW_PALETTES = 0x7A                      # (bank 7 $EAB8) the overworld's palette record ($14: sent at the next NMI)
CLOUD_Y = (0xF3, 0x00, 0x0E, 0, 0, 0, 0xF3, 0x00, 0x0E)
CLOUD_X = (0xF9, 0x0E, 0x07, 0, 0, 0, 0x07, 0xF3, 0xF9)
LABELS = {}


def on() -> bool:
    return bool(ON)


def roll(seed, rpg: bool) -> dict:
    """The dark Octorok's numbers: its own stream (no other roll moves)."""
    rng = random.Random(f"z1rpg-newenemies-{seed}")
    CUR.clear()
    CUR.update(hp=rng.randint(18, 25), touch=rng.randint(5, 7), bomb=rng.randint(25, 35), xp=rng.randint(9, 13))
    CUR["at"] = rng.randint(*(ON_AT if rpg else OFF_AT))
    return CUR


def _wram(rom, addr) -> int:
    return rom[R.off(1, addr + 0x3870)]


def dark_check(a, label_yes, label_no) -> None:
    """Y a type: on to label_yes for a dark red Octorok, else label_no (A lost)."""
    a.b(0xC0, OCT_SLOW).br(0xF0, label_yes + "_t").b(0xC0, OCT_FAST).br(0xD0, label_no)
    a.label(label_yes + "_t").abs(0xAD, DARKF).br(0xF0, label_no).br(0xD0, label_yes)


def apply(rom: bytearray, rpg: bool) -> dict:
    """Bank 4's part (before z1rpg.enemies in RPG on: its HP calls NDARK, its table TGET)."""
    from .stats import LV
    from .stick import TIER
    ofirst = _wram(rom, FRAMES + OCT_SLOW + 1)
    on_ = _wram(rom, FRAMES + OCT_BLUE + 1) - ofirst
    assert ofirst == _wram(rom, FRAMES + OCT_FAST + 1) and on_ == 6, (ofirst, on_)
    opal = _wram(rom, PALT + ofirst) & 0x03
    a = Asm(space.next_free(rom, "bank4"))
    # NDARK (a red Octorok made; X, Y kept): DARKF by the threat value, its frames' palette
    a.label("ndark").b(0x98, 0x48).abs(0x20, "nval").abs(0xAC, DARKF)
    a.abs(0x4C, "nd_d")
    # NVAL: DARKF by the threat value (X kept; Y lost)
    a.label("nval").b(0xA0, 0x00).abs(0xAD, 0x0671)
    a.label("nd_l").b(0x0A).br(0x90, "nd_n").b(0xC8, 0xC8)
    a.label("nd_n").b(0xC9, 0x00).br(0xD0, "nd_l").b(0x98, 0x18).abs(0x6D, 0x0662).abs(0x8D, DARKF)
    if rpg:
        a.abs(0xAD, TIER).b(0x38, 0xE9, 0x01).br(0x90, "nd_s")         # (the tier - 1: the sticks 0)
        a.b(0x18).abs(0x6D, DARKF).abs(0x8D, DARKF)
        a.label("nd_s").abs(0xAD, LV).b(0x38, 0xE9, 0x01, 0x4A, 0x18).abs(0x6D, DARKF)
    else:
        a.abs(0xAD, 0x0657).b(0x18).abs(0x6D, DARKF).abs(0x8D, DARKF)
        a.abs(0xAD, 0x066F).b(0x4A, 0x4A, 0x4A, 0x4A, 0x38, 0xE9, 0x02).br(0x90, "nd_h")
        a.b(0x18).abs(0x6D, DARKF).abs(0x8D, DARKF)
        a.label("nd_h").abs(0xAD, DARKF)
    a.b(0xA0, 0x00, 0xC9, CUR["at"]).br(0x90, "nv_d").b(0xC8)
    a.label("nv_d").abs(0x8C, DARKF).b(0x60)
    a.label("nd_d")
    if not rpg:                          # (RPG off: the touch by the game's table)
        a.b(0xA9, _wram(rom, DMG + OCT_SLOW)).b(0xC0, 0x00).br(0xF0, "nd_t").b(0xA9, OFF_TOUCH)
        a.label("nd_t").abs(0x8D, DMG + OCT_SLOW).abs(0x8D, DMG + OCT_FAST)
    a.b(0x8A, 0x48).b(0xC0, 0x00).br(0xF0, "nd_q0").b(0xA5, 0x10).br(0xD0, "nd_q0")   # (in a level: red)
    a.abs(0x20, "spc")
    if PUSH_RED:
        a.br(0xB0, "nd_q0")
    else:                                # (owner 2026-12-23) a push screen: the overworld's palettes sent again (the
        a.br(0x90, "nd_p0").b(0xA5, 0x14).br(0xF0, "nd_ps")              #  block's, pending or sent: $20 / $22 / $24)
        for r in (0x20, 0x22, 0x24):
            a.b(0xC9, r).br(0xF0, "nd_ps")
        a.br(0xD0, "nd_p0")
        a.label("nd_ps").b(0xA9, OW_PALETTES, 0x85, 0x14)
    a.label("nd_p0").b(0xA2, on_ - 1)
    a.label("nd_p").abs(0xBD, PALT + ofirst).b(0x09, 0x03).abs(0x9D, PALT + ofirst).b(0xCA).br(0x10, "nd_p")
    a.br(0x30, "nd_o")
    a.label("nd_q0").b(0xA2, on_ - 1)
    a.label("nd_q").abs(0xBD, PALT + ofirst).b(0x29, 0xFC, 0x09, opal).abs(0x9D, PALT + ofirst).b(0xCA)
    a.br(0x10, "nd_q")
    a.label("nd_o").b(0x68, 0xAA, 0x68, 0xA8, 0x60)
    # SPC: C set on an overworld screen with a rock or gravestone to push, or in a level (palette 3 not the
    # overworld's); X, Y kept
    a.label("spc").b(0xA5, 0x10).br(0xD0, "sp_y").abs(0xAD, PUSHED)
    for t in PUSH_TYPES:
        a.b(0xC9, t).br(0xF0, "sp_y")
    a.b(0x18, 0x60)
    a.label("sp_y").b(0x38, 0x60)
    if rpg:
        # TGET (Y a type below $4B): A the seed's health for it (z1rpg.enemies' table), a dark one's CUR["hp"]
        a.label("tget")
        dark_check(a, "tg_d", "tg_n")
        a.label("tg_d").b(0xA9, CUR["hp"], 0x60)
        a.label("tg_n").abs(0xB9, 0x0000)   # (patched: z1rpg.enemies' table)
        LABELS["tget_tbl"] = a.org + len(a.out) - 2
        a.b(0x60)
    else:
        # NOFF (the spawn's health, fixed bank $FD64, bank 4 in): the game's; a dark one's OFF_HP
        a.label("noff").abs(0x20, 0xB000).b(0x48, 0xA5, 0x00, 0xC9, OCT_SLOW).br(0xF0, "no_d")
        a.b(0xC9, OCT_FAST).br(0xD0, "no_o")
        a.label("no_d").abs(0x20, "ndark").abs(0xAD, DARKF).br(0xF0, "no_o").b(0x68, 0xA9, OFF_HP, 0x60)
        a.label("no_o").b(0x68, 0x60)
    # NDROP (the drop group's table read; A the type): a dark Octorok drops as the blue ones (group C, 2)
    a.label("ndrop").b(0xC9, OCT_SLOW).br(0xF0, "dr_d").b(0xC9, OCT_FAST).br(0xD0, "dr_n")
    a.label("dr_d").abs(0xAC, DARKF).br(0xF0, "dr_n").b(0xA0, 0x02, 0x84, 0x01)
    a.label("dr_n").b(0xA4, 0x01).abs(0xB9, 0xB03A).b(0x60)
    # SHOT (the walkers' shot, once a shot; X the shooter, the new shot's slot $59): a dark Octorok's rock is a
    # red bomb (ROCKB)
    a.label("shot").abs(0x20, SPAWN).br(0x90, "sh_r").b(0xA4, 0x59).abs(0xB9, 0x034F).b(0xC9, ROCK).br(0xD0, "sh_s")
    a.abs(0xBD, 0x034F).b(0xC9, OCT_BLUE).br(0xB0, "sh_s").abs(0xAD, DARKF).br(0xF0, "sh_s")
    a.b(0xA9, ROCKB).abs(0x99, 0x034F)
    a.label("sh_s").b(0x38)
    a.label("sh_r").b(0x60)
    # RDRAW (a rock's draw, Y its type; the game's loop of four INC $00 made an add): a red bomb is drawn as a bomb,
    # or on the shield blasts
    a.label("rdraw").b(0xA5, 0x00, 0x18, 0x69, 0x04, 0x85, 0x00, 0xC0, ROCKB).br(0xF0, "rd_b").b(0xA9, 0x00, 0x60)
    a.label("rd_b").b(0x68, 0x68, 0xB5, 0xAC, 0x29, 0xF0, 0xC9, 0x30).br(0xD0, "rd_d")
    a.abs(0xCE, 0x034C).abs(0x4C, "boom")
    a.label("rd_d").b(0xA9, 0x00).abs(0x4C, "draw")
    # REND (a shot's end: a wall, the room's edge, Link): a red bomb blasts
    a.label("rend").abs(0xBD, 0x034F).b(0xC9, ROCKB).br(0xF0, "re_b")
    a.b(0xC9, 0x55).br(0xF0, "re_k").b(0xC9, 0x56).br(0xF0, "re_k").abs(0x4C, REND_AT + 11)
    a.label("re_k").abs(0x4C, REND_AT + 14)
    a.label("re_b").abs(0xCE, 0x034C).abs(0x4C, "boom")
    # BOOM: the object X becomes a red bomb, blasting (Z set)
    a.label("boom").b(0xA9, BOMB).abs(0x9D, 0x034F).b(0xA9, 0x02, 0x95, 0xAC, 0xA9, 0x10, 0x95, 0x28)
    a.b(0xA9, 0xFF).abs(0x9D, 0x04B2).b(0x95, 0x98).b(0xA9, 0x10).abs(0x8D, 0x0603)
    a.abs(0xBD, 0x04BF).b(0x09, 0x20).abs(0x9D, 0x04BF).b(0xA9, 0x00, 0x60)        # (no weapon checks)
    # BOMB (type $29's update, X): 2 big cloud (the blast), 3 small clouds, then gone
    a.label("bomb").b(0xB5, 0x28).br(0xD0, "b_draw")
    a.b(0xB5, 0xAC, 0xC9, 0x03).br(0x90, "b_next")
    a.b(0xA9, 0x00).abs(0x9D, 0x034F).b(0x95, 0xAC, 0x60)                         # gone
    a.label("b_next").b(0xF6, 0xAC, 0xA9, 0x10, 0x95, 0x28)
    a.label("b_draw").b(0xB5, 0xAC, 0xC9, 0x02).br(0xD0, "b_nohit").abs(0x20, "hit")
    a.label("b_nohit").b(0xB5, 0x70, 0x85, 0x00, 0xB5, 0x84, 0x85, 0x01)
    a.b(0xB5, 0xAC, 0x38, 0xE9, 0x01).abs(0x20, "draw")                          # 1 big, 2 small
    a.b(0xB5, 0xAC, 0xC9, 0x02).br(0x90, "b_r").b(0xA0, 0x02)
    a.label("c_lp").b(0x98, 0x48, 0xA5, 0x15, 0x4A).br(0x90, "c_set").b(0x98, 0x18, 0x69, 0x06, 0xA8)
    a.label("c_set").b(0xB5, 0x84, 0x18).abs(0x79, "cy").b(0x85, 0x01)
    a.b(0xB5, 0x70, 0x18).abs(0x79, "cx").b(0x85, 0x00)
    a.b(0xB5, 0xAC, 0x38, 0xE9, 0x01).abs(0x20, "draw")
    a.b(0x68, 0xA8, 0x88).br(0x10, "c_lp")
    a.label("b_r").b(0x60)
    # the blast on Link: within $18 on both axes, the game's own contact check (the bomb moved onto Link for it)
    a.label("hit").b(0xA5, 0x70, 0x38, 0xF5, 0x70).abs(0x20, "abs").b(0xC9, 0x18).br(0xB0, "h_r")
    a.b(0xA5, 0x84, 0x38, 0xF5, 0x84).abs(0x20, "abs").b(0xC9, 0x18).br(0xB0, "h_r")
    a.b(0xB5, 0x70, 0x48, 0xB5, 0x84, 0x48, 0xA5, 0x70, 0x95, 0x70, 0xA5, 0x84, 0x95, 0x84)
    a.abs(0x20, CHECK_COLLISIONS)
    a.b(0x68, 0x95, 0x84, 0x68, 0x95, 0x70)
    a.label("h_r").b(0x60)
    a.label("abs").br(0xB0, "a_r").b(0x49, 0xFF, 0x69, 0x01)
    a.label("a_r").b(0x60)
    # DRAW: frame A of the bomb item at [00] / [01], red
    a.label("draw").b(0x85, 0x0C, 0xA9, 0x00, 0x85, 0x0F, 0xA9, 0x02, 0x85, 0x04, 0x85, 0x05, 0xA0, 0x01)
    a.abs(0x4C, WRITE_ITEM_SPRITES)
    a.label("cy").b(*CLOUD_Y)
    a.label("cx").b(*CLOUD_X)
    code = a.final()
    assert space.alloc(rom, "bank4", code) == a.org
    L = a.labels
    LABELS.update(L)
    R.expect(rom, R.off(7, 0xEA9A), bytes([0xAD, PUSHED & 0xFF, PUSHED >> 8, 0xC9, PUSH_TYPES[1], 0xF0, 0x28, 0xC9,
                                          PUSH_TYPES[2], 0xF0, 0x06, 0xC9, PUSH_TYPES[0]]), "newenemies: the pushed block's palette")
    R.patch(rom, 4, SHOT_AT, SHOT_BYTES, bytes([0x20, L["shot"] & 0xFF, L["shot"] >> 8]), "newenemies: the walkers' shot")
    R.patch(rom, 4, RDRAW_AT, RDRAW_BYTES, bytes([0x20, L["rdraw"] & 0xFF, L["rdraw"] >> 8, 0x4C, (RDRAW_AT + 9) & 0xFF,
                                                  (RDRAW_AT + 9) >> 8, 0xEA, 0xEA, 0xEA]), "newenemies: a rock's draw")
    R.patch(rom, 4, REND_AT, REND_BYTES[:3], bytes([0x4C, L["rend"] & 0xFF, L["rend"] >> 8]), "newenemies: a shot's end")
    R.expect(rom, R.off(4, REND_AT), bytes([0x4C, L["rend"] & 0xFF, L["rend"] >> 8]) + REND_BYTES[3:], "newenemies: a shot's end")
    t2 = R.off(7, UPDATE_TABLE) + 2 * ROCKB
    assert rom[t2:t2 + 2] == rom[R.off(7, UPDATE_TABLE) + 2 * ROCK:R.off(7, UPDATE_TABLE) + 2 * ROCK + 2], "type $54"
    t = R.off(7, UPDATE_TABLE) + 2 * BOMB
    assert rom[t:t + 2] == rom[R.off(7, UPDATE_TABLE):R.off(7, UPDATE_TABLE) + 2], "type $29: DoNothing"
    rom[t:t + 2] = bytes([L["bomb"] & 0xFF, L["bomb"] >> 8])
    for ty in (ROCKB, BOMB):            # (the touch: the blast's - RPG on, stats' DMG_HP)
        d = R.off(1, DMG + 0x3870 + ty)
        assert rom[d] == 0x80, hex(rom[d])
        rom[d] = OFF_BOMB
    R.patch(rom, 4, DROP_AT, DROP_BYTES, bytes([0x20, L["ndrop"] & 0xFF, L["ndrop"] >> 8, 0xEA, 0xEA]),
            "newenemies: the drop group")
    if not rpg:
        c = R.find(rom, 7, bytes.fromhex("b94efb2000b0"), "newenemies: the spawn's health")   # (its STA: z1rpg.enemymix's)
        R.patch(rom, 7, c + 3, bytes.fromhex("2000b0"), bytes([0x20, L["noff"] & 0xFF, L["noff"] >> 8]),
                "newenemies: the spawn's health")
    return L


def spoiler() -> str:
    if not ON:
        return ""
    from . import mode
    s = "\nNew enemies:\n"
    if mode.RPG:
        s += (f"  dark Octoroks (threat value {CUR['at']}): {CUR['hp']} health, touch {CUR['touch']}, red bomb "
              f"{CUR['bomb']}, {CUR['xp']} XP, weak to fire\n")
    else:
        s += f"  dark Octoroks (threat value {CUR['at']}): 4 hits, touch 1 heart, red bomb 3 hearts\n"
    return s
