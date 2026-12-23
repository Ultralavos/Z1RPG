"""The stick (owner 2026-12-14): Link starts with a stick, not a sword. Damage 1 + STR; the wood sword's colors; its own
picture in the A box and its own swings, vertical and horizontal; no beam.

Weapon tiers (owner 2026-12-14; stats' byte 13, saved): 0 the stick, 1 a blue stick, 2 the wood sword, 3 the white,
4 the magical, 5 the blood sword (the magical recolored); their damage: WEAPONS (owner 2026-12-15). A new
file starts at tier 0. The rods (owner 2026-12-14, not progressive): the Ice Rod (blue; the game's wand, item $10) and
the Fire Rod (red; its item comes with the item placing) share the wand's slot; their shots do the same, base (x 2 with the book) + INT x LV / 4
(owner 2026-12-16; WAND_BASES; DRAW writes it into the shot's damage, WRAM $7CB1). B in the submenu with the rod chosen switches the rod
in use once both are owned (WSEL); its palette follows (the weapon draw's ORA #$01 for a non-sword, fixed bank $F7E6,
reads WPAL; the B box's, WRAM $72F4). The book (z1rpg.rods): the Fire Rod's shot makes the book's flame; the Ice Rod's
freezes the monster it hits and dungeon water it crosses. Link's own flames never burn him. Sword beams (owner 2026-12-14): the sword's base + INT (WRAM $7CBA/C3/C9).
Weapons are progressive (owner 2026-12-14): any sword taken (items 1-3) is the next tier, in
order; the sword slot ($0657, the game's sword level: its pictures, beams, checks) follows the tier: stick, blue
stick and wood sword 1, white 2, magical and its recolor 3 (stats' DRAW sets it). (The blue stick draws in the white sword's blue; tier 5 in the monsters' palette, 3 - owner 2026-12-15. The world has
five swords for the five upgrades: the white and magical sword caves, Level 2's room $4F, two trades.)

How (nothing new runs in play but a few writes in DRAW, every other frame):
  damage    the melee damage comes from a table in WRAM ($7D25 + the sword slot's level: $10 / $20 / $40); stats'
            DRAW writes the slot's entry as the tier's base + STR (at most 255). (The beam keeps the game's damage.)
  pictures  the item draw's tile table (WRAM $78DC: the sword's vertical tile $20, its horizontal $82) is shared by
            the swing, the A box and a sword lying in a cave. Only the swing's call (fixed bank $F803: LDY #0 /
            CPX #$0D / ... / JSR $7915) and the A box's (fixed bank $E7EB: JMP $B81C, after the A box's place is set and
            bank 5 put in) jump to
            HELPERS (save RAM $6450, copied there by every file's load: the draws must run with the caller's bank
            in, so not in bank 8), which call the game's draw as it did: while the stick is held they put
            $3B (vertical: an 8x16 sprite from the background table's $3A/$3B, common patterns, blank in both ROMs;
            drawn alone, as the sword's $20) and $1C (horizontal: the sprite table's $1C/$1D, blank in both ROMs; a
            tile below $20 is drawn twice, the second mirrored: a 16-wide straight stick) in the table for that one
            draw, then the sword's back. The cave's wood sword stays a sword.
  no beam   (owner 2026-12-14) no beam with a stick or the wood sword; from the white sword on, only at full HP:
            stats' SYNC keeps the hearts mirror's last heart below half otherwise (the beam needs it at half or more).
  the sword TakeItem's start (WRAM $7370: LDX #$08 / STX $0602) becomes JSR TAKE (a helper): a sword raises the
            tier; then the game's two instructions.
"""
from . import rom as R, space
from .asm import Asm
from .stats import COMMON_BG, STATS, _tile

TIER = STATS + 13                       # the weapon tier (saved): 0 stick, 1 blue stick, 2 wood sword, 3 white, 4 magical, 5 the magical sword recolored
# (owner 2026-12-15) each tier's damage: (melee, beam), each (base, STR in quarters, INT in quarters) - base +
# STR x s/4 + INT x i/4, rounded down once, at most 255; tiers 0-2 fire no beam
WEAPONS = (((4, 2, 0), (0, 0, 0)),      # 0 the stick: 4 + STR / 2
           ((8, 3, 0), (0, 0, 0)),      # 1 the blue stick: 8 + 3/4 STR
           ((12, 4, 0), (0, 0, 0)),     # 2 the wood sword: 12 + STR
           ((16, 5, 0), (16, 2, 2)),    # 3 the white sword: 16 + 1.25 STR; beam 16 + STR / 2 + INT / 2
           ((20, 5, 2), (20, 3, 3)),    # 4 the magical sword: 20 + 1.25 STR + INT / 2; beam 20 + .75 STR + .75 INT
           ((25, 6, 4), (25, 4, 6)))    # 5 the blood sword: 25 + 1.5 STR + INT; beam 25 + STR + 1.5 INT
BASES = tuple(w[0][0] for w in WEAPONS)  # (the tiers' melee bases; len: the tiers)
SLOTS = (1, 1, 1, 2, 3, 3)              # the game's sword level for each tier
WAND = STATS + 14                       # (owner 2026-12-14) the rods owned (saved): bit 0 the Ice Rod, bit 1 the Fire Rod
WAND_BASES = (16, 16)                   # (owner 2026-12-16) the shot's damage = base (x 2 with the book) + INT x LV / 4
ROD_STAB, ROD_MELEE = 0x7D6D, 16        # (owner 2026-12-16; WRAM: the rod's hit check's LDA #$20 operand) a stab 16 + (STR + INT) / 2
ICE_ROD_ITEM = 0x10                     # the game's wand item is the Ice Rod
FIRE_ROD_ITEM = 0x24                    # (owner 2026-12-14) the Fire Rod: an item code of its own past the game's $23
#   (drawn as the wand in red: z1rpg.quest's FD; any cave or shop can hold it - a level room's item has 5 bits: later)
WAND_SHOT = 0x7CB1                      # (WRAM) the shot's damage: LDY #$20's operand in the beam's hit check
BEAM_DMG = (0x7CBA, 0x7CC3, 0x7CC9)     # (WRAM) the sword beam's damage operands (magical / white / wood; LDY #$40 / #$20 / #$10)
WSEL = STATS + 15                       # (owner 2026-12-14) the rod in use (saved): 1 the Ice Rod, 2 the Fire Rod (B in the submenu)
from .stats import WPAL_S as WPAL       # the wand's palette for its swing now (1 blue, 2 red: the second wand)
LEECHF, LASTSW = 0x6017, 0x6018         # (save RAM, free) the blood sword's swing armed; the sword's state last seen
LEECHD = 0x6019                         # (save RAM, free) a hit's damage in full (z1rpg.enemies' DH)
SWPAL = 0x6016                          # (save RAM: file 2's name, free) the sword's palette now (DRAW's, by tier)
SW_PALS = (0, 1, 0, 1, 2, 2)            # (owner 2026-12-15) stick brown, blue stick blue, wood, white, magical; tier 5
                                        #  red too (0.139: z1rpg.blood redraws its pictures; was the monsters' 3)
WAND_ATTR = 0x72EC + 8                  # (WRAM) the inventory's palette for the wand's slot (the B box)
SPRITE_PATTERNS = 32911                 # (file) Link's and the items' sprite patterns, tile 0
MASK_TILE = 0x5B                        # (an 8x16 sprite's odd tile: the background table's $5A/$5B, z1rpg.mapcomp's third slot, freed)
V_TILE, H_TILE = 0x3B, 0x1C             # the vertical picture (background table $3A/$3B), the horizontal (sprites $1C/$1D)
SWORD_V, SWORD_H = 0x20, 0x82
TILE_TABLE = 0x78DC                     # (WRAM) the item draw's tiles: [0] vertical sword, [1] horizontal
DMG_TABLE = 0x7D25                      # (WRAM) the melee damage by the sword slot's level (+1..+3)

VERTICAL = ["...3....", "...32...", "...32...", "....3...", "...32...", "...32.3.", "...323..", "...33...",
            "...32...", "...32...", "....32..", "....32..", "...32...", "...32...", "...33...", "........"]
HORIZONTAL = ["........"] * 6 + ["........", "..32323.", ".3333333", "...3...."] + ["........"] * 6


def tiles():
    v = VERTICAL
    h = HORIZONTAL
    return _tile(v[:8]), _tile(v[8:]), _tile(h[:8]), _tile(h[8:])


def apply(rom: bytearray, g) -> None:
    vt, vb, ht, hb = tiles()
    for base, t, data in ((COMMON_BG, V_TILE - 1, vt), (COMMON_BG, V_TILE, vb),
                          (SPRITE_PATTERNS, H_TILE, ht), (SPRITE_PATTERNS, H_TILE + 1, hb)):
        o = base + 16 * t
        assert all(x == 0 for x in rom[o:o + 16]), f"stick: tile {t:#x} not blank"
        rom[o:o + 16] = data
    # (owner 2026-12-14: a stray sprite in a cellar) the game's sixteen hiding sprites (WRAM $750A's template: y $3D /
    # $DD, tile $1C - blank in the game, the stick's horizontal picture now - behind the background, x 0) take
    # MASK_TILE: the background table's $5A/$5B (common to every area; z1rpg.mapcomp's third slot, given up), blank
    o = COMMON_BG + 16 * (MASK_TILE - 1)
    assert all(x == 0 for x in rom[o:o + 32]), "stick: the hiding sprites' tiles not blank"
    c = R.find(rom, 1, bytes.fromhex("3d1c2000dd1c2000"), "stick: the hiding sprites")
    R.patch(rom, 1, c, bytes.fromhex("3d1c2000dd1c2000"), bytes([0x3D, MASK_TILE, 0x20, 0x00, 0xDD, MASK_TILE, 0x20, 0x00]),
            "stick: the hiding sprites")
    c = R.find(rom, 1, bytes.fromhex("a2088e0206c90e"), "stick: TakeItem")
    h = helpers(0)
    take = h.labels["take"]
    R.patch(rom, 1, c, bytes.fromhex("a2088e0206"), bytes([0x20]) + take.to_bytes(2, "little"),
            "stick: TakeItem")
    # the weapon draw's palette: a sword's by tier (SWPAL, DRAW's; owner 2026-12-15: tier 5 the monsters' 3) - was its
    # level - 1 - else (the wand) WPAL - was ORA #$01
    c = R.find(rom, 7, bytes.fromhex("e00df00509014cf2f7186d570638e901"), "stick: the weapon's palette")
    new = bytes([0xE0, 0x0D, 0xF0, 0x05, 0x0D, WPAL & 0xFF, WPAL >> 8, 0xD0, (c + 16) - (c + 9),
                 0x0D, SWPAL & 0xFF, SWPAL >> 8, 0xEA, 0xEA, 0xEA, 0xEA])
    R.patch(rom, 7, c, bytes.fromhex("e00df00509014cf2f7186d570638e901"), new, "stick: the weapon's palette")
    # (owner 2026-12-15) the inventory draw's magical sword picture (fixed $E77A: CMP #$02 / BNE - its palette 2 takes
    # the item $20's picture, $48): palette 2 or more (tier 5's 3 too)
    c = R.find(rom, 7, bytes.fromhex("e000d0f0c902d0eca020"), "stick: the A box's magical sword")
    R.patch(rom, 7, c + 6, bytes.fromhex("d0ec"), bytes.fromhex("90ec"), "stick: the A box's magical sword")
    # (0.140, owner 2026-12-17; was: never) Link's own flames: a candle's burns him (its base damage z1rpg.stats'
    # DMG's: z1rpg.abilities' CANDLE_SELF - the candle boost kept), the book's never: the flame's touch on Link
    # (fixed bank $F8D9: LDA $04F0 / BNE - the touch) asks a stub (wram1: any bank in) first: the game's $04F0 ORA the flame's FLAMEBK
    # byte - the book's (not 0) past the touch
    from .abilities import FLAMEBK
    from .asm import Asm as _A
    t = _A(space.next_free(rom, "wram1") - 0x3870)      # (its WRAM address)
    t.label("ft").abs(0xAD, 0x04F0).abs(0x1D, FLAMEBK - 0x10).b(0x60)      # (not 0: past the touch)
    tc = t.final()
    assert space.alloc(rom, "wram1", tc) - 0x3870 == t.org
    c = R.find(rom, 7, bytes.fromhex("adf004d03f8600"), "stick: the flame's touch on Link")
    R.patch(rom, 7, c, bytes.fromhex("adf004"), bytes([0x20, t.org & 0xFF, t.org >> 8]), "stick: the flame's touch on Link")
    # the swing's and the A box's draws: JMP to the helpers (save RAM, copied there by every file's load)
    sw = R.find(rom, 7, bytes.fromhex("a000e00df002a008201579"), "stick: the swing's draw")
    h = helpers(sw + 11)
    R.patch(rom, 7, sw, bytes.fromhex("a000e00df002a008201579"), bytes([0x4C]) + h.labels["swing"].to_bytes(2, "little"),
            "stick: the swing's draw")
    ab = R.find(rom, 7, bytes.fromhex("a91f8501a9948500a905 20acff 4c1cb8".replace(" ", "")), "stick: the A box's draw")
    R.patch(rom, 7, ab + 13, bytes.fromhex("4c1cb8"), bytes([0x4C]) + h.labels["abox"].to_bytes(2, "little"),
            "stick: the A box's draw")
    return h


HELPERS = 0x6450                        # (save RAM, free: z1rpg.save copies the helpers here at a file's load)


def helpers(back: int):
    """The swing's and the A box's draws, the stick's pictures in the table for that one draw while it is held."""
    a = Asm(HELPERS)
    a.label("swing").b(0xE0, 0x0D).br(0xD0, "h_n").abs(0x20, "set").b(0xA0, 0x00).abs(0x20, 0x7915)
    a.abs(0x20, "rest").abs(0x4C, back)
    a.label("h_n").b(0xA0, 0x08).abs(0x20, 0x7915).abs(0x4C, back)
    a.label("abox").abs(0x20, "set").abs(0x20, 0xB81C).abs(0x4C, "rest")       # (bank 5 in, as the game left it)
    # (owner 2026-12-14) the blue stick in blue: for its draws the sword slot reads 2 (the white sword's palette)
    a.label("set").abs(0xAD, TIER).b(0xC9, 0x02).br(0xB0, "h_r").b(0xA8)
    a.b(0xA9, V_TILE).abs(0x8D, TILE_TABLE).b(0xA9, H_TILE).abs(0x8D, TILE_TABLE + 1)
    a.b(0x88).br(0xD0, "h_r").b(0xA9, 0x02).abs(0x8D, 0x0657)
    a.label("h_r").b(0x60)
    a.label("rest").b(0xA9, SWORD_V).abs(0x8D, TILE_TABLE).b(0xA9, SWORD_H).abs(0x8D, TILE_TABLE + 1)
    a.abs(0xAD, TIER).b(0xC9, 0x01).br(0xD0, "h_r").abs(0x8D, 0x0657).b(0x60)
    # TAKE: any sword (items 1-3) is the next weapon (progressive: the tier + 1, at most 5); A kept; the game's two
    # (owner 2026-12-14) the rods: the game's wand (item $10) the Ice Rod; FIRE_ROD_ITEM the Fire Rod (TakeItem takes
    # it as the wand: z1rpg.quest's TK), the rod's bit its own
    from .stats import ROUTINES as _RT
    from .gate import GATE as _GT
    from . import gambit_rpg as _GR
    if _GR.CUR:                                 # (the test branch: z1rpg.gambit_rpg - bank 8's GTR first: an item at
        from .stats import ROUTINES             #  its top, the rods' bits and the sword's tier; then a boost, PG)
        from .gate import GATE
        a.label("take").b(0xA2, _RT.index("GTR")).abs(0x20, _GT).b(0x48, 0xC9, 0x25).br(0x90, "t_x")
        a.b(0xC9, 0x41).br(0xB0, "t_x").b(0xA2, ROUTINES.index("BOOST")).abs(0x20, GATE)
        a.label("t_x").b(0x68, 0xA2, ROUTINES.index("PG")).abs(0x20, GATE).b(0xA2, 0x08).abs(0x8E, 0x0602).b(0x60)
        return _helpers_tail(a)
    a.label("take").b(0x48, 0xC9, FIRE_ROD_ITEM).br(0xD0, "t_w").b(0xA2, 0x02).br(0xD0, "t_i")
    a.label("t_w").b(0xC9, ICE_ROD_ITEM).br(0xD0, "t_b").b(0xA2, 0x01)
    a.label("t_i").b(0x8A).abs(0x0D, WAND).abs(0x8D, WAND).abs(0xAD, WSEL).br(0xD0, "t_x")      # the rod owned
    a.abs(0x8E, WSEL).br(0xD0, "t_x")                                                    # (in use if none was)
    # (owner 2026-12-14) a stat boost ($25-$29, z1rpg.statmen): bank 8's BOOST
    from .stats import ROUTINES
    from .gate import GATE
    a.label("t_b").b(0xC9, 0x25).br(0x90, "t_s").b(0xC9, 0x41).br(0xB0, "t_x")             # (to $40: the horseshoe)
    a.b(0xA2, ROUTINES.index("BOOST")).abs(0x20, GATE).abs(0x4C, "t_x")
    a.label("t_s").b(0xC9, 0x04).br(0xB0, "t_x").b(0xC9, 0x01).br(0x90, "t_x")
    a.abs(0xAD, TIER).b(0xC9, len(BASES) - 1).br(0xB0, "t_x").abs(0xEE, TIER)
    # (owner 2026-12-14) a ring or a boomerang: the next one (bank 8's PG)
    a.label("t_x").b(0x68, 0xA2, ROUTINES.index("PG")).abs(0x20, GATE).b(0xA2, 0x08).abs(0x8E, 0x0602).b(0x60)
    return _helpers_tail(a)


def _helpers_tail(a):
    from .stats import MP, WAND_MP
    # (z1rpg.mapcomp's notes) MPCK: a rod's shot (fixed bank $F823: LDA #$04 / STA $0604, its sound) costs WAND_MP; without it no shot
    # (owner 2026-12-15: z1rpg.upgrade's wand - its UDRAW zeroes the two WAND_MP operands, MPCK + 4 and + 8)
    a.label("MPCK").abs(0xAD, MP).b(0xC9, WAND_MP).br(0x90, "mp_n").b(0xE9, WAND_MP).abs(0x8D, MP)
    a.label("mp_f").b(0xA9, 0x04).abs(0x8D, 0x0604).b(0x60)
    a.label("mp_n").b(0x68, 0x68, 0x60)
    # BPAL (z1rpg.redbomb): a bomb lying (fixed bank $F9CF: INY / STY $04 / STY $05) takes the bombs' palette
    a.label("BPAL").abs(0xAD, 0x72ED).b(0x85, 0x04, 0x85, 0x05, 0x60)
    assert a.org + len(a.final()) <= 0x650E, "stick: the save RAM helpers run past $650D (luck after)"
    return a
