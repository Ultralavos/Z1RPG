"""The quest item slot (owner 2026-12-14): the bait's slot in the submenu ($0656 6) holds the quest items. B in the
submenu with the slot chosen switches to the next one owned (stats' QSEL; DRAW keeps it to an owned one).

  0 the bait      (the game's $065D; still thrown, still for the hungry Goriya)
  1 the letter    (the game's $0666 1; moved from the potion's slot, which now holds only potions; 2 - given to
                  the old woman - no longer shown, owner 2026-12-14)
  2-6 the broom, the necklace, the pineapple, the hibiscus, the magnifying lens (owner 2026-12-14: the trade items;
      owned: QOWN's bits 2-6, $0677 - an unused inventory byte, saved with the file, cleared for a new one. How each
      is found and traded comes with the quests.)

The game knows the letter as B item $0F (the potion's slot when there is no potion). Now $0656 stays 6 and the
helpers below (save RAM: they run with any bank in) give the game $0F where it asks for the B item and a quest item
other than the bait is in use; every one but the letter is drawn as the letter is, DRAW putting its picture and
palette in the letter's entries (WRAM: the item tile $78DC + $17, the palette $72EC + $0F) while it is in use:
  QX  the B box's item (fixed bank $E78A, the HUD; bank 5 $B726, the submenu's): LDX $0656, flags as X
  QL  the item owned (fixed $E78F, bank 5 $B739, $B6C4: LDA $0657,X): $0F - the quest item in use
  QY  the old woman's check (bank 1 $86F8: LDY $0656 / CPY #$0F): $0F with the letter only; her STA $0656 #7
      afterwards becomes #6
  QA  the item's use (bank 5 $8E1C: LDA $0656 / CMP #$0F): $0F (nothing) for every quest item but the bait
  QM  the cursor's stop (bank 5 $B7D7, $B7BF: LDA $0657,Y): the bait's slot stops for any quest item owned
  QD  the submenu's items (bank 5 $B6DD): the bait drawn only in use, $0F only for the others - at the bait's place
      (the letter's x, bank 5's $B697 + $0F, the bait's)
and the potion's slot no longer turns into the letter (fixed $E798, $E7EE; bank 5 $B742, $B7DC).
Pictures: two tiles each in the background table's spare $3C-$45 (blank in every area: an 8x16 sprite's odd tile
number reads that table), drawn by this module.
"""
from . import rom as R
from .asm import Asm
from .stats import QSEL, COMMON_BG, _tile

BAIT_SLOT, LETTER = 6, 0x0F
QLAST = 0x0142                          # (0.270; RAM, RPG on - the stack page's unused bottom: z1rpg.hudv's with RPG off)
                                        # the upkeep's last QSEL
QOWN = 0x0677
HELPERS2 = 0x7F00                       # (save RAM $7F00-$7FFE: past the game's copy of bank 1, unused; copied at a
                                        #  file's load)
LETTER_TILE_AT, LETTER_PAL_AT = 0x78DC + 0x17, 0x72EC + LETTER     # (WRAM)
LETTER_TILE, LETTER_PAL = 0x4C, 0x01                               # the game's
LETTER_ITEM = 0x15                      # (the letter's item code)
FIRST_TILE = 0x3C
# (owner 2026-12-14) the items past the game's $23, from $24: (sprite tile byte, palette). The Fire Rod: the wand's
# picture ($4A) in red; the stat boosts (z1rpg.statmen, $25-$29): their HUD names over a plus, white (z1rpg.statmen
# draws them into the spare tiles $46-$4F: odd bytes read the background table)
NEW_ITEMS = [(0x4A, 2)] + [(0x47 + 2 * k, 1) for k in range(5)] + [(0x51, 1), (0x53, 2)]   # (+ $2A: z1rpg.drops' mini potion; $2B: z1rpg.redbomb's)
# (owner 2026-12-14) name, palette (0 Link's: green, orange, brown - a ring's tunic color for green; 1 blue, light
# blue, white; 2 red, orange, white), picture ('1'-'3' the palette's colors)
ITEMS = [
    ("broom", 0, """
...3....
...3....
...3....
...3....
...3....
...3....
...3....
...3....
..111...
..222...
.22222..
.22222..
.22222..
2222222.
2.2.2.2.
........"""),
    ("necklace", 2, """
.2....2.
.2....2.
2......2
2......2
2......2
.2....2.
.2....2.
..2..2..
..2..2..
...22...
...11...
..1331..
..1331..
..1111..
...11...
........"""),
    ("pineapple", 0, """
.1...1..
..1.1...
.1.1.1..
..111...
...1....
..2222..
.232322.
.223232.
.232322.
.223232.
.232322.
.223232.
..2323..
...22...
........
........"""),
    ("hibiscus", 0, """
..2.2...
.22222..
2222222.
2223322.
.223322.
2222222.
.2.2.2..
...1....
...1..1.
...1.11.
..11.1..
...11...
...1....
...1....
...1....
........"""),
    ("magnifying lens", 1, """
..1111..
.122221.
12233221
12322221
12222221
12222221
.122221.
..1111..
...11...
...11...
...11...
...11...
...11...
...11...
...11...
........"""),
]
NQ = 2 + len(ITEMS)
# (owner 2026-12-14) the MP up: a red potion with a white plus, the take-any caves' middle ware (z1rpg.trade's
# QREWARD, quest number MP_UP: never owned - stats' BOOST adds MP_UP_AMOUNT to max MP and MP instead)
MP_UP, MP_UP_TILE, MP_UP_PAL, MP_UP_AMOUNT = NQ, 0x5C, 2, 15
# (owner 2026-12-15: symmetrical - cap, neck, bottle and plus all centered on column 3)
MP_UP_ART = """
........
.22222..
..111...
..111...
.11111..
.11111..
1111111.
1111111.
1113111.
1133311.
1113111.
1111111.
1111111.
.11111..
..111...
........"""


def pictures():
    """(top tile, bottom tile) per item."""
    out = []
    for name, pal, art in ITEMS:
        rows = art.strip("\n").split("\n")
        assert len(rows) == 16 and all(len(r) == 8 for r in rows), name
        out.append((_tile(rows[:8]), _tile(rows[8:])))
    return out


def helpers(a: Asm) -> None:
    """Into helpers2's blob."""
    a.label("QX").abs(0xAE, 0x0656).b(0xE0, BAIT_SLOT).br(0xD0, "qx_r").abs(0xAD, QSEL).br(0xF0, "qx_r")
    a.b(0xA2, LETTER)
    a.label("qx_r").b(0xE0, 0x00, 0x60)
    a.label("QY").abs(0xAC, 0x0656).b(0xC0, BAIT_SLOT).br(0xD0, "qy_r").abs(0xAD, QSEL).b(0xC9, 0x01)
    a.br(0xD0, "qy_r").b(0xA0, LETTER)
    a.label("qy_r").b(0x60)
    a.label("QA").abs(0xAD, 0x0656).b(0xC9, BAIT_SLOT).br(0xD0, "qa_r").abs(0xAD, QSEL).br(0xF0, "qa_6")
    a.b(0xA9, LETTER, 0x60)
    a.label("qa_6").b(0xA9, BAIT_SLOT)
    a.label("qa_r").b(0x60)
    a.label("QM").abs(0xB9, 0x0657).b(0xC0, BAIT_SLOT).br(0xD0, "qm_r").abs(0x0D, 0x0666).abs(0x0D, QOWN)
    a.label("qm_r").b(0x09, 0x00, 0x60)


def helpers2() -> Asm:
    a = Asm(HELPERS2)
    helpers(a)
    # QD: X the item; Z set: not drawn
    a.label("QD").b(0xE0, BAIT_SLOT).br(0xD0, "qd_l").abs(0xAD, QSEL).br(0xF0, "qd_y")
    a.b(0xA9, 0x00, 0x60)
    a.label("qd_y").b(0xA9, 0x01, 0x60)
    a.label("qd_l").b(0xE0, LETTER).br(0xD0, "qd_y").abs(0xAD, QSEL).b(0x60)
    # QL: LDA $0657,X - for $0F, owned if any quest item but the bait is in use
    a.label("QL").abs(0xBD, 0x0657).b(0xE0, LETTER).br(0xD0, "ql_r").abs(0xAD, QSEL).b(0xC9, 0x02)
    a.br(0x90, "ql_l").b(0xA9, 0x01).br(0xD0, "ql_r")
    a.label("ql_l").abs(0xAD, 0x0666).b(0x29, 0x01)     # (owner 2026-12-14: the letter given ($0666 2) is gone)
    a.label("ql_r").b(0x09, 0x00, 0x60)
    # FD (owner 2026-12-14): the item draw by code (fixed bank $E71D: TAX / LDA $72C8,X - JMP FD): codes past the
    # game's $23 (NEW_ITEMS: the Fire Rod, the stat boosts) drawn by SD with their own picture and palette
    from .mapcomp import FIRST
    from .stats import ROUTINES
    from .gate import GATE
    from .mapcomp import LAST
    # (owner 2026-12-14) the game's codes below $1F through bank 8's PV first: a ring, a boomerang, a sword shows
    # what taking it gives (the next ring, boomerang, weapon tier); the blue stick and (0.202) the Ice Rod as picture codes past NEW_ITEMS
    from .mapcomp import helpers3
    h3 = helpers3().labels
    # (0.148: lag - PV through the gate every frame for a key lying) not for $14-$1C (the bracelet to the shield:
    # keys, maps, compasses, rupees, hearts, triforces)
    # (codes $1F-$23 through PV too: it gives them back as they are)
    a.label("FD").b(0xAA, 0xE0, 0x24).br(0xB0, "fd_n")
    a.b(0xE0, 0x14).br(0x90, "fd_pv").b(0xE0, 0x1D).br(0x90, "fd_v")
    # (PV's codes from $24 up: the pictures past NEW_ITEMS - the blue stick, (0.202) the Ice Rod in blue)
    a.label("fd_pv").b(0xA2, ROUTINES.index("PV")).abs(0x20, GATE).b(0xAA, 0xE0, 0x24).br(0xB0, "fd_o")
    a.label("fd_v").abs(0xBD, 0x72C8).abs(0x4C, 0xE721)                    # (the game's codes, and any past ours)
    # (z1rpg.mapcomp) a map or compass: bank 8's MCG its picture's tile (A); drawn here (the caller's bank: $7940's
    # path needs it); then MCO its number (a second sprite)
    from .mapcomp import OVT, X_OFF
    from .trade import QREWARD
    from .mapcomp import MCK
    from .horseshoe import ITEM as HORSESHOE                                # (owner 2026-12-16: MCG draws it)
    a.label("fd_n").b(0xE0, HORSESHOE + 1).br(0xB0, "fd_v").b(0xE0, FIRST).br(0x90, "fd_o").b(0x8A, 0xA2, ROUTINES.index("MCG")).abs(0x20, GATE)
    a.abs(0x8D, "fdt").abs(0xAD, MCK).br(0x10, "SD")                       # (MCK: MCG's palette, 0-3)
    a.label("fd_o").b(0xA9, 0x00).abs(0x8D, OVT)                            # (no number)
    a.b(0x8A, 0x38, 0xE9, 0x24, 0xAA).abs(0xBD, h3["x_tile"]).abs(0x8D, "fdt").abs(0xBD, h3["x_pal"])
    # SD: $790C's start (WRAM: the item's sprite, A its palette) with the tile FDT, not the item tables'
    a.label("SD").abs(0x20, 0x7988).b(0xA9, 0x00, 0x85, 0x0F, 0x85, 0x0C, 0x85, 0x52).abs(0xAC, 0x0341)
    a.abs(0xB9, 0x77AB).abs(0x8D, 0x0343).abs(0xB9, 0x77AC).abs(0x8D, 0x0344)
    a.b(0xA2, 0x0F, 0x86, 0x08, 0xA9, 0x01, 0x85, 0x07).abs(0xAD, OVT).br(0xD0, "sd_2")
    a.b(0xA9, 0x08, 0x85, 0x0A).abs(0xAD, "fdt").abs(0x4C, 0x7940)
    # (z1rpg.mapcomp) with a number (OVT, its slot's tile byte): two sprites, as the game's wide items - the picture,
    # then the number X_OFF to its right ($7868: $02 / $03 the tiles, $04 / $05 their palettes, $0A the step)
    a.label("sd_2").b(0x85, 0x03, 0xA9, X_OFF, 0x85, 0x0A).abs(0xAD, "fdt").b(0x85, 0x02).abs(0x4C, 0x7868)
    a.label("fdt").b(0x00)                                                  # (FDT: save RAM, in the blob)
    assert a.org + len(a.final()) <= 0x7FFF, "quest: helpers 2 past $7FFE"
    return a


def draw(a: Asm, toggle_label: str, sound_label: str, done_label: str) -> None:
    """Bank 8, in stats' DRAW: at toggle_label (A = $0656, B just pressed in the open submenu) the quest slot's B; then
    falls into done_label's code by the caller. Also emits OWN and the upkeep (call 'qdraw')."""
    a.label(toggle_label).b(0xC9, BAIT_SLOT).br(0xD0, done_label)
    a.abs(0xAE, QSEL).b(0xA0, NQ)
    a.label("qt_n").b(0xE8, 0xE0, NQ).br(0x90, "qt_o").b(0xA2, 0x00)
    a.label("qt_o").abs(0x20, "q_own").br(0xD0, "qt_f").b(0x88).br(0xD0, "qt_n").br(0xF0, done_label)
    a.label("qt_f").abs(0xEC, QSEL).br(0xF0, done_label).abs(0x8E, QSEL).abs(0x4C, sound_label)


def upkeep(a: Asm) -> None:
    """Bank 8, in stats' DRAW: QSEL kept to an owned one; the letter's entries hold the quest item's picture.
    (0.148: lag) only when what it reads changed (stats' QSIG: QSEL, the quest items, the room's item, the level,
    slot 0's type, a cave's wares)."""
    from .stats import QSIG
    a.abs(0xAD, QSEL).b(0x18).abs(0x6D, QOWN).b(0x2A).abs(0x6D, 0x065D).b(0x2A).abs(0x6D, 0x0666).b(0x2A)
    a.b(0x65, 0xAB, 0x2A, 0x65, 0x10).b(0xA4, 0x10).br(0xD0, "qk_sg")    # (0.150: slot 1 and the wares only on the
    a.b(0x2A).abs(0x6D, 0x0350)                                             #  overworld - in a level they change all
    for k in range(3):                                                      #  the time: the upkeep ran every call)
        a.b(0x2A).abs(0x6D, 0x0422 + k)
    a.label("qk_sg").abs(0xCD, QSIG).br(0xD0, "qk_go")
    # (0.270: Static Scenery seed 1094887483 - in the pineapple's trade cave the letter, the pineapple and the hibiscus
    # all summed to $80: switching among them changed nothing the sum saw, the letter's picture stayed) a new QSEL
    # always redraws
    a.abs(0xAD, QSEL).abs(0xCD, QLAST).br(0xD0, "qk_g2").abs(0x4C, "qk_e")
    a.label("qk_go").abs(0x8D, QSIG)
    a.label("qk_g2").abs(0xAD, QSEL).abs(0x8D, QLAST)
    a.abs(0xAE, QSEL).b(0xE0, NQ).br(0xB0, "qk_z").abs(0x20, "q_own").br(0xD0, "qk_t")
    a.label("qk_z").b(0xA2, 0x00)
    a.label("qk_l").abs(0x20, "q_own").br(0xD0, "qk_s").b(0xE8, 0xE0, NQ).br(0x90, "qk_l").b(0xA2, 0x00)
    a.label("qk_s").abs(0x8E, QSEL)
    a.label("qk_t").abs(0xAE, QSEL).b(0xA9, LETTER_TILE, 0xA0, LETTER_PAL, 0xE0, 0x02).br(0x90, "qk_w")
    # (owner 2026-12-16) the letter lying here - the room's item ($AB) or a cave's ware ($0422-$0424, a cave
    # person in slot 1) - shares these entries: the letter's own picture while it is (seed 414405961: the letter
    # cave showed the necklace in use)
    # (0.153, owner 2026-12-17: seed 453834874, Level 1's map showed as the broom in use) the game's map ($17) lying
    # here is drawn from the same entry: the letter's own picture too (Q_LM; mapcomp's maps have their own)
    a.b(0xA5, 0xAB).abs(0x20, "q_lm").br(0xF0, "qk_lt").b(0xA5, 0x10).br(0xD0, "qk_q")
    a.abs(0xAD, 0x0350).b(0xC9, 0x6A).br(0x90, "qk_q")
    for k in range(3):
        a.abs(0xAD, 0x0422 + k).abs(0x20, "q_lm").br(0xF0, "qk_lt")
    a.label("qk_q").abs(0xBD, "q_tile").abs(0xBC, "q_pal").abs(0x4C, "qk_w")
    a.label("qk_lt").b(0xA9, LETTER_TILE, 0xA0, LETTER_PAL).br(0xD0, "qk_w")
    a.label("qk_w").abs(0x8D, LETTER_TILE_AT).abs(0x8C, LETTER_PAL_AT).abs(0x4C, "qk_e")
    # q_lm: A an item code -> Z set for the letter or the game's map (drawn from the letter's entry)
    # (0.161, owner 2026-12-18: seed 1878101329, shop B's letter showed as the pineapple in use) a shop's ware keeps
    # flags in its top two bits: masked first
    a.label("q_lm").b(0x29, 0x3F, 0xC9, LETTER_ITEM).br(0xF0, "ql_r").b(0xC9, 0x17)
    a.label("ql_r").b(0x60)
    # q_own: X the quest item -> A non-zero (Z clear) when owned; X, Y kept
    a.label("q_own").b(0xE0, 0x00).br(0xD0, "qo_1").abs(0xAD, 0x065D).b(0x60)
    a.label("qo_1").b(0xE0, 0x01).br(0xD0, "qo_2").abs(0xAD, 0x0666).b(0x29, 0x01, 0x60)   # (2: given away)
    a.label("qo_2").abs(0xBD, "q_bit").abs(0x2D, QOWN).b(0x60)
    a.label("q_bit").b(*[1 << k for k in range(8)])
    from . import upgrade                               # (owner 2026-12-15: the upgrade woman's ware, UPG_Q)
    assert upgrade.UPG_Q == MP_UP + 1
    up_tile, up_pal = upgrade.picture() if upgrade.kind() else (0, 0)
    a.label("q_tile").b(0, 0, *[FIRST_TILE + 2 * k + 1 for k in range(len(ITEMS))], MP_UP_TILE + 1, up_tile)
    a.label("q_pal").b(0, 0, *[pal for _, pal, _ in ITEMS], MP_UP_PAL, up_pal)
    a.label("qk_e")


def _jsr(h, name):
    t = h.labels[name]
    return bytes([0x20, t & 0xFF, t >> 8])


def apply(rom: bytearray, h: Asm) -> None:
    """h: the save RAM helpers (z1rpg.stick.helpers), assembled with these."""
    h2 = helpers2()
    from .mapcomp import helpers3
    h3 = helpers3()
    # the draw by code; TakeItem's table read
    old = bytes.fromhex("aabdc872c930")
    c = R.find(rom, 7, old, "quest: the item draw by code")
    R.patch(rom, 7, c, old[:4], bytes([0x4C]) + _jsr(h2, "FD")[1:], "quest: the item draw by code")
    old = bytes.fromhex("a9048d0406a980")
    c = R.find(rom, 7, old, "quest: the rod's shot")
    R.patch(rom, 7, c, old[:5], _jsr(h, "MPCK"), "quest: the rod's shot")
    old = bytes.fromhex("a000840fc88404840 5a001".replace(" ", ""))
    c = R.find(rom, 7, old, "quest: a bomb's palette")
    R.patch(rom, 7, c + 4, old[4:9], _jsr(h, "BPAL"), "quest: a bomb's palette")
    old = bytes.fromhex("aabda472a8bdc872")
    c = R.find(rom, 1, old, "quest: TakeItem's tables")
    R.patch(rom, 1, c, old[:4], _jsr(h3, "TK") + b"\xEA", "quest: TakeItem's tables")
    # the pictures
    for k, (top, bottom) in enumerate(pictures()):
        for t, data in ((FIRST_TILE + 2 * k, top), (FIRST_TILE + 2 * k + 1, bottom)):
            o = COMMON_BG + 16 * t
            assert all(x == 0 for x in rom[o:o + 16]), f"quest: tile {t:#x} not blank"
            rom[o:o + 16] = data
    rows = MP_UP_ART.strip("\n").split("\n")
    for t, data in ((MP_UP_TILE, _tile(rows[:8])), (MP_UP_TILE + 1, _tile(rows[8:]))):
        o = COMMON_BG + 16 * t
        assert all(x == 0 for x in rom[o:o + 16]), f"quest: tile {t:#x} not blank"
        rom[o:o + 16] = data
    # the HUD's B box (fixed bank)
    old = bytes.fromhex("ae5606f026bd5706f05ae00fd008ac5e06")
    c = R.find(rom, 7, old, "quest: the B box")
    R.patch(rom, 7, c, old[:3], _jsr(h2, "QX"), "quest: the B box")
    R.patch(rom, 7, c + 5, old[5:8], _jsr(h2, "QL"), "quest: the B box's item owned")
    R.patch(rom, 7, c + 14, old[14:], bytes([0xA0, 0x00]), "quest: the B box's potion")
    c = R.find(rom, 7, bytes.fromhex("e007d0d4ad6606"), "quest: the potion's slot's letter")
    R.patch(rom, 7, c, bytes.fromhex("e007"), bytes([0xE0, 0xFF]), "quest: the potion's slot's letter")
    # the submenu (bank 5)
    old = bytes.fromhex("bd5706e010d005")
    c = R.find(rom, 5, old, "quest: the submenu's items owned")
    R.patch(rom, 5, c, old[:3], _jsr(h2, "QL"), "quest: the submenu's items owned")
    old = bytes.fromhex("e00fd005ad5e06d031")
    c = R.find(rom, 5, old, "quest: the submenu's items")
    R.patch(rom, 5, c, old, _jsr(h2, "QD") + bytes([0xF0, (c + 9 + 0x31) - (c + 5)]), "quest: the submenu's items")
    # (0.134, owner 2026-12-17) the submenu's map (slots $11, $13) shares the letter's picture entry ($78DC + $17)
    # with it - the quest item in use showed on the map too: the map drawn with the game's own picture, the entry
    # put back after (its draw, $B81C, writes the sprite at once)
    from . import space
    old = bytes.fromhex("8501201cb868aa")
    c = R.find(rom, 5, old, "quest: the submenu's map's picture")
    draw = old[3] | old[4] << 8
    m = Asm(space.next_free(rom, "bank5"))
    m.label("qm").b(0xE0, 0x11).br(0xF0, "qm_m").b(0xE0, 0x13).br(0xF0, "qm_m").abs(0x4C, draw)
    m.label("qm_m").abs(0xAD, LETTER_TILE_AT).b(0x48, 0xA9, LETTER_TILE).abs(0x8D, LETTER_TILE_AT).abs(0x20, draw)
    m.b(0x68).abs(0x8D, LETTER_TILE_AT).b(0x60)
    code = m.final()
    assert space.alloc(rom, "bank5", code) == m.org
    R.patch(rom, 5, c + 2, old[2:5], bytes([0x20]) + m.org.to_bytes(2, "little"), "quest: the submenu's map's picture")
    tab = bytes.fromhex("8098acb4c88098b0c88094a0b0c0ccb0a21e")
    c = R.find(rom, 5, tab, "quest: the items' places")
    R.patch(rom, 5, c + LETTER, bytes([tab[LETTER]]), bytes([tab[BAIT_SLOT]]), "quest: the letter's place")
    old = bytes.fromhex("ae5606d00e")
    c = R.find(rom, 5, old, "quest: the submenu's B box")
    R.patch(rom, 5, c, old[:3], _jsr(h2, "QX"), "quest: the submenu's B box")
    old = bytes.fromhex("bd5706f018e00f")
    c = R.find(rom, 5, old, "quest: the submenu's B box owned")
    R.patch(rom, 5, c, old[:3], _jsr(h2, "QL"), "quest: the submenu's B box owned")
    old = bytes.fromhex("ad5e06d00fa901")
    c = R.find(rom, 5, old, "quest: the submenu's B box's potion")
    R.patch(rom, 5, c, old[:3], bytes([0xA9, 0x00]), "quest: the submenu's B box's potion")
    old = bytes.fromhex("b95706d009c007f028")
    c = R.find(rom, 5, old, "quest: the cursor's stops")
    R.patch(rom, 5, c, old[:3], _jsr(h2, "QM"), "quest: the cursor's stops")
    R.patch(rom, 5, c + 5, old[5:7], bytes([0xC0, 0xFF]), "quest: the cursor's potion")
    old = bytes.fromhex("ac5606b95706d003")
    c = R.find(rom, 5, old, "quest: the cursor's choice")
    R.patch(rom, 5, c + 3, old[3:6], _jsr(h2, "QM"), "quest: the cursor's choice")
    old = bytes.fromhex("ad5606c90f")
    c = R.find(rom, 5, old, "quest: the item's use")
    R.patch(rom, 5, c, old[:3], _jsr(h2, "QA"), "quest: the item's use")
    # the old woman (bank 1)
    old = bytes.fromhex("ac5606c00f")
    c = R.find(rom, 1, old, "quest: the old woman's letter")
    R.patch(rom, 1, c, old[:3], _jsr(h2, "QY"), "quest: the old woman's letter")
    old = bytes.fromhex("a9078d5606")
    c = R.find(rom, 1, old, "quest: the letter shown")
    R.patch(rom, 1, c, old[:2], bytes([0xA9, BAIT_SLOT]), "quest: the letter shown")
