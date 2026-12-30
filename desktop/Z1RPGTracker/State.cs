using System;
using System.Collections.Generic;
using System.IO;
using System.Web.Script.Serialization;

namespace Z1RPGTracker
{
    /// <summary>A run: everything marked. Saved as JSON in %APPDATA%\Z1RPGTracker\run.json after each change.</summary>
    class State
    {
        // item key -> level had (0 none); (owner 2026-12-19) a run starts with the wood stick
        public Dictionary<string, int> Items = new Dictionary<string, int> { { "sword", 1 } };
        public int Hearts = 3;
        public bool Horseshoe;
        public string Coast;                                                       // the coast heart screen's item
        public bool CoastGot;                                                      // taken (else seen, not grabbed)
        // (owner 2026-12-18) a triforce cave's or the Armos' item: screen -> item, got (else seen), a triforce cave's triforces
        public Dictionary<string, string> OwItem = new Dictionary<string, string>();
        public Dictionary<string, bool> OwGot = new Dictionary<string, bool>();
        public Dictionary<string, int> TriNeed = new Dictionary<string, int>();
        public List<int> Tri = new List<int>();                                   // levels whose triforce is had
        public List<int> Maps = new List<int>(), Compasses = new List<int>();
        public Dictionary<string, int> LevelState = new Dictionary<string, int>(); // "1".."9" -> 0 none, 1 found, 2 beaten
        public Dictionary<string, string> LevelItems = new Dictionary<string, string>();   // "lv_slot" -> find key
        // (owner 2026-12-29) a level box's find seen, not taken: shown as a silhouette, not in the inventory
        public Dictionary<string, bool> LevelSeen = new Dictionary<string, bool>();
        public Dictionary<string, string> Ow = new Dictionary<string, string>();   // screen -> spot key
        public Dictionary<string, bool> OwX = new Dictionary<string, bool>();      // screen -> nothing (more) there
        public Dictionary<string, string> TradeGives = new Dictionary<string, string>();   // trade (wanted) -> find key
        public Dictionary<string, bool> TradeDone = new Dictionary<string, bool>();
        public string Upgrade;                                                     // her item (Data.Upgrades key)
        public bool UpgradeBought;
        public Dictionary<string, int> Rooms = new Dictionary<string, int>();      // "lv_room" -> 1 placed, 2 lit up
        public Dictionary<string, string> RoomType = new Dictionary<string, string>(); // "lv_room" -> RoomArt.Types key (owner 2026-12-18)
        public Dictionary<string, string> RoomMark = new Dictionary<string, string>();
        public Dictionary<string, string> RoomEnemy = new Dictionary<string, string>(), RoomItem = new Dictionary<string, string>();
        public Dictionary<string, string> ShopWares = new Dictionary<string, string>();  // "A_0".."D_2" -> ware key
        public Dictionary<string, bool> ShopBought = new Dictionary<string, bool>();     // "A_0" -> bought
        public Dictionary<string, string> Blockers = new Dictionary<string, string>();   // "lv_n" (n 0-2) -> what blocks
        public Dictionary<string, int> Doors = new Dictionary<string, int>();     // "h|v lv_room" -> Data.DoorNames index
        public int Cur = 1;                                                        // the level on the board
        public long TimerMs;
        public string Notes = "";
        public bool OnTop;
        public string HeartMode = "no", MapMode = "no";                           // the seed's heart / map and compass shuffle
        // (owner 2026-12-17) hidden level numbers: columns 1-8 are A-H until each is given its number (Assign); its
        // boxes then the full set, a middle click turning one into a stair box (HidKinds "c_slot" -> "S")
        public bool Hidden;
        public bool Extra;                                                          // (owner 2026-12-18) extra entrances: a level on more than one screen
        public bool Q2;                                                             // (owner 2026-12-19) 2Q dungeon logic: the levels' boxes
        // (owner 2026-12-20) the seed's dungeon logic (1q, 2q, 1qchaos, 2qchaos, total; none saved: Q2's), overworld
        // quest (1q, 2q, 1qmix, 2qmix) and RPG (off: the game's own items, swords not progressive)
        public string Logic;
        public string OwQuest = "1q";
        public bool RpgOff;
        public int Start = 119;
        public string LevelWord = "LEVEL";                                         // (owner 2026-12-20) the word over the board (the player option's)                                                    // (owner 2026-12-20) the start screen (H8)
        public string LogicMode { get { return Logic ?? (Q2 ? "2q" : "1q"); } }
        public bool LogicQ2 { get { return LogicMode == "2q" || LogicMode == "2qchaos"; } }
        public Dictionary<string, int> Assign = new Dictionary<string, int>();
        public Dictionary<string, string> HidKinds = new Dictionary<string, string>();

        /// <summary>The level a column is (its number; hidden and not yet known: 0).</summary>
        public int LevelNum(int c)
        {
            if (!Hidden || c == 9) return c;
            int v; return Assign.TryGetValue(c.ToString(), out v) ? v : 0;
        }

        /// <summary>A column's name: its letter while hidden and not known, else its number.</summary>
        public string Name(int c)
        {
            int n = LevelNum(c);
            return n == 0 ? ((char)('A' + c - 1)).ToString() : n.ToString();
        }

        /// <summary>A column's boxes (Data.Boxes): its level's, or hidden and not known the full set (H or F, F, S, S,
        /// and two F for maps and compasses), each turned F/S by a middle click.</summary>
        public string Kinds(int c)
        {
            int n = LevelNum(c);
            if (n > 0) return Data.Boxes(n, HeartMode, MapMode, LogicQ2, LogicMode, !RpgOff);
            var b = (HeartMode == "no" ? "H" : "F") + "FSS" + (MapMode != "no" ? "FF" : "");
            var k = b.ToCharArray();
            for (int i = 0; i < k.Length; i++)
            {
                string v;
                if (k[i] != 'H' && HidKinds.TryGetValue(c + "_" + i, out v)) k[i] = v[0];
            }
            return new string(k);
        }

        /// <summary>A column's found items moved to its boxes as they are now: stair items to stair boxes, the heart to
        /// the heart box, floor items to floor boxes, what is left to any box free.</summary>
        public void Repack(int c, string before)
        {
            string after = Kinds(c);
            var items = new List<KeyValuePair<char, string>>();
            var seen = new Dictionary<int, bool>();      // (the items' index: seen, not taken - it moves with them)
            for (int i = 0; i < before.Length; i++)
            {
                string v;
                if (LevelItems.TryGetValue(c + "_" + i, out v))
                {
                    if (LevelSeen.ContainsKey(c + "_" + i)) seen[items.Count] = true;
                    items.Add(new KeyValuePair<char, string>(before[i], v)); LevelItems.Remove(c + "_" + i);
                }
            }
            for (int i = 0; i < 8; i++) LevelSeen.Remove(c + "_" + i);
            for (int i = before.Length; i < 8; i++) LevelItems.Remove(c + "_" + i);
            int ix = 0;
            var free = new List<int>();
            for (int i = 0; i < after.Length; i++) free.Add(i);
            var rest = new List<KeyValuePair<int, KeyValuePair<char, string>>>();
            foreach (var it in items)
            {
                int me = ix++;
                char want = it.Key == 'H' ? 'H' : it.Key;
                int at = free.FindIndex(i => after[i] == want);
                if (at < 0 && it.Value == "heart") at = free.FindIndex(i => after[i] == 'H');
                if (at < 0) { rest.Add(new KeyValuePair<int, KeyValuePair<char, string>>(me, it)); continue; }
                LevelItems[c + "_" + free[at]] = it.Value;
                if (seen.ContainsKey(me)) LevelSeen[c + "_" + free[at]] = true;
                free.RemoveAt(at);
            }
            foreach (var r in rest)
            {
                int at = free.FindIndex(i => after[i] != 'H');
                if (at < 0 && free.Count > 0) at = 0;
                if (at < 0) break;          // (more items than boxes: dropped)
                LevelItems[c + "_" + free[at]] = r.Value.Value;
                if (seen.ContainsKey(r.Key)) LevelSeen[c + "_" + free[at]] = true;
                free.RemoveAt(at);
            }
        }

        /// <summary>Every placed find (levels' boxes but their own heart box, trades, the coast).</summary>
        public List<string> Placed()
        {
            var l = new List<string>();
            foreach (var kv in LevelItems)
            {
                var p = kv.Key.Split('_');
                int lv, slot;
                if (p.Length != 2 || !int.TryParse(p[0], out lv) || !int.TryParse(p[1], out slot)) continue;
                string b = Kinds(lv);
                if (slot >= b.Length || b[slot] == 'H') continue;
                l.Add(kv.Value);
            }
            foreach (var kv in TradeGives) l.Add(kv.Value);
            if (Coast != null) l.Add(Coast);
            foreach (var kv in OwItem) if (Ow.ContainsKey(kv.Key)) l.Add(kv.Value);
            foreach (var kv in ShopWares) if (Data.IsMajor(kv.Value)) l.Add(kv.Value);
            return l;
        }

        /// <summary>(owner 2026-12-17) How many of a find Link has by the boxes: a level's box (found there), a trade
        /// done, the coast's taken. The inventory and the levels' maps and compasses light up from it.</summary>
        public int Got(string key)
        {
            int n = 0;
            foreach (var kv in LevelItems)
            {
                var p = kv.Key.Split('_');
                int lv, slot;
                if (p.Length != 2 || !int.TryParse(p[0], out lv) || !int.TryParse(p[1], out slot)) continue;
                string b = Kinds(lv);
                if (slot >= b.Length || b[slot] == 'H') continue;
                if (kv.Value == key && !LevelSeen.ContainsKey(kv.Key)) n++;     // (seen, not taken: not had)
            }
            foreach (var kv in TradeGives) { bool d; TradeDone.TryGetValue(kv.Key, out d); if (d && kv.Value == key) n++; }
            if (CoastGot && Coast == key) n++;
            foreach (var kv in OwItem) { bool b; OwGot.TryGetValue(kv.Key, out b); if (b && kv.Value == key && Ow.ContainsKey(kv.Key)) n++; }
            foreach (var kv in ShopWares) { bool b; ShopBought.TryGetValue(kv.Key, out b); if (b && kv.Value == key) n++; }
            return n;
        }

        /// <summary>An inventory item's level shown: as marked, or as the boxes say if more.</summary>
        public int Shown(ItemDef d)
        {
            bool traded; TradeDone.TryGetValue(d.Key, out traded);
            if (traded) return 0;                       // (owner 2026-12-18) traded away: out of the inventory
            int got = d.Key == "bomb" ? (Got("redbomb") > 0 ? 2 : 0) : Got(d.Key);
            return Math.Max(Get(d.Key), Math.Min(got, d.Max));
        }

        public int Count(string key) { int n = 0; foreach (var k in Placed()) if (k == key) n++; return n; }

        public static string Folder { get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Z1RPGTracker"); } }
        static string FilePath { get { return Path.Combine(Folder, "run.json"); } }

        public int Get(string item) { int v; return Items.TryGetValue(item, out v) ? v : 0; }
        public int Level(int lv) { int v; return LevelState.TryGetValue(lv.ToString(), out v) ? v : 0; }

        /// <summary>The level a screen holds, 0 none.</summary>
        public int LevelAt(int screen)
        {
            string k;
            if (Ow.TryGetValue(screen.ToString(), out k) && k != null && k.Length == 2 && k[0] == 'L') return k[1] - '0';
            return 0;
        }

        /// <summary>The screen marked as a spot, -1 none.</summary>
        public int ScreenOf(string spot)
        {
            foreach (var kv in Ow) if (kv.Value == spot) return int.Parse(kv.Key);
            return -1;
        }

        public static State Load()
        {
            try
            {
                if (File.Exists(FilePath)) return new JavaScriptSerializer().Deserialize<State>(File.ReadAllText(FilePath)) ?? new State();
            }
            catch (Exception) { }
            return new State();
        }

        public void Save()
        {
            try
            {
                Directory.CreateDirectory(Folder);
                var tmp = FilePath + ".tmp";
                File.WriteAllText(tmp, new JavaScriptSerializer().Serialize(this));
                if (File.Exists(FilePath)) File.Delete(FilePath);
                File.Move(tmp, FilePath);
            }
            catch (Exception) { }
        }
    }
}
