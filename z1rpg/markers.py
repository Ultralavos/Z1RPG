"""Markers (the test branch, owner 2026-12-29; the Gambitomizer's gambit.markers): the icon of the item an overworld
secret needs, drawn into the secret's square.

  none    no markers
  have    a marker only once Link has that item (bombs: at least one)
  on      every marker, always
  random  one of the three, drawn with the seed

What needs what (gambit.overworld.marks on the built game): a bomb wall bombs; a burnable bush the candle; a push
rock the power bracelet; a recorder screen the recorder (the stair's square); a grave that pushes the bracelet's
icon, no item needed. The art: gambit.markers.art (the square's own four tiles, the item's sprite over its middle,
outlined in black).

How (Z1RPG has no room for the Gambitomizer's way - a picture for each kind in the common background patterns: with
RPG on they are the HUD's): every overworld screen has one secret at most, so one marker's picture at a time, in
four tiles of the background table (SLOTS: RPG on $56-$59 - z1rpg.mapcomp's number slots, which the item screen's
pictures time-share; RPG off $5C-$5F, blank and unused). Each other call of bank 8's per-frame routine (RPG on:
z1rpg.mapcomp's refresh in stats' DRAW; RPG off: z1rpg.hudv's VDRAW), on the overworld in play (level 0, mode 5 -
a cave is mode $0B) on a screen with a marker Link may see: one tile of the picture into CHR RAM through the tile
buffer, then (the square still its plain look: not opened) the square's four tiles on the screen (nametable $2000:
the play area from row 8; every nametable the same there). PlayAreaTiles stay the game's (the square solid as
ever). The item screen open (RPG on, its pictures in the slots): the square's plain tiles back on the screen (each
call while it stays open), the picture again once it closes. A new screen: drawn plain, the marker a few frames
after Link arrives. (The item screen's slide doesn't run bank 8's routine: with the Relics flag and relics owned,
their pictures load into the slots as it slides - the square shows them till it is open.)

RAM: RAM (by mode); $0195 a call's scratch (z1rpg.relics' TMP: its own routines' alone)."""
import random

MODES = ("none", "have", "on")
MODE = "none"
CUR = {}                                # the build's plan (prepare)
RAM = {True: (0x0140, 0x0141), False: (0x015A, 0x015B)}   # SCR, ST: the screen (its marker's state: $FF none), the
                                        # state: tiles sent + $80 shown ($40: the item screen open - the plain tiles
                                        # back each call). RPG on: z1rpg.hudv's (RPG off's) first two; RPG off:
                                        # z1rpg.stats' (RPG on's) - the stack page's unused bottom
MKX = 0x0195                            # (a call's scratch - z1rpg.relics' TMP, its own routines' scratch alone)
SLOTS = {True: (0x56, 0x57, 0x58, 0x59), False: (0x5C, 0x5D, 0x5E, 0x5F)}
SUBMENU = 0xE1                          # the item screen's step (0 closed)
PLAY = 0x6530                           # PlayAreaTiles: 22 tiles a column, column-major


def pick(mode, seed) -> str:
    if mode == "random":
        mode = random.Random(f"z1rpg {seed} markers").choice(MODES)
    assert mode in MODES, mode
    return mode


def prepare(rom, owquest: str, rpg: bool) -> dict:
    """The markers of the built overworld (CUR): [(screen, column, row, icon, item address, least, plain tiles,
    marker tiles, pictures)]. Empty with "none"."""
    CUR.clear()
    if MODE == "none":
        return CUR
    from .rando import _paths
    _paths()
    from gambit import overworld as O, markers as GM
    quest = 2 if str(owquest or "1q").startswith("2q") else 1
    slots = SLOTS[rpg]
    out = []
    for s, c, r, icon, sq in sorted(O.marks(bytes(rom), quest)):
        base = GM.quad(rom, sq)
        parts = list(zip(base, GM._split(GM.art(rom, base, icon))))
        tiles, pics = [], []
        for t0, data in parts:
            if data == GM._bytes(GM._bg(rom, t0)):
                tiles.append(t0)
            else:
                tiles.append(slots[len(pics)])
                pics.append(data)
        addr, least = GM.NEED[icon]
        if MODE == "on":
            least = 0
        out.append((s, c, r, icon, addr, least, base, tuple(tiles), tuple(pics)))
    seen = set()
    CUR["marks"] = [m for m in out if not (m[0] in seen or seen.add(m[0]))]   # (one a screen: the first)
    CUR["rpg"] = rpg
    return CUR


def frame(a, buf: int, busy: str, own: str = None, submenu: bool = False, wait: int = None) -> None:
    """Into bank 8's per-frame code (an other call; X the tile buffer's next record). Wrote a record: X past it,
    JMP busy. Owns the slots (a marker shown or coming): JMP own (None: on). submenu: the item screen open puts the
    square's plain tiles back (RPG on: its pictures take the slots). wait: a byte that, not 0, lets the code after
    go first (z1rpg.relics' RD: the stick's hiding sprite blanked again). Else on, X as it was."""
    marks = CUR.get("marks")
    if not marks:
        return
    slots = SLOTS[CUR["rpg"]]
    SCR, ST = RAM[CUR["rpg"]]
    mki = lambda: a.b(0xA4, 0xEB).abs(0xB9, "mk_idx").b(0xA8)              # Y = the screen's marker
    a.abs(0x8E, MKX)
    a.b(0xA5, 0x10).br(0xD0, "mk_rs")                                       # the overworld (level 0)
    a.b(0xA5, 0x12, 0xC9, 0x05).br(0xD0, "mk_rs")                           # in play (mode 5: not a cave's $0B)
    a.b(0xA4, 0xEB).abs(0xB9, "mk_idx").b(0xC9, 0xFF).br(0xD0, "mk_m")      # the screen's marker
    a.label("mk_rs").b(0xA9, 0xFF).abs(0x8D, SCR).b(0xA9, 0x00).abs(0x8D, ST)
    a.abs(0x4C, "mk_on")
    a.label("mk_m").b(0xA5, 0xEB).abs(0xCD, SCR).br(0xF0, "mk_same")
    a.abs(0x8D, SCR).b(0xA9, 0x00).abs(0x8D, ST)                            # (a new screen: drawn plain)
    a.label("mk_same")
    if submenu:
        a.b(0xA5, SUBMENU).br(0xF0, "mk_cl")
        a.abs(0xAD, ST).b(0x29, 0xC0).br(0xD0, "mk_pl")                    # (shown: the plain tiles back - each call
        a.b(0xA9, 0x00).abs(0x8D, ST).abs(0x4C, "mk_on")                    #  while it stays open: the relics' box
        a.label("mk_pl").b(0xA9, 0x40).abs(0x8D, ST)                        #  can take the buffer's first records)
        mki()
        _nt(a, buf, "mk_b")
        a.abs(0x4C, busy)
        a.label("mk_cl").abs(0xAD, ST).b(0x29, 0x40).br(0xF0, "mk_c2")     # (closed again: the picture again)
        a.b(0xA9, 0x00).abs(0x8D, ST)
        a.label("mk_c2")
    if wait is not None:
        a.abs(0xAD, wait).br(0xF0, "mk_go").abs(0x4C, "mk_on")
        a.label("mk_go")
    mki()
    a.abs(0xBE, "mk_item").abs(0xBD, 0x0600).abs(0xD9, "mk_min").br(0xB0, "mk_hv")
    a.abs(0xAD, ST).br(0x30, "mk_own").abs(0x4C, "mk_on")                   # (not had yet: the slots not ours)
    a.label("mk_hv").abs(0xAD, ST).br(0x30, "mk_own").abs(0xD9, "mk_np").br(0x90, "mk_up")
    a.abs(0x4C, "mk_nt")
    a.label("mk_own").abs(0xAE, MKX)
    a.abs(0x4C, own or "mk_on")
    # one tile of the picture: the marker's pictures (mk_plo / mk_phi) + 16 * ST -> CHR $1000 + 16 * its slot
    a.label("mk_up").b(0xA5, 0x0C, 0x48, 0xA5, 0x0D, 0x48)
    a.abs(0xB9, "mk_plo").b(0x85, 0x0C).abs(0xB9, "mk_phi").b(0x85, 0x0D)
    a.abs(0xAD, ST).b(0x0A, 0x0A, 0x0A, 0x0A, 0x18, 0x65, 0x0C, 0x85, 0x0C).br(0x90, "mk_u1").b(0xE6, 0x0D)
    a.label("mk_u1").abs(0xAE, MKX).abs(0xAC, ST)
    a.abs(0xB9, "mk_shi").abs(0x9D, buf).abs(0xB9, "mk_slo").abs(0x9D, buf + 1).b(0xA9, 0x10).abs(0x9D, buf + 2)
    a.b(0xA0, 0x00)
    a.label("mk_ul").b(0xB1, 0x0C).abs(0x9D, buf + 3).b(0xE8, 0xC8, 0xC0, 0x10).br(0xD0, "mk_ul")
    a.b(0xE8, 0xE8, 0xE8)
    a.b(0x68, 0x85, 0x0D, 0x68, 0x85, 0x0C)
    a.abs(0xEE, ST).abs(0x4C, busy)
    # the square on the screen - still its plain look (PlayAreaTiles: not opened)
    a.label("mk_nt").b(0xA5, 0x0C, 0x48, 0xA5, 0x0D, 0x48)
    a.abs(0xB9, "mk_alo").b(0x85, 0x0C).abs(0xB9, "mk_ahi").b(0x85, 0x0D)
    a.b(0xA0, 0x00, 0xB1, 0x0C).b(0xAA)
    a.b(0x68, 0x85, 0x0D, 0x68, 0x85, 0x0C)
    mki()
    a.b(0x8A).abs(0xD9, "mk_b0").br(0xF0, "mk_pn")
    a.b(0xA9, 0x80).abs(0x8D, ST).abs(0x4C, "mk_own")                       # (opened: no marker)
    a.label("mk_pn").b(0xA9, 0x80).abs(0x8D, ST)
    _nt(a, buf, "mk_t")
    a.abs(0x4C, busy)
    # the tables (marker k: column k)
    a.label("mk_idx")
    idx = [0xFF] * 128
    for k, m in enumerate(marks):
        idx[m[0]] = k
    a.b(*idx)
    col = lambda name, vals: (a.label(name), a.b(*vals))
    col("mk_item", [m[4] & 0xFF for m in marks])
    col("mk_min", [m[5] for m in marks])
    col("mk_np", [len(m[8]) for m in marks])
    play = [PLAY + 44 * m[1] + 2 * m[2] for m in marks]
    col("mk_alo", [p & 0xFF for p in play])
    col("mk_ahi", [p >> 8 for p in play])
    nt = [0x2000 + 32 * (8 + 2 * m[2]) + 2 * m[1] for m in marks]
    col("mk_nlo", [p & 0xFF for p in nt])
    col("mk_nhi", [p >> 8 for p in nt])
    col("mk_mlo", [(p + 32) & 0xFF for p in nt])
    col("mk_mhi", [(p + 32) >> 8 for p in nt])
    for k in range(4):
        col(f"mk_b{k}", [m[6][k] for m in marks])
        col(f"mk_t{k}", [m[7][k] for m in marks])
    col("mk_shi", [(0x1000 + 16 * t) >> 8 for t in slots])
    col("mk_slo", [(0x1000 + 16 * t) & 0xFF for t in slots])
    _ptrs(a, marks)
    a.label("mk_on").abs(0xAE, MKX)                                         # (on: X as it came)


def _ptrs(a, marks) -> None:
    """mk_plo / mk_phi: each marker's pictures (one copy of each set: a kind on a square looks the same anywhere)."""
    sets = []
    for m in marks:
        if m[8] not in sets:
            sets.append(m[8])
    a.label("mk_plo")
    a.out += [("lo", f"mk_p{sets.index(m[8])}") for m in marks]
    a.label("mk_phi")
    a.out += [("hi", f"mk_p{sets.index(m[8])}") for m in marks]
    for k, pics in enumerate(sets):
        a.label(f"mk_p{k}")
        for d in pics:
            a.b(*d)


def _nt(a, buf: int, tiles: str) -> None:
    """The square's two rows on the screen (marker Y): tiles+0/2 at mk_n, tiles+1/3 a row down. X past them."""
    a.abs(0xAE, MKX)
    a.abs(0xB9, "mk_nhi").abs(0x9D, buf).abs(0xB9, "mk_nlo").abs(0x9D, buf + 1).b(0xA9, 0x02).abs(0x9D, buf + 2)
    a.abs(0xB9, tiles + "0").abs(0x9D, buf + 3).abs(0xB9, tiles + "2").abs(0x9D, buf + 4)
    a.abs(0xB9, "mk_mhi").abs(0x9D, buf + 5).abs(0xB9, "mk_mlo").abs(0x9D, buf + 6).b(0xA9, 0x02).abs(0x9D, buf + 7)
    a.abs(0xB9, tiles + "1").abs(0x9D, buf + 8).abs(0xB9, tiles + "3").abs(0x9D, buf + 9)
    a.b(0x8A, 0x18, 0x69, 0x0A, 0xAA)


def spoiler() -> str:
    if MODE == "none":
        return ""
    return f"\nMarkers: {MODE}"
