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
    wall, the room's edge, Link or his shield (the blast: type $29, the game's DoNothing - its update BOMB); at most
    MAX_BOMBS of them out at once (owner 2026-12-23: lag), past that a plain rock;
  - RPG off: 4 wood-sword hits of health ($40), a touch of 1 heart, the bomb's 3 hearts;
  - RPG on: the seed's health (18-25), touch (5-7), bomb (25-35) and XP (9-13, the blue Lynel's 11 +/- 2);
    weak to fire (the candles' flames and the Fire Rod's shot x2, the Ice Rod's shot 0, as FIRE_WEAK).
Darkernuts (owner 2026-12-23): every red Darknut ($0B) from the seed's value (OFF_K_AT: 15-17 RPG off; ON_K_AT: 16-20
RPG on); blue Darknuts as they are; the red one's drop group (C, the bomb group) kept:
  - drawn in the dark colors (its six frames on sprite palette 3: in a level the colors sent - palette 3 is the
    bosses', a boss room sends its own; on the overworld (the enemy shuffle) as the dark Octoroks);
  - at the red Darknut's speed; lined up with Link (the walkers' turn: FACE) it stops and throws, as the 2Q Stalfos
    do (their pause, $0451,X: WALK), its sword going four ways at once (SW4) - only with 3 monsters or fewer in
    the room, no sword out, at most 2 stopping;
  - RPG off: 6 hits ($60), a touch of 2 hearts, its sword the game's (2 hearts);
  - RPG on: the seed's health (30-40), touch (22-27), sword (25-35, any sword while one is in the room), XP (8-12);
    no weakness.
The Pink Devil Aquamentus (owner 2026-12-23): Aquamentus from the seed's value (OFF_P_AT: 15-17 RPG off; ON_P_AT:
16-20 RPG on), as the Gambitomizer's rose one:
  - Rose A (ROSE_COLORS: palette 3, it and its fairies); its fireballs the game's;
  - waves of the evil fairy twins (type FAIRY: across the room on rows of their own from a puff at either wall,
    ROSE_FIRST frames after it appears, then each the gap after the last one's gone - shorter as its health goes;
    4 or 5; the clock stops them; weapons pass through them);
  - its rush: every RUSH_T frames out left to RUSH_X, then back to RUSH_HOME (its own pacing not meanwhile);
  - bombs pass through it; the boomerang stuns it (the clock's freeze while stunned);
  - RPG off: 12 hits ($C0), a touch of 2 hearts, the fairies 2, its fireball 1 (the game's $55, back to the game's
    as anything else is made);
  - RPG on: the seed's health (60-75), touch (25-35), fairies (30-40), fireball (20-30), XP (25-35).
  Bank 8 (through the gate): PDI its start, PDFR its frame, FYDR a fairy's move and draw.
The firebat Digdogger (owner 2026-12-24): the single Digdogger ($39) from the Pink Devil's value, as the
Gambitomizer's plum one: the purple Gohma's colors; the recorder shrinks it as ever, then as its mini comes out the
room goes dark and D1_KEESE Keese (purple, palette 3) appear at random squares, not by Link (weapons pass through
them their first D1_IMMUNE frames; their kills don't count, no XP); a bite does D1_BITE and leaves a flame there
(the Keese a FAIRY in state 2); the mini waits (a FAIRY in state 3) till the last is gone, then the lights and the
mini (12 hits / the seed's 90-110); every D1_SHOT frames it sends a Gohma bat at Link (a FAIRY in state 1, BAT_MAX
out at most); no statue fire in the dark. RPG on: touch 35-45, bite 25-35, bat 20-30, the mini's XP its own + 10.
The dark Patra (owner 2026-12-24): both Patras ($47, $48) from the seed's value (OFF_T_AT: 17-19 RPG off; ON_T_AT:
18-22 RPG on), as the Gambitomizer's Darkernut Patra: the dark colors on its center (its frame on palette 3)
and its eyes (their draw's palette: OPAL); every PAT_T frames (not on the clock) its center fires the red
Wizzrobe's beam, one for each two of its 8 eyes gone - the first at Link, then the opposite way, then across (PTICK
-> bank 8's PFIRE). RPG off: touch 2 hearts (the game's), beams 2 hearts (the game's $59 back as anything else is
made); RPG on: center 80-100, eyes 35-45, touch 45-55 / 35-45, beams 30-40, 225 XP. (The Digdoggers are all
ICE_WEAK already - z1rpg.abilities.)
The bone grey Manhandla (owner 2026-12-24): Manhandla ($3C) from the dark Patra's value (its own roll), as the
Gambitomizer's: Bombamentus' colors (palette 3: MPAL); its heads shoot nothing (MSHOT); each volley (STATUE_TIMES
apart) a red bomb for each head still on, GM_GAP frames apart (24: 16 lagged in RPG on), the first on Link's square,
the rest on random ones; bombs don't hurt it (its parts' masks). RPG off 6 hits a head, touch 2 hearts, bombs 3;
RPG on 50-65 a head, touch 25-35, bombs 30-40, XP 25-35. Bank 8's GMFR (from MANU, its first part only).
Bomber Wizzrobes (owner 2026-12-24): the red Wizzrobes ($24) from the seed's value (OFF_W_AT 19-21, ON_W_AT 20-24),
as the Gambitomizer's: the dark colors (palette 3); WIZ_DROP into its visible time it leaves a red bomb where it
stands (WDROP), and one as it dies (RPG off WDEATH, bank 7 $FCBD; RPG on stats' KILL) - at most WIZ_BOMBS out, none
within 16 px of another; bombs don't hurt it, of the fires only the candles' flames do (WCHK: the blue's third hit
kills it - RPG off 4 a hit of its 12 - the red's first; the Fire Rod none, as every Wizzrobe). RPG off 12 hits,
touch 2 hearts, bombs 3; RPG on 45-55, touch 25-30, bombs 30-40, XP its own + 5.
The frost Gleeok (owner 2026-12-24): every Gleeok ($42-$45) from the seed's value (OFF_G_AT 21-23, ON_G_AT 26-30),
as the Gambitomizer's: ice colors (palettes 3 and 2: it, its flying heads, the bursts); a head on its neck shoots an
ice flame FG_AHEAD px below it instead of a fireball (GSH -> bank 8's FGS; FG_MAX up), its fuse FROST_FUSE frames,
then a red bomb's blast; a neck dying drops one next to Link; a head on its neck is hurt only by fire and the
wand's (the Fire Rod's) shot - slot 5's mask; Link frozen FREEZE_T frames (no input: bank 5's LFZ, his colors ice)
by a burst within $18, by its touch (hurt within $18 of it or a head on its neck) or his sword's swing at a head
on its neck. RPG off touch 4 hearts, bursts 2; RPG on heads x 1.25 (z1rpg.enemies' G1 / G2), touch 25-35, bursts
30-40, XP x 1.25. Bank 8's FGFR from its update (GLU).
DARKF (each red Octorok's init sets it: 1 dark, 0 not) is what the other parts read; every red Octorok in a room is
made with the same value. Hooks (bank 4): the walkers' shot ($8832, once a shot), a rock's draw ($832A), a shot's
end ($833B); RPG off the spawn's health (fixed bank $FD64: JSR $B000); RPG on z1rpg.enemies' HP calls NDARK.
"""
import random

from . import rom as R, space
from .asm import Asm
from .gate import GATE

ON = []                                 # [1]: the flag on (z1rpg.build)
DARKF = 0x0176                          # (RAM, the stack page's unused bottom) 1: the red Octoroks dark
OFF_AT, ON_AT = (11, 13), (13, 17)      # (owner 2026-12-23) the threat value they turn dark at: the seed's, 12 +/- 1
                                        #  (RPG off), 15 +/- 2 (RPG on)
OCT_SLOW, OCT_FAST, OCT_BLUE, ROCK, ROCKB, BOMB = 0x07, 0x08, 0x09, 0x53, 0x54, 0x29
OFF_HP, OFF_TOUCH, OFF_BOMB = 0x40, 0x01, 0x03   # (RPG off: health; whole hearts)
LIT_T = 0x30                            # a dropped red bomb's lit frames before its blast (the Gambitomizer's)
MAX_BOMBS = 2                           # (owner 2026-12-23: lag) red bombs and blasts out at once; past that rocks
KNUT, KNUT_BLUE, SWORD = 0x0B, 0x0C, 0x57       # the red Darknut (the Darkernut), the blue; the thrown sword
KNUTF, SUM, CNT, PALF = 0x0178, 0x0177, 0x0179, 0x017A   # (RAM, the stack page's unused bottom) 1: the red Darknuts
                                        #  dark; scratch; scratch; the frame the dark colors went
OFF_K_AT, ON_K_AT = (15, 17), (16, 20)  # (owner 2026-12-23) the Darkernut's value: 16 +/- 1, 18 +/- 2
KNUT_HP, KNUT_TOUCH = 0x60, 0x02        # (RPG off: 6 hits, 2 hearts; its sword the game's $57: 2 hearts)
KNUT_SPEED = 0x20                       # the red Darknut's
MAX_PAUSING, MAX_MONSTERS, MONSTERS = 2, 3, 0x50   # (throws with 3 monsters or fewer: types below $50)
WALK_AT, WALK_BYTES = 0x9B4D, bytes.fromhex("206e80")     # bank 4: the Darknuts' update: JSR the walk
WALK, PAUSE = 0x806E, 0x939A            # bank 4: the walk; the Stalfos' pause and throw
FACE_AT, FACE_BYTES = 0x80F5, bytes.fromhex("9498b518")    # bank 4: the walkers' turn to face Link
SW_AT = 0x93C6                          # bank 4: the Stalfos' pause's throw (JSR SPAWN)
DARK_COLORS = (0x0F, 0x1C, 0x16)        # the overworld blue Moblin's (black, blue, red)
# (owner 2026-12-23) the Pink Devil Aquamentus
AQUA, FAIRY, FIRE = 0x3D, 0x19, 0x55    # Aquamentus; the fairy twins (type $19, the game's DoNothing); its fireball
PDF, ROT, PDH = 0x017B, 0x017C, 0x017D  # (RAM) 1: Aquamentus the Pink Devil; the next wave's timer; its first health
OFF_P_AT, ON_P_AT = (15, 17), (16, 20)  # (owner 2026-12-23) its value: 16 +/- 1, 18 +/- 2
PD_HP, PD_TOUCH, PD_FIRE, PD_FAIRY = 0xC0, 0x02, 0x01, 0x02   # (RPG off: 12 hits; 2 hearts, 1, 2)
ROSE_COLORS = (0x05, 0x25, 0x35)        # (Rose A: maroon, hot pink, pale pink - palette 3, it and its fairies)
ROSE_SPD, ROSE_FIRST, ROSE_X = 3, 120, (0x20, 0xD0)
ROSE_GAPS = (120, 90, 60)               # the gap after a wave's gone: its health over 3/4, over 1/2, else
ROSE_ROWS = (0x5D, 0x6D, 0x7D, 0x8D, 0x9D, 0xAD, 0xBD)
FAIRY_TILES, FAIRY_ATTR = (0x50, 0x52), 0xA9   # (the fairy's two frames side by side; no weapon touches them)
RUSH_T, RUSH_SPD, RUSH_X, RUSH_HOME = 240, 2, 0x30, 0xB0   # (its rush: every RUSH_T frames out left, then back)
BOMB_BIT, BOOM_BIT = 0x08, 0x02         # (an object's $04B2 weapon mask: set - that weapon passes)
AQ_UPDATE, AQ_SHOOT, AQ_REST = 0x9786, 0x978E, 0x9791   # bank 4: its update; past its pacing; past its volley too
FAIRY_TOUCH, FIND_SLOT = 0x7AA7, 0xFEBB  # (the cave flame's touch, bank 4 in; an empty slot: Y)
FN = {}                                 # the gate's numbers for bank 8's routines (z1rpg.gate)
# (owner 2026-12-24) the firebat Digdogger: the single one ($39), its mini ($18); the dark's Keese
DIG1, DMINI, KEESE = 0x39, 0x18, 0x1B
D1F, D1ROOM, D1SAVE, D1CNT, D1T, D1KILL = 0x017E, 0x017F, 0x0180, 0x0181, 0x0182, 0x0183   # (RAM) the phase (1 the
                                        #  big one, 2 the dark, 3 the mini); its room; the mini's $AC; frames in the
                                        #  dark; the bats' timer; the room's kills as the dark began
KILLS = 0x034F                          # (ObjType[0]: the room's kills)
D1_HP, D1_BITE, D1_BAT = 0xC0, 0x02, 0x01   # (RPG off: the mini 12 hits; the Keese's bite 2 hearts, a bat 1)
D1_KEESE, D1_SHOT, D1_IMMUNE, D1_DARK, BAT_MAX, FLAME_T, BAT_SPEED = 6, 64, 75, 11, 6, 90, 0x180
PURPLE_COLORS = (0x04, 0x14, 0x30)      # (the purple Gohma's: dark purple, purple, white - palette 3)
FADE = 0x6B7E + 0x7C                    # WRAM LevelInfo's fade: steps of palettes 2, 3 (PPU $3F08)
FLAME_TILES = (0x5C, 0x5C)              # (a flame: the candle's)
BAT_TILES = (0x9A, 0x9C)                # (a Gohma bat: the Keese's two frames - its tile, mirrored on the right)
# (owner 2026-12-24) the dark Patra: both ($47, $48), their eyes ($25, $26); the red Wizzrobe's beam
PATRA, EYES, BEAM = (0x47, 0x48), (0x25, 0x26), 0x59
PATF, PTIME = 0x0184, 0x0185            # (RAM) 1: the Patras dark; the beams' timer
OFF_T_AT, ON_T_AT = (17, 19), (18, 22)  # (owner 2026-12-24) its value: 18 +/- 1, 20 +/- 2
PAT_T, PAT_FRAME, PAT_BEAM = 120, 200, 0x02   # (every 2 seconds; its center's frame; RPG off its beam 2 hearts)
PAT_DIRS = (1, 2, 4, 8, 2, 1, 4, 8, 4, 8, 1, 2, 8, 4, 1, 2)   # (first R, L, D, U: then the opposite, then across)
OPAL_AT, OPAL_BYTES = 0xAC71, bytes.fromhex("208679")     # bank 4: an eye's draw (JSR $7986: palette 2)
PTICK_AT, PAT_UPD = 0xAB66, 0xABAE                         # bank 4: its center's update's JSR $ABAE
# (owner 2026-12-24) the bone grey Manhandla ($3C: its center and heads)
MANH = 0x3C
MANF, MPREV, MBITE, MIMM = 0x0186, 0x0187, 0x0188, 0x0189   # (RAM) 1: bone grey; the next volley's timer; the
                                        #  volley's bombs left; their gap
GREY_COLORS = (0x00, 0x10, 0x30)        # (Bombamentus': shade, body, highlight - palette 3)
GM_GAP, GM_FIRST, M_HP, M_TOUCH = 24, 60, 0x60, 0x02   # (RPG off: 6 hits a head, touch 2 hearts; the bombs 3)
STATUE_TIMES = (0x50, 0x80, 0xF0, 0x60)  # (the volleys' gaps: the statues' reloads, bank 4 $8639)
MSHOT_AT, MSHOT_BYTES = 0xA217, bytes.fromhex("a95620af82")    # bank 4: a head's fireball
MPAL_AT, MPAL_BYTES = 0xA2F6, bytes.fromhex("29800901208879")  # its draw: AND #$80 / ORA #1 / JSR $7988
MAN_UPDATE = 0xA187
# (owner 2026-12-24) the Bomber Wizzrobes: the red ones ($24, the teleporting ones)
WIZ, WIZF = 0x24, 0x018A
OFF_W_AT, ON_W_AT = (19, 21), (20, 24)  # (owner 2026-12-24) its value: 20 +/- 1, 22 +/- 2
WIZ_HP, WIZ_TOUCH, WIZ_BLUE_OFF = 0xC0, 0x02, 0x40   # (RPG off: 12 hits, touch 2 hearts; the blue candle 4 a hit)
WIZ_DROP, WIZ_MASK, WIZ_BOMBS = 0x84, 0xDE, 3   # (its visible time's drop; the mask: fire hurts ($20), bombs don't
                                        #  ($08); red bombs out at most)
WDROP_AT, WDROP_BYTES = 0xA035, bytes.fromhex("b5acc9b0")                    # bank 4: its visible time's count
WCHK_AT, WCHK_BYTES = 0xA052, bytes.fromhex("a01020dc7ca01120dc7c")        # its bomb / fire checks
WDEATH_AT = 0xFCBD                      # bank 7: the death's kill count (RPG off: LDA $034F,X)
CHECK_BF, COLLIDE, HIT, KNOCK, CANDLE = 0x7CDC, 0x7DFB, 0x7C16, 0x7E26, 0x065B
# (owner 2026-12-24) the frost Gleeok: every Gleeok ($42-$45; its flying heads $46)
GLEEOKS = (0x42, 0x43, 0x44, 0x45)
GLF, STUN, GLN = 0x018B, 0x018C, 0x018D  # (RAM) 1: frost; Link frozen, frames left; the dead necks seen
OFF_G_AT, ON_G_AT = (21, 23), (26, 30)  # (owner 2026-12-24) the dark Patra's + 4 (RPG off), + 8 (RPG on)
FROST_COLORS = (0x11, 0x21, 0x30)       # (dark blue, ice blue, white - palettes 3 and 2: it, its flying heads)
ICE_LINK, LINK_REST, LINK_PAL = (0x21, 0x30, 0x11), (0x27, 0x17), 0x6B92   # (frozen Link; his own; his tunic)
PAL2 = 0x6B7E + 3 + 16 + 8 + 1          # (WRAM LevelInfo: sprite palette 2's three colors)
FROST_FUSE, FREEZE_T, FG_MAX, FG_AHEAD = 200, 90, 3, 0x10
FROST_HIT, FROST_BLAST = 0x04, 0x02     # (RPG off: its touch 4 hearts, an ice flame's burst 2)
FIRE_BIT, WAND_BIT = 0x20, 0x10         # (the mask bits that let fire and the wand's shot through)
GLEE_UPDATE, GSHOT_AT, GSHOT_BYTES = 0xA4DE, 0xA52A, bytes.fromhex("a95620af82")   # bank 4: its update; a head's shot
NECK_X, NECK_Y, DEAD_NECKS, NECK_BIT = 0xA4C6, 0xA4CE, 0x0511, 0xE6BE
TT, TV = 0x018E, 0x018F                 # (RAM) TGET's type and value
LINK_IN_AT = 0xEDBF                     # bank 7: Link's update, bank 5 in: JSR $B29A (his input step)
INITOBJ = 0xFD41                        # (fixed bank, bank 4 in: InitObject for the slot $0340, its type in)
BUF = 0x0301                            # the tile buffer's length (its data from $0302)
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
    # (owner 2026-12-23) the Darkernut: RPG on health 30-40, touch 22-27, sword 25-35, XP 8-12
    CUR.update(k_hp=rng.randint(30, 40), k_touch=rng.randint(22, 27), k_sword=rng.randint(25, 35),
               k_xp=rng.randint(8, 12), k_at=rng.randint(*(ON_K_AT if rpg else OFF_K_AT)))
    # (owner 2026-12-23) the Pink Devil: RPG on health 60-75, touch 25-35, fairy 30-40, fireball 20-30, XP 25-35
    CUR.update(p_hp=rng.randint(60, 75), p_touch=rng.randint(25, 35), p_fairy=rng.randint(30, 40),
               p_fire=rng.randint(20, 30), p_xp=rng.randint(25, 35), p_at=rng.randint(*(ON_P_AT if rpg else OFF_P_AT)))
    # (owner 2026-12-24) the firebat Digdogger: RPG on the mini 90-110, touch 35-45, the Keese's bite 25-35, a bat
    # 20-30, the mini's XP its own + 10; the Pink Devil's threat value
    CUR.update(d_hp=rng.randint(90, 110), d_touch=rng.randint(35, 45), d_bite=rng.randint(25, 35),
               d_bat=rng.randint(20, 30), d_at=rng.randint(*(ON_P_AT if rpg else OFF_P_AT)))
    # (owner 2026-12-24) the dark Patra: RPG on center 80-100, each eye 35-45, touch 45-55 / 35-45, beam 30-40, 225 XP
    CUR.update(t_hp=rng.randint(80, 100), t_eye=rng.randint(35, 45), t_touch=rng.randint(45, 55),
               t_etouch=rng.randint(35, 45), t_beam=rng.randint(30, 40), t_xp=225,
               t_at=rng.randint(*(ON_T_AT if rpg else OFF_T_AT)))
    # (owner 2026-12-24) the bone grey Manhandla: RPG on 50-65 a head, touch 25-35, bombs 30-40, XP 25-35; the
    # dark Patra's threat value
    CUR.update(m_hp=rng.randint(50, 65), m_touch=rng.randint(25, 35), m_bomb=rng.randint(30, 40),
               m_xp=rng.randint(25, 35), m_at=rng.randint(*(ON_T_AT if rpg else OFF_T_AT)))
    # (owner 2026-12-24) the Bomber Wizzrobe: RPG on 45-55, touch 25-30, bombs 30-40, XP its own + 5
    CUR.update(w_hp=rng.randint(45, 55), w_touch=rng.randint(25, 30), w_bomb=rng.randint(30, 40),
               w_at=rng.randint(*(ON_W_AT if rpg else OFF_W_AT)))
    # (owner 2026-12-24) the frost Gleeok: RPG on heads x 1.25, touch 25-35, an ice flame's burst 30-40, XP x 1.25
    CUR.update(g_touch=rng.randint(25, 35), g_blast=rng.randint(30, 40),
               g_at=rng.randint(*(ON_G_AT if rpg else OFF_G_AT)))
    return CUR


def _wram(rom, addr) -> int:
    return rom[R.off(1, addr + 0x3870)]


def dark_check(a, label_yes, label_no) -> None:
    """Y a type: on to label_yes for a dark red Octorok, else label_no (A lost)."""
    a.b(0xC0, OCT_SLOW).br(0xF0, label_yes + "_t").b(0xC0, OCT_FAST).br(0xD0, label_no)
    a.label(label_yes + "_t").abs(0xAD, DARKF).br(0xF0, label_no).br(0xD0, label_yes)


def knut_check(a, label_yes, label_no) -> None:
    """Y a type: on to label_yes for a Darkernut (a dark red Darknut), else label_no (A lost)."""
    a.b(0xC0, KNUT).br(0xD0, label_no).abs(0xAD, KNUTF).br(0xF0, label_no).br(0xD0, label_yes)


def pd_check(a, label_yes, label_no) -> None:
    """Y a type: on to label_yes for the Pink Devil, else label_no (A lost)."""
    a.b(0xC0, AQUA).br(0xD0, label_no).abs(0xAD, PDF).br(0xF0, label_no).br(0xD0, label_yes)


def d1_check(a, label_yes, label_no) -> None:
    """Y a type: on to label_yes for the firebat Digdogger (big or mini), else label_no (A lost)."""
    a.b(0xC0, DIG1).br(0xF0, label_yes + "_t").b(0xC0, 0x38).br(0xF0, label_yes + "_t").b(0xC0, DMINI).br(0xD0, label_no)
    a.label(label_yes + "_t").abs(0xAD, D1F).br(0xF0, label_no).br(0xD0, label_yes)


def pat_check(a, types, label_yes, label_no) -> None:
    """Y a type: on to label_yes for one of types while the Patras are dark, else label_no (A lost)."""
    a.b(0xC0, types[0]).br(0xF0, label_yes + "_t").b(0xC0, types[1]).br(0xD0, label_no)
    a.label(label_yes + "_t").abs(0xAD, PATF).br(0xF0, label_no).br(0xD0, label_yes)


def code8(a, g, rom) -> None:
    """Bank 8's routines (through the gate - z1rpg.gate; the argument the slot): PDI the Pink Devil's start, PDFR its
    frame (back: 0 the game's update, 1 past its pacing - the rush, 2 past its volley too - the clock or stunned),
    FYDR a fairy twin's move and draw."""
    from .gate import ARG
    for k in ("NE_INIT", "NE_PDFR", "NE_FYDR", "NE_D1M", "NE_D1W", "NE_PFIRE", "NE_GMFR", "NE_FGFR", "NE_FGS", "NE_FACE"):
        FN[k] = g.fn(k)
    rpg = mode_rpg()
    _init8(a, rom, rpg)
    a.label("ne_pdi")
    a.b(0xA9, ROSE_FIRST).abs(0x8D, ROT).b(0xA9, 0x00).abs(0x8D, PDH).abs(0x9D, 0x046B)
    a.b(0xA9, RUSH_T).abs(0x9D, 0x045E)
    if not rpg:
        a.b(0xA9, PD_FAIRY).abs(0x8D, DMG + FAIRY)                                  # (type $19: the fairies)
    a.b(0x8A, 0x48).abs(0xAE, BUF)                                                  # (its colors: palette 3)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + ROSE_COLORS + (0xFF,)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x68, 0xAA)
    a.abs(0xBD, 0x04B2).b(0x09, BOMB_BIT, 0x29, 0xFF ^ BOOM_BIT).abs(0x9D, 0x04B2).b(0x60)
    # PDFR
    a.label("NE_PDFR").b(0xBA).abs(0xBD, ARG).b(0xAA)
    # (bombs pass; the boomerang hits it - stuns - while not stunned already)
    a.abs(0xBD, 0x04B2).b(0x09, BOMB_BIT, 0x29, 0xFF ^ BOOM_BIT).b(0xB4, 0x3D).br(0xF0, "pf_k").b(0x09, BOOM_BIT)
    a.label("pf_k").abs(0x9D, 0x04B2)
    a.abs(0xAD, PDH).br(0xD0, "pf_h").abs(0xBD, 0x0485).abs(0x8D, PDH)
    a.label("pf_h").abs(0xAD, 0x066C).b(0x15, 0x3D).br(0xF0, "pf_w").b(0xA9, 0x02).abs(0x4C, "pf_ret")
    # the waves: none up and the timer out - the next (4 or 5), the gap by its health
    a.label("pf_w").b(0xA9, 0x00, 0x85, 0x0C, 0xA0, 0x0B)
    a.label("pf_l").abs(0xB9, 0x034F).b(0xC9, FAIRY).br(0xD0, "pf_n").b(0xE6, 0x0C)
    a.label("pf_n").b(0x88).br(0xD0, "pf_l")
    a.b(0xA5, 0x0C).br(0xD0, "pf_r").abs(0xCE, ROT).br(0xD0, "pf_r")
    a.abs(0xAD, PDH).b(0x4A).b(0x85, 0x0D).b(0x4A).b(0x85, 0x0E).abs(0xAD, PDH).b(0x38, 0xE5, 0x0E, 0x85, 0x0E)  # (1/2, 3/4)
    a.b(0xA0, ROSE_GAPS[2]).abs(0xBD, 0x0485).b(0xC5, 0x0D).br(0x90, "pf_g").b(0xA0, ROSE_GAPS[1], 0xC5, 0x0E)
    a.br(0x90, "pf_g").b(0xA0, ROSE_GAPS[0])
    a.label("pf_g").abs(0x8C, ROT)
    a.b(0xA5, 0x18, 0x29, 0x01, 0x18, 0x69, 0x04, 0x85, 0x0C, 0x8A, 0x48).abs(0x20, "ne_rwave").b(0x68, 0xAA)
    # the rush: its timer out - left RUSH_SPD a frame to RUSH_X, then back a pixel a frame to RUSH_HOME
    a.label("pf_r").abs(0xBD, 0x046B).br(0xD0, "pf_1").abs(0xDE, 0x045E).br(0xD0, "pf_0")
    a.b(0xA9, 0x01).abs(0x9D, 0x046B).br(0xD0, "pf_1r")
    a.label("pf_1").b(0xC9, 0x01).br(0xD0, "pf_2").b(0xB5, 0x70, 0x38, 0xE9, RUSH_SPD, 0x95, 0x70, 0xC9, RUSH_X)
    a.br(0xB0, "pf_1r").b(0xA9, 0x02).abs(0x9D, 0x046B).br(0xD0, "pf_1r")
    a.label("pf_2").b(0xF6, 0x70, 0xB5, 0x70, 0xC9, RUSH_HOME).br(0x90, "pf_1r")
    a.b(0xA9, 0x00).abs(0x9D, 0x046B).b(0xA9, RUSH_T).abs(0x9D, 0x045E)
    a.label("pf_0").b(0xA9, 0x00).br(0xF0, "pf_ret")
    a.label("pf_1r").b(0xA9, 0x01)
    a.label("pf_ret").b(0xBA).abs(0x9D, ARG).b(0x60)
    # RWAVE: $0C fairy twins; a random row, then a random step of 1-4 round the 7; each from a random wall
    a.label("ne_rwave").b(0xA5, 0x19, 0x29, 0x07, 0xC9, 0x07).br(0x90, "rw_0").b(0xA9, 0x00)
    a.label("rw_0").b(0x85, 0x0D, 0xA5, 0x18, 0x4A, 0x29, 0x03, 0x18, 0x69, 0x01, 0x85, 0x0E, 0xA5, 0x1A, 0x85, 0x0B)
    a.label("rw_w").abs(0x20, FIND_SLOT).br(0xF0, "rw_r")
    a.b(0xA9, FAIRY).abs(0x99, 0x034F).b(0xA9, 0x00).abs(0x99, 0x00AC)
    a.abs(0x99, 0x0028).abs(0x99, 0x0492).abs(0x99, 0x04B2).abs(0x99, 0x003D)
    a.b(0xA9, 0x01).abs(0x99, 0x0405).b(0xA9, FAIRY_ATTR).abs(0x99, 0x04BF)   # (the spawn cloud; its attribute)
    a.b(0xA6, 0x0D).abs(0xBD, "ne_rows").abs(0x99, 0x0084)
    a.b(0x46, 0x0B, 0xA9, 0x01, 0xA2, ROSE_X[0]).br(0xB0, "rw_d").b(0xA9, 0x02, 0xA2, ROSE_X[1])
    a.label("rw_d").abs(0x99, 0x0098).b(0x8A).abs(0x99, 0x0070)
    a.b(0xA5, 0x0D, 0x18, 0x65, 0x0E, 0xC9, 0x07).br(0x90, "rw_s").b(0xE9, 0x07)
    a.label("rw_s").b(0x85, 0x0D, 0xC6, 0x0C).br(0xD0, "rw_w")
    a.label("rw_r").b(0x60)
    a.label("ne_rows").b(*ROSE_ROWS)
    # FYDR: across ROSE_SPD a frame (the clock: still), past the far wall gone; drawn as the fairy's two frames side
    # by side (flying left both flipped), palette 3 (the item writer's two-tile entry)
    a.label("NE_FYDR").b(0xBA).abs(0xBD, ARG).b(0xAA)
    a.b(0xB5, 0xAC).br(0xF0, "fy_0").b(0xC9, 0x01).br(0xD0, "fy_s2").abs(0x4C, "fy_bat")
    a.label("fy_s2").b(0xC9, 0x04).br(0xF0, "fy_ice").abs(0x4C, "fy_fl")
    # (state 4, the frost Gleeok's ice flame: its fuse ($28) out - a red bomb's blast there)
    a.label("fy_ice").b(0xB5, 0x28, 0xC9, 0x02).br(0x90, "fi_b").abs(0x4C, "fy_fl")
    a.label("fi_b").b(0xA9, BOMB).abs(0x9D, 0x034F).b(0xA9, 0x02, 0x95, 0xAC, 0xA9, 0x10, 0x95, 0x28).abs(0x8D, 0x0603)
    a.b(0xA9, 0xFF).abs(0x9D, 0x04B2).b(0x95, 0x98).abs(0xBD, 0x04BF).b(0x09, 0x20).abs(0x9D, 0x04BF).b(0x60)
    a.label("fy_0").abs(0xAD, 0x066C).br(0xD0, "fy_dr").b(0xB5, 0x98, 0x4A, 0xA9, ROSE_SPD).br(0xB0, "fy_m").b(0xA9, (-ROSE_SPD) & 0xFF)
    a.label("fy_m").b(0x18, 0x75, 0x70, 0x95, 0x70, 0x38, 0xE9, ROSE_X[0] - 8, 0xC9, ROSE_X[1] - ROSE_X[0] + 16)
    a.br(0x90, "fy_dr").b(0xA9, 0x00).abs(0x9D, 0x034F).b(0x60)
    a.label("fy_dr").abs(0x20, 0xFA93).b(0xB5, 0x98, 0x4A).br(0xB0, "fy_n").b(0xE6, 0x0F)
    a.label("fy_n").b(0xA9, 0x03).abs(0x20, 0x7988)
    a.b(0xA9, FAIRY_TILES[0], 0x85, 0x02, 0xA9, FAIRY_TILES[1], 0x85, 0x03, 0x86, 0x08)
    a.abs(0xAC, 0x0341).abs(0xB9, 0x77AB).abs(0x8D, 0x0343).abs(0xB9, 0x77AC).abs(0x8D, 0x0344)
    a.b(0xA9, 0x01, 0x85, 0x07, 0xA9, 0x08, 0x85, 0x0A).abs(0x4C, 0x784E)
    # (state 1, a Gohma bat: straight on at its speed (the clock: still), off the room gone; drawn as a fairy, palette 3)
    a.label("fy_bat").abs(0xAD, 0x066C).br(0xD0, "fy_bd")
    a.abs(0xBD, 0x0451).b(0x18).abs(0x7D, 0x0444).abs(0x9D, 0x0451).b(0xB5, 0x70).abs(0x7D, 0x0437).b(0x95, 0x70)
    a.abs(0xBD, 0x045E).b(0x18).abs(0x7D, 0x041F).abs(0x9D, 0x045E).b(0xB5, 0x84).abs(0x7D, 0x0412).b(0x95, 0x84)
    a.b(0xB5, 0x70, 0x38, 0xE9, 0x10, 0xC9, 0xE0).br(0xB0, "fy_g").b(0xB5, 0x84, 0x38, 0xE9, 0x40, 0xC9, 0xA8)
    a.br(0x90, "fy_bd")
    a.label("fy_g").b(0xA9, 0x00).abs(0x9D, 0x034F).b(0x60)
    # (a bat drawn as a Keese: its frame's tile, the right half mirrored; its two frames by the clock's tick; palette 3)
    a.label("fy_bd").abs(0x20, 0xFA93).b(0xA9, 0x03).abs(0x20, 0x7988)
    a.b(0xA5, 0x15, 0x29, 0x08).br(0xF0, "fb_0").b(0xA9, BAT_TILES[1]).br(0xD0, "fb_1")
    a.label("fb_0").b(0xA9, BAT_TILES[0])
    a.label("fb_1").b(0x85, 0x02, 0x85, 0x03, 0x86, 0x08, 0xA9, 0x00).abs(0x8D, 0x0343).b(0xA9, 0x40).abs(0x8D, 0x0344)
    a.b(0xA9, 0x01, 0x85, 0x07, 0xA9, 0x08, 0x85, 0x0A).abs(0x4C, 0x784E)
    # (state 2, a flame: FLAME_T frames ($28), then gone)
    a.label("fy_fl").b(0xB5, 0x28).br(0xF0, "fy_g").abs(0x20, 0xFA93).b(0xA9, 0x03).abs(0x20, 0x7988)
    a.b(0xA9, FLAME_TILES[0], 0x85, 0x02, 0xA9, FLAME_TILES[1], 0x85, 0x03, 0x86, 0x08)
    a.abs(0xAC, 0x0341).abs(0xB9, 0x77AB).abs(0x8D, 0x0343).abs(0xB9, 0x77AC).abs(0x8D, 0x0344)
    a.b(0xA9, 0x01, 0x85, 0x07, 0xA9, 0x08, 0x85, 0x0A).abs(0x4C, 0x784E)
    # NE_D1I (the single Digdogger made, the firebat one): D1F 1, its colors; RPG off a bat's or flame's touch
    a.label("ne_d1i").b(0xA9, 0x01).abs(0x8D, D1F)
    if not rpg:
        a.b(0xA9, D1_BAT).abs(0x8D, DMG + FAIRY)
    a.abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + PURPLE_COLORS + (0xFF,)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x60)
    # NE_D1M (its mini's update, X it; back: 1 - the dark begun, the Keese to make (bank 4); else 0)
    a.label("NE_D1M").b(0xBA).abs(0xBD, ARG).b(0xAA).abs(0xAD, D1F).b(0xC9, 0x01).br(0xD0, "dm_3")
    # (phase 1, the mini just out: it waits (a FAIRY, state 3, nothing a frame); the dark; the Keese)
    a.b(0xB5, 0xAC).abs(0x8D, D1SAVE).b(0xA9, FAIRY).abs(0x9D, 0x034F).b(0xA9, 0x03, 0x95, 0xAC)
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).abs(0x8D, D1CNT).abs(0xAD, KILLS).abs(0x8D, D1KILL)
    a.b(0xA5, 0xEB).abs(0x8D, D1ROOM).b(0xA9, 0x02).abs(0x8D, D1F)
    if not rpg:
        a.b(0xA9, D1_BITE).abs(0x8D, DMG + KEESE)
    a.abs(0x20, "ne_kp3").b(0xA9, D1_DARK).abs(0x20, "ne_dpal").b(0xA9, 0x01).abs(0x4C, "dm_ret")
    # (phase 3: every D1_SHOT frames (not on the clock) a bat from it at Link, BAT_MAX out at most)
    a.label("dm_3").abs(0xAD, 0x066C).br(0xD0, "dm_0").abs(0xCE, D1T).br(0xD0, "dm_0").b(0xA9, D1_SHOT).abs(0x8D, D1T)
    a.b(0x86, 0x0D, 0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("dm_bc").abs(0xB9, 0x034F).b(0xC9, FAIRY).br(0xD0, "dm_bn").b(0xE6, 0x0E)
    a.label("dm_bn").b(0x88).br(0xD0, "dm_bc").b(0xA5, 0x0E, 0xC9, BAT_MAX).br(0xB0, "dm_0")
    a.abs(0x20, FIND_SLOT).br(0xF0, "dm_0").b(0x98, 0xAA, 0xA9, FAIRY).abs(0x9D, 0x034F)
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).b(0x95, 0x28).abs(0x9D, 0x04B2).b(0x95, 0x3D).b(0xA9, FAIRY_ATTR).abs(0x9D, 0x04BF)
    a.b(0xA4, 0x0D).abs(0xB9, 0x0070).b(0x85, 0x04).abs(0xB9, 0x0084).b(0x85, 0x05).abs(0x20, "baim")
    a.label("dm_0").b(0xA9, 0x00)
    a.label("dm_ret").b(0xBA).abs(0x9D, ARG).b(0x60)
    # NE_D1W (the waiting mini's update, X it; back: 2 - the Keese all gone, the mini back (bank 4); else 0)
    a.label("NE_D1W").b(0xBA).abs(0xBD, ARG).b(0xAA)
    a.b(0xA5, 0xEB).abs(0xCD, D1ROOM).br(0xF0, "dw_in")                            # (Link gone: off, the lights)
    a.b(0xA9, 0x00).abs(0x8D, D1F).abs(0x9D, 0x034F)
    if not rpg:
        a.b(0xA9, 0x80).abs(0x8D, DMG + KEESE)
    a.abs(0x20, "ne_kpb").b(0xA9, 0x00).abs(0x20, "ne_dpal").abs(0x4C, "dw_0")
    a.label("dw_in").abs(0xAD, D1KILL).abs(0x8D, KILLS)                            # (the Keese's kills don't count)
    a.b(0xA9, 0x00, 0x85, 0x0E, 0x85, 0x0D).abs(0xAD, D1CNT).b(0xC9, D1_IMMUNE).br(0xB0, "dw_a")
    a.abs(0xEE, D1CNT).b(0xA9, 0x20, 0x85, 0x0D)                                    # ($0D: young - no weapons)
    a.label("dw_a").b(0xA0, 0x0B)
    a.label("dw_l").abs(0xB9, 0x034F).b(0xC9, KEESE).br(0xD0, "dw_f").b(0xE6, 0x0E)
    a.abs(0xB9, 0x04BF).b(0x29, 0xDF, 0x05, 0x0D).abs(0x99, 0x04BF)
    # (a bite: Link just hurt ($04F0 his timer) and this Keese on him - a flame there)
    a.abs(0xAD, 0x04F0).b(0xC9, 0x17).br(0x90, "dw_n")                              # (his timer starts at $18)
    a.b(0xA5, 0x70, 0x38).abs(0xF9, 0x0070).abs(0x20, "babs").b(0xC9, 0x0C).br(0xB0, "dw_n")
    a.b(0xA5, 0x84, 0x38).abs(0xF9, 0x0084).abs(0x20, "babs").b(0xC9, 0x0C).br(0xB0, "dw_n")
    a.b(0xA9, FAIRY).abs(0x99, 0x034F).b(0xA9, 0x02).abs(0x99, 0x00AC).b(0xA9, FLAME_T).abs(0x99, 0x0028)
    a.b(0xA9, FAIRY_ATTR).abs(0x99, 0x04BF).br(0xD0, "dw_n")
    a.label("dw_f").b(0xC9, FIRE).br(0xD0, "dw_n").b(0xA9, 0x00).abs(0x99, 0x034F)   # (lag: no statue fire in the dark)
    a.label("dw_n").b(0x88).br(0xD0, "dw_l").b(0xA5, 0x0E).br(0xD0, "dw_k")
    a.b(0xA9, 0x03).abs(0x8D, D1F).b(0xA9, D1_SHOT).abs(0x8D, D1T)                    # (none left: the mini, the lights)
    if not rpg:
        a.b(0xA9, 0x80).abs(0x8D, DMG + KEESE)
    a.abs(0x20, "ne_kpb").b(0xA9, 0x00).abs(0x20, "ne_dpal").b(0xA9, 0x02).br(0xD0, "dw_ret")
    a.label("dw_k").b(0xA5, 0x15, 0x29, 0x1F).br(0xD0, "dw_0").b(0xA9, D1_DARK).abs(0x20, "ne_dpal")   # (the dark kept)
    a.label("dw_0").b(0xA9, 0x00)
    a.label("dw_ret").b(0xBA).abs(0x9D, ARG).b(0x60)
    # NE_PATI (a dark Patra made): the dark colors (palette 3: its center's frame, its eyes' draw); the timer
    a.label("ne_pati").b(0xA9, PAT_T).abs(0x8D, PTIME).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + DARK_COLORS + (0xFF,)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x60)
    # NE_PFIRE (its timer out, the slot its center; not on the clock): n = its eyes gone / 2; not 0: n beams from it,
    # the first at Link (the way he's nearer to lined up), then the opposite way, then across
    a.label("NE_PFIRE").b(0xBA).abs(0xBD, ARG).b(0x85, 0x0D).b(0xA9, 0x00, 0x85, 0x0F, 0xA0, 0x0B)
    a.label("pt_l").abs(0xB9, 0x034F).b(0xC9, EYES[0]).br(0xF0, "pt_o").b(0xC9, EYES[1]).br(0xD0, "pt_n")
    a.label("pt_o").b(0xE6, 0x0F)
    a.label("pt_n").b(0x88).br(0xD0, "pt_l")
    a.b(0xA9, 0x08, 0x38, 0xE5, 0x0F).br(0xB0, "pt_g").b(0xA9, 0x00)
    a.label("pt_g").b(0x4A, 0x85, 0x0F).br(0xD0, "pt_c")
    a.label("pt_r").b(0x60)
    a.label("pt_c").b(0xA6, 0x0D, 0xA5, 0x70, 0x38, 0xF5, 0x70, 0x08).abs(0x20, "babs").b(0x85, 0x0A, 0x28, 0xA9, 0x00)
    a.br(0xB0, "pt_x").b(0xA9, 0x04)
    a.label("pt_x").b(0x85, 0x0E, 0xA5, 0x84, 0x38, 0xF5, 0x84, 0x08).abs(0x20, "babs").b(0x85, 0x0B, 0x28, 0xA9, 0x08)
    a.br(0xB0, "pt_y").b(0xA9, 0x0C)
    a.label("pt_y").b(0x85, 0x09, 0xA5, 0x0A, 0xC5, 0x0B).br(0xB0, "pt_w").b(0xA5, 0x09, 0x85, 0x0E)
    a.label("pt_w").b(0xA9, 0x00, 0x85, 0x0B)
    a.label("pt_k").b(0xA5, 0x0E, 0x18, 0x65, 0x0B, 0xA8).abs(0xB9, "pt_dirs").b(0x85, 0x0C)
    a.abs(0x20, FIND_SLOT).br(0xF0, "pt_r").abs(0xAD, 0x034C).b(0xC9, 0x04).br(0xB0, "pt_r").abs(0xEE, 0x034C)
    a.b(0x98, 0xAA, 0xA9, BEAM).abs(0x20, 0xFEB3).b(0xA9, 0x10, 0x95, 0xAC, 0xA9, 0x00, 0x95, 0x28)
    a.b(0xA5, 0x0C, 0x95, 0x98, 0xA4, 0x0D).abs(0xB9, 0x0070).b(0x95, 0x70).abs(0xB9, 0x0084).b(0x95, 0x84)
    a.b(0xA9, 0x04).abs(0x8D, 0x0604)                                                  # (the Wizzrobe's sound)
    a.b(0xE6, 0x0B, 0xA5, 0x0B, 0xC5, 0x0F).br(0x90, "pt_k").b(0x60)
    a.label("pt_dirs").b(*PAT_DIRS)
    # NMAN (a Manhandla part made): MANF by the threat value; RPG off its touch; bone grey: its colors, the first
    # volley's timer
    a.label("nman").abs(0x20, "nsum").b(0xA0, 0x00, 0xC9, CUR["m_at"]).br(0x90, "nm_v").b(0xC8)
    a.label("nm_v").abs(0x8C, MANF)
    if not rpg:
        a.b(0xA9, _wram(rom, DMG + MANH)).b(0xC0, 0x00).br(0xF0, "nm_t").b(0xA9, M_TOUCH)
        a.label("nm_t").abs(0x8D, DMG + MANH)
    a.b(0xC0, 0x00).br(0xF0, "nm_r").b(0xA9, GM_FIRST).abs(0x8D, MPREV).b(0xA9, 0x00).abs(0x8D, MBITE).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + GREY_COLORS + (0xFF,)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF)
    a.label("nm_r").b(0x60)
    # NE_GMFR (a Manhandla part's update, MANF; the first part only): its parts' masks (bombs pass); not on the clock:
    # a volley's next bomb each GM_GAP frames; MPREV out: a volley - one red bomb each head on (its parts less the
    # center), the first on Link's square at once, the rest on random ones
    a.label("NE_GMFR").b(0xBA).abs(0xBD, ARG).b(0x85, 0x0D, 0xA0, 0x01)
    a.label("gf_f").abs(0xB9, 0x034F).b(0xC9, MANH).br(0xF0, "gf_1").b(0xC8, 0xC0, 0x0C).br(0x90, "gf_f")
    a.label("gf_1").b(0xC4, 0x0D).br(0xF0, "gf_go").b(0x60)
    a.label("gf_go").b(0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("gm_l").abs(0xB9, 0x034F).b(0xC9, MANH).br(0xD0, "gm_n").b(0xE6, 0x0E)
    a.abs(0xB9, 0x04B2).b(0x09, BOMB_BIT).abs(0x99, 0x04B2)
    a.label("gm_n").b(0x88).br(0xD0, "gm_l")
    a.abs(0xAD, 0x066C).br(0xD0, "gm_r").abs(0xAD, MBITE).br(0xF0, "gm_t")
    a.abs(0xCE, MIMM).br(0xD0, "gm_r").b(0xA9, GM_GAP).abs(0x8D, MIMM).abs(0xCE, MBITE)
    a.b(0xA5, 0x1A, 0x29, 0x70, 0x18, 0x69, 0x30, 0x85, 0x02)                       # a random square: x $30-$A0
    a.b(0xA5, 0x1B, 0x29, 0x70, 0x18, 0x69, 0x5D, 0xC9, 0xBE).br(0x90, "gm_y").b(0xE9, 0x40)
    a.label("gm_y").b(0x85, 0x03).abs(0x4C, "ne_rb")                                #  y $5D-$BD
    a.label("gm_t").abs(0xCE, MPREV).br(0xD0, "gm_r")
    a.b(0xA5, 0x18, 0x29, 0x03, 0xA8).abs(0xB9, "gm_times").abs(0x8D, MPREV)
    a.b(0xA6, 0x0E, 0xCA, 0xCA).br(0x30, "gm_r").abs(0x8E, MBITE).b(0xA9, GM_GAP).abs(0x8D, MIMM)   # (heads - 1 more)
    a.b(0xA5, 0x70, 0x18, 0x69, 0x08, 0x29, 0xF0, 0x85, 0x02)                     # Link's square: x
    a.b(0xA5, 0x84, 0x38, 0xE9, 0x05, 0x29, 0xF0, 0x18, 0x69, 0x0D, 0x85, 0x03).abs(0x4C, "ne_rb")   # and y
    a.label("gm_r").b(0x60)
    # RB: a red bomb at $02 / $03, about to blast (BOMB, state 1)
    a.label("ne_rb").abs(0x20, FIND_SLOT).br(0xF0, "rb_r").b(0x98, 0xAA, 0xA9, BOMB).abs(0x9D, 0x034F)
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).b(0x95, 0x98).abs(0x9D, 0x04B2)
    a.b(0xA9, 0x01, 0x95, 0xAC, 0xA9, 0x10, 0x95, 0x28)                            # (lit 16 frames: the volley's lag)
    a.abs(0xBD, 0x04BF).b(0x09, 0x20).abs(0x9D, 0x04BF)
    a.b(0xA5, 0x02, 0x18, 0x69, 0x04, 0x95, 0x70, 0xA5, 0x03, 0x95, 0x84)
    a.label("rb_r").b(0x60)
    a.label("gm_times").b(*STATUE_TIMES)
    # NGL (a Gleeok made): GLF by the threat value; frost: RPG off its touch and the bursts', the ice colors
    gdmg = [_wram(rom, DMG + t) for t in GLEEOKS]
    a.label("ngl").abs(0x20, "nsum").b(0xA0, 0x00, 0xC9, CUR["g_at"]).br(0x90, "gl_v").b(0xC8)
    a.label("gl_v").abs(0x8C, GLF).b(0xC0, 0x00).br(0xF0, "gl_r").abs(0xAD, DEAD_NECKS).abs(0x8D, GLN)
    if not rpg:
        a.b(0xA9, FROST_HIT)
        for t in GLEEOKS:
            a.abs(0x8D, DMG + t)
        a.b(0xA9, FROST_BLAST).abs(0x8D, DMG + BOMB)
    a.abs(0x4C, "ne_fpal")
    a.label("gl_r").b(0x60)
    # FPAL: palettes 3 (it, its flames) and 2 (its flying heads, the bursts) ice (X kept)
    a.label("ne_fpal").b(0x8A, 0x48).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x1D, 0x03) + FROST_COLORS + (0x3F, 0x19, 0x03) + FROST_COLORS):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 13).b(0x8A, 0x18, 0x69, 0x0C).abs(0x8D, BUF).b(0x68, 0xAA, 0x60)
    # FRZ: Link frozen FREEZE_T frames (not already): his ice colors
    a.label("ne_frz").abs(0xAD, STUN).br(0xD0, "fz_r").b(0xA9, FREEZE_T).abs(0x8D, STUN).b(0x8A, 0x48).abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x11, 0x03) + ICE_LINK + (0xFF,)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    a.b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x68, 0xAA)
    a.label("fz_r").b(0x60)
    # FSP: an ice flame at $00 / $01 (FG_MAX up at most; FSQ: any count; FAIRY state 4, its fuse)
    a.label("ne_fsp").b(0xA9, 0x00, 0x85, 0x03, 0xA0, 0x0B)
    a.label("fp_c").abs(0xB9, 0x034F).b(0xC9, FAIRY).br(0xD0, "fp_n").abs(0xB9, 0x00AC).b(0xC9, 0x04).br(0xD0, "fp_n")
    a.b(0xE6, 0x03)
    a.label("fp_n").b(0x88).br(0xD0, "fp_c").b(0xA5, 0x03, 0xC9, FG_MAX).br(0xB0, "fp_r")
    a.label("ne_fsq").abs(0x20, FIND_SLOT).br(0xF0, "fp_r")
    a.b(0xA9, FAIRY).abs(0x99, 0x034F).b(0xA9, 0x04).abs(0x99, 0x00AC).b(0xA9, FROST_FUSE).abs(0x99, 0x0028)
    a.b(0xA5, 0x00).abs(0x99, 0x0070).b(0xA5, 0x01).abs(0x99, 0x0084)
    a.b(0xA9, 0x00).abs(0x99, 0x0492).abs(0x99, 0x0405).abs(0x99, 0x04B2).abs(0x99, 0x003D)
    a.b(0xA9, FAIRY_ATTR).abs(0x99, 0x04BF)
    a.label("fp_r").b(0x60)
    # NE_FGS (a head on its neck shoots - the head in slot 5): an ice flame FG_AHEAD px below it
    a.label("NE_FGS").b(0xA5, 0x75, 0x85, 0x00, 0xA5, 0x89, 0x18, 0x69, FG_AHEAD, 0xC9, 0xC0).br(0x90, "gs_y")
    a.b(0xA9, 0xC0)
    a.label("gs_y").b(0x85, 0x01).abs(0x4C, "ne_fsp")
    # NE_FGFR (the Gleeok's update, slot 1, GLF): gone - off (RPG off the damage table the game's), palette 2 the
    # level's; else the necks' head's mask (fire and the wand's shot only), a neck just dead - an ice flame next to
    # Link, the bursts on Link (within $18: frozen), Link just hurt by it (within $18 of it or a head) or his sword's
    # swing at a head on its neck: frozen
    px = list(rom[R.off(4, NECK_X):R.off(4, NECK_X) + 8])
    py = list(rom[R.off(4, NECK_Y):R.off(4, NECK_Y) + 8])
    assert px[4:] == [4, 4, 4, 3] and py[4:] == [4, 4, 4, 3], (px, py)
    a.label("NE_FGFR").abs(0xAD, 0x0350).b(0xC9, 0x46).br(0xB0, "gf_off").b(0xC9, 0x42).br(0xB0, "gf_on")
    a.label("gf_off").b(0xA9, 0x00).abs(0x8D, GLF)
    if not rpg:
        for t, v in zip(GLEEOKS, gdmg):
            a.b(0xA9, v).abs(0x8D, DMG + t)
        a.b(0xA9, OFF_BOMB).abs(0x8D, DMG + BOMB)
    a.abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x19, 0x03)):
        a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    for k in range(3):
        a.abs(0xAD, PAL2 + k).abs(0x9D, BUF + 4 + k)
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 7).b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).b(0x60)
    a.label("gf_on").b(0xA9, 0xFF ^ FIRE_BIT ^ WAND_BIT).abs(0x8D, 0x04B2 + 5)
    # (a neck just dead: an ice flame on a square next to Link's - one of 8 at random; the room's edge: the other side)
    a.abs(0xAD, DEAD_NECKS).abs(0xCD, GLN).br(0xF0, "gf_t").abs(0x8D, GLN)
    a.b(0xA5, 0x70, 0x18, 0x69, 0x08, 0x29, 0xF0, 0x85, 0x00, 0xA5, 0x84, 0x38, 0xE9, 0x05, 0x29, 0xF0, 0x18, 0x69, 0x0D)
    a.b(0x85, 0x01, 0xA5, 0x18, 0x29, 0x07, 0xA8)
    a.b(0xA5, 0x00, 0x18).abs(0x79, "gf_cdx").b(0xC9, 0x20).br(0x90, "gf_x").b(0xC9, 0xD1).br(0x90, "gf_xo")
    a.label("gf_x").b(0xA5, 0x00, 0x38).abs(0xF9, "gf_cdx")
    a.label("gf_xo").b(0x85, 0x00)
    a.b(0xA5, 0x01, 0x18).abs(0x79, "gf_cdy").b(0xC9, 0x5D).br(0x90, "gf_y").b(0xC9, 0xBE).br(0x90, "gf_yo")
    a.label("gf_y").b(0xA5, 0x01, 0x38).abs(0xF9, "gf_cdy")
    a.label("gf_yo").b(0x85, 0x01).abs(0x20, "ne_fsq")
    # (the bursts on Link: within $18, frozen)
    a.label("gf_t").b(0xA0, 0x0B)
    a.label("gt_l").abs(0xB9, 0x034F).b(0xC9, BOMB).br(0xD0, "gt_n").abs(0xB9, 0x00AC).b(0xC9, 0x02).br(0xD0, "gt_n")
    a.b(0xA5, 0x70, 0x38).abs(0xF9, 0x0070).abs(0x20, "babs").b(0xC9, 0x18).br(0xB0, "gt_n")
    a.b(0xA5, 0x84, 0x38).abs(0xF9, 0x0084).abs(0x20, "babs").b(0xC9, 0x18).br(0xB0, "gt_n").abs(0x20, "ne_frz")
    a.label("gt_n").b(0x88).br(0xD0, "gt_l")
    # (Link just hurt - his timer at its start - within $18 of its body (slot 1) or a head on its neck: frozen)
    a.abs(0xAD, 0x04F0).b(0xC9, 0x17).br(0x90, "gf_sw")
    a.b(0xA5, 0x70, 0x38, 0xE5, 0x71).abs(0x20, "babs").b(0xC9, 0x18).br(0xB0, "gf_h")
    a.b(0xA5, 0x84, 0x38, 0xE5, 0x85).abs(0x20, "babs").b(0xC9, 0x18).br(0xB0, "gf_h").abs(0x4C, "ne_frz")
    a.label("gf_h").b(0xA5, 0x70, 0x85, 0x02, 0xA5, 0x84, 0x85, 0x03, 0xA9, 0x18, 0x85, 0x06, 0x85, 0x07)
    a.abs(0x20, "gf_heads")
    # (the sword's swing - slot $0D, state 2 - at a head on its neck: its center +6/+8 by Link's facing; each head's
    # +4 / +8, within $0C x $10: frozen)
    a.label("gf_sw").b(0xA5, 0xB9, 0xC9, 0x02).br(0xF0, "gf_w").b(0x60)
    a.label("gf_w").b(0xA2, 0x0D, 0xA9, 0x06, 0x85, 0x02, 0xA9, 0x08, 0x85, 0x03, 0xA9, 0x0C, 0x85, 0x06, 0xA9, 0x10, 0x85, 0x07)
    a.b(0xA5, 0x98, 0x29, 0x0C).br(0xD0, "gf_v")
    a.b(0xA9, 0x08, 0x85, 0x02, 0xA9, 0x06, 0x85, 0x03, 0xA9, 0x10, 0x85, 0x06, 0xA9, 0x0C, 0x85, 0x07)
    a.label("gf_v").b(0xB5, 0x70, 0x18, 0x65, 0x02, 0x85, 0x02, 0xB5, 0x84, 0x18, 0x65, 0x03, 0x85, 0x03)
    # GF_HEADS ($02 / $03 a point, $06 / $07 the reach): a head on its neck within it - frozen
    a.label("gf_heads").abs(0xAD, 0x0350).b(0x38, 0xE9, 0x42, 0x85, 0x0C)
    a.label("gk_l").b(0xA4, 0x0C).abs(0xB9, NECK_BIT).abs(0x2D, DEAD_NECKS).br(0xD0, "gk_n")
    a.abs(0xB9, "gf_hxl").b(0x85, 0x08, 0xA9, px[4], 0x85, 0x09).abs(0xB9, "gf_hyl").b(0x85, 0x0A, 0xA9, py[4], 0x85, 0x0B)
    a.b(0xA0, 0x04)
    a.b(0xB1, 0x08, 0x18, 0x69, 0x04, 0x38, 0xE5, 0x02).br(0xB0, "gk_x").b(0x49, 0xFF, 0x69, 0x01)
    a.label("gk_x").b(0xC5, 0x06).br(0xB0, "gk_n")
    a.b(0xB1, 0x0A, 0x18, 0x69, 0x08, 0x38, 0xE5, 0x03).br(0xB0, "gk_y").b(0x49, 0xFF, 0x69, 0x01)
    a.label("gk_y").b(0xC5, 0x07).br(0xB0, "gk_n").abs(0x4C, "ne_frz")
    a.label("gk_n").b(0xC6, 0x0C).br(0x10, "gk_l").b(0x60)
    a.label("gf_hxl").b(*px[:4])
    a.label("gf_hyl").b(*py[:4])
    a.label("gf_cdx").b(0x10, 0xF0, 0x00, 0x00, 0x10, 0x10, 0xF0, 0xF0)
    a.label("gf_cdy").b(0x00, 0x00, 0x10, 0xF0, 0x10, 0xF0, 0x10, 0xF0)
    # NE_FACE (a Darkernut, not pausing, lined up with Link; the slot): it stops to throw - with 3 monsters or fewer
    # in the room, no sword out, at most 2 pausing
    a.label("NE_FACE").b(0xBA).abs(0xBD, ARG).b(0xAA)
    a.b(0xA9, 0x00).abs(0x8D, SUM).abs(0x8D, CNT).b(0xA0, 0x0B)                  # (SUM: pausing; CNT: monsters)
    a.label("f_l").abs(0xB9, 0x034F).br(0xF0, "f_c").b(0xC9, SWORD).br(0xF0, "f_n")
    a.b(0xC9, MONSTERS).br(0xB0, "f_c").abs(0xEE, CNT)
    a.b(0xC9, KNUT).br(0xD0, "f_c").abs(0xB9, 0x0451).br(0xF0, "f_c").abs(0xEE, SUM)
    a.label("f_c").b(0x88).br(0xD0, "f_l")
    a.abs(0xAD, CNT).b(0xC9, MAX_MONSTERS + 1).br(0xB0, "f_n")                    # a crowded room: no
    a.abs(0xAD, SUM).b(0xC9, MAX_PAUSING).br(0xB0, "f_n").b(0xA9, 0x30).abs(0x9D, 0x0451)
    a.label("f_n").b(0x60)
    # KP3 / KPB: the Keese's frames on palette 3 (purple, the dark's) / back to theirs (X kept)
    kf = _wram(rom, FRAMES + KEESE + 1)
    kn = _wram(rom, FRAMES + KEESE + 2) - kf
    kp = _wram(rom, PALT + kf) & 0x03
    a.label("ne_kp3").b(0xA0, kn - 1)
    a.label("kp3_l").abs(0xB9, PALT + kf).b(0x09, 0x03).abs(0x99, PALT + kf).b(0x88).br(0x10, "kp3_l").b(0x60)
    a.label("ne_kpb").b(0xA0, kn - 1)
    a.label("kpb_l").abs(0xB9, PALT + kf).b(0x29, 0xFC, 0x09, kp).abs(0x99, PALT + kf).b(0x88).br(0x10, "kpb_l").b(0x60)
    # DPAL: palettes 2 and 3 (PPU $3F08) the fade's step A (X kept)
    a.label("ne_dpal").b(0x0A, 0x0A, 0x0A, 0x85, 0x0E, 0x8A, 0x48).abs(0xAE, BUF)
    a.b(0xA9, 0x3F).abs(0x9D, BUF + 1).b(0xA9, 0x08).abs(0x9D, BUF + 2).abs(0x9D, BUF + 3)
    a.b(0xA4, 0x0E, 0xA9, 0x08, 0x85, 0x0F)
    a.label("dp_l").abs(0xB9, FADE).abs(0x9D, BUF + 4).b(0xE8, 0xC8, 0xC6, 0x0F).br(0xD0, "dp_l")
    a.b(0xA9, 0xFF).abs(0x9D, BUF + 4).b(0xE8, 0xE8, 0xE8).abs(0x8E, BUF).b(0x68, 0xAA, 0x60)
    _aim_code(a)


def mode_rpg() -> bool:
    from . import mode
    return bool(mode.RPG)


def _aim_code(a) -> None:
    """BAIM (a bat X from $04 / $05, straight at Link: BAT_SPEED, state 1), BDIV, B15, BABS (the Gambitomizer's)."""
    a.label("baim").b(0xA5, 0x04, 0x95, 0x70, 0xA5, 0x05, 0x95, 0x84)
    a.b(0xA9, 0x00).abs(0x9D, 0x0451).abs(0x9D, 0x045E)
    a.b(0xA9, 0x00, 0x85, 0x08, 0xA5, 0x70, 0x38, 0xF5, 0x70).br(0xB0, "bs_x").b(0x49, 0xFF, 0x69, 0x01, 0xE6, 0x08)
    a.label("bs_x").b(0x85, 0x06, 0xA5, 0x84, 0x38, 0xF5, 0x84).br(0xB0, "bs_y").b(0x49, 0xFF, 0x69, 0x01, 0xA4, 0x08)
    a.b(0xC8, 0xC8, 0x84, 0x08)
    a.label("bs_y").b(0x85, 0x07)
    a.b(0xA5, 0x06, 0xC5, 0x07).br(0xB0, "bs_xm")
    a.b(0xA5, 0x07, 0x85, 0x0A, 0xA5, 0x06).abs(0x20, "bdiv")
    a.abs(0x20, "b15").abs(0x9D, 0x0444).b(0x98).abs(0x9D, 0x0437)
    a.b(0xA9, BAT_SPEED & 0xFF).abs(0x9D, 0x041F).b(0xA9, BAT_SPEED >> 8).abs(0x9D, 0x0412).abs(0x4C, "bs_sg")
    a.label("bs_xm").b(0xA5, 0x06).br(0xD0, "bs_xn").b(0xE6, 0x06)
    a.label("bs_xn").b(0xA5, 0x06, 0x85, 0x0A, 0xA5, 0x07).abs(0x20, "bdiv")
    a.abs(0x20, "b15").abs(0x9D, 0x041F).b(0x98).abs(0x9D, 0x0412)
    a.b(0xA9, BAT_SPEED & 0xFF).abs(0x9D, 0x0444).b(0xA9, BAT_SPEED >> 8).abs(0x9D, 0x0437)
    a.label("bs_sg").b(0xA5, 0x08, 0x4A).br(0x90, "bs_sy")
    a.b(0xA9, 0x00, 0x38).abs(0xFD, 0x0444).abs(0x9D, 0x0444).b(0xA9, 0x00).abs(0xFD, 0x0437).abs(0x9D, 0x0437)
    a.label("bs_sy").b(0xA5, 0x08, 0x29, 0x02).br(0xF0, "bs_st")
    a.b(0xA9, 0x00, 0x38).abs(0xFD, 0x041F).abs(0x9D, 0x041F).b(0xA9, 0x00).abs(0xFD, 0x0412).abs(0x9D, 0x0412)
    a.label("bs_st").b(0xA9, 0x01, 0x95, 0xAC, 0x60)
    a.label("bdiv").b(0xC5, 0x0A).br(0x90, "bd_0").b(0xA9, 0xFF, 0x60)
    a.label("bd_0").b(0x85, 0x0C, 0xA9, 0x00, 0x85, 0x0D, 0xA0, 0x08)
    a.label("bd_l").b(0x06, 0x0D, 0x06, 0x0C).br(0xB0, "bd_s").b(0xA5, 0x0C, 0xC5, 0x0A).br(0x90, "bd_n")
    a.label("bd_s").b(0xA5, 0x0C, 0x38, 0xE5, 0x0A, 0x85, 0x0C, 0xE6, 0x0D)
    a.label("bd_n").b(0x88).br(0xD0, "bd_l").b(0xA5, 0x0D, 0x60)
    a.label("b15").b(0x85, 0x0E, 0x4A, 0x18, 0x65, 0x0E, 0x08, 0xA0, 0x00, 0x28).br(0x90, "b15r").b(0xC8)
    a.label("b15r").b(0x60)
    a.label("babs").br(0xB0, "bab_r").b(0x49, 0xFF, 0x69, 0x01)
    a.label("bab_r").b(0x60)


def _init8(a, rom, rpg) -> None:
    """(bank 8, bank 4 full) The new kinds' inits: NE_INIT (through the gate from bank 4's NINIT; the argument the
    slot, its type in)."""
    from .stats import LV
    from .stick import TIER
    from .gate import ARG
    ofirst = _wram(rom, FRAMES + OCT_SLOW + 1)
    on_ = _wram(rom, FRAMES + OCT_BLUE + 1) - ofirst
    kfirst = _wram(rom, FRAMES + KNUT + 1)
    kn = _wram(rom, FRAMES + KNUT_BLUE + 1) - kfirst
    a.label("NE_INIT").b(0xBA).abs(0xBD, ARG).b(0xAA).abs(0xBC, 0x034F)
    for t, lab in ((OCT_SLOW, "noc"), (OCT_FAST, "noc"), (KNUT, "ndk"), (AQUA, "npd"), (DIG1, "nd1"),
                   (PATRA[0], "npat"), (PATRA[1], "npat"), (MANH, "nman"), (WIZ, "nwz"),
                   (0x42, "ngl"), (0x43, "ngl"), (0x44, "ngl"), (0x45, "ngl")):
        a.b(0xC0, t).br(0xD0, f"ni8_{t:02x}").abs(0x4C, lab)
        a.label(f"ni8_{t:02x}")
    a.b(0x60)
    # NSUM: A the threat value (X kept; Y lost; SUM scratch)
    a.label("nsum").b(0xA0, 0x00).abs(0xAD, 0x0671)
    a.label("ns_l").b(0x0A).br(0x90, "ns_n").b(0xC8, 0xC8)
    a.label("ns_n").b(0xC9, 0x00).br(0xD0, "ns_l").b(0x98, 0x18).abs(0x6D, 0x0662).abs(0x8D, SUM)
    if rpg:
        a.abs(0xAD, TIER).b(0x38, 0xE9, 0x01).br(0x90, "ns_s")         # (the tier - 1: the sticks 0)
        a.b(0x18).abs(0x6D, SUM).abs(0x8D, SUM)
        a.label("ns_s").abs(0xAD, LV).b(0x38, 0xE9, 0x01, 0x4A, 0x18).abs(0x6D, SUM).b(0x60)
    else:
        a.abs(0xAD, 0x0657).b(0x18).abs(0x6D, SUM).abs(0x8D, SUM)
        a.abs(0xAD, 0x066F).b(0x4A, 0x4A, 0x4A, 0x4A, 0x38, 0xE9, 0x02).br(0x90, "ns_h")
        a.b(0x18).abs(0x6D, SUM).abs(0x8D, SUM)
        a.label("ns_h").abs(0xAD, SUM).b(0x60)
    # each kind's init (X the object, Y kept): its flag by the threat value; RPG off its touch; its frames' palette
    wfirst = _wram(rom, FRAMES + WIZ + 1)
    for tag, flag, at, first, n, typ, touch in (("oc", DARKF, CUR["at"], ofirst, on_, OCT_SLOW, OFF_TOUCH),
                                                ("dk", KNUTF, CUR["k_at"], kfirst, kn, KNUT, KNUT_TOUCH),
                                                ("wz", WIZF, CUR["w_at"], wfirst, 4, WIZ, WIZ_TOUCH)):
        pal = _wram(rom, PALT + first) & 0x03
        a.label("n" + tag).b(0x98, 0x48).abs(0x20, "nsum").b(0xA0, 0x00, 0xC9, at).br(0x90, tag + "_v").b(0xC8)
        a.label(tag + "_v").abs(0x8C, flag)
        if not rpg:                      # (RPG off: the touch by the game's table)
            a.b(0xA9, _wram(rom, DMG + typ)).b(0xC0, 0x00).br(0xF0, tag + "_t").b(0xA9, touch)
            a.label(tag + "_t").abs(0x8D, DMG + typ)
            if typ == OCT_SLOW:
                a.abs(0x8D, DMG + OCT_FAST)
        a.b(0x8A, 0x48).b(0xC0, 0x00).br(0xF0, tag + "_q0")
        if typ == WIZ:                   # (a Bomber: its flame hits counted from 0 - WFIRE)
            a.b(0xA9, 0x00).abs(0x9D, 0x046B)
        if typ in (KNUT, WIZ):           # (a level: palette 3 is the bosses' - the dark colors sent, once a frame)
            a.b(0xA5, 0x10).br(0xF0, tag + "_ow")
            a.b(0xA5, 0x15).abs(0xCD, PALF).br(0xF0, tag + "_p0").abs(0x8D, PALF).abs(0xAE, BUF)
            for k, v in enumerate((0x3F, 0x1D, 0x03) + DARK_COLORS + (0xFF,)):
                a.b(0xA9, v).abs(0x9D, BUF + 1 + k)
            a.b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF).br(0xD0, tag + "_p0")
            a.label(tag + "_ow")
        else:
            a.b(0xA5, 0x10).br(0xD0, tag + "_q0")   # (an Octorok in a level: red)
        a.abs(0x20, "spc")
        if PUSH_RED:
            a.br(0xB0, tag + "_q0")
        else:                            # (owner 2026-12-23) a push screen: the overworld's palettes sent again (the
            a.br(0x90, tag + "_p0").b(0xA5, 0x14).br(0xF0, tag + "_ps")   #  block's, pending or sent: $20 / $22 / $24)
            for r in (0x20, 0x22, 0x24):
                a.b(0xC9, r).br(0xF0, tag + "_ps")
            a.br(0xD0, tag + "_p0")
            a.label(tag + "_ps").b(0xA9, OW_PALETTES, 0x85, 0x14)
        a.label(tag + "_p0").b(0xA2, n - 1)
        a.label(tag + "_p").abs(0xBD, PALT + first).b(0x09, 0x03).abs(0x9D, PALT + first).b(0xCA).br(0x10, tag + "_p")
        a.br(0x30, tag + "_o")
        a.label(tag + "_q0").b(0xA2, n - 1)
        a.label(tag + "_q").abs(0xBD, PALT + first).b(0x29, 0xFC, 0x09, pal).abs(0x9D, PALT + first).b(0xCA)
        a.br(0x10, tag + "_q")
        a.label(tag + "_o").b(0x68, 0xAA, 0x68, 0xA8, 0x60)
    # NPD (Aquamentus made; X, Y kept): PDF by the threat value; RPG off its touch; the Pink Devil's start (bank 8)
    a.label("npd").b(0x98, 0x48).abs(0x20, "nsum").b(0xA0, 0x00, 0xC9, CUR["p_at"]).br(0x90, "pd_v").b(0xC8)
    a.label("pd_v").abs(0x8C, PDF)
    if not rpg:
        a.b(0xA9, _wram(rom, DMG + AQUA)).b(0xC0, 0x00).br(0xF0, "pd_t").b(0xA9, PD_TOUCH)
        a.label("pd_t").abs(0x8D, DMG + AQUA)
    a.b(0xC0, 0x00).br(0xF0, "pd_o").abs(0x20, "ne_pdi")
    a.label("pd_o").b(0x68, 0xA8, 0x60)
    # ND1 (the single Digdogger made; X, Y kept): the firebat one by the threat value (bank 8's D1I), else D1F 0
    a.label("nd1").b(0x98, 0x48).abs(0x20, "nsum").b(0xC9, CUR["d_at"]).br(0x90, "n1_n")
    a.abs(0x20, "ne_d1i").abs(0x4C, "n1_o")
    a.label("n1_n").b(0xA9, 0x00).abs(0x8D, D1F)
    a.label("n1_o").b(0x68, 0xA8, 0x60)
    # NPAT (a Patra made; X, Y kept): PATF by the threat value; its center's frame's palette (3 dark); dark: the
    # colors and timer (bank 8), RPG off its beam's damage
    pp = _wram(rom, PALT + PAT_FRAME)
    a.label("npat").b(0x98, 0x48).abs(0x20, "nsum").b(0xA0, 0x00, 0xC9, CUR["t_at"]).br(0x90, "pa_v").b(0xC8)
    a.label("pa_v").abs(0x8C, PATF).b(0xA9, pp).b(0xC0, 0x00).br(0xF0, "pa_p").b(0x09, 0x03)
    a.label("pa_p").abs(0x8D, PALT + PAT_FRAME).b(0xC0, 0x00).br(0xF0, "pa_o")
    if not rpg:
        a.b(0xA9, PAT_BEAM).abs(0x8D, DMG + BEAM)
    a.abs(0x20, "ne_pati")
    a.label("pa_o").b(0x68, 0xA8, 0x60)
    # SPC: C set on an overworld screen with a rock or gravestone to push, or in a level (palette 3 not the
    # overworld's); X, Y kept
    a.label("spc").b(0xA5, 0x10).br(0xD0, "sp_y").abs(0xAD, PUSHED)
    for t in PUSH_TYPES:
        a.b(0xC9, t).br(0xF0, "sp_y")
    a.b(0x18, 0x60)
    a.label("sp_y").b(0x38, 0x60)


def apply(rom: bytearray, rpg: bool) -> dict:
    """Bank 4's part (before z1rpg.enemies in RPG on: its HP calls NDARK, its table TGET)."""
    from .stats import LV
    from .stick import TIER
    ofirst = _wram(rom, FRAMES + OCT_SLOW + 1)
    on_ = _wram(rom, FRAMES + OCT_BLUE + 1) - ofirst
    assert ofirst == _wram(rom, FRAMES + OCT_FAST + 1) and on_ == 6, (ofirst, on_)
    kfirst = _wram(rom, FRAMES + KNUT + 1)
    kn = _wram(rom, FRAMES + KNUT_BLUE + 1) - kfirst
    assert kn == 6, kn
    a = Asm(space.next_free(rom, "bank4"))
    # AQU (UpdateObject's entry for Aquamentus, X it): the Pink Devil's frame first (bank 8), then the game's update
    # from where it says
    a.label("aqu").abs(0xAD, PDF).br(0xF0, "aq_g").b(0x8A, 0x48, 0xA2, FN["NE_PDFR"]).abs(0x20, GATE).b(0xA8, 0x68, 0xAA)
    a.b(0x98).br(0xF0, "aq_g").b(0xC9, 0x01).br(0xF0, "aq_1").abs(0x4C, AQ_REST)
    a.label("aq_1").abs(0x4C, AQ_SHOOT)
    a.label("aq_g").abs(0x4C, AQ_UPDATE)
    # FYU (UpdateObject's entry for FAIRY, X it): state 3 the firebat Digdogger's waiting mini (bank 8's D1W; 2: the
    # mini back); else the move and draw (bank 8), then - still here - the cave flame's touch
    a.label("fyu").b(0xB5, 0xAC, 0xC9, 0x03).br(0xD0, "fu_m").b(0x8A, 0xA2, FN["NE_D1W"]).abs(0x20, GATE)
    a.b(0xC9, 0x02).br(0xF0, "fu_b").b(0x60)
    a.label("fu_b").abs(0xAE, 0x0340).b(0xA9, DMINI).abs(0x9D, 0x034F).abs(0x20, "ninit_o")                 # (the mini again: its make,
    a.abs(0xAD, D1SAVE).b(0x95, 0xAC, 0xA9, 0x01).abs(0x9D, 0x046B).b(0x60)               #  its state back)
    a.label("fu_m").b(0x8A, 0xA2, FN["NE_FYDR"]).abs(0x20, GATE).b(0xAA).abs(0xBD, 0x034F).br(0xF0, "fu_r")
    a.b(0xC9, FAIRY).br(0xD0, "fu_t").b(0xB5, 0xAC, 0xC9, 0x04).br(0xF0, "fu_r")              # (an ice flame: no touch)
    a.label("fu_t")
    a.abs(0x4C, FAIRY_TOUCH)
    a.label("fu_r").b(0x60)
    # NINIT_O (X a slot, its type in): the game's InitObject for it ($0340 kept); X kept
    a.label("ninit_o").abs(0xAD, 0x0340).b(0x48).abs(0x8E, 0x0340).abs(0x20, INITOBJ).abs(0xAE, 0x0340)
    a.b(0x68).abs(0x8D, 0x0340).b(0x60)
    # D1U (UpdateObject's entry for the mini, X it): the firebat one's frame first (bank 8; 1: the dark begun - its
    # Keese), then the game's update while it's still the mini
    a.label("d1u").abs(0xAD, D1F).br(0xD0, "du_on").abs(0x4C, "du_g")
    a.label("du_on").b(0x8A, 0x48, 0xA2, FN["NE_D1M"]).abs(0x20, GATE).b(0xA8, 0x68, 0xAA)
    a.b(0xC0, 0x01).br(0xF0, "du_ks").abs(0x4C, "du_c")
    a.label("du_ks").b(0x8A, 0x48, 0xA9, D1_KEESE, 0x85, 0x0C, 0xA5, 0x18, 0x45, 0x15, 0x85, 0x0A)
    a.label("du_k").abs(0x20, FIND_SLOT).br(0xF0, "du_x").b(0x98, 0xAA, 0xA9, KEESE).abs(0x9D, 0x034F).abs(0x20, "ninit_o")
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).abs(0xBD, 0x04BF).b(0x09, 0x20).abs(0x9D, 0x04BF)   # (no cloud; young)
    # (at a random square of the room: x $20 + 16 x 0-11, y $5D + 16 x 0-6; not within $18 of Link)
    a.b(0xA5, 0x0A, 0x18, 0x69, 0x47, 0x85, 0x0A)                                   # (each the next square)
    a.label("du_p").b(0xA5, 0x0A, 0x29, 0x0F, 0xC9, 0x0C).br(0x90, "du_xx").b(0xE9, 0x0C)
    a.label("du_xx").b(0x0A, 0x0A, 0x0A, 0x0A, 0x69, 0x20, 0x95, 0x70, 0xA5, 0x0A, 0x4A, 0x4A, 0x4A, 0x4A, 0x29, 0x07)
    a.b(0xC9, 0x07).br(0x90, "du_yy").b(0xA9, 0x03)
    a.label("du_yy").b(0x0A, 0x0A, 0x0A, 0x0A, 0x69, 0x5D, 0x95, 0x84)
    for c, lab in ((0x70, "du_dx"), (0x84, "du_dy")):
        a.b(0xB5, c, 0x38, 0xE5, c).br(0xB0, lab).b(0x49, 0xFF, 0x69, 0x01)
        a.label(lab).b(0xC9, 0x18).br(0xB0, "du_ok")
    a.b(0xA5, 0x0A, 0x18, 0x69, 0x35, 0x85, 0x0A).br(0xD0, "du_p")                # (too near: the next square)
    a.label("du_ok").b(0xC6, 0x0C).br(0xD0, "du_k")
    a.label("du_x").b(0x68, 0xAA, 0x60)
    a.label("du_c").abs(0xBD, 0x034F).b(0xC9, DMINI).br(0xF0, "du_g").b(0x60)
    a.label("du_g").abs(0x4C, 0x0000)    # (patched: the mini's own update)
    LABELS["du_orig"] = a.org + len(a.out) - 2
    # OPAL (an eye's draw): palette 2, 3 while the Patras are dark
    a.label("opal").b(0xA9, 0x02).abs(0x0D, PATF).abs(0x4C, 0x7988)
    # PTICK (its center's update's JSR $ABAE, X it): then, dark and not on the clock, the beams' timer (bank 8's PFIRE)
    a.label("ptick").abs(0x20, PAT_UPD).abs(0xAD, PATF).br(0xF0, "pk_r").abs(0xAD, 0x066C).br(0xD0, "pk_r")
    a.abs(0xCE, PTIME).br(0xD0, "pk_r").b(0xA9, PAT_T).abs(0x8D, PTIME)
    a.b(0x8A, 0x48, 0xA2, FN["NE_PFIRE"]).abs(0x20, GATE).b(0x68, 0xAA)
    a.label("pk_r").b(0x60)
    # WDROP (a red Wizzrobe's visible time, X; the game's LDA $AC,X / CMP #$B0 after): a Bomber's red bomb at WIZ_DROP
    a.label("wdrop").abs(0xAD, WIZF).br(0xF0, "wd_r").b(0xB5, 0xAC, 0xC9, WIZ_DROP).br(0xD0, "wd_r").abs(0x20, "wbomb")
    a.label("wd_r").b(0xB5, 0xAC, 0xC9, 0xB0, 0x60)
    # WCHK (its bomb / fire checks, X): the game's; a Bomber's the fire only (WIZ_MASK) - the blue candle's third
    # hit kills it (each a third: RPG off 4 of its 12), the red's first
    a.label("wchk").abs(0xBD, 0x034F).b(0xC9, WIZ).br(0xD0, "wc_o").abs(0xAD, WIZF).br(0xD0, "wc_u")
    a.label("wc_o").b(0xA0, 0x10).abs(0x20, CHECK_BF).b(0xA0, 0x11).abs(0x4C, CHECK_BF)
    a.label("wc_u").b(0xA9, WIZ_MASK).abs(0x9D, 0x04B2).b(0xA0, 0x10).abs(0x20, "wfire").b(0xA0, 0x11)
    a.label("wfire").b(0x84, 0x00).abs(0xB9, 0x00AC).b(0xC9, 0x20).br(0x90, "wf_r")          # (a fire: $20 and up)
    a.b(0xA9, 0x20, 0x85, 0x09, 0xA9, 0x0E, 0x85, 0x0D)
    a.abs(0xB9, 0x0070).b(0x18, 0x69, 0x08, 0x85, 0x04).abs(0xB9, 0x0084).b(0x18, 0x69, 0x08, 0x85, 0x05)
    a.b(0xA5, 0x0D).abs(0x20, COLLIDE).br(0xF0, "wf_r")
    a.abs(0xAD, CANDLE).b(0xC9, 0x02).br(0xB0, "wf_k").abs(0xFE, 0x046B).abs(0xBD, 0x046B).b(0xC9, 0x03).br(0xB0, "wf_k")
    a.b(0xA9, 0x01 if rpg else WIZ_BLUE_OFF).br(0xD0, "wf_d")
    a.label("wf_k").b(0xA9, 0xFF)
    a.label("wf_d").b(0x85, 0x07).abs(0x20, HIT)
    a.abs(0xBD, 0x04B2).b(0x25, 0x09).br(0xD0, "wf_r").abs(0x20, KNOCK)
    a.label("wf_r").b(0x60)
    if not rpg:                         # WDEATH (RPG off: the death's kill count, X): a Bomber leaves a red bomb
        a.label("wdeath").abs(0xBD, 0x034F).b(0xC9, WIZ).br(0xD0, "wx_r").abs(0xAD, WIZF).br(0xF0, "wx_r")
        a.abs(0x20, "wbomb")
        a.label("wx_r").abs(0xBD, 0x034F).b(0x60)
    # WBOMB (X the Wizzrobe): a red bomb (BOMB, lit then the blast) at its feet; at most WIZ_BOMBS out, none within
    # 16 px of another (X, Y kept)
    a.label("wbomb").b(0x98, 0x48, 0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
    a.label("wb_l").abs(0xB9, 0x034F).b(0xC9, BOMB).br(0xD0, "wb_n").b(0xE6, 0x0E)
    a.b(0xB5, 0x70, 0x18, 0x69, 0x04, 0x38).abs(0xF9, 0x0070).abs(0x20, "abs").b(0xC9, 0x10).br(0xB0, "wb_n")
    a.b(0xB5, 0x84, 0x38).abs(0xF9, 0x0084).abs(0x20, "abs").b(0xC9, 0x10).br(0x90, "wb_x")
    a.label("wb_n").b(0x88).br(0xD0, "wb_l")
    a.b(0xA5, 0x0E, 0xC9, WIZ_BOMBS).br(0xB0, "wb_x")
    a.abs(0x20, FIND_SLOT).br(0xF0, "wb_x")
    a.b(0x8A, 0x48, 0x98, 0xAA, 0xA9, BOMB).abs(0x9D, 0x034F)
    a.b(0xA9, 0x00).abs(0x9D, 0x0405).b(0x95, 0xAC, 0x95, 0x28).abs(0x9D, 0x04B2)
    a.abs(0xBD, 0x04BF).b(0x09, 0x20).abs(0x9D, 0x04BF)
    a.b(0x68, 0xA8, 0x94, 0x98)
    a.abs(0xB9, 0x0070).b(0x18, 0x69, 0x04, 0x95, 0x70).abs(0xB9, 0x0084).b(0x95, 0x84)
    a.b(0x98, 0xAA)
    a.label("wb_x").b(0x68, 0xA8, 0x60)
    # GLU (UpdateObject's entry for a Gleeok, X slot 1): frost, bank 8's frame first; then the game's
    a.label("glu").abs(0xAD, GLF).br(0xF0, "gu_g").b(0x8A, 0x48, 0xA2, FN["NE_FGFR"]).abs(0x20, GATE).b(0x68, 0xAA)
    a.label("gu_g").abs(0x4C, GLEE_UPDATE)
    # GSH (a head on its neck shoots): frost, an ice flame (bank 8) - no fireball
    a.label("gsh").abs(0xAD, GLF).br(0xF0, "gh_o").b(0x8A, 0x48, 0xA2, FN["NE_FGS"]).abs(0x20, GATE).b(0x68, 0xAA, 0x60)
    a.label("gh_o").b(0xA9, 0x56).abs(0x4C, 0x82AF)
    # MANU (UpdateObject's entry for Manhandla, X a part): bone grey, bank 8's frame first; then the game's
    a.label("manu").abs(0xAD, MANF).br(0xF0, "mu_g").b(0x8A, 0x48, 0xA2, FN["NE_GMFR"]).abs(0x20, GATE).b(0x68, 0xAA)
    a.label("mu_g").abs(0x4C, MAN_UPDATE)
    # MSHOT (a head's fireball): none from the bone grey one
    a.label("mshot").abs(0xAD, MANF).br(0xF0, "ms_o").b(0x60)
    a.label("ms_o").b(0xA9, 0x56).abs(0x4C, 0x82AF)
    # MPAL (its draw): palette 1, 3 bone grey
    a.label("mpal").b(0x29, 0x80, 0x09, 0x01).abs(0xAC, MANF).br(0xF0, "mp_o").b(0x09, 0x02)
    a.label("mp_o").abs(0x4C, 0x7988)
    # NINIT (Y a type, X kept, Y kept): the new kinds' inits (bank 8's NE_INIT)
    a.label("ninit")
    for t in (OCT_SLOW, OCT_FAST, KNUT, AQUA, DIG1, PATRA[0], MANH, WIZ) + GLEEOKS:
        a.b(0xC0, t).br(0xF0, "ni_go")
    a.b(0xC0, PATRA[1]).br(0xD0, "ni_r")
    a.label("ni_go").b(0x98, 0x48, 0x8A, 0x48, 0xA2, FN["NE_INIT"]).abs(0x20, GATE).b(0x68, 0xAA, 0x68, 0xA8)
    a.label("ni_r").b(0x60)
    if rpg:
        # TGET (Y a type below $4B): A the seed's health for it (z1rpg.enemies' table), a dark one's
        # (a table: each new kind's type, its flag's low byte - the stack page's - and its health)
        tt = [(OCT_SLOW, DARKF, CUR["hp"]), (OCT_FAST, DARKF, CUR["hp"]), (KNUT, KNUTF, CUR["k_hp"]),
              (AQUA, PDF, CUR["p_hp"]), (DMINI, D1F, CUR["d_hp"]), (PATRA[0], PATF, CUR["t_hp"]),
              (PATRA[1], PATF, CUR["t_hp"]), (EYES[0], PATF, CUR["t_eye"]), (EYES[1], PATF, CUR["t_eye"]),
              (MANH, MANF, CUR["m_hp"]), (WIZ, WIZF, CUR["w_hp"])]
        assert all(f >> 8 == 1 for _, f, _ in tt)
        a.label("tget").abs(0x8C, TT).b(0x8A, 0x48, 0xA2, len(tt) - 1)
        a.label("tg_l").abs(0xAD, TT).abs(0xDD, "tg_ty").br(0xD0, "tg_x").abs(0xBC, "tg_fl").abs(0xB9, 0x0100)
        a.br(0xF0, "tg_x").abs(0xBD, "tg_hp").abs(0x8D, TV).b(0x68, 0xAA).abs(0xAC, TT).abs(0xAD, TV).b(0x60)
        a.label("tg_x").b(0xCA).br(0x10, "tg_l").b(0x68, 0xAA).abs(0xAC, TT)
        a.label("tg_n").abs(0xB9, 0x0000)   # (patched: z1rpg.enemies' table)
        LABELS["tget_tbl"] = a.org + len(a.out) - 2
        a.b(0x60)
        a.label("tg_ty").b(*[t for t, _, _ in tt])
        a.label("tg_fl").b(*[f & 0xFF for _, f, _ in tt])
        a.label("tg_hp").b(*[h for _, _, h in tt])
    else:
        # NOFF (the spawn's health, fixed bank $FD64, bank 4 in): the game's; a dark one's
        a.label("noff").abs(0x20, 0xB000).b(0x48, 0x98, 0x48, 0xA4, 0x00).abs(0x20, "ninit")
        # (the fireball's damage: the Pink Devil's while it's made, else the game's - every other kind's make)
        a.b(0xA9, _wram(rom, DMG + FIRE)).b(0xC0, AQUA).br(0xD0, "no_f").abs(0xAD, PDF).br(0xF0, "no_f0")
        a.b(0xA9, PD_FIRE).br(0xD0, "no_f")
        a.label("no_f0").b(0xA9, _wram(rom, DMG + FIRE))
        a.label("no_f").abs(0x8D, DMG + FIRE)
        # (the beam's: the dark Patra's from its make, else the game's - but its eyes' makes)
        for t in PATRA + EYES:
            a.b(0xC0, t).br(0xF0, "no_bk")
        a.b(0xA9, _wram(rom, DMG + BEAM)).abs(0x8D, DMG + BEAM)
        a.label("no_bk")
        for t in GLEEOKS + (0x46,):     # (an ice flame's burst: the frost Gleeok's from its make, else the red bombs')
            a.b(0xC0, t).br(0xF0, "no_gk")
        a.b(0xA9, OFF_BOMB).abs(0x8D, DMG + BOMB)
        a.label("no_gk")
        dark_check(a, "no_d", "no_k")
        a.label("no_d").b(0x68, 0xA8, 0x68, 0xA9, OFF_HP, 0x60)
        a.label("no_k")
        knut_check(a, "no_e", "no_p")
        a.label("no_e").b(0x68, 0xA8, 0x68, 0xA9, KNUT_HP, 0x60)
        a.label("no_p")
        pd_check(a, "no_q", "no_m")
        a.label("no_q").b(0x68, 0xA8, 0x68, 0xA9, PD_HP, 0x60)
        a.label("no_m").b(0xC0, DMINI).br(0xD0, "no_mh").abs(0xAD, D1F).br(0xF0, "no_mh")
        a.b(0x68, 0xA8, 0x68, 0xA9, D1_HP, 0x60)
        a.label("no_mh").b(0xC0, MANH).br(0xD0, "no_wz").abs(0xAD, MANF).br(0xF0, "no_wz")
        a.b(0x68, 0xA8, 0x68, 0xA9, M_HP, 0x60)
        a.label("no_wz").b(0xC0, WIZ).br(0xD0, "no_o").abs(0xAD, WIZF).br(0xF0, "no_o")
        a.b(0x68, 0xA8, 0x68, 0xA9, WIZ_HP, 0x60)
        a.label("no_o").b(0x68, 0xA8, 0x68, 0x60)
    # FACE (the walkers' turn to face Link, lined up: STY ObjDir,X / LDA $18,X; any walker, only then): a Darkernut
    # stops to throw - with 3 monsters or fewer in the room, no sword out, at most 2 pausing
    a.label("face").b(0x94, 0x98).abs(0xBD, 0x034F).b(0xC9, KNUT).br(0xD0, "f_r").abs(0xAD, KNUTF).br(0xF0, "f_r")
    a.abs(0xBD, 0x0451).br(0xD0, "f_r").b(0x98, 0x48, 0x8A, 0x48, 0xA2, FN["NE_FACE"]).abs(0x20, GATE)
    a.b(0x68, 0xAA, 0x68, 0xA8)
    a.label("f_r").b(0xB5, 0x18, 0x60)
    # WALK (the Darknuts' update, A = $80, X the Darknut; Y free): a pausing one (a Darkernut only) the Stalfos'
    # pause after its walk; else straight on
    a.label("walk").abs(0xBC, 0x0451).br(0xD0, "w_p").abs(0x4C, WALK)
    a.label("w_p").abs(0x20, WALK).b(0xA9, KNUT_SPEED, 0x85, 0x01).abs(0x4C, PAUSE)
    # SW4 (the Stalfos' pause's throw: JSR SPAWN, A / $00 the sword; X the thrower): a Darkernut's sword goes four
    # ways (the three more from SPAWN, its way set to each other one and back)
    a.label("sw4").abs(0x20, SPAWN).br(0x90, "s4_r").abs(0xBD, 0x034F).b(0xC9, KNUT).br(0xD0, "s4_ok")
    a.abs(0xAD, KNUTF).br(0xF0, "s4_ok")
    a.b(0xB5, 0x98).abs(0x8D, SUM).b(0xA9, 0x03).abs(0x8D, CNT)
    a.label("s4_d").abs(0xAC, CNT).abs(0xB9, "dirs").abs(0xCD, SUM).br(0xF0, "s4_n")
    a.b(0x95, 0x98, 0xA9, SWORD, 0x85, 0x00).abs(0x20, SPAWN)                   # (X back: SPAWN's $0340)
    a.label("s4_n").abs(0xCE, CNT).br(0x10, "s4_d")
    a.abs(0xAD, SUM).b(0x95, 0x98)
    a.label("s4_ok").b(0x38)
    a.label("s4_r").b(0x60)
    a.label("dirs").b(0x01, 0x02, 0x04, 0x08)
    # NDROP (the drop group's table read; A the type): a dark Octorok drops as the blue ones (group C, 2)
    a.label("ndrop").b(0xC9, OCT_SLOW).br(0xF0, "dr_d").b(0xC9, OCT_FAST).br(0xD0, "dr_n")
    a.label("dr_d").abs(0xAC, DARKF).br(0xF0, "dr_n").b(0xA0, 0x02, 0x84, 0x01)
    a.label("dr_n").b(0xA4, 0x01).abs(0xB9, 0xB03A).b(0x60)
    # SHOT (the walkers' shot, once a shot; X the shooter, the new shot's slot $59): a dark Octorok's rock is a
    # red bomb (ROCKB)
    a.label("shot").abs(0x20, SPAWN).br(0x90, "sh_r").b(0xA4, 0x59).abs(0xB9, 0x034F).b(0xC9, ROCK).br(0xD0, "sh_s")
    a.abs(0xBD, 0x034F).b(0xC9, OCT_BLUE).br(0xB0, "sh_s").abs(0xAD, DARKF).br(0xF0, "sh_s")
    # (owner 2026-12-23: lag) at most MAX_BOMBS red bombs and blasts at a time - past that a plain rock
    a.b(0xA9, 0x00).abs(0x8D, CNT).b(0xA0, 0x0B)
    a.label("sh_c").abs(0xB9, 0x034F).b(0xC9, ROCKB).br(0xF0, "sh_b").b(0xC9, BOMB).br(0xD0, "sh_n")
    a.label("sh_b").abs(0xEE, CNT)
    a.label("sh_n").b(0x88).br(0xD0, "sh_c")
    a.abs(0xAD, CNT).b(0xC9, MAX_BOMBS).br(0xB0, "sh_s").b(0xA4, 0x59)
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
    # (state 0, just dropped - whatever its timer: lit now, LIT_T frames: 1 the bomb, 2 the blast, 3 the clouds)
    a.label("bomb").b(0xB5, 0xAC).br(0xF0, "b_lit").b(0xB5, 0x28).br(0xD0, "b_draw")
    a.b(0xB5, 0xAC, 0xC9, 0x03).br(0x90, "b_next")
    a.b(0xA9, 0x00).abs(0x9D, 0x034F).b(0x95, 0xAC, 0x60)                         # gone
    a.label("b_lit").b(0xF6, 0xAC, 0xA9, LIT_T, 0x95, 0x28).br(0xD0, "b_draw")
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
    t = R.off(7, UPDATE_TABLE) + 2 * FAIRY
    assert rom[t:t + 2] == rom[R.off(7, UPDATE_TABLE):R.off(7, UPDATE_TABLE) + 2], "type $19: DoNothing"
    rom[t:t + 2] = bytes([L["fyu"] & 0xFF, L["fyu"] >> 8])
    t = R.off(7, UPDATE_TABLE) + 2 * DMINI
    R.patch(rom, 4, LABELS["du_orig"], b"\x00\x00", bytes(rom[t:t + 2]), "newenemies: the mini's update")
    rom[t:t + 2] = bytes([L["d1u"] & 0xFF, L["d1u"] >> 8])
    t = R.off(7, UPDATE_TABLE) + 2 * AQUA
    assert rom[t:t + 2] == bytes([AQ_UPDATE & 0xFF, AQ_UPDATE >> 8]), "Aquamentus' update"
    R.expect(rom, R.off(4, AQ_UPDATE), bytes.fromhex("ad6c06d00620a29720ef97"), "newenemies: Aquamentus' update")
    rom[t:t + 2] = bytes([L["aqu"] & 0xFF, L["aqu"] >> 8])
    d = R.off(1, DMG + 0x3870 + FAIRY)
    assert rom[d] == 0x00, hex(rom[d])
    rom[d] = PD_FAIRY                   # (RPG on: stats' DMG_HP)
    for ty in (ROCKB, BOMB):            # (the touch: the blast's - RPG on, stats' DMG_HP)
        d = R.off(1, DMG + 0x3870 + ty)
        assert rom[d] == 0x80, hex(rom[d])
        rom[d] = OFF_BOMB
    R.patch(rom, 4, WALK_AT, WALK_BYTES, bytes([0x20, L["walk"] & 0xFF, L["walk"] >> 8]), "newenemies: the Darknuts' walk")
    R.patch(rom, 4, FACE_AT, FACE_BYTES, bytes([0x20, L["face"] & 0xFF, L["face"] >> 8, 0xEA]),
            "newenemies: the walkers' turn")
    R.expect(rom, R.off(4, PAUSE), bytes.fromhex("a50148a000bdf004"), "newenemies: the Stalfos' pause")
    R.patch(rom, 4, SW_AT, bytes.fromhex("2079b1"), bytes([0x20, L["sw4"] & 0xFF, L["sw4"] >> 8]),
            "newenemies: the Stalfos' pause's throw")
    R.patch(rom, 4, WDROP_AT, WDROP_BYTES, bytes([0x20, L["wdrop"] & 0xFF, L["wdrop"] >> 8, 0xEA]),
            "newenemies: a red Wizzrobe's visible time")
    R.patch(rom, 4, WCHK_AT, WCHK_BYTES, bytes([0x20, L["wchk"] & 0xFF, L["wchk"] >> 8]) + b"\xEA" * 7,
            "newenemies: a red Wizzrobe's bomb / fire checks")
    if not rpg:
        R.patch(rom, 7, WDEATH_AT, bytes.fromhex("bd4f03"), bytes([0x20, L["wdeath"] & 0xFF, L["wdeath"] >> 8]),
                "newenemies: the death's kill count")
    for g in GLEEOKS:
        t = R.off(7, UPDATE_TABLE) + 2 * g
        assert rom[t:t + 2] == bytes([GLEE_UPDATE & 0xFF, GLEE_UPDATE >> 8]), "the Gleeok's update"
        rom[t:t + 2] = bytes([L["glu"] & 0xFF, L["glu"] >> 8])
    R.patch(rom, 4, GSHOT_AT, GSHOT_BYTES, bytes([0x20, L["gsh"] & 0xFF, L["gsh"] >> 8, 0xEA, 0xEA]),
            "newenemies: a Gleeok head's shot")
    # LFZ (bank 5: Link's input step, frozen - STUN - none; its last frame his colors back)
    b5 = Asm(space.next_free(rom, "bank5"))
    b5.label("lfz").abs(0xAD, STUN).br(0xD0, "lz_f").abs(0x4C, 0xB29A)
    b5.label("lz_f").abs(0xCE, STUN).br(0xD0, "lz_r").abs(0xAE, BUF)
    for k, v in enumerate((0x3F, 0x11, 0x03)):
        b5.b(0xA9, v).abs(0x9D, BUF + 1 + k)
    b5.abs(0xAD, LINK_PAL).abs(0x9D, BUF + 4)
    for k, v in enumerate(LINK_REST + (0xFF,)):
        b5.b(0xA9, v).abs(0x9D, BUF + 5 + k)
    b5.b(0x8A, 0x18, 0x69, 0x06).abs(0x8D, BUF)
    b5.label("lz_r").b(0x60)
    c5 = b5.final()
    assert space.alloc(rom, "bank5", c5) == b5.org
    R.patch(rom, 7, LINK_IN_AT, bytes.fromhex("209ab2"), bytes([0x20, b5.labels["lfz"] & 0xFF, b5.labels["lfz"] >> 8]),
            "newenemies: Link's input step")
    t = R.off(7, UPDATE_TABLE) + 2 * MANH
    assert rom[t:t + 2] == bytes([MAN_UPDATE & 0xFF, MAN_UPDATE >> 8]), "Manhandla's update"
    rom[t:t + 2] = bytes([L["manu"] & 0xFF, L["manu"] >> 8])
    R.patch(rom, 4, MSHOT_AT, MSHOT_BYTES, bytes([0x20, L["mshot"] & 0xFF, L["mshot"] >> 8, 0xEA, 0xEA]),
            "newenemies: a Manhandla head's fireball")
    R.patch(rom, 4, MPAL_AT, MPAL_BYTES, bytes([0x20, L["mpal"] & 0xFF, L["mpal"] >> 8, 0xEA, 0xEA, 0xEA, 0xEA]),
            "newenemies: Manhandla's draw")
    R.patch(rom, 4, OPAL_AT, OPAL_BYTES, bytes([0x20, L["opal"] & 0xFF, L["opal"] >> 8]), "newenemies: an eye's draw")
    R.patch(rom, 4, PTICK_AT, bytes([0x20, PAT_UPD & 0xFF, PAT_UPD >> 8]), bytes([0x20, L["ptick"] & 0xFF, L["ptick"] >> 8]),
            "newenemies: Patra's update")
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
        s += (f"  Darkernuts (threat value {CUR['k_at']}): {CUR['k_hp']} health, touch {CUR['k_touch']}, sword "
              f"{CUR['k_sword']}, {CUR['k_xp']} XP\n")
        s += (f"  the Pink Devil Aquamentus (threat value {CUR['p_at']}): {CUR['p_hp']} health, touch {CUR['p_touch']}, "
              f"fairies {CUR['p_fairy']}, fireball {CUR['p_fire']}, {CUR['p_xp']} XP\n")
        s += (f"  the firebat Digdogger (threat value {CUR['d_at']}): mini {CUR['d_hp']} health, touch {CUR['d_touch']}, "
              f"Keese bite {CUR['d_bite']}, bats {CUR['d_bat']}\n")
        s += (f"  the dark Patras (threat value {CUR['t_at']}): {CUR['t_hp']} health, eyes {CUR['t_eye']}, touch "
              f"{CUR['t_touch']} / {CUR['t_etouch']}, beams {CUR['t_beam']}, {CUR['t_xp']} XP\n")
        s += (f"  the bone grey Manhandla (threat value {CUR['m_at']}): {CUR['m_hp']} a head, touch {CUR['m_touch']}, "
              f"bombs {CUR['m_bomb']}, {CUR['m_xp']} XP\n")
        s += (f"  Bomber Wizzrobes (threat value {CUR['w_at']}): {CUR['w_hp']} health, touch {CUR['w_touch']}, "
              f"bombs {CUR['w_bomb']}\n")
        s += (f"  the frost Gleeok (threat value {CUR['g_at']}): heads x 1.25, touch {CUR['g_touch']}, ice flames' "
              f"bursts {CUR['g_blast']}, XP x 1.25\n")
    else:
        s += f"  dark Octoroks (threat value {CUR['at']}): 4 hits, touch 1 heart, red bomb 3 hearts\n"
        s += f"  Darkernuts (threat value {CUR['k_at']}): 6 hits, touch 2 hearts, sword 2 hearts\n"
        s += f"  the Pink Devil Aquamentus (threat value {CUR['p_at']}): 12 hits, touch 2 hearts, fairies 2 hearts, fireball 1\n"
        s += f"  the firebat Digdogger (threat value {CUR['d_at']}): mini 12 hits, Keese bite 2 hearts, bats 1\n"
        s += f"  the dark Patras (threat value {CUR['t_at']}): touch 2 hearts, beams 2 hearts\n"
        s += f"  the bone grey Manhandla (threat value {CUR['m_at']}): 6 hits a head, touch 2 hearts, bombs 3\n"
        s += f"  Bomber Wizzrobes (threat value {CUR['w_at']}): 12 hits, touch 2 hearts, bombs 3\n"
        s += f"  the frost Gleeok (threat value {CUR['g_at']}): touch 4 hearts, ice flames' bursts 2\n"
    return s
