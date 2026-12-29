"""Build Z1RPG from a clean Legend of Zelda (USA) ROM.

    python -m z1rpg.build zelda.nes z1rpg.nes [--seed N] [--ips z1rpg.ips]
        [--overworld] [--majors] [--mapcomp no|yes|inside] [--hearts no|yes|inside] [--spoiler]

The shuffle options: z1rpg.rando (it needs the Gambitomizer and ZORA beside this repository, or GAMBIT_PATH).

The seed decides the randomized parts (so far Link's start: HP 1-16, MP 1-16, STR, INT and DEF 1-5 each). The web page will run this same build.
"""
import argparse
import random
from random import Random as _Random
import sys

from . import economy, upgrade, luck, owquest
from . import VERSION, rom as R, space, save, levels, stats, gate, stick, enemies, rods, quest, trade, quotes, abilities, statmen, tweaks, drops, redbomb, counter, roomext, mapcomp, rando, banksafe, player as P, dshuffle, lag


def roll(seed: int) -> dict:
    """The seed's choices (the web build and this one make the same game from the same seed)."""
    rng = random.Random(seed)
    return {"start_hp": rng.randint(1, 16),             # (owner 2026-12-14)
            "str": rng.randint(1, 5), "int": rng.randint(1, 5), "def": rng.randint(1, 5),
            "start_mp": rng.randint(1, 16),
            # (owner 2026-12-14) each level's gains, levels 2-30: HP 4-16, STR 1-4, MP 2-6, INT 1-4, DEF 1-4
            "gains": [(rng.randint(4, 16), rng.randint(1, 4), rng.randint(2, 6), rng.randint(1, 4), rng.randint(1, 4))
                      for _ in range(29)],
            "health": enemies.roll(rng),
            "statmen": statmen.roll(rng),                # (owner 2026-12-14)
            # (owner 2026-12-14) the triforce pieces the white / magical sword caves want
            "sword_pieces": (rng.randint(3, 5), rng.randint(6, 8)),
            "luck": luck.roll(rng)}                     # (owner 2026-12-16; last, so the rolls before stay)


FLAGS = ("armos", "anyroads", "extra", "majors", "mapcomp", "hearts", "dungeons", "pushq", "enemies",
         "bosses", "ganonzelda", "chaos", "secondq", "dlogic", "bombmen", "goriya", "rpg",
         "start", "owquest", "owshuffle", "counter", "levelnum", "spoiler", "gambit", "newenemies",
         "shrines", "relics", "droptiles", "markers")
# (owner 2026-12-20) the old flags "overworld" (yes / no), "compass" and "mapname" (off / on / random) are gone from the
# flags code - the overworld shuffle's five ways and the item counter / level numbers took their place; as options
# (the build's callers, the CLI) they still mean "all", "compass" and "map" (legacy)


def legacy(options: dict = None) -> dict:
    """The old options in the new: overworld yes - the overworld shuffle's "all"; compass / mapname "on" - the item
    counter's "compass" / the level numbers' "map" ("random": their random)."""
    o = dict(options or {})
    if o.pop("overworld", False) and o.get("owshuffle", "none") == "none":
        o["owshuffle"] = "all"
    for old, new, off, on in (("compass", "counter", "off", "compass"), ("mapname", "levelnum", "shown", "map")):
        v = o.pop(old, "off")
        if v != "off" and o.get(new, off) == off:
            o[new] = on if v == "on" else "random"
    return o
# (owner 2026-12-16) "chaos": the dungeon rooms' mixed chaos (options' dungeons "mixed") - in the flagset dungeons'
# random shapes with this last flag set, so the codes before it keep their meaning


def flags(options: dict = None) -> dict:
    """The randomizer's options as they take effect (a flag that does nothing - any roads without the overworld
    shuffle, extra entrances without random shapes - as off)."""
    o = {**rando.OPTIONS, **dshuffle.OPTIONS, **legacy(options)}
    out = {k: o.get(k, NEW_OFF.get(k, False)) for k in FLAGS}
    out["chaos"] = out["dungeons"] == "mixed"
    out["anyroads"] = bool(out["anyroads"] and out["owshuffle"] in ("all", "open18", "random"))
    out["extra"] = bool(out["extra"] and out["dungeons"] in ("shapes", "mixed"))
    # (owner 2026-12-18) "secondq": with dungeons off the "2Q" dungeon type (z1rpg.secondq); 2Q push blocks can't go
    # with it
    out["secondq"] = bool(out["secondq"] and out["dungeons"] in ("off", "within", "full"))
    out["pushq"] = bool(out["pushq"] and not out["secondq"])
    return out


# (owner 2026-12-15) the flagset: the page's options as one alphanumeric code (the page's app.js the same) - each
# flag's place in its values, FLAGS[0] the lowest digit of a mixed-radix number, written base 36 (a new flag goes
# last, its first value the default: old codes keep their meaning)
FLAG_VALUES = {"armos": (False, True), "anyroads": (False, True), "extra": (False, True),
               "majors": (False, True), "mapcomp": ("no", "yes", "inside"), "hearts": ("no", "yes", "inside"),
               "dungeons": ("off", "within", "full", "shapes"), "pushq": (False, True), "enemies": (False, True),
               "bosses": (False, True), "ganonzelda": ("no", "linked", "unlinked"), "chaos": (False, True),
               "secondq": (False, True),
               "dlogic": ("default", "1q", "2q", "random", "1qchaos", "2qchaos", "tchaos"),     # (owner 2026-12-19: the dungeon logic)
               "bombmen": ("no", "yes", "random"), "goriya": ("no", "yes", "random"),   # (owner 2026-12-19: z1rpg.people)
               "rpg": ("on", "off", "random"),  # (owner 2026-12-19: z1rpg.mode - off the game as it was made)
               "start": ("vanilla", "easy", "full", "wood", "anyroad"),
               "owquest": ("1q", "2q", "1qmix", "2qmix", "random"),
               "owshuffle": ("none", "all", "dungeons", "open18", "random"),
               "counter": ("off", "on", "compass", "random"),      # (owner 2026-12-20: z1rpg.counter's COUNTER,
               "levelnum": ("shown", "hidden", "map", "random"),   #  LEVELNUM)
               "spoiler": (False, True),
               "gambit": ("off", "on"),         # (the test branch: z1rpg.gambitize, RPG off)
               "newenemies": (False, True),     # (the test branch: z1rpg.newenemies)
               "shrines": (False, True),        # (the test branch: z1rpg.shrines)
               "relics": (False, True),         # (the test branch: z1rpg.relics)
               "droptiles": (False, True),      # (the test branch, owner 2026-12-26: dshuffle.droptiles)
               "markers": ("none", "have", "on", "random")}     # (the test branch, owner 2026-12-29: z1rpg.markers)
NEW_OFF = {"bombmen": "no", "goriya": "no", "rpg": "on", "start": "vanilla", "owquest": "1q", "owshuffle": "none",
           "counter": "off", "levelnum": "shown", "spoiler": False, "gambit": "off",
           "newenemies": False, "shrines": False, "relics": False, "droptiles": False, "markers": "none"}     # (flags whose default leaves a seed's rolls as before them)
DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def flagset(options: dict = None) -> str:
    o = {**rando.OPTIONS, **dshuffle.OPTIONS, **legacy(options)}
    o["chaos"] = o["dungeons"] == "mixed"
    if o["chaos"]:
        o["dungeons"] = "shapes"
    for k, v in NEW_OFF.items():
        o.setdefault(k, v)
    n = 0
    for k in reversed(FLAGS):
        vals = FLAG_VALUES[k]
        n = n * len(vals) + vals.index(type(vals[0])(o[k]) if isinstance(vals[0], bool) else o[k])
    out = ""
    while True:
        n, r = divmod(n, 36)
        out = DIGITS[r] + out
        if not n:
            break
    return out.rjust(3, "0")


def from_flagset(code: str) -> dict:
    n = int(code.strip().upper(), 36)
    out = {}
    for k in FLAGS:
        vals = FLAG_VALUES[k]
        n, r = divmod(n, len(vals))
        out[k] = vals[r]
    if n:
        raise ValueError(f"flagset {code!r}: not one of this version's")
    if out.pop("chaos") and out["dungeons"] == "shapes":
        out["dungeons"] = "mixed"
    return out


def mixed(seed: int, options: dict = None) -> int:
    """(owner 2026-12-15) The seed every roll uses: the seed number and the flags together - any flag changed, a
    different game from the same number."""
    import hashlib
    f = flags(options)
    key = f"{seed}|" + ",".join(f"{k}={f[k]}" for k in FLAGS if k != "chaos"     # (chaos: in dungeons' value)
                                and not (k in NEW_OFF and f[k] == NEW_OFF[k]))
    return int(hashlib.sha256(key.encode()).hexdigest()[:8], 16) & 0x7FFFFFFF


def build(src: bytes, layout: dict = None, seed: int = 0, options: dict = None, info: dict = None,
          player=()) -> bytes:
    """The game. options: z1rpg.rando's (none: no shuffle); info, if given, gets the shuffle's plan; player:
    z1rpg.player's options (how it looks and plays, not what the seed is)."""
    src = R.prepare(src)
    options = legacy(options)                   # (owner 2026-12-20: the old overworld / compass / mapname options)
    if info is not None and info.get("want_spoiler"):   # (0.240, owner 2026-12-22: the spoiler log in the flags and
        options["spoiler"] = True               #  the seed - the same number and options without it another game)
    shown, seed = seed, mixed(seed, options)    # (the number the player sees; the one the rolls use)
    if info is not None:
        info["mixed_seed"] = seed
    o = dict(rando.OPTIONS, **(options or {}))
    o.pop("spoiler", None)
    o0 = dict(o)                                # (as asked: "random" kept for the spoiler)
    o["owshuffle"] = owquest.resolve_shuffle(o.get("owshuffle", "none"), False, seed)
    o["overworld"] = o["owshuffle"] != "none"   # (owner 2026-12-20: z1rpg.rando.plan reads the kind)
    o["anyroads"] = bool(o.get("anyroads") and o["owshuffle"] in ("all", "open18"))
    o["owquest"] = owquest.resolve(o.get("owquest", "1q"), seed)
    d = {k: o.pop(k, v) for k, v in dshuffle.OPTIONS.items()}
    d["variety"] = bool(o.get("enemies"))      # (0.267, owner 2026-12-29: enemy variety - part of the enemy shuffle)
    lag.VARIETY = d["variety"]                  # (its lag cap)
    hud = {}
    rp = o.pop("rpg", "on")                     # (owner 2026-12-19: z1rpg.mode - random one roll a seed, its own)
    from . import mode
    rpg = rp == "on" or (rp == "random" and _Random(f"z1rpg-rpg-{seed}").random() < 0.5)
    if info is not None:
        info["rpg"] = rpg
    was_rpg, mode.RPG = mode.RPG, rpg
    from . import newenemies                    # (the test branch: the New Enemies flag)
    newenemies.ON[:] = [1] if o.get("newenemies") else []
    if newenemies.ON:
        newenemies.roll(seed, rpg)
    from . import shrines                       # (the test branch: the Shrines flag)
    shrines.ON[:] = [1] if o.get("shrines") else []
    from . import markers                       # (the test branch: the Markers flag - its random its own draw)
    markers.MODE = markers.pick(o.get("markers", "none"), seed)
    from . import relics                        # (the test branch: the Relics flag - its codes the numbered maps')
    relics.ON[:] = [1] if o.get("relics") else []
    relics.set_mode(rpg)                        # (its codes: RPG off $2C-$32, RPG on $35-$3B)
    if relics.ON and o.get("mapcomp") == "yes":
        o["mapcomp"] = "inside"
    from . import trade, roomext
    kept = (dict(roomext.EXTRA), list(trade.FLOOR_QUEST), trade.TRADES, list(trade.SCREEN_QUEST), trade.TAKE_ANY,
            dict(trade.WHERE))
    if not rpg:                                 # (RPG off: none of Z1RPG's floor items, trades or quest items)
        roomext.EXTRA.clear()
        trade.FLOOR_QUEST[:] = []
        trade.TRADES = ()
        trade.SCREEN_QUEST[:] = []
    oq = owquest.resolve(o.get("owquest", "1q"), seed)
    owquest.FULL_WHERE.clear()                  # (0.237: none from a build before)
    from . import dshuffle as _ds
    _ds.MOVED.clear()
    _ds.PEOPLE.clear()
    # (0.194) any seed whose dungeons' deal finds no beatable game: the deal's roll again (z1rpg.owquest's ATTEMPT; a
    # rare shapes / extra seed); dungeons only on a mixed overworld: its levels' door screens rolled again too
    tries = 8 if o["owshuffle"] in ("dungeons", "all") and oq in ("1qmix", "2qmix") else 4
    try:
        for attempt in range(tries):
            owquest.ATTEMPT = attempt
            if rpg and (oq != "1q" or o["owshuffle"] == "all"):     # (the overworld quest / the full deal moves the
                                                                    #  take-any caves: their MP up)
                tmp = R.expand(src)
                owquest.apply(tmp, oq, seed, o["owshuffle"], bool(o["armos"]), bool(o["anyroads"] and o["overworld"]))
                if o["armos"]:                  # (0.237: the Armos' shuffle after - it moves a cave to C5)
                    rando.shuffle_armos(tmp, seed)
                trade.TAKE_ANY = owquest.screens_of(tmp, trade.TAKE_ANY_DEST)
            try:
                return _build_seed(src, layout, seed, dict(o), o0, dict(d), hud, info, player, shown, options)
            except RuntimeError:
                if attempt == tries - 1:
                    raise
    finally:
        owquest.ATTEMPT = 0
        mode.RPG = was_rpg
        roomext.EXTRA.clear()
        roomext.EXTRA.update(kept[0])
        trade.FLOOR_QUEST[:] = kept[1]
        trade.TRADES = kept[2]
        trade.SCREEN_QUEST[:] = kept[3]
        trade.TAKE_ANY = kept[4]
        trade.WHERE.clear()                     # (0.237: the full mixed deal's where, set while building)
        trade.WHERE.update(kept[5])


def _build_seed(src, layout, seed, o, o0, d, hud, info, player, shown, options):
    from . import mode
    # (owner 2026-12-20) the item counter (off / on / with compass) and the level numbers (shown / hidden / until the
    # map); unset, the old flags' (on: with compass / until the map); random one of the three, its own stream
    h2 = _Random(f"z1rpg-hud2-{seed}")
    cm, ln = o.get("counter", "off"), o.get("levelnum", "shown")
    cm = h2.choice(("off", "on", "compass")) if cm == "random" else cm
    ln = h2.choice(("shown", "hidden", "map")) if ln == "random" else ln
    counter.set_modes(cm, ln)

    def done(out, plan=None):
        """(owner 2026-12-15) info["want_spoiler"]: the spoiler log (z1rpg.spoiler) into info["spoiler_text"],
        read while the build's tables are in place. (owner 2026-12-15) The pay hint caves' hints: from the build's
        items (z1rpg.economy)."""
        # (owner 2026-12-21) the file code: four pictures above the first file, from the version and the rolls' seed
        from . import title
        out = bytearray(out)
        from . import poweron                   # (0.245: $0140-$019F zeroed at power-on)
        poweron.apply(out)
        from . import mode
        icons = title.code(seed, mode.RPG)
        title.apply(out, icons)
        title.title_rows(out, shown)            # (0.229, owner 2026-12-22: the version and seed number on the title)
        if info is not None:
            info["filecode"] = title.names(icons)
            info["filecode_idx"] = icons
        cave_said = {}
        if layout is not None and dp is None:  # (a grid layout given by hand - the tests': not one ZORA reads)
            from . import oldhints
            said = economy.pick({}, seed, oldhints.K if oldhints.active() else 0)
        else:
            from . import oldhints
            said = economy.hints(src, out, plan, seed, roll(seed)["sword_pieces"],
                                 oldhints.K if oldhints.active() else 0)
        out = bytearray(out)
        said = economy.tree_words(out, said)    # (0.236, owner 2026-12-22: the tree old man's words on some screens)
        from . import oldhints
        old_said = []
        if oldhints.active():                   # (0.230: RPG off - the old men's hints after the paid ones)
            said, old_said = said[:len(said) - oldhints.K], said[len(said) - oldhints.K:]
            if len(old_said) == oldhints.K:
                oldhints.write(out, old_said)
        economy.write(out, said)
        if mode.RPG:                            # (RPG off: the wood sword and letter caves' own words)
            from . import cavequote
            cave_said = cavequote.write(out, src, plan)
        from . import l9hints
        l9_said = l9hints.write(out, src, plan)
        from . import goriyaquote               # (0.263, owner 2026-12-28: the hungry Goriya names the bait's place)
        goriya_said = goriyaquote.write(out, src, plan, dp, roll(seed)["sword_pieces"], mode.RPG)
        if info is not None:
            info["goriya_words"] = goriya_said
        out = bytes(out)
        if info is not None:
            info["hints"] = said
            if old_said:
                info["oldmen_hints"] = old_said
        if info is not None and info.get("want_spoiler"):
            from . import spoiler as SP
            yn = lambda v: "yes" if v is True else ("no" if v is False else v)
            ch = roll(seed)
            info["spoiler_text"] = SP.text(
                src, out, shown, VERSION,
                options={"flagset": flagset(options), "overworld shuffle": o["owshuffle"] + (" (random)" if o0.get("owshuffle") == "random" else ""), "major items": yn(o["majors"]),
                         "maps and compasses": o["mapcomp"], "heart containers": o["hearts"],
                         "shuffle Armos": yn(o["armos"]), "enemy shuffle": yn(o["enemies"]), "shuffle any roads": yn(bool(o["anyroads"] and o["overworld"])),
                         "dungeon rooms": ("2Q dungeons" + ("" if d["dungeons"] == "off" else f", rooms {d['dungeons']}")) if d["secondq"] else d["dungeons"],
                         "dungeon logic": ("classic, " if d.get("classic") else "") + ("2Q" if d["q2"] else "1Q") + (" total chaos" if d.get("tchaos") else " chaos" if d.get("ichaos") else "")
                         + (" (random)" if d["dlogic"] == "random" else ""),
                         "2Q push block rooms": yn(d["pushq"]),
                         "shuffle bomb upgrade men": yn(d["bombmen"]) + (" (random)" if o0.get("bombmen") == "random" else ""),
                         "shuffle hungry Goriya": yn(d["goriya"]) + (" (random)" if o0.get("goriya") == "random" else ""),
                         "boss shuffle": yn(d["bosses"]), "shuffle Ganon and Zelda": d["ganonzelda"],
                         **({"extra dungeon entrances": "yes"} if d["extra"] and d["dungeons"] in ("shapes", "mixed") else {}),
                         "item counter": counter.COUNTER + (" (random)" if o.get("counter") == "random" else ""),
                         "level numbers": counter.LEVELNUM + (" (random)" if o.get("levelnum") == "random" else ""),
                         "RPG": yn(mode.RPG) + (" (random)" if o0.get("rpg") == "random" else ""),
                         "start screen": o.get("start", "vanilla"),
                         "overworld quest": owquest.resolve(o.get("owquest", "1q"), seed)
                         + (" (random)" if o0.get("owquest") == "random" else "")},
                start={"HP": ch["start_hp"], "MP": ch["start_mp"], "STR": ch["str"], "INT": ch["int"],
                       "DEF": ch["def"], "LUCK": ch["luck"]["start"]} if mode.RPG else {},
                # (owner 2026-12-29: the classic randomizer's log; RPG on the triforce caves, the enchantress, the
                #  trade caves up top and the stats table after the maps)
                flags=flagset(options), pieces=ch["sword_pieces"],
                enchantress=(trade.where(upgrade.SCREEN), upgrade.name(), upgrade.CUR["price"]) if mode.RPG and upgrade.CUR else None,
                gains={"stats": ch["gains"], "luck": "".join(str(x) for x in ch["luck"]["gains"])},
                quest=2 if dp is not None and dshuffle.is_2q(dp["options"]) else 1)
            info["spoiler_text"] += economy.spoiler(out, seed, said)
            if plan and plan.get("gambit"):     # (the test branch: z1rpg.gambitize)
                from . import gambitize
                if plan["gambit"].get("rpg"):
                    from . import gambit_rpg
                    info["spoiler_text"] += gambit_rpg.spoiler(plan["gambit"])
                else:
                    info["spoiler_text"] += gambitize.spoiler(plan["gambit"])
            if old_said:                        # (0.230: RPG off - levels 1-8's old men)
                info["spoiler_text"] += "".join(f"\nOld man in a level: {t}" for t in old_said)
            info["spoiler_text"] += "".join(f"\n{n}: {cave_said[d]}" for d, n in ((0x10, "Wooden Sword Cave"),
                                                                                (0x18, "Letter Cave")) if d in cave_said)
            info["spoiler_text"] += "".join(f"\nLevel 9 old man ({n}): {l9_said[t]}" for t, n in
                                            ((0x4B, "guardian"), (0x4C, "Ganon"), (0x4D, "Zelda"), (0x4E, "arrows"))
                                            if t in l9_said and t not in ((dp or {}).get("people") or {}).get("left9", ()))
            other = []                          # (owner 2026-12-29: the rest, after the hints)
            if mode.RPG:
                from . import horseshoe
                other.append(horseshoe.spoiler().strip())
            if dp is not None and dp.get("chaos"):     # (owner 2026-12-16: mixed chaos's shapes)
                other.append("Mixed chaos shapes: " + "; ".join(
                    f"Level {n}: " + (f"{pk[0]} Level {pk[1]}" if pk else "random shape")
                    + ("" if not pk or len(pk) == 2 else " and a random shape" if len(pk) == 3 else f" and {pk[2]} Level {pk[3]}")
                    for n, pk in sorted(dp["chaos"].items())))
            if dp is not None and dshuffle.is_2q(dp["options"]):     # (owner 2026-12-18: z1rpg.secondq's muggers)
                from .statmen import NAMES as _SN
                other.append("Muggers: " + ("; ".join(
                    f"Level {dshuffle.label(n)} room ${c:02X} (" + ", ".join(f"{_SN[k]} -{v}" for k, v in zip(st, am))
                    + ")" for n, c, st, am in dp.get("muggers", ())) or "none"))
            if dp is not None and dp.get("people"):     # (owner 2026-12-19: z1rpg.people's moves)
                from . import people as _PP
                other.append(_PP.spoiler(dp["people"]["moves"]).strip())
            other = [t for t in other if t]
            if other:
                info["spoiler_text"] += "\n" + SP.RULE2 + "\nOTHER\n" + "\n".join(other)
            if mode.RPG:
                from . import damage
                info["spoiler_text"] += damage.spoiler()
            from . import newenemies
            info["spoiler_text"] += newenemies.spoiler()
            from . import shrines
            info["spoiler_text"] += shrines.spoiler()
            from . import relics
            info["spoiler_text"] += relics.spoiler()
            from . import markers
            info["spoiler_text"] += markers.spoiler()
            info["spoiler_text"] = "\n".join(w for ln in info["spoiler_text"].rstrip("\n").split("\n")
                                              for w in (SP.wrapped(ln, " " * (len(ln) - len(ln.lstrip()) + 4), "")
                                                        if len(ln) > SP.WIDTH else [ln])) + "\n"
        return bytes(out)
    # (owner 2026-12-15) the overworld's own shuffles, in every build of the seed (ZORA's): the Armos, the any roads
    ow = {"armos": bool(o["armos"]), "anyroads": bool(o["anyroads"] and o["overworld"]), "seed": seed,
          "enemies": bool(o["enemies"]), "start": o.get("start", "vanilla"),   # (owner 2026-12-20: z1rpg.start)
          "owquest": owquest.resolve(o.get("owquest", "1q"), seed), "owshuffle": o["owshuffle"]}           # (owner 2026-12-20: z1rpg.owquest)
    dp, dsaved = None, None
    d["secondq"] = bool(d["secondq"] and d["dungeons"] in ("off", "within", "full"))
    # (owner 2026-12-19) the dungeon logic: default the type's own quest, random one roll a seed (its own stream)
    lg = d.get("dlogic", "default")
    t2 = dshuffle.type_2q(d)
    d["q2"] = t2 if lg in ("default", "tchaos") else (lg in ("2q", "2qchaos") if lg != "random" else
                                          _Random(f"z1rpg-dlogic-{seed}").random() < 0.5)
    d["classic"] = lg == "default" and not mode.RPG   # (owner 2026-12-20: RPG off - ZORA's room items, dshuffle.classic)
    d["tchaos"] = lg == "tchaos"                # (owner 2026-12-20: Total chaos - z1rpg.ichaos, the dungeon type's quest)
    d["majors_on"] = bool(o["majors"])
    d["ow_changed"] = o.get("owquest", "1q") != "1q"     # (owner 2026-12-20: z1rpg.owquest - its levels' doors moved)
    d["ichaos"] = lg in ("1qchaos", "2qchaos", "tchaos")  # (owner 2026-12-19: z1rpg.ichaos - the items' places rolled again)
    d["hearts"], d["mapcomp"] = o.get("hearts", "no"), o.get("mapcomp", "no")   # (what it rolls)
    d["pushq"] = bool(d["pushq"] and not d["secondq"] and not d["q2"])
    from . import shrines as _shr
    _shr.Q2[:] = [1] if d["q2"] else []         # (the test branch: the shrines' walls - 2Q's walk-through walls)
    for k in ("bombmen", "goriya"):             # (owner 2026-12-19: z1rpg.people - random one roll a seed, its own)
        v = d.get(k, "no")
        d[k] = v == "yes" or (v == "random" and _Random(f"z1rpg-{k}-{seed}").random() < 0.5)
    if d["dungeons"] == "off":                  # (owner 2026-12-23: the hungry Goriya shuffle only with a dungeon shuffle)
        d["goriya"] = False
    if False:                       # (owner 2026-12-23: gambitomize with every dungeon type and logic)
        # (owner 2026-12-23: 1Q or 2Q logic, any dungeon rooms; the 2Q dungeons - as they are or rooms shuffled - with
        #  2Q logic and RPG off)
        o["gambit"] = "off"         # (the test branch, owner 2026-12-23: any overworld, the 1Q levels - their rooms
                                    #  shuffled any way, with 1Q logic)
    from . import secondq as _sq
    # (a 2Q logic: the levels hold the second quest's people - else the first quest's, the 2Q dungeons' shapes too)
    _sq.GAMBIT[:] = [1] if o.get("gambit") == "on" and d.get("q2") and not mode.RPG else []
    _sq.FIXED[:] = [1] if d.get("dungeons") == "off" and d.get("secondq") and d.get("q2") else []
    _sq.GAMBIT_MUGGERS.clear()
    _sq.GAMBIT_RPG[:] = [1] if o.get("gambit") == "on" and mode.RPG and d.get("q2") else []
    # (owner 2026-12-19) every seed: the dungeon plan (the first quest's levels spread over the grids - z1rpg.dshuffle's
    # spread_1q); a grid layout given by hand (the tests') skips it unless asked
    if layout is None or d["dungeons"] != "off" or d["bosses"] or d["ganonzelda"] != "no" or d["secondq"] or d["q2"] \
            or d["bombmen"] or d["goriya"]:
        import random
        # (0.108) the game the dungeon plan reads: no enemy shuffle yet - it was there, so the plan's rooms held
        # monsters already dealt (Moblins and Lynels in levels), and the final build's deal took those for overworld
        # monsters and drew the overworld group's (Darknuts, Wizzrobes) in levels that don't load their pictures
        base0 = _build(src, layout, seed, ow=dict(ow, enemies=False), final=False)
        if ow["enemies"]:                       # (gambit-test, owner 2026-12-29: the boss groups with the enemy shuffle)
            from . import enemymix
            d["bosscommon"] = enemymix.common_free()
            d["bossdeal"] = enemymix.boss_deal(seed, d["bosscommon"])
        dp = dshuffle.plan(src, base0, d, random.Random(f"z1rpg-dungeons-{seed}"
                                                       + (f"-{owquest.ATTEMPT}" if owquest.ATTEMPT else "")), roll(seed)["sword_pieces"])
        if info is not None:
            info["dungeons"] = dp
        dsaved = dshuffle.setup(dp)
        if dp.get("layout"):
            layout = dp["layout"]
    try:
        from . import upgrade, mode
        gamb = o.get("gambit") == "on"
        if not (o["overworld"] or o["majors"] or o["mapcomp"] != "no" or o["hearts"] != "no" or ow["armos"] or gamb):
            if not mode.RPG:
                return done(_build(src, layout, seed, player=player, dungeons=dp, ow=ow))
            base = _build(src, layout, seed, dungeons=dp, ow=ow, final=False)   # (0.217: the enchanter's item
            upgrade.NEEDED = rando.needed_quests(src, base, None, roll(seed)["sword_pieces"])   # once placed)
            from . import roomext                       # (0.225: each level's map its own picture - rando.own_maps)
            keep = dict(roomext.EXTRA)
            try:
                roomext.EXTRA.update(rando.own_maps(src, base))
                return done(_build(src, layout, seed, player=player, dungeons=dp, ow=ow))
            finally:
                roomext.EXTRA.clear()
                roomext.EXTRA.update(keep)
        import random
        base = _build(src, layout, seed, dungeons=dp, ow=ow, final=False)
        if mode.RPG and o.get("gambit") == "on":   # (the test branch: z1rpg.gambit_rpg - the stat old men it deals to)
            from . import gambit_rpg
            ch = roll(seed)
            _stat_men(seed, dp, ch)
            gambit_rpg.STAT_MEN[:] = list(ch["statmen"]["men"])
            gambit_rpg.MUGGERS[:] = gambit_rpg.item_muggers(dp, ch)
            gambit_rpg.MUG_N[:] = [len(ch["statmen"].get("muggers", ()))]
        p = rando.plan(src, base, o, random.Random(f"z1rpg-rando-{seed}"), roll(seed)["sword_pieces"])
        if mode.RPG:                            # (0.217, owner 2026-12-21: the enchanter never takes a quest item
            upgrade.NEEDED = rando.needed_quests(src, base, p, roll(seed)["sword_pieces"])  # whose trade is needed)
        if info is not None:
            info["plan"] = p
        saved = rando.setup(p)
        try:
            return done(_build(src, layout, seed, p, player, dp, ow), p)
        finally:
            rando.restore(saved)
    finally:
        from . import upgrade
        upgrade.NEEDED = set()
        if dsaved is not None:
            dshuffle.restore(dsaved)


def _stat_men(seed, dungeons, choices) -> None:
    """The stat old men where the dungeon plan put them (choices["statmen"] updated in place)."""
    ppl = (dungeons or {}).get("people")
    if ppl is not None:                         # (owner 2026-12-19: z1rpg.people - the stat old men where they went,
        st = choices["statmen"]["men"]          #  each with his boosts; a new one's from his own roll)
        xr = _Random(f"z1rpg-statmen-extra-{seed}")
        mug = {(n, c) for n, c, _, _ in dungeons.get("muggers", ())}
        men = []
        for k, pos in enumerate(ppl["stat"]):
            offer = st[k][2] if k < len(st) else tuple(xr.sample(range(5), 3))
            if pos is None:
                continue
            new = (pos[0], dshuffle.move(dungeons, *pos))
            if new not in mug:
                men.append(new + (offer,))
        choices["statmen"]["men"] = men
        choices["statmen"]["muggers"] = list(dungeons.get("muggers", ()))
        choices["statmen"]["bomb_levels"] = sorted({n for n, _ in ppl["bomb"]})
    elif dungeons is not None and dshuffle.is_2q(dungeons["options"]):     # (z1rpg.secondq's old man rooms)
        from . import secondq
        mug = {(n, c) for n, c, _, _ in dungeons.get("muggers", ())}
        choices["statmen"]["men"] = [(lv, dshuffle.move(dungeons, lv, rm), st) for (lv, rm), (_l, _r, st) in
                                     zip(secondq.SLOTS, choices["statmen"]["men"])
                                     if (lv, dshuffle.move(dungeons, lv, rm)) not in mug]
        choices["statmen"]["muggers"] = list(dungeons.get("muggers", ()))
    elif dungeons is not None:                  # (z1rpg.dshuffle) the stat old men follow their rooms
        choices["statmen"]["men"] = [(lv, dshuffle.move(dungeons, lv, rm), st) for lv, rm, st in choices["statmen"]["men"]]
        if dungeons.get("hidden"):              # (owner 2026-12-19: Level 5's man off the map again - his own roll)
            n, c = dshuffle.HIDDEN
            choices["statmen"]["men"].append((n, dshuffle.move(dungeons, n, c),
                                              tuple(_Random(f"z1rpg-statmen-extra-{seed}").sample(range(5), 3))))


def _build(src: bytes, layout: dict = None, seed: int = 0, plan: dict = None, player=(), dungeons: dict = None,
           ow: dict = None, final: bool = True) -> bytes:
    R.version(src)
    from . import mode
    counter.WORD = P.level_word(player)         # (owner 2026-12-20: the player's word over the minimap)
    if not mode.RPG:
        return _build_vanilla(src, layout, seed, plan, player, dungeons, ow, final)
    from . import gambit_rpg                    # (the test branch: RPG on gambitomize's deal while the game is built)
    gambit_rpg.CUR = (plan or {}).get("gambit") if (plan or {}).get("gambit", {}).get("rpg") else None
    try:
        return _build_rpg(src, layout, seed, plan, player, dungeons, ow, final)
    finally:
        gambit_rpg.CUR = None


def _build_rpg(src, layout, seed, plan, player, dungeons, ow, final) -> bytes:
    from . import mode, gambit_rpg
    choices = roll(seed)
    from . import people
    people.CUR.clear()                          # (owner 2026-12-19: the hungry Goriyas' pictures, DRAW's)
    people.CUR.update((dungeons or {}).get("goriya_tiles") or {})
    _stat_men(seed, dungeons, choices)
    out = R.expand(src)
    space.reset(out)
    if ow:                                      # (owner 2026-12-20: the overworld quest - before the rest reads it)
        owquest.apply(out, ow.get("owquest"), ow["seed"], ow.get("owshuffle"), ow.get("armos"), ow.get("anyroads"))
    if ow and ow.get("armos"):                  # (owner 2026-12-15: ZORA's Shuffle Armos)
        owquest.armos_moved(rando.shuffle_armos(out, ow["seed"])[0])
    if ow and owquest.FULL_WHERE and not trade.WHERE:   # (0.237: the full mixed deal - the trades' caves where it put them)
        trade.WHERE.update(owquest.FULL_WHERE)
    quotes.reset(out)
    # (owner 2026-12-16) the overworld submenu's maps and compasses: only with maps and compasses shuffled
    counter.SUBMENU = bool(plan and plan.get("options", {}).get("mapcomp", "no") != "no")
    upgrade.setup(seed)                         # (owner 2026-12-15: the upgrade woman's item and price)
    from . import bonus
    bonus.plan(seed, dungeons["used"] if dungeons is not None and "used" in dungeons
               else {1: range(128), 2: range(128)})
    if bonus.CUR:                               # (the shops selling a heart container)
        bonus.CUR["shops"] = [sp[1] for sp, it in (plan or {}).get("items", {}).items()
                              if sp[0] == "shop" and it == bonus.HEART]
    from . import horseshoe                     # (owner 2026-12-16: the hidden room, the final build's only)
    from . import shrines                       # (the test branch: after the bonus' and the horseshoe's squares)
    if final:
        horseshoe.plan(seed, src, dungeons, layout)
        from . import relics                    # (the test branch: the seed's relics - before the shrines' prizes)
        relics.plan(seed, True, gambit_rpg.CUR or False)
        shrines.plan(seed, src, dungeons, layout, True, bool(gambit_rpg.CUR))
        if shrines.CUR.get("shrines"):          # (the smuggler's roll, wares and words: before z1rpg.quotes.finish)
            from . import smuggler
            smuggler.early(out, seed, True, bool(gambit_rpg.CUR))
    else:
        horseshoe.CUR.clear()
        shrines.CUR.clear()
        from . import relics
        relics.CUR.clear()
    trade.quotes_for(out, choices["sword_pieces"])
    from . import cavequote
    cavequote.reserve(out)                      # (owner 2026-12-16: the wood sword and letter caves' words)
    from . import l9hints
    l9hints.reserve(out)                        # (owner 2026-12-16: Level 9's old men's words)
    bonus.quotes(out)
    upgrade.CUR["quote"] = upgrade.quotes(out)                               # (the trades' quote numbers: TCAVE's, bank 8)
    from . import damage
    q2 = dungeons is not None and dshuffle.is_2q(dungeons["options"])
    damage.apply(seed, q2)                      # (owner 2026-12-17: enemy damage rolled per seed, in its ranges)
    from . import newenemies
    for t in (newenemies.ROCKB, newenemies.BOMB):   # (the test branch: a dark Octorok's red bomb and its blast)
        stats.DMG_HP.pop(t, None)
        if newenemies.ON:
            stats.DMG_HP[t] = newenemies.CUR["bomb"]
    stats.DMG_HP.pop(newenemies.FAIRY, None)    # (the Pink Devil's fairy twins)
    if newenemies.ON:
        stats.DMG_HP[newenemies.FAIRY] = newenemies.CUR["p_fairy"]
    if q2:                                      # (owner 2026-12-19: 2Q's Ropes - the red Lynel's health)
        choices["health"][enemies.ROPE] = choices["health"][enemies.RED_LYNEL]
    g = gate.Gate()
    stats.MUG_AMOUNTS[:] = [[dict(zip(st, am)).get(k, 0) for k in range(5)]
                            for _, _, st, am in choices["statmen"].get("muggers", ())]    # (z1rpg.secondq's muggers)
    gambit_rpg.reserve(out)                     # (the test branch: the gambitomized shops' words)
    from . import markers                       # (the test branch: the overworld's markers, as built - mapcomp's refresh)
    markers.prepare(out, (ow or {}).get("owquest"), True)
    code = stats.build(out, g, choices["gains"], choices["statmen"]["amounts"], choices["luck"]["gains"])   # bank 8's routines (registered in g)
    gambit_rpg.LABELS.clear()
    gambit_rpg.LABELS.update(code.labels)
    sw = R.find(out, 7, bytes.fromhex("a000e00df002a008201579"), "stick: the swing's draw")
    save.apply(out, g, choices, [stick.helpers(sw + 11), quest.helpers2(), mapcomp.helpers3()])
    code.labels["HCOPY"] = save.HCOPY_AT
    from . import relics
    if newenemies.ON or shrines.CUR.get("shrines") or relics.CUR.get("shops") or relics.CUR.get("used"):  # (the test branch: z1rpg.newenemies' /
        from .asm import Asm                    #  shrines' / relics' bank 8 routines)
        a8 = Asm(space.next_free(out, "bank8"))
        if newenemies.ON:
            newenemies.code8(a8, g, out)
        shrines.code8(a8, g)
        from . import smuggler
        smuggler.code8(a8, g, out)
        relics.code8(a8, g, out)
        c8 = a8.final()
        assert space.alloc(out, "bank8", c8) == a8.org
        code.labels.update(a8.labels)
    gate.install(out, g, code)
    stats.hooks(out, g)
    stick.apply(out, g)
    rods.apply(out, g)
    quest.apply(out, stick.helpers(0))
    trade.apply(out, g)
    statmen.apply(out, choices["statmen"])
    economy.reserve(out)
    upgrade.apply(out, g)                       # (owner 2026-12-15: her cave, the room item's touch, recorder, bow)                        # (owner 2026-12-15: the pay hint caves' six hints, filled at the end)
    from . import shopquote
    shopquote.apply(out, bool(gambit_rpg.CUR))  # (0.234, owner 2026-12-22: E12's and C16's shops' words)
    gambit_rpg.hook(out)                        # (the test branch: GSR from InitCave)
    gambit_rpg.price_hook(out)                  # (the test branch: an item mugger's price row)
    from . import cavelines
    cavelines.apply(out, seed, True)            # (0.262, owner 2026-12-28: the caves' everyday words, one of each list)
    from . import goriyaquote
    goriyaquote.reserve(out)                    # (0.263: the hungry Goriya's words, filled at the end - 0.266: in
    quotes.finish(out)                          #  what cavelines left of the old quotes' places)
    tweaks.apply(out, choices["sword_pieces"])
    if dungeons is not None:
        dshuffle.install(out, dungeons)
        dshuffle.exit_hook(out, bool(dungeons.get("extras")))
    else:                                       # (owner 2026-12-15) Ganon's roar in the game's own dungeons too
        dshuffle.vanilla_roar(out, src)
        if bonus.CUR:
            dshuffle.exit_hook(out, False)
    drops.apply(out)
    redbomb.apply(out)
    counter.apply(out)
    if counter.SUBMENU:
        counter.submenu(out)                    # (owner 2026-12-16: the overworld submenu's map and compass)
    roomext.apply(out, {**roomext.EXTRA, **horseshoe.extra(), **shrines.extra()}, gate_call=bool(gambit_rpg.CUR))
    abilities.apply(out)
    if newenemies.ON:                           # (the test branch: before z1rpg.enemies - its HP calls NDARK)
        newenemies.apply(out, True)
    enemies.apply(out, choices["health"])
    if q2:                                      # (owner 2026-12-19) 2Q's Ropes flash, its Stalfos throw swords: the
        for at in (0x934D, 0x938D):             #  game's quest tests (bank 4: LDA $062D,Y / BEQ) take the second's way
            R.patch(out, 4, at, b"\xf0", b"\xd0", "build: 2Q's Ropes and Stalfos")
    banksafe.apply(out, abilities.STUBS, enemies.STUBS)
    levels.apply(out, layout)
    if final:                                   # (the shuffles' own builds read the grids: not there)
        bonus.rooms(out, src)
        bonus.apply(out)
        bonus.person(out)
    if plan is not None:
        rando.write(out, plan)
    if dungeons is not None:
        dshuffle.entrances(out, dungeons, plan)
    if final and plan is not None:              # (0.141: the whirlwind's drop where Link can stand and walk in)
        rando.recorder_safe(out)
    rando.whirl_mazes(out)                      # (0.155: the whirlwind through the Lost Hills)
    rando.push_again(out)                       # (0.155: the any roads' rocks move every visit)
    if ow and ow.get("enemies"):                # (owner 2026-12-15: the enemy shuffle, ZORA's groups)
        from . import enemymix
        em = enemymix.apply(out, src, ow["seed"], (dungeons or {}).get("bossdeal"))
        # (0.196) each hungry one's picture from its level's group as the enemy shuffle packed it (the pictures
        # moved: the plain sets' tiles drew halves of two monsters); DRAW's table, bank 8
        sets = (dungeons or {}).get("goriya_sets") or {}
        if people.CUR and "hg_t" in code.labels and em.get("hungry"):
            hr = _Random(f"z1rpg-hungry-{seed}")
            at = R.off(8, code.labels["hg_t"])
            for lv in sorted(people.CUR):
                opts = em["hungry"].get("ABC".index(sets.get(lv, "A")), [people.VANILLA_TILE])
                people.CUR[lv] = opts[hr.randrange(len(opts))]
                out[at + lv] = people.CUR[lv]
    if final and ow:                            # (owner 2026-12-20: the start screen - last of the overworld's)
        from . import start as ST
        ST.apply(out, src, ow.get("start"), ow["seed"])
    economy.apply(out, seed)                    # (owner 2026-12-15: secrets, door repair, shops, bomb upgrade, hints' prices)
    gambit_rpg.finish(out)                      # (the test branch: the shops' final wares and prices, the bomb price)
    gambit_rpg.display_hooks(out, src)          # (the test branch: the Armos', the coast's and rooms' items shown right)
    P.apply(out, player)
    horseshoe.write(out)                        # (after the enemy shuffle: the room stays empty)
    shrines.apply(out, src)                     # (the test branch: after the enemy shuffle - its rooms the built game's)
    from . import relics                        # (the test branch: the relics' shop slots, RPG on)
    relics.apply(out)
    from . import shopquote
    shopquote.write(out)                        # (0.234: shop D's prices on E12 / C16, from the build's own)
    lag.cap(out)                                # (0.228, owner 2026-12-22: no room of 8 monsters that lag - last)
    return bytes(R.finish(out))


def _relics_kill() -> bool:
    from . import relics
    return relics.kill_on()


def _build_vanilla(src: bytes, layout: dict = None, seed: int = 0, plan: dict = None, player=(),
                   dungeons: dict = None, ow: dict = None, final: bool = True) -> bytes:
    """(owner 2026-12-19) RPG off (z1rpg.mode): the game as it was made, the shuffles' work only."""
    out = R.expand(src)
    space.reset(out)
    if ow:                                      # (owner 2026-12-20: the overworld quest)
        owquest.apply(out, ow.get("owquest"), ow["seed"], ow.get("owshuffle"), ow.get("armos"), ow.get("anyroads"))
    from . import horseshoe, bonus, l9hints
    horseshoe.CUR.clear()                       # (none of the extras)
    bonus.CUR.clear()
    from . import shrines, save as _save        # (the test branch: the Shrines flag)
    _save.VANILLA_ON[0] = False
    if final:
        from . import relics                    # (the test branch: the seed's relics - before the shrines' prizes)
        relics.plan(seed, False, (plan or {}).get("gambit") or False)
        shrines.plan(seed, src, dungeons, layout, False, bool(plan and plan.get("gambit")))
    else:
        shrines.CUR.clear()
        from . import relics
        relics.CUR.clear()
    if ow and ow.get("armos"):
        owquest.armos_moved(rando.shuffle_armos(out, ow["seed"])[0])
    if ow and owquest.FULL_WHERE and not trade.WHERE:   # (0.237: the full mixed deal - where it put the caves)
        trade.WHERE.update(owquest.FULL_WHERE)
    quotes.reset(out)                           # (owner 2026-12-19: the pay hint caves' and Level 9's old men's
    if shrines.CUR.get("shrines"):              # (the test branch: the smuggler's roll, wares and words)
        from . import smuggler
        smuggler.early(out, seed, False, bool(plan and plan.get("gambit")))
    economy.reserve(out)                        #  hints still Z1RPG's - only what the game has)
    l9hints.reserve(out)
    from . import oldhints, shopquote, gambitize
    gamb = bool(plan and plan.get("gambit"))    # (the test branch: z1rpg.gambitize)
    oldhints.reserve(out, seed)                 # (0.230, owner 2026-12-22: levels 1-8's old men say hints of the pool)
    shopquote.apply(out, gamb)                  # (0.234, owner 2026-12-22: E12's and C16's shops' words)
    if gamb:
        gambitize.reserve(out)
    from . import cavelines
    cavelines.apply(out, seed, False)           # (0.262, owner 2026-12-28: the caves' everyday words, one of each list)
    from . import goriyaquote
    goriyaquote.reserve(out)                    # (0.263: the hungry Goriya's words, filled at the end - 0.266: in
    quotes.finish(out)                          #  what cavelines left of the old quotes' places)
    if dungeons is not None:
        dshuffle.install(out, dungeons)
        dshuffle.exit_hook(out, bool(dungeons.get("extras")))
    levels.apply(out, layout)
    if layout and any(g in (3, 4) for g in layout.values()):
        save.apply_vanilla(out)                 # (grids 3 and 4's room memory: one file, kept in its save RAM)
    if dungeons is not None and dshuffle.is_2q(dungeons["options"]):
        for at in (0x934D, 0x938D):             # (the second quest's Ropes and Stalfos: its quest tests)
            R.patch(out, 4, at, b"\xf0", b"\xd0", "build: 2Q's Ropes and Stalfos")
    ppl = (dungeons or {}).get("people")
    if ppl:                                     # (z1rpg.people: a bomb man's level his routine; the hungry one's
        from . import people                    #  picture - one for all levels, as ZORA's)
        from .statmen import TABLE
        for lv in sorted({n for n, _ in ppl["bomb"]}):
            R.put(out, 1, TABLE + 2 * lv, people.BOMB_ROUTINE.to_bytes(2, "little"))
        if ppl["bomb"]:
            people.bomb_update(out, set(people.BOMB_LEVELS_VANILLA) | {n for n, _ in ppl["bomb"]})
        tiles = dungeons.get("goriya_tiles") or {}
        if tiles and not (ow and ow.get("enemies")):   # (the enemy shuffle sets it itself, ZORA's way)
            out[R.off(1, people.HEAP_TILE + 0x3870)] = tiles[min(tiles)]
    if plan is not None:
        rando.write(out, plan)
    if gamb:
        gambitize.apply(out, plan["gambit"], src)
    if dungeons is not None:
        dshuffle.entrances(out, dungeons, plan)
    if final and plan is not None:
        rando.recorder_safe(out)
    if ow and ow.get("enemies"):
        from . import enemymix
        enemymix.apply(out, src, ow["seed"], (dungeons or {}).get("bossdeal"))
    from . import newenemies
    if final and ow:                            # (owner 2026-12-20: the start screen)
        from . import start as ST
        ST.apply(out, src, ow.get("start"), ow["seed"])
    economy.apply_vanilla(out, seed)            # (the shops' prices spread; the rest the game's own)
    maps = bool(plan and plan.get("options", {}).get("mapcomp") == "yes")
    counter.SUBMENU = bool(plan and plan.get("options", {}).get("mapcomp", "no") != "no")
    if roomext.EXTRA or gamb or shrines.extra():  # (z1rpg.mapv: numbered maps and compasses on a floor; the test
        from . import mapv                      #  branch: gambitomize - a room's item as Link would get it; shrines)
        roomext.apply(out, {**roomext.EXTRA, **shrines.extra()}, savx=mapv.SAVX, gate_call=gamb)
    from . import markers                       # (the test branch: the overworld's markers, as built - hudv's VDRAW)
    markers.prepare(out, (ow or {}).get("owquest"), False)
    if counter.COMPASS_COUNT or counter.MAP_NAME or counter.SUBMENU or maps or len(counter.WORD) == 6 or gamb \
            or newenemies.ON or shrines.CUR.get("shrines") or _relics_kill() or markers.CUR.get("marks"):   # (the HUD flags; the test branch:
                                        #  New Enemies' / the relics' kill /
                                        #  the shrines' bank 8 routines)
        from . import hudv                      #  on the game's HUD - z1rpg.hudv; the counter's rooms the built game's)
        from .asm import Asm
        if counter.COMPASS_COUNT:
            gm = rando.Game(src, bytes(out))
            rooms = {}
            for sp, it in gm.items.items():
                if sp[0] in ("room", "cellar") and it in rando.MAJOR and it != rando.HEART:
                    rooms.setdefault(sp[1], []).append(sp[2])
            counter.ROOMS.clear()
            counter.ROOMS.update({lv: tuple(rooms.get(lv, ())) for lv in range(1, 10)})
        g = gate.Gate()
        a = Asm(space.next_free(out, "bank8"))
        hud_on = hudv.apply(out, g, a, maps)
        if gamb:
            gambitize.gtake(a, g)
        if newenemies.ON:
            newenemies.code8(a, g, out)
        shrines.code8(a, g)
        from . import smuggler
        smuggler.code8(a, g, out)
        from . import relics as _rl
        _rl.code8(a, g, out)
        if hud_on:
            tweaks.blank_name(out)              # (owner 2026-12-20: z1rpg.counter writes the name - none as it loads)
        code = a.final()
        assert space.alloc(out, "bank8", code) == a.org
        if maps:
            from . import mapv
            mapv.wram(out, g)
        if gamb:
            gambitize.wram(out, g)
        gate.install(out, g, a)
        _rl.kill_hook_off(out)
        if newenemies.ON:                       # (the test branch: the New Enemies flag - after the gate)
            newenemies.apply(out, False)
        if hud_on:
            hudv.hook(out, g)
        if counter.SUBMENU:
            counter.submenu(out)
    shrines.apply(out, src)                     # (the test branch: after the enemy shuffle)
    from . import relics                        # (the test branch: the relics' items, RPG off)
    relics.apply(out)
    from . import roarhud                       # (0.244, owner 2026-12-25: -ROAR- for -LIFE- next to Ganon, RPG off)
    roarhud.apply(out)
    P.apply(out, player)
    from . import shopquote
    shopquote.write(out)                        # (0.234: shop D's prices on E12 / C16, from the build's own)
    lag.cap(out)                                # (0.228, owner 2026-12-22: no room of 8 monsters that lag - last)
    return bytes(R.finish(out))


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=f"Z1RPG {VERSION}")
    p.add_argument("rom")
    p.add_argument("out")
    p.add_argument("--ips")
    p.add_argument("--seed", type=int, help="the seed (default: a random one)")
    p.add_argument("--overworld", action="store_true", help="shuffle the overworld's entrances")
    p.add_argument("--majors", action="store_true", help="shuffle the major items")
    p.add_argument("--mapcomp", choices=rando.MODES, default="no", help="maps and compasses: no, yes (in the pool), inside (their level)")
    p.add_argument("--hearts", choices=rando.MODES, default="no", help="the levels' heart containers: no, yes, inside")
    p.add_argument("--dungeons", choices=dshuffle.MODES, default="off", help="dungeon room shuffle: off, within (each level's rooms over its own cells), full (rooms pooled between the levels), shapes (random dungeon shapes)")
    p.add_argument("--dlogic", choices=("default", "1q", "2q", "random", "1qchaos", "2qchaos", "tchaos"), default="default",
                   help="dungeon logic: the quest whose rooms, items, people, walls and monsters the dungeons use")
    p.add_argument("--secondq", action="store_true", help="2Q dungeons (with --dungeons off): the second quest's "
                   "levels, with 16 major items")
    p.add_argument("--bombmen", choices=("no", "yes", "random"), default="no", help="shuffle the bomb upgrade men: "
                   "two rolls of levels 1-8 - a rolled level keeps its own, else one takes an old man's room")
    p.add_argument("--goriya", choices=("no", "yes", "random"), default="no", help="shuffle the hungry Goriya: a "
                   "roll of levels 1-9 for each - it takes an old man's room (Level 9: the hint man's), a stat old "
                   "man its")
    p.add_argument("--pushq", action="store_true", help="2Q push block rooms: push block and stair rooms roll the second quest's layouts")
    p.add_argument("--extra-entrances", action="store_true", help="random shapes only: a cut-off section of a level "
                   "gets its own entrance (at a Door Repair cave's screen) instead of an opened wall")
    p.add_argument("--armos", action="store_true", help="shuffle the Armos: the item's Armos moves to another Armos "
                   "screen (C5, B13, D5, D14, E15), that screen's cave to C5 (ZORA's)")
    p.add_argument("--anyroads", action="store_true", help="with --overworld: the four any road caves shuffle with the "
                   "other entrances (ZORA's)")
    p.add_argument("--enemies", action="store_true", help="enemy shuffle: ZORA's enemy groups (the Gambitomizer's "
                   "Enemy Mix) - the monsters dealt into the levels' and the overworld's sprite groups again")
    p.add_argument("--bosses", action="store_true", help="boss shuffle: levels 1-8 draw their boss pictures and their "
                   "bosses again (ZORA's Shuffle Bosses)")
    p.add_argument("--ganonzelda", choices=dshuffle.GZ_MODES, default="no", help="shuffle Ganon and Zelda in Level 9 "
                   "(ZORA's): linked, Ganon must be beaten to reach Zelda; unlinked, not")
    p.add_argument("--compass", choices=("off", "on", "random"), default="off", help="a level's compass shows its item count on the HUD")
    p.add_argument("--mapname", choices=("off", "on", "random"), default="off", help="a level's map needed for its name over the minimap")
    p.add_argument("--counter", choices=("off", "on", "compass", "random"), default="off", help="the item counter: "
                   "a level's items found / total on the HUD - never, always, or once its compass is had")
    p.add_argument("--levelnum", choices=("shown", "hidden", "map", "random"), default="shown", help="the level "
                   "numbers over the minimap: shown, LEVEL-? always, or LEVEL-? until the level's map is had")
    p.add_argument("--owshuffle", choices=("none", "all", "dungeons", "open18", "random"), default="none",
                   help="the overworld shuffle: all caves (as --overworld), dungeons only (a mixed overworld: onto both "
                   "quests' 15 door screens, open ones first), all caves with levels 1-8 on entrances that need no "
                   "item, or random")
    p.add_argument("--owquest", choices=("1q", "2q", "1qmix", "2qmix", "random"), default="1q", help="the overworld "
                   "quest (ZORA's): the first's, the second's, either's secret caves dealt over both quests' places, "
                   "or random")
    p.add_argument("--start", choices=("vanilla", "easy", "full", "wood", "anyroad"), default="vanilla", help="the start screen: "
                   "H8, one of ZORA's 51 (easy) or 90 (full), or the wood sword cave's screen")
    p.add_argument("--spoiler", action="store_true", help="print where everything went")
    p.add_argument("--flags", help="the page's flagset (its options as one code): instead of the option flags")
    p.add_argument("--player", default="", help="player options, comma-separated: noflash, ctrl1, selectswap, "
                   "tunic=AA/BB/CC (Link's colors: no ring / blue ring / red ring)")
    a = p.parse_args(argv)
    src = open(a.rom, "rb").read()
    seed = a.seed if a.seed is not None else random.randrange(1 << 31)
    info = {"want_spoiler": a.spoiler}
    opts = {"overworld": a.overworld, "majors": a.majors, "mapcomp": a.mapcomp, "hearts": a.hearts,
            "dungeons": a.dungeons, "secondq": a.secondq, "dlogic": a.dlogic, "pushq": a.pushq, "extra": a.extra_entrances, "armos": a.armos,
            "anyroads": a.anyroads, "enemies": a.enemies, "bosses": a.bosses, "ganonzelda": a.ganonzelda,
            "compass": a.compass, "mapname": a.mapname, "bombmen": a.bombmen, "goriya": a.goriya,
            "counter": a.counter, "levelnum": a.levelnum,
            "start": a.start, "owquest": a.owquest, "owshuffle": a.owshuffle}
    if a.flags:
        opts = from_flagset(a.flags)
    out = build(src, seed=seed, options=opts, info=info,
                player=[o.replace("/", ",") for o in a.player.split(",") if o])
    open(a.out, "wb").write(out)
    if a.ips:
        open(a.ips, "wb").write(R.make_ips(src, out))
    if a.spoiler:                               # (the log alone: z1rpg.spoiler, as ZORA's Basic one)
        print(info["spoiler_text"], end="")
        return 0
    ms = mixed(seed, opts)
    print(f"Z1RPG {VERSION}: {a.out} ({R.version(src)}), seed {seed}: {dict((k, v) for k, v in roll(ms).items() if k not in ('gains', 'health', 'luck'))}")
    for t, hp in roll(ms)["health"].items():
        if t in enemies.NAMES:
            print(f"  {enemies.NAMES[t]}: {hp} HP")
    return 0


if __name__ == "__main__":
    sys.exit(main())
