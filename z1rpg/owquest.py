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


def apply(rom: bytearray, mode: str, seed: int) -> None:
    """The overworld quest into the ROM (its overworld tables and the recorder's list and test)."""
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
