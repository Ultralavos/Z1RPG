"""(owner 2026-12-20) The overworld quest flag ("owquest", ZORA's C01 Overworld Quest): 1Q (the first quest's overworld, as
ever), 2Q (the second quest's), 1Q mixed, 2Q mixed, random (one of the four a seed, its own stream). Played from a
first-quest file, so every shown secret has quest bits 0 and every hidden one 3 (never shown).

  2Q: the game's own second-quest writes (gambit.overworld.second_quest: seven entrances, A12's monsters, A12's, D13's
      and H5's layouts) and its twenty second-quest secrets shown, the eleven first-quest ones gone; A12 and E3 keep no
      entrance (the first quest's Level 5 and 7 doors, ZORA's leftovers); the recorder opens the second quest's ten
      lakes and not E3's (its list's first entry off, its quest test turned round: ZORA's OW-QST-04).
  1Q mixed: the eleven first-quest secret entrances dealt over all 31 secret places of both quests (ZORA's OW-MIX-02
      deal), the dealt places shown, the rest hidden; each place keeps its own inner palette. The recorder opens every
      listed screen where a secret was dealt, E3 too; D13 takes its second-quest lake (OW-MIX-04).
  2Q mixed: the same with the second quest's eighteen secret entrances (B10's and B12's - Levels 7 and 5 - stay out:
      those levels keep their first-quest doors), after the seven second-quest entrances on ordinary screens (OW-QST-01).

The cave walk, the overworld shuffle and the logic then read the overworld as written. The magical sword cave moves in
all but 1Q (2Q: A10): its trade follows it (z1rpg.build, trade.TRADES)."""
import random

MODES = ("1q", "2q", "1qmix", "2qmix", "random")
FIRST_SECRETS = (5, 33, 39, 44, 71, 98, 103, 107, 109, 113, 123)
SECOND_SECRETS = (0, 2, 6, 9, 17, 21, 24, 25, 27, 32, 41, 43, 48, 58, 83, 88, 96, 108, 110, 114)
SECRETS = FIRST_SECRETS + SECOND_SECRETS
SECOND_DEALT = tuple(s for s in SECOND_SECRETS if s not in (25, 27))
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


def _deal(rng, count: int) -> list:
    """ZORA's OW-MIX-02: k = 1..count, an exchange with a uniform later place; the first count places."""
    places = list(SECRETS)
    for k in range(count):
        j = k + rng.randrange(len(places) - k)
        places[k], places[j] = places[j], places[k]
    return places[:count]


def apply(rom: bytearray, mode: str, seed: int, shuffle: str = "none") -> None:
    """The overworld quest into the ROM (its overworld tables and the recorder's list and test); with the overworld
    shuffle's "dungeons" on a mixed one, the levels onto both quests' door screens (place_dungeons)."""
    from gambit import overworld as O
    from . import rom as R
    if mode in (None, "1q"):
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
        return
    rng = random.Random(f"z1rpg-owquest-deal-{seed}")
    src = FIRST_SECRETS if mode == "1qmix" else SECOND_DEALT
    codes = [rom[O.B + s] >> 2 for s in src]
    if mode == "2qmix":
        for s, v in SECOND_REGULAR.items():
            rom[O.B + s] = v
    dealt = dict(zip(_deal(rng, len(codes)), codes))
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
        place_dungeons(rom, seed)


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


def screens_of(rom: bytes, dest: int) -> tuple:
    """The shown screens whose entrance is this cave."""
    from gambit import overworld as O
    return tuple(s for s in range(128) if rom[O.B + s] >> 2 == dest and rom[O.F + s] >> 6 in (0, 1))


# (owner 2026-12-20) the overworld shuffle's "dungeons only" and "1-8 open": an open entrance needs no item to get to or
# to go in (on foot from the start, no raft, ladder, bombs, candle, bracelet or recorder)
SHUFFLES = ("none", "all", "dungeons", "open18", "random")
NO_ITEM = ("open", "waterfall", "armos", "grave", "stairs")
# (owner 2026-12-20) both quests' dungeon doors, 15 screens: D8, H5, E6, A12 and C3 always take a level (a roll each, in
# that order), the other four levels go to four of the rest at random
FIRST_SPOTS = (0x37, 0x74, 0x45, 0x0B, 0x22)
OTHER_SPOTS = (0x3C, 0x34, 0x1B, 0x30, 0x42, 0x6C, 0x6D, 0x19, 0x00, 0x05)
SPOTS = FIRST_SPOTS + OTHER_SPOTS
_open_cache = {}
ATTEMPT = 0                             # (z1rpg.build: place_dungeons' roll again while no beatable game comes of it)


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


def place_dungeons(rom: bytearray, seed: int) -> None:
    """(Dungeons only, a mixed overworld) The nine levels onto 9 of the 15 dungeon door screens of both quests: D8, H5,
    E6, A12 and C3 each roll a level, the other four levels go to four of D13, D5, B12, D1, E3, G13, G14, B10, A1 and
    A6 at random. A cave on a chosen screen moves into one a level left (else a hidden secret place, shown); a door
    screen left with nothing closes (A12 the fountain, E3's and D13's lakes no entrance - their recorder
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
    chosen = list(FIRST_SPOTS) + rng.sample(OTHER_SPOTS, len(levels) - len(FIRST_SPOTS))
    displaced = []
    for s, lv in zip(chosen, levels):
        if shown(s) and dest(s) > 9:
            displaced.append(dest(s))
        rom[O.B + s] = lv << 2 | (rom[O.B + s] & 0x03)
        rom[O.F + s] &= 0x3F
    empty = [s for s in SPOTS if s not in chosen and shown(s) and dest(s) == 0]
    empty.sort(key=lambda s: s in SECRETS)                          # (secret places last)
    for s in empty:
        if displaced:
            rom[O.B + s] = displaced.pop() << 2 | (rom[O.B + s] & 0x03)
        elif s in SECRETS:
            rom[O.F + s] |= 0xC0
        elif s == 0x0B:                                             # (A12: the second quest's fountain)
            rom[O.D + s] = 0x7B
            rom[O.C + s] = 0x2F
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
