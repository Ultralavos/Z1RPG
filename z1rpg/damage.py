"""Enemy damage rolled per seed (owner 2026-12-17): each enemy's, shot's and boss's base damage to Link (HP, before the
multiplier and DEF) drawn once per seed from its range (its own stream), set into stats' tables before bank 8 is
built. Kinds that share a line in a group (the Keese, the Gels, an Octorok's slow and fast, the Gleeoks, big and little
Digdogger, the two Patras) share one roll."""
import random

from . import stats

# (name, what it sets, low, high) - what: DMG_HP types (a tuple), or a stats name (with an index for a pair)
RANGES = (
    ("Gels", (0x14, 0x15), 1, 3), ("Keese", (0x1B, 0x1C, 0x1D), 1, 3),
    ("red Octorok", (0x07, 0x08), 1, 3), ("blue Octorok", (0x09, 0x0A), 1, 3),
    ("red Tektite", (0x0E,), 2, 4), ("Peahat", (0x1A,), 2, 4),
    ("red Leever", (0x10,), 3, 5), ("Stalfos", (0x2A,), 3, 5), ("Zol", (0x13,), 3, 5),
    ("Wallmaster", (0x27,), 4, 7), ("Rope", (0x28,), 4, 7), ("Zora", (0x11,), 4, 7), ("blue Tektite", (0x0D,), 4, 7),
    ("red Goriya", (0x06,), 5, 9), ("red Moblin", (0x04,), 5, 9), ("Armos", (0x1E,), 5, 9),
    ("blue Moblin", (0x03,), 6, 10),
    ("blue Goriya", (0x05,), 9, 12), ("blue Leever", (0x0F,), 9, 13),
    ("red Darknut", (0x0B,), 11, 15), ("Vire", (0x12,), 11, 15),
    ("red Lynel", (0x02,), 13, 18),
    ("red Wizzrobe", (0x24,), 18, 22), ("Like Like", (0x17,), 18, 22),
    ("Gibdo", (0x30,), 20, 25), ("Pols Voice", (0x16,), 20, 25), ("blue Lynel", (0x01,), 20, 25),
    ("Ghini", (0x21, 0x22), 20, 25),
    ("blade trap", (0x49, 0x4A), 15, 25),
    ("blue Darknut", (0x0C,), 22, 27),
    ("blue Wizzrobe", (0x23,), 26, 32),
    # shots
    ("Octorok rock", (0x53,), 2, 4), ("boulder", (0x20,), 2, 4),
    ("Zora's fireball", (0x55,), 7, 13), ("red Goriya's boomerang", (0x5C,), 7, 13),
    ("old men's flames", (0x3F, 0x40), 7, 13), ("red Moblin's arrow", ("MOBLIN_ARROW", 0), 7, 13),
    ("blue Moblin's arrow", ("MOBLIN_ARROW", 1), 8, 15),
    ("blue Goriya's boomerang", ("BLUE_BOOM",), 10, 16),
    ("red Lynel's sword", ("LYNEL_SWORD", 0), 15, 25),
    ("blue Wizzrobe's spell", (0x58,), 25, 35), ("blue Lynel's sword", ("LYNEL_SWORD", 1), 25, 35),
    ("red Wizzrobe's spell", (0x59,), 30, 50),  # (0.226: the spells' types swapped - $58 the blue's, $59 the red's)
    # bosses
    ("Moldorm", (0x41,), 7, 12),
    ("Aquamentus", (0x3D,), 13, 18), ("Dodongo", (0x31, 0x32), 13, 18), ("Manhandla", (0x3C,), 13, 18),
    ("Gleeok (a head on its neck)", (0x42, 0x43, 0x44, 0x45), 13, 18),
    ("red Lanmola", (0x3A,), 20, 30), ("Gleeok's flying head", (0x46,), 20, 30),
    ("Digdogger (big and little)", (0x38, 0x39, 0x18), 30, 40), ("red Gohma", (0x34,), 30, 40),
    ("Patra's small eyes", (0x25, 0x26), 30, 40),
    ("blue Lanmola", (0x3B,), 35, 45), ("Patra", (0x47, 0x48), 40, 45), ("blue Gohma", (0x33,), 35, 45),
    ("Ganon", (0x3E,), 150, 200),                  # (0.162, owner 2026-12-18: no multiplier, at least 20% past DEF)
    # boss fireballs
    ("Aquamentus' fireball", ("AQUA_FIRE",), 15, 25), ("Manhandla's and red Gohma's fireball", ("MANH_FIRE",), 20, 30),
    ("Gleeok's fireball", ("GLEE_FIRE",), 20, 30), ("blue Gohma's fireball", ("BLUE_GOHMA_FIRE",), 25, 35),
    ("Ganon's fireball", ("GANON_FIRE",), 50, 100),
)

CUR = []                                # (name, damage) this seed's

# (0.152, owner 2026-12-17) XP rolled once per seed around each type's base (stats' XP_VALUE as written): normal
# enemies of 1-8 +/- 1 (at least 1), 9-15 +/- 2; Moldorm and the Lanmolas +/- 5; Dodongo to the two-headed Gleeok
# +/- 15; the three- and four-headed Gleeoks +/- 25; Patra and Ganon as they are. Kinds sharing a line share a roll.
XP_BASE = dict(stats.XP_VALUE)
XP_GROUPS = (((0x14, 0x15), "Gels"), ((0x1B, 0x1C, 0x1D), "Keese"), ((0x07, 0x08), "red Octorok"),
             ((0x09, 0x0A), "blue Octorok"), ((0x21, 0x22), "Ghini"), ((0x31, 0x32), "Dodongo"),
             ((0x47, 0x48), "Patra"))
XP_BOSS = {0x41: 5, 0x3A: 5, 0x3B: 5, 0x31: 15, 0x3D: 15, 0x3C: 15, 0x42: 15, 0x34: 15, 0x18: 15, 0x33: 15,
           0x43: 15, 0x44: 25, 0x45: 25, 0x47: 0, 0x3E: 0}
XP_CUR = []                             # (name, XP) this seed's


def roll(seed) -> list:
    rng = random.Random(f"z1rpg-dmg-{seed}")
    return [(name, what, rng.randint(lo, hi)) for name, what, lo, hi in RANGES]


def apply(seed, q2: bool = False) -> None:
    """Into stats' tables (before stats.build). q2 (owner 2026-12-19, 2Q dungeons): the Stalfos throw swords (the
    red Lynel's x 0.8); the Rope's XP the blue Moblin's (its health the red Lynel's: z1rpg.build)."""
    CUR.clear()
    for name, what, v in roll(seed):
        CUR.append((name, v))
        if isinstance(what[0], int):
            for t in what:
                stats.DMG_HP[t] = v
        elif len(what) == 2:
            pair = list(getattr(stats, what[0]))
            pair[what[1]] = v
            setattr(stats, what[0], tuple(pair))
        else:
            setattr(stats, what[0], v)
    stats.GANON_BODY = stats.DMG_HP[0x3E]
    stats.STALFOS_SWORD = round(stats.LYNEL_SWORD[0] * 0.8) if q2 else 0
    if q2:
        CUR.append(("Stalfos' sword (2Q)", stats.STALFOS_SWORD))
    xp(seed)
    if q2:
        stats.XP_VALUE[0x28] = stats.XP_VALUE[0x03]
        XP_CUR[:] = [(n, stats.XP_VALUE[0x28] if n == "Rope" else v) for n, v in XP_CUR]


def xp(seed) -> None:
    from .enemies import NAMES
    rng = random.Random(f"z1rpg-xp-{seed}")
    XP_CUR.clear()
    stats.XP_VALUE.clear()
    stats.XP_VALUE.update(XP_BASE)
    done = set()
    for t in sorted(XP_BASE, key=lambda t: (t in XP_BOSS, XP_BASE[t], t)):
        if t in done:
            continue
        group, name = next(((g, n) for g, n in XP_GROUPS if t in g), ((t,), NAMES.get(t, f"${t:02X}")))
        base = XP_BASE[t]
        spread = XP_BOSS[group[0]] if group[0] in XP_BOSS else (1 if base <= 8 else 2)
        v = max(1, min(255, base + rng.randint(-spread, spread)))
        for g in group:
            stats.XP_VALUE[g] = v
            done.add(g)
        XP_CUR.append(("Digdogger" if t == 0x18 else name.split(" (")[0] if t in XP_BOSS else name, v))


def spoiler() -> str:
    if not CUR:
        return ""
    from .spoiler import heading
    return "\n" + "\n".join(heading("Enemy damage this seed (base HP, before the multiplier and DEF)")) + "\n" + \
        "\n".join(f"  {name}: {v}" + (" (no multiplier; at least 20%)" if name.startswith("Ganon") else "")
                  for name, v in CUR) + "\n" + \
        "\n".join(heading("XP this seed (base, before the multiplier)")) + "\n" + \
        "\n".join(f"  {name}: {v * 5} (no multiplier)" if name == "Ganon" else f"  {name}: {v}" for name, v in XP_CUR)
