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


RULE2 = "-" * 30
Z1R_CAVES = {0x10: "WOODEN SWORD CAVE", 0x11: "TAKE ANY ONE", 0x12: "WHITE SWORD CAVE", 0x13: "MAGICAL SWORD CAVE",
             0x14: "TAKE ANY ROAD...", 0x15: "LOST HILLS HINT", 0x16: "MONEY MAKING GAME", 0x17: "DOOR REPAIR",
             0x18: "LETTER CAVE", 0x19: "DEAD WOODS HINT", 0x1A: "POTION SHOP", 0x1B: "WATERFALL PAY ME",
             0x1C: "LOST WOODS PAY ME", 0x1D: "SHOP 1", 0x1E: "SHOP 2", 0x1F: "SHOP 3", 0x20: "SHOP 4",
             0x21: "30 SECRET", 0x22: "100 SECRET", 0x23: "10 SECRET"}
SPOT = {0x10: "Wooden Sword Cave", 0x12: "White Sword Cave", 0x13: "Magical Sword Cave", 0x18: "Letter Cave",
        0x1D: "Shop 1", 0x1E: "Shop 2", 0x1F: "Shop 3", 0x20: "Shop 4"}
SWORD_NAMES = {0x01: "Wooden Sword", 0x02: "White Sword", 0x03: "Magical Sword"}


def heading(title):
    return ["", RULE, title, RULE]


def section(title):
    return [RULE2, title]


def wrapped(text, indent="", first=None):
    return textwrap.wrap(text, WIDTH, initial_indent=indent if first is None else first,
                         subsequent_indent=indent, break_long_words=True) or [first or indent]


def screen_name(n):
    row, column = divmod(n, 16)
    return f"{SCREEN_ROWS[row]}{column + 1} (${n:02X})"


def short(n):
    row, column = divmod(n, 16)
    return f"{SCREEN_ROWS[row]}{column + 1}"


def at(*screens):
    """(Z1R's) "located at 48 E9": the screen's hex and its row letter and column."""
    return "located at " + ", ".join(f"{s:02x} {short(s)}" for s in screens)


def item_name(it):
    from . import mode
    if isinstance(it, tuple):
        if it[0] in ("map", "compass"):
            return f"Level {label(it[1])} {it[0].title()}"
        return QUEST.get(it[1], "Quest Item")
    if 0x2C <= it <= 0x34:                      # (z1rpg.mapcomp's numbered maps and compasses)
        return f"Level {label(it - 0x2B)} Map"
    if 0x35 <= it <= 0x3D:
        return f"Level {label(it - 0x34)} Compass"
    if not mode.RPG and it in SWORD_NAMES:      # (RPG off: each item itself)
        return SWORD_NAMES[it]
    n = ITEM.get(it, f"Item ${it:02X}")
    return f"Progressive {LINES[n]}" if n in LINES and mode.RPG else n


def _start(out):
    from . import start
    return start.screen(out)


def text(src, out, seed, version, options=None, start=None, flags=None, pieces=None, enchantress=None,
         gains=None, quest=1):
    """The log (owner 2026-12-29: as the classic Zelda 1 Randomizer's - the seed, level 9's triforce pieces, the
    start screen, the items, the caves by screen, the shops, the level maps; RPG on also the trade caves, the
    triforce caves and the enchantress's item up top, and the stats table after the maps), ending in a newline."""
    from . import rando, trade, mode
    from .rando import MAJOR, HEART, R, WARES
    g = rando.Game(src, out)
    rpg = mode.RPG
    lines = [f"Z1RPG {version} spoiler log. It contains SPOILERS.", "", f"SEED {seed}"]
    if flags:
        lines.append(f"FLAGS {flags} (RPG {'on' if rpg else 'off'})")
    lines += [RULE2, "LEVEL 9 ENTRY:", "Triforce pieces needed:  8", f"Start Screen:  {short(_start(out))}"]
    door = {}
    for s in g.entrances:
        if 1 <= g.dests[s] <= 9:
            door.setdefault(g.dests[s], []).append(s)
    sq = dict(trade.SCREEN_QUEST)

    def named(it, screens):                     # (a quest item as a ware, code QREWARD: named by its screen)
        if it == trade.QREWARD:
            q = [sq[s] for s in screens if s in sq]
            return QUEST.get(q[0], "Quest Item") if q else "Quest Item"
        return item_name(it)
    trade_at = {trade.where(tr[0]): (k, tr) for k, tr in enumerate(trade.TRADES)} if rpg else {}
    cave_screens = lambda d: [s for s in g.entrances if g.dests[s] == d and s not in trade_at]
    if rpg:
        if pieces:
            lines += ["TRIFORCE CAVES:"]
            for d, n in zip((0x12, 0x13), pieces):
                where = cave_screens(d)
                lines.append(f"{SPOT[d]}" + (f" ({at(*where)})" if where else "") + f" needs {n} triforce pieces")
        if enchantress:
            s, what, price = enchantress
            lines.append(f"ENCHANTRESS ({at(s)}) enchants: {what.title()} for {price} rupees")
        if trade_at:
            lines.append("TRADE CAVES:")
            for s, (k, tr) in sorted(trade_at.items()):
                lines.append(f"{QUEST.get(tr[2], 'Quest Item')} Trade ({at(s)}) gives "
                             f"{named(g.items[('trade', k)], [s])}")
    major = lambda it: isinstance(it, tuple) and it[0] not in ("map", "compass") or it in MAJOR or it == HEART \
        or it == trade.QREWARD
    # ---- items
    lines.append("ITEMS")
    for lv in sorted(range(1, 10), key=label):        # (by the number the player sees)
        where = f" ({at(*door[lv])})" if lv in door else ""
        for sp in sorted((sp for sp in g.items if sp[0] in ("room", "cellar") and sp[1] == lv),
                         key=lambda sp: (sp[2] >> 4, sp[2] & 15, sp[0])):
            if major(g.items[sp]):
                lines.append(f"Level {quest}-{label(lv)}{where} contains {item_name(g.items[sp])}")
    lines.append(f"Armos Item ({at(g.armos_screen)}) contains {named(g.items[('armos',)], [g.armos_screen])}")
    lines.append(f"Coast Ladder Spot ({at(rando.COAST_SCREEN)}) contains "
                 f"{named(g.items[('coast',)], [rando.COAST_SCREEN])}")
    for d in rando.CAVES:
        where = cave_screens(d)
        lines.append(f"{SPOT[d]}" + (f" ({at(*where)})" if where else "") + f" contains "
                     f"{named(g.items[('cave', d)], where)}")
    for d, slot in trade.POOL_SLOTS:
        it = g.items[("shop", d, slot)]
        if major(it):
            lines.append(f"{SPOT[d]} contains {named(it, cave_screens(d))}")
    # ---- caves by screen
    lines += section("CAVES")
    from . import upgrade
    for s in sorted(g.entrances):
        d = g.dests[s]
        if s in trade_at:
            what = f"{QUEST.get(trade_at[s][1][2], 'QUEST ITEM').upper()} TRADE"
        elif rpg and d == upgrade.DEST:
            what = "ENCHANTRESS"
        else:
            what = f"LEVEL {label(d)}" if 1 <= d <= 9 else Z1R_CAVES.get(d, f"CAVE ${d:02X}")
        lines.append(f"Location {short(s)} contains: {what}")
    # ---- shops
    lines += section("SHOP INFO")
    from . import economy
    price = lambda d, s: out[economy._price_at(d, s)]
    for d in SHOPS[1:] + SHOPS[:1]:
        lines.append(Z1R_CAVES[d])
        for slot in range(3):
            code = out[R.off(6, WARES + 3 * (d - 0x10) + slot)] & 0x3F
            if code == 0x3F:
                continue
            p = out[R.off(6, WARES + 0x3C + 3 * (d - 0x10) + slot)]
            if d == 0x1A:
                name = {0x1F: "BLUE", 0x20: "RED"}.get(code, item_name(code))
            else:
                name = named(code, cave_screens(d))
            lines.append(f"{name}:  {p}")
    for d in (0x21, 0x22, 0x23):
        lines.append(f"OLD {Z1R_CAVES[d]}:  {price(d, 1)}")
    rd = lambda at: out[R.off(1, at)]           # (read from the built game: RPG off keeps the game's own)
    lines += [f"DOOR REPAIR:  {rd(economy.DOOR_AT)}",
              f"BOMB UPGRADE:  {rd(economy.BOMB_COST_AT)} (+{rd(economy.BOMB_COUNT_AT)} bombs)"]
    # ---- level maps
    for lv in sorted(g.world.levels, key=lambda lv: label(lv.level_num)):
        lines += level_map(lv, quest)
    lines += wrapped("(* a room; - and | open both ways; > < ^ v open one way, the way it points; a v under a room "
                     "with no room below is the way in; the same capital letter: a staircase's two rooms, or a "
                     "room and the item cellar its stairs go down to)")
    # ---- stats (RPG on)
    if rpg and start and gains:
        lines += section("STATS")
        cols = ("HP", "STR", "MP", "INT", "DEF", "LUCK")
        lines.append("LEVEL " + "".join(f"{c:>6}" for c in cols))
        lines.append("Start " + "".join(f"{start[c]:>6}" for c in cols))
        for n, (hp, st, mp, it_, df) in enumerate(gains["stats"], 2):
            lines.append(f"{n:>5} " + "".join(f"{'+' + str(v):>6}" for v in
                                               (hp, st, mp, it_, df, int(gains["luck"][n - 2]))))
        lines += wrapped("(each level up adds that row; luck is hidden)")
    if options:
        lines += section("OPTIONS")
        lines += wrapped(", ".join(f"{k} {v}" for k, v in options.items()))
    lines = [w for line in lines for w in (wrapped(line, "    ") if len(line) > WIDTH else [line])]
    return "\n".join(lines) + "\n"


def level_map(level, quest=1):
    """(owner 2026-12-29) The classic randomizer's map: the level's 16 x 8 grid, a * for each room, - and | between
    rooms open both ways; here also > < ^ v for one open one way, a v under the way in, and capital letters pairing a
    staircase's rooms (or a room and its item cellar's own square)."""
    from zora.model.enums import RoomType as T, Side, WallType as WT
    cells = set(level.room_nums)
    rooms = {c: level.block.room(c) for c in cells}
    sides = {"north": Side.NORTH, "east": Side.EAST, "south": Side.SOUTH, "west": Side.WEST}
    letters, k = {}, 0
    for st in level.staircase_rooms:
        if st.room_type == T.TRANSPORT_STAIRCASE:
            ends = [c for c in (st.left_exit, st.right_exit) if c in rooms]
        elif st.room_type == T.ITEM_STAIRCASE and st.return_dest in cells:
            ends = [st.return_dest, st.room_num]
        else:
            continue
        for c in ends:
            letters[c] = STAIR_LETTERS[k % 26]
        k += 1

    def open_(c, side):
        return rooms[c].walls[sides[side]] != WT.SOLID_WALL

    def mark(a, b, side, both):
        if a not in rooms or b not in rooms:
            return " "
        out, back = open_(a, side), open_(b, OPPOSITE[side])
        if out and back:
            return both
        if out:
            return ONE_WAY[side]
        return ONE_WAY[OPPOSITE[side]] if back else " "
    ents = {level.entrance_room, *getattr(level, "extra_entrances", ())}
    lines = [f"LEVEL {label(level.level_num)} MAP"]
    for row in range(8):
        top, below = [" "], [" "]
        for col in range(16):
            c = row * 16 + col
            top.append(letters.get(c, "*" if c in rooms else " "))
            top.append(mark(c, c + 1, "east", TWO_WAY_ACROSS) if col < 15 else " ")
            if c in ents:
                below.append("v")
            else:
                below.append(mark(c, c + 16, "south", TWO_WAY_DOWN) if row < 7 else " ")
            below.append(" ")
        lines += ["".join(top), "".join(below)]
    return lines + [""]
