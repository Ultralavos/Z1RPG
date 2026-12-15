"""The ROM Z1RPG takes (The Legend of Zelda, USA: PRG0 or PRG1, with its iNES header), file offsets, the 256 KB
expansion and IPS patches. Every spot the build changes is checked first (`expect`): a wrong or already-changed ROM
stops the build instead of making a broken game. (Adapted from the Gambitomizer's gambit.rom.)"""
import hashlib

HEADER = 0x10
BANK_SIZE = 0x4000
DATA_SHA1 = {"a12d74c73a0481599a5d832361d168f4737bbcf6": "PRG0",     # (the ROM data, the header left out)
             "be2f5dc8c5ba8ec1a344a71f9fb204750af24fe7": "PRG1"}

BANKS = 16                              # the built game: 256 KB of PRG (MMC1, as SNROM's largest)
NEW_BANKS = range(8, 15)                # banks 8-14: new code and data, empty but for the reset stub
STUB = 0xBF50                           # every switchable bank's reset stub and bank switch ($BF50-$BFFF)


# (owner 2026-12-14, as the Gambitomizer's player options: gambit.rom) Custom graphics: a ROM whose only changes are in
# the sprite pattern blocks, the background pattern blocks and Link's colors (the tunic colors' two copies, his colors
# 2 and 3 in the palettes), or the look-only data below, is taken too (file offsets, header included).
SPRITE_BLOCKS = tuple((16 + o, n) for o, n in ((32895, 1792), (53595, 1824), (55419, 544), (55963, 544), (56507, 256),
                                               (56763, 544), (57307, 1024), (58331, 1024), (59355, 1024)))
BG_BLOCKS = ((16 + 0x877F, 0x700), (16 + 0xC11B, 0x820), (16 + 0xC93B, 0x820), (16 + 0x4DB4, 0x900),
             (16 + 0x56B4, 0x810))
TUNIC_COPIES = (41623, 27557)           # the three tunic colors (no ring, blue ring, red ring), twice
LINK_COLOR_BYTES = tuple((o, 3) for o in TUNIC_COPIES) + tuple(
    (o - 1, 3) for o in (103205, 103457, 103709, 103961, 104213, 104465, 104717, 104969, 105221, 105473, 38260,
                     105725, 105729, 105733))
LOOK_BYTES = ((16 + 36479, 224), (16 + 0x15FEE, 240), (16 + 0xA959, 38))   # misc patterns, door faces, thank-you
MASKED_SHA1 = {"02fd3de86a0d37981ef535b05d01a27dd50ed575": "PRG0",    # (the ROM data with those bytes zeroed,
               "f008141f40563355bd33963222d93b35560e0cab": "PRG1"}    # header left out; web/app.js MASKED)
# the tiles blank in the clean ROMs (the build draws its pictures there; a custom ROM's are blanked first)
BLANK_TILES = {v: ((32911, ((28, 2), (63, 1))), (53611, ((46, 1), (48, 1))), (55435, ((0, 2),)), (57323, ((8, 1),)),
                   (59371, ((42, 1), (44, 1))), (34703, ((36, 1),) + common))
               for v, common in (("PRG0", ((48, 49),)), ("PRG1", ((49, 48),)))}
GAME_HEADER = bytes.fromhex("4e45531a080012000000000000000000")    # (iNES: 8 PRG banks, MMC1, battery)


def _masked(rom: bytes) -> bytes:
    m = bytearray(rom)
    for o, n in SPRITE_BLOCKS + BG_BLOCKS + LINK_COLOR_BYTES + LOOK_BYTES:
        m[o:o + n] = bytes(n)
    return bytes(m[HEADER:])


def version(rom: bytes) -> str:
    """'PRG0' or 'PRG1' for a clean ROM (or one with custom graphics / Link's colors only); raises otherwise."""
    v = None
    if len(rom) == HEADER + 8 * BANK_SIZE:
        v = DATA_SHA1.get(hashlib.sha1(bytes(rom[HEADER:])).hexdigest()) or \
            MASKED_SHA1.get(hashlib.sha1(_masked(rom)).hexdigest())
    if v is None:
        raise ValueError("not a clean Legend of Zelda (USA) PRG0 or PRG1 ROM with its iNES header (custom graphics "
                         "and Link's colors are fine)")
    return v


def custom(rom: bytes) -> bool:
    return DATA_SHA1.get(hashlib.sha1(bytes(rom[HEADER:])).hexdigest()) is None


def prepare(rom: bytes) -> bytes:
    """The ROM the build starts from: the game's own header; a custom ROM's tiles blank in the clean ROM blank again."""
    version(rom)
    out = bytearray(GAME_HEADER + bytes(rom[HEADER:]))
    if custom(rom):
        for o, runs in BLANK_TILES[version(rom)]:
            for t, c in runs:
                out[o + t * 16:o + (t + c) * 16] = bytes(c * 16)
    return bytes(out)


def off(bank: int, cpu: int) -> int:
    """The file offset of a CPU address in a bank (bank 7: the fixed bank at $C000)."""
    base = 0xC000 if bank == 7 else 0x8000
    assert base <= cpu < base + BANK_SIZE, (bank, hex(cpu))
    return HEADER + bank * BANK_SIZE + cpu - base


def expect(rom: bytes, at: int, want: bytes, what: str) -> None:
    got = bytes(rom[at:at + len(want)])
    if got != bytes(want):
        raise ValueError(f"{what}: expected {bytes(want).hex()} at {at:#x}, found {got.hex()}")


def patch(rom: bytearray, bank: int, cpu: int, old: bytes, new: bytes, what: str) -> None:
    """The game's bytes at bank:cpu checked, then replaced (new no longer than old: the rest NOPs, $EA)."""
    assert len(new) <= len(old), what
    at = off(bank, cpu)
    expect(rom, at, old, what)
    rom[at:at + len(old)] = bytes(new) + b"\xEA" * (len(old) - len(new))


def find(rom: bytes, bank: int, pattern: bytes, what: str) -> int:
    """The CPU address of the one place in the bank holding pattern (PRG0 and PRG1 differ in places)."""
    base = 0xC000 if bank == 7 else 0x8000
    lo = off(bank, base)
    hits, i = [], bytes(rom).find(pattern, lo, lo + BANK_SIZE)
    while i >= 0:
        hits.append(i)
        i = bytes(rom).find(pattern, i + 1, lo + BANK_SIZE)
    if len(hits) != 1:
        raise ValueError(f"{what}: {len(hits)} places hold {pattern.hex()} in bank {bank}")
    return hits[0] - lo + base


def put(rom: bytearray, bank: int, cpu: int, data: bytes) -> None:
    at = off(bank, cpu)
    rom[at:at + len(data)] = bytes(data)


def expand(rom: bytes) -> bytearray:
    """The 128 KB ROM grown to 256 KB: banks 0-7 where they were (every offset stays: off(7, x) is the fixed bank's),
    banks 8-14 new (all $FF but the reset stub), bank 15 the fixed bank again (finish() copies the built bank 7
    there: MMC1 maps the last bank at $C000). The header says 16 banks."""
    assert len(rom) == HEADER + 8 * BANK_SIZE, len(rom)
    out = bytearray(rom) + bytearray(b"\xFF" * (8 * BANK_SIZE))
    out[4] = BANKS
    stub = rom[off(0, STUB):off(0, 0xBFFF) + 1]
    for b in NEW_BANKS:
        out[off(b, STUB):off(b, STUB) + len(stub)] = stub
    return out


def finish(out: bytearray) -> bytearray:
    """Bank 15 (the fixed bank the game runs) := the built bank 7."""
    assert len(out) == HEADER + BANKS * BANK_SIZE
    out[HEADER + 15 * BANK_SIZE:HEADER + 16 * BANK_SIZE] = out[HEADER + 7 * BANK_SIZE:HEADER + 8 * BANK_SIZE]
    return out


def make_ips(src: bytes, dst: bytes) -> bytes:
    """The patch from src to dst (dst may be longer: its rest written past src's end, runs as RLE records)."""
    n0, n = len(src), len(dst)
    assert n0 <= n
    out = bytearray(b"PATCH")
    i = 0
    while i < n0:
        if src[i] == dst[i]:
            i += 1
            continue
        if i == 0x454F46:               # ("EOF" as an offset ends a patch: start one byte earlier)
            i -= 1
        j = i
        while j < n0 and j - i < 0xFFFF and (src[j] != dst[j] or (j + 1 < n0 and src[j + 1] != dst[j + 1])):
            j += 1
        out += i.to_bytes(3, "big") + (j - i).to_bytes(2, "big") + dst[i:j]
        i = j
    i = n0
    while i < n:
        j = i
        while j < n and dst[j] == dst[i] and j - i < 0xFFFF:
            j += 1
        if j - i >= 16:
            out += i.to_bytes(3, "big") + b"\0\0" + (j - i).to_bytes(2, "big") + dst[i:i + 1]
        else:
            j = i
            while j < n and j - i < 0xFFFF and not (j + 16 <= n and len(set(dst[j:j + 16])) == 1):
                j += 1
            j = max(j, i + 1)
            out += i.to_bytes(3, "big") + (j - i).to_bytes(2, "big") + dst[i:j]
        i = j
    return bytes(out + b"EOF")


def apply_ips(src: bytes, ips: bytes) -> bytes:
    assert ips[:5] == b"PATCH"
    out = bytearray(src)
    p = 5
    while ips[p:p + 3] != b"EOF":
        at = int.from_bytes(ips[p:p + 3], "big")
        n = int.from_bytes(ips[p + 3:p + 5], "big")
        p += 5
        if n == 0:
            n = int.from_bytes(ips[p:p + 2], "big")
            out[at:at + n] = bytes([ips[p + 2]]) * n
            p += 3
        else:
            if at + n > len(out):
                out.extend(b"\0" * (at + n - len(out)))
            out[at:at + n] = ips[p:p + n]
            p += n
    return bytes(out)
