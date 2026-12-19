using System.Collections.Generic;
using System.Drawing;

namespace Z1RPGTracker
{
    /// <summary>An item on the tracker: its key, name, and the pictures of its levels (index 1.. : had at that level).</summary>
    class ItemDef
    {
        public string Key, Name;
        public string[] Pics;           // Pics[0]: the picture shown greyed while not had
        public string[] Names;          // a name per level (null: Name)
        public ItemDef(string key, string name, params string[] pics) { Key = key; Name = name; Pics = pics; }
        public int Max { get { return Pics.Length - 1; } }
        public string Pic(int level) { return level <= 0 ? Pics[0] : Pics[System.Math.Min(level, Max)]; }
        public string LevelName(int level) { return Names != null && level > 0 && level <= Names.Length ? Names[level - 1] : Name; }
    }

    /// <summary>A thing that can stand on an overworld screen.</summary>
    class Spot
    {
        public string Key, Name, Short, Pic;
        public Color Color;
        public Spot(string key, string name, string shrt, Color color, string pic = null) { Key = key; Name = name; Short = shrt; Color = color; Pic = pic; }
    }

    static class Data
    {
        // the inventory, in its grid's order (progressive items: one box, its levels)
        public static readonly ItemDef[] Items =
        {
            new ItemDef("sword", "Weapon", "sword1", "sword0", "sword1", "sword2", "sword3", "sword4")
                { Names = new[] { "Blue Stick", "Wood Sword", "White Sword", "Magical Sword", "Blood Sword" } },
            new ItemDef("bomb", "Bombs", "bomb", "bomb", "redbomb") { Names = new[] { "Bombs", "Red Bombs (upgrade)" } },
            new ItemDef("boom", "Boomerang", "boom1", "boom1", "boom2") { Names = new[] { "Boomerang", "Magical Boomerang" } },
            new ItemDef("bow", "Bow", "bow", "bow"),
            new ItemDef("arrow", "Arrows", "arrow1", "arrow1", "arrow2") { Names = new[] { "Wooden Arrow", "Silver Arrow" } },
            new ItemDef("candle", "Candle", "candle1", "candle1", "candle2") { Names = new[] { "Blue Candle", "Red Candle" } },
            new ItemDef("recorder", "Recorder", "recorder", "recorder"),
            new ItemDef("raft", "Raft", "raft", "raft"),
            new ItemDef("ladder", "Ladder", "ladder", "ladder"),
            new ItemDef("bracelet", "Power Bracelet", "bracelet", "bracelet"),
            new ItemDef("magickey", "Magical Key", "magickey", "magickey"),

            new ItemDef("ring", "Ring", "ring1", "ring1", "ring2") { Names = new[] { "Blue Ring", "Red Ring" } },
            new ItemDef("book", "Book", "book1", "book1"),
            new ItemDef("icerod", "Ice Rod", "icerod", "icerod"),
            new ItemDef("firerod", "Fire Rod", "firerod", "firerod"),
            new ItemDef("shield", "Magic Shield", "shield", "shield"),
            new ItemDef("letter", "Letter", "letter", "letter"),
            new ItemDef("bait", "Bait", "bait", "bait"),
            new ItemDef("potion", "Potion", "potion1", "potion1", "potion2") { Names = new[] { "Blue Potion", "Red Potion" } },
            new ItemDef("heart", "Heart Containers", "heart", "heart"),

            new ItemDef("broom", "Broom", "broom", "broom"),
            new ItemDef("necklace", "Necklace", "necklace", "necklace"),
            new ItemDef("pineapple", "Pineapple", "pineapple", "pineapple"),
            new ItemDef("hibiscus", "Hibiscus", "hibiscus", "hibiscus"),
            new ItemDef("lens", "Magnifying Lens", "lens", "lens"),
        };

        public static ItemDef Item(string key)
        {
            foreach (var d in Items) if (d.Key == key) return d;
            return null;
        }

        /// <summary>What a found box (a level's, a trade's) can hold: (key, picture, name).</summary>
        public static readonly string[,] Finds =
        {
            { "sword", "sword2", "Sword (next)" }, { "boom", "boom1", "Boomerang" }, { "boom2", "boom2", "Magical Boomerang" },
            { "bow", "bow", "Bow" }, { "arrow", "arrow1", "Arrow" }, { "arrow2", "arrow2", "Silver Arrow" },
            { "candle", "candle1", "Candle" }, { "candle2", "candle2", "Red Candle" }, { "recorder", "recorder", "Recorder" },
            { "raft", "raft", "Raft" }, { "ladder", "ladder", "Ladder" }, { "bracelet", "bracelet", "Power Bracelet" },
            { "magickey", "magickey", "Magical Key" }, { "ring", "ring1", "Ring" }, { "ring2", "ring2", "Red Ring" },
            { "book", "book1", "Book" }, { "icerod", "icerod", "Ice Rod" }, { "firerod", "firerod", "Fire Rod" },
            { "shield", "shield", "Magic Shield" }, { "redbomb", "redbomb", "Red Bomb Upgrade" }, { "letter", "letter", "Letter" },
            { "bait", "bait", "Bait" }, { "potion", "potion2", "Potion" }, { "heart", "heart", "Heart Container" },
            { "broom", "broom", "Broom" }, { "necklace", "necklace", "Necklace" }, { "pineapple", "pineapple", "Pineapple" },
            { "hibiscus", "hibiscus", "Hibiscus" }, { "lens", "lens", "Magnifying Lens" },
            { "map", "map", "A Map" }, { "compass", "compass", "A Compass" }, { "key", "key", "Key" }, { "rupee", "rupee", "Rupees" },
            { "horseshoe", "horseshoe", "Horseshoe" },
        };

        // (owner 2026-12-17) the major items a found box can take, with how many of each there are (the progressive
        // ones: their upgrades; hearts and maps / compasses by the seed's options - Pool's counts)
        public static readonly string[,] PoolItems =
        {
            { "sword", "sword1", "Sword Upgrade", "5" }, { "candle", "candle1", "Candle Upgrade", "2" },
            { "boom", "boom1", "Boomerang Upgrade", "2" }, { "arrow", "arrow1", "Arrow Upgrade", "2" },
            { "ring", "ring1", "Ring Upgrade", "2" }, { "bow", "bow", "Bow", "1" }, { "recorder", "recorder", "Recorder", "1" },
            { "raft", "raft", "Raft", "1" }, { "ladder", "ladder", "Ladder", "1" }, { "bracelet", "bracelet", "Power Bracelet", "1" },
            { "magickey", "magickey", "Magical Key", "1" }, { "book", "book1", "Book", "1" }, { "icerod", "icerod", "Ice Rod", "1" },
            { "firerod", "firerod", "Fire Rod", "1" }, { "shield", "shield", "Magic Shield", "1" },
            { "redbomb", "redbomb", "Red Bomb Upgrade", "1" }, { "letter", "letter", "Letter", "1" }, { "bait", "bait", "Bait", "1" },
            { "broom", "broom", "Broom", "1" }, { "necklace", "necklace", "Necklace", "1" }, { "pineapple", "pineapple", "Pineapple", "1" },
            { "hibiscus", "hibiscus", "Hibiscus", "1" }, { "lens", "lens", "Magnifying Lens", "1" },
            { "heart", "heart", "Heart Container", "1" },
        };
        public static bool IsMajor(string key)
        {
            if (key == null) return false;
            if ((key.StartsWith("map") && key.Length == 4) || (key.StartsWith("comp") && key.Length == 5)) return true;
            for (int i = 0; i < PoolItems.GetLength(0); i++) if (PoolItems[i, 0] == key) return true;
            return false;
        }

        // (owner 2026-12-17) the shops' other wares (not major items)
        public static readonly string[,] Minor =
        {
            { "mpot", "mpot", "Magic refill" }, { "pheart", "pheart", "Pity heart" }, { "skey", "key", "Small key" },
            { "bombs", "bomb", "Bomb pack" }, { "bpot", "potion1", "Blue potion" },
        };

        public static bool Progressive(string key) { return key == "sword" || key == "candle" || key == "boom" || key == "arrow" || key == "ring"; }

        /// <summary>A level's found boxes: H its heart container (taken or not), F a floor item, S a stair (cellar) item.
        /// Hearts "no": the heart box; "inside": a floor box (the last one left becomes the heart); "full": a floor box.
        /// Maps and compasses "inside" / "full": two more floor boxes.</summary>
        public static string Boxes(int lv, string hearts, string maps, bool q2 = false)
        {
            string b = "";
            if (lv <= 8) b += hearts == "no" ? "H" : "F";
            b += (q2 ? Q2Boxes : Q1Boxes)[lv];
            if (maps != "no") b += "FF";
            return b;
        }

        // (owner 2026-12-19) each level's major items, F floor and S stair (cellar), by the number the level shows: the
        // first quest's dungeon logic, and the second quest's (its levels 2-3, 4-5 and 7-8 named the other's)
        static readonly string[] Q1Boxes = { "", "FS", "FS", "S", "S", "FS", "FS", "FS", "SS", "SS" };
        static readonly string[] Q2Boxes = { "", "FS", "S", "FS", "SS", "S", "FS", "FS", "SS", "SS" };

        // (owner 2026-12-19) what a first quest entrance screen needs to be checked (none listed: nothing): bombs for a
        // bomb wall, a candle for a bush, the power bracelet for a rock, the recorder for the lake, the raft for the docks
        public static readonly Dictionary<int, string> Needs = new Dictionary<int, string>
        {
            { 1, "bomb" }, { 3, "bomb" }, { 5, "bomb" }, { 7, "bomb" }, { 13, "bomb" }, { 16, "bomb" }, { 18, "bomb" },
            { 19, "bomb" }, { 20, "bomb" }, { 22, "bomb" }, { 30, "bomb" }, { 38, "bomb" }, { 39, "bomb" }, { 44, "bomb" },
            { 45, "bomb" }, { 51, "bomb" }, { 103, "bomb" }, { 113, "bomb" }, { 118, "bomb" }, { 123, "bomb" },
            { 124, "bomb" }, { 125, "bomb" },
            { 40, "candle" }, { 70, "candle" }, { 71, "candle" }, { 72, "candle" }, { 75, "candle" }, { 77, "candle" },
            { 81, "candle" }, { 86, "candle" }, { 91, "candle" }, { 98, "candle" }, { 99, "candle" }, { 104, "candle" },
            { 106, "candle" }, { 107, "candle" }, { 109, "candle" }, { 120, "candle" },
            { 29, "bracelet" }, { 35, "bracelet" }, { 73, "bracelet" }, { 121, "bracelet" },
            { 66, "recorder" }, { 47, "raft" }, { 69, "raft" },
        };

        public static string FindPic(string key)
        {
            if (key == null) return null;
            for (int i = 0; i < Minor.GetLength(0); i++) if (Minor[i, 0] == key) return Minor[i, 1];
            if (key.StartsWith("map") && key.Length == 4) return "map";
            if (key.StartsWith("comp") && key.Length == 5) return "compass";
            for (int i = 0; i < Finds.GetLength(0); i++) if (Finds[i, 0] == key) return Finds[i, 1];
            return null;
        }

        public static string FindName(string key)
        {
            if (key == null) return null;
            for (int i = 0; i < Minor.GetLength(0); i++) if (Minor[i, 0] == key) return Minor[i, 2];
            if (key.StartsWith("map") && key.Length == 4) return "Level " + key[3] + " Map";
            if (key.StartsWith("comp") && key.Length == 5) return "Level " + key[4] + " Compass";
            for (int i = 0; i < PoolItems.GetLength(0); i++) if (PoolItems[i, 0] == key) return PoolItems[i, 2];
            for (int i = 0; i < Finds.GetLength(0); i++) if (Finds[i, 0] == key) return Finds[i, 2];
            return key;
        }

        // the trades: the quest item each wants (its picture) - the Z1RPG trade caves
        public static readonly string[,] Trades =
        {
            { "broom", "Broom trade" }, { "pineapple", "Pineapple trade" }, { "hibiscus", "Hibiscus trade" },
            { "lens", "Magnifying Lens trade" }, { "necklace", "Necklace trade" },
        };

        // what the upgrade woman can upgrade (key, picture, name)
        public static readonly string[,] Upgrades =
        {
            { "bracelet", "bracelet", "Power Bracelet: +15 STR" }, { "book", "book1", "Book: +10 INT, +15 max MP" },
            { "broom", "broom", "Broom: half MP" }, { "necklace", "necklace", "Necklace: half MP" },
            { "pineapple", "pineapple", "Pineapple: half MP" }, { "hibiscus", "hibiscus", "Hibiscus: half MP" },
            { "lens", "lens", "Magnifying Lens: no MP" }, { "recorder", "recorder", "Recorder: unbeaten levels" },
            { "bow", "bow", "Bow: arrows free" }, { "raft", "raft", "Raft: every map" },
            { "boom2", "boom2", "Magical Boomerang: fetches" }, { "ring2", "ring2", "Red Ring: DEF x 3" },
            { "wand", "icerod", "Wand: shots free" }, { "candle", "candle1", "Candle: flames free" },
        };

        static readonly Color Lv = Color.FromArgb(240, 220, 40), Shop = Color.FromArgb(120, 200, 255),
            Cave = Color.FromArgb(240, 240, 240), Sec = Color.FromArgb(110, 220, 110), Hint = Color.FromArgb(230, 150, 255),
            Trade = Color.FromArgb(255, 160, 60);

        // (owner 2026-12-18) the overworld screens, each an icon (Icons, "ic_KEY") in the picker and on the map
        public static readonly List<Spot> Spots = new List<Spot>
        {
            new Spot("L1", "Level 1", "1", Lv), new Spot("L2", "Level 2", "2", Lv), new Spot("L3", "Level 3", "3", Lv),
            new Spot("L4", "Level 4", "4", Lv), new Spot("L5", "Level 5", "5", Lv), new Spot("L6", "Level 6", "6", Lv),
            new Spot("L7", "Level 7", "7", Lv), new Spot("L8", "Level 8", "8", Lv), new Spot("L9", "Level 9", "9", Lv),
            new Spot("road1", "Any Road 1", "R1", Hint), new Spot("road2", "Any Road 2", "R2", Hint),
            new Spot("road3", "Any Road 3", "R3", Hint), new Spot("road4", "Any Road 4", "R4", Hint),
            new Spot("door", "Door Repair", "-$", Sec), new Spot("money", "Money Making Game", "MG", Sec),
            new Spot("trade", "Trade (what they want, their prize)", "T", Trade),
            new Spot("tri", "Triforce cave (how many triforces, its item)", "Tr", Cave),
            new Spot("potion", "Potion Shop", "P", Shop), new Spot("wl", "Wood Sword or Letter cave (its item)", "W", Cave),
            new Spot("sec1", "Small Secret", "$", Lv), new Spot("sec2", "Medium Secret", "$$", Lv),
            new Spot("sec3", "Large Secret", "$$$", Lv), new Spot("secq", "A secret (how much unknown)", "?", Lv),
            new Spot("hint", "Hint", "H", Hint), new Spot("upgrade", "The enchanter woman (what she enchants)", "U", Trade),
            new Spot("take", "Take Any", "T", Cave), new Spot("shop", "Shop (A-D, its wares)", "S", Shop),
            new Spot("armos", "Armos item", "AR", Cave),
        };

        public static Spot SpotOf(string key)
        {
            foreach (var s in Spots) if (s.Key == key) return s;
            return null;
        }

        public const int OwCols = 16, OwRows = 8;
        // (owner 2026-12-17) the screens that can be clicked: every first quest entrance (open, bombed, burned, pushed,
        // a gravestone, the waterfall, the Armos), and the five screens the Armos item can swap between (C5, B13, D5,
        // D14, E15 - C5 has no entrance of its own)
        public static readonly int[] Entrances =
        {
            1, 3, 4, 5, 7, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 22, 26, 28, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 40,
            44, 45, 47, 51, 52, 55, 60, 61, 66, 68, 69, 70, 71, 72, 73, 74, 75, 77, 78, 81, 86, 91, 94, 98, 99, 100, 102,
            103, 104, 106, 107, 109, 111, 112, 113, 116, 117, 118, 119, 120, 121, 123, 124, 125,
        };
        public static readonly int[] ArmosScreens = { 36, 28, 52, 61, 78 };
        public const int CoastScreen = 95;      // F16: the coast heart's item (left click: got it; right click: seen)
        public static bool IsEntrance(int s) { return System.Array.IndexOf(Entrances, s) >= 0; }
        public static string ScreenName(int s) { return (char)('A' + s / 16) + (s % 16 + 1).ToString(); }

        // (owner 2026-12-17) a room's monsters (the board: mouse wheel up) - key (its picture en_KEY), name
        public static readonly string[,] Enemies =
        {
            { "keese", "Keese" }, { "gel", "Gels" }, { "zol", "Zols" }, { "stalfos", "Stalfos" }, { "rope", "Ropes" },
            { "goriya_r", "Red Goriyas" }, { "goriya_b", "Blue Goriyas" }, { "wallmaster", "Wallmasters" },
            { "darknut_r", "Red Darknuts" }, { "darknut_b", "Blue Darknuts" }, { "vire", "Vires" }, { "bubble", "Bubbles" },
            { "likelike", "Like Likes" }, { "gibdo", "Gibdos" }, { "pols", "Pols Voices" }, { "wizzrobe_r", "Red Wizzrobes" },
            { "wizzrobe_b", "Blue Wizzrobes" }, { "trap", "Blade traps" }, { "moldorm", "Moldorms" },
            { "lanmola_r", "Red Lanmolas" }, { "lanmola_b", "Blue Lanmolas" }, { "aquamentus", "Aquamentus" },
            { "dodongo", "Dodongos" }, { "manhandla", "Manhandla" }, { "gleeok", "Gleeok" }, { "digdogger", "Digdogger" },
            { "gohma", "Gohma" }, { "patra_main", "Patra" }, { "ganon", "Ganon" },
            { "octorok_r", "Red Octoroks" }, { "octorok_b", "Blue Octoroks" }, { "moblin_r", "Red Moblins" },
            { "moblin_b", "Blue Moblins" }, { "lynel_r", "Red Lynels" }, { "lynel_b", "Blue Lynels" },
            { "tektite_r", "Red Tektites" }, { "tektite_b", "Blue Tektites" }, { "leever_r", "Red Leevers" },
            { "leever_b", "Blue Leevers" }, { "peahat", "Peahats" }, { "zora", "Zora" }, { "ghini", "Ghinis" },
        };

        // a room's item (the board: mouse wheel down): the small ones, then the major items' pictures
        public static readonly string[,] RoomItems =
        {
            { "key", "key", "A key" }, { "bombs", "bomb", "Bombs" }, { "rupee", "rupee", "Rupees" }, { "map", "map", "The map" },
            { "compass", "compass", "The compass" }, { "heart", "heart", "A heart container" }, { "triforce", "triforce", "The triforce" },
            { "fairy", "fairy", "A fairy" }, { "clock", "clock", "A clock" },
        };

        // the door between two rooms (click in turn; right click: unknown)
        public static readonly string[] DoorNames = { "Unknown", "Open", "Locked (a key)", "Bomb a hole", "Shutter", "Wall", "Walk through" };

        // the room marks on the level board, right click in turn
        public static readonly string[] Marks = { null, "item", "stair", "oldman", "boss", "door", "tri" };
        public static readonly string[] MarkNames = { "Nothing", "An item", "Stairs", "An old man", "The boss", "Way in", "Triforce" };
    }
}
