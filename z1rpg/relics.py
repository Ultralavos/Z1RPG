"""Relics (owner 2026-12-25; the test branch; the Gambitomizer's gambit.relics): a Relics flag. Seven to start, each
the same with RPG on or off, Gambitomize on or off, Shrines on or off:

  Key Duplicator             each small key Link picks up counts as two                        150
  Anti-Statue Charm          the statues never fire                                             75
  Skull Ring                 bubbles can't touch Link                                          100
  Ghost Farmer Charm         every Ghini Link kills drops a blue rupee                         100
  Ember Hourglass            fireballs fly at half speed                                        75
  Stone of the Broken Shield Darknuts can't block from the front (shops and shrines only)      200
  Bomb Bag of Replenishment  a bomb every 10 kills                                             150

(base prices in a shop, each with the economy's +-20%; anywhere else a relic is free). No prerequisites.

Where (each relic at most once a seed; Link holds 3 at most - shown in the box left of the B box on the subscreen;
a fourth: the spot's usual fallback):
  RPG off, Gambitomize off   shop A's and shop B's magic shield slots, the potion shop's middle slot (3 fixed)
  RPG on, Gambitomize off    shop A's middle slot (its bombs), the potion shop's middle slot (2 fixed)
  Gambitomize                the item deck up to 2 (blue potions the rest); "relic 1" / "relic 2" cards for the old
                             men and the gambitomized shops (one relic at most to a pair / a shop's three)
  Shrines                    relic 1 / relic 2 in each prize pool (z1rpg.shrines' RELIC_PRIZES)
A "relic 1" / "relic 2" card: a random relic not already dealt this seed.

Item codes $2C-$32 (z1rpg.mapcomp's numbered maps' - the build turns Maps and compasses: Yes into Inside with
Relics on). Owned: OWNED ($0673, an inventory byte the game never uses - saved with the file), bit k relic k.

Milestone 1 (here now): the flag, the seed's plan (which relic where) and the spoiler. The items in the game, the
subscreen box and the seven effects: next."""
import random

ON = []                                 # (z1rpg.build: [1] with the Relics flag on)
CUR = {}
OWNED = 0x0673
FIRST = 0x2C
MAX_HELD = 3
# key: (name, base price, sprite palette, where it may be: None anywhere)
RELICS = {
    "key hoarder": ("Key Duplicator", 150, 2, None),
    "statue jammer": ("Anti-Statue Charm", 75, 2, None),
    "skull ring": ("Skull Ring", 100, 1, None),
    "ghost farmer charm": ("Ghost Farmer Charm", 100, 1, None),
    "ember hourglass": ("Ember Hourglass", 75, 2, None),
    "shield breaker": ("Stone of the Broken Shield", 200, 1, ("shop", "shrine")),
    "bomb bag of replenishment": ("Bomb Bag of Replenishment", 150, 1, None),
}
ORDER = list(RELICS)                    # (relic k: code FIRST + k, OWNED's bit k)
# (owner 2026-12-25) the fixed shop slots without Gambitomize: (dest, slot)
POTION, SHOP_A, SHOP_B = 0x1A, 0x1D, 0x1E
FIXED = {False: ((SHOP_A, 0), (SHOP_B, 0), (POTION, 1)),     # (RPG off: A's and B's magic shields, the potion shop)
         True: ((SHOP_A, 1), (POTION, 1))}                    # (RPG on: A's bombs, the potion shop)
SPREAD = 0.2                            # (the economy's +-20%)
# (owner 2026-12-25) the pictures: 16 rows of 8 (. 1 2 3: the palette's colors); five the Gambitomizer's own
PICTURES = {
    "shield breaker": ["........", "........", ".111.11.", "12221221", "12221221", "12331321", "12321221", "12221121",
                       "12212121", "12212221", "12212221", ".121221.", "..12121.", "...1.1..", "........", "........"],
    "bomb bag of replenishment": ["........", "..2112..", "...22...", "...11...", "..1221..", ".122221.", "12222321",
                                  "12223221", "12211221", "12111121", "12111121", "12211221", ".122221.", "..1111..",
                                  "........", "........"],
}


def picture(key) -> list:
    if key in PICTURES:
        return PICTURES[key]
    from gambit.relics import PICTURES as G
    return G[key]


def code(key) -> int:
    return FIRST + ORDER.index(key)


def plan(seed, rpg: bool, gamb: bool) -> dict:
    """The seed's relics (CUR): the fixed shop slots' without Gambitomize; the rest are dealt where they go (the deck,
    the old men, the gambitomized shops, the shrines) by take(). {} with the flag off."""
    CUR.clear()
    if not ON:
        return CUR
    rng = random.Random(f"z1rpg-relics-{seed}")
    CUR.update(rpg=rpg, gamb=gamb, used=set(), shops={}, prices={}, rng=rng)
    if not gamb:
        for spot in FIXED[rpg]:
            key = take(rng, "shop")
            CUR["shops"][spot] = key
            CUR["prices"][spot] = price(rng, key)
    return CUR


def take(rng, where: str):
    """A relic not dealt yet this seed that may go to where ("shop", "shrine", "deck", "old man"); None: none left."""
    left = [k for k in ORDER if k not in CUR["used"] and (RELICS[k][3] is None or where in RELICS[k][3])]
    if not left:
        return None
    k = rng.choice(left)
    CUR["used"].add(k)
    return k


def price(rng, key) -> int:
    base = RELICS[key][1]
    return max(1, min(255, round(base * rng.uniform(1 - SPREAD, 1 + SPREAD))))


def spoiler() -> str:
    if not CUR:
        return ""
    from .spoiler import screen_name  # noqa: F401  (the screens: later, with the shops' places)
    names = {POTION: "the potion shops", SHOP_A: "shop A", SHOP_B: "shop B"}
    s = "\nRelics:\n"
    for (d, slot), key in CUR["shops"].items():
        s += f"  {RELICS[key][0]}: {names[d]} ({('left', 'middle', 'right')[slot]}), {CUR['prices'][(d, slot)]} rupees\n"
    for where, key in CUR.get("dealt", ()):
        s += f"  {RELICS[key][0]}: {where}\n"
    return s
