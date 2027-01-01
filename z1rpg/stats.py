"""Stats, the HUD and XP (owner 2026-12-14).

Units: 1 HP = 1/16 of a heart; 1 ATK = 1/16 of a wood-sword hit (an enemy's health byte: a red Octorok 16).

  HP / max HP   16 bits each (a new file: the seed's roll of 1-16 for both, owner 2026-12-14; max HP at most 999)      MP / max MP   8 bits (a new file: the seed's roll of 1-16 for both, owner 2026-12-14; magic later)
  LV            1-30 (start 1)                                   XP            16 bits
  STR, INT, DEF a new file: the seed's roll of 1-5 each (owner 2026-12-14). STR isn't in the sword's damage yet.
                DEF: x 2 the blue ring, x 2.5 the red, x 3 the upgraded red, then +5 the magic shield
                (owner 2026-12-16; rings no longer halve damage)

The file's stats: STATS (save RAM, working) and SAVED (its saved copy; z1rpg.save copies them with the grids' room
memory: load, save, a new file's defaults).

Hearts as a mirror. Link's hearts bytes ($066F: containers - 1 | full hearts, $0670: the last heart's part) follow
HP and max HP (SYNC, after every change), so the game's own readers keep working: the sword beam at full health, the
low-health beep, the white and magical swords' heart checks, the file select's hearts. (The beam: only from the
white sword on and at full HP - SYNC keeps the last heart below half otherwise.) (Exact up to 255 max HP;
above, sixteen containers and HP in 256ths of max HP: full only at max HP.)

The game's writers of hearts call bank 8 through the gate instead:
  damage    WRAM $7B5B (after the damage is read: $0D whole hearts, $0E sixteenths) -> DMG (the argument: the hitting
            object's slot): damage = DMG_HP's for its type where set, else $0D * 16 + $0E / 16; times the area's
            (AREA_MULT: the overworld 1, levels 1-9 1.5-5); minus DEF - at least a tenth of the hit before DEF
            (rounded up, at least 1; owner 2026-12-15) - from HP; HP 0: the game's death.
  refill    bank 5 $B1EF (a fairy, a potion, the triforce: a step a frame) -> HSTEP: HP + 1 a frame; done when full.
  heart     WRAM $744E (a heart picked up: $0A + 1 hearts) -> HEART: a small heart HP + 10, a fairy HP + 50
            (owner 2026-12-14; z1rpg.drops). A fairy fountain's refill fills MP at once (HSTEP).
  container WRAM $7404 -> CONT: max HP + 15, HP + 15 (owner 2026-12-14).
  start     bank 5 $8B77 (a file started or continued: three hearts) -> START: HP = half max HP, at least 50, at most max HP.
  old man   bank 1 $8C1F (pay with a heart container) -> TAKE: max HP - 16 (above 48; HP - 16, at least 1), else HP 1.
  kill      bank 7 $FCBD (the death routine's kill count, bank 4 in) -> KILL: the game's count, XP, levels.

XP for a kill (object types below $4B): XP_VALUE's where set (owner 2026-12-14: red Octoroks 1, blue 2; red Leevers 3, blue 5; Zora 7; Keese, Gels 1; Stalfos 3; red
Goriya 5, blue 8; red Darknut 6, blue 12; Zol 3 (killed in one hit: one that splits
is no kill); Vire 8; Gibdo 11; Pols Voice 10; red Wizzrobe 6; blue Wizzrobe 15;
Like Like 14; Manhandla 75 (the game counts only its last
death - the body's, once the heads are gone - as a kill);
one-headed Gleeok 75, two-headed 150 (the same: once every head is off), three-headed 175, four-headed 200 (owner 2026-12-14: 25 a head past two);
Digdogger 90, for the last little one ($18) killed;
red Gohma ($34) 75, blue ($33) 150; Patra ($47, $48) 200, her small eyes ($25, $26) none; Ganon 255; Dodongo 38 (Aquamentus x 0.75); Moldorm 8,
red Lanmola 19, blue 28 (each for a whole worm: the game counts its last segment's death only);
red Moblin 3, blue 4; red Lynel 9, blue 13; Peahat 5; Ghini 1; Armos 1; Wallmaster 3; Aquamentus 50; red Tektite 1, blue 2; Rope 3), times the multiplier (by triforce pieces), else the
enemy's health (the game's table, 1-15) + its damage in HP / 8, at least 1. The levels: LEVEL_XP, the XP to reach
each level from the one before (owner 2026-12-14: XP counts from 0 again at each level; 2: 10, 3: 20, 4: 30, 5: 50,
6: 75, 7: 100, 8: 150, 9: 200, 10: 300; 11-30 for now 100 more each - then all doubled, owner 2026-12-14). NX: the XP still needed.
Each level up adds the seed's gains for that level (owner 2026-12-14: HP 4-16, STR 1-4, MP 2-6, INT 1-4, DEF 1-4;
set per level 2-30 by the seed): max HP and HP (max HP at most 999), max MP and MP, STR, INT, DEF (each at most 255),
and plays the item jingle.

The HUD. The status bar's right part (columns 22-31, rows 2-6) shows, in place of -LIFE- and the hearts:
  [HP] 48/48        (the current value right-aligned in 3 digits: the slash stays put; owner 2026-12-14)
  [MP]  0/0
  [ST]16 [LV]1
  [DF]0  [XP]0
  [IN]0  [NX]18          (owner 2026-12-14: INT under DEF; LV, XP and NX on the right)
(icons: two small letters in one tile, common background patterns $31-$39; $3A a slash). The game's status record
(WRAM $6D00, every other frame: the hearts and the counts) keeps the counts; DRAW adds two of the five rows after them
each time (all five within 10 frames).
"""
from . import rom as R, space
from .asm import Asm
from .gate import Gate, call, ARG, GATE

STATS = 0x6412                          # working (save RAM)
SAVED = 0x6422                          # saved copy
N_STATS = 16
T = 0x6432                              # scratch
HPL, HPH, MHL, MHH, MP, MMP, LV, XPL, XPH, STR, INT, DEF, QSEL = (STATS + k for k in range(13))
LASTR = 0x0191                          # (0.279) RAM: the roar test's last answer (bit 0) - the stack page's unused bottom
                                        #  (z1rpg.roarhud's ROARF with RPG off, which this is never with)
ROAR_TILES = (0x1B, 0x18, 0x0A, 0x1B)  # (owner 2026-12-15) R O A R: the XP number's place while a room roars   # (QSEL: z1rpg.quest)
RB = T                                  # the row's 10 tiles
NUML, NUMH, DG, CUR, TMP, TMP2 = T + 10, T + 11, T + 12, T + 17, T + 18, T + 19
WPAL_S, WLAST, BOOKF = T + 20, T + 21, T + 22   # (z1rpg.stick: the rod's palette now; B's last state; the book's flame)
SAVY = T + 23                           # (z1rpg.rods: Y kept)
ROW = T + 24                            # the HUD row DRAW writes next (was stats' byte 12, now QSEL)
SAVX = T + 25                           # (z1rpg.statmen: X kept)
LASTRM, LASTLV = T + 26, T + 27         # the room and level DRAW saw last (the MP a room)
CTX = T + 28                            # (z1rpg.counter: the record's place)
SAVX2 = T + 29                          # (z1rpg.roomext: X kept)
SCRATCH_END = T + 30                    # (save RAM free after this)
LOWHP = 0x0192                          # (owner 2026-12-21; RAM, the stack page's unused bottom - 0.243: was $6512, file
                                        # 1's active flag, so RETRY erased a file never saved) 1: HP at 10% of max HP or
                                        # less (0.284; was 5%) - the low-health beep's (z1rpg.tweaks; sync sets it) and
                                        # the HUD numbers' red
# (0.146, owner 2026-12-17: draw only what changed - lag) RAM, the stack page's unused bottom (the stack never comes
# below $01A0; z1rpg.bonus' $0166/$0167 beside): each HUD row's signature last drawn (HSIG, 5), the weapons' (WSIG),
# (0.148) the quest item upkeep's (QSIG), the minimap extras' (MSIG: z1rpg.counter); weapons unchanged this call
# (WSKIP), the calls (REF), the row next forced (FRW), the rows still to look at (SCN), the rows still allowed (BUD)
HSIG, WSIG, QSIG, MSIG = 0x0156, 0x015B, 0x015C, 0x015D
WSKIP, REF, FRW, SCN, BUD = 0x015E, 0x015F, 0x0160, 0x0161, 0x0162
LASTMD = 0x0163                         # (the game's mode last seen: a change - a load, a level, a scroll - redraws all)
DTIER = 0x608F                          # (0.134; save RAM: file 3's items' last bytes, free - 0.141: was $6512, file 1's
                                        #  active flag, so RETRY erased the file) the weapon tier the pictures show (DRAW)
DEFAULTS = {0: 48, 1: 0, 2: 48, 3: 0, 4: 0, 5: 0, 6: 1, 7: 0, 8: 0, 9: 16, 10: 0, 11: 0, 13: 0}   # (13: the weapon tier, 0 the stick)
MAX_LV = 30
MAX_HP = 999                            # (owner 2026-12-14: 999 for now)
CONTAINER = 15                          # (owner 2026-12-14) a heart container: max HP and HP + 15
BRACELET_STR, BOOK_INT, BOOK_MP = 5, 10, 15   # (owner 2026-12-15) the power bracelet's STR; the book's INT, max MP
MAGIC_SWORD_MP = 2                      # (owner 2026-12-15) the magical sword: MP more a room or screen
LEECH_MP, LEECH_DIV = 10, 10            # (0.164, owner 2026-12-18: 10 MP a critical hit, was 2; owner 2026-12-15) heals the hit / 10
SHIELD_DEF = 5                          # (owner 2026-12-15) the magic shield's DEF
MP_A_ROOM = 1                           # (owner 2026-12-14) MP back for every room or screen entered
WAND_MP = 5                             # (owner 2026-12-14) MP a rod's shot costs (z1rpg.quest's MPCK)
BOMB_BASE, BOMB_DMG = 25, 0x7CFA        # (owner 2026-12-14) a bomb's damage 25 + INT / 2 (0.281; red 50 + INT) (WRAM: the game's $40)
START_HP = 50                           # (owner 2026-12-16) a start or continue: half max HP, at least this
# (owner 2026-12-14) the XP to reach each level from the one before (XP counts from 0 again at each level); 11-30 for
# now 100 more each (to be set)
LEVEL_XP = {2: 10, 3: 20, 4: 30, 5: 50, 6: 75, 7: 100, 8: 150, 9: 200, 10: 300}
for _l in range(11, MAX_LV + 1):
    LEVEL_XP[_l] = LEVEL_XP[_l - 1] + 100
LEVEL_XP = {_l: 2 * _x for _l, _x in LEVEL_XP.items()}     # (owner 2026-12-14: twice the XP for every level)
CUM = [0] + [LEVEL_XP[l + 1] for l in range(1, MAX_LV)] + [0xFFFF]   # CUM[L]: the XP at level L to reach L + 1
XP_VALUE = {0x07: 1, 0x08: 1, 0x09: 2, 0x0A: 2, 0x10: 3, 0x0F: 5, 0x11: 7, 0x1B: 1, 0x1C: 1, 0x1D: 1,
            0x14: 1, 0x15: 1, 0x2A: 3, 0x06: 5, 0x27: 3, 0x3D: 50, 0x0E: 1, 0x0D: 2, 0x28: 2, 0x05: 8, 0x0B: 6, 0x0C: 12, 0x13: 3, 0x12: 8, 0x30: 11, 0x16: 10, 0x24: 6, 0x23: 15, 0x17: 14, 0x3C: 75, 0x42: 75, 0x43: 150, 0x44: 175, 0x45: 200, 0x18: 90, 0x34: 75, 0x33: 150, 0x47: 200, 0x48: 200, 0x3E: 255, 0x31: 25, 0x32: 25, 0x41: 8, 0x3A: 19, 0x3B: 35,
            0x04: 3, 0x03: 4, 0x02: 9, 0x01: 11, 0x1A: 5, 0x21: 1, 0x22: 1, 0x1E: 1}   # (Octoroks; Leevers; Zora; Keese, Gels; Stalfos; red Goriya)
DMG_TYPES = 0x60
# (owner 2026-12-14) enemy damage by area, in halves: the overworld x1, levels 1-9 x1.5, 2, 2.5, 3, 3, 3.5, 4, 4.5, 5
# (shrines x2.5 once there are shrines); before DEF, rounded half up, at most 255
AREA_MULT = (2, 3, 4, 5, 6, 6, 7, 8, 9, 10)
# (owner 2026-12-14) the multiplier goes by the triforce pieces Link has ($0671's bits), not the area: in a dungeon
# n pieces are what level n + 1 was (0: level 1's x1.5 ... 8: level 9's x5); the overworld x1, then level 4's x3 at
# 3 pieces, level 7's x4 at 6, level 9's x5 at 8
DUNGEON_MULT = tuple(AREA_MULT[n + 1] for n in range(9))
OVERWORLD_MULT = tuple(AREA_MULT[0 if n < 3 else 4 if n < 6 else 7 if n < 8 else 9] for n in range(9))


def mult_code(a) -> None:
    """MULT: A = the multiplier in halves (Y lost). Emitted in each bank that needs it."""
    a.label("mult").b(0xA0, 0x00).abs(0xAD, 0x0671)
    a.label("mt_l").b(0x0A).br(0x90, "mt_n").b(0xC8)
    a.label("mt_n").b(0xC9, 0x00).br(0xD0, "mt_l").b(0xA5, 0x10).br(0xF0, "mt_o")
    a.abs(0xB9, "mt_d").b(0x60)
    a.label("mt_o").abs(0xB9, "mt_w").b(0x60)
    a.label("mt_d").b(*DUNGEON_MULT)
    a.label("mt_w").b(*OVERWORLD_MULT)
# (0.136, owner 2026-12-17) every damage of 64 and more x 0.85, rounded: blue Lanmola 64 -> 54, Patra 65 -> 55,
# blue Gohma 75 -> 64, Ganon 98 -> 83 (their fireballs as they were)
DMG_HP = {0x07: 2, 0x08: 2, 0x09: 2, 0x0A: 2, 0x53: 3, 0x10: 5, 0x0F: 10, 0x11: 6, 0x55: 10, 0x1B: 2, 0x1C: 2, 0x1D: 2,
          0x14: 2, 0x15: 2, 0x2A: 6, 0x06: 7, 0x5C: 10, 0x27: 6, 0x3D: 15, 0x0E: 3, 0x0D: 6, 0x28: 6, 0x05: 11, 0x0B: 13, 0x0C: 26, 0x13: 6, 0x12: 15, 0x30: 23, 0x16: 23, 0x24: 20, 0x58: 35, 0x23: 30, 0x59: 45, 0x17: 21, 0x3C: 15, 0x42: 15, 0x43: 15, 0x44: 15, 0x45: 15, 0x46: 45, 0x38: 50, 0x39: 50, 0x18: 50, 0x34: 50, 0x33: 64, 0x25: 50, 0x26: 50, 0x47: 55, 0x48: 55, 0x3E: 83, 0x31: 15, 0x32: 15, 0x41: 10, 0x3A: 43, 0x3B: 54,
          0x04: 7, 0x03: 8, 0x02: 16, 0x01: 23, 0x1A: 3, 0x20: 3, 0x21: 28, 0x22: 28, 0x1E: 7, 0x49: 25, 0x4A: 25, 0x3F: 10, 0x40: 10}   # (owner 2026-12-14) damage to Link in HP by type (Octorok body 2,
                                                        #  the rock 3; red Leever 5, blue 10; Zora 6, its fireball ($55, shared by others) 10; Keese and Gels 2;
                                                        #  Stalfos 6; red Goriya 7, the boomerang ($5C, every Goriya's) 10;
                                                        #  Wallmaster 6; Aquamentus 15, its fireballs AQUA_FIRE;
                                                        #  red Tektite 3, blue 6; Rope 6; blue Goriya 11, its
                                                        #  boomerang BLUE_BOOM - owner 2026-12-14: the red's x 1.5;
                                                        #  red Darknut 13: the red Goriya's boomerang x 1.25; blue 26;
                                                        #  Zol 6 - the Stalfos'; Vire 15 - its x 2.5;
                                                        #  Gibdo 23 - the blue Darknut's x 0.9; Pols Voice the same;
                                                        #  red Wizzrobe 20, its spell ($58) 45; blue 30, its spell
                                                        #  ($59) 35 (owner 2026-12-15; were 65, 40, 50); Like Like 21; Manhandla 15, its
                                                        #  fireballs MANH_FIRE; the two-headed Gleeok 15 (a head on
                                                        #  its neck), its fireballs GLEE_FIRE; a flying head ($46, every
                                                        #  Gleeok's) 45; Digdogger ($38/$39) and the little
                                                        #  ones ($18) 50; red Gohma 50, its fireballs MANH_FIRE;
                                                        #  blue Gohma 64, its fireballs BLUE_GOHMA_FIRE; Patra 55,
                                                        #  her small eyes 50; Ganon GANON_BODY, his fireballs GANON_FIRE;
                                                        #  Dodongo 15, a Gleeok head on its neck's; Moldorm 10,
                                                        #  red Lanmola 43, blue 54; red Moblin 7, blue 8, their arrows
                                                        #  ($5B) MOBLIN_ARROW; red Lynel 16, blue 23, their swords ($57)
                                                        #  LYNEL_SWORD; Peahat 3, a boulder ($20) 3; Ghini 28; Armos 7; a blade trap
                                                        #  ($49) 25 (owner 2026-12-17; was 31, the Gibdo's x 1.35); the old men's flames ($40; $3F too) 10, the
                                                        #  Zora's fireball's - their fireballs ($55) the same)
BLUE_BOOM = 15                          # (owner 2026-12-14) a boomerang while a blue Goriya is in the room (red's 10 x 1.5)
MANH_FIRE = 25                          # (owner 2026-12-14) a $55/$56 fireball while a Manhandla is in the room (Aquamentus' x 1.25)
QOWN_ = 0x0677                          # (z1rpg.quest's QOWN)
ARROW_BASE, SILVER_BASE = 16, 40         # (owner 2026-12-14) the wood sword's and the magical sword's bases
ARROW_DMG = 0x600A                      # (save RAM: file 2's name, free) the wood arrow's damage, then the silver's
MOBLIN_ARROW = (12, 10)                 # (owner 2026-12-14) red Moblin's (red Darknut x 0.9), blue's (blue Goriya x 0.9)
LYNEL_SWORD = (29, 50)                  # (owner 2026-12-14) red Lynel's (blue Darknut x 1.1), blue's (the red's x 1.75)
STALFOS_SWORD = 0                       # (owner 2026-12-19; 2Q dungeons - the build sets it) a Stalfos' sword: the red
                                        #  Lynel's x 0.8 (0: none - the first quest's Stalfos don't throw)
# (0.163, owner 2026-12-18) INT: every MP cost 1 less for each 10 INT (at least 1; a free one stays free), and 1 MP
# more back a room for each 10 INT. RAM (the stack page's unused bottom): the costs DRAW works out each call for the
# other banks' payers, and scratch
CRITF = 0x0168                          # z1rpg.enemies' DH: this hit a critical one (the blood sword's heal and MP)
CCOSTS = 0x0169                         # the candles' MP by level (0, blue, red) for z1rpg.abilities' CCOST
BCOST = 0x016C                          # the magical boomerang's throw for its MBT
MPS, MPT = 0x016D, 0x016E               # INT10's X, MPD's scratch
# (owner 2026-12-18; RAM, the stack page's unused bottom) a mugger (z1rpg.statmen, z1rpg.secondq): his room while
# his offer stands (MUGR; $FF none - every stat old man's CHOICE sets it), his number (MUGA: BOOST's row of amounts)
MUGR, MUGA = 0x016F, 0x0170
GFLAG = 0x0165                          # (0.162; RAM, the stack page's unused bottom) DMG: Ganon's hit (no multiplier, 20%)
GANON_XP_MULT = 10                      # (0.162, owner 2026-12-18) Ganon's XP: his base x 5, whatever the triforce pieces
GANON_BODY = 83                         # (owner 2026-12-14) the red Wizzrobe's spell as it was then (65) x 1.5 (98)
GANON_FIRE = 25                         # (owner 2026-12-14) a quarter of his body's (24.5, rounded)
BLUE_GOHMA_FIRE = 38                    # (owner 2026-12-14) a blue Gohma's fireball (the red's - MANH_FIRE - x 1.5)
GLEE_FIRE = 30                          # (owner 2026-12-14) a $55/$56 fireball while a Gleeok is in the room (Aquamentus' x 1.5)
AQUA_FIRE = 20                          # (a $55 fireball while an Aquamentus is in the room; else the Zora's 10); else the game's as HP                  # (owner 2026-12-14) a kill's XP by type; else the formula
HP_TABLE = 0xFB4E                       # (fixed bank) object health, a nibble each
DMG_TABLE = 0x7A4A                      # (WRAM) object damage to Link
ROW_PPU = (0x2056, 0x2076, 0x2096, 0x20B6, 0x20D6)
BUF = 0x0302
BUF_AT = 0x12                           # our rows after the counts' records
PAL_WHITE, PAL_RED = 0x30, 0x16         # (0.284, owner 2027-01-01) the HUD numbers' colours (palette 1 colour 1)
HUD_PAL1_OLD, HUD_PAL1 = bytes.fromhex("0f162736"), bytes.fromhex("0f302730")   # the status bar's palette 1: white, orange (the rupee and key icons), white (the labels; the rupee's highlight, was pale pink)

ICON_TILE = 0x31
ICONS = ["HP", "MP", "LV", "XP", "ST", "IN", "DF", "NX"]
SLASH = ICON_TILE + len(ICONS)          # $39
COMMON_BG = 34703                       # (file) the common background patterns, tile 0
FONT = {"H": ["X.X", "X.X", "XXX", "X.X", "X.X"], "P": ["XX.", "X.X", "XX.", "X..", "X.."],
        "M": ["X.X", "XXX", "XXX", "X.X", "X.X"], "L": ["X..", "X..", "X..", "X..", "XXX"],
        "V": ["X.X", "X.X", "X.X", "X.X", ".X."], "X": ["X.X", "X.X", ".X.", "X.X", "X.X"],
        "S": [".XX", "X..", ".X.", "..X", "XX."], "T": ["XXX", ".X.", ".X.", ".X.", ".X."],
        "I": ["XXX", ".X.", ".X.", ".X.", "XXX"], "N": ["XX.", "X.X", "X.X", "X.X", "X.X"],
        "D": ["XX.", "X.X", "X.X", "X.X", "XX."], "F": ["XXX", "X..", "XX.", "X..", "X.."]}


def _tile(rows8):
    """8 rows of 8 chars ('3' color 3, else 0) -> 16 bytes of NES pattern."""
    p0 = bytes(sum(1 << (7 - c) for c in range(8) if r[c] in "13") for r in rows8)
    p1 = bytes(sum(1 << (7 - c) for c in range(8) if r[c] in "23") for r in rows8)
    return p0 + p1


def icon_tiles():
    out = []
    for name in ICONS:
        a, b = FONT[name[0]], FONT[name[1]]
        rows = ["........"] + [(a[i] + "." + b[i] + ".").replace("X", "3") for i in range(5)] + ["........"] * 2
        out.append(_tile(rows))
    slash = [".......3", "......3.", ".....3..", "....3...", "...3....", "..3.....", ".3......", "........"]
    out.append(_tile(slash))
    return out


def _progressive(a: Asm) -> None:
    """(owner 2026-12-14) Progressive rings and boomerangs: the first taken is the blue ring / the boomerang, the
    second the red / the magical, whichever was placed. PG (z1rpg.stick's TAKE, the item's code): a ring or a
    boomerang -> the one Link gets. PV (z1rpg.quest's FD, an item's picture): the same, and a sword (1-3) -> the next
    weapon tier's: the blue stick (a picture code past NEW_ITEMS), then the wood (1), white (2), magical sword (3)."""
    from .gate import ARG
    from .stick import TIER as _T
    from . import relics as _rl
    a.label("PG").b(0xBA).abs(0xBD, ARG)
    if _rl.ON:
        a.abs(0x20, "rl_tk")                    # (the test branch: a relic's take - the Key Duplicator's key)
    a.abs(0x20, "pgm").abs(0x20, "pgs").abs(0x4C, "pv_x")
    _rl.take8(a)
    a.label("PV").b(0xBA).abs(0xBD, ARG).b(0xC9, 0x04).br(0xB0, "pv_n").b(0xC9, 0x01).br(0x90, "pv_n")
    a.abs(0xAC, DTIER).abs(0xB9, "pv_sw").abs(0x4C, "pv_x")      # (0.134: the tier shown - kept while held up)
    # (0.202) the Ice Rod ($10): its own blue picture's code (quest's FD: $24 + NEW_ITEMS + 1, after the blue stick's)
    from .quest import NEW_ITEMS as _NI
    a.label("pv_n").b(0xC9, 0x10).br(0xD0, "pv_m").b(0xA9, 0x25 + len(_NI)).br(0xD0, "pv_x")
    a.label("pv_m").abs(0x20, "pgm")
    a.label("pv_x").b(0xBA).abs(0x9D, ARG).b(0x60)
    a.label("pv_sw").b(0x24 + len(_NI), 0x01, 0x02, 0x03, 0x03, 0x03)      # (the blue stick: FD's picture past NEW_ITEMS)
    a.label("pgm").b(0xC9, 0x12).br(0xF0, "pg_r").b(0xC9, 0x13).br(0xD0, "pg_b")
    a.label("pg_r").abs(0xAD, 0x0662).b(0xC9, 0x01, 0xA9, 0x12, 0x69, 0x00, 0x60)
    a.label("pg_b").b(0xC9, 0x1D).br(0xF0, "pg_m").b(0xC9, 0x1E).br(0xD0, "pg_x")
    a.label("pg_m").abs(0xAD, 0x0674).b(0xC9, 0x01, 0xA9, 0x1D, 0x69, 0x00)
    a.label("pg_x").b(0x60)
    # LEECH (owner 2026-12-15; z1rpg.enemies' DH, a blood sword's armed hit): HP + the argument (the hit, in full) /
    # LEECH_DIV, rounded down (at most max HP)
    # (0.163, owner 2026-12-18) only a critical hit's (z1rpg.enemies), and only with LEECH_MP (less by INT) to pay
    a.label("LEECH").b(0xA9, LEECH_MP).abs(0x20, "mpd").abs(0x8D, MPT).abs(0xAD, MP).abs(0xCD, MPT).br(0xB0, "le_p").b(0x60)
    a.label("le_p").abs(0xED, MPT).abs(0x8D, MP)
    a.b(0xBA).abs(0xBD, ARG).b(0xA0, 0xFF, 0x38)
    a.label("le_l").b(0xC8, 0xE9, LEECH_DIV).br(0xB0, "le_l").b(0x98).br(0xF0, "le_r").abs(0x20, "hpadd").abs(0x4C, "sync")
    a.label("le_r").b(0x60)
    # PGS (owner 2026-12-15; A the item taken, kept): the power bracelet ($14) STR + 5, the book ($11) INT + 10 and
    # max MP and MP + 15 - each the first time (not owned yet: $0665, $0661); at most 255 (MP at most max MP)
    def add(addr, n, label):
        a.abs(0xAD, addr).b(0x18, 0x69, n).br(0x90, label).b(0xA9, 0xFF)
        a.label(label).abs(0x8D, addr)
    a.label("pgs").b(0xC9, 0x14).br(0xD0, "ps_b").abs(0xAC, 0x0665).br(0xD0, "ps_r").b(0x48)
    add(STR, BRACELET_STR, "ps_s")
    a.b(0x68, 0x60)
    a.label("ps_b").b(0xC9, 0x11).br(0xD0, "ps_r").abs(0xAC, 0x0661).br(0xD0, "ps_r").b(0x48)
    add(INT, BOOK_INT, "ps_i")
    add(MMP, BOOK_MP, "ps_m")
    a.abs(0xAD, MP).b(0x18, 0x69, BOOK_MP).br(0xB0, "ps_c").abs(0xCD, MMP).br(0x90, "ps_w")
    a.label("ps_c").abs(0xAD, MMP)
    a.label("ps_w").abs(0x8D, MP).b(0x68)
    a.label("ps_r").b(0x60)


def _routines(a: Asm, g: Gate):
    _progressive(a)
    from .drops import MINI_MP, SMALL_HEART_HP, FAIRY_HP, FAIRY_MP
    # ---- SYNC: the hearts mirror from HP / max HP
    # (owner 2026-12-21) after the mirror, LOWHP: 1 when HP x 10 <= max HP (max HP less HP ten times, never below
    # zero), else 0 (0.284, owner 2027-01-01: 10%, was 20 - 5%; the HUD's numbers red then too)
    a.label("sync").abs(0x20, "sy_0").abs(0xAD, MHL).abs(0x8D, NUML).abs(0xAD, MHH).abs(0x8D, NUMH).b(0xA2, 10)
    a.label("sy_lw").abs(0xAD, NUML).b(0x38).abs(0xED, HPL).abs(0x8D, NUML).abs(0xAD, NUMH).abs(0xED, HPH)
    a.abs(0x8D, NUMH).br(0x90, "sy_hi").b(0xCA).br(0xD0, "sy_lw").b(0xA9, 0x01).abs(0x8D, LOWHP).b(0x60)
    a.label("sy_hi").b(0xA9, 0x00).abs(0x8D, LOWHP).b(0x60)
    a.label("sy_0").abs(0xAD, MHH).br(0xF0, "sy_s")
    # max HP over 255: sixteen containers, HP scaled to 256ths of max HP (full only when HP = max HP)
    a.b(0xA9, 0xF0).abs(0x8D, TMP2).abs(0xAD, HPL).abs(0x0D, HPH).br(0xD0, "sy_nz").abs(0x4C, "sy_z")
    a.label("sy_nz")
    a.abs(0xAD, HPL).abs(0xCD, MHL).br(0xD0, "sy_dv").abs(0xAD, HPH).abs(0xCD, MHH).br(0xD0, "sy_dv")
    a.b(0xA9, 0xFF).abs(0x4C, "sy_h")
    a.label("sy_dv").abs(0xAD, HPL).abs(0x8D, NUML).abs(0xAD, HPH).abs(0x8D, NUMH).b(0xA9, 0x00).abs(0x8D, TMP)
    a.b(0xA2, 0x08)
    a.label("sy_dl").abs(0x0E, NUML).abs(0x2E, NUMH).abs(0x0E, TMP).abs(0xAD, NUML).b(0x38).abs(0xED, MHL).b(0xA8)
    a.abs(0xAD, NUMH).abs(0xED, MHH).br(0x90, "sy_dn").abs(0x8D, NUMH).abs(0x8C, NUML).abs(0xEE, TMP)
    a.label("sy_dn").b(0xCA).br(0xD0, "sy_dl")
    a.abs(0xAD, TMP).br(0xF0, "sy_h").b(0x38, 0xE9, 0x01).abs(0x4C, "sy_h")
    # max HP up to 255: exact (a container a 16 HP)
    a.label("sy_s").abs(0xAD, MHL).b(0x38, 0xE9, 0x01)
    a.b(0x29, 0xF0).abs(0x8D, TMP2)                                          # containers - 1, high nibble
    a.abs(0xAD, HPL).br(0xF0, "sy_z").b(0x38, 0xE9, 0x01)
    a.label("sy_h").abs(0x8D, TMP).b(0x0A, 0x0A, 0x0A, 0x0A, 0x09, 0x0F).abs(0x8D, 0x0670)
    a.abs(0xAD, TMP).b(0x4A, 0x4A, 0x4A, 0x4A).abs(0x0D, TMP2).abs(0x8D, 0x066F)
    # (owner 2026-12-14) the sword beam: from the white sword on (tier 3+), and only at full HP - else the mirror's
    # last heart below half (the game's beam wants it at half or more)
    from .stick import TIER as _T
    a.abs(0xAD, _T).b(0xC9, 0x03).br(0x90, "sy_nb")
    a.abs(0xAD, HPL).abs(0xCD, MHL).br(0xD0, "sy_nb").abs(0xAD, HPH).abs(0xCD, MHH).br(0xD0, "sy_nb")
    a.b(0xA9, 0xFF).abs(0x8D, 0x0670).b(0x60)          # (full HP: the last heart full, whatever max HP's sixteenths)
    a.label("sy_nb").abs(0xAD, 0x0670).br(0x10, "sy_r").b(0xA9, 0x7F).abs(0x8D, 0x0670)
    a.label("sy_r").b(0x60)
    a.label("sy_z").abs(0xAD, TMP2).abs(0x8D, 0x066F).b(0xA9, 0x00).abs(0x8D, 0x0670).b(0x60)
    # ---- STK: Z clear while a stick is held (the weapon tier 0 or 1)
    from .stick import TIER as _TIER
    a.label("stk").abs(0xAD, _TIER).b(0xC9, 0x02).br(0x90, "sk_y").b(0xA9, 0x00, 0x60)
    a.label("sk_y").b(0xA9, 0x01, 0x60)
    # ---- DEFT: A = DEF + the ring's (owner 2026-12-14: blue 5, red 10 - the ring's level x 5)
    # (owner 2026-12-14: z1rpg.abilities' necklace) doubled for the room while NECK is set (at most 255)
    from .abilities import NECK as _NECK
    # (owner 2026-12-16) the rings multiply DEF: blue x 2, red x 2.5 (rounded down), the upgraded red x 3;
    # then the magic shield ($0676) +5; at most 255
    a.label("deft").abs(0xAD, DEF).abs(0xAC, 0x0662).br(0xF0, "df_sh").b(0xC0, 0x02).br(0xD0, "df_b")
    from . import upgrade
    upgrade.ring_def(a)                         # (owner 2026-12-16: the upgrade woman's red ring: x 3)
    a.label("rd_n").b(0x4A, 0x18).abs(0x6D, DEF).br(0xB0, "df_c")      # red: DEF / 2 + DEF ...
    a.label("df_b").b(0x18).abs(0x6D, DEF).br(0xB0, "df_c")            # ... + DEF (blue: DEF + DEF)
    a.label("df_sh").b(0x18)
    a.abs(0xAC, 0x0676).br(0xF0, "df_n").b(0x69, SHIELD_DEF).br(0xB0, "df_c")
    a.label("df_n").abs(0xAC, _NECK).br(0xF0, "df_r")
    a.b(0x0A).br(0x90, "df_r")
    a.label("df_c").b(0xA9, 0xFF)
    a.label("df_r").b(0x60)
    # ---- add16: HP += A (cap max HP); HPMAX: HP = max HP
    a.label("hpadd").b(0x18).abs(0x6D, HPL).abs(0x8D, HPL).b(0x90, 0x03).abs(0xEE, HPH)
    a.label("hpcap").abs(0xAD, MHL).abs(0xCD, HPL).abs(0xAD, MHH).abs(0xED, HPH).br(0xB0, "hc_r")
    a.label("hpmax").abs(0xAD, MHL).abs(0x8D, HPL).abs(0xAD, MHH).abs(0x8D, HPH)
    a.label("hc_r").b(0x60)
    # ---- DMG
    a.label("DMG").b(0xBA).abs(0xBD, ARG).b(0xAA)
    a.b(0xA9, 0x00).abs(0x8D, GFLAG)                    # (0.162: Ganon's hit - his body or his fireball - not yet)
    # (0.140, owner 2026-12-17) Link's own flames (slots $10/$11): a candle's CANDLE_SELF, the book's (z1rpg.abilities'
    # FLAMEBK) nothing
    from .abilities import FLAMEBK, CANDLE_SELF
    a.b(0xE0, 0x10).br(0x90, "dm_nf").b(0xE0, 0x12).br(0xB0, "dm_nf")
    a.abs(0xBD, FLAMEBK - 0x10).br(0xF0, "dm_cf").b(0xA9, 0x00).br(0xF0, "dm_fs")
    a.label("dm_cf").b(0xA9, CANDLE_SELF)
    a.label("dm_fs").abs(0x8D, TMP).abs(0x4C, "dm_d0")
    a.label("dm_nf").abs(0xBC, 0x034F)
    # (owner 2026-12-14) a Gleeok's neck or head on its neck (slots 2-6, type 0) touching Link: the two-headed Gleeok's
    a.br(0xD0, "dm_t").abs(0xAD, 0x0350).b(0xC9, 0x42).br(0x90, "dm_t").b(0xC9, 0x46).br(0xB0, "dm_t").b(0xA8)
    a.label("dm_t").b(0xC0, DMG_TYPES).br(0x90, "dm_t2").abs(0x4C, "dm_g")
    a.label("dm_t2").b(0xC0, 0x3E).br(0xD0, "dm_t3").abs(0xEE, GFLAG)
    a.label("dm_t3")
    # (owner 2026-12-14) a fireball ($55) while an Aquamentus ($3D) is in the room: its fireball's damage
    # (owner 2026-12-14) a boomerang ($5C, every Goriya's) while a blue Goriya ($05) is in the room: BLUE_BOOM
    a.b(0xC0, 0x5C).br(0xD0, "dm_55").b(0xA2, 0x0B)
    a.label("dm_bg").abs(0xBD, 0x034F).b(0xC9, 0x05).br(0xF0, "dm_bb").b(0xCA).br(0xD0, "dm_bg").br(0xF0, "dm_v")
    a.label("dm_bb").b(0xA9, BLUE_BOOM).abs(0x8D, TMP).abs(0x4C, "dm_d0")
    a.label("dm_55").b(0xC0, 0x55).br(0xF0, "dm_5f").b(0xC0, 0x56).br(0xD0, "dm_v")     # (Manhandla's are $56)
    a.label("dm_5f").b(0xA2, 0x0B)
    # (owner 2026-12-14) a fireball ($55 or $56) while a Manhandla ($3C) is in the room: MANH_FIRE
    # (owner 2026-12-14) a fireball while a Gleeok ($42-$45) is in the room: GLEE_FIRE
    a.label("dm_aq").abs(0xBD, 0x034F).b(0xC9, 0x3D).br(0xF0, "dm_af").b(0xC9, 0x3C).br(0xF0, "dm_mf")
    a.b(0xC9, 0x42).br(0x90, "dm_gn2").b(0xC9, 0x46).br(0x90, "dm_gf")
    a.label("dm_gn2")
    # (owner 2026-12-14) a fireball while a red Gohma ($34) is in the room: MANH_FIRE; a blue one ($33): BLUE_GOHMA_FIRE
    a.b(0xC9, 0x34).br(0xF0, "dm_mf").b(0xC9, 0x33).br(0xF0, "dm_bg2")
    # (owner 2026-12-14) a fireball while Ganon ($3E) is in the room: GANON_FIRE
    a.b(0xC9, 0x3E).br(0xF0, "dm_gn")
    a.b(0xCA).br(0xD0, "dm_aq").br(0xF0, "dm_v")
    a.label("dm_gn").abs(0xEE, GFLAG).b(0xA9, GANON_FIRE).abs(0x8D, TMP).abs(0x4C, "dm_d0")
    a.label("dm_bg2").b(0xA9, BLUE_GOHMA_FIRE).abs(0x8D, TMP).abs(0x4C, "dm_d0")
    a.label("dm_gf").b(0xA9, GLEE_FIRE).abs(0x8D, TMP).abs(0x4C, "dm_d0")
    a.label("dm_mf").b(0xA9, MANH_FIRE).abs(0x8D, TMP).abs(0x4C, "dm_d0")
    a.label("dm_af")
    from . import newenemies as NE
    if NE.on():                         # (the test branch: the Pink Devil's fireball)
        a.abs(0xAD, NE.PDF).br(0xF0, "dm_af0").b(0xA9, NE.CUR["p_fire"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_af0")
    a.b(0xA9, AQUA_FIRE).abs(0x8D, TMP).abs(0x4C, "dm_d0")
    a.label("dm_v")
    from . import newenemies as NE
    if NE.on():                         # (the test branch: a dark Octorok's touch - z1rpg.newenemies)
        NE.dark_check(a, "dm_ne", "dm_v2")
        a.label("dm_ne").b(0xA9, NE.CUR["touch"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_v2")
        NE.knut_check(a, "dm_ke", "dm_v3")
        a.label("dm_ke").b(0xA9, NE.CUR["k_touch"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_v3")
        NE.pd_check(a, "dm_pe", "dm_v4")
        a.label("dm_pe").b(0xA9, NE.CUR["p_touch"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_v4")
        NE.d1_check(a, "dm_de", "dm_v5")
        a.label("dm_de").b(0xA9, NE.CUR["d_touch"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_v5").b(0xC0, NE.KEESE).br(0xD0, "dm_v6").abs(0xAD, NE.D1F).b(0xC9, 0x02).br(0xD0, "dm_v6")
        a.b(0xA9, NE.CUR["d_bite"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_v6").b(0xC0, NE.FAIRY).br(0xD0, "dm_v7").abs(0xAD, NE.D1F).br(0xF0, "dm_v7")
        a.b(0xA9, NE.CUR["d_bat"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_v7")
        NE.pat_check(a, NE.PATRA, "dm_pq1", "dm_v8")
        a.label("dm_pq1").b(0xA9, NE.CUR["t_touch"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_v8")
        NE.pat_check(a, NE.EYES, "dm_pq2", "dm_v9")
        a.label("dm_pq2").b(0xA9, NE.CUR["t_etouch"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_v9").b(0xC0, NE.BEAM).br(0xD0, "dm_va").abs(0xAD, NE.PATF).br(0xF0, "dm_va")
        a.b(0xA9, NE.CUR["t_beam"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_va")
        a.b(0xC0, NE.MANH).br(0xD0, "dm_vb").abs(0xAD, NE.MANF).br(0xF0, "dm_vb")
        a.b(0xA9, NE.CUR["m_touch"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_vb").b(0xC0, NE.BOMB).br(0xD0, "dm_vc").abs(0xAD, NE.MANF).br(0xF0, "dm_vd")
        a.b(0xA9, NE.CUR["m_bomb"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_vd").abs(0xAD, NE.GLF).br(0xF0, "dm_vd2")
        a.b(0xA9, NE.CUR["g_blast"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_vd2").abs(0xAD, NE.WIZF).br(0xF0, "dm_vc")
        a.b(0xA9, NE.CUR["w_bomb"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_vc").b(0xC0, NE.WIZ).br(0xD0, "dm_ve").abs(0xAD, NE.WIZF).br(0xF0, "dm_ve")
        a.b(0xA9, NE.CUR["w_touch"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_ve")
        for t in NE.GLEEOKS:
            a.b(0xC0, t).br(0xF0, "dm_gl")
        a.br(0xD0, "dm_vf")
        a.label("dm_gl").abs(0xAD, NE.GLF).br(0xF0, "dm_vf")
        a.b(0xA9, NE.CUR["g_touch"]).abs(0x8D, TMP).abs(0x4C, "dm_d0")
        a.label("dm_vf")
    a.b(0xC0, 0x5B).br(0xF0, "dm_5b").b(0xC0, 0x57).br(0xF0, "dm_57")
    a.abs(0xB9, "dmgv").br(0xF0, "dm_g").abs(0x8D, TMP).abs(0x4C, "dm_d0")       # a set damage
    # (owner 2026-12-14) a Moblin's arrow ($5B): MOBLIN_ARROW[0] with a red Moblin ($04) in the room, else [1];
    # a Lynel's sword ($57): LYNEL_SWORD[1] with a blue Lynel ($01) in the room, else [0]
    a.label("dm_5b").b(0xA2, 0x0B)
    a.label("dm_ma").abs(0xBD, 0x034F).b(0xC9, 0x04).br(0xF0, "dm_mr").b(0xCA).br(0xD0, "dm_ma")
    a.b(0xA9, MOBLIN_ARROW[1]).br(0xD0, "dm_ps")
    a.label("dm_mr").b(0xA9, MOBLIN_ARROW[0]).br(0xD0, "dm_ps")
    a.label("dm_57")
    if NE.on():                         # (the test branch: a sword while a Darkernut is in the room - its own)
        a.abs(0xAD, NE.KNUTF).br(0xF0, "dm_57n").b(0xA2, 0x0B)
        a.label("dm_kl").abs(0xBD, 0x034F).b(0xC9, NE.KNUT).br(0xF0, "dm_ks").b(0xCA).br(0xD0, "dm_kl").br(0xF0, "dm_57n")
        a.label("dm_ks").b(0xA9, NE.CUR["k_sword"]).abs(0x4C, "dm_ps")
        a.label("dm_57n")
    a.b(0xA2, 0x0B)
    a.label("dm_ly").abs(0xBD, 0x034F).b(0xC9, 0x01).br(0xF0, "dm_lb").b(0xCA).br(0xD0, "dm_ly")
    if STALFOS_SWORD:                   # (owner 2026-12-19) a Stalfos ($2A) in the room: his sword
        a.b(0xA2, 0x0B)
        a.label("dm_sf").abs(0xBD, 0x034F).b(0xC9, 0x2A).br(0xF0, "dm_ss").b(0xCA).br(0xD0, "dm_sf")
    a.b(0xA9, LYNEL_SWORD[0]).br(0xD0, "dm_ps")
    if STALFOS_SWORD:
        a.label("dm_ss").b(0xA9, STALFOS_SWORD).br(0xD0, "dm_ps")
    a.label("dm_lb").b(0xA9, LYNEL_SWORD[1])
    a.label("dm_ps").abs(0x8D, TMP).abs(0x4C, "dm_d0")
    a.label("dm_g").b(0xA5, 0x0E, 0x4A, 0x4A, 0x4A, 0x4A).abs(0x8D, TMP)
    a.b(0xA5, 0x0D, 0x0A, 0x0A, 0x0A, 0x0A, 0x18).abs(0x6D, TMP).abs(0x8D, TMP)
    a.label("dm_d0")
    # the area's multiplier (owner 2026-12-14): the multiplier (MULT) halves; NUM := TMP * it / 2, rounded - 16 bits
    # (owner 2026-12-14: no cap at 255; DEF and HP taken off in 16 bits)
    a.abs(0xAD, TMP).abs(0x8D, NUML).b(0xA9, 0x00).abs(0x8D, NUMH)
    a.abs(0x20, "gmul").abs(0x8D, TMP2)
    a.b(0xA9, 0x00).abs(0x8D, NUML).abs(0x8D, NUMH).b(0xA2, 0x08)
    a.label("dm_ml").abs(0x0E, NUML).abs(0x2E, NUMH).abs(0x0E, TMP2).br(0x90, "dm_mn")
    a.abs(0xAD, NUML).b(0x18).abs(0x6D, TMP).abs(0x8D, NUML).br(0x90, "dm_mn").abs(0xEE, NUMH)
    a.label("dm_mn").b(0xCA).br(0xD0, "dm_ml")
    a.abs(0xAD, NUML).b(0x18, 0x69, 0x01).abs(0x8D, NUML).br(0x90, "dm_m1").abs(0xEE, NUMH)
    a.label("dm_m1").abs(0x4E, NUMH).abs(0x6E, NUML)
    a.label("dm_m")
    # (owner 2026-12-16) a hit of 0 (Bubbles: the game's damage 0 - they only stop the sword) does nothing
    a.abs(0xAD, NUML).abs(0x0D, NUMH).br(0xD0, "dm_nz").b(0x60)
    a.label("dm_nz")
    # (owner 2026-12-15) the least a hit does: a tenth of it before DEF (rounded up, at least 1) - DG + 2/3 (the
    # HUD's digits: scratch here)
    a.abs(0xAD, NUML).abs(0x8D, DG).abs(0xAD, NUMH).abs(0x8D, DG + 1).b(0xA9, 0x00).abs(0x8D, DG + 2).abs(0x8D, DG + 3)
    a.label("dm_tl").abs(0xAD, DG).b(0x38, 0xE9, 0x0A, 0xAA).abs(0xAD, DG + 1).b(0xE9, 0x00).br(0x90, "dm_te")
    a.abs(0x8D, DG + 1).abs(0x8E, DG).abs(0xEE, DG + 2).br(0xD0, "dm_tl").abs(0xEE, DG + 3).abs(0x4C, "dm_tl")
    a.label("dm_te").abs(0xAD, DG).br(0xF0, "dm_tz")                        # (a remainder: rounded up)
    a.abs(0xEE, DG + 2).br(0xD0, "dm_tz").abs(0xEE, DG + 3)
    a.label("dm_tz").abs(0xAD, DG + 2).abs(0x0D, DG + 3).br(0xD0, "dm_tk").abs(0xEE, DG + 2)
    a.label("dm_tk").abs(0xAD, GFLAG).br(0xF0, "dm_tg").abs(0x0E, DG + 2).abs(0x2E, DG + 3)   # (0.162: Ganon at least 20%)
    a.label("dm_tg")
    a.abs(0x20, "deft").abs(0x8D, TMP2).abs(0xAD, NUML).b(0x38).abs(0xED, TMP2).abs(0x8D, NUML)
    a.abs(0xAD, NUMH).b(0xE9, 0x00).abs(0x8D, NUMH).br(0x90, "dm_1")
    a.abs(0xAD, NUML).abs(0xCD, DG + 2).abs(0xAD, NUMH).abs(0xED, DG + 3).br(0xB0, "dm_s")
    a.label("dm_1").abs(0xAD, DG + 2).abs(0x8D, NUML).abs(0xAD, DG + 3).abs(0x8D, NUMH)
    a.label("dm_s").b(0xA9, 0x00).abs(0x8D, 0x0627).b(0x85, 0x50, 0x85, 0x51)
    a.abs(0xAD, HPL).b(0x38).abs(0xED, NUML).abs(0x8D, HPL).abs(0xAD, HPH).abs(0xED, NUMH).abs(0x8D, HPH)
    a.br(0x90, "dm_d").abs(0x0D, HPL).br(0xF0, "dm_d").abs(0x4C, "sync")
    a.label("dm_d").b(0xA9, 0x00).abs(0x8D, HPL).abs(0x8D, HPH).abs(0x20, "sync")
    # (0.198, owner 2026-12-20) the HP row next of DRAW's (its signature spoiled, the rows' turn back to it): HP 0 shown
    # through the death (it kept the last HP - DRAW's few calls then went to the other rows)
    a.b(0xA9, 0x00).abs(0x8D, ROW).abs(0xAD, HSIG).b(0x49, 0xFF).abs(0x8D, HSIG)
    a.abs(0x20, 0xEBA3).abs(0x8D, 0x0670).b(0x85, 0xAC, 0xA9, 0x11, 0x85, 0x12, 0xA9, 0x04, 0x85, 0x98, 0x60)
    # ---- HSTEP: one HP of a refill; the result 0 once full
    # (owner 2026-12-14) a fairy fountain's refill ($63 $40) fills MP too
    # (0.158, owner 2026-12-18) every refill fills MP at once too - potions as the fairy fountain (was the fountain
    # only: $63 = $40); the triforce's refill with them
    # INT10 (0.163): A = INT / 10 (X, Y kept); MPD: A an MP cost -> less INT / 10, at least 1 (0 stays 0; X, Y kept)
    a.label("int10").abs(0x8E, MPS).b(0xA2, 0x00).abs(0xAD, INT)
    a.label("i10l").b(0xC9, 0x0A).br(0x90, "i10d").b(0xE9, 0x0A, 0xE8).br(0xD0, "i10l")
    a.label("i10d").b(0x8A).abs(0xAE, MPS).b(0x60)
    a.label("mpd").b(0xC9, 0x00).br(0xF0, "mpd_r").b(0x48).abs(0x20, "int10").abs(0x8D, MPS).b(0x68, 0x38).abs(0xED, MPS)
    a.br(0xF0, "mpd_1").br(0xB0, "mpd_r")
    a.label("mpd_1").b(0xA9, 0x01)
    a.label("mpd_r").b(0x60)
    # GMUL (0.162): DMG's multiplier - Ganon's hits x1 (GFLAG), else MULT's
    a.label("gmul").abs(0xAD, GFLAG).br(0xD0, "gm_g").abs(0x4C, "mult")
    a.label("gm_g").b(0xA9, 0x02, 0x60)
    a.label("HSTEP").abs(0xAD, MMP).abs(0x8D, MP)
    a.label("hs_h").b(0xA9, 0x01).abs(0x20, "hpadd").abs(0x20, "sync")
    a.abs(0xAD, HPL).abs(0xCD, MHL).br(0xD0, "hs_n").abs(0xAD, HPH).abs(0xCD, MHH).br(0xD0, "hs_n")
    a.b(0xA9, 0x00).br(0xF0, "hs_r")
    a.label("hs_n").b(0xA9, 0x01)
    a.label("hs_r").b(0xBA).abs(0x9D, ARG).b(0x60)
    # ---- HEART: (the argument + 1) hearts
    # (owner 2026-12-14) a small heart (the argument 0) HP + SMALL_HEART_HP; a fairy (2) HP + FAIRY_HP
    # (0.159, owner 2026-12-18) a fairy: HP + FAIRY_HP and MP + FAIRY_MP (at most max MP)
    a.label("HEART").b(0xBA).abs(0xBD, ARG).br(0xF0, "he_s")
    a.abs(0xAD, MP).b(0x18, 0x69, FAIRY_MP).br(0xB0, "he_m").abs(0xCD, MMP).br(0x90, "he_p")
    a.label("he_m").abs(0xAD, MMP)
    a.label("he_p").abs(0x8D, MP).b(0xA9, FAIRY_HP).br(0xD0, "he_a")
    a.label("he_s").b(0xA9, SMALL_HEART_HP)
    a.label("he_a").abs(0x20, "hpadd").abs(0x4C, "sync")
    # ---- CONT: a heart container: max HP + CONTAINER, HP too
    from . import bonus as _bn
    a.label("CONT")
    _bn.cont(a, MHL, MHH, HPL, HPH, TMP)
    a.b(0xA9, CONTAINER, 0x18).abs(0x6D, MHL).abs(0x8D, MHL).b(0x90, 0x03).abs(0xEE, MHH)
    a.abs(0x20, "mcap").b(0xA9, CONTAINER).abs(0x20, "hpadd").abs(0x4C, "sync")
    # MCAP: max HP at most MAX_HP
    a.label("mcap").abs(0xAD, MHL).b(0xC9, (MAX_HP + 1) & 0xFF).abs(0xAD, MHH).b(0xE9, (MAX_HP + 1) >> 8)
    a.br(0x90, "mc_r").b(0xA9, MAX_HP & 0xFF).abs(0x8D, MHL).b(0xA9, MAX_HP >> 8).abs(0x8D, MHH)
    a.label("mc_r").b(0x60)
    # ---- START (owner 2026-12-16): HP = half max HP (rounded down), at least START_HP, at most max HP
    a.label("START").abs(0xAD, MHH).b(0x4A).abs(0x8D, HPH).abs(0xAD, MHL).b(0x6A).abs(0x8D, HPL)
    a.abs(0xAD, HPH).br(0xD0, "st_c").abs(0xAD, HPL).b(0xC9, START_HP).br(0xB0, "st_c")
    a.b(0xA9, START_HP).abs(0x8D, HPL)
    a.label("st_c").abs(0x20, "hpcap").abs(0x4C, "sync")
    # ---- TAKE: the old man's heart container
    a.label("TAKE").abs(0xAD, MHH).br(0xD0, "tk_y").abs(0xAD, MHL).b(0xC9, 48 + 1).br(0x90, "tk_1")
    a.label("tk_y").abs(0xAD, MHL).b(0x38, 0xE9, 0x10).abs(0x8D, MHL).b(0xB0, 0x03).abs(0xCE, MHH)
    a.abs(0xAD, HPL).b(0x38, 0xE9, 0x10).abs(0x8D, TMP).abs(0xAD, HPH).b(0xE9, 0x00).br(0x90, "tk_1")
    a.abs(0x8D, HPH).abs(0x0D, TMP).br(0xF0, "tk_1").abs(0xAD, TMP).abs(0x8D, HPL).abs(0x20, "hpcap")
    a.abs(0x4C, "sync")
    a.label("tk_1").b(0xA9, 0x01).abs(0x8D, HPL).b(0xA9, 0x00).abs(0x8D, HPH).abs(0x4C, "sync")
    # ---- SYNC as a gate routine (the load)
    a.label("SYNC").abs(0x4C, "sync")
    # ---- KILL: the game's kill count, then XP and levels. The argument: the object's slot.
    a.label("KILL").b(0xBA).abs(0xBD, ARG).b(0xAA).abs(0xBD, 0x034F).b(0xC9, 0x11).br(0xF0, "kl_c").abs(0xEE, 0x034F)
    a.label("kl_c")
    from . import relics as _rlk
    if _rlk.kill_on():                  # (the test branch: the Ghost Farmer Charm, the Bomb Bag of Replenishment)
        _rlk.kill8(a)
    from . import newenemies as NE
    if NE.on():                         # (the test branch: a Bomber Wizzrobe leaves a red bomb as it dies)
        a.abs(0xBD, 0x034F).b(0xC9, NE.WIZ).br(0xD0, "kl_wn").abs(0xAD, NE.WIZF).br(0xF0, "kl_wn")
        a.b(0xA9, 0x00, 0x85, 0x0E, 0xA0, 0x0B)
        a.label("kl_wc").abs(0xB9, 0x034F).b(0xC9, NE.BOMB).br(0xD0, "kl_wd").b(0xE6, 0x0E)
        a.label("kl_wd").b(0x88).br(0xD0, "kl_wc").b(0xA5, 0x0E, 0xC9, NE.WIZ_BOMBS).br(0xB0, "kl_wn")
        a.abs(0x20, NE.FIND_SLOT).br(0xF0, "kl_wn").b(0xA9, NE.BOMB).abs(0x99, 0x034F).b(0xA9, 0x00)
        a.abs(0x99, 0x0405).abs(0x99, 0x00AC).abs(0x99, 0x0028).abs(0x99, 0x04B2)
        a.abs(0xB9, 0x04BF).b(0x09, 0x20).abs(0x99, 0x04BF)
        a.b(0xB5, 0x70, 0x18, 0x69, 0x04).abs(0x99, 0x0070).b(0xB5, 0x84).abs(0x99, 0x0084)
        a.label("kl_wn")
    a.abs(0xBD, 0x034F).b(0xC9, 0x4B).br(0x90, "kl_v").b(0x60)
    # (owner 2026-12-14) a little Digdogger ($18): XP only for the last one (no other $18 in the room)
    # (owner 2026-12-14) Patra's small eyes ($25, $26): no XP (Patra's own death gives it all)
    a.label("kl_v").b(0xC9, 0x25).br(0xF0, "kl_no").b(0xC9, 0x26).br(0xD0, "kl_v1")
    a.label("kl_no").b(0x60)
    # (0.152, owner 2026-12-17) Moldorm ($41) and the Lanmolas ($3A, $3B) the same: XP once the last part dies
    a.label("kl_v1").b(0xC9, 0x18).br(0xF0, "kl_lp").b(0xC9, 0x41).br(0xF0, "kl_lp").b(0xC9, 0x3A).br(0xF0, "kl_lp")
    a.b(0xC9, 0x3B).br(0xD0, "kl_v2")
    a.label("kl_lp").abs(0x8E, TMP2).abs(0x8D, TMP).b(0xA2, 0x0B)     # (TMP2: the slot; TMP: the type)
    a.label("kl_dl").abs(0xEC, TMP2).br(0xF0, "kl_dn").abs(0xBD, 0x034F).abs(0xCD, TMP).br(0xD0, "kl_dn").b(0x60)
    a.label("kl_dn").b(0xCA).br(0xD0, "kl_dl").abs(0xAE, TMP2).abs(0xAD, TMP)
    a.label("kl_v2").b(0xA8)
    if NE.on():                         # (the test branch: a dark Octorok's XP - z1rpg.newenemies)
        NE.dark_check(a, "kl_ne", "kl_v3")
        a.label("kl_ne").b(0xA9, NE.CUR["xp"]).abs(0x4C, "kl_a")
        a.label("kl_v3")
        NE.knut_check(a, "kl_ke", "kl_v4")
        a.label("kl_ke").b(0xA9, NE.CUR["k_xp"]).abs(0x4C, "kl_a")
        a.label("kl_v4")
        NE.pd_check(a, "kl_pe", "kl_v5")
        a.label("kl_pe").b(0xA9, NE.CUR["p_xp"]).abs(0x4C, "kl_a")
        a.label("kl_v5")
        a.b(0xC0, NE.DMINI).br(0xD0, "kl_v6").abs(0xAD, NE.D1F).br(0xF0, "kl_v6")
        a.b(0xA9, min(255, XP_VALUE.get(NE.DMINI, 0) + 10)).abs(0x4C, "kl_a")
        a.label("kl_v6").b(0xC0, NE.KEESE).br(0xD0, "kl_v7").abs(0xAD, NE.D1F).b(0xC9, 0x02).br(0xD0, "kl_v7")
        a.b(0xA9, 0x00).abs(0x4C, "kl_a")   # (owner 2026-12-24: the dark's Keese - no XP)
        a.label("kl_v7")
        NE.pat_check(a, NE.PATRA, "kl_te", "kl_v8")
        a.label("kl_te").b(0xA9, NE.CUR["t_xp"]).abs(0x4C, "kl_a")
        a.label("kl_v8")
        a.b(0xC0, NE.MANH).br(0xD0, "kl_v9").abs(0xAD, NE.MANF).br(0xF0, "kl_v9")
        a.b(0xA9, NE.CUR["m_xp"]).abs(0x4C, "kl_a")
        a.label("kl_v9")
        a.b(0xC0, NE.WIZ).br(0xD0, "kl_va").abs(0xAD, NE.WIZF).br(0xF0, "kl_va")
        a.b(0xA9, min(255, XP_VALUE.get(NE.WIZ, 0) + 5)).abs(0x4C, "kl_a")
        a.label("kl_va")
        a.abs(0xAD, NE.GLF).br(0xF0, "kl_vb")
        for t in NE.GLEEOKS:
            a.b(0xC0, t).br(0xD0, f"kl_g{t:02x}").b(0xA9, min(255, round(XP_VALUE.get(t, 0) * 1.25))).abs(0x4C, "kl_a")
            a.label(f"kl_g{t:02x}")
        a.label("kl_vb")
    a.abs(0xB9, "xpv").br(0xF0, "kl_f").abs(0x4C, "kl_a")              # a set value
    a.label("kl_f").b(0x98, 0x4A, 0xAA).abs(0xBD, HP_TABLE).abs(0x8D, TMP)                  # health: the type's nibble
    a.b(0x98, 0x29, 0x01).br(0xD0, "kl_lo").abs(0xAD, TMP).b(0x4A, 0x4A, 0x4A, 0x4A).abs(0x8D, TMP)
    a.label("kl_lo").abs(0xAD, TMP).b(0x29, 0x0F).abs(0x8D, TMP)
    a.abs(0xB9, DMG_TABLE).abs(0x8D, TMP2).b(0x29, 0x0F, 0x0A)                          # damage: whole * 2
    a.abs(0x8D, NUML).abs(0xAD, TMP2).b(0x0A, 0xA9, 0x00, 0x2A).b(0x18).abs(0x6D, NUML)  # + sixteenths / 8
    a.b(0x18).abs(0x6D, TMP)                                                             # (= HP / 8) + health
    a.br(0xD0, "kl_a").b(0xA9, 0x01)
    # (owner 2026-12-14) times the multiplier (by triforce pieces): NUM = value * the multiplier (MULT), rounded half up / 2
    a.label("kl_a").abs(0x8D, TMP).b(0xC0, 0x3E).br(0xD0, "kl_mu").b(0xA9, GANON_XP_MULT).br(0xD0, "kl_mg")   # (0.162)
    a.label("kl_mu").abs(0x20, "mult")
    a.label("kl_mg").abs(0x8D, TMP2)
    a.b(0xA9, 0x00).abs(0x8D, NUML).abs(0x8D, NUMH).b(0xA2, 0x08)
    a.label("kl_ml").abs(0x0E, NUML).abs(0x2E, NUMH).abs(0x0E, TMP2).br(0x90, "kl_mn")
    a.abs(0xAD, NUML).b(0x18).abs(0x6D, TMP).abs(0x8D, NUML).br(0x90, "kl_mn").abs(0xEE, NUMH)
    a.label("kl_mn").b(0xCA).br(0xD0, "kl_ml")
    a.abs(0xAD, NUML).b(0x18, 0x69, 0x01).abs(0x8D, NUML).br(0x90, "kl_m1").abs(0xEE, NUMH)
    a.label("kl_m1").abs(0x4E, NUMH).abs(0x6E, NUML)
    a.abs(0xAD, NUML).b(0x18).abs(0x6D, XPL).abs(0x8D, XPL).abs(0xAD, NUMH).abs(0x6D, XPH).abs(0x8D, XPH)
    a.br(0x90, "kl_up").abs(0x4C, "kl_cap")
    a.label("kl_ax").abs(0xAD, TMP)
    a.b(0x18).abs(0x6D, XPL).abs(0x8D, XPL).br(0x90, "kl_up").abs(0xEE, XPH).br(0xD0, "kl_up")
    a.label("kl_cap")
    a.b(0xA9, 0xFF).abs(0x8D, XPL).abs(0x8D, XPH)
    a.label("kl_up").abs(0xAD, LV).b(0xC9, MAX_LV).br(0xB0, "kl_r").b(0x0A, 0xA8)
    # (owner 2026-12-14) XP counts from 0 again at each level: the level's need taken off
    a.abs(0xAD, XPL).b(0x38).abs(0xF9, "cum").abs(0x8D, TMP).abs(0xAD, XPH).abs(0xF9, "cum1").br(0x90, "kl_r")
    a.abs(0x8D, XPH).abs(0xAD, TMP).abs(0x8D, XPL)
    a.abs(0xEE, LV).abs(0x20, "gain").abs(0x4C, "kl_up")
    a.label("kl_r").abs(0x4C, "sync")
    # GAIN: the new level's gains (the seed's table: HP, STR, MP, INT, DEF for levels 2-30)
    from .luck import LUCK
    a.label("gain").abs(0xAD, LV).b(0x38, 0xE9, 0x02).abs(0x8D, TMP).b(0xA8)
    a.abs(0xB9, "lgains").b(0x18).abs(0x6D, LUCK).br(0x90, "gn_l").b(0xA9, 0xFF)     # (owner 2026-12-16: luck 0-1)
    a.label("gn_l").abs(0x8D, LUCK).abs(0xAD, TMP).b(0x0A, 0x0A, 0x18).abs(0x6D, TMP).b(0xA8)
    a.label("gainy")                                                            # (Y: the row's first byte)
    a.abs(0xB9, "gains").b(0x18).abs(0x6D, MHL).abs(0x8D, MHL).b(0x90, 0x03).abs(0xEE, MHH)
    a.abs(0x20, "mcap").abs(0xB9, "gains").abs(0x20, "hpadd")
    a.abs(0xB9, "gains2").b(0x18).abs(0x6D, MMP).br(0x90, "gn_m").b(0xA9, 0xFF)
    a.label("gn_m").abs(0x8D, MMP).abs(0xB9, "gains2").b(0x18).abs(0x6D, MP).br(0x90, "gn_p").b(0xA9, 0xFF)
    a.label("gn_p").abs(0xCD, MMP).br(0x90, "gn_q").abs(0xAD, MMP)
    a.label("gn_q").abs(0x8D, MP)
    for k, (col, addr) in enumerate(((1, STR), (3, INT), (4, DEF))):
        a.abs(0xB9, f"gains{col}").b(0x18).abs(0x6D, addr).br(0x90, f"gn_s{k}").b(0xA9, 0xFF)
        a.label(f"gn_s{k}").abs(0x8D, addr)
    a.b(0xA9, 0x08).abs(0x8D, 0x0602).b(0x60)                                   # (the item jingle)
    from . import trade as _tr
    a.label("dw_tr")                                    # (DRAW's: a trade person's trade, out of line)
    _tr.trade(a, "dw_nb", "dw_sn")
    a.label("lgains").b(*LUCK_GAINS)
    a.label("gains")
    for row in GAINS:
        a.b(*row)
    hp, mp, st, it, df = BOOSTS                                                 # (BOOST's rows)
    for row in ((hp, 0, 0, 0, 0), (0, 0, mp, 0, 0), (0, st, 0, 0, 0), (0, 0, 0, it, 0), (0, 0, 0, 0, df)):
        a.b(*row)
    for col in range(1, 5):
        a.labels[f"gains{col}"] = a.labels["gains"] + col
    mult_code(a)
    a.label("dmgv").b(*[DMG_HP.get(t, 0) for t in range(DMG_TYPES)])
    a.label("xpv").b(*[XP_VALUE.get(t, 0) for t in range(0x4B)])
    a.label("cum")
    for c in CUM:
        a.b(c & 0xFF, c >> 8)
    a.labels["cum1"] = a.labels["cum"] + 1
    # ---- numbers: DEC5 (NUML/NUMH -> DG, five digits), PUTN (left-aligned at RB[CUR]), PUTC (A at RB[CUR])
    # (0.145: lag) once NUMH is 0 the rest by registers (8 bits): the 16-bit steps ran up to ~45 times a number
    a.label("dec5").b(0xA2, 0x00)
    a.label("d5_l").abs(0xAD, NUMH).br(0xF0, "d5_8").b(0xA0, 0x00)
    a.label("d5_s").abs(0xAD, NUML).b(0x38).abs(0xFD, "p10lo").abs(0x8D, TMP).abs(0xAD, NUMH).abs(0xFD, "p10hi")
    a.br(0x90, "d5_n").abs(0x8D, NUMH).abs(0xAD, TMP).abs(0x8D, NUML).b(0xC8).br(0xD0, "d5_s")
    a.label("d5_n").b(0x98).abs(0x9D, DG).b(0xE8, 0xE0, 0x04).br(0xD0, "d5_l")
    a.abs(0xAD, NUML).abs(0x8D, DG + 4).b(0x60)
    a.label("d5_8").b(0xE0, 0x02).br(0xB0, "d5_h").b(0xA9, 0x00).abs(0x9D, DG).b(0xE8).br(0xD0, "d5_8")
    a.label("d5_h").abs(0xAD, NUML).b(0xA0, 0x00).b(0xE0, 0x03).br(0xF0, "d5_t")
    a.label("d5_hl").b(0xC9, 100).br(0x90, "d5_hd").b(0xE9, 100, 0xC8).br(0xD0, "d5_hl")
    a.label("d5_hd").abs(0x8C, DG + 2).b(0xA0, 0x00)
    a.label("d5_t").b(0xC9, 10).br(0x90, "d5_td").b(0xE9, 10, 0xC8).br(0xD0, "d5_t")
    a.label("d5_td").abs(0x8C, DG + 3).abs(0x8D, DG + 4).b(0x60)
    a.label("p10lo").b(*[p & 0xFF for p in (10000, 1000, 100, 10)])
    a.label("p10hi").b(*[p >> 8 for p in (10000, 1000, 100, 10)])
    a.label("putn").abs(0x20, "dec5").b(0xA2, 0x00)
    a.label("pn_z").b(0xE0, 0x04).br(0xF0, "pn_w").abs(0xBD, DG).br(0xD0, "pn_w").b(0xE8).br(0xD0, "pn_z")
    a.label("pn_w").abs(0xBD, DG).abs(0x20, "putc").b(0xE8, 0xE0, 0x05).br(0xD0, "pn_w").b(0x60)
    a.label("putc").abs(0xAC, CUR).abs(0x99, RB).abs(0xEE, CUR).b(0x60)
    # PUTR: the number's last three digits right-aligned (leading zeros blank; at least one digit)
    a.label("putr").abs(0x20, "dec5").b(0xA2, 0x02)
    a.label("pr_z").b(0xE0, 0x04).br(0xF0, "pr_w").abs(0xBD, DG).br(0xD0, "pr_w")
    a.b(0xA9, 0x24).abs(0x20, "putc").b(0xE8).br(0xD0, "pr_z")
    a.label("pr_w").abs(0xBD, DG).abs(0x20, "putc").b(0xE8, 0xE0, 0x05).br(0xD0, "pr_w").b(0x60)

    def num8(addr):                      # NUM = an 8-bit stat
        a.abs(0xAD, addr).abs(0x8D, NUML).b(0xA9, 0x00).abs(0x8D, NUMH).abs(0x20, "putn")

    def num16(lo, hi):
        a.abs(0xAD, lo).abs(0x8D, NUML).abs(0xAD, hi).abs(0x8D, NUMH).abs(0x20, "putn")

    def icon(k):
        a.b(0xA9, ICON_TILE + k).abs(0x20, "putc")

    def at(c):
        a.b(0xA9, c).abs(0x8D, CUR)

    # ---- the five rows (RB), row number in A
    a.label("row").b(0xA2, 0x09, 0xA8, 0xA9, 0x24)
    a.label("rw_b").abs(0x9D, RB).b(0xCA).br(0x10, "rw_b")
    at(0)
    a.b(0x98).br(0xD0, "rw_1")
    icon(0); a.abs(0xAD, HPL).abs(0x8D, NUML).abs(0xAD, HPH).abs(0x8D, NUMH).abs(0x20, "putr")
    a.b(0xA9, SLASH).abs(0x20, "putc"); num16(MHL, MHH)
    from . import bonus as _bn
    _bn.hud(a)
    a.b(0x60)
    a.label("rw_1").b(0xC0, 0x01).br(0xD0, "rw_2")
    icon(1); a.abs(0xAD, MP).abs(0x8D, NUML).b(0xA9, 0x00).abs(0x8D, NUMH).abs(0x20, "putr")
    a.b(0xA9, SLASH).abs(0x20, "putc"); num8(MMP); a.b(0x60)
    a.label("rw_2").b(0xC0, 0x02).br(0xD0, "rw_3")
    icon(4); num8(STR); at(4); icon(2); num8(LV); a.b(0x60)
    a.label("rw_3").b(0xC0, 0x03).br(0xF0, "rw_3g").abs(0x4C, "rw_4")   # (0.279: past a branch's reach)
    a.label("rw_3g")
    icon(6)
    a.abs(0x20, "deft").abs(0x8D, NUML).b(0xA9, 0x00).abs(0x8D, NUMH).abs(0x20, "putn")
    at(4); icon(3)
    # (owner 2026-12-15) while the room roars (Ganon's: z1rpg.dshuffle.roar) ROAR in the XP number's place
    a.abs(0x20, "roarq").br(0x90, "rw_xp")
    for t in ROAR_TILES:
        a.b(0xA9, t).abs(0x20, "putc")
    a.b(0x60)
    a.label("rw_xp"); num16(XPL, XPH); a.b(0x60)
    # ROARQ: carry set while the room roars - in a level, the room's sound bits (its item byte, WRAM $6A7E + room:
    # bits 6-5) and the level's boss alive (its boss room's memory, ($6BAF) + $6BBC, not bits 7-6 both set: the
    # game's own test, CheckBossSoundEffectUW); X, Y used
    # (0.279, SirLinkalot 2026-12-30: ROAR on the overworld after going into Level 9 and out) asked only in play or
    # scrolling ($12 5 / 7) - going in, the level's number is set while $EB is still the overworld screen and $6A7E
    # still the overworld's (the graveyard's bits read as a roar); else the last answer (LASTR)
    a.label("roarq").b(0xA5, 0x12, 0xC9, 0x05).br(0xF0, "rq_g").b(0xC9, 0x07).br(0xF0, "rq_g")
    a.abs(0xAD, LASTR).b(0x4A, 0x60)
    a.label("rq_g").b(0xA5, 0x10).br(0xF0, "rq_n").b(0xA4, 0xEB).abs(0xB9, 0x6A7E).b(0x29, 0x60).br(0xF0, "rq_n")
    a.b(0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48)
    a.abs(0xAD, 0x6BAF).b(0x85, 0x00).abs(0xAD, 0x6BB0).b(0x85, 0x01).abs(0xAC, 0x6BBC)
    a.b(0xB1, 0x00, 0x29, 0xC0, 0x49, 0xC0, 0xAA)
    a.b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00, 0x8A).br(0xF0, "rq_n").b(0xA9, 0x01).abs(0x8D, LASTR).b(0x38, 0x60)
    a.label("rq_n").b(0xA9, 0x00).abs(0x8D, LASTR).b(0x18, 0x60)
    a.label("rw_4")
    icon(5); num8(INT)
    at(4); icon(7)
    # NEXT: CUM[LV] - XP (0 at the top level)
    a.abs(0xAD, LV).b(0xC9, MAX_LV).br(0x90, "rw_nx").b(0xA9, 0x00).abs(0x8D, NUML).abs(0x8D, NUMH)
    a.abs(0x4C, "putn")
    a.label("rw_nx").b(0x0A, 0xA8).abs(0xB9, "cum").b(0x38).abs(0xED, XPL).abs(0x8D, NUML)
    a.abs(0xB9, "cum1").abs(0xED, XPH).abs(0x8D, NUMH).abs(0x4C, "putn")
    # ---- DRAW: two rows after the counts' records; $FF ends the buffer
    a.label("DRAW")
    from .stick import TIER, DMG_TABLE as SWD, BASES, SLOTS, WAND, WSEL, WAND_BASES, WAND_SHOT, BEAM_DMG, WPAL, WAND_ATTR
    from .stick import ROD_STAB, ROD_MELEE
    # (owner 2026-12-15) the weapons' damage, melee and beam, by tier: base + STR x s/4 + INT x i/4 (rounded down
    # once, at most 255) - z1rpg.stick's WEAPONS; the melee in the game's table at the sword slot's level, the beam in
    # every level's operand (only the slot's is used)
    a.b(0x8A, 0x48).abs(0xAC, TIER).b(0xC0, len(BASES)).br(0x90, "dw_t").b(0xA0, len(BASES) - 1)
    a.label("dw_t").abs(0xB9, "slots").abs(0x8D, 0x0657)                   # the sword slot follows the tier
    # (0.145) the weapons' numbers only when what they come from changed (TIER STR INT LV WSEL the book; and every 64
    # calls, DRAW's forcing): WSKIP for the rods' too
    a.abs(0xAD, TIER).b(0x18).abs(0x6D, STR).b(0x2A).abs(0x6D, INT).b(0x2A).abs(0x6D, LV).b(0x2A).abs(0x6D, WSEL)
    a.b(0x2A).abs(0x6D, 0x0661).abs(0xCD, WSIG).br(0xD0, "dw_wd").b(0xA9, 0x01).abs(0x8D, WSKIP).br(0xD0, "dw_wq")
    a.label("dw_wd").abs(0x8D, WSIG).b(0xA9, 0x00).abs(0x8D, WSKIP)
    a.b(0x98, 0x0A, 0x48, 0xA8).abs(0x20, "wfm")                           # (row tier x 2: the melee)
    a.abs(0xAC, 0x0657).br(0xF0, "dw_w").b(0xC0, 0x04).br(0xB0, "dw_w").abs(0x99, SWD)
    a.label("dw_w").b(0x68, 0xA8, 0xC8).abs(0x20, "wfm")                    # (row tier x 2 + 1: the beam)
    for o_ in BEAM_DMG:
        a.abs(0x8D, o_)
    a.label("dw_wq").b(0x68, 0xAA).abs(0x4C, "dw_wx")
    # WFM (Y the row): A = base + (STR x s + INT x i) / 4, at most 255 (NUM scratch; X used)
    a.label("wfm").b(0xA9, 0x00).abs(0x8D, NUML).abs(0x8D, NUMH)
    for stat, tab in ((STR, "wf_s"), (INT, "wf_i")):
        a.abs(0xBE, tab).br(0xF0, tab + "d")
        a.label(tab + "l").abs(0xAD, NUML).b(0x18).abs(0x6D, stat).abs(0x8D, NUML).br(0x90, tab + "n").abs(0xEE, NUMH)
        a.label(tab + "n").b(0xCA).br(0xD0, tab + "l")
        a.label(tab + "d")
    a.abs(0x4E, NUMH).abs(0x6E, NUML).abs(0x4E, NUMH).abs(0x6E, NUML)
    a.abs(0xAD, NUML).b(0x18).abs(0x79, "wf_b").abs(0x8D, NUML).br(0x90, "wf_c").abs(0xEE, NUMH)
    a.label("wf_c").abs(0xAD, NUMH).br(0xF0, "wf_k").b(0xA9, 0xFF, 0x60)
    a.label("wf_k").abs(0xAD, NUML).b(0x60)
    from .stick import WEAPONS
    a.label("wf_b").b(*[w[k][0] for w in WEAPONS for k in (0, 1)])
    a.label("wf_s").b(*[w[k][1] for w in WEAPONS for k in (0, 1)])
    a.label("wf_i").b(*[w[k][2] for w in WEAPONS for k in (0, 1)])
    a.label("dw_wx")
    # (owner 2026-12-14) both rods in one slot: B pressed in the open submenu ($E1 8: 7 while it scrolls down) with the rod chosen ($0656 8)
    # switches the rod in use (WSEL 1 Ice <-> 2 Fire) once both are owned (WAND 3); the cursor's sound
    a.abs(0xAD, 0x00FA).b(0x29, 0x40).abs(0x8D, TMP).abs(0x4D, WLAST).abs(0x2D, TMP).br(0xF0, "dw_nx")   # B now, not before
    a.b(0xA5, 0xE1).br(0xD0, "dw_sm").abs(0x4C, "dw_tr")   # (owner 2026-12-14) no submenu: a trade person's trade
    from . import trade
    a.label("dw_nx").abs(0x4C, "dw_nb")
    # (owner 2026-12-14: switching didn't work in a level) the open submenu is $E1 8 on the overworld, 7 in a level
    a.label("dw_sm").b(0xC9, 0x07).br(0x90, "dw_nx").abs(0xAD, 0x0656).b(0xC9, 0x08).br(0xD0, "dw_qb")
    a.abs(0xAD, WAND).b(0xC9, 0x03).br(0xD0, "dw_nb").abs(0xAD, WSEL).b(0x49, 0x03).abs(0x8D, WSEL)
    a.label("dw_sn").b(0xA9, 0x01).abs(0x8D, 0x0602).br(0xD0, "dw_nb")
    # (owner 2026-12-14) the quest slot (the bait's, $0656 6): B switches to the next quest item owned (z1rpg.quest)
    from . import quest
    quest.draw(a, "dw_qb", "dw_sn", "dw_nb")
    a.label("dw_nb").abs(0xAD, TMP).abs(0x8D, WLAST)
    from .abilities import QPREV
    a.abs(0xAD, 0x0656).abs(0x8D, QPREV)                # (0.161) the B item in use, for the next call's quest press
    quest.upkeep(a)                                     # QSEL kept to an owned one; its picture in the letter's entries
    from .abilities import lift_upkeep
    lift_upkeep(a)                                      # (owner 2026-12-15) a quest item's lift over: the room's item back
    trade.upkeep(a)                                     # (owner 2026-12-14) a trade person's sprite
    # (owner 2026-12-14) MP + MP_A_ROOM for every room or screen Link goes to (at most max MP)
    a.b(0xA5, 0xEB).abs(0xCD, LASTRM).br(0xD0, "dw_rm").b(0xA5, 0x10).abs(0xCD, LASTLV).br(0xF0, "dw_rx")
    from .abilities import NECK as _NK, LENS as _LS, DKF as _DK, BOOKING as _BK
    a.label("dw_rm").b(0xA5, 0xEB).abs(0x8D, LASTRM).b(0xA5, 0x10).abs(0x8D, LASTLV)
    from .abilities import LIFTF as _LF
    a.b(0xA9, 0x00).abs(0x8D, _NK).abs(0x8D, _LS).abs(0x8D, _DK).abs(0x8D, _BK).abs(0x8D, _LF)   # (BOOKING: never left set; owner 2026-12-14: the necklace's, the lens', the broom's room ends)
    # (owner 2026-12-15) with the magical sword (tier 4) MAGIC_SWORD_MP more
    a.b(0xA9, MP_A_ROOM).abs(0xAC, TIER).b(0xC0, 0x04).br(0xD0, "dw_ra").b(0xA9, MP_A_ROOM + MAGIC_SWORD_MP)
    a.label("dw_ra").abs(0x8D, MPT).abs(0x20, "int10").b(0x18).abs(0x6D, MPT)     # (0.163: + INT / 10)
    a.b(0x18).abs(0x6D, MP).br(0xB0, "dw_rc").abs(0xCD, MMP).br(0x90, "dw_rw")
    a.label("dw_rc").abs(0xAD, MMP)
    a.label("dw_rw").abs(0x8D, MP)
    from . import bonus as _bn
    _bn.regen(a)
    a.label("dw_rx")
    _bn.show(a)
    # (owner 2026-12-14) a bomb's damage: BOMB_BASE + INT / 2 (0.281, owner 2026-12-30: was INT / 4; rounded down;
    # WRAM $7CFA, its LDA #$40's operand); with the red bomb upgrade (z1rpg.redbomb's RED) RED_BASE + INT (0.281: was
    # INT / 2; at most 255), and the bombs red (palette 2, else 1)
    from .redbomb import RED, RED_BASE, BOMB_PAL
    a.abs(0xAD, RED).br(0xD0, "dw_rb").abs(0xAD, INT).b(0x4A, 0x18, 0x69, BOMB_BASE).br(0x90, "dw_bd")
    a.b(0xA9, 0xFF).br(0xD0, "dw_bd")
    a.label("dw_rb").abs(0xAD, INT).b(0x18, 0x69, RED_BASE).br(0x90, "dw_bd").b(0xA9, 0xFF)
    a.label("dw_bd").abs(0x8D, BOMB_DMG)
    a.b(0xA9, 0x01).abs(0xAC, RED).br(0xF0, "dw_bp").b(0xA9, 0x02)
    a.label("dw_bp").abs(0x8D, BOMB_PAL)
    # (owner 2026-12-14) arrows: wood ARROW_BASE + STR / 2, silver SILVER_BASE + INT (at most 255; ARROW_DMG, read by
    # the arrow's hit, WRAM $7D7C: LDY $0659 / LDA ARROW_DMG - 1,Y)
    a.abs(0xAD, STR).b(0x4A, 0x18, 0x69, ARROW_BASE).br(0x90, "dw_aw").b(0xA9, 0xFF)
    a.label("dw_aw").abs(0x8D, ARROW_DMG).abs(0xAD, INT).b(0x18, 0x69, SILVER_BASE).br(0x90, "dw_as").b(0xA9, 0xFF)
    a.label("dw_as").abs(0x8D, ARROW_DMG + 1)
    # the wand in use: red (palette 2) for the second, else 1
    a.b(0xA9, 0x01).abs(0xAC, WSEL).b(0xC0, 0x02).br(0x90, "dw_p").b(0xA9, 0x02)
    a.label("dw_p").abs(0x8D, WPAL).abs(0x8D, WAND_ATTR)
    # (owner 2026-12-15) the blood sword (tier 5): a swing starting (the sword's state $AC + $0D becoming 1) costs
    # LEECH_MP and arms its heal for that swing (LEECHF; z1rpg.enemies' DH heals through LEECH); under LEECH_MP: free,
    # no heal
    from .stick import LEECHF, LASTSW
    a.b(0xA5, 0xAC + 0x0D, 0xC9, 0x01).br(0xD0, "lw_s").abs(0xCD, LASTSW).br(0xF0, "lw_s")
    a.b(0xA9, 0x00).abs(0x8D, LEECHF).abs(0xAD, TIER).b(0xC9, 0x05).br(0xD0, "lw_s")
    # (0.138, owner 2026-12-17: sword beams cost no MP) at full HP - the swing's beam - free (no heal to arm then)
    # (0.163, owner 2026-12-18) armed with no MP: a critical hit pays and heals (LEECH)
    a.b(0xA9, 0x01).abs(0x8D, LEECHF)
    a.label("lw_s").b(0xA5, 0xAC + 0x0D).abs(0x8D, LASTSW)
    # (0.163) the MP costs by INT: the rods' (MPCK's operands - the upgrade woman's wand zeroes them after), the
    # candles', the magical boomerang's
    from .stick import helpers as _sh
    from .abilities import CANDLE_MP, MAGIC_BOOM_MP
    _mpck = _sh(0).labels["MPCK"]
    a.b(0xA9, WAND_MP).abs(0x20, "mpd").abs(0x8D, _mpck + 4).abs(0x8D, _mpck + 8)
    a.b(0xA9, 0x00).abs(0x8D, CCOSTS).b(0xA9, CANDLE_MP[1]).abs(0x20, "mpd").abs(0x8D, CCOSTS + 1)
    a.b(0xA9, CANDLE_MP[2]).abs(0x20, "mpd").abs(0x8D, CCOSTS + 2).b(0xA9, MAGIC_BOOM_MP).abs(0x20, "mpd").abs(0x8D, BCOST)
    a.abs(0x20, "udraw")                        # (owner 2026-12-15: z1rpg.upgrade - the upgraded item's palette)
    # (owner 2026-12-15) the top weapon (tier 5, the magical sword's upgrade) in the monsters' palette (3): its swing
    # (SWPAL by tier: z1rpg.stick's weapon palette), the A box and a sword lying anywhere (their palette: the sword
    # slot's base, WRAM $72EC, $FF, + the level - the A box's $0657, a lying item's by its code, WRAM $72C8): at
    # tier 4 the magical sword's level ($72C8 + 3) reads 4 (a sword lying shows the next tier: palette 3); at tier 5
    # the base 0 (the A box's level 3: palette 3), the magical sword's level 3 again (palette 3)
    from .stick import SWPAL, SW_PALS
    # (0.134, owner 2026-12-17) while Link holds an item up (the game's lift timer, $0506), the progressive pictures
    # stay as they were: the item held shows what was taken, not the level after it (DTIER: the tier they show)
    from .abilities import LIFT_TIMER
    a.abs(0xAD, LIFT_TIMER).br(0xD0, "dw_dt").abs(0xAD, TIER).abs(0x8D, DTIER)
    a.label("dw_dt").abs(0xAC, TIER).abs(0xB9, "sw_pals").abs(0x8D, SWPAL)
    a.abs(0xAC, DTIER)
    a.b(0xA9, 0xFF).b(0xC0, 0x05).br(0x90, "dw_s5").b(0xA9, 0xFF)     # (0.139: tier 5 too - z1rpg.blood's red)
    a.label("dw_s5").abs(0x8D, 0x72EC).b(0xA9, 0x03, 0xC0, 0x04).br(0xD0, "dw_s4").b(0xA9, 0x04)
    a.label("dw_s4").abs(0x8D, 0x72C8 + 3).abs(0x4C, "dw_s6")
    a.label("sw_pals").b(*SW_PALS)
    a.label("dw_s6")
    # (0.113, owner 2026-12-16) progressive arrows: both arrow items (codes 8, 9) are the next arrows - their level
    # (WRAM $72C8 + code: what taking one gives, and its picture's palette) Link's arrows + 1, at most 2 (silver)
    # (0.114, owner 2026-12-16) rings ($0662; codes $12, $13) and candles ($065B; $06, $07) the same
    a.abs(0xAD, LIFT_TIMER).br(0xF0, "dw_nl").abs(0x4C, "dw_lf")     # (0.134: held up - the pictures kept)
    a.label("dw_nl")
    for have, codes, lab in ((0x0659, (0x08, 0x09), "dw_ar"), (0x0662, (0x12, 0x13), "dw_rg"),
                             (0x065B, (0x06, 0x07), "dw_cn")):
        a.abs(0xAD, have).b(0x18, 0x69, 0x01, 0xC9, 0x03).br(0x90, lab).b(0xA9, 0x02)
        a.label(lab)
        if have == 0x0662:      # (0.154, owner 2026-12-18) the game's class bits ($2x): TakeItem's ring branch recolors Link
            a.b(0x09, 0x20)
        a.abs(0x8D, 0x72C8 + codes[0]).abs(0x8D, 0x72C8 + codes[1])
    # (0.114) boomerangs ($1D, $1E - their own slots, $0674 and $0675): both codes the next one's slot (WRAM $72A4 +
    # code: where taking one goes, and its picture) - the magical boomerang's once Link has the boomerang
    a.b(0xA9, 0x1D).abs(0xAC, 0x0674).br(0xF0, "dw_bm").b(0xA9, 0x1E)
    a.label("dw_bm").abs(0x8D, 0x72A4 + 0x1D).abs(0x8D, 0x72A4 + 0x1E)
    a.label("dw_lf")
    # the book's flame: the book and the Fire Rod in use
    a.b(0xA9, 0x00).abs(0xAC, 0x0661).br(0xF0, "dw_bf").abs(0xAC, WSEL).b(0xC0, 0x02).br(0xD0, "dw_bf").b(0xA9, 0x01)
    a.label("dw_bf").abs(0x8D, BOOKF)
    # (owner 2026-12-16) a rod's stab: ROD_MELEE + (STR + INT) / 2, rounded down, at most 255 (WRAM ROD_STAB, the
    # rod's hit check's LDA #$20 operand; book or no book)
    a.abs(0xAD, WSKIP).br(0xF0, "dw_rk").abs(0x4C, "dw_r")                 # (0.145: unchanged)
    a.label("dw_rk").abs(0xAD, STR).b(0x18).abs(0x6D, INT).b(0x6A, 0x18, 0x69, ROD_MELEE).br(0x90, "dw_rs").b(0xA9, 0xFF)
    a.label("dw_rs").abs(0x8D, ROD_STAB)
    # (owner 2026-12-16) the rods' shot: WAND_BASES (x 2 with the book) + INT x LV / 4, rounded down, at most 255
    a.label("dw_w2").abs(0xAC, WSEL).br(0xF0, "dw_r").b(0xC0, len(WAND_BASES) + 1).br(0xB0, "dw_r")
    a.b(0x8A, 0x48).abs(0xAD, LV).abs(0x8D, TMP2).b(0xA9, 0x00, 0xA2, 0x08)       # A:TMP = INT x LV
    a.label("dw_ml").abs(0x4E, TMP2).br(0x90, "dw_m0").b(0x18).abs(0x6D, INT)
    a.label("dw_m0").b(0x6A).abs(0x6E, TMP).b(0xCA).br(0xD0, "dw_ml")
    a.b(0x4A).abs(0x6E, TMP).b(0x4A).abs(0x6E, TMP).abs(0x8D, TMP2)                # / 4 (TMP2 the high byte)
    a.b(0x68, 0xAA).abs(0xAD, TMP2).br(0xD0, "dw_wf")
    a.abs(0xAC, WSEL).abs(0xB9, "wbases").abs(0xAC, 0x0661).br(0xF0, "dw_wb").b(0x0A)
    a.label("dw_wb").b(0x18).abs(0x6D, TMP).br(0x90, "dw_wc")
    a.label("dw_wf").b(0xA9, 0xFF)
    a.label("dw_wc").abs(0x8D, WAND_SHOT).abs(0x4C, "dw_r")
    a.label("wbases").b(0, *WAND_BASES)
    a.label("bases").b(*BASES)
    a.label("slots").b(*SLOTS)
    a.label("dw_r").abs(0xAD, ROW).b(0xC9, 0x05).br(0x90, "dw_r0").b(0xA9, 0x00).abs(0x8D, ROW)   # (ROW: scratch)
    # (owner 2026-12-14) the tile buffer must end below $0340 (the game's object index; $0341 the sprites' turn):
    # a call with a number slot's digit (odd TOGGLE, z1rpg.mapcomp) writes one row, the others two
    from .mapcomp import TOGGLE
    a.label("dw_r0").abs(0xEE, TOGGLE).b(0xA2, BUF_AT)
    # (0.145, owner 2026-12-17) a row drawn only when its signature (RSIG: its numbers) changed - at most two a call (one
    # with a number slot's digit; 0.148: two rows looked at a call, in turn); every 4th call one row forced (FRW, in
    # turn: the game's own repaints of the top of the screen made good within ~40 frames), every 32nd the weapons'
    # numbers (WSIG), the quest upkeep (QSIG) and the minimap extras (MSIG); all on a change of the game's mode
    a.b(0xA5, 0x12).abs(0xCD, LASTMD).br(0xF0, "dr_m").abs(0x8D, LASTMD).b(0xA0, 0x07)
    a.label("dr_iv").abs(0xB9, HSIG).b(0x49, 0xFF).abs(0x99, HSIG).b(0x88).br(0x10, "dr_iv")   # (WSIG QSIG MSIG too)
    a.label("dr_m").abs(0xEE, REF).abs(0xAD, REF).b(0x29, 0x03).br(0xD0, "dr_nf")
    a.abs(0xAC, FRW).abs(0xB9, HSIG).b(0x49, 0xFF).abs(0x99, HSIG).b(0xC8, 0xC0, 0x05).br(0x90, "dr_f").b(0xA0, 0x00)
    a.label("dr_f").abs(0x8C, FRW).abs(0xAD, REF).b(0x29, 0x1F).br(0xD0, "dr_nf")
    for sig in (WSIG, QSIG, MSIG):
        a.abs(0xAD, sig).b(0x49, 0xFF).abs(0x8D, sig)
    # (0.197) one row drawn a call: with the counter's and a six-letter level word's records two rows ran the tile
    # buffer to $0340 - the game's byte (its end mark lost: the HUD garbled, the game froze)
    a.label("dr_nf").b(0xA9, 0x01).abs(0x8D, BUD)
    a.label("dr_b2").b(0xA9, 0x02).abs(0x8D, SCN)                          # (0.148: two rows looked at a call)
    a.label("dr_sc").b(0x8A, 0x48).abs(0xAD, ROW).abs(0x20, "rsig").abs(0xAC, ROW).abs(0xD9, HSIG)
    a.br(0xF0, "dr_same").abs(0x99, HSIG)
    a.abs(0xAD, ROW).abs(0x20, "row")                                         # RB := row ROW
    a.b(0x68, 0xAA).abs(0xAC, ROW).b(0xA9, 0x20).abs(0x9D, BUF).abs(0xB9, "ppulo").abs(0x9D, BUF + 1)
    a.b(0xA9, 0x0A).abs(0x9D, BUF + 2).b(0xA0, 0x00)
    a.label("dr_c").abs(0xB9, RB).abs(0x9D, BUF + 3).b(0xE8, 0xC8, 0xC0, 0x0A).br(0xD0, "dr_c")
    a.b(0xE8, 0xE8, 0xE8)
    a.abs(0x20, "dr_ad").abs(0xCE, BUD).br(0xF0, "dr_one").abs(0x4C, "dr_nx")
    a.label("dr_same").b(0x68, 0xAA).abs(0x20, "dr_ad")
    a.label("dr_nx").abs(0xCE, SCN).br(0xF0, "dr_one").abs(0x4C, "dr_sc")
    a.label("dr_ad").abs(0xAC, ROW).b(0xC8, 0xC0, 0x05).br(0x90, "dr_w").b(0xA0, 0x00)
    a.label("dr_w").abs(0x8C, ROW).b(0x60)
    a.label("dr_one")
    from . import counter, mapcomp
    mapcomp.refresh(a, BUF, GLYPHS)                     # (owner 2026-12-14) every other call: a number slot's digit
    a.abs(0xAD, TOGGLE).b(0x29, 0x01).br(0xF0, "dw_cc").abs(0x20, "lstep").abs(0x4C, "dw_nc")   # (the lens: a side)
    a.label("dw_cc")
    counter.draw(a, BUF, TMP, TMP2)                     # (owner 2026-12-14) the others: the item counter, the level's name
    a.label("dw_nc")
    # (0.284, owner 2027-01-01) the stats' numbers white, red at 10% of max HP or less (LOWHP): every 4th call the
    # status bar's palette 1 colour 1 ($3F05, the numbers' colour; hooks: the levels' palettes 1 white - the labels
    # colour 3, white) queued after our records, while the buffer has room
    a.abs(0xAD, REF).b(0x29, 0x03).br(0xD0, "pal_n").b(0xE0, 0x3A).br(0xB0, "pal_n")
    a.b(0xA9, 0x3F).abs(0x9D, BUF).b(0xE8, 0xA9, 0x05).abs(0x9D, BUF).b(0xE8, 0xA9, 0x01).abs(0x9D, BUF).b(0xE8)
    a.abs(0xAD, LOWHP).br(0xF0, "pal_w").b(0xA9, PAL_RED).br(0xD0, "pal_s")
    a.label("pal_w").b(0xA9, PAL_WHITE)
    a.label("pal_s").abs(0x9D, BUF).b(0xE8)
    a.label("pal_n").b(0xA9, 0xFF).abs(0x9D, BUF).b(0x60)
    a.label("ppulo").b(*[p & 0xFF for p in ROW_PPU])
    # RSIG (A the row): A its signature - its numbers mixed (row 3: DEF as shown, the roar); X, Y used
    a.label("rsig").b(0xA8).br(0xD0, "rs1").abs(0xAD, HPL).b(0x18).abs(0x6D, HPH).b(0x2A).abs(0x6D, MHL).b(0x2A)
    a.abs(0x6D, MHH).b(0x60)
    a.label("rs1").b(0xC0, 0x01).br(0xD0, "rs2").abs(0xAD, MP).b(0x2A).abs(0x6D, MMP).b(0x60)
    a.label("rs2").b(0xC0, 0x02).br(0xD0, "rs3").abs(0xAD, STR).b(0x2A).abs(0x6D, LV).b(0x60)
    a.label("rs3").b(0xC0, 0x03).br(0xD0, "rs4").abs(0x20, "deft").b(0x2A).abs(0x6D, XPL).b(0x2A).abs(0x6D, XPH)
    a.b(0x48).abs(0x20, "roarq").b(0x68).br(0x90, "rs3r").b(0x49, 0x5A)      # (0.279: the roar flips bits, not +1)
    a.label("rs3r").b(0x60)
    a.label("rs4").abs(0xAD, INT).b(0x2A).abs(0x6D, LV).b(0x2A).abs(0x6D, XPL).b(0x2A).abs(0x6D, XPH).b(0x60)
    from . import rods, trade, mapcomp
    from .quest import helpers2
    h2 = helpers2()
    mapcomp.routines(a, h2.labels["SD"], h2.labels["fdt"])
    rods.routines(a)
    trade.routines(a)
    trade.reward_tables(a)
    from . import abilities
    abilities.routines(a, "dw_nb", "dw_sn")
    from . import upgrade
    upgrade.routines(a)
    # ---- BOOST (owner 2026-12-14: z1rpg.statmen): the argument a stat boost's item code ($25 HP, $26 MP, $27 STR,
    # $28 INT, $29 DEF): the seed's amount, as a level's gain (its own row past the levels')
    # (owner 2026-12-18) a mugger's offer standing (MUGR his room): the stat less his amount (at
    # least 1; max HP / max MP less: HP / MP at most the new max), the offer gone
    a.label("BOOST").b(0xBA).abs(0xBD, ARG).b(0x38, 0xE9, 0x25).b(0xC9, 0x05).br(0xB0, "bo_nm").b(0xA8)
    a.b(0xA5, 0xEB).abs(0xCD, MUGR).br(0xD0, "bo_ny").abs(0x4C, "mug")
    a.label("bo_ny").b(0x98)
    a.label("bo_nm").b(0xC9, 0x19).br(0xF0, "bo_q")
    from . import horseshoe
    a.b(0xC9, horseshoe.ITEM - 0x25).br(0xF0, "bo_hs").b(0xC9, 0x05).br(0xF0, "bo_mp")
    a.b(0xC9, 0x06).br(0xF0, "bo_rb").br(0xB0, "bo_mcp")
    a.b(0xAA).abs(0xBD, "boosty").b(0xA8)
    a.abs(0x20, "gainy").abs(0x4C, "sync")
    horseshoe.take(a)                                   # (owner 2026-12-16: luck + 10)
    # (owner 2026-12-14) a quest item, a trade's reward ($3E, z1rpg.trade): the trade's on this screen, owned
    from .quest import MP_UP, MP_UP_AMOUNT
    from .upgrade import UPG_Q
    a.label("bo_q").abs(0x20, "TQ").b(0xC0, UPG_Q).br(0xD0, "bo_qn").abs(0x4C, "utake")   # (z1rpg.upgrade)
    a.label("bo_qn").b(0xC0, MP_UP).br(0xF0, "bo_up")
    a.abs(0xB9, "q_bit").abs(0x0D, QOWN_).abs(0x8D, QOWN_).b(0x60)
    # (owner 2026-12-14) the MP up (the take-any caves): max MP and MP + MP_UP_AMOUNT (at most 255)
    a.label("bo_up").abs(0xAD, MMP).b(0x18, 0x69, MP_UP_AMOUNT).br(0x90, "bo_u1").b(0xA9, 0xFF)
    a.label("bo_u1").abs(0x8D, MMP).abs(0xAD, MP).b(0x18, 0x69, MP_UP_AMOUNT).br(0xB0, "bo_mc").abs(0xCD, MMP)
    a.br(0x90, "bo_mw").abs(0x4C, "bo_mc")
    # (owner 2026-12-14) the mini potion ($2A, z1rpg.drops): MP + MINI_MP, at most max MP
    a.label("bo_mp").abs(0xAD, MP).b(0x18, 0x69, MINI_MP).br(0xB0, "bo_mc").abs(0xCD, MMP).br(0x90, "bo_mw")
    a.label("bo_mc").abs(0xAD, MMP)
    a.label("bo_mw").abs(0x8D, MP).abs(0x4C, "sync")
    # (owner 2026-12-14) the red bomb upgrade ($2B, z1rpg.redbomb): red bombs; capacity + 4 (at most 255), the bag full
    from .redbomb import RED, CAPACITY
    a.label("bo_rb").b(0xA9, 0x01).abs(0x8D, RED).abs(0xAD, 0x067C).b(0x18, 0x69, CAPACITY).br(0x90, "bo_rc").b(0xA9, 0xFF)
    a.label("bo_rc").abs(0x8D, 0x067C).abs(0x8D, 0x0658).abs(0x4C, "sync")
    # (owner 2026-12-14) a map ($2C-$34) or compass ($35-$3D, z1rpg.mapcomp): its level's bit
    a.label("bo_mcp")
    from . import relics
    relics.boost(a)                                     # (the test branch: a relic - OWNED's bit)
    a.b(0xE9, 0x07, 0xA0, 0x00, 0xC9, 0x09).br(0x90, "bo_m1").b(0xE9, 0x09, 0xC8)   # Y 0 map, 1 compass
    a.label("bo_m1").b(0xC9, 0x08).br(0xF0, "bo_m9").b(0xAA).abs(0xBD, "bo_bit")
    a.b(0xC0, 0x00).br(0xD0, "bo_c").abs(0x0D, 0x0668).abs(0x8D, 0x0668).b(0x60)
    a.label("bo_c").abs(0x0D, 0x0667).abs(0x8D, 0x0667).b(0x60)
    a.label("bo_m9").b(0xA9, 0x01, 0xC0, 0x00).br(0xD0, "bo_c9").abs(0x0D, 0x066A).abs(0x8D, 0x066A).b(0x60)
    a.label("bo_c9").abs(0x0D, 0x0669).abs(0x8D, 0x0669).b(0x60)
    a.label("bo_bit").b(*[1 << k for k in range(8)])
    a.label("boosty").b(*[5 * (MAX_LV - 1 + k) for k in range(5)])
    # MUG (Y: the stat, 0-4)
    a.label("mug").b(0xA9, 0xFF).abs(0x8D, MUGR).abs(0xAD, MUGA).b(0x0A, 0x0A, 0x18).abs(0x6D, MUGA)
    a.abs(0x8D, TMP).b(0x98, 0x18).abs(0x6D, TMP).b(0xAA).abs(0xBD, "mugt").abs(0x8D, TMP).b(0xC0, 0x00).br(0xD0, "mu_1")
    a.abs(0xAD, MHL).b(0x38).abs(0xED, TMP).b(0xAA).abs(0xAD, MHH).b(0xE9, 0x00).br(0x90, "mu_h1").br(0xD0, "mu_hs")
    a.b(0xE0, 0x00).br(0xD0, "mu_hs")
    a.label("mu_h1").b(0xA2, 0x01, 0xA9, 0x00)
    a.label("mu_hs").abs(0x8D, MHH).abs(0x8E, MHL).abs(0x20, "hpcap").abs(0x4C, "sync")
    a.label("mu_1").b(0xC0, 0x01).br(0xD0, "mu_s").abs(0xAD, MMP).abs(0x20, "mu_8").abs(0x8D, MMP)
    a.abs(0xCD, MP).br(0xB0, "mu_x").abs(0x8D, MP)
    a.label("mu_x").abs(0x4C, "sync")
    for k, (y, addr) in enumerate(((2, STR), (3, INT), (4, DEF))):
        a.label(f"mu_s{k}" if k else "mu_s").b(0xC0, y).br(0xD0, f"mu_s{k + 1}")
        a.abs(0xAD, addr).abs(0x20, "mu_8").abs(0x8D, addr).abs(0x4C, "sync")
    a.label("mu_s3").abs(0x4C, "sync")
    a.label("mu_8").b(0x38).abs(0xED, TMP).br(0x90, "mu_8o").br(0xD0, "mu_8r")
    a.label("mu_8o").b(0xA9, 0x01)
    a.label("mu_8r").b(0x60)
    a.label("mugt").b(*([v for row in MUG_AMOUNTS for v in row] or [0]))   # (each mugger's five amounts: z1rpg.statmen)
    from . import gambit_rpg
    gambit_rpg.routine(a)
    for name in ROUTINES:
        g.fn(name)


LUCK_GAINS = [1] * (MAX_LV - 1)          # (owner 2026-12-16) each level's luck, levels 2-30 (the build sets the seed's)
GAINS = [(16, 4, 6, 4, 4)] * (MAX_LV - 1)    # (the build sets the seed's: levels 2-30, HP / STR / MP / INT / DEF)
MUG_AMOUNTS = []                         # (the build sets the seed's: each mugger's HP, MP, STR, INT, DEF taken - 0 not offered)
BOOSTS = (25, 10, 6, 6, 6)                    # (the build sets the seed's: z1rpg.statmen - HP, MP, STR, INT, DEF)
ROUTINES = ("DMG", "HSTEP", "HEART", "CONT", "START", "TAKE", "SYNC", "KILL", "DRAW", "BOOM", "ICE", "TCAVE", "BOOST", "MCG",
            "PV", "PG", "LEECH", "RCATCH", "GTR", "GSR", "GTD", "PRW")     # (GTR: the test branch's z1rpg.gambit_rpg - an RTS without it)


GLYPHS = [bytes(8)] * 9                       # (the build sets the HUD's digits 1-9: z1rpg.mapcomp.glyphs)


def build(rom: bytearray, g: Gate, gains=None, boosts=None, luck_gains=None) -> Asm:
    global GAINS, BOOSTS, GLYPHS, LUCK_GAINS
    from .stick import ROD_STAB
    assert rom[R.off(1, ROD_STAB - 1 + 0x3870)] == 0xA9 and rom[R.off(1, ROD_STAB + 0x3870)] == 0x20, "stats: the rod's stab"
    if luck_gains is not None:
        assert len(luck_gains) == MAX_LV - 1
        LUCK_GAINS = list(luck_gains)
    from .mapcomp import glyphs
    GLYPHS = glyphs(rom)
    from . import blood
    blood.load(rom)
    if gains is not None:
        assert len(gains) == MAX_LV - 1
        GAINS = [tuple(r) for r in gains]
    if boosts is not None:
        BOOSTS = tuple(boosts)
    a = Asm(space.next_free(rom, "bank8"))
    from . import relics as _rl2
    _rl2.ROMREF[0] = rom                        # (the test branch: z1rpg.relics' frame8 reads bank 1's checks)
    _routines(a, g)
    a.final()
    a2 = Asm(a.org)                                 # (a second pass: every label known)
    _routines(a2, g)
    code = a2.final()
    assert space.alloc(rom, "bank8", code) == a2.org
    return a2


def hooks(rom: bytearray, g: Gate) -> None:
    """Each spot found by its bytes (PRG0 and PRG1 put some of them at other addresses), then patched."""
    f = g.fn

    def at(bank, old_hex, what):
        old = bytes.fromhex(old_hex.replace(" ", ""))
        return R.find(rom, bank, old, what), old

    c, old = at(1, "ac6206f007460d660e88d0f9", "stats: damage")
    R.patch(rom, 1, c, old, bytes([0x8A, 0x48, 0x8A]) + call(f("DMG")) + bytes([0x68, 0xAA, 0x60]), "stats: damage")
    c, old = at(5, "a910 8d0406 ad7006 c9f8 b007 186906", "stats: refill")
    c += 5                                          # (the refill step after its sound)
    old = old[5:]
    R.patch(rom, 5, c, old, call(f("HSTEP")) + bytes([0xD0, 0x24 - 7, 0x4C]) + (c + 0x1B).to_bytes(2, "little"),
            "stats: refill")
    R.expect(rom, R.off(5, c + 0x1B), bytes.fromhex("a9008d2e05"), "stats: the refill's end")
    c, old = at(1, "a50a8501206c74d007", "stats: a heart")
    R.patch(rom, 1, c, old, bytes([0xA5, 0x0A]) + call(f("HEART")) + b"\x60", "stats: a heart")
    c, old = at(1, "b95706c9f0b0ad69114cb573", "stats: a heart container")
    R.patch(rom, 1, c, old, call(f("CONT")) + b"\x60", "stats: a heart container")
    c, old = at(5, "ad6f0629f009028d6f06a9ff8d7006", "stats: a file's start")
    R.patch(rom, 5, c, old, call(f("START")), "stats: a file's start")
    c, old = at(1, "ad6f0629f0c930b00b8d6f06a9008d7006", "stats: the old man's heart")
    end = c + 0x2E
    R.expect(rom, R.off(1, end), bytes.fromhex("a908"), "stats: the old man's heart's end")
    R.patch(rom, 1, c, bytes(rom[R.off(1, c):R.off(1, end)]), call(f("TAKE")) + bytes([0x4C]) +
            end.to_bytes(2, "little"), "stats: the old man's heart")
    c, old = at(1, "a9048509a920ac5906c001f0010aa00b", "stats: the arrow's damage")
    R.patch(rom, 1, c + 4, old[4:14], bytes([0xAC, 0x59, 0x06, 0xB9]) + (ARROW_DMG - 1).to_bytes(2, "little"),
            "stats: the arrow's damage")
    # (owner 2026-12-14) Ganon's death (bank 4 $AD91: INC $034F / RTS, his own count, not the death routine's):
    # KILL for his slot (X) - the count and his XP
    gk = bytes([0x8A, 0x48, 0x8A]) + call(f("KILL")) + bytes([0x68, 0xAA, 0x60])
    at_gk = space.alloc(rom, "bank4", gk)
    c, old = at(4, "b58485 97 ee4f03 60".replace(" ", ""), "stats: Ganon's death")
    # (0.133: the RTS at $AD94 kept - the routine's other branch ends there; without it the game froze as the triforce
    # dropped, by where Ganon died)
    R.patch(rom, 4, c + 4, old[4:7], bytes([0x4C]) + at_gk.to_bytes(2, "little"), "stats: Ganon's death")
    c, old = at(7, "bd4f03c911f003ee4f03", "stats: a kill")
    R.patch(rom, 7, c, old, bytes([0x8A]) + call(f("KILL")) + bytes([0xAA]), "stats: a kill")
    # the status record: the counts' three records first (their digits' offsets moved), our rows after
    counts = bytes.fromhex("206c03210024 20ac03210024 20cc03210024 ff".replace(" ", ""))
    c, old = at(1, "20b608" + "24" * 8 + "20d608" + "24" * 8 + counts.hex(), "stats: the status record")
    R.patch(rom, 1, c, old, counts, "stats: the status record")
    c, old = at(1, "a028 b9976c 990203 88 10f7".replace(" ", ""), "stats: the record's copy")
    R.patch(rom, 1, c, old[:2], bytes.fromhex("a012"), "stats: the record's length")
    c, old = at(1, "a003ad6f06850ead7006850f20796e", "stats: the hearts' tiles")
    R.patch(rom, 1, c, old, call(f("DRAW")), "stats: the hearts' tiles")
    for old_y, new_y, ctx in ((0x1B, 0x05, "ad6d06a0" + "1b"), (0x21, 0x0B, "a0" + "21" + "ad6406"),
                              (0x27, 0x11, "ad5806a0" + "27")):
        c, o = at(1, ctx, f"stats: count {old_y:#x}")
        k = o.index(bytes([0xA0, old_y]))
        R.patch(rom, 1, c + k, bytes([0xA0, old_y]), bytes([0xA0, new_y]), "stats: a count's place")
    # -LIFE- gone from the status bar (bank 6's template)
    c, old = at(6, "6215120f0e62", "stats: -LIFE-")
    R.patch(rom, 6, c, old, b"\x24" * 6, "stats: -LIFE-")
    # the icons
    # (0.284, owner 2027-01-01) every level's palette 1 (the status bar's stats) white / red / white: the numbers
    # (colour 1) white, the labels and slash (colour 3) white; DRAW turns colour 1 red at 10% of max HP or less
    pals = bytes.fromhex("0f300012") + HUD_PAL1_OLD
    at, n = rom.find(pals), 0
    while at >= 0:
        rom[at + 4:at + 8] = HUD_PAL1
        n += 1
        at = rom.find(pals, at + 1)
    assert n >= 10, f"stats: the levels' status bar palettes ({n})"
    for k, t in enumerate(icon_tiles()):
        o = COMMON_BG + 16 * (ICON_TILE + k)
        assert all(x == 0 for x in rom[o:o + 16]), f"stats: tile {ICON_TILE + k:#x} not blank"
        rom[o:o + 16] = t
