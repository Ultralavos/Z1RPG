"""The quest items' powers (owner 2026-12-14): B pressed in play (mode 5, no submenu) with a quest item in use
(the quest slot, $0656 6; stats' QSEL) and MP enough: the MP is spent, the cursor's sound plays, and

  broom (2)            35 MP  every monster in the room the Ice Rod can freeze (z1rpg.rods' FREEZE_TYPES: no boss),
                              alive, frozen (its stun $3D := FROST_T) - Darknuts too, whose shields the rod's shot
                              can't get past
  necklace (3)         45 MP  DEF doubled for the room (stats' DEFT: DEF with the ring's, x 2 at most 255; NECK cleared by
                              DRAW at the next room or screen)
  pineapple (4)        35 MP  HP + 50 (at most max HP)
  hibiscus (5)         50 MP  every monster's health in the room halved, rounded up - bosses' too (types $01-$4A with
                              health 1-$EF: every part of a boss that has its own)
  magnifying lens (6)   5 MP  (in a level) the room's bomb walls not yet blown show grey and its walk-through walls
                              orange (the Gambitomizer's Glasses of True Sight: the door sides' attribute bytes), till
                              Link leaves the room - DRAW writes one side a call (LENS: the sides left), on the calls
                              that write one row (the tile buffer stays below $0340)

Each use: Link holds the item over his head for 30 frames (owner 2026-12-15) - not with an item in the room (0.224). Without MP enough nothing happens. The bait (0) and the letter (1) keep their own uses.
"""
from .stats import MP, QSEL, TMP, TMP2

COSTS = {2: 35, 3: 45, 4: 35, 5: 50, 6: 10}      # (0.163, owner 2026-12-18: the lens 10; 0.140: 5, was 20)
LIFT_ITEM, LIFT_TIMER, LETTER_CODE, HOLD = 0x0505, 0x0506, 0x15, 30   # (owner 2026-12-15: held up 30 frames)
QPREV = 0x0164                          # (0.161; RAM, the stack page's unused bottom) $0656 at DRAW's last call
LIFTF, LIFTX, LIFTY = 0x6013, 0x6014, 0x6015   # (save RAM: file 2's name, free) the room item's place before the lift
ROOM_ITEM = 0xBF                        # (the room's item type, $FF none)
ITEM_X, ITEM_Y = 0x0083, 0x0097                 # (object slot $13: the room's item - the lift moves it to Link's hands)
PINEAPPLE_HP = 50
NECK, LENS, DKF = 0x600C, 0x600D, 0x600E   # (save RAM: file 2's name, free)
MBF = 0x600F                            # (save RAM, free) 1: the magical boomerang in flight was thrown unpaid
SIDES = {                               # (the Gambitomizer's XRAY_SIDES: attribute index, its own value, its mask)
    0: [(2 * 8 + 3, 0xAA, 0xCC), (2 * 8 + 4, 0xAA, 0x33)],
    1: [(6 * 8 + 3, 0xAA, 0xC0), (6 * 8 + 4, 0xAA, 0x30), (7 * 8 + 3, 0xAA, 0x0C), (7 * 8 + 4, 0xAA, 0x03)],
    2: [(4 * 8 + 0, 0xAA, 0xFF), (5 * 8 + 0, 0xAA, 0x0F)],
    3: [(4 * 8 + 7, 0xAA, 0xFF), (5 * 8 + 7, 0xAA, 0x0F)],
}
DIRS = (0x08, 0x04, 0x02, 0x01)         # N, S, W, E: the room memory's opened-door bits
BOMB_HOLE, WALK1, WALK2 = 4, 2, 3


def lift_upkeep(a) -> None:
    """In DRAW: a quest item's lift over (LIFT_TIMER 0), the room's item back where it was (the game sets its place
    at Link's hands every frame of the lift: a room item still on the floor shows beside the quest item meanwhile)."""
    # (0.224, owner 2026-12-22) the lift ended here, at its last frames (timer under 3: DRAW runs every other frame),
    # not by the game - the game's end ($E848) starts the level's music over (it follows the item fanfare there)
    a.abs(0xAD, LIFTF).br(0xF0, "lu_x").abs(0xAD, LIFT_TIMER).b(0xC9, 0x03).br(0xB0, "lu_x")
    a.b(0xA9, 0x00).abs(0x8D, LIFT_ITEM).abs(0x8D, LIFT_TIMER).b(0x85, 0xAC)
    a.abs(0xAD, LIFTX).b(0x85, ITEM_X).abs(0xAD, LIFTY).b(0x85, ITEM_Y).b(0xA9, 0x00).abs(0x8D, LIFTF)
    a.label("lu_x")


def records(side: int, pal: int, nt_hi: int) -> bytes:
    """The tile buffer records coloring one side (pal 0 grey, 1 orange) in the nametable whose attributes start at
    nt_hi:$C0."""
    out, cells, k = b"", SIDES[side], 0
    while k < len(cells):
        idx = cells[k][0]
        group = [cells[k]]
        while k + len(group) < len(cells) and cells[k + len(group)][0] == idx + len(group):
            group.append(cells[k + len(group)])
        vals = [(o & ~m & 0xFF) | ((pal * 0x55) & m) for _, o, m in group]
        out += bytes([nt_hi, 0xC0 + idx, len(vals)] + vals)
        k += len(group)
    return out


def routines(a, done: str, sound: str) -> None:
    """Bank 8: QAB (DRAW's B press out of a trade: the power), LSTEP (DRAW: one lens side; X the buffer's end, kept
    as the new end)."""
    from .rods import FROST_T, FREEZE_TYPES
    # (0.161, owner 2026-12-18: seed 1878101329) the quest slot in use before this B press too: the last bomb's
    # throw moves B on to the next item (the game's) in the same frame - that press is not the quest item's (QPREV,
    # set by DRAW each call; checked by z1rpg.trade's tr_q before QAB)
    a.label("qa_xt").abs(0x4C, "qa_x")         # (0.163: the head's way out, near it)
    a.label("qab").b(0xA5, 0x12, 0xC9, 0x05).br(0xD0, "qa_xt").abs(0xAD, 0x0656).b(0xC9, 0x06).br(0xD0, "qa_xt")
    a.abs(0xAC, QSEL).b(0xC0, 0x02).br(0x90, "qa_xt").b(0xC0, 0x07).br(0xB0, "qa_xt")
    from . import upgrade
    upgrade.quest_cost(a, "qa_nm")              # (owner 2026-12-15: the upgrade woman's quest item, half)
    # (0.163) the cost less INT / 10 (stats' MPD)
    from .stats import MPT
    a.label("qa_nm").abs(0xB9, "qa_cost").abs(0x20, "mpd").abs(0x8D, MPT).abs(0xAD, MP).abs(0xCD, MPT)
    a.br(0xB0, "qa_np").abs(0x4C, "qa_x")
    a.label("qa_np").abs(0xED, MPT).abs(0x8D, MP)
    a.label("qa_paid")
    # (owner 2026-12-15) Link holds the item over his head for HOLD frames (the game's lift: ItemTypeToLift $0505,
    # ItemLiftTimer $0506; the letter's code - its picture and palette are the quest item's while one is in use)
    # the lift draws the room's item (slot $13) at Link's hands and leaves it there: its place kept, put back by
    # DRAW (lift_upkeep) when the lift ends
    # (0.224, owner 2026-12-22) no lift with an item in the room (its type $BF, $FF none): the lift draws in the
    # room item's place - the item gone from the floor meanwhile
    a.b(0xA5, ROOM_ITEM, 0xC9, 0xFF).br(0xD0, "qa_go")
    a.abs(0xAD, LIFTF).br(0xD0, "qa_lk").b(0xA5, ITEM_X).abs(0x8D, LIFTX).b(0xA5, ITEM_Y).abs(0x8D, LIFTY)
    a.b(0xA9, 0x01).abs(0x8D, LIFTF)
    a.label("qa_lk").b(0xA9, LETTER_CODE).abs(0x8D, LIFT_ITEM).b(0xA9, HOLD).abs(0x8D, LIFT_TIMER)
    a.label("qa_go")
    for k, g in ((2, "qa_br"), (3, "qa_ne"), (4, "qa_pi"), (5, "qa_hi"), (6, "qa_le")):
        a.b(0xC0, k).br(0xD0, f"qa_d{k}").abs(0x4C, g)
        a.label(f"qa_d{k}")
    a.label("qa_x").abs(0x4C, done)
    a.label("qa_snd").abs(0x4C, sound)
    a.label("qa_cost").b(0, 0, *[COSTS[k] for k in range(2, 7)])
    # broom: freeze
    a.label("qa_br").b(0xA0, 0x0B)
    a.label("qb_l").abs(0xB9, 0x0485).br(0xF0, "qb_n")
    a.abs(0xB9, 0x034F).b(0xA2, len(FREEZE_TYPES) - 1)
    a.label("qb_t").abs(0xDD, "bo_tab").br(0xF0, "qb_f").b(0xCA).br(0x10, "qb_t").br(0x30, "qb_n")
    a.label("qb_f").b(0xA9, FROST_T).abs(0x99, 0x003D)
    a.label("qb_n").b(0x88).br(0xD0, "qb_l").b(0xA9, 0x01).abs(0x8D, DKF).abs(0x4C, "qa_snd")   # (DKF: Darknuts stay)
    # necklace: DEF doubled for the room
    a.label("qa_ne").b(0xA9, 0x01).abs(0x8D, NECK).abs(0x4C, "qa_snd")
    # pineapple: HP + 50
    a.label("qa_pi").b(0xA9, PINEAPPLE_HP).abs(0x20, "hpadd").abs(0x20, "sync").abs(0x4C, "qa_snd")
    # hibiscus: every monster's health halved (rounded up)
    a.label("qa_hi").b(0xA0, 0x0B)
    a.label("qh_l").abs(0xB9, 0x034F).br(0xF0, "qh_n").b(0xC9, 0x4B).br(0xB0, "qh_n")
    a.abs(0xB9, 0x0485).br(0xF0, "qh_n").b(0xC9, 0xF0).br(0xB0, "qh_n").b(0x18, 0x69, 0x01, 0x6A).abs(0x99, 0x0485)
    a.label("qh_n").b(0x88).br(0xD0, "qh_l").abs(0x4C, "qa_snd")
    # lens: in a level, the four sides to show
    a.label("qa_le").b(0xA5, 0x10).br(0xF0, "qa_x").b(0xA9, 0x04).abs(0x8D, LENS).abs(0x4C, "qa_snd")
    # LSTEP (X the tile buffer's end): the next side (LENS - 1) colored when it is a bomb wall not yet blown (grey)
    # or a walk-through wall (orange); LENS - 1
    a.label("lstep").abs(0xAD, LENS).br(0xD0, "ls_go").b(0x60)
    a.label("ls_go").b(0xA5, 0x10).br(0xD0, "ls_lv")
    a.label("ls_end").b(0xA9, 0x00).abs(0x8D, LENS).b(0x60)
    a.label("ls_lv").abs(0xCE, LENS).abs(0xAC, LENS).abs(0x8C, TMP2)                # TMP2: the side
    a.b(0xA4, 0xEB).abs(0xAD, TMP2).b(0xC9, 0x02).br(0xB0, "ls_we").abs(0xB9, 0x687E).abs(0x4C, "ls_t")
    a.label("ls_we").abs(0xB9, 0x68FE)
    a.label("ls_t").abs(0xAC, TMP2).b(0xC0, 0x01).br(0xF0, "ls_lo").b(0xC0, 0x03).br(0xF0, "ls_lo")
    a.b(0x4A, 0x4A, 0x4A, 0x4A, 0x4A).abs(0x4C, "ls_d")
    a.label("ls_lo").b(0x4A, 0x4A, 0x29, 0x07)
    a.label("ls_d").b(0xC9, BOMB_HOLE).br(0xD0, "ls_w")
    # (a bomb wall: blown already? the room memory - the level's ($6BAF) + room - its side's bit)
    a.b(0xA5, 0x00, 0x48, 0xA5, 0x01, 0x48).abs(0xAD, 0x6BAF).b(0x85, 0x00).abs(0xAD, 0x6BB0).b(0x85, 0x01)
    a.b(0xA4, 0xEB, 0xB1, 0x00).abs(0x8D, TMP).b(0x68, 0x85, 0x01, 0x68, 0x85, 0x00)
    a.abs(0xAC, TMP2).abs(0xB9, "ls_dir").abs(0x2D, TMP).br(0xD0, "ls_r").b(0xA9, 0x00).br(0xF0, "ls_put")
    a.label("ls_w").b(0xC9, WALK1).br(0xF0, "ls_o").b(0xC9, WALK2).br(0xD0, "ls_r")
    a.label("ls_o").b(0xA9, 0x01)
    # ls_put: A the colors (0, 1): index = side * 4 + colors * 2 + the nametable shown ($FF bit 1)
    a.label("ls_put").b(0x0A).abs(0x8D, TMP).b(0xA5, 0xFF, 0x29, 0x02, 0x4A).abs(0x0D, TMP).abs(0x8D, TMP)
    a.abs(0xAD, TMP2).b(0x0A, 0x0A).abs(0x0D, TMP).b(0xA8)
    a.abs(0xB9, "ls_len").abs(0x8D, TMP).abs(0xB9, "ls_off").b(0xA8)
    a.label("ls_c").abs(0xB9, "ls_blob").abs(0x9D, 0x0302).b(0xE8, 0xC8).abs(0xCE, TMP).br(0xD0, "ls_c")
    a.label("ls_r").b(0x60)
    a.label("ls_dir").b(*DIRS)
    blobs = [records(side, pal, nt) for side in range(4) for pal in (0, 1) for nt in (0x23, 0x2B)]
    offs = [sum(len(b) for b in blobs[:k]) for k in range(len(blobs))]
    a.label("ls_len").b(*[len(b) for b in blobs])
    a.label("ls_off").b(*offs)
    a.label("ls_blob").b(*b"".join(blobs))



MAGIC_BOOM_MP = 2                       # (owner 2026-12-14) MP a magical boomerang's throw costs
MAGIC_BOOM_DIV = 10                     # (owner 2026-12-14) its hit: INT / 10 (rounded down)


# (owner 2026-12-14) candles: the blue 5 MP a flame, 1 + INT / 4; the red 3 MP, 5 + INT / 2 (rounded down, at most
# 255); twice that on FIRE_WEAK (Stalfos, Gibdos, Ghinis, Peahats, Pols Voices); Pols Voices now take fire (their
# mask, bank 4 $9C31: LDA #$FE - its fire bit $20 off)
CANDLE_MP = {1: 5, 2: 3}
BOOKING = 0x6011                        # (save RAM, free) set while the book's flame starts (the candle's MP not paid)
FLAMEBK = 0x6090                        # (0.140; save RAM: file 3's items' last bytes, free - 0.141: was $601A, file 1's
                                        #  saved items) + 0 / + 1: the flame in slot $10 / $11 the book's (not 0)
CANDLE_SELF = 1                         # (0.140, owner 2026-12-17) a candle's flame on Link: base damage (the book's 0)
STUBS = {}                              # (z1rpg.banksafe: the hit routines' bank-4 addresses, their JSRs made safe)
CANDLE_BASE = {1: 1, 2: 5}
FIRE_WEAK = (0x2A, 0x30, 0x21, 0x22, 0x1A, 0x16)   # Stalfos, Gibdo, Ghini (2), Peahat, Pols Voice: flames x2
MANHANDLA = 0x3C
FIRE_SHOT = FIRE_WEAK + (MANHANDLA,)    # (owner 2026-12-15) the Fire Rod's shot x2 (and flames x2 on Manhandla too)
# (owner 2026-12-15) the Ice Rod x2: Zora, Leevers, Wizzrobes, Like Like, Zol, Digdoggers (the little ones, one, three)
ICE_WEAK = (0x11, 0x0F, 0x10, 0x23, 0x24, 0x17, 0x13, 0x18, 0x38, 0x39)
WIZZROBES = (0x23, 0x24)                # (owner 2026-12-15) of the rods only the Ice Rod hurts them (not the Fire Rod)


def apply(rom: bytearray) -> None:
    """Bank 4: DKF (Darknuts' update, $9B53: LDA #0 / STA $3D,X - their stun cleared every frame: kept while the
    broom's DKF is on); BDMG (a boomerang's hit, WRAM $7C0E: LDA #0 / STA $07 - the magical boomerang's INT / 10).
    Bank 5: MBT (the boomerang's throw, $8E53: LDA #$10 / STA $AC,X): the magical one costs MAGIC_BOOM_MP; without
    it, a free throw whose hit does 0 (MBF)."""
    from . import rom as R, space
    from .asm import Asm
    from .stats import INT
    a = Asm(space.next_free(rom, "bank4"))
    a.label("dkf").abs(0xAD, DKF).br(0xD0, "dk_r").b(0xA9, 0x00, 0x95, 0x3D)
    a.label("dk_r").b(0x60)
    a.label("bdmg").b(0xA9, 0x00).abs(0xAC, 0x0675).br(0xF0, "bd_s").abs(0xAC, MBF).br(0xD0, "bd_s").abs(0xAD, INT).b(0xA0, 0xFF, 0x38)
    a.label("bd_l").b(0xC8, 0xE9, MAGIC_BOOM_DIV).br(0xB0, "bd_l").b(0x98)
    a.label("bd_s").b(0x85, 0x07, 0x60)
    # CDMG (0.145: at a flame's or bomb's hit - WRAM $7D18, its JSR $7C16, through z1rpg.banksafe's CD - not at the
    # check's start, $7CE4, which runs for every monster and both flame slots every frame: lag; X the monster; Y
    # kept): a flame's ($09 $20) - the candle's damage
    a.label("cdmg").b(0xA5, 0x09, 0xC9, 0x20).br(0xD0, "cd_x").b(0x98, 0x48).abs(0xAD, INT).abs(0xAC, 0x065B).b(0xC0, 0x02).br(0xF0, "cd_r")
    a.b(0x4A, 0x4A, 0x18, 0x69, CANDLE_BASE[1]).abs(0x4C, "cd_c")
    a.label("cd_r").b(0x4A, 0x18, 0x69, CANDLE_BASE[2])
    a.label("cd_c").br(0x90, "cd_t").b(0xA9, 0xFF)
    a.label("cd_t").abs(0xBC, 0x034F)
    for k, t in enumerate(FIRE_SHOT):                   # (flames: FIRE_WEAK and, owner 2026-12-15, Manhandla)
        a.b(0xC0, t).br(0xF0, "cd_2")
    from . import newenemies as NE
    if NE.on():                                         # (the test branch: a dark Octorok fire weak)
        a.b(0xC0, NE.OCT_SLOW).br(0xF0, "cd_dk").b(0xC0, NE.OCT_FAST).br(0xD0, "cd_s")
        a.label("cd_dk").b(0x48).abs(0xAD, NE.DARKF).br(0xD0, "cd_d1").b(0x68).abs(0x4C, "cd_s")
        a.label("cd_d1").b(0x68).abs(0x4C, "cd_2")
    a.br(0xD0, "cd_s")
    a.label("cd_2").b(0x0A).br(0x90, "cd_s").b(0xA9, 0xFF)
    a.label("cd_s").b(0x85, 0x07, 0x68, 0xA8)
    a.label("cd_x").b(0x60)
    code = a.final()
    assert space.alloc(rom, "bank4", code) == a.org
    c = R.find(rom, 1, bytes.fromhex("20fb7df00d20167cbdb2042509"), "abilities: a flame's hit") + 5
    STUBS["cdmg"] = a.labels["cdmg"]
    R.patch(rom, 1, c, bytes.fromhex("20167c"), bytes([0x20]) + a.labels["cdmg"].to_bytes(2, "little"),
            "abilities: a flame's hit")
    c = R.find(rom, 4, bytes.fromhex("bde40320db77a9fe9db204"), "abilities: the Pols Voice's mask") + 6
    R.patch(rom, 4, c, bytes.fromhex("a9fe"), bytes([0xA9, 0xDE]), "abilities: the Pols Voice's mask")
    c = R.find(rom, 4, bytes.fromhex("20d079a900953da908"), "abilities: the Darknuts' stun") + 3
    R.patch(rom, 4, c, bytes.fromhex("a900953d"), bytes([0x20]) + a.labels["dkf"].to_bytes(2, "little"),
            "abilities: the Darknuts' stun")
    c = R.find(rom, 1, bytes.fromhex("a9008507a910953d"), "abilities: a boomerang's hit")
    STUBS["bdmg"] = a.labels["bdmg"]
    R.patch(rom, 1, c, bytes.fromhex("a9008507"), bytes([0x20]) + a.labels["bdmg"].to_bytes(2, "little"),
            "abilities: a boomerang's hit")
    from .stats import MP
    b = Asm(space.next_free(rom, "bank5"))
    # (owner 2026-12-14) under MAGIC_BOOM_MP it still flies, free, but its hit does 0 (it only stuns): MBF
    b.label("mbt").b(0xA9, 0x00).abs(0x8D, MBF).abs(0xAD, 0x0675).br(0xF0, "mb_ok").abs(0xAD, MP)
    from .stats import BCOST, CCOSTS                # (0.163: the costs less INT / 10, stats' DRAW)
    b.abs(0xCD, BCOST).br(0x90, "mb_f").abs(0xED, BCOST).abs(0x8D, MP).abs(0x4C, "mb_ok")
    b.label("mb_f").abs(0xEE, MBF)
    b.label("mb_ok").b(0xA9, 0x10, 0x95, 0xAC, 0x60)
    b.label("mb_no").b(0x68, 0x68, 0x60)
    # CCOST (a flame's start, WRAM $7166: LDA #1 / STA $0513 - the blue candle's once a screen): the candle's MP;
    # without it, no flame
    b.label("ccost")
    b.b(0xA9, 0x00).abs(0x9D, FLAMEBK - 0x10)    # (0.140: the slot's flame a candle's - X the slot, $10/$11)
    from . import upgrade
    upgrade.candle(b)                           # (owner 2026-12-15: the upgrade woman's candle)
    b.abs(0xAC, 0x065B).abs(0xAD, MP).abs(0xD9, CCOSTS).br(0x90, "mb_no").abs(0xF9, CCOSTS)
    b.abs(0x8D, MP).b(0xA9, 0x01).abs(0x8D, 0x0513).b(0x60)
    b.label("cc_mp").b(0, CANDLE_MP[1], CANDLE_MP[2])
    code = b.final()
    assert space.alloc(rom, "bank5", code) == b.org
    # (owner 2026-12-14: the Fire Rod with the book crashed) the book's flame comes through the same start ($714F,
    # from the fixed bank's $F3EA: JSR $714F - the wand's shot's end, with whatever bank is in: bank 4 when the shot
    # hit a monster) - so the start's JSR goes to a fixed-bank stub: in the book's flame (BOOKING, set around that
    # JSR) nothing (the caller restores $0513 itself); else, the candle (bank 5 in), CCOST
    k = Asm(space.next_free(rom, "fixed4"))
    # (0.140) the book's: BOOKING's (not 0) kept in the slot's FLAMEBK byte - its flame the book's
    k.label("cs").abs(0xAD, BOOKING).br(0xF0, "cs_c").abs(0x9D, FLAMEBK - 0x10).b(0x60)
    k.label("cs_c").abs(0x4C, b.labels["ccost"])
    kc = k.final()
    assert space.alloc(rom, "fixed4", kc) == k.org
    w = Asm(space.next_free(rom, "fixed3"))
    w.label("bw").abs(0xEE, BOOKING).abs(0x20, 0x714F).abs(0xCE, BOOKING).b(0x60)
    wc = w.final()
    assert space.alloc(rom, "fixed3", wc) == w.org
    c = R.find(rom, 7, bytes.fromhex("a9008d1305204f71688d1305"), "abilities: the book's flame")
    R.patch(rom, 7, c + 5, bytes.fromhex("204f71"), bytes([0x20, w.org & 0xFF, w.org >> 8]), "abilities: the book's flame")
    c = R.find(rom, 1, bytes.fromhex("a9018d1305a900"), "abilities: a flame's start")
    R.patch(rom, 1, c, bytes.fromhex("a9018d1305"), bytes([0x20, k.org & 0xFF, k.org >> 8, 0xEA, 0xEA]),
            "abilities: a flame's start")
    c = R.find(rom, 5, bytes.fromhex("a91095acac7506"), "abilities: the boomerang's throw")
    R.patch(rom, 5, c, bytes.fromhex("a91095ac"), bytes([0x20]) + b.labels["mbt"].to_bytes(2, "little"),
            "abilities: the boomerang's throw")
