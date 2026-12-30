"""Build checks (no emulator): both clean ROMs build; 256 KB, 16 banks; one file's menus; grids; no second quest.

The clean ROMs come from the environment: Z1RPG_PRG0 / Z1RPG_PRG1 (paths). A missing one is skipped."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from z1rpg import build, levels, rom as R, save, rando   # noqa: E402


def roms():
    for v in ("PRG0", "PRG1"):
        p = os.environ.get(f"Z1RPG_{v}") or os.environ.get(f"GAMBIT_{v}")
        if p and os.path.exists(p):
            yield v, open(p, "rb").read()


def main():
    n = 0
    for v, src in roms():
        assert R.version(src) == v
        out = build.build(src)
        assert len(out) == R.HEADER + 16 * R.BANK_SIZE and out[4] == 16, v
        assert out[R.off(7, 0xC000):R.off(7, 0xC000) + R.BANK_SIZE] == \
            out[R.HEADER + 15 * R.BANK_SIZE:R.HEADER + 16 * R.BANK_SIZE], "bank 15 is the fixed bank"
        from z1rpg import dshuffle             # (0.177: the first quest's levels spread over the grids)
        assert all(levels.grid_of(out, n_) == dshuffle.SPREAD[n_] for n_ in range(1, 10))
        # a level moved to grid 3: its block and its room memory
        lay = {**levels.FIRST_QUEST, 9: 4, 3: 3}
        moved = build.build(src, lay)
        assert levels.grid_of(moved, 9) == 4 and levels.grid_of(moved, 3) == 3
        info = levels._word(moved, 6, levels.INFO_TABLE + 2 * 9)
        assert levels._word(moved, 6, info + levels.INFO_MEMORY) == save.GRID_WORK[4]
        # the save RAM map: grids 3 and 4's copies and the free room don't overlap, inside files 2-3's flags
        spans = [(a, a + save.CELLS) for a in list(save.GRID_WORK.values()) + list(save.GRID_SAVED.values())]
        spans.append(save.FREE_SAVE)
        spans.sort()
        assert all(a[1] <= b[0] for a, b in zip(spans, spans[1:])) and spans[0][0] >= 0x6212 and spans[-1][1] <= 0x6512
        # the seed's starting HP: written for a new file, the same for the same seed
        for sd in (1, 2, 3):
            c = build.roll(build.mixed(sd))      # (0.105: the rolls take the seed mixed with the flags)
            hp = c["start_hp"]
            assert 1 <= hp <= 16 and 1 <= c["start_mp"] <= 16 and all(1 <= c[k] <= 5 for k in ("str", "int", "def"))
            out_s = build.build(src, seed=sd)
            assert out_s == build.build(src, seed=sd)
            assert bytes([0xA9, hp, 0x8D, 0x22, 0x64]) in out_s
            assert bytes([0xA9, c["def"], 0x8D, 0x22 + 11, 0x64]) in out_s
        # the seed's Octorok health: red 3-8, blue 6-10, in the spawn's table
        for sd in (1, 2, 3):
            h = build.roll(sd)["health"]
            assert all(3 <= h[t] <= 8 for t in (7, 8)) and all(6 <= h[t] <= 10 for t in (9, 10))
            assert 8 <= h[0x10] <= 12 and 12 <= h[0x0F] <= 20 and 14 <= h[0x11] <= 25 and all(0 <= h[t] <= 5 for t in (0x1B, 0x1C, 0x1D, 0x14, 0x15))
            assert 10 <= h[0x2A] <= 14 and 15 <= h[0x06] <= 20 and 8 <= h[0x27] <= 16 and 30 <= h[0x3D] <= 40
        # the randomizer (z1rpg.rando): every option on, the same seed the same game; the base build untouched
        from z1rpg import rando
        opts = {"overworld": True, "majors": True, "mapcomp": "yes", "hearts": "inside"}
        info = {}
        r1 = build.build(src, seed=4, options=opts, info=info)
        assert r1 == build.build(src, seed=4, options=opts) and r1 != build.build(src, seed=4)
        assert build.build(src, seed=4) == build.build(src, seed=4, options={})
        p = info["plan"]
        b4 = build.build(src, seed=4)
        rando.LAYOUT.update({n_: levels.grid_of(b4, n_) for n_ in range(1, 10)})    # (0.177: the built grids)
        assert sorted(map(str, p["items"].values())) == sorted(map(str, rando.Game(src, b4).items.values()))
        rando.LAYOUT.clear()
        # the recorder takes Link to the levels' shuffled screens (ZORA's rooms and drop ys)
        for lvl in range(1, 9):
            (screen,) = [s for s in p["entrances"] if p["dests"][s] == lvl]
            assert (r1[R.off(1, 0xA010 + lvl - 1)], r1[R.off(1, 0xA119 + lvl - 1)]) == rando.recorder_bytes(screen)
        assert rando.recorder_bytes(14) == (29, 0x8D) and rando.recorder_bytes(60) == (59, 0xAD)
        # player options: only their bytes change; a custom-graphics ROM is taken
        from z1rpg import player as P
        rp = build.build(src, seed=4, player=["noflash", "ctrl1", "selectswap", "tunic=2A,21,16"])
        base = build.build(src, seed=4)
        changed = [i for i in range(len(base)) if base[i] != rp[i]]
        assert 0 < len(changed) < 120 and rp[R.TUNIC_COPIES[0]:R.TUNIC_COPIES[0] + 3] == bytes([0x2A, 0x21, 0x16])
        gfx = bytearray(src)
        o, n_ = R.SPRITE_BLOCKS[0]
        gfx[o:o + n_] = bytes(b ^ 0x5A for b in gfx[o:o + n_])
        assert R.custom(bytes(gfx)) and R.version(bytes(gfx)) == v and len(build.build(bytes(gfx), seed=4)) == len(base)
        # the dungeon room shuffle (z1rpg.dshuffle): the same seed the same game; every level's rooms dealt over its
        # own cells; with the randomizer too
        from z1rpg import dshuffle
        dopts = {"dungeons": "within", "pushq": True}
        dinfo = {}
        d1 = build.build(src, seed=5, options=dopts, info=dinfo)
        assert d1 == build.build(src, seed=5, options=dopts) and d1 != build.build(src, seed=5)
        w = dinfo["dungeons"]["where"]
        own = {L.level_num: set(L.room_nums) for L in dshuffle._z().parse(R.prepare(src)).levels}
        for (lv, _a), b in w.items():           # (0.275: shape rules on the game's own shapes - its own cells)
            assert b in own[lv], (lv, _a, b)
        build.build(src, seed=5, options=dict(dopts, overworld=True, majors=True, mapcomp="yes", hearts="yes"))
        finfo = {}
        f1 = build.build(src, seed=6, options={"dungeons": "full", "pushq": True}, info=finfo)
        assert f1 == build.build(src, seed=6, options={"dungeons": "full", "pushq": True})
        assert sum(finfo["dungeons"]["foreign"].values()) > 0
        sinfo = {}
        s1 = build.build(src, seed=7, options={"dungeons": "shapes", "pushq": True}, info=sinfo)
        assert s1 == build.build(src, seed=7, options={"dungeons": "shapes", "pushq": True})
        assert sorted(sinfo["dungeons"]["layout"]) == list(range(1, 10))
        # the spoiler log (z1rpg.spoiler): every option's game has one
        for opts in ({}, {"dungeons": "shapes"}, {"majors": True, "overworld": True, "dungeons": "full"}):
            sp = {"want_spoiler": True}
            build.build(src, seed=8, options=opts, info=sp)
            t = sp["spoiler_text"]
            assert t.startswith("Z1RPG ") and "\nITEMS\n" in t and "\nCAVES\n" in t and "LEVEL 9 MAP\n" in t
        build.build(src, seed=7, options={"dungeons": "shapes", "overworld": True, "majors": True,
                                          "mapcomp": "yes", "hearts": "yes"})
        # (owner 2026-12-15) extra dungeon entrances: each at a Door Repair screen, now its level's; the old man says so
        xinfo = {"want_spoiler": True}
        xo = {"dungeons": "shapes", "extra": True, "overworld": True, "majors": True}
        for xs in range(24, 40):                # (0.105: the seed mixed with the flags - the first seed with one)
            xinfo = {"want_spoiler": True}
            x1 = build.build(src, seed=xs, options=xo, info=xinfo)
            if xinfo["dungeons"]["extras"]:
                break
        assert x1 == build.build(src, seed=xs, options=xo, info={"want_spoiler": True})
        ex = xinfo["dungeons"]["extras"]
        assert ex and all(x1[R.off(6, rando.LEVEL_BLOCK_DEST + rando.start_where(xinfo["plan"]).get(s_, s_))] >> 2 == lv
                          for s_, lv, _r in ex)
        assert any(", " in ln for ln in xinfo["spoiler_text"].split("\n") if ln.startswith("Level ") and "located at" in ln)
        # (owner 2026-12-15) Shuffle Armos, shuffle any roads (ZORA's)
        ao = {"armos": True, "anyroads": True, "overworld": True, "majors": True}
        a1 = build.build(src, seed=1, options=ao)
        assert a1 == build.build(src, seed=1, options=ao)
        rando._paths()
        from gambit import overworld as GO
        assert a1[GO.ARMOS_SCREENS] != 0x24 and len({a1[GO.ANY_ROAD_SCREENS + k] for k in range(4)}) == 4
        # (owner 2026-12-15) enemy shuffle: with random shapes too
        eo = {"enemies": True, "dungeons": "shapes"}
        e1 = build.build(src, seed=5, options=eo)
        assert e1 == build.build(src, seed=5, options=eo) and e1 != build.build(src, seed=5, options={"dungeons": "shapes"})
        # (owner 2026-12-15) boss shuffle, Shuffle Ganon and Zelda (ZORA's)
        for bo in ({"bosses": True}, {"ganonzelda": "linked", "dungeons": "within"},
                   {"ganonzelda": "unlinked", "bosses": True, "dungeons": "shapes", "extra": True}):
            bi = {}
            b1 = build.build(src, seed=7, options=bo, info=bi)
            assert b1 == build.build(src, seed=7, options=bo)
        # IPS round trip
        assert R.apply_ips(src, R.make_ips(src, out)) == out
        n += 1
        print(f"{v} ok")
    if not n:
        print("skipped: no clean ROM (set Z1RPG_PRG0 / Z1RPG_PRG1)")


if __name__ == "__main__":
    main()
