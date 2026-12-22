"""The upgrade woman (owner 2026-12-15): the old woman of H6's cave (dest $19 - "MEET THE OLD MAN AT THE GRAVE." in
the game) upgrades one item, the seed's, for 75-125 rupees (0.149: her words say what it does - SAYS). Her one
ware (shown only while Link has the item and it is not yet upgraded; bought as any shop's, rupees enough) is the
item's picture in the monsters' palette (3); once bought (UPGF, an inventory byte the game never uses, saved) the item
is drawn in that palette everywhere and does more:

  bracelet   STR + 20 in all (+ 15 more)                book       INT + 20, max MP and MP + 30 in all (+ 10, + 15)
  quest item (the seed's: broom, necklace, pineapple, hibiscus or lens) half its MP (rounded down; the lens none,
             0.140); it can still be traded away
  recorder   takes Link to the levels whose triforce he does not have (bank 1 $A0BC: LDA $0671 - the bits flipped)
  bow        arrows cost no rupees (bank 5 $8E8A: LDA $066D, $8E94: INC $067E)
  raft       every level's map (bought: $0668 all, $066A bit 0)
  boomerang  the magical boomerang takes the room's item (one left for clearing the room: slot $13) when it is a key,
             bombs or 5 rupees (WRAM $7346: the room item's touch, Link's or now the boomerang's - slot $0F)
  red ring   DEF x 3 instead of x 2.5
  wand       both rods' shots cost no MP (z1rpg.stick's MPCK)
  candle     its flames cost no MP and the blue one burns any number of times a screen (z1rpg.abilities' CCOST)

How: her cave is a shop (the cave table: her ware QREWARD, z1rpg.trade's; her price; flags $C0); TCAVE (bank 8, at
the cave's start) puts in her words and her ware, or none; the ware's code $3E on her screen is quest number UPG_Q
(z1rpg.trade's TQ): its picture by MCG (z1rpg.quest's q_tile / q_pal), its taking by BOOST (TAKE here).
"""
import random

from . import rom as R

UPGF = 0x067A
DEST, PERSON = 0x19, 0x6A + 0x19 - 0x10
SCREEN = 0x75                           # H6 (z1rpg.trade's where: the overworld shuffle moves it)
PRICE = (75, 125)
# the upgraded picture's palette: red <-> blue, Link's (0) -> red; the candle, ring and wand (a red / blue one is the
# other candle, ring or rod) the monsters' (3)
PALS = {"bracelet": 1, "book": 1, "recorder": 1, "bow": 2, "raft": 2, "boomerang": 2, "ring": 3, "wand": 3,
        "candle": 3}
QUEST_PALS = {0: 2, 1: 2, 2: 1}
QUESTS = (2, 3, 4, 5, 6)                # z1rpg.quest's numbers: broom, necklace, pineapple, hibiscus, lens
KINDS = ("bracelet", "book", "quest", "recorder", "bow", "raft", "boomerang", "ring", "wand", "candle")
NAMES = {"bracelet": "POWER BRACELET", "book": "BOOK", "recorder": "RECORDER", "bow": "BOW", "raft": "RAFT",
         "boomerang": "MAGICAL BOOMERANG", "ring": "RED RING", "wand": "WAND", "candle": "CANDLE"}
# the game's own: (owned byte, its slot - WRAM $72A4 by code - for the palette $72EC + slot, the item's tile byte)
# (the tile: WRAM $78DC + $78B7's entry for the slot, as the game's draw, $7936)
GAME = {"bracelet": (0x0665, 0x0E, 0x4E), "book": (0x0661, 0x0A, 0x42), "recorder": (0x065C, 0x05, 0x24),
        "bow": (0x065A, 0x03, 0x2A), "raft": (0x0660, 0x09, 0x6C), "boomerang": (0x0675, 0x1E, 0x36),
        "ring": (0x0662, 0x0B, 0x46), "wand": (None, 0x08, 0x4A), "candle": (0x065B, 0x04, 0x26)}

BRACELET_MORE, BOOK_INT_MORE, BOOK_MP_MORE = 15, 10, 15
MINOR = (0x00, 0x0F, 0x19)              # bombs, 5 rupees, a key
BOOM_SLOT = 0x0F
CATCH_AT = 0x7346                       # WRAM (bank 1 + $3870): the room item's touch test, 27 bytes to $7361
CATCH_WAS = bytes.fromhex("a584186903 38f584 201f70 c909 b063 a570 38f570 201f70 c909 b057".replace(" ", ""))
REC_AT, REC_WAS = 0xA0BC, bytes.fromhex("ad7106")
ARROW_AT, ARROW_WAS = 0x8E8A, bytes.fromhex("ad6d06")
ARROW_TAKE_AT, ARROW_TAKE_WAS = 0x8E94, bytes.fromhex("ee7e06")

CUR = {}
UPG_Q = 8                               # (z1rpg.quest's MP_UP + 1: checked in z1rpg.quest)


NEEDED = set()                          # (0.217, z1rpg.build: the quest items whose trade the seed needs - set once the
                                        #  items are placed and shuffled; she never enchants one of those)


def roll(seed) -> dict:
    # (0.217, owner 2026-12-21) one even roll over her nine items and each quest item the seed doesn't need traded
    # (NEEDED: one whose trade leads, by any chain, to something Zelda can't be reached without)
    rng = random.Random(f"z1rpg-upgrade-{seed}")
    options = [(k, None) for k in KINDS if k != "quest"] + [("quest", q) for q in QUESTS if q not in NEEDED]
    kind, quest = rng.choice(options)
    return {"kind": kind, "quest": quest or QUESTS[0], "price": rng.randint(*PRICE)}


def setup(seed) -> dict:
    CUR.clear()
    CUR.update(roll(seed))
    return CUR


def name(c=None) -> str:
    c = c or CUR
    if c["kind"] == "quest":
        from .trade import ITEM_NAMES
        return ITEM_NAMES[c["quest"]]
    return NAMES[c["kind"]]


def kind() -> str:
    return CUR.get("kind")


def pal() -> int:
    if kind() == "quest":
        from .quest import ITEMS
        return QUEST_PALS[ITEMS[CUR["quest"] - 2][1]]
    return PALS[kind()]


def picture() -> tuple:
    """(tile byte, palette) of her ware."""
    if kind() == "quest":
        from .quest import FIRST_TILE
        return FIRST_TILE + 2 * (CUR["quest"] - 2) + 1, pal()
    return GAME[kind()][2], pal()


# ---- bank 8 ---------------------------------------------------------------------------------------------------------
def owned(a) -> None:
    """A non-zero (Z clear) when Link has the seed's item."""
    k = kind()
    if k == "quest":
        from .quest import QOWN
        a.abs(0xAD, QOWN).b(0x29, 1 << CUR["quest"])
    elif k == "ring":
        a.abs(0xAD, 0x0662).b(0x29, 0x02)
    elif k == "wand":
        from .stick import WAND
        a.abs(0xAD, WAND)
    else:
        a.abs(0xAD, GAME[k][0])


def tcave(a, quote: int) -> None:
    """In TCAVE (an overworld cave's start): her words; her ware and price, or none."""
    from .trade import WARE_MID, NONE, QREWARD
    a.abs(0xAD, 0x0350).b(0xC9, PERSON).br(0xD0, "ug_n").b(0xA9, 2 * quote).abs(0x8D, 0x0415)
    a.abs(0xAD, UPGF).br(0xD0, "ug_h")
    owned(a)
    a.br(0xF0, "ug_h").b(0xA9, QREWARD).abs(0x8D, WARE_MID).b(0xA9, CUR["price"]).abs(0x8D, 0x0431)
    a.abs(0x4C, "tc_x")
    a.label("ug_h").b(0xA9, NONE).abs(0x8D, WARE_MID).b(0xA9, 0x00).abs(0x8D, 0x0431).abs(0x4C, "tc_x")
    a.label("ug_n")


def routines(a) -> None:
    """Bank 8: UTAKE (BOOST, her ware taken): UPGF and what buying does at once; UDRAW (DRAW): the upgraded picture's
    palette; RCATCH (gate: the room item's touch - A 0 touched)."""
    from .stats import STR, INT, MP, MMP
    k = kind()
    a.label("utake").b(0xA9, 0x01).abs(0x8D, UPGF)

    def add(addr, n, label):
        a.abs(0xAD, addr).b(0x18, 0x69, n).br(0x90, label).b(0xA9, 0xFF)
        a.label(label).abs(0x8D, addr)
    if k == "bracelet":
        add(STR, BRACELET_MORE, "ut_s")
    elif k == "book":
        add(INT, BOOK_INT_MORE, "ut_i")
        add(MMP, BOOK_MP_MORE, "ut_m")
        a.abs(0xAD, MP).b(0x18, 0x69, BOOK_MP_MORE).br(0xB0, "ut_c").abs(0xCD, MMP).br(0x90, "ut_w")
        a.label("ut_c").abs(0xAD, MMP)
        a.label("ut_w").abs(0x8D, MP)
    elif k == "raft":
        a.b(0xA9, 0xFF).abs(0x8D, 0x0668).abs(0xAD, 0x066A).b(0x09, 0x01).abs(0x8D, 0x066A)
    a.abs(0x4C, "sync")
    # UDRAW: the upgraded item in its palette (its slot's base: the palette - its level for a ring or candle)
    PAL = pal()
    a.label("udraw").abs(0xAD, UPGF).br(0xF0, "ud_x")
    if k == "quest":                            # (its picture in the letter's entries while in use: z1rpg.quest)
        from .quest import LETTER_PAL_AT
        from .stats import QSEL
        a.abs(0xAD, QSEL).b(0xC9, CUR["quest"]).br(0xD0, "ud_x").b(0xA9, PAL).abs(0x8D, LETTER_PAL_AT)
    elif k == "ring":
        a.b(0xA9, PAL - 2).abs(0x8D, 0x72EC + GAME[k][1])
    elif k == "candle":
        # (owner 2026-12-15) only the blue candle recolored (the monsters' palette: base 3 - 1); the red stays red
        a.b(0xA9, 0x00).abs(0xAC, 0x065B).b(0xC0, 0x01).br(0xD0, "ud_c").b(0xA9, PAL - 1)
        a.label("ud_c").abs(0x8D, 0x72EC + GAME[k][1])
    elif k == "wand":                           # (owner 2026-12-15: only the Ice Rod recolored - the Fire Rod stays red)
        from .stick import WPAL, WAND_ATTR, WSEL
        from .stick import helpers as sh                  # the rods' shot free: MPCK's CMP # / SBC # operands 0
        mpck = sh(0).labels["MPCK"]
        a.b(0xA9, 0x00).abs(0x8D, mpck + 4).abs(0x8D, mpck + 8)
        a.abs(0xAD, WSEL).b(0xC9, 0x01).br(0xD0, "ud_x").b(0xA9, PAL).abs(0x8D, WPAL).abs(0x8D, WAND_ATTR)
    else:
        a.b(0xA9, PAL).abs(0x8D, 0x72EC + GAME[k][1])
    a.label("ud_x").b(0x60)
    # RCATCH (A: the item's slot - $13 the room's item, else an enemy's drop: bank 4 $B148 comes in at $733F): Link's
    # touch as the game's; or (the room's item, the magical boomerang upgraded) the boomerang's on a key, bombs or
    # 5 rupees. Returns the slot, + $80 when nothing touches it (0.107: the slot kept - 0.100 took $13 always, so an
    # enemy's drop could not be picked up)
    from .gate import ARG
    a.label("RCATCH").b(0xBA).abs(0xBD, ARG).b(0xAA)
    a.b(0xA5, 0x84, 0x18, 0x69, 0x03, 0x38, 0xF5, 0x84).abs(0x20, 0x701F).b(0xC9, 0x09)
    a.br(0xB0, "rc_b").b(0xA5, 0x70, 0x38, 0xF5, 0x70).abs(0x20, 0x701F).b(0xC9, 0x09).br(0xB0, "rc_b")
    from . import bonus
    a.label("rc_y")
    if bonus.CUR:
        a.abs(0x4C, "bn_ct")                             # (the dock's heart: out of line)
    a.b(0x8A).br(0x10, "rc_r")                           # (touched: the slot)
    a.label("rc_b")
    if k == "boomerang":
        a.b(0xE0, 0x13).br(0xD0, "rc_no")
        a.abs(0xAD, UPGF).br(0xF0, "rc_no").abs(0xAD, 0x0675).br(0xF0, "rc_no").b(0xA5, 0xAC + BOOM_SLOT)
        a.br(0xF0, "rc_no").b(0xA5, 0x98 + 0x13)
        for c in MINOR:
            a.b(0xC9, c).br(0xF0, "rc_m")
        a.br(0xD0, "rc_no")
        a.label("rc_m").b(0xA5, 0x84 + BOOM_SLOT, 0x38, 0xE5, 0x97).abs(0x20, 0x701F).b(0xC9, 0x09).br(0xB0, "rc_no")
        a.b(0xA5, 0x70 + BOOM_SLOT, 0x38, 0xE5, 0x83).abs(0x20, 0x701F).b(0xC9, 0x09).br(0x90, "rc_y")
    a.label("rc_no").b(0x8A, 0x09, 0x80)
    a.label("rc_r").b(0xBA).abs(0x9D, ARG).b(0x60)
    if bonus.CUR:
        a.label("bn_ct")
        bonus.catch(a)
        a.b(0x8A).abs(0x4C, "rc_r")


def quest_cost(a, normal: str) -> None:
    """In z1rpg.abilities' QAB (Y the quest item, A MP): the upgraded quest item's half cost (the lens: none); else on to normal."""
    if kind() != "quest":
        return
    from .stats import MP
    from .abilities import COSTS
    half = 0 if CUR["quest"] == 6 else COSTS[CUR["quest"]] // 2    # (0.140, owner 2026-12-17: the lens free)
    a.b(0xC0, CUR["quest"]).br(0xD0, normal).abs(0xAD, UPGF).br(0xF0, normal)
    from .stats import MPT                      # (0.163: less INT / 10 too)
    a.b(0xA9, half).abs(0x20, "mpd").abs(0x8D, MPT).abs(0xAD, MP).abs(0xCD, MPT).br(0x90, "qa_xh")
    a.abs(0xED, MPT).abs(0x8D, MP).abs(0x4C, "qa_paid")
    a.label("qa_xh").abs(0x4C, "qa_x")


def ring_def(a) -> None:
    """In stats' DEFT, the red ring worn (A = DEF): upgraded, DEF + DEF here and + DEF again at df_b (x 3);
    else on to rd_n (x 2.5)."""
    if kind() != "ring":
        return
    from .stats import DEF
    a.abs(0xAC, UPGF).br(0xF0, "rd_n").b(0x18).abs(0x6D, DEF).br(0xB0, "df_c").br(0x90, "df_b")


def candle(b) -> None:
    """In z1rpg.abilities' CCOST (bank 5): the upgraded candle - no MP, $0513 left 0 (no once a screen)."""
    if kind() != "candle":
        return
    b.abs(0xAD, UPGF).br(0xF0, "cu_n").b(0xA9, 0x00).abs(0x8D, 0x0513).b(0x60)
    b.label("cu_n")


# ---- ROM patches ----------------------------------------------------------------------------------------------------
def apply(rom: bytearray, g) -> None:
    from . import space
    from .asm import Asm
    from .gate import GATE
    from .stats import ROUTINES
    from .trade import QREWARD
    # her cave: a shop with one ware (the cave table, bank 6 $8600: wares, then prices at + $3C)
    k3 = 3 * (DEST - 0x10)
    o = R.off(6, 0x8600 + k3)
    assert bytes(rom[o:o + 3]) == bytes([0x3F] * 3), "upgrade: her cave's wares"
    rom[o:o + 3] = bytes([0x3F, QREWARD, 0xFF])
    o = R.off(6, 0x8600 + 0x3C + k3)
    rom[o:o + 3] = bytes([0, CUR["price"], 0])
    o = R.off(1, 0x85A2 + DEST - 0x10)          # the cave quote table: flags $C0 (wares and prices shown)
    rom[o] = 0xC0 | (rom[o] & 0x3F)
    # the room item's touch (WRAM): RCATCH through the gate - (0.148: lag, a gate call every frame an item lies) only
    # when it does more than the game's touch: the boomerang's upgrade, or the bonus' dock heart
    o = R.off(1, CATCH_AT + 0x3870)
    assert bytes(rom[o:o + 27]) == CATCH_WAS, "upgrade: the room item's touch"
    from . import bonus
    if kind() == "boomerang" or bonus.CUR:
    # TXA / LDX #RCATCH / JSR GATE / TAX / BPL touched / TXA / AND #$7F / TAX / JMP $73B8 - X the slot both ways
        code = bytes([0x8A, 0xA2, ROUTINES.index("RCATCH"), 0x20, GATE & 0xFF, GATE >> 8, 0xAA, 0x10, 0x07,
                      0x8A, 0x29, 0x7F, 0xAA, 0x4C, 0xB8, 0x73])
        rom[o:o + 27] = code + bytes([0xEA] * (27 - len(code)))
    k = kind()
    if k == "recorder":                         # the levels without their triforce: the bits flipped
        a = Asm(space.next_free(rom, "bank1"))
        a.label("rb").abs(0xAD, UPGF).br(0xF0, "rb_n").abs(0xAD, 0x0671).b(0x49, 0xFF, 0x60)
        a.label("rb_n").abs(0xAD, 0x0671).b(0x60)
        assert space.alloc(rom, "bank1", a.final()) == a.org
        o = R.off(1, REC_AT)
        assert bytes(rom[o:o + 3]) == REC_WAS, "upgrade: the recorder's triforce bits"
        rom[o:o + 3] = bytes([0x20, a.org & 0xFF, a.org >> 8])
    if k == "bow":                              # arrows free
        a = Asm(space.next_free(rom, "bank5"))
        a.label("ar").abs(0xAD, UPGF).br(0xD0, "ar_x").abs(0xAD, 0x066D)
        a.label("ar_x").b(0x60)
        a.label("at").abs(0xAD, UPGF).br(0xD0, "at_x").abs(0xEE, 0x067E)
        a.label("at_x").b(0x60)
        assert space.alloc(rom, "bank5", a.final()) == a.org
        # (found: PRG0's code is 10 bytes before PRG1's) LDA $066D / BEQ ... INC $067E
        at0 = R.find(rom, 5, bytes.fromhex("ad6d06f021a902"), "upgrade: the arrow's rupee test")
        for at, was, lab in ((at0, ARROW_WAS[:3], "ar"), (at0 + 10, ARROW_TAKE_WAS, "at")):
            o = R.off(5, at)
            assert bytes(rom[o:o + 3]) == was, f"upgrade: the arrow's rupee ({at:#x})"
            t = a.labels[lab]
            rom[o:o + 3] = bytes([0x20, t & 0xFF, t >> 8])


def quotes(rom) -> int:
    from . import quotes as Q
    from .trade import wrap
    return Q.add(rom, wrap(said()))


# (0.149, owner 2026-12-17) her words say what the upgrade does (at most three rows)
SAYS = {"bracelet": "BRING ME THE POWER BRACELET AND I'LL ADD 15 STRENGTH.",
        "book": "BRING ME THE BOOK AND I'LL ADD 10 INT AND 15 MAX MP.",
        "quest": "BRING ME THE {} AND I'LL HALVE ITS MP COST.",
        "lens": "BRING ME THE {} AND I'LL REMOVE ITS MP COST.",
        "recorder": "BRING ME THE RECORDER AND IT WILL TAKE YOU TO UNBEATEN DUNGEONS.",
        "bow": "BRING ME THE BOW AND I'LL MAKE YOUR ARROWS COST NO RUPEES.",
        "raft": "BRING ME THE RAFT AND I'LL ENCHANT IT WITH ALL THE MAPS.",
        "boomerang": "BRING ME THE MAGICAL BOOMERANG. IT WILL FETCH KEYS, BOMBS, RUPEES.",
        "ring": "BRING ME THE RED RING AND I'LL MAKE IT TRIPLE YOUR DEF.",
        "wand": "BRING ME THE WAND AND I'LL MAKE BOTH RODS' SHOTS COST NO MP.",
        "candle": "BRING ME THE CANDLE AND I'LL MAKE ITS FLAMES FREE AND ENDLESS."}


def said(c=None) -> str:
    c = c or CUR
    k = c["kind"]
    if k == "quest":
        return SAYS["lens" if c["quest"] == 6 else "quest"].format(name(c))
    return SAYS[k]
