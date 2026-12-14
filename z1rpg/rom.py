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


def version(rom: bytes) -> str:
    """'PRG0' or 'PRG1' for a clean ROM; raises otherwise."""
    v = None
    if len(rom) == HEADER + 8 * BANK_SIZE:
        v = DATA_SHA1.get(hashlib.sha1(bytes(rom[HEADER:])).hexdigest())
    if v is None:
        raise ValueError("not a clean Legend of Zelda (USA) PRG0 or PRG1 ROM with its iNES header")
    return v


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
