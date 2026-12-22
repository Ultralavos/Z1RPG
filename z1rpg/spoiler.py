"""The spoiler log (owner 2026-12-15: as ZORA's Basic one - zora_export.leveled_log): the seed, what level 9 wants,
the start screen, the item places (a level's by its number and entrance screen, never the room), the caves by
screen, the shops with their prices, and a map of each level (its rooms, the passages between them, two-way or
one-way, the way out, and each transport staircase's two rooms by one letter). Screens by row letter and column
number, with the hex after. Read from the built game itself (z1rpg.rando's Game), so every option's game has one;
made while the build's tables (the item shuffle's, the dungeon shuffle's) are still in place."""
import textwrap
from .dshuffle import label                     # (2Q dungeons: the levels' shown numbers)

WIDTH = 80
RULE = "=" * WIDTH
SCREEN_ROWS = "ABCDEFGH"
MAP_SIZE = 8
STAIR_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
TWO_WAY_ACROSS, TWO_WAY_DOWN = "-", "|"
ONE_WAY = {"east": ">", "west": "<", "south": "v", "north": "^"}
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east"}
MAP_LEGEND = ("[ ] a room; - and | a passage open both ways; > < v ^ a passage open one way, the way the "
              "arrow points; a v below a room with no room under it is a way in and out; rooms with the same capital letter are the "
              "two ends of one staircase; [a] a room whose stairs go down to an item cellar, and (a) that "
              "cellar's own square on the grid.")
ITEM = {0x00: "Bombs", 0x01: "Sword", 0x02: "Sword", 0x03: "Sword", 0x04: "Bait", 0x05: "Recorder",
        0x06: "Blue Candle", 0x07: "Red Candle", 0x08: "Wooden Arrow", 0x09: "Silver Arrow", 0x0A: "Bow",
        0x0B: "Magical Key", 0x0C: "Raft", 0x0D: "Ladder", 0x0F: "5 Rupees", 0x10: "Ice Rod", 0x11: "Book",
        0x12: "Blue Ring", 0x13: "Red Ring", 0x14: "Power Bracelet", 0x15: "Letter", 0x16: "Compass",
        0x17: "Map", 0x18: "Rupee", 0x19: "Key", 0x1A: "Heart Container", 0x1B: "Triforce", 0x1C: "Magic Shield",
        0x1D: "Boomerang", 0x1E: "Magical Boomerang", 0x1F: "Blue Potion", 0x20: "Red Potion", 0x21: "Clock",
        0x22: "Heart", 0x23: "Fairy", 0x24: "Fire Rod", 0x2A: "Mini Potion", 0x2B: "Red Bomb Upgrade", 0x40: "Horseshoe"}
QUEST = {2: "Broom", 3: "Necklace", 4: "Pineapple", 5: "Hibiscus", 6: "Magnifying Lens"}
LINES = {"Sword": "Sword", "Blue Ring": "Ring", "Red Ring": "Ring", "Boomerang": "Boomerang",
         "Magical Boomerang": "Boomerang", "Blue Candle": "Candle", "Red Candle": "Candle",
         "Wooden Arrow": "Arrow", "Silver Arrow": "Arrow"}     # (progressive in the game: 0.113, 0.114)
CAVES = {0x10: "Wood Sword Cave", 0x11: "Take Any", 0x12: "White Sword Cave", 0x13: "Magical Sword Cave",
         0x14: "Any Road", 0x15: "Lost Hills Hint", 0x16: "Money Making Game", 0x17: "Door Repair",
         0x18: "Letter Cave", 0x19: "Dead Woods Hint", 0x1A: "Potion Shop", 0x1B: "Hint Shop 1",
         0x1C: "Hint Shop 2", 0x1D: "Shop A", 0x1E: "Shop B", 0x1F: "Shop C", 0x20: "Shop D",
         0x21: "Medium Secret", 0x22: "Large Secret", 0x23: "Small Secret"}
SHOPS = (0x1A, 0x1D, 0x1E, 0x1F, 0x20)


def heading(title):
    return ["", RULE, title, RULE]


def wrapped(text, indent="", first=None):
    return textwrap.wrap(text, WIDTH, initial_indent=indent if first is None else first,
                         subsequent_indent=indent, break_long_words=True) or [first or indent]


def screen_name(n):
    row, column = divmod(n, 16)
    return f"{SCREEN_ROWS[row]}{column + 1} (${n:02X})"


def item_name(it):
    if isinstance(it, tuple):
        if it[0] in ("map", "compass"):
            return f"Level {label(it[1])} {it[0].title()}"
        return QUEST.get(it[1], "Quest Item")
    if 0x2C <= it <= 0x34:                      # (z1rpg.mapcomp's numbered maps and compasses)
        return f"Level {label(it - 0x2B)} Map"
    if 0x35 <= it <= 0x3D:
        return f"Level {label(it - 0x34)} Compass"
    n = ITEM.get(it, f"Item ${it:02X}")
    return f"{LINES[n]} Upgrade ({n})" if n in LINES and n != "Sword" else ("Sword Upgrade" if n == "Sword" else n)


def _start(out):
    from . import start
    return start.screen(out)


def text(src, out, seed, version, options=None, start=None):
    """The log, every line at most WIDTH columns, ending in a newline."""
    from . import rando, trade
    from .rando import MAJOR, HEART, R, WARES
    g = rando.Game(src, out)
    lines = [f"Z1RPG {version} spoiler log: Basic", RULE, f"Seed: {seed}",
             "Level 9: needs 8 triforce pieces", f"Start screen: {screen_name(_start(out))}"]
    if options:
        lines += wrapped("Options: " + ", ".join(f"{k} {v}" for k, v in options.items()))
    if start:
        lines += wrapped("Start: " + ", ".join(f"{k} {v}" for k, v in start.items()))
    from . import mode
    if mode.RPG:                                # (0.231: RPG off has none - the game's own items, each itself)
        lines += wrapped("Progressive Items is on: a sword, ring or boomerang is listed as the ROM holds it, with its "
                         "line; the game gives the next level of that line that you lack.")
    else:
        lines += wrapped("Progressive Items is off (RPG off): every item is itself.")
    door = {}
    for s in g.entrances:
        if 1 <= g.dests[s] <= 9:
            door.setdefault(g.dests[s], []).append(s)
    major = lambda it: isinstance(it, tuple) and it[0] not in ("map", "compass") or it in MAJOR or it == HEART
    # ---- item places
    lines += heading("Item places")
    for lv in sorted(range(1, 10), key=label):        # (by the number the player sees)
        where = (("entrance " if len(door[lv]) == 1 else "entrances ") + ", ".join(screen_name(s) for s in door[lv])
                 if lv in door else "no entrance")
        for sp in sorted((sp for sp in g.items if sp[0] in ("room", "cellar") and sp[1] == lv),
                         key=lambda sp: (sp[2] >> 4, sp[2] & 15, sp[0])):
            if major(g.items[sp]):
                lines += wrapped(f"Level {label(lv)} ({where}): {item_name(g.items[sp])}", " " * 6, "    ")
    for sp, what in ((("armos",), f"Armos statue ({screen_name(g.armos_screen)})"), (("coast",), "Coast")):
        lines.append(f"    {what}: {item_name(g.items[sp])}")
    for d in rando.CAVES:
        lines.append(f"    {CAVES[d]}: {item_name(g.items[('cave', d)])}")
    for k, tr in enumerate(trade.TRADES):
        it = g.items[("trade", k)]
        lines += wrapped(f"{QUEST.get(tr[2], 'Quest Item')} trade: {item_name(it)}", " " * 6, "    ")   # (by the item it wants)
    for d, slot in trade.POOL_SLOTS:
        it = g.items[("shop", d, slot)]
        if major(it):
            lines.append(f"    {CAVES[d]}: {item_name(it)}")
    # ---- caves by screen
    lines += heading("Caves: each entrance by screen")
    for s in sorted(g.entrances):
        d = g.dests[s]
        lines.append(f"    {screen_name(s)}: {f'Level {label(d)}' if 1 <= d <= 9 else CAVES.get(d, f'Cave ${d:02X}')}")
    # ---- shops
    lines += heading("Shops")
    quest_at = {}
    for s, n in trade.SCREEN_QUEST:
        quest_at.setdefault(g.dests.get(s), n)
    for d in SHOPS:
        wares = []
        for slot in range(3):
            code = out[R.off(6, WARES + 3 * (d - 0x10) + slot)] & 0x3F
            if code == 0x3F:
                continue
            price = out[R.off(6, WARES + 0x3C + 3 * (d - 0x10) + slot)]
            name = QUEST.get(quest_at.get(d), "Quest Item") if code == trade.QREWARD else item_name(code)
            wares.append(f"{name} ({price} rupees)")
        lines += wrapped("; ".join(wares) or "(nothing)", " " * 6, f"    {CAVES[d]}: ")
    # ---- level maps
    lines += heading("Level maps")
    lines += wrapped(MAP_LEGEND)
    for lv in sorted(g.world.levels, key=lambda lv: label(lv.level_num)):
        lines += [""] + level_map(lv)
    assert all(len(line) <= WIDTH for line in lines)
    return "\n".join(lines) + "\n"


def level_map(level):
    from zora.model.enums import RoomType as T, Side, WallType as WT
    cells = sorted(level.room_nums)
    # (owner 2026-12-15) item cellars: the stair room and the cellar's own square on the grid, one small letter
    cellars = [(st.return_dest, st.room_num) for st in level.staircase_rooms
               if st.room_type == T.ITEM_STAIRCASE and st.return_dest in level.room_nums]
    item_letters = {room: "abcdefghij"[k] for k, (room, _slot) in enumerate(cellars)}
    spots = cells + [slot for _room, slot in cellars]
    lo = min(c & 15 for c in spots)
    size = max(MAP_SIZE, max(c & 15 for c in spots) - lo + 1)
    rooms = {c: level.block.room(c) for c in cells}
    grid = {((c & 15) - lo + 1, (c >> 4) + 1): c for c in cells}
    cellar_at = {((slot & 15) - lo + 1, (slot >> 4) + 1): item_letters[room] for room, slot in cellars}
    sides = {"north": Side.NORTH, "east": Side.EAST, "south": Side.SOUTH, "west": Side.WEST}
    letters = {}
    k = 0
    for st in level.staircase_rooms:
        if st.room_type == T.TRANSPORT_STAIRCASE:
            for c in (st.left_exit, st.right_exit):
                if c in rooms:
                    letters[c] = STAIR_LETTERS[k]
            k += 1

    def open_(c, side):
        return rooms[c].walls[sides[side]] != WT.SOLID_WALL

    def mark(a, b, side, both):
        if a is None or b is None:
            return " "
        out, back = open_(a, side), open_(b, OPPOSITE[side])
        if out and back:
            return both
        if out:
            return ONE_WAY[side]
        return ONE_WAY[OPPOSITE[side]] if back else " "
    ents = {level.entrance_room, *getattr(level, "extra_entrances", ())}
    lines = [f"Level {label(level.level_num)}",
             "     " + "".join(f" {c}  " for c in range(1, size + 1)).rstrip()]
    for row in range(1, MAP_SIZE + 1):
        cells_ = [" "]
        for col in range(1, size + 1):
            c = grid.get((col, row))
            if c is None:
                cells_.append(f"({cellar_at[(col, row)]})" if (col, row) in cellar_at else "   ")
            else:
                cells_.append(f"[{letters[c]}]" if c in letters else
                              (f"[{item_letters[c]}]" if c in item_letters else "[ ]"))
            if col < size:
                cells_.append(mark(c, grid.get((col + 1, row)), "east", TWO_WAY_ACROSS))
        lines.append((f"{row:>3} " + "".join(cells_)).rstrip())
        below = [" "]
        for col in range(1, size + 1):
            c = grid.get((col, row))
            if c is not None and c in ents:
                link = "v"
            elif row < MAP_SIZE:
                link = mark(c, grid.get((col, row + 1)), "south", TWO_WAY_DOWN)
            else:
                link = " "
            below.append(f" {link}  ")
        lines.append(("    " + "".join(below)).rstrip())
    while not lines[-1]:
        lines.pop()
    return lines
