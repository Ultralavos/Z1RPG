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
RED_WIZZROBE, BLUE_WIZZROBE, LIKE_LIKE = 0x23, 0x24, 0x17
WALLMASTER, AQUAMENTUS, MANHANDLA = 0x27, 0x3D, 0x3C
LITTLE_DIGDOGGER = 0x18                 # (the recorder's split: the Digdogger's real fight)
RED_GOHMA, BLUE_GOHMA = 0x34, 0x33
GANON = 0x3E
PATRA1, PATRA2, EYES1, EYES2 = 0x47, 0x48, 0x25, 0x26    # (Patra's two kinds and their small eyes)
GLEEOK2 = 0x43                          # (the two-headed Gleeok)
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
         EYES2: "Patra ($48)'s small eyes (each)", GANON: "Ganon",
         GLEEOK2: "two-headed Gleeok (first head; the second 60%)"}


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
    h[GANON] = rng.randint(100, 150)                   # (owner 2026-12-14)
    h[GLEEOK2] = rng.randint(60, 80)                   # (owner 2026-12-14: the first head Aquamentus' x 2)
    return h


def apply(rom: bytearray, health: dict) -> None:
    from .stats import AREA_MULT, NUML, NUMH, HP_TABLE, mult_code
    # (owner 2026-12-14) the Rope's start set its health again (bank 4 $92C2: LDA #$10 / STA $0485,X; $40 in the
    # second quest, which Z1RPG has not): it keeps the spawn's
    c = R.find(rom, 4, bytes.fromhex("a9109d8504a416b92d06"), "enemies: the Rope's health")
    R.patch(rom, 4, c, bytes.fromhex("a9109d8504"), b"", "enemies: the Rope's health")
    table = [0] * TYPES
    for t, hp in health.items():
        assert 0 < t < TYPES and 0 <= hp <= 255
        table[t] = hp                   # (0: the game's value - the Keese's is 0 too)
    a = Asm(space.next_free(rom, "bank4"))
    # MUL16 (A: a health, at most 255): NUMH:NUML = A * the multiplier (MULT) / 2, rounded (owner 2026-12-14); Y lost
    a.label("mul16").abs(0x8D, TMP2).abs(0x20, "mult")
    a.abs(0x8D, NUMH).b(0xA9, 0x00).abs(0x8D, NUML).b(0xA0, 0x08)          # NUMH: m; A:NUML product
    a.label("ml").abs(0x0E, NUML).b(0x2A).abs(0x0E, NUMH).br(0x90, "mn")
    a.b(0x48).abs(0xAD, NUML).b(0x18).abs(0x6D, TMP2).abs(0x8D, NUML).b(0x68, 0x69, 0x00)
    a.label("mn").b(0x88).br(0xD0, "ml")
    a.abs(0x8D, NUMH).abs(0xEE, NUML).br(0xD0, "m1").abs(0xEE, NUMH)
    a.label("m1").abs(0x4E, NUMH).abs(0x6E, NUML).b(0x60)
    # SHR: NUMH:NUML halved till it fits a byte (owner 2026-12-14: the rest of the health is taken off Link's hits);
    # A the byte, Y the halvings
    a.label("shr").b(0xA0, 0x00)
    a.label("sl").abs(0xAD, NUMH).br(0xF0, "sd").abs(0x4E, NUMH).abs(0x6E, NUML).b(0xC8).br(0xD0, "sl")
    a.label("sd").abs(0xAD, NUML).b(0x60)
    # HP (a spawn): the type's health (the seed's, else the game's) times the multiplier (by triforce pieces), halved till it fits
    # ($F0+ kept; types $4B+ the game's)
    a.label("hp").abs(0x20, 0xB000).abs(0x8D, TMP2).b(0x48, 0x98, 0x48, 0xA4, 0x00, 0xC0, TYPES).br(0xB0, "done")
    a.abs(0xB9, "tbl").br(0xD0, "b1").abs(0xAD, TMP2)
    a.label("b1").abs(0x8D, TMP2).b(0xC9, 0xF0).br(0xB0, "done").abs(0x20, "mul16").abs(0x20, "shr").abs(0x8D, TMP2)
    a.label("done").b(0x68, 0xA8, 0x68).abs(0xAD, TMP2).b(0x60)
    # DH (WRAM $7C59, a monster hurt; X its slot, $07 the hit): the hit halved as often as the type's health was
    # (rounded; 0 stays 0), then the game's LDA $0485,X / CMP $07. A Gleeok's parts (type 0) count as slot 1's type.
    a.label("dh").b(0x98, 0x48).abs(0xBC, 0x034F).br(0xD0, "dt").abs(0xAC, 0x0350)
    a.label("dt").b(0xC0, TYPES).br(0xB0, "dn").abs(0xB9, "tbl").br(0xD0, "d1")
    a.b(0x98, 0x4A, 0xA8).abs(0xB9, HP_TABLE).abs(0x8D, TMP2).abs(0xBD, 0x034F).br(0xD0, "dt2").abs(0xAD, 0x0350)
    a.label("dt2").b(0x29, 0x01).br(0xD0, "dlo").abs(0xAD, TMP2).b(0x4A, 0x4A, 0x4A, 0x4A).abs(0x8D, TMP2)
    a.label("dlo").abs(0xAD, TMP2).b(0x29, 0x0F, 0x0A, 0x0A, 0x0A, 0x0A)
    a.label("d1").b(0xC9, 0xF0).br(0xB0, "dn").abs(0x20, "mul16").abs(0x20, "shr").b(0xC0, 0x00).br(0xF0, "dn")
    a.label("ds").b(0x46, 0x07).br(0x90, "dc").b(0xE6, 0x07)
    a.label("dc").b(0x88).br(0xD0, "ds")
    a.label("dn").b(0x68, 0xA8).abs(0xBD, 0x0485).b(0xC5, 0x07, 0x60)
    # the two-headed Gleeok's heads (owner 2026-12-14): the seed's, per level as HP would make them (the second head
    # halved as often as the first)
    h1 = health.get(GLEEOK2)
    g1t, g2t = [], []
    for m in range(max(AREA_MULT) + 1):                 # (by the multiplier, in halves)
        s1, k = (h1 * m + 1) // 2, 0
        while s1 > 255:
            s1, k = s1 >> 1, k + 1
        g1t.append(s1)
        g2t.append(min(255, ((round(h1 * 0.6) * m + 1) // 2) >> k))
    for lab, game, sta in (("g1", 0xA0, 0x0486), ("g2", 0x60, 0x0485)):
        a.label(lab).abs(0xAD, 0x0350).b(0xC9, GLEEOK2).br(0xF0, lab + "y").b(0xA9, game).br(0xD0, lab + "s")
        a.label(lab + "y").b(0x98, 0x48).abs(0x20, "mult").b(0xA8).abs(0xB9, lab + "t").abs(0x8D, TMP2).b(0x68, 0xA8)
        a.abs(0xAD, TMP2)
        a.label(lab + "s").abs(0x9D, sta).b(0x60)
    # GR (bank 4 $AF16: Ganon's health again, $F0, each time the sword brings it to 0 - he turns brown): the seed's,
    # as HP makes it (owner 2026-12-14)
    a.label("gr").b(0x98, 0x48, 0xA9, health.get(GANON, 0xF0)).abs(0x20, "mul16").abs(0x20, "shr")
    a.abs(0x9D, 0x0485).b(0x68, 0xA8, 0x60)
    a.label("g1t").b(*g1t)
    a.label("g2t").b(*g2t)
    a.label("tbl").b(*table)
    mult_code(a)
    code = a.final()
    assert space.alloc(rom, "bank4", code) == a.org
    for lab, at, old in (("g1", 0xA0B5, "a9a09d8604"), ("g2", 0xA724, "a9609d8504")):
        R.patch(rom, 4, at, bytes.fromhex(old), bytes([0x20]) + a.labels[lab].to_bytes(2, "little") + b"\xEA\xEA",
                "enemies: the Gleeok's heads' health")
    R.patch(rom, 4, 0xAF16, bytes.fromhex("a9f09d8504"), bytes([0x20]) + a.labels["gr"].to_bytes(2, "little"),
            "enemies: Ganon's health again")
    # a monster hurt (WRAM $7C59, bank 1's copy; run with bank 4 in): JSR DH
    c = R.find(rom, 1, bytes.fromhex("a9028d0406bd8504c5079016"), "enemies: a monster hurt")
    R.patch(rom, 1, c + 5, bytes.fromhex("bd8504c507"), bytes([0x20]) + a.labels["dh"].to_bytes(2, "little"),
            "enemies: a monster hurt")
    c = R.find(rom, 7, bytes.fromhex("b94efb2000b09d8504"), "enemies: the spawn's health")
    R.patch(rom, 7, c + 3, bytes.fromhex("2000b0"), bytes([0x20]) + a.labels["hp"].to_bytes(2, "little"),
            "enemies: the spawn's health")
