"""Enemies' health (owner 2026-12-14), in raw units (a wood-sword hit of the original game is 16).

The game sets an enemy's health as it spawns (fixed bank $FD61: LDA $FB4E,Y (a nibble a type) / JSR $B000 (bank 4:
the nibble times 16) / STA $0485,X). The JSR goes to HP (bank 4, in at that moment): the game's value, then, for an
object type below $4B whose table entry isn't 0, that entry instead; then times the multiplier (by triforce pieces). Y kept.

The seed's values (z1rpg.build): red Octoroks 3-8 (the slow and the fast each their own roll), blue Octoroks 6-10,
red Leevers 8-12, blue Leevers 12-20, Zoras 14-25, Keese and Gels 0-5 (owner 2026-12-14: every enemy
its own roll),
Stalfos 10-14, red Goriyas 15-20,
Wallmasters 8-16, Aquamentus 30-40, red Tektites 4-9, blue Tektites 6-12, Ropes 6-15, blue Goriyas 23-30, red Darknuts 19-25, blue Darknuts 38-50, Zols 10-14, Vires 25-35, Gibdos 34-45,
Pols Voices 43-56, red Wizzrobes 29-38, blue Wizzrobes 73-95, Like Likes 51-68, Manhandla's heads 38-50,
the two-headed Gleeok's first head 60-80 and its second 60% of that (rounded).
The Gleeok's heads share one health, which the game sets itself (bank 4 $A0B5: the first head's 160; $A724, a neck
died: the next head's 96 - 60%, as the owner's): for the two-headed one ($43) those two take the seed's, times the
area's multiplier; the other Gleeoks keep the game's.
Then every enemy's health (types below $4B; $F0 and up kept) times the multiplier (owner 2026-12-14: by Link's
triforce pieces - stats.DUNGEON_MULT, OVERWORLD_MULT), halved till it fits a byte (at most 255); Link's hits on that
enemy are halved as often (rounded), so its health counts in full (WRAM $7C59, run with bank 4 in: DH).
Every other enemy keeps the original game's health for now.
"""
from . import rom as R, space
from .asm import Asm
from .stats import TMP2

TYPES = 0x4B
RED_SLOW, RED_FAST, BLUE_SLOW, BLUE_FAST = 0x07, 0x08, 0x09, 0x0A
BLUE_LEEVER, RED_LEEVER = 0x0F, 0x10
ZORA = 0x11
KEESE = (0x1B, 0x1C, 0x1D)
GELS = (0x14, 0x15)
STALFOS, RED_GORIYA, BLUE_GORIYA = 0x2A, 0x06, 0x05
RED_DARKNUT, BLUE_DARKNUT = 0x0B, 0x0C
VIRE, ZOL = 0x12, 0x13
GIBDO, POLS = 0x30, 0x16
# (0.201, owner 2026-12-21) $23 is the blue Wizzrobe, $24 the red (the game's health nibbles 10 and 4 - ZORA's names
# have them the other way: the blue ones fell faster)
RED_WIZZROBE, BLUE_WIZZROBE, LIKE_LIKE = 0x24, 0x23, 0x17
WALLMASTER, AQUAMENTUS, MANHANDLA = 0x27, 0x3D, 0x3C
LITTLE_DIGDOGGER = 0x18                 # (the recorder's split: the Digdogger's real fight)
RED_GOHMA, BLUE_GOHMA = 0x34, 0x33
GANON = 0x3E
GANON_MULT = 10                         # (0.162) Ganon's health: x5 whatever the triforce pieces (the multiplier in halves)
DODONGO1, DODONGO2 = 0x31, 0x32
MOLDORM, RED_LANMOLA, BLUE_LANMOLA = 0x41, 0x3A, 0x3B
BLUE_LYNEL, RED_LYNEL, BLUE_MOBLIN, RED_MOBLIN = 0x01, 0x02, 0x03, 0x04
PEAHAT, ARMOS, GHINI, FLYING_GHINI = 0x1A, 0x1E, 0x21, 0x22
PATRA1, PATRA2, EYES1, EYES2 = 0x47, 0x48, 0x25, 0x26    # (Patra's two kinds and their small eyes)
GLEEOK2 = 0x43                          # (the two-headed Gleeok)
GLEEOKS = (0x42, 0x43, 0x44, 0x45)      # (1-4 heads)
BLUE_TEKTITE, RED_TEKTITE, ROPE = 0x0D, 0x0E, 0x28
NAMES = {RED_SLOW: "red Octorok (slow)", RED_FAST: "red Octorok (fast)",
         BLUE_SLOW: "blue Octorok (slow)", BLUE_FAST: "blue Octorok (fast)",
         RED_LEEVER: "red Leever", BLUE_LEEVER: "blue Leever", ZORA: "Zora", 0x1B: "Keese ($1B)", 0x1C: "Keese ($1C)", 0x1D: "Keese ($1D)", 0x14: "Gel ($14)", 0x15: "Gel ($15)", STALFOS: "Stalfos", RED_GORIYA: "red Goriya",
         WALLMASTER: "Wallmaster", AQUAMENTUS: "Aquamentus", RED_TEKTITE: "red Tektite", BLUE_TEKTITE: "blue Tektite",
         ROPE: "Rope", BLUE_GORIYA: "blue Goriya", RED_DARKNUT: "red Darknut", BLUE_DARKNUT: "blue Darknut", ZOL: "Zol", VIRE: "Vire", GIBDO: "Gibdo", POLS: "Pols Voice",
         RED_WIZZROBE: "red Wizzrobe", BLUE_WIZZROBE: "blue Wizzrobe", LIKE_LIKE: "Like Like",
         MANHANDLA: "Manhandla (each head)",
         LITTLE_DIGDOGGER: "little Digdogger (each)", RED_GOHMA: "red Gohma", BLUE_GOHMA: "blue Gohma",
         PATRA1: "Patra ($47)", PATRA2: "Patra ($48)", EYES1: "Patra ($47)'s small eyes (each)",
         EYES2: "Patra ($48)'s small eyes (each)", GANON: "Ganon", DODONGO1: "Dodongo ($31)", DODONGO2: "Dodongo ($32)",
         MOLDORM: "Moldorm (each segment)", RED_LANMOLA: "red Lanmola (each segment)",
         BLUE_LANMOLA: "blue Lanmola (each segment)", RED_MOBLIN: "red Moblin", BLUE_MOBLIN: "blue Moblin",
         RED_LYNEL: "red Lynel", BLUE_LYNEL: "blue Lynel", PEAHAT: "Peahat", ARMOS: "Armos", GHINI: "Ghini",
         FLYING_GHINI: "Ghini (from a grave)",
         0x42: "one-headed Gleeok", GLEEOK2: "two-headed Gleeok (first head; each after 60%)",
         0x44: "three-headed Gleeok (first head; each after 60%)", 0x45: "four-headed Gleeok (first head; each after 60%)"}


def roll(rng) -> dict:
    """The seed's health values: {object type: health}."""
    h = {RED_SLOW: rng.randint(3, 8), RED_FAST: rng.randint(3, 8),
         BLUE_SLOW: rng.randint(6, 10), BLUE_FAST: rng.randint(6, 10)}
    h[RED_LEEVER] = rng.randint(8, 12)                  # (owner 2026-12-14)
    h[BLUE_LEEVER] = rng.randint(12, 20)
    h[ZORA] = rng.randint(14, 25)
    for t in KEESE + GELS:                              # (owner 2026-12-14: Gels as the Keese; each its own roll)
        h[t] = rng.randint(0, 5)
    h[STALFOS] = rng.randint(10, 14)
    h[RED_GORIYA] = rng.randint(15, 20)
    h[WALLMASTER] = rng.randint(8, 16)
    h[AQUAMENTUS] = rng.randint(30, 40)
    h[RED_TEKTITE] = rng.randint(4, 9)                  # (owner 2026-12-14)
    h[ROPE] = rng.randint(6, 15)
    h[BLUE_TEKTITE] = rng.randint(6, 12)
    h[BLUE_GORIYA] = rng.randint(23, 30)                # (owner 2026-12-14: the red's 15-20 x 1.5)
    h[RED_DARKNUT] = rng.randint(19, 25)                # (owner 2026-12-14: the red Goriya's x 1.25)
    h[BLUE_DARKNUT] = rng.randint(38, 50)               # (owner 2026-12-14: the red Darknut's x 2)
    h[ZOL] = rng.randint(10, 14)                        # (owner 2026-12-14: the Stalfos', its own roll)
    h[VIRE] = rng.randint(25, 35)                       # (owner 2026-12-14: the Stalfos' x 2.5)
    h[GIBDO] = rng.randint(34, 45)                      # (owner 2026-12-14: the blue Darknut's x 0.9)
    h[POLS] = rng.randint(43, 56)                       # (owner 2026-12-14: the Gibdo's x 1.25)
    h[RED_WIZZROBE] = rng.randint(29, 38)               # (owner 2026-12-14: the red Darknut's x 1.5)
    h[BLUE_WIZZROBE] = rng.randint(73, 95)              # (owner 2026-12-14: the red Wizzrobe's x 2.5)
    h[LIKE_LIKE] = rng.randint(51, 68)                  # (owner 2026-12-14: the Gibdo's x 1.5)
    h[MANHANDLA] = rng.randint(38, 50)                 # (owner 2026-12-14: each head Aquamentus' x 1.25)
    h[LITTLE_DIGDOGGER] = rng.randint(60, 80)          # (owner 2026-12-14: Aquamentus' x 2)
    h[RED_GOHMA] = rng.randint(20, 40)                  # (owner 2026-12-14)
    h[BLUE_GOHMA] = rng.randint(60, 120)                # (owner 2026-12-14: the red's x 3, its own roll)
    for t in (EYES1, EYES2):                            # (owner 2026-12-14: Aquamentus' range)
        h[t] = rng.randint(30, 40)
    for t in (PATRA1, PATRA2):                          # (owner 2026-12-14: twice that)
        h[t] = rng.randint(60, 80)
    for t in (DODONGO1, DODONGO2):                      # (owner 2026-12-14)
        h[t] = rng.randint(40, 60)
    h[MOLDORM] = rng.randint(15, 20)                   # (owner 2026-12-14: the red Goriya's)
    h[RED_LANMOLA] = rng.randint(19, 25)               # (owner 2026-12-14: Moldorm's x 1.25)
    h[BLUE_LANMOLA] = rng.randint(33, 44)              # (owner 2026-12-14: the red Lanmola's x 1.75)
    h[RED_MOBLIN] = rng.randint(11, 15)                 # (owner 2026-12-14: the red Darknut's x 0.6)
    h[BLUE_MOBLIN] = rng.randint(18, 24)                # (the blue Goriya's x 0.8)
    h[RED_LYNEL] = rng.randint(27, 35)                  # (the red Darknut's x 1.4)
    h[BLUE_LYNEL] = rng.randint(49, 63)                 # (the red Lynel's x 1.8)
    h[PEAHAT] = rng.randint(17, 23)                     # (the red Moblin's x 1.5)
    h[GHINI] = rng.randint(66, 86)                      # (the blue Wizzrobe's x 0.9)
    h[FLYING_GHINI] = rng.randint(66, 86)
    h[ARMOS] = rng.randint(15, 21)                      # (the red Moblin's x 1.4)
    # (0.162, owner 2026-12-18) Ganon's health 500-999, no triforce multiplier: kept as a fifth, times GANON_MULT
    h[GANON] = min(199, round(rng.randint(500, 999) / 5))
    for t in GLEEOKS:                                   # (owner 2026-12-14: the first head Aquamentus' x 2)
        h[t] = rng.randint(60, 80)
    return h


STUBS = {}                              # (z1rpg.banksafe)


WIZ_MASK_AT = 0xA040                    # bank 4: a Wizzrobe's invincibility mask (LDA #$F6 / STA $04B2,X)


def apply(rom: bytearray, health: dict) -> None:
    from .stats import AREA_MULT, NUML, NUMH, HP_TABLE, mult_code, BOMB_DMG
    from .stick import TIER
    # (owner 2026-12-14) the Rope's start set its health again (bank 4 $92C2: LDA #$10 / STA $0485,X; $40 in the
    # second quest, which Z1RPG has not): it keeps the spawn's
    c = R.find(rom, 4, bytes.fromhex("a9109d8504a416b92d06"), "enemies: the Rope's health")
    R.patch(rom, 4, c, bytes.fromhex("a9109d8504"), b"", "enemies: the Rope's health")
    # (owner 2026-12-15) Wizzrobes: the rods' shots ($10) get past their mask now ($F6 -> $E6; the stab's $01 did
    # already); ELEM takes the Fire Rod's hits off
    R.patch(rom, 4, WIZ_MASK_AT, bytes.fromhex("a9f69db204"), bytes.fromhex("a9e69db204"), "enemies: the Wizzrobes' mask")
    table = [0] * TYPES
    for t, hp in health.items():
        assert 0 < t < TYPES and 0 <= hp <= 255
        table[t] = hp                   # (0: the game's value - the Keese's is 0 too)
    a = Asm(space.next_free(rom, "bank4"))
    # MUL16 (A: a health, at most 255): NUMH:NUML = A * the multiplier (MULT) / 2, rounded (owner 2026-12-14); Y lost
    # (0.162) Ganon (Y his type, or MUL16G): his own multiplier, not the triforce pieces'
    a.label("mul16").abs(0x8D, TMP2).b(0xC0, GANON).br(0xD0, "m_n").b(0xA9, GANON_MULT).br(0xD0, "m_g")
    a.label("mul16g").abs(0x8D, TMP2).b(0xA9, GANON_MULT).br(0xD0, "m_g")
    a.label("m_n").abs(0x20, "mult")
    a.label("m_g").abs(0x8D, NUMH).b(0xA9, 0x00).abs(0x8D, NUML).b(0xA0, 0x08)          # NUMH: m; A:NUML product
    a.label("ml").abs(0x0E, NUML).b(0x2A).abs(0x0E, NUMH).br(0x90, "mn")
    a.b(0x48).abs(0xAD, NUML).b(0x18).abs(0x6D, TMP2).abs(0x8D, NUML).b(0x68, 0x69, 0x00)
    a.label("mn").b(0x88).br(0xD0, "ml")
    a.abs(0x8D, NUMH).abs(0xEE, NUML).br(0xD0, "m1").abs(0xEE, NUMH)
    a.label("m1").abs(0x4E, NUMH).abs(0x6E, NUML).b(0x60)
    # SHR: NUMH:NUML halved till it fits a byte (owner 2026-12-14: the rest of the health is taken off Link's hits);
    # A the byte, Y the halvings
    a.label("shr").b(0xA0, 0x00)
    a.label("sl").abs(0xAD, NUMH).br(0xF0, "sd").abs(0x4E, NUMH).abs(0x6E, NUML).b(0xC8).br(0xD0, "sl")
    # (0.162) a health of $F0 or more (the game's own marks) halved once more, Link's hits as often
    a.label("sd").abs(0xAD, NUML).b(0xC9, 0xF0).br(0x90, "sr").b(0x4A).abs(0x8D, NUML).b(0xC8)
    a.label("sr").b(0x60)
    # HP (a spawn): the type's health (the seed's, else the game's) times the multiplier (by triforce pieces), halved till it fits
    # ($F0+ kept; types $4B+ the game's)
    from . import newenemies as NE
    tbl = (lambda: a.abs(0x20, NE.LABELS["tget"])) if NE.on() else (lambda: a.abs(0xB9, "tbl"))
    a.label("hp").abs(0x20, 0xB000).abs(0x8D, TMP2).b(0x48, 0x98, 0x48, 0xA4, 0x00)
    if NE.on():                         # (the test branch: the new kinds' inits - z1rpg.newenemies' NINIT)
        a.abs(0x20, NE.LABELS["ninit"])
    a.b(0xC0, TYPES).br(0xB0, "done")
    tbl()
    a.br(0xD0, "b1").abs(0xAD, TMP2)
    a.label("b1").abs(0x8D, TMP2).b(0xC9, 0xF0).br(0xB0, "done").abs(0x20, "mul16").abs(0x20, "shr").abs(0x8D, TMP2)
    a.label("done").b(0x68, 0xA8, 0x68).abs(0xAD, TMP2).b(0x60)
    # DH (WRAM $7C59, a monster hurt; X its slot, $07 the hit): the hit halved as often as the type's health was
    # (rounded; 0 stays 0), then the game's LDA $0485,X / CMP $07. A Gleeok's parts (type 0) count as slot 1's type.
    # KFOR (X a slot): A the health its type spawns with here (as HP makes it), Y the halvings; Y 0 / A $FF for a
    # type HP leaves alone. A Gleeok's parts (type 0) count as slot 1's type.
    a.label("kfor").abs(0xBC, 0x034F).br(0xD0, "dt").abs(0xAC, 0x0350)
    a.label("dt").b(0xC0, TYPES).br(0xB0, "kn")
    tbl()
    a.br(0xD0, "d1")
    a.b(0x98, 0x4A, 0xA8).abs(0xB9, HP_TABLE).abs(0x8D, TMP2).abs(0xBD, 0x034F).br(0xD0, "dt2").abs(0xAD, 0x0350)
    a.label("dt2").b(0x29, 0x01).br(0xD0, "dlo").abs(0xAD, TMP2).b(0x4A, 0x4A, 0x4A, 0x4A).abs(0x8D, TMP2)
    a.label("dlo").abs(0xAD, TMP2).b(0x29, 0x0F, 0x0A, 0x0A, 0x0A, 0x0A)
    a.label("d1").b(0xC9, 0xF0).br(0xB0, "kn").abs(0x20, "mul16").abs(0x4C, "shr")
    a.label("kn").b(0xA0, 0x00, 0xA9, 0xFF, 0x60)
    # DH (WRAM $7C59, a monster hurt; X its slot, $07 the hit): the hit halved as often as the type's health was
    # (rounded; 0 stays 0), then the game's LDA $0485,X / CMP $07. A Dodongo's hit is at most its health (owner
    # 2026-12-14: a deadly stab - it can only be stabbed stunned - sets the bomb drop, $50 / $51 $0A, as the game's
    # stab death does).
    from .stick import LEECHF, LEECHD
    from .stats import CRITF
    a.label("dh").b(0x98, 0x48, 0xA9, 0x00).abs(0x8D, CRITF).abs(0x20, "elem").abs(0x20, "crit").b(0xA5, 0x07).abs(0x8D, LEECHD)
    a.abs(0x20, "kfor").b(0xC0, 0x00).br(0xF0, "dn")
    a.label("ds").b(0x46, 0x07).br(0x90, "dc").b(0xE6, 0x07)
    a.label("dc").b(0x88).br(0xD0, "ds")
    a.label("dn").abs(0xBD, 0x034F).b(0xC9, DODONGO1).br(0xF0, "dd").b(0xC9, DODONGO2).br(0xD0, "dn2")
    a.label("dd").b(0xA5, 0x07).abs(0xDD, 0x0485).br(0x90, "dn2")
    a.b(0xA9, 0x0A, 0x85, 0x50, 0x85, 0x51)                      # (a deadly stab: the bomb drop, as the game's stab death)
    # (owner 2026-12-15) a sword's hit (the weapon's slot $0D) with the blood sword's swing armed: LEECH heals
    # (0.163, owner 2026-12-18) and the hit a critical one (CRITF)
    a.label("dn2").b(0x68, 0xA8, 0xC0, 0x0D).br(0xD0, "dn3").abs(0xAD, LEECHF).br(0xF0, "dn3").abs(0xAD, CRITF).br(0xF0, "dn3")
    from .gate import GATE
    from .stats import ROUTINES
    a.b(0x98, 0x48, 0x8A, 0x48).abs(0xAD, LEECHD).b(0xA2, ROUTINES.index("LEECH")).abs(0x20, GATE)
    a.b(0x68, 0xAA, 0x68, 0xA8)
    a.label("dn3").abs(0xBD, 0x0485).b(0xC5, 0x07, 0x60)
    # ELEM (owner 2026-12-15; DH's start: X the monster, Y the weapon's slot, $09 its kind - $10 a rod's shot, $20 a
    # flame, $08 a bomb, $04 an arrow, $01 a sword's or a rod's stab - slot $12 the rod's): the rods' elements on $07
    #   Fire Rod shot  x2 on FIRE_WEAK and Manhandla (FIRE_SHOT)       Ice Rod shot  0 on FIRE_WEAK; x2 on ICE_WEAK
    #   Ice Rod stab   x2 on ICE_WEAK                                    Fire Rod (shot, stab)  0 on Wizzrobes
    # (owner 2026-12-15: of the rods only the Ice Rod hurts Wizzrobes; swords and bombs as before)
    from .stick import WSEL
    from .abilities import FIRE_WEAK, FIRE_SHOT, ICE_WEAK, WIZZROBES

    def member(label, types, dark=False):
        a.label(label).abs(0xBD, 0x034F)
        for t in types:
            a.b(0xC9, t).br(0xF0, label + "_y")
        if dark and NE.on():            # (the test branch: a dark Octorok fire weak - z1rpg.newenemies)
            a.b(0xC9, NE.OCT_SLOW).br(0xF0, label + "_d").b(0xC9, NE.OCT_FAST).br(0xD0, label + "_n")
            a.label(label + "_d").abs(0xAD, NE.DARKF).br(0xD0, label + "_y")
            a.label(label + "_n")
        a.b(0x18, 0x60)
        a.label(label + "_y").b(0x38, 0x60)
    a.label("elem").b(0xA5, 0x09, 0xC9, 0x10).br(0xF0, "el_sh").b(0xC0, 0x12).br(0xF0, "el_st").b(0x60)
    a.label("el_wz").abs(0x20, "is_wz").br(0xB0, "el_0").b(0x60)
    a.label("el_st").abs(0xAD, WSEL).b(0xC9, 0x01).br(0xD0, "el_wz")
    a.label("el_iw").abs(0x20, "is_iw").br(0xB0, "el_2").b(0x60)
    a.label("el_sh").abs(0xAD, WSEL).b(0xC9, 0x01).br(0xD0, "el_fs")
    a.abs(0x20, "is_fw").br(0xB0, "el_0").abs(0x4C, "el_iw")
    a.label("el_fs").abs(0x20, "is_fs").br(0xB0, "el_2").abs(0x4C, "el_wz")
    a.label("el_0").b(0xA9, 0x00, 0x85, 0x07, 0x60)
    a.label("el_2").b(0x06, 0x07).br(0x90, "el_r").b(0xA9, 0xFF, 0x85, 0x07)
    a.label("el_r").b(0x60)
    member("is_wz", WIZZROBES)
    member("is_iw", ICE_WEAK)
    member("is_fw", FIRE_WEAK, True)
    member("is_fs", FIRE_SHOT, True)
    # ---- luck (owner 2026-12-16; z1rpg.luck)
    # LUCKE: A = the luck in effect: LUCK, + LETTER_LUCK while the letter is held ($0666 bit 0), at most 255
    from .luck import LUCK, LTMP, LTMP2, LETTER_LUCK, DROP_PER_LUCK
    a.label("lucke").abs(0xAD, 0x0666).b(0x29, 0x01).br(0xF0, "le0").b(0xA9, LETTER_LUCK)
    a.label("le0").b(0x18).abs(0x6D, LUCK).br(0x90, "le1").b(0xA9, 0xFF)
    a.label("le1").b(0x60)
    # CRIT (DH's, after ELEM; Y the weapon's slot, $09 its kind): a sword's stab (slot $0D) or a rod's (slot $12,
    # kind $01) is a critical hit - $07 doubled, at most 255 - when a random byte is below the luck x 2.5
    a.label("crit").b(0xC0, 0x0D).br(0xF0, "cr_y").b(0xC0, 0x12).br(0xD0, "cr_r").b(0xA5, 0x09, 0xC9, 0x01)
    a.br(0xD0, "cr_r")
    a.label("cr_y").b(0xA5, 0x07).br(0xF0, "cr_r").abs(0x20, "lucke").abs(0x8D, LTMP).b(0x4A, 0x18).abs(0x6D, LTMP)
    a.br(0xB0, "cr_c").abs(0x6D, LTMP).br(0xB0, "cr_c").abs(0x8D, LTMP)
    a.b(0xA5, 0x18, 0x45, 0x15).abs(0xCD, LTMP).br(0xB0, "cr_r")
    a.label("cr_c").abs(0xEE, CRITF).b(0x06, 0x07).br(0x90, "cr_r").b(0xA9, 0xFF, 0x85, 0x07)
    a.label("cr_r").b(0x60)
    # LUCKD (bank 4 $B0DF, the drop roll: A the random byte, Y the drop class; was CMP $B03E,Y - carry set, no
    # drop): the class's chance + the luck x DROP_PER_LUCK, at most 255
    a.label("luckd").abs(0x8D, LTMP2).abs(0x20, "lucke")
    for _ in range(DROP_PER_LUCK.bit_length() - 1):
        a.b(0x0A).br(0x90, f"ld_{_}").b(0xA9, 0xFF)
        a.label(f"ld_{_}")
    a.b(0x18).abs(0x79, 0xB03E).br(0x90, "ld_c").b(0xA9, 0xFF)
    a.label("ld_c").abs(0x8D, LTMP).abs(0xAD, LTMP2).abs(0xCD, LTMP).b(0x60)
    # SEG (bank 4 $94C4 Moldorm's, $AA34 a Lanmola's: a segment hit to 0 comes back - the worm loses its last one
    # instead - with the game's $20): the type's health, as HP gives it (owner 2026-12-14)
    a.label("seg").b(0x98, 0x48).abs(0x20, "kfor").abs(0x9D, 0x0485).b(0x68, 0xA8, 0x60)
    # ---- Dodongo (owner 2026-12-14): real health; Link's sword (not the sticks) hurts it only stunned
    # DEAT (bank 4 $992C, a bomb eaten - the bloat's start): the bomb's damage doubled (0.281, owner 2026-12-30; at
    # most 255) (WRAM BOMB_DMG, halved as its health was) off its health; 0: the bloat's bomb count 2 (it dies, the game's second-bomb death), else 0 (it recovers)
    a.label("deat").b(0x98, 0x48).abs(0x20, "kfor").abs(0xAD, BOMB_DMG).b(0x0A).br(0x90, "de_x").b(0xA9, 0xFF)
    a.label("de_x").b(0xC0, 0x00).br(0xF0, "de_s")
    a.label("de_l").b(0x4A, 0x69, 0x00, 0x88).br(0xD0, "de_l")
    a.label("de_s").abs(0x8D, TMP2).abs(0xBD, 0x0485).b(0x38).abs(0xED, TMP2).br(0x90, "de_d").br(0xF0, "de_d")
    a.abs(0x9D, 0x0485).b(0xA9, 0x00).br(0xF0, "de_c")
    a.label("de_d").b(0xA9, 0x00).abs(0x9D, 0x0485).b(0xA9, 0x02)
    a.label("de_c").abs(0x9D, 0x0437).b(0x68, 0xA8, 0x60)
    # DSTUN (bank 4 $99F6, a bomb's blast on it: the game's stun, state 2): its health at most a quarter of what it
    # spawned with (at least 1)
    a.label("dstun").b(0xA9, 0x02, 0x95, 0xAC, 0x98, 0x48).abs(0x20, "kfor").b(0x4A, 0x4A).br(0xD0, "dsq").b(0xA9, 0x01)
    a.label("dsq").abs(0xDD, 0x0485).br(0xB0, "dsr").abs(0x9D, 0x0485)
    a.label("dsr").b(0x68, 0xA8, 0x60)
    # DSW (bank 4 $99A0, stunned: the sword's hit check): none with a stick (tier 0, 1)
    a.label("dsw").abs(0xAD, TIER).b(0xC9, 0x02).br(0x90, "dsw_r").b(0xA0, 0x0D).abs(0x4C, 0x7D29)
    a.label("dsw_r").b(0x60)
    # DK (bank 4 $9980, struck while stunned): the game's stab death - and its bomb drop ($50 / $51 $0A) - only once
    # its health is 0
    a.label("dk").abs(0xBD, 0x0485).br(0xD0, "dk_r").abs(0x20, 0x9952).b(0xA9, 0x0A, 0x85, 0x50, 0x85, 0x51)
    a.label("dk_r").b(0x60)
    # the Gleeoks' heads (owner 2026-12-14; types $42-$45, 1-4 heads, each its own roll): the first head the seed's,
    # each after it 60% of that; per multiplier as HP would make them (the later heads halved as often as the first)
    g1t, g2t = [], []
    for t in GLEEOKS:
        h1 = health.get(t, 0xA0 // 16)
        for m in range(max(AREA_MULT) + 1):             # (by the multiplier, in halves)
            s1, k = (h1 * m + 1) // 2, 0
            while s1 > 255:
                s1, k = s1 >> 1, k + 1
            g1t.append(s1)
            g2t.append(min(255, ((round(h1 * 0.6) * m + 1) // 2) >> k))
    n = max(AREA_MULT) + 1
    for lab, game, sta in (("g1", 0xA0, 0x0486), ("g2", 0x60, 0x0485)):
        a.label(lab).b(0x98, 0x48).abs(0xAD, 0x0350).b(0x38, 0xE9, GLEEOKS[0], 0xC9, len(GLEEOKS)).br(0xB0, lab + "g")
        a.b(0xA8).abs(0xB9, "goff").b(0x48).abs(0x20, "mult").abs(0x8D, TMP2).b(0x68, 0x18).abs(0x6D, TMP2).b(0xA8)
        a.abs(0xB9, lab + "t").abs(0x8D, TMP2).b(0x68, 0xA8).abs(0xAD, TMP2)
        if NE.on():                     # (the test branch: the frost Gleeok's heads x 1.25, at most 255)
            a.abs(0xAC, NE.GLF).br(0xF0, lab + "s").b(0x4A, 0x4A, 0x18).abs(0x6D, TMP2).br(0x90, lab + "s").b(0xA9, 0xFF)
        a.abs(0x4C, lab + "s")
        a.label(lab + "g").b(0x68, 0xA8, 0xA9, game)
        a.label(lab + "s").abs(0x9D, sta).b(0x60)
    a.label("goff").b(*[k * n for k in range(len(GLEEOKS))])
    # GR (bank 4 $AF16: Ganon's health again, $F0, each time the sword brings it to 0 - he turns brown): the seed's,
    # as HP makes it (owner 2026-12-14)
    a.label("gr").b(0x98, 0x48, 0xA9, health.get(GANON, 0xF0)).abs(0x20, "mul16g").abs(0x20, "shr")
    a.abs(0x9D, 0x0485).b(0x68, 0xA8, 0x60)
    a.label("g1t").b(*g1t)
    a.label("g2t").b(*g2t)
    a.label("tbl").b(*table)
    mult_code(a)
    code = a.final()
    assert space.alloc(rom, "bank4", code) == a.org
    if NE.on():                         # (z1rpg.newenemies' TGET reads this table)
        R.patch(rom, 4, NE.LABELS["tget_tbl"], b"\x00\x00", a.labels["tbl"].to_bytes(2, "little"), "enemies: TGET's table")
    for lab, at, old in (("g1", 0xA0B5, "a9a09d8604"), ("g2", 0xA724, "a9609d8504")):
        R.patch(rom, 4, at, bytes.fromhex(old), bytes([0x20]) + a.labels[lab].to_bytes(2, "little") + b"\xEA\xEA",
                "enemies: the Gleeok's heads' health")
    R.patch(rom, 4, 0xAF16, bytes.fromhex("a9f09d8504"), bytes([0x20]) + a.labels["gr"].to_bytes(2, "little"),
            "enemies: Ganon's health again")
    for at in (0x94C4, 0xAA34):
        R.patch(rom, 4, at, bytes.fromhex("a9209d8504"), bytes([0x20]) + a.labels["seg"].to_bytes(2, "little"),
                "enemies: a worm's segment back")
    for at, old_, lab in ((0x992C, "bd37041869019d3704", "deat"), (0x99F6, "a90295ac", "dstun"),
                          (0x99A0, "a00d4c297d", "dsw"), (0x9980, "205299a90a85508551", "dk")):
        op = 0x4C if lab == "dsw" else 0x20
        R.patch(rom, 4, at, bytes.fromhex(old_), bytes([op]) + a.labels[lab].to_bytes(2, "little"),
                f"enemies: the Dodongo's {lab}")
    # (owner 2026-12-16) the drop roll with the luck: JSR LUCKD for CMP $B03E,Y
    c = R.find(rom, 4, bytes.fromhex("b518d93eb0b011"), "enemies: the drop roll")
    R.patch(rom, 4, c + 2, bytes.fromhex("d93eb0"), bytes([0x20]) + a.labels["luckd"].to_bytes(2, "little"),
            "enemies: the drop roll")
    # a monster hurt (WRAM $7C59, bank 1's copy; run with bank 4 in): JSR DH
    c = R.find(rom, 1, bytes.fromhex("a9028d0406bd8504c5079016"), "enemies: a monster hurt")
    STUBS["dh"] = a.labels["dh"]
    R.patch(rom, 1, c + 5, bytes.fromhex("bd8504c507"), bytes([0x20]) + a.labels["dh"].to_bytes(2, "little"),
            "enemies: a monster hurt")
    c = R.find(rom, 7, bytes.fromhex("b94efb2000b09d8504"), "enemies: the spawn's health")
    R.patch(rom, 7, c + 3, bytes.fromhex("2000b0"), bytes([0x20]) + a.labels["hp"].to_bytes(2, "little"),
            "enemies: the spawn's health")
