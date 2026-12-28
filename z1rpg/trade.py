"""The trade people (owner 2026-12-14): caves become people who want a quest item, one at a time.

Each trade's cave becomes the letter cave's kind (dest $18: a person - the old man, $72 - one ware, gone once it is
taken: the screen's own taken bit). Entering (InitCave, bank 1 $862F: LDA $03 / ASL / ROL / ROL, the cave's flags -
LDX #TCAVE / JSR GATE; TCAVE does them): the trade's words and no ware, or the reward once traded. B pressed there
with the wanted quest item in use (stats' DRAW: z1rpg.quest's slot, QSEL) takes the item (its QOWN bit) and marks
the trade (its own saved bit); the reward appears in the middle place for Link to grab.

The words are built from what the trade holds (owner 2026-12-14: "BRING ME A <wanted> AND I'LL GIVE YOU THE
<reward>." - by seed once rewards are placed), each its own quote (z1rpg.quotes).

  (owner 2026-12-28: the rewards as now)
  G5 ($64, a potion shop): an old man; the broom for an arrow (the next the player lacks).
  A2 ($01, a door repair - behind a wall to bomb; owner 2026-12-21, was A11): a Peahat; the pineapple for the red
     bomb upgrade.
  A5 ($04, a potion shop; owner 2026-12-21, was C2): an old man; the hibiscus for a ring (the next).
  G9 ($68, a door repair - behind a wall to bomb): an old man; the magnifying lens for a ring (the next).
  H7 ($76, a money making game - behind a wall to bomb): an old woman; the necklace for the Fire Rod (its own item,
     z1rpg.stick's FIRE_ROD_ITEM).
The old man takes the trade person's look while Link is in that cave (DRAW's upkeep: his sprite's frame, WRAM FRAMES
$7594 + $73, made the person's - the Peahat's $1A, the potion shop's old woman $74 - and his own anywhere else).
The traded flags: DONE ($0678, an inventory byte the game never uses, saved with the file), one bit a trade.
A quest item as a reward is ware $3E (QREWARD: cave wares go up to $3E): bank 8's MCG draws the trade's quest item
on this screen (its picture and palette), BOOST gives its QOWN bit.
"""
from . import rom as R
from .gate import GATE, ARG
from .quest import QOWN, BAIT_SLOT
from .stats import QSEL
from .stick import FIRE_ROD_ITEM

DEST = 0x18                             # the letter cave's: an old man, one ware, taken once
LEVEL_BLOCK_DEST = 0x8480               # bank 6: the overworld screens' cave dest (bits 2-7)
WARE_MID, NONE = 0x0423, 0x3F
FRAMES, OLD_MAN, PEAHAT = 0x7594, 0x72, 0x1A
SWORD, MAGICAL = 0x01, 0x03
ARROWS, RING, RED_BOMB = 0x08, 0x12, 0x2B    # (progressive: the next arrow / ring the player lacks)
QREWARD = 0x3E                          # (a quest item as a ware: the cave's trade's reward, by screen - bank 8's
                                        #  MCG draws it, BOOST gives its QOWN bit; cave wares go up to $3E)
BROOM_ITEM, PINEAPPLE_ITEM = (QREWARD, 2), (QREWARD, 4)
OLD_WOMAN = 0x74                        # (the potion shop's)
CHARS = {**{str(d): d for d in range(10)}, **{chr(65 + i): 10 + i for i in range(26)}, " ": 0x24, ",": 0x28,
         "!": 0x29, "'": 0x2A, ".": 0x2C, "?": 0x2E, "-": 0x2F}

# (screen, its dest before, wanted quest item (z1rpg.quest's number), traded flag (address, bit; saved with the
#  file), reward item, reward's name, the person: None the old man, else a type whose first frame he wears)
DONE = 0x0678                           # (an inventory byte the game never uses: saved with the file)
TRADES = (                              # (owner 2026-12-28: the rewards)
    (0x64, 0x1A, 2, (DONE, 0x08), ARROWS, "ARROWS", None),                 # G5, the potion shop
    (0x01, 0x17, 4, (DONE, 0x10), RED_BOMB, "RED BOMBS", PEAHAT),          # A2, a door repair
    (0x04, 0x1A, 5, (DONE, 0x01), RING, "RING", None),                     # A5, a potion shop
    (0x68, 0x17, 6, (DONE, 0x02), RING, "RING", None),                     # G9, a door repair
    (0x76, 0x16, 3, (DONE, 0x04), FIRE_ROD_ITEM, "FIRE ROD", OLD_WOMAN),   # H7, a money making game
)
SWORD_CAVES = (0x6C, 0x6D)              # (the white and magical sword caves' people: the seed's triforce pieces wanted)
# quest items on a dungeon floor (z1rpg.roomext's EXTRA, code QREWARD): (room, quest item) - owner 2026-12-14:
# Level 2's cellar $15, the necklace
# (owner 2026-12-28) Level 1's Goriyas $44 the broom, Level 2's cellar the pineapple, Level 5's $34 the hibiscus, Level
# 7's $39 the necklace, Level 8's book cellar $6F the lens
FLOOR_QUEST = [(1, 0x44, 2), (2, 0x15, 4), (5, 0x34, 5), (7, 0x39, 3), (8, 0x6F, 6)]    # (level, room, quest item)
SCREEN_QUEST = []                       # (z1rpg.rando) quest items in overworld caves and shops: (screen, quest item)
WHERE = {}                              # (z1rpg.rando) a cave entrance's screen -> where the overworld shuffle put it
# (owner 2026-12-14) the pool shop slots (dest, ware slot): their item is sold once - the same item in every shop of
# that kind, gone from all of them once bought (POOL: an inventory byte the game never uses, saved with the file;
# bit k slot k). A: arrows, B: blue candle, C: magic shield, D (the blue ring shop): blue ring, bait
POOL = 0x0679
POOL_SLOTS = ((0x1D, 2), (0x1E, 2), (0x1F, 0), (0x20, 1), (0x20, 2))
PERSON0 = 0x6A                          # (a cave's person: $6A + its dest - $10)
ITEM_NAMES = {2: "BROOM", 3: "NECKLACE", 4: "PINEAPPLE", 5: "HIBISCUS", 6: "MAGNIFYING LENS"}
_quotes = {}
_orig = {}
HINT = []                               # (z1rpg.dshuffle's extra dungeon entrances) the Lost Hills old man's new words
LOST_HILLS = 0x15                       # (his cave's dest: B13)


def words(rows) -> bytes:
    """The game's quote text: each row centred in 24 ($25 skips), line ends $80 / $40, the last $C0."""
    out = []
    for k, row in enumerate(rows):
        assert len(row) <= 24, row
        line = [0x25] * ((24 - len(row)) // 2) + [CHARS[c] for c in row]
        line[-1] |= 0xC0 if k == len(rows) - 1 else (0x80 if k == 0 else 0x40)
        out += line
    return bytes(out)


def wrap(words_, width=24):
    rows, row = [], ""
    for w in words_.split():
        if row and len(row) + 1 + len(w) > width:
            rows.append(row)
            row = w
        else:
            row = f"{row} {w}" if row else w
    return rows + [row]


# (owner 2026-12-14) how a reward is named in the words: a sword (progressive) "A BETTER WEAPON"; an item with
# upgrades by its kind - "A CANDLE", "A RING", "A BOOMERANG", "AN ARROW"; anything else "THE <its name>"
KINDS = {0x01: "A BETTER WEAPON", 0x02: "A BETTER WEAPON", 0x03: "A BETTER WEAPON", 0x06: "A CANDLE",
         0x07: "A CANDLE", 0x12: "A RING", 0x13: "A RING", 0x1D: "A BOOMERANG", 0x1E: "A BOOMERANG",
         0x08: "AN ARROW", 0x09: "AN ARROW"}


def phrase(item, name: str) -> str:
    if isinstance(item, tuple):
        return "THE " + ITEM_NAMES[item[1]]
    return KINDS.get(item, "THE " + name)


def text(want: int, reward: str):
    """The words: the reward ("THE <name>", "A BETTER WEAPON", ...) on the last row when the rest fits two rows of 24,
    else wrapped."""
    head = wrap(f"BRING ME A {ITEM_NAMES[want]} AND I'LL GIVE YOU")
    for rw in (reward, "A RELIC"):              # (owner 2026-12-27 bug: a relic's name too long - "THE BOMB BAG OF
        rows = head + [rw + "."] if len(head) <= 2 and len(rw) < 24 else \
            wrap(f"BRING ME A {ITEM_NAMES[want]} AND I'LL GIVE YOU {rw}.")      # REPLENISHMENT" after a long want)
        if len(rows) <= 3 and all(len(r) <= 24 for r in rows):
            return rows
    raise AssertionError(rows)


def code(item) -> int:
    return item[0] if isinstance(item, tuple) else item


# (owner 2026-12-14) the take-any caves (dest $11): their middle ware the MP up (QREWARD, z1rpg.quest's MP_UP)
TAKE_ANY, TAKE_ANY_DEST = (0x06, 0x20, 0x2C, 0x2F, 0x3A, 0x47, 0x7B), 0x11


def where(screen: int) -> int:
    """Where a cave's entrance is in this game (z1rpg.rando's overworld shuffle moves them; else where it was)."""
    return WHERE.get(screen, screen)


def reward_tables(a) -> None:
    """Bank 8: the quest items as wares and floor items, by level ($10: 0 the overworld) and screen or room ($EB) -
    tq_lvl, tq_scr, tq_num (the quest item); TQ (MCG, BOOST): Y the quest item here (0 if none; X lost). Then the
    pool shop slots' upkeep (TCAVE's TP)."""
    from .quest import MP_UP
    q = [(0, where(screen), item[1]) for screen, _, _, _, item, _, _ in TRADES if isinstance(item, tuple)]
    q += [(lv, rm, n) for lv, rm, n in FLOOR_QUEST] + [(0, s, n) for s, n in SCREEN_QUEST]
    from . import gambit_rpg                    # (the test branch: the old men's and gambitomized shops' quest items)
    q += gambit_rpg.quest_places()
    from .owquest import FULL_WHERE             # (0.237: the full mixed deal - TAKE_ANY already its screens)
    q += [(0, screen if FULL_WHERE else where(screen), MP_UP) for screen in TAKE_ANY]
    from . import upgrade                               # (owner 2026-12-15: the upgrade woman's ware)
    q += [(0, where(upgrade.SCREEN), upgrade.UPG_Q)]
    assert len(q) < 255, "trade: too many quest item places"
    a.label("TQ").b(0xA2, 0x00)
    a.label("tq_l").abs(0xBD, "tq_scr").b(0xC9, 0xFF).br(0xF0, "tq_f").b(0xC5, 0xEB).br(0xD0, "tq_n")
    a.abs(0xBD, "tq_lvl").b(0xC5, 0x10).br(0xF0, "tq_f")
    a.label("tq_n").b(0xE8).br(0xD0, "tq_l")
    a.label("tq_f").abs(0xBC, "tq_num").b(0x60)
    a.label("tq_lvl").b(*[lv for lv, _, _ in q], 0)
    a.label("tq_scr").b(*[sc for _, sc, _ in q], 0xFF)
    a.label("tq_num").b(*[n for _, _, n in q], 0)
    # (owner 2026-12-14) TP (TCAVE, the overworld's caves): a pool shop slot whose item was bought shows nothing
    a.label("TP").b(0xA5, 0x10).br(0xD0, "tp_x")
    if gambit_rpg.CUR:                          # (the test branch: a gambitomized shop - none of the pool slots')
        a.abs(0xAD, gambit_rpg.GT_G).br(0xD0, "tp_x")
    a.b(0xA0, len(POOL_SLOTS) - 1)
    a.label("tp_l").abs(0xAD, 0x0350).abs(0xD9, "tp_p").br(0xD0, "tp_n").abs(0xAD, POOL).abs(0x39, "tp_b")
    a.br(0xF0, "tp_n").abs(0xBE, "tp_s").b(0xA9, NONE).abs(0x9D, 0x0422).b(0xA9, 0x00).abs(0x9D, 0x0430)   # (no price)
    a.label("tp_n").b(0x88).br(0x10, "tp_l")
    a.label("tp_x").b(0x60)
    a.label("tp_p").b(*[PERSON0 + dest - 0x10 for dest, _ in POOL_SLOTS])
    a.label("tp_s").b(*[slot for _, slot in POOL_SLOTS])
    a.label("tp_b").b(*[1 << k for k in range(len(POOL_SLOTS))])


def routines(a) -> None:
    """Bank 8: TCAVE (the cave's start). The quote numbers: quotes_for's, set before bank 8 is built."""
    a.label("TCAVE").b(0xA5, 0x10).br(0xF0, "tc_go").abs(0x4C, "tc_x")
    a.label("tc_go")
    if "hint" in _quotes:                               # (owner 2026-12-15) the Lost Hills old man: the levels with
        a.abs(0xAD, 0x0350).b(0xC9, PERSON0 + LOST_HILLS - 0x10).br(0xD0, "tc_h")    # more than one way in
        a.b(0xA9, 2 * _quotes["hint"]).abs(0x8D, 0x0415).abs(0x4C, "tc_x")
        a.label("tc_h")
    from . import upgrade                               # (owner 2026-12-15) the upgrade woman (H6)
    upgrade.tcave(a, upgrade.CUR["quote"])
    # (owner 2026-12-14) the sword caves' people (z1rpg.tweaks: their swords want triforce pieces): their own words
    for k, person in enumerate(SWORD_CAVES):
        a.abs(0xAD, 0x0350).b(0xC9, person).br(0xD0, f"tc_s{k}").b(0xA9, 2 * _quotes.get(("sword", k), 0))
        a.abs(0x8D, 0x0415).abs(0x4C, "tc_x")
        a.label(f"tc_s{k}")
    for k, (screen, _, _, (flag, bit), item, _, _) in enumerate(TRADES):
        a.b(0xA5, 0xEB, 0xC9, where(screen)).br(0xD0, f"tc_n{k}")
        a.b(0xA9, 2 * _quotes.get(k, 0)).abs(0x8D, 0x0415)
        a.b(0xA0, NONE).abs(0xAD, flag).b(0x29, bit).br(0xF0, f"tc_w{k}").b(0xA0, code(item))
        a.label(f"tc_w{k}").abs(0x8C, WARE_MID).abs(0x4C, "tc_x")
        a.label(f"tc_n{k}")
    from . import cavequote                             # (owner 2026-12-16) the wood sword and letter caves' words
    cavequote.tcave(a)
    from . import bonus
    bonus.shop_words(a)
    a.label("tc_x").abs(0x20, "TP").b(0xA5, 0x03, 0x0A, 0x2A, 0x2A, 0xBA).abs(0x9D, ARG).b(0x60)


def trade(a, done: str, sound: str) -> None:
    """In DRAW, B just pressed, no submenu: in a trade cave with its wanted item in use, the trade."""
    from .luck import LUCK
    a.b(0xA5, 0x10).br(0xD0, "tr_q").b(0xA5, 0x12, 0xC9, 0x0B).br(0xD0, "tr_q")
    a.abs(0xAD, 0x0656).b(0xC9, BAIT_SLOT).br(0xF0, "tr_go")
    a.label("tr_x").abs(0x4C, done)
    from .abilities import QPREV
    a.label("tr_q").abs(0xAD, 0x0656).abs(0xCD, QPREV).br(0xD0, "tr_x")   # (0.161: B was another item till now)
    a.abs(0x4C, "qab")                                  # (not in a trade cave: the quest item's power, z1rpg.abilities)
    a.label("tr_go")
    for k, (screen, _, want, (flag, bit), item, _, _) in enumerate(TRADES):
        own = 1 << want
        a.b(0xA5, 0xEB, 0xC9, where(screen)).br(0xD0, f"tr_n{k}").abs(0xAD, QSEL).b(0xC9, want).br(0xD0, f"tr_f{k}")
        a.abs(0xAD, QOWN).b(0x29, own).br(0xF0, f"tr_f{k}")
        a.abs(0xAD, QOWN).b(0x29, 0xFF ^ own).abs(0x8D, QOWN)
        a.abs(0xAD, flag).b(0x09, bit).abs(0x8D, flag)
        a.abs(0xEE, LUCK).br(0xD0, f"tr_l{k}").abs(0xCE, LUCK)             # (owner 2026-12-16) luck + 1, at most 255
        a.label(f"tr_l{k}").b(0xA9, code(item)).abs(0x8D, WARE_MID).abs(0x4C, sound)
        a.label(f"tr_f{k}").abs(0x4C, done)
        a.label(f"tr_n{k}")
    a.abs(0x4C, done)


def upkeep(a) -> None:
    """In DRAW: the old man wears his trade's person's frame in that trade's cave, else his own."""
    a.b(0xA9, _orig.get("frame", 0x58)).abs(0x8D, FRAMES + OLD_MAN + 1)
    a.b(0xA5, 0x10).br(0xD0, "tu_x").b(0xA5, 0x12, 0xC9, 0x0B).br(0xD0, "tu_x")
    for k, (screen, _, _, _, _, _, person) in enumerate(TRADES):
        if person is None:
            continue
        a.b(0xA5, 0xEB, 0xC9, where(screen)).br(0xD0, f"tu_n{k}").abs(0xAD, FRAMES + person + 1)
        a.abs(0x8D, FRAMES + OLD_MAN + 1)
        a.label(f"tu_n{k}")
    a.label("tu_x")


def quotes_for(rom: bytearray, pieces=(4, 8)) -> None:
    """The trades' words: their quote numbers (before bank 8's routines are built)."""
    from . import quotes
    _orig["frame"] = wram(rom, FRAMES + OLD_MAN + 1)
    for k, n in enumerate(pieces):                      # (owner 2026-12-14)
        _quotes[("sword", k)] = quotes.add(rom, wrap(f"COME BACK WITH {n} TRIFORCE PIECES."))
    for k, (_, _, want, _, _, reward, _) in enumerate(TRADES):
        _quotes[k] = quotes.add(rom, text(want, phrase(TRADES[k][4], reward)))
    _quotes.pop("hint", None)
    if HINT:
        _quotes["hint"] = quotes.add(rom, wrap(HINT[0]))


def wram(rom, addr) -> int:
    return rom[R.off(1, addr + 0x3870)]


def apply(rom: bytearray, g) -> None:
    from .owquest import FULL_WHERE             # (0.237: the mixed overworld's full deal moved the trades' caves)
    for screen, was, *_ in TRADES:
        o = R.off(6, LEVEL_BLOCK_DEST + FULL_WHERE.get(screen, screen))
        assert rom[o] >> 2 == was, f"trade: screen {screen:#x} is not dest {was:#x}"
        rom[o] = (rom[o] & 0x03) | (DEST << 2)
    # (owner 2026-12-14) a pool shop slot's purchase (bank 1 $8912: LDA $0422,X / AND #$3F, the bought ware; X its
    # slot) - PB: its POOL bit set
    from . import space
    from .asm import Asm
    b = Asm(space.next_free(rom, "bank1"))
    from . import gambit_rpg
    b.label("pb")
    if gambit_rpg.CUR:                          # (the test branch: a gambitomized shop's purchase - no pool slot's)
        b.abs(0xAD, gambit_rpg.GT_G).br(0xD0, "pb_e")
    b.b(0xA0, len(POOL_SLOTS) - 1)
    b.label("pb_l").abs(0xAD, 0x0350).abs(0xD9, "pb_p").br(0xD0, "pb_n").b(0x8A).abs(0xD9, "pb_s").br(0xD0, "pb_n")
    b.abs(0xAD, POOL).abs(0x19, "pb_b").abs(0x8D, POOL)
    b.label("pb_n").b(0x88).br(0x10, "pb_l")
    b.label("pb_e").abs(0xBD, 0x0422).b(0x29, 0x3F, 0x60)
    b.label("pb_p").b(*[PERSON0 + dest - 0x10 for dest, _ in POOL_SLOTS])
    b.label("pb_s").b(*[slot for _, slot in POOL_SLOTS])
    b.label("pb_b").b(*[1 << k for k in range(len(POOL_SLOTS))])
    code = b.final()
    assert space.alloc(rom, "bank1", code) == b.org
    old = bytes.fromhex("bd2204293f48a9ff9d2204")
    c = R.find(rom, 1, old, "trade: a shop's purchase")
    R.patch(rom, 1, c, old[:5], bytes([0x20, b.org & 0xFF, b.org >> 8, 0xEA, 0xEA]), "trade: a shop's purchase")
    old = bytes.fromhex("a5030a2a2a0500")
    c = R.find(rom, 1, old, "trade: the cave's flags")
    R.patch(rom, 1, c, old[:5], bytes([0xA2, g.fn("TCAVE"), 0x20, GATE & 0xFF, GATE >> 8]), "trade: the cave's flags")
