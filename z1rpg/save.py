"""One save file, twice the room (owner 2026-12-14). Ported from Legend of Link's one-file menus (lol_af), which
were played through; the spots are checked against the clean ROM.

The game keeps three files in save RAM. Z1RPG shows and uses only the first; the other two files' save RAM becomes
the first file's extra room:

  file 2's world flags  $6212-$6391 (384 bytes) and file 3's $6392-$6511 (384 bytes):
    $6212-$6291  grid 3's room memory, working copy   (the second quest's old levels 1-6 grid)
    $6292-$6311  grid 4's room memory, working copy   (the old levels 7-9 grid)
    $6312-$6391  grid 3's, saved copy
    $6392-$6411  grid 4's, saved copy
    $6412-$6421  the stats, working copy (z1rpg.stats)   $6422-$6431  their saved copy   $6432-$6445  stats scratch
    $6446-$6511  FREE (204 bytes): kept for quests
  file 2's / 3's items $6042-$6091 (80 bytes), names $600A-$6019 (16 bytes): FREE (the menus never show them)
  NOT free (0.141): file 1's name $6002-$6009, its items $601A-$6041, and the files' tables past luck - $6512-$6514
  the active flags (0: the menu erases the file, as RETRY did with stats' DTIER there), then $6515, $6518 and $651B
  (three bytes each)

Grids 1 and 2 keep the game's own room memory (RAM $06FF / $077F, saved with the file by the game). Grids 3 and 4's
working copies live in save RAM: a load copies saved -> working (a new file clears both first), a save copies
working -> saved, so a reset without saving undoes progress there just as it does in grids 1 and 2.

Menus (bank 2):
  load   $A635 (JMP $EBA1, a file started) -> LOAD: a new file (MARKER not set) clears the grids' saved copies and
         sets the stats' to their starting values; then saved -> working; the hearts mirror (stats SYNC); JMP $EBA1.
  save   $A72B (JSR $9D2A, the save) -> SAVE: working -> saved (grids and stats); JMP $9D2A.
  rows   the file select's 2nd and 3rd rows and Links aren't drawn; the cursor and REGISTER / ELIMINATE skip them;
         the menu's file check and its erase of unregistered files leave files 2 and 3's save RAM alone.
  quest  the file always saves the first quest (no second quest: z1rpg.quest).
  LIFE   (owner 2026-12-14) the file select shows the file's LV and HP, not hearts.
"""
from . import rom as R, space
from .asm import Asm
from . import stats as ST
from .gate import call

SLOT = 0x16                             # the menu's current file
MARKER, MARKER_VALUE = 0x067B, 0x5A     # (the file's unused item byte) $5A once this file's grid memory is set up
GRID_WORK = {3: 0x6212, 4: 0x6292}
GRID_SAVED = {3: 0x6312, 4: 0x6392}
FREE_SAVE = (ST.SCRATCH_END, 0x650E)     # save RAM free for later (quests)
CELLS = 0x80
HCOPY_AT = None                         # (bank 8) the helpers' copy at power-on: the gate's HCOPY (z1rpg.build)


def _copy(a: Asm, to_saved: bool, stats: bool = True) -> None:
    for g in (3, 4):
        src, dst = (GRID_WORK[g], GRID_SAVED[g]) if to_saved else (GRID_SAVED[g], GRID_WORK[g])
        lb = f"cp{to_saved}{g}"
        a.b(0xA0, CELLS - 1).label(lb).abs(0xB9, src).abs(0x99, dst).b(0x88).br(0x10, lb)
    if not stats:
        return
    src, dst = (ST.STATS, ST.SAVED) if to_saved else (ST.SAVED, ST.STATS)
    lb = f"cps{to_saved}"
    a.b(0xA0, ST.N_STATS - 1).label(lb).abs(0xB9, src).abs(0x99, dst).b(0x88).br(0x10, lb)
    from .luck import LUCK, LUCK_S                                            # (owner 2026-12-16: luck, saved too)
    a.abs(0xAD, LUCK if to_saved else LUCK_S).abs(0x8D, LUCK_S if to_saved else LUCK)


VANILLA_ON = [False]                    # (z1rpg.shrines: apply_vanilla done for this build)


def apply_vanilla(rom: bytearray) -> dict:
    """(owner 2026-12-19) RPG off (z1rpg.mode) with grids 3 or 4 in use: their room memory kept as with RPG on - one
    file (files 2 and 3's save RAM its room), a load copies saved -> working (a new file clears them first), a save
    working -> saved. The rest of the menus the game's own."""
    VANILLA_ON[0] = True
    a = Asm(space.next_free(rom, "bank2"))
    a.label("load").abs(0xAD, MARKER).b(0xC9, MARKER_VALUE).br(0xF0, "l_cp")
    a.b(0xA9, MARKER_VALUE).abs(0x8D, MARKER).b(0xA9, 0x00)
    for g in (3, 4):
        a.b(0xA0, CELLS - 1).label(f"cl{g}").abs(0x99, GRID_SAVED[g]).b(0x88).br(0x10, f"cl{g}")
    a.label("l_cp")
    _copy(a, False, stats=False)
    a.abs(0x4C, 0xEBA1)
    a.label("save")
    _copy(a, True, stats=False)
    a.abs(0x4C, 0x9D2A)
    _menus(a)
    code = a.final()
    assert space.alloc(rom, "bank2", code) == a.org
    _menu_patches(rom, dict(a.labels))
    return dict(a.labels)


def _menus(a: Asm) -> None:
    """The one-file menus' routines (both modes)."""
    a.label("reg_next").b(0xE6, SLOT, 0xA5, 0x12, 0xC9, 0x0F).br(0xD0, "r_w")
    a.b(0xA4, SLOT, 0xC0, 0x01).br(0xD0, "r_w").b(0xA9, 0x03, 0x85, SLOT)
    a.label("r_w").b(0xA4, SLOT, 0xC0, 0x04).br(0xD0, "r_ret").b(0xA0, 0x00, 0x84, SLOT)
    a.label("r_ret").b(0x60)
    a.label("reg_used").b(0xC0, 0x01).br(0xF0, "u_yes").b(0xC0, 0x02).br(0xF0, "u_yes").abs(0xB9, 0x0633).b(0x60)
    a.label("u_yes").b(0xA9, 0x01, 0x60)
    a.label("keep").b(0xB1, 0x06).abs(0x99, 0x0633).br(0xD0, "k_ret")
    a.b(0xC0, 0x01).br(0xF0, "k_yes").b(0xC0, 0x02).br(0xF0, "k_yes").b(0xA9, 0x00)
    a.label("k_ret").b(0x60)
    a.label("k_yes").b(0xA9, 0x00, 0x91, 0x0A, 0xA9, 0x01, 0x60)
    a.label("chk1").b(0xA9, 0x00).abs(0x8D, 0x0634).abs(0x8D, 0x0635)
    a.b(0xA2, 0x0F, 0xA9, 0x24).label("nm").abs(0x9D, 0x0640).b(0xCA).br(0x10, "nm")
    a.b(0xA5, SLOT, 0xC9, 0x01, 0x60)
    a.label("row_skip").b(0xE6, SLOT, 0xE6, 0x13, 0x60)


def _menu_patches(rom: bytearray, L: dict) -> None:
    j = lambda op, lab: bytes([op, L[lab] & 0xFF, L[lab] >> 8])
    R.patch(rom, 2, 0xA635, bytes.fromhex("4ca1eb"), j(0x4C, "load"), "save: the file's start")
    R.patch(rom, 2, 0xA72B, bytes.fromhex("202a9d"), j(0x20, "save"), "save: the save")
    R.patch(rom, 2, 0xA20F, bytes.fromhex("e616a416c004d004a0008416"), j(0x20, "reg_next") + bytes([0xA4, SLOT]),
            "save: the cursor's next row")
    R.patch(rom, 2, 0xA24E, bytes.fromhex("b93306"), j(0x20, "reg_used"), "save: register's used files")
    R.patch(rom, 2, 0x9EC8, bytes.fromhex("b93306"), j(0x20, "reg_used"), "save: register's first free file")
    R.patch(rom, 2, 0x9069, bytes.fromhex("b106993306"), j(0x20, "keep"), "save: unregistered files erased")
    R.patch(rom, 2, 0xA2FE, bytes.fromhex("a516c903"), j(0x20, "chk1") + b"\xEA", "save: the files' check")
    R.patch(rom, 2, 0xA69C, bytes.fromhex("c903"), bytes.fromhex("c901"), "save: the files' Links")
    b2 = R.off(2, 0x8000)
    tbl = bytes(rom).index(bytes.fromhex("c4a4c4a4c4a41ea5"), b2, b2 + 0x4000) + 2
    rom[tbl:tbl + 4] = bytes([L["row_skip"] & 0xFF, L["row_skip"] >> 8] * 2)
    qs = bytes(rom).index(bytes.fromhex("993306b92d06a00091cc"), b2, b2 + 0x4000) + 3
    rom[qs:qs + 3] = bytes([0xA9, 0x00, 0xEA])


def apply(rom: bytearray, gt, start: dict = None, helpers=None) -> dict:
    start = start or {"start_hp": 16, "start_mp": 1, "str": 1, "int": 1, "def": 1}
    a = Asm(space.next_free(rom, "bank2"))
    # LOAD: a new file clears its grids' saved memory; saved -> working; the game's tail
    a.label("load").abs(0xAD, MARKER).b(0xC9, MARKER_VALUE).br(0xD0, "l_new").abs(0x4C, "l_cp")
    a.label("l_new")
    a.b(0xA9, MARKER_VALUE).abs(0x8D, MARKER).b(0xA9, 0x00)
    for g in (3, 4):
        a.b(0xA0, CELLS - 1).label(f"cl{g}").abs(0x99, GRID_SAVED[g]).b(0x88).br(0x10, f"cl{g}")
    for k in range(ST.N_STATS):                                              # the stats' starting values
        a.b(0xA9, ST.DEFAULTS.get(k, 0)).abs(0x8D, ST.SAVED + k)
    # (owner 2026-12-14) the seed's start (z1rpg.build): HP and max HP 1-16, MP and max MP 1-16, STR / INT / DEF 1-5
    a.b(0xA9, start["start_hp"]).abs(0x8D, ST.SAVED + 0).abs(0x8D, ST.SAVED + 2)
    a.b(0xA9, start["start_mp"]).abs(0x8D, ST.SAVED + 4).abs(0x8D, ST.SAVED + 5)            # MP and max MP 1-16
    for key, k in (("str", 9), ("int", 10), ("def", 11)):
        a.b(0xA9, start[key]).abs(0x8D, ST.SAVED + k)
    from .luck import LUCK_S
    a.b(0xA9, start.get("luck", {"start": 1})["start"]).abs(0x8D, LUCK_S)       # (owner 2026-12-16) the start's luck
    a.b(0xA9, 0x01).abs(0x8D, 0x0657)                                       # the stick in the sword slot
    a.label("l_cp")
    blobs = [] if helpers is None else (list(helpers) if isinstance(helpers, (list, tuple)) else [helpers])
    for k, h in enumerate(blobs):                                            # the helpers into save RAM
        hb = h.final()
        assert 0 < len(hb) <= 256
        a.b(0xA0, len(hb) - 1).label(f"hl_c{k}").abs(0xB9, f"hblob{k}").abs(0x99, h.org).b(0x88).br(0xD0, f"hl_c{k}")
        a.abs(0xAD, f"hblob{k}").abs(0x8D, h.org)
    _copy(a, False)
    a.b(*call(gt.fn("SYNC")))
    a.abs(0x4C, 0xEBA1)
    if blobs:
        a.abs(0x4C, "save_e")
        for k, h in enumerate(blobs):
            a.label(f"hblob{k}").b(*h.final())
        a.label("save_e")
    # SAVE: working -> saved; the game's save
    a.label("save")
    _copy(a, True)
    a.abs(0x4C, 0x9D2A)
    # The cursor's next row: elimination ($12 = $0F) jumps past rows 2 and 3; registering skips them through the
    # game's own used-file loop ($A24E, reg_used), which keeps the arrow's y in step. Rows 0-3 (3: END).
    a.label("reg_next").b(0xE6, SLOT, 0xA5, 0x12, 0xC9, 0x0F).br(0xD0, "r_w")
    a.b(0xA4, SLOT, 0xC0, 0x01).br(0xD0, "r_w").b(0xA9, 0x03, 0x85, SLOT)
    a.label("r_w").b(0xA4, SLOT, 0xC0, 0x04).br(0xD0, "r_ret").b(0xA0, 0x00, 0x84, SLOT)
    a.label("r_ret").b(0x60)
    # files 2 and 3 count as used (register finds no room there); else the file's active flag. Z/A as LDA $0633,Y.
    a.label("reg_used").b(0xC0, 0x01).br(0xF0, "u_yes").b(0xC0, 0x02).br(0xF0, "u_yes").abs(0xB9, 0x0633).b(0x60)
    a.label("u_yes").b(0xA9, 0x01, 0x60)
    # KEEP: the menu's load erases every unregistered file (Y its file): files 2 and 3 are kept (their save RAM is
    # file 1's room) - set inactive, Z clear. Y kept (the caller loops on it).
    a.label("keep").b(0xB1, 0x06).abs(0x99, 0x0633).br(0xD0, "k_ret")
    a.b(0xC0, 0x01).br(0xF0, "k_yes").b(0xC0, 0x02).br(0xF0, "k_yes").b(0xA9, 0x00)
    a.label("k_ret").b(0x60)
    a.label("k_yes").b(0xA9, 0x00, 0x91, 0x0A, 0xA9, 0x01, 0x60)
    # CHK1: the menu's check of every file stops after file 1; files 2 and 3 never active, their names blank
    a.label("chk1").b(0xA9, 0x00).abs(0x8D, 0x0634).abs(0x8D, 0x0635)
    a.b(0xA2, 0x0F, 0xA9, 0x24).label("nm").abs(0x9D, 0x0640).b(0xCA).br(0x10, "nm")
    a.b(0xA5, SLOT, 0xC9, 0x01, 0x60)
    # a file row not drawn (rows 2 and 3)
    a.label("row_skip").b(0xE6, SLOT, 0xE6, 0x13, 0x60)
    code = a.final()
    assert space.alloc(rom, "bank2", code) == a.org
    L = a.labels
    # (owner 2026-12-14: the story froze at power-on) the helpers into save RAM at power-on too, not only at a file's
    # load: the title's story draws items (the item draw jumps into helpers 2). The game's init (fixed bank $E44C:
    # JSR $B4E8, bank 5 in) -> JSR BOOT (bank 5): JSR $B4E8 / LDX #HCOPY / JSR GATE (bank 8: the copies) / RTS
    global HCOPY_AT
    h8 = Asm(space.next_free(rom, "bank8"))
    h8.label("hcopy")
    for k, h in enumerate(blobs):
        hb = h.final()
        h8.b(0xA0, len(hb) - 1).label(f"hc{k}").abs(0xB9, f"hd{k}").abs(0x99, h.org).b(0x88).br(0xD0, f"hc{k}")
        h8.abs(0xAD, f"hd{k}").abs(0x8D, h.org)
    h8.b(0x60)
    for k, h in enumerate(blobs):
        h8.label(f"hd{k}").b(*h.final())
    hc = h8.final()
    assert space.alloc(rom, "bank8", hc) == h8.org
    HCOPY_AT = h8.labels["hcopy"]
    # (owner 2026-12-14) the file select's LIFE: the file's LV and HP (its saved stats) instead of hearts - its
    # hearts call (bank 2 $A516: LDY #$0C / JSR $6E79, the hearts into the tile buffer's two rows: $030E-$0315 the
    # upper, $0319-$0320 the lower) -> FS: "LV nn" above, "HP nnn" below (blank for a file not yet started)
    sv = ST.SAVED
    f = Asm(space.next_free(rom, "bank2"))
    f.label("fs").b(0xA2, 0x07)
    f.label("fs_c").b(0xA9, 0x24).abs(0x9D, 0x030E).abs(0x9D, 0x0319).b(0xCA).br(0x10, "fs_c")
    f.abs(0xAD, sv + 6).br(0xF0, "fs_r")
    f.b(0xA9, 0x15).abs(0x8D, 0x030E).b(0xA9, 0x1F).abs(0x8D, 0x030F)                 # "LV"
    f.abs(0xAD, sv + 6).b(0xA2, 0x00)
    f.label("fs_t").b(0xC9, 0x0A).br(0x90, "fs_d").b(0xE9, 0x0A, 0xE8).br(0xD0, "fs_t")
    f.label("fs_d").abs(0x8D, 0x0312).b(0x8A).br(0xF0, "fs_h").abs(0x8D, 0x0311)
    f.label("fs_h").b(0xA9, 0x11).abs(0x8D, 0x0319).b(0xA9, 0x19).abs(0x8D, 0x031A)    # "HP"
    f.abs(0xAD, sv + 0).b(0x85, 0x00).abs(0xAD, sv + 1).b(0x85, 0x01).b(0xA2, 0x00)
    f.label("fs_l").b(0xA5, 0x00, 0x38, 0xE9, 100, 0xA8, 0xA5, 0x01, 0xE9, 0x00).br(0x90, "fs_m")
    f.b(0x85, 0x01, 0x84, 0x00, 0xE8).br(0xD0, "fs_l")
    f.label("fs_m").b(0x86, 0x02, 0xA5, 0x00, 0xA2, 0x00)
    f.label("fs_u").b(0xC9, 0x0A).br(0x90, "fs_o").b(0xE9, 0x0A, 0xE8).br(0xD0, "fs_u")
    f.label("fs_o").abs(0x8D, 0x031E).b(0x8A, 0xA4, 0x02).br(0xD0, "fs_k").b(0xC9, 0x00).br(0xF0, "fs_s")
    f.label("fs_k").abs(0x8D, 0x031D)
    f.label("fs_s").b(0xA5, 0x02).br(0xF0, "fs_r").abs(0x8D, 0x031C)
    f.label("fs_r").b(0x60)
    fc = f.final()
    assert space.alloc(rom, "bank2", fc) == f.org
    old = bytes.fromhex("a00c20796ee616e613")
    c = R.find(rom, 2, old, "save: the file select's hearts")
    R.patch(rom, 2, c + 2, old[2:5], bytes([0x20, f.org & 0xFF, f.org >> 8]), "save: the file select's hearts")
    b5 = Asm(space.next_free(rom, "bank5"))
    b5.label("boot").abs(0x20, 0xB4E8).b(*call(gt.fn("HCOPY"))).b(0x60)
    bc = b5.final()
    assert space.alloc(rom, "bank5", bc) == b5.org
    old = bytes.fromhex("20acb420e8b4")
    c = R.find(rom, 7, old, "save: the game's init")
    R.patch(rom, 7, c + 3, old[3:], bytes([0x20, b5.org & 0xFF, b5.org >> 8]), "save: the game's init")
    j = lambda op, lab: bytes([op, L[lab] & 0xFF, L[lab] >> 8])

    R.patch(rom, 2, 0xA635, bytes.fromhex("4ca1eb"), j(0x4C, "load"), "save: the file's start")
    R.patch(rom, 2, 0xA72B, bytes.fromhex("202a9d"), j(0x20, "save"), "save: the save")
    R.patch(rom, 2, 0xA20F, bytes.fromhex("e616a416c004d004a0008416"), j(0x20, "reg_next") + bytes([0xA4, SLOT]),
            "save: the cursor's next row")
    R.patch(rom, 2, 0xA24E, bytes.fromhex("b93306"), j(0x20, "reg_used"), "save: register's used files")
    R.patch(rom, 2, 0x9EC8, bytes.fromhex("b93306"), j(0x20, "reg_used"), "save: register's first free file")
    R.patch(rom, 2, 0x9069, bytes.fromhex("b10699330 6".replace(" ", "")), j(0x20, "keep"), "save: unregistered files erased")
    R.patch(rom, 2, 0xA2FE, bytes.fromhex("a516c903"), j(0x20, "chk1") + b"\xEA", "save: the files' check")
    R.patch(rom, 2, 0xA69C, bytes.fromhex("c903"), bytes.fromhex("c901"), "save: the files' Links")
    # the file select's step table: its 2nd and 3rd DrawFileRow ($A4C4) skipped
    b2 = R.off(2, 0x8000)
    tbl = bytes(rom).index(bytes.fromhex("c4a4c4a4c4a41ea5"), b2, b2 + 0x4000) + 2
    rom[tbl:tbl + 4] = bytes([L["row_skip"] & 0xFF, L["row_skip"] >> 8] * 2)
    # the file always saved as the first quest (LDA QuestNumbers,Y / LDY #0 / STA ($CC),Y -> LDA #0)
    qs = bytes(rom).index(bytes.fromhex("993306b92d06a00091cc"), b2, b2 + 0x4000) + 3
    rom[qs:qs + 3] = bytes([0xA9, 0x00, 0xEA])
    return dict(L)
