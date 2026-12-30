"""Enemy shuffle (owner 2026-12-15: "like ZORA"): the Gambitomizer's Enemy Mix (gambit.mix) on the built game -
ZORA's Shuffle Enemy Groups with the overworld's group and Level 9 in the deal, and its overworld monster shuffle:

  - the fifteen kinds that move (Zol, Goriyas, Darknuts, Vire, Pols Voice, Like Like, Wizzrobes, Wallmaster, Rope,
    Stalfos, Gibdo, Lanmolas, Tektites, Lynels, Moblins) are dealt into the sprite groups (levels 1/2/7, 3/5/8, 4/6/9
    and the overworld), their pictures copied in; every room and overworld screen is drawn again from its group;
  - ZORA's bars: Lanmola, Wallmaster, Vire, Zol and Like Like never on the overworld, Lanmolas never in the layouts
    they crash in, no blue Moblin (or any palette-3 monster) on a screen with a rock or gravestone to push.

The bosses (gambit-test, owner 2026-12-29): ZORA's Randomize Boss Groups (B40) as part of the shuffle - the seven
boss pictures (Dodongo, Gleeok, Aquamentus, Gohma, Manhandla, Digdogger, Patra) dealt again into the three boss
picture sets, one of Aquamentus, Manhandla or Digdogger (the special) into the common set every level loads (RPG off and no
relics only: common_free); every
boss room draws again from the bosses its level's set now holds (boss_deal: the dungeon plan redraws them, before
the logic's check - dshuffle.redraw_bosses; apply packs the pictures). z1rpg's boss shuffle (ZORA's B34) is still
its own option, before it. Each build of the seed draws the same deal (the logic
reads it too: only Pols Voice blocks its walk, and Link always has a sword).

A blue Moblin in a level keeps the overworld's colors (owner 2026-12-15, as the Gambitomizer's): InitObject's health
store (fixed bank $FD67: STA $0485,X, bank 4 in) goes through MB, which sends sprite palette 3 the overworld blue
Moblin's colors when a blue Moblin starts in a level.
"""
from . import rom as R, space

INIT_AT, INIT_BYTES = 0xFD67, bytes.fromhex("9d8504")      # bank 7: InitObject's STA ObjHP,X


def common_free() -> bool:
    """(gambit-test, owner 2026-12-29) The common block's tiles (background patterns $30-$4F, ZORA's boss expansion)
    are Z1RPG's own with RPG on (the stat icons, the stick, the HUD's) and with the Relics flag ($40-$4D): the special
    boss goes there only with RPG off and no relics."""
    from . import mode, relics
    return not mode.RPG and not relics.ON


def boss_deal(seed, common: bool):
    """(gambit-test, owner 2026-12-29) ZORA's PS-BGRP-01 boss deal for the seed - the same in every build of it.
    common: ZORA's own (a special - Aquamentus, Manhandla or Digdogger - in the common block, and what else fits);
    else the seven dealt into blocks A, B, C alone (each drawing a block of those it fits; one that fits none sits the
    seed out - 136 tiles for 136), dealt again till each holds one (C, Level 9's 8 tiles: Patra or Digdogger)."""
    from .rando import _paths
    _paths()
    from gambit import mix as MX
    import zora.generate.steps.randomize_boss_groups as RBG
    rng = MX._Rng(f"z1rpg {seed} boss deal")
    if common:
        return RBG.deal_bosses(rng)
    while True:
        free = list(RBG.BLOCK_FREE_TILES[:3])
        blocks = {g: [] for g in RBG.GROUPS}
        for boss in RBG.BOSS_ORDER:
            fits = [k for k in range(3) if RBG.BOSSES[boss].cost <= free[k]]
            if not fits:                        # (136 tiles for 136: one that no longer fits sits the seed out)
                continue
            k = fits[rng.below(len(fits))]
            free[k] -= RBG.BOSSES[boss].cost
            blocks[k].append(boss)
        if all(blocks[k] for k in range(3)):
            return RBG.BossDeal(None, blocks)


def apply(out: bytearray, src: bytes, seed, bosses=None) -> dict:
    """The Gambitomizer's gambit.mix.apply, but over all four room grids (z1rpg.levels: any level in any grid; ZORA's
    reader wants levels 1-6 in one block and 7-9 in another, so it reads the game with the first quest's pointers -
    grids 1 and 2 its blocks, 3 and 4 its second quest's - and every room of the four is drawn again: a room's new
    monster comes from its own old monster's group, whatever level it is in). Only the bytes the deal changes go
    into the game."""
    from .rando import _paths
    _paths()
    from gambit import mix as MX, overworld as O, rom as GR
    import zora.generate.steps.shuffle_enemy_groups as SEG
    import zora.generate.steps.shuffle_overworld_monsters as OWM
    from zora.generate.steps.group_banks import Staged
    from zora.model.enums import Enemy, EnemySpriteSet
    from zora.model.rooms import EnemySpec
    from zora.rom.base_rom import remember_base_rom
    from zora.rom.parse.rom_file import parse_rom
    from zora.rom.serialize.rom_file import serialize_to_rom
    from zora.rom.serialize.levels import encode_level_block
    from zora.rom.layout import LEVEL_1_6_DATA_ADDRESS_Q2, LEVEL_7_9_DATA_ADDRESS_Q2
    from . import levels as LV
    special = frozenset(s for s in range(128) if set(O.ways_in(out, s, 1, True)) & {"bracelet", "grave"})
    remember_base_rom(GR.for_zora(src))
    snap = bytearray(out[:R.HEADER + 8 * R.BANK_SIZE])
    snap[4] = 8
    for n, g in LV.FIRST_QUEST.items():         # (the reader's pointers; the game keeps its own)
        LV.set_grid(snap, n, g)
    snap = bytes(snap)
    with MX._lenient():
        base_world = parse_rom(snap)
        base = serialize_to_rom(base_world, snap)
        gw = parse_rom(snap)
        van = parse_rom(bytes(src))
    blocks = list(gw.blocks) + list(gw.blocks_2q)
    code = getattr(gw.dungeon_nothing_code, "value", gw.dungeon_nothing_code)
    q2 = [encode_level_block(b, code) for b in base_world.blocks_2q]
    van_codes = {s.screen_num: s.screen_code for s in van.overworld.screens}
    rng = MX._Rng(f"z1rpg {seed} enemy mix")
    consts = {SEG: dict(BRACELET_SCREENS=special,
                        WIZZROBE_BARRED_SCREENS=MX._by_layout(van_codes, gw, SEG.WIZZROBE_BARRED_SCREENS)),
              OWM: dict(BRACELET_SCREENS=special,
                        PEAHAT_BARRED_SCREENS=MX._by_layout(van_codes, gw, OWM.PEAHAT_BARRED_SCREENS),
                        LEEVER_BARRED_SCREENS=MX._by_layout(van_codes, gw, OWM.LEEVER_BARRED_SCREENS))}
    tiers = {EnemySpriteSet.A: 0, EnemySpriteSet.B: 1, EnemySpriteSet.C: 2}
    goriya = next((lv for lv in gw.levels if any(r.room_num in lv.room_nums and r.enemy == Enemy.HUNGRY_GORIYA
                                                  for r in lv.block.rooms)), None)
    tier = tiers.get(goriya.enemy_sprite_set, 0) if goriya else 0
    staged = Staged()
    # (0.278, SirLinkalot 2026-12-30: a red Darknut drawn split down the middle) every monster's pictures one run of
    # tiles - gambit.mix's _contiguous: the deal and the packing (a frame names its left half, the right half two
    # tiles on; the Darknut was packed around the Wallmaster's fixed tiles)
    import contextlib
    contig = MX._contiguous(SEG) if hasattr(MX, "_contiguous") else contextlib.nullcontext()
    contig.__enter__()
    packed, pack0 = {}, SEG.pack_enemies         # (0.196: each group's packed pictures - a hungry one's tile per level)
    SEG.pack_enemies = lambda *a_, **k_: packed.setdefault("p", pack0(*a_, **k_))
    try:
      with MX._lenient(), MX._constants(consts):
        OWM.shuffle_overworld_monsters(gw, gw.overworld, rng)
        deal, gtile, redrawn = SEG.shuffle_enemy_groups(blocks, gw, tier, rng, gw.overworld,
                                                        gw.enemies.hp[Enemy.ZOL], staged, True, False)
        for block, offset, data in staged.tiles:
            gw.sprites.write_tile(block, offset, data)
        for offset, value in sorted(staged.frames.items()):
            gw.enemies.set_frame_bytes(offset, [value])
        if staged.mixed_lists is not None:
            gw.enemies.mixed_enemy_data = staged.mixed_lists
        for screen in gw.overworld.screens:
            if screen.screen_num in staged.overworld_monsters:
                screen.enemy_spec = EnemySpec(enemy=staged.overworld_monsters[screen.screen_num])
        if staged.item_carrier_operands is not None:
            gw.item_carrier_operands = staged.item_carrier_operands
        gw.overworld_wizzrobe_patch = staged.red_wizzrobe_overworld
        gw.object_type_operand_873d = SEG.OBJECT_TYPE_OPERAND
        new = bytearray(serialize_to_rom(gw, snap))
        boss_bytes = []
        if bosses is not None:                  # (gambit-test, owner 2026-12-29: ZORA's PS-SPR-02 pack, the seed's deal -
                                                #  bosses: its common block or not, as the dungeon plan drew it)
            import zora.generate.steps.randomize_boss_groups as RBG
            sb = Staged()
            RBG.pack_bosses(gw, boss_deal(seed, bosses), sb)
            for block, offset, data in sb.tiles:
                gw.sprites.write_tile(block, offset, data)
            for offset, value in sorted(sb.frames.items()):
                gw.enemies.set_frame_bytes(offset, [value])
            if sb.aquamentus_tiles is not None:
                gw.enemies.aquamentus_tile_layout_table = sb.aquamentus_tiles
                gw.enemies.aquamentus_sprite_ptr = sb.aquamentus_open_mouth
            if sb.gleeok_body_tiles is not None:
                gw.enemies.gleeok_body_tiles = sb.gleeok_body_tiles
                gw.enemies.gleeok_head_sprite_ptr_a = sb.gleeok_neck
                gw.enemies.gleeok_head_sprite_ptr_b = sb.gleeok_head
                gw.enemies.gleeok_head_sprite_ptr_c = sb.frames[RBG.GLEEOK_HEAP_OFFSET]
            new2 = bytearray(serialize_to_rom(gw, snap))
            boss_bytes = [i for i in range(len(new)) if new2[i] != new[i]]
            new = new2
    finally:
        SEG.pack_enemies = pack0
        contig.__exit__(None, None, None)
    # (grids 3 and 4: the reader's second quest, which no level reads - written here)
    for at, before, block in zip((LEVEL_1_6_DATA_ADDRESS_Q2, LEVEL_7_9_DATA_ADDRESS_Q2), q2, gw.blocks_2q):
        after = encode_level_block(block, code)
        for i, (x, y) in enumerate(zip(before, after)):
            if x != y:
                new[at + i] = y
    changed = [i for i in range(len(snap)) if new[i] != base[i]]
    from zora.rom.layout import MIXED_ENEMY_DATA_ADDRESS, MIXED_ENEMY_DATA_SIZE
    lists = range(MIXED_ENEMY_DATA_ADDRESS, MIXED_ENEMY_DATA_ADDRESS + MIXED_ENEMY_DATA_SIZE)
    clash = [i for i in changed if (i - R.HEADER) // R.BANK_SIZE not in (3, 6) and out[i] != src[i]
             and i not in lists]                # (0.267: enemy variety's mixed lists - redrawn here too)
    assert not clash, ("enemy shuffle over Z1RPG's bytes", [hex(i) for i in clash[:8]])
    bclash = [i for i in boss_bytes if out[i] != src[i]]   # (the boss pictures and frames: the game's own till now)
    assert not bclash, ("boss pictures over Z1RPG's bytes", [hex(i) for i in bclash[:8]])
    for i in changed:
        out[i] = new[i]
    _moblin(out)
    # (0.196) a hungry one's tile choices in each level group (0-2: the A, B, C picture sets), ZORA's way
    # (PS-EGRP-06: the candidates' first tiles, never the seed monster's; Wallmaster's $AC; none: $8E)
    hungry = {}
    for g, slots in (packed.get("p") or {}).items():
        c = [slots[e][0] for e in SEG.GORIYA_CANDIDATES if e in slots and e != deal.seed]
        if SEG.E.WALLMASTER in slots:
            c.append(SEG.WALLMASTER_GORIYA_TILE)
        hungry[g] = c or [SEG.GORIYA_FALLBACK_TILE]
    return dict(groups={g: [e.name for e in deal.members(g)] for g in sorted(deal.groups)}, seed=deal.seed.name,
                rooms=redrawn, bytes=len(changed), hungry=hungry,
                bosses=bosses)


def _moblin(out: bytearray) -> None:
    from gambit import enemies as GE
    from gambit.asm import Asm
    a = Asm(space.next_free(out, "bank4"))
    a.label("init").abs(0x9D, 0x0485).b(0xA5, 0x00, 0xC9, GE.MOBLIN).br(0xF0, "mb").b(0x60)
    GE.moblin_code(a)
    code = a.bytes()
    assert space.alloc(out, "bank4", code) == a.org
    R.patch(out, 7, INIT_AT, INIT_BYTES, bytes([0x20, a.org & 0xFF, a.org >> 8]), "enemymix: a blue Moblin's colors")
