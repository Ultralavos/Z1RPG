"""(owner 2026-12-20) The overworld quest flag ("owquest", ZORA's C01 Overworld Quest): 1Q (the first quest's overworld, as
ever), 2Q (the second quest's), 1Q mixed, 2Q mixed, random (one of the four a seed, its own stream). Played from a
first-quest file, so every shown secret has quest bits 0 and every hidden one 3 (never shown).

  2Q: the game's own second-quest writes (gambit.overworld.second_quest: seven entrances, A12's monsters, A12's, D13's
      and H5's layouts) and its twenty second-quest secrets shown, the eleven first-quest ones gone; A12 and E3 keep no
      entrance (the first quest's Level 5 and 7 doors, ZORA's leftovers); the recorder opens the second quest's ten
      lakes and not E3's (its list's first entry off, its quest test turned round: ZORA's OW-QST-04).
  1Q mixed (owner 2026-12-21): Levels 7-9 and the magical sword cave each at its first- or second-quest place (50/50;
      Level 7 at B10 leaves E3's lake shut), the take-any caves on 3 of 6 places, the potion shop and four secrets on
      5 of the 18 secret places left (_deal_1q); the dealt places shown, the rest hidden; each keeps its inner palette. The recorder opens every
      listed screen where a secret was dealt, E3 too; D13 takes its second-quest lake (OW-MIX-04).
  2Q mixed (owner 2026-12-21): the seven second-quest entrances on ordinary screens (OW-QST-01: Level 3 at D5), Level 5
      at B12, Level 6 at D1; Levels 7-9, the magical sword cave and the take-any caves as 1Q mixed; the second quest's
      eleven other secret caves, one at A12 (never a fountain), ten on 10 of the 16 secret places left (_deal_2q).

The cave walk, the overworld shuffle and the logic then read the overworld as written. The magical sword cave moves in
all but 1Q (2Q: A10)."""
import random

MODES = ("1q", "2q", "1qmix", "2qmix", "random")
FIRST_SECRETS = (5, 33, 39, 44, 71, 98, 103, 107, 109, 113, 123)
SECOND_SECRETS = (0, 2, 6, 9, 17, 21, 24, 25, 27, 32, 41, 43, 48, 58, 83, 88, 96, 108, 110, 114)
SECRETS = FIRST_SECRETS + SECOND_SECRETS
SECOND_REGULAR = {14: 0x7B, 15: 0x83, 34: 0x84, 52: 0x0F, 60: 0x0B, 69: 0x12, 116: 0x7A}   # (table B: code, palette)
LEFTOVERS = (11, 66)                    # (A12, E3: the first quest's Level 5 and 7 doors - none in 2Q)
D13 = 60
RECORDER_LIST = 0xEF66                  # bank 7: eleven screens, the first works in the first quest
RECORDER_TEST = 0xEFA2                  # bank 7: BEQ (the others want the second quest) - BNE turns it round
MAGICAL = 0x13


def resolve(mode: str, seed: int) -> str:
    if mode == "random":
        return random.Random(f"z1rpg-owquest-{seed}").choice(MODES[:4])
    return mode if mode in MODES else "1q"


def apply(rom: bytearray, mode: str, seed: int, shuffle: str = "none", armos: bool = False, anyroads: bool = False) -> None:
    """The overworld quest into the ROM (its overworld tables and the recorder's list and test); with the overworld
    shuffle's "dungeons" on a mixed one, the levels onto both quests' door screens (place_dungeons)."""
    from gambit import overworld as O
    from . import rom as R
    FULL_WHERE.clear()                      # (0.237: only the full mixed deal's - never a build's before)
    deal = lambda m: full_deal(random.Random(f"z1rpg-owfull-{seed}" + (f"-{ATTEMPT}" if ATTEMPT else "")), rom, m,
                               armos, anyroads)
    if mode in (None, "1q"):
        if shuffle == "all":                # (0.238, owner 2026-12-22: the same deal - the quest's own entrances)
            deal("1q")
        return
    lst, test = R.off(7, RECORDER_LIST), R.off(7, RECORDER_TEST)
    R.expect(rom, test - 10, bytes.fromhex("c000d00568d01bf00368f016"), "owquest: the recorder's quest test")
    R.expect(rom, lst, bytes(O.RECORDER_SCREENS), "owquest: the recorder's screens")
    rom[test] = 0xD0                        # (the second quest's lakes in a first-quest file)
    if mode == "2q":
        rom[:] = O.second_quest(rom)
        for s in range(128):
            if rom[O.F + s] >> 6 == 1:
                rom[O.B + s] &= 0x03
            rom[O.F + s] &= 0x3F
        for s in LEFTOVERS:
            rom[O.B + s] &= 0x03
        rom[lst] = 0xFF
        if shuffle == "all":                # (0.238)
            deal("2q")
        return
    rng = random.Random(f"z1rpg-owquest-deal-{seed}")
    FULL_WHERE.clear()
    if shuffle == "all":                    # (0.237, owner 2026-12-21: the full shuffle's own deal - full_deal)
        if mode == "2qmix":
            for s, v in SECOND_REGULAR.items():
                rom[O.B + s] = v
        rom[O.D + D13] = 0x7B
        rom[O.A + D13] = 0x72
        rom[O.F + D13] = 0x01
        deal(mode)
        return
    if mode == "1qmix":
        dealt = _deal_1q(rng, rom)
    else:
        dealt = _deal_2q(rng, rom)
        for s, v in SECOND_REGULAR.items():
            rom[O.B + s] = v
    if E3_LEVEL7_AT in dealt:               # (Level 7 at B10: E3's lake no entrance, its recorder entry off)
        rom[O.B + E3] &= 0x03
        rom[lst] = 0xFF
    if A12 in dealt:                        # (2Q mixed: Level 5 at B12 - A12's door one of the dealt caves)
        rom[O.B + A12] = dealt[A12] << 2 | (rom[O.B + A12] & 0x03)
    for s in SECRETS:
        if s in dealt:
            rom[O.B + s] = dealt[s] << 2 | (rom[O.B + s] & 0x03)
            rom[O.F + s] &= 0x3F
        else:
            rom[O.F + s] |= 0xC0
    for k in range(1, 11):                  # (a listed second-quest place with nothing dealt: off)
        if rom[lst + k] in SECOND_SECRETS and rom[lst + k] not in dealt:
            rom[lst + k] = 0xFF
    rom[O.D + D13] = 0x7B                   # (D13: its second-quest lake, as ZORA's OW-MIX-04)
    rom[O.A + D13] = 0x72
    rom[O.F + D13] = 0x01
    if shuffle == "dungeons":
        place_dungeons(rom, seed, mode)


def recorder_screens(rom: bytes) -> set:
    """The screens the recorder opens in a first-quest file (the list's first entry; the rest once the test is
    turned round)."""
    from . import rom as R
    lst = rom[R.off(7, RECORDER_LIST):R.off(7, RECORDER_LIST) + 11]
    out = {lst[0]} - {0xFF}
    if rom[R.off(7, RECORDER_TEST)] == 0xD0:
        out |= set(lst[1:]) - {0xFF}
    return out


def magical_screen(rom: bytes):
    """The shown screen of the magical sword cave (None if none)."""
    from gambit import overworld as O
    return next((s for s in range(128) if rom[O.B + s] >> 2 == MAGICAL and rom[O.F + s] >> 6 in (0, 1)), None)


# (owner 2026-12-21) 1Q mixed's deal: Level 7 E3 or B10, Level 8 G14 or G13, Level 9 A6 or A1, the magical sword cave
# C2 or A10 (50/50 each); the three take-any caves on 3 of A7, C1, C13, D11, E8 and H12; the potion shop (C8), the
# large secrets (G3, G12) and the medium secrets (G8, H2) on 5 of the 18 secret places left
E3, E3_LEVEL7_AT = 66, 25
PAIRS = ((109, 108), (5, 0), (33, 9))   # (the first quest's place, the second's: Levels 8 and 9, the magical sword)
TAKE_ANY_PLACES = (6, 32, 44, 58, 71, 123)
TAKE_ANY_FROM = (44, 71, 123)
REST_FROM = (39, 98, 107, 103, 113)     # (C8 the potion shop, G3 / G12 large, G8 / H2 medium secrets)


def _deal_1q(rng, rom) -> dict:
    """1Q mixed: {secret place: its cave} (owner 2026-12-21)."""
    from gambit import overworld as O
    code = lambda s: rom[O.B + s] >> 2
    dealt = {}
    if rng.random() < 0.5:
        dealt[E3_LEVEL7_AT] = code(E3)
    for first, second in PAIRS:
        dealt[rng.choice((first, second))] = code(first)
    assert len({code(s) for s in TAKE_ANY_FROM}) == 1, "owquest: the take-any caves"
    for s in rng.sample(TAKE_ANY_PLACES, 3):
        dealt[s] = code(TAKE_ANY_FROM[0])
    used = {E3_LEVEL7_AT} | {s for pr in PAIRS for s in pr} | set(TAKE_ANY_PLACES)
    rest = [s for s in SECRETS if s not in used]
    assert len(rest) == 18, "owquest: 1Q mixed's places"
    for s, c in zip(rng.sample(rest, len(REST_FROM)), [code(s) for s in REST_FROM]):
        dealt[s] = c
    return dealt


# (owner 2026-12-21) 2Q mixed's deal: Level 5 at B12 and Level 6 at D1 (Level 3 at D5: SECOND_REGULAR); Levels 7-9, the
# magical sword cave and the take-any caves as 1Q mixed; the second quest's other eleven secret caves: one at A12 (its
# Level 5 door), ten on 10 of the 16 secret places left
A12, B12, D1 = 11, 27, 48


def _deal_2q(rng, rom) -> dict:
    """2Q mixed: {secret place: its cave} (owner 2026-12-21)."""
    from gambit import overworld as O
    code = lambda s: rom[O.B + s] >> 2
    dealt = {B12: code(B12), D1: code(D1)}
    if rng.random() < 0.5:
        dealt[E3_LEVEL7_AT] = code(E3_LEVEL7_AT)
    for first, second in PAIRS:
        dealt[rng.choice((first, second))] = code(second)
    take = [s for s in SECOND_SECRETS if s in TAKE_ANY_PLACES]
    assert len({code(s) for s in take}) == 1 and len(take) == 3, "owquest: the second quest's take-any caves"
    for s in rng.sample(TAKE_ANY_PLACES, 3):
        dealt[s] = code(take[0])
    used = {E3_LEVEL7_AT, B12, D1} | {s for pr in PAIRS for s in pr} | set(TAKE_ANY_PLACES)
    codes = [code(s) for s in SECOND_SECRETS if s not in used]
    rest = [s for s in SECRETS if s not in used]
    assert len(codes) == 11 and len(rest) == 16, "owquest: 2Q mixed's places"
    rng.shuffle(codes)
    dealt[A12] = codes.pop()                # (owner 2026-12-21: A12 is never a fountain - its door always a cave)
    for s, c in zip(rng.sample(rest, len(codes)), codes):
        dealt[s] = c
    return dealt


def screens_of(rom: bytes, dest: int) -> tuple:
    """The shown screens whose entrance is this cave."""
    from gambit import overworld as O
    return tuple(s for s in range(128) if rom[O.B + s] >> 2 == dest and rom[O.F + s] >> 6 in (0, 1))


# (owner 2026-12-20) the overworld shuffle's "dungeons only" and "1-8 open": an open entrance needs no item to get to or
# to go in (on foot from the start, no raft, ladder, bombs, candle, bracelet or recorder)
SHUFFLES = ("none", "all", "dungeons", "open18", "random")
NO_ITEM = ("open", "waterfall", "armos", "grave", "stairs")
# (owner 2026-12-21) both quests' dungeon doors, 15 screens: the mixed quest's own Level 1-6 doors always take a level,
# the last three levels go to three of the other nine
FIRST_1Q = (0x37, 0x3C, 0x74, 0x45, 0x0B, 0x22)       # (D8, D13, H5, E6, A12, C3)
FIRST_2Q = (0x37, 0x3C, 0x34, 0x45, 0x1B, 0x30)       # (D8, D13, D5, E6, B12, D1)
SPOTS = (0x37, 0x3C, 0x74, 0x45, 0x0B, 0x22, 0x34, 0x1B, 0x30, 0x42, 0x19, 0x6C, 0x6D, 0x00, 0x05)
_open_cache = {}
ATTEMPT = 0                             # (z1rpg.build: place_dungeons' / the dungeons' deal's roll again while no beatable game)


def resolve_shuffle(mode: str, overworld: bool, seed: int) -> str:
    """The overworld shuffle as it takes effect (the old yes/no flag: "all"; random one of the four a seed)."""
    if mode in (None, "none") and overworld:
        return "all"
    if mode == "random":
        return random.Random(f"z1rpg-owshuffle-{seed}").choice(SHUFFLES[:4])
    return mode if mode in SHUFFLES else "none"


def kinds(rom: bytes, s: int) -> set:
    """How the screen's entrance place is reached by its layout (as gambit.overworld.ways_in, whatever its quest bits or
    cave)."""
    from gambit import overworld as O
    sq = {x for col in O.layout(rom, s) for x in col}
    out = {k for k, v in (("open", O.SQ_OPEN), ("bomb", O.SQ_BOMB), ("candle", O.SQ_TREE), ("bracelet", O.SQ_ROCK),
                          ("grave", O.SQ_GRAVE), ("stairs", O.SQ_STAIRS)) if v in sq}
    if s == O.WATERFALL:
        out.add("waterfall")
    arm = list(rom[O.ARMOS_SCREENS:O.ARMOS_SCREENS + 14])
    if s in arm[1:7] and O.SQ_ARMOS in O.layout(rom, s)[arm[7 + arm.index(s)] >> 4]:
        out.add("armos")
    if s in O.RECORDER_SCREENS:
        out.add("recorder")
    return out


def open_screens(rom: bytes, screens) -> set:
    """Of the screens, those whose entrance needs no item: a way in that wants none (not bombs, candle, bracelet or the
    recorder - and the recorder's lakes are recorder only) at a place Link walks to from the start with nothing."""
    from gambit import overworld as O, majors as M
    key = (bytes(rom[O.LEVEL_BLOCK:O.LEVEL_BLOCK + 0x300]), tuple(screens))
    if key in _open_cache:
        return _open_cache[key]
    ow = M.Overworld(bytes(rom))
    reached = ow.reach(set())
    gr = ow.graphs[False]
    out = set()
    for s in screens:
        k = kinds(rom, s)
        if not (k & set(NO_ITEM)) or (s in O.RECORDER_SCREENS and not (k & {"open", "armos", "grave"})):
            continue
        L = O.layout(rom, s)
        sq = [(c, r) for c in range(16) for r in range(11) if L[c][r] in (O.SQ_OPEN, O.SQ_GRAVE, O.SQ_STAIRS)]
        arm = list(rom[O.ARMOS_SCREENS:O.ARMOS_SCREENS + 14])
        if s in arm[1:7]:
            sq.append((arm[7 + arm.index(s)] >> 4, 4))
        nodes = ow.near(gr, s, sq) if sq else set()
        nodes = nodes or {(s, r) for r in range(gr["regions"][s].count)}
        if nodes & reached:
            out.add(s)
    _open_cache[key] = out
    return out


def place_dungeons(rom: bytearray, seed: int, mode: str) -> None:
    """(Dungeons only, a mixed overworld; owner 2026-12-21) The nine levels onto 9 of the 15 dungeon door screens of
    both quests: the quest's own Level 1-6 doors each roll a level (1Q mixed D8, D13, H5, E6, A12, C3; 2Q mixed D8,
    D13, D5, E6, B12, D1), the last three levels go to three of the other nine (the other quest's 1-6 doors, E3, B10,
    G13, G14, A1, A6) at random. A cave on a chosen screen moves to one of the door screens left, at random (shown);
    a door screen left with nothing closes (E3's and D13's lakes no entrance - their recorder
    entries off - H5 and C3 their second-quest caves, any other a medium secret; a secret place hidden again)."""
    from gambit import overworld as O
    from . import rom as R
    rng = random.Random(f"z1rpg-owdungeons-{seed}" + (f"-{ATTEMPT}" if ATTEMPT else ""))
    shown = lambda s: rom[O.F + s] >> 6 in (0, 1)
    dest = lambda s: rom[O.B + s] >> 2
    levels = []
    for s in range(128):
        if shown(s) and 1 <= dest(s) <= 9:
            levels.append(dest(s))
            rom[O.B + s] &= 0x03
    rng.shuffle(levels)
    first = FIRST_1Q if mode == "1qmix" else FIRST_2Q
    others = [s for s in SPOTS if s not in first]
    chosen = list(first) + rng.sample(others, len(levels) - len(first))
    displaced = []
    for s, lv in zip(chosen, levels):
        if shown(s) and dest(s) > 9:
            displaced.append(dest(s))
        rom[O.B + s] = lv << 2 | (rom[O.B + s] & 0x03)
        rom[O.F + s] &= 0x3F
    free = [s for s in SPOTS if s not in chosen and (not shown(s) or dest(s) == 0)]
    rng.shuffle(free)                       # (owner 2026-12-21: a displaced cave to any door screen left, at random)
    while displaced and free:
        s = free.pop()
        rom[O.B + s] = displaced.pop() << 2 | (rom[O.B + s] & 0x03)
        rom[O.F + s] &= 0x3F
    for s in (s for s in free if shown(s)):                         # (the rest close)
        if s in SECRETS:
            rom[O.F + s] |= 0xC0
        elif s in (0x42, D13):                                      # (a lake with no entrance)
            pass
        elif s in (0x22, 0x74):                                     # (C3, H5: the second quest's caves)
            rom[O.B + s] = SECOND_REGULAR[s]
        else:
            rom[O.B + s] = 0x21 << 2 | (rom[O.B + s] & 0x03)       # (a medium secret)
    hidden = [s for s in SECRETS if s not in SPOTS and not shown(s)]
    rng.shuffle(hidden)
    for code in displaced:                                          # (more caves than places left: secret places)
        s = hidden.pop()
        rom[O.B + s] = code << 2 | (rom[O.B + s] & 0x03)
        rom[O.F + s] &= 0x3F
    lst = R.off(7, RECORDER_LIST)
    for k, s in enumerate(O.RECORDER_SCREENS):                     # (the recorder: where there is an entrance)
        rom[lst + k] = s if shown(s) and dest(s) else 0xFF


# (0.237, owner 2026-12-21/22) The full shuffle on a mixed overworld ("all" with 1Q / 2Q mixed): the quest's own caves
# (1Q mixed the first quest's 72, 2Q mixed the second's 81) dealt by kind onto POOL - the 61 screens with a way in on
# both quests' maps - topped up from the 31 one-quest-only secret places (each place an equal chance, one at a time,
# till there is a place for every cave; the places not taken keep no secret). RPG off: first the wood sword cave on a
# POOL screen that needs no item. Then round and round: a level (an equal roll of the levels left), a shop (an equal
# roll of the kinds left: the potion shop, A, B, C, D), a secret (small, medium, large), a door repair, a money game,
# then a special group (an equal roll of those with caves left: take-any / trade / sword caves; hints and the letter
# cave; the enchanter woman (RPG on); the any roads (with that flag)) and one of its caves (equal); each onto an equal
# roll of the screens left. The Armos' (B13, D5, D14, E15) and the any roads' (B14, C4, E10, H10) screens and caves
# only with their flags (else they stay as the quest has them); the Armos then shuffle with the item as ever
# (z1rpg.rando.shuffle_armos, after). FULL_WHERE: each cave's quest screen -> its new screen (z1rpg.rando's where).
POOL = tuple("ABCDEFGH".index(n[0]) * 16 + int(n[1:]) - 1 for n in (
    "A2 A4 A5 A8 A11 A12 A13 A14 A15 A16 B1 B3 B4 B5 B7 B11 B13 B14 B15 B16 C3 C4 C6 C7 C9 C14 C16 D4 D5 D8 D13 D14 "
    "E3 E5 E6 E7 E9 E10 E11 E12 E14 E15 F2 F7 F12 F15 G4 G5 G7 G9 G11 G16 H1 H5 H6 H7 H8 H9 H10 H13 H14").split())
ARMOS_CAVES = tuple("ABCDEFGH".index(n[0]) * 16 + int(n[1:]) - 1 for n in ("B13", "D5", "D14", "E15"))
ANY_ROAD_SCREENS = tuple("ABCDEFGH".index(n[0]) * 16 + int(n[1:]) - 1 for n in ("B14", "C4", "E10", "H10"))
SHOP_KINDS = (0x1A, 0x1D, 0x1E, 0x1F, 0x20)
SECRET_KINDS = (0x23, 0x21, 0x22)
DOOR_REPAIR, MONEY_GAME, WOOD, ANY_ROAD = 0x17, 0x16, 0x10, 0x14
SWORDS = (0x10, 0x12, 0x13)
HINTS = (0x15, 0x19, 0x1B, 0x1C, 0x18)          # (the two hint old men, the pay hint caves, the letter cave)
FULL_WHERE = {}


def _quest_caves(rom, mode) -> list:
    """[(screen, cave)]: the quest's shown entrances (1Q mixed the first quest's map, 2Q mixed the second's)."""
    from gambit import overworld as O
    if mode in ("1qmix", "1q", "2q"):           # (1Q / 2Q: the overworld as written - 2Q already the second quest's)
        r, ok = rom, (0, 1)
    else:                                       # (the second quest: A12's and E3's first-quest doors none - LEFTOVERS)
        r, ok = O.second_quest(bytes(rom)), (0, 2)
    return [(s, r[O.B + s] >> 2) for s in range(128) if r[O.F + s] >> 6 in ok and r[O.B + s] >> 2
            and not (mode == "2qmix" and s in LEFTOVERS)]


def full_deal(rng, rom: bytearray, mode: str, armos: bool, anyroads: bool) -> None:
    from gambit import overworld as O
    from . import mode as M, trade, upgrade
    rpg = M.RPG
    keep = set(() if armos else ARMOS_CAVES) | set(() if anyroads else ANY_ROAD_SCREENS)
    caves = [(s, d) for s, d in _quest_caves(rom, mode) if s not in keep and s not in (O.screen("C5"),)]
    if mode in ("1q", "2q"):                    # (0.238, owner 2026-12-22: one quest - its own entrances, no extras)
        pool, others = [s for s, _ in caves], []
    else:
        pool = [s for s in POOL if s not in keep]
        others = [s for s in SECRETS if s not in POOL]
    shown = {s for s in range(128) if rom[O.F + s] >> 6 in (0, 1)}
    placed = {}
    if not rpg:                                 # (RPG off: the wood sword cave on a screen that needs no item)
        wood = [c for c in caves if c[1] == WOOD]
        opens = sorted(open_screens(rom, pool))
        if wood and opens:
            s = rng.choice(opens)
            placed[s] = wood[0]
            caves.remove(wood[0])
            pool.remove(s)
    extra = list(others)
    while len(pool) < len(caves) and extra:     # (owner: one place at a time, each an equal chance)
        pool.append(extra.pop(rng.randrange(len(extra))))
    trades = {t[0] for t in trade.TRADES} if rpg else set()
    def kind(c):
        s, d = c
        if 1 <= d <= 9:
            return "level"
        if s in trades:
            return "special1"
        if rpg and s == upgrade.SCREEN:
            return "special3"
        if d in SHOP_KINDS:
            return "shop"
        if d in SECRET_KINDS:
            return "secret"
        if d == DOOR_REPAIR:
            return "repair"
        if d == MONEY_GAME:
            return "money"
        if d == ANY_ROAD:
            return "special4"
        if d in HINTS:
            return "special2"
        return "special1"                       # (take-any caves, sword caves, anything else)
    left = {}
    for c in caves:
        left.setdefault(kind(c), []).append(c)
    free = list(pool)
    def put(c):
        s = free.pop(rng.randrange(len(free)))
        placed[s] = c
        left[kind(c)].remove(c)
    def by(cs, key):                            # (an equal roll of the kinds left, then one of that kind)
        ks = sorted({key(c) for c in cs})
        k = rng.choice(ks)
        return rng.choice([c for c in cs if key(c) == k])
    while free and any(left.values()):
        for step in ("level", "shop", "secret", "repair", "money", "special"):
            if not free:
                break
            if step == "special":
                groups = [g for g in ("special1", "special2", "special3", "special4") if left.get(g)]
                if groups:
                    put(rng.choice(left[rng.choice(groups)]))
            elif left.get(step):
                cs = left[step]
                put(by(cs, lambda c: c[1]) if step in ("level", "shop", "secret") else rng.choice(cs))
    for s in pool:                              # (no cave left for it: nothing there)
        if s not in placed:
            rom[O.B + s] &= 0x03
    for s, (orig, d) in placed.items():
        rom[O.B + s] = d << 2 | (rom[O.B + s] & 0x03)
        rom[O.F + s] &= 0x3F
    for s in extra:                             # (the places not taken: no secret)
        rom[O.F + s] |= 0xC0
    FULL_WHERE.clear()
    FULL_WHERE.update({orig: s for s, (orig, d) in placed.items()})
    lst = __import__("z1rpg.rom", fromlist=["off"]).off(7, RECORDER_LIST)
    for k, s in enumerate(O.RECORDER_SCREENS):  # (the recorder: where there is an entrance)
        rom[lst + k] = s if rom[O.F + s] >> 6 in (0, 1) and rom[O.B + s] >> 2 else 0xFF


def armos_moved(a) -> None:
    """(0.237) The Armos' shuffle after the full deal: screen a's cave went to C5 (z1rpg.rando.shuffle_armos)."""
    home = 0x24                                 # (C5)
    if a is None or a == home:
        return
    for k, v in FULL_WHERE.items():
        if v == a:
            FULL_WHERE[k] = home
