using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;

namespace Z1RPGTracker
{
    /// <summary>
    /// The tracker, drawn on a 1000 x 900 page scaled to the window:
    ///   the levels (number, triforce, map, compass, the items found there) | the inventory, the trades | the timer,
    ///   the horseshoe, the upgrade woman; the overworld (what each screen holds); a level's rooms beside the notes.
    /// Left click marks, right click takes back.
    /// </summary>
    class TrackerView : Control
    {
        public const float W = 1000, H = 980;
        public State S;
        public event Action Changed;
        public RectangleF NotesRect = new RectangleF(486, 760, 506, 212);

        class Hit
        {
            public RectangleF R; public Action L, Rt, Up, Down, Mid; public string Tip;
            public bool Removable;              // (owner 2026-12-21: a trade or the enchanter on the map - a red X while hovered)
        }
        PointF mouseQ = new PointF(-1, -1);     // the mouse, in the board's own units
        RectangleF hotMarker = RectangleF.Empty;

        // (owner 2026-12-21) a placed trade or enchanter woman under the mouse: a red X in its top right corner - click
        // it to take the marker off the map (and what it held)
        void RemoveX(Graphics g, RectangleF r, Action remove)
        {
            if (!r.Contains(mouseQ)) return;
            var xr = new RectangleF(r.Right - 12, r.Y + 1, 11, 11);
            using (var b = new SolidBrush(Color.FromArgb(235, 200, 30, 30))) g.FillRectangle(b, xr);
            using (var p = new Pen(Color.White, 2f))
            {
                g.DrawLine(p, xr.X + 3, xr.Y + 3, xr.Right - 3, xr.Bottom - 3);
                g.DrawLine(p, xr.Right - 3, xr.Y + 3, xr.X + 3, xr.Bottom - 3);
            }
            var h = new Hit { R = xr, L = () => { remove(); Done(); }, Tip = "Remove it from the map" };
            later.Add(h);
        }
        readonly List<Hit> hits = new List<Hit>(), later = new List<Hit>();
        readonly ToolTip tip = new ToolTip { InitialDelay = 400, ReshowDelay = 100 };
        string tipNow;
        float k = 1, ox, oy;

        static readonly Color Bg = Color.FromArgb(14, 15, 20), Panel = Color.FromArgb(24, 26, 34), Edge = Color.FromArgb(58, 62, 78),
            Ink = Color.FromArgb(226, 228, 235), Dim = Color.FromArgb(110, 114, 130), Gold = Color.FromArgb(240, 200, 40),
            Green = Color.FromArgb(70, 200, 90), Red = Color.FromArgb(200, 40, 40);

        public TrackerView()
        {
            DoubleBuffered = true;
            SetStyle(ControlStyles.ResizeRedraw | ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint | ControlStyles.OptimizedDoubleBuffer, true);
            BackColor = Bg;
            SetStyle(ControlStyles.Selectable, true);
            // (the mouse wheel goes to the focused control: the board takes it while the mouse is over it, unless the
            // notes are being typed in)
            MouseEnter += (o, e) => { var f = FindForm(); if (f == null || !(f.ActiveControl is TextBox)) Focus(); };
        }

        public RectangleF ToScreen(RectangleF r) { Fit(); return new RectangleF(ox + r.X * k, oy + r.Y * k, r.Width * k, r.Height * k); }

        void Fit()
        {
            k = Math.Min(Width / W, Height / H);
            if (k <= 0) k = 0.01f;
            ox = (Width - W * k) / 2; oy = 0;
        }

        void Done() { if (Changed != null) Changed(); Invalidate(); }
        public void Touch() { Done(); }

        /// <summary>(z1rpg's ShopForm) a shop's ware: the shops' other wares, then the major items left.</summary>
        public void PickWare(string slot, Action after)
        {
            string cur; S.ShopWares.TryGetValue(slot, out cur);
            var placed = S.Placed();
            if (cur != null) placed.Remove(cur);
            Func<string, int> used = key => { int n = 0; foreach (var k in placed) if (k == key) n++; return n; };
            Action<string> put = v => { if (v == null) { S.ShopWares.Remove(slot); S.ShopBought.Remove(slot); } else S.ShopWares[slot] = v; Done(); if (after != null) after(); };
            var picks = new List<Pick>();
            for (int i = 0; i < Data.Minor.GetLength(0); i++)
            {
                string k = Data.Minor[i, 0];
                picks.Add(new Pick { Pic = Data.Minor[i, 1], Name = Data.Minor[i, 2], Do = () => put(k) });
            }
            for (int i = 0; i < Data.PoolItems.GetLength(0); i++)
            {
                string key = Data.PoolItems[i, 0];
                int n = int.Parse(Data.PoolItems[i, 3]);
                if (key == "heart") n = S.HeartMode == "no" ? 1 : 9;
                if (key == "sword" && S.RpgOff) n = 3;              // (owner 2026-12-20: RPG off - the game's three swords)
                int left = n - used(key);
                if (left <= 0) continue;
                picks.Add(new Pick { Pic = Data.PoolItems[i, 1], Name = Data.PoolItems[i, 2], P = Data.Progressive(key),
                    Left = Data.Progressive(key) || key == "heart" ? left : -1, Do = () => put(key) });
            }
            if (S.MapMode == "full")
                foreach (var mc in new[] { "map", "comp" })
                    for (int lv = 1; lv <= 9; lv++)
                        if (used(mc + lv) == 0) { string k = mc + lv; picks.Add(new Pick { Pic = mc == "map" ? "map" : "compass", Text = lv.ToString(), Name = Data.FindName(k), Do = () => put(k) }); }
            var box = new PickBox("Shop " + slot[0] + ": ware " + (slot[2] - '0' + 1), picks);
            box.Cleared = () => put(null);
            box.Show();
        }

        Hit Add(RectangleF r, Action l, Action rt, string tipText)
        {
            var h = new Hit { R = r, L = l, Rt = rt, Tip = tipText };
            hits.Add(h);
            return h;
        }

        // ---- drawing helpers
        static Font F(float size, FontStyle st = FontStyle.Bold) { return new Font("Segoe UI", size, st, GraphicsUnit.Pixel); }
        readonly Font f9 = F(9), f11 = F(11), f13 = F(13), f16 = F(16), f20 = F(20), f22 = F(22), f30 = F(30);

        static void Box(Graphics g, RectangleF r, Color fill, Color edge, float w = 1)
        {
            using (var b = new SolidBrush(fill)) g.FillRectangle(b, r);
            using (var p = new Pen(edge, w)) g.DrawRectangle(p, r.X, r.Y, r.Width, r.Height);
        }

        static void Text(Graphics g, string s, Font f, Color c, RectangleF r, StringAlignment h = StringAlignment.Center)
        {
            using (var b = new SolidBrush(c))
            using (var sf = new StringFormat { Alignment = h, LineAlignment = StringAlignment.Center, Trimming = StringTrimming.None, FormatFlags = StringFormatFlags.NoWrap })
                g.DrawString(s, f, b, r, sf);
        }

        static void Pic(Graphics g, string name, RectangleF r, bool had = true)
        {
            if (name == null) return;
            Images.Draw(g, had ? Images.Get(name) : Images.Grey(name), r);
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(Bg);
            if (S == null) return;
            Fit();
            hits.Clear();
            g.TranslateTransform(ox, oy);
            g.ScaleTransform(k, k);
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = System.Drawing.Text.TextRenderingHint.AntiAliasGridFit;
            Levels(g);
            Inventory(g);
            Side(g);
            Trades(g);
            Overworld(g);
            Board(g);
        }

        // ---- the levels: number (found / beaten), triforce, map, compass, five boxes for what was found there
        const float LX = 8, LY = 8, LW = 46;
        void Levels(Graphics g)
        {
            Box(g, new RectangleF(LX - 4, LY - 4, LW * 9 + 4, 284), Panel, Edge);
            for (int lv = 1; lv <= 9; lv++) LevelColumn(g, lv, LX + (lv - 1) * LW, LY);
        }

        /// <summary>A level's column (its number, triforce, map, compass, found boxes) at x, y: the levels' panel's, and
        /// the board's beside its rooms (owner 2026-12-17) - the same marks.</summary>
        void LevelColumn(Graphics g, int lv, float x, float y)
        {
            int l = lv;
            int st = S.Level(lv);
            int scr = -1;
            for (int s = 0; s < 128; s++) if (S.LevelAt(s) == lv) { scr = s; break; }
            var nr = new RectangleF(x, y, LW - 6, 28);
            Color fill = st == 2 ? Color.FromArgb(30, 110, 40) : scr >= 0 ? Color.FromArgb(120, 100, 10) : Color.FromArgb(34, 36, 46);
            Box(g, nr, fill, st == 2 ? Green : scr >= 0 ? Gold : Edge, 1.5f);
            string nm = S.Name(lv);
            Text(g, nm, f22, st == 2 ? Color.White : scr >= 0 ? Color.White : Dim, nr);
            bool hid = S.Hidden && lv <= 8;
            if (hid && S.LevelNum(lv) == 0)
                Add(nr, () => PickNumber(l), null, "Level " + nm + ": click when you know its number");
            else
                Add(nr, () => { S.LevelState[l.ToString()] = S.Level(l) == 2 ? 0 : 2; Done(); },
                    () => { if (hid) PickNumber(l); else { S.LevelState[l.ToString()] = 0; Done(); } },
                    "Level " + nm + ": click when beaten" + (hid ? "; right click: its number" : ""));
            Text(g, scr >= 0 ? Data.ScreenName(scr) : "", f11, Gold, new RectangleF(x, y + 29, LW - 6, 14));
            float iy = y + 46;
            if (lv <= 8)
            {
                var tr = new RectangleF(x + 6, iy, 28, 26);
                bool has = S.Tri.Contains(lv);
                Pic(g, "triforce", tr, has);
                Add(tr, () => { Toggle(S.Tri, l); Done(); }, () => { S.Tri.Remove(l); Done(); }, "Level " + lv + "'s triforce");
            }
            else
            {
                // (owner 2026-12-21) Zelda saved: click the Z - level 9 beaten and the timer stopped (its time kept);
                // right click: not yet
                var zr = new RectangleF(x + 6, iy, 28, 26);
                Text(g, "Z", f16, S.Level(9) == 2 ? Gold : Dim, zr);
                Add(zr, () => { S.LevelState["9"] = 2; if (Running) StartStop(); else Done(); },
                    () => { S.LevelState["9"] = 0; Done(); }, "Zelda saved: click to stop the timer (right click: not yet)");
            }
            var mr = new RectangleF(x + 2, iy + 30, 18, 22);
            var cr = new RectangleF(x + 20, iy + 30, 18, 22);
            Pic(g, "map", mr, S.Maps.Contains(lv) || S.Got("map" + lv) > 0);
            Pic(g, "compass", cr, S.Compasses.Contains(lv) || S.Got("comp" + lv) > 0);
            Add(mr, () => { Toggle(S.Maps, l); Done(); }, () => { S.Maps.Remove(l); Done(); }, "Level " + lv + "'s map");
            Add(cr, () => { Toggle(S.Compasses, l); Done(); }, () => { S.Compasses.Remove(l); Done(); }, "Level " + lv + "'s compass");
            string kinds = S.Kinds(lv);
            bool unknown = S.Hidden && lv <= 8 && S.LevelNum(lv) == 0;
            float pitch = kinds.Length > 5 ? 170f / kinds.Length : 34;
            // (hearts inside their level) the last box left empty is the level's heart container
            int autoHeart = -1;
            if (S.HeartMode == "inside" && lv <= 8)
            {
                int empty = 0, last = -1; bool heart = false;
                for (int sl = 0; sl < kinds.Length; sl++)
                {
                    string v; S.LevelItems.TryGetValue(l + "_" + sl, out v);
                    if (v == null) { empty++; last = sl; } else if (v == "heart") heart = true;
                }
                if (empty == 1 && !heart) autoHeart = last;
            }
            for (int slot = 0; slot < kinds.Length; slot++)
            {
                var br = new RectangleF(x, iy + 58 + slot * pitch, LW - 6, pitch - 2);
                string key = l + "_" + slot, it;
                S.LevelItems.TryGetValue(key, out it);
                char kind = kinds[slot];
                string k2 = key;
                Box(g, br, Color.FromArgb(40, 12, 14), it != null ? Color.FromArgb(150, 60, 60) : Color.FromArgb(96, 24, 28), 1.5f);
                if (kind == 'H' || slot == autoHeart)
                {
                    bool got = it == "heart";
                    Images.Draw(g, got ? Images.Get("heart") : Images.Silhouette("heart"), Shrink(br, 5));
                    Add(br, () => { if (S.LevelItems.ContainsKey(k2)) S.LevelItems.Remove(k2); else S.LevelItems[k2] = "heart"; Done(); },
                        () => { S.LevelItems.Remove(k2); Done(); }, "Level " + lv + "'s heart container: click when taken");
                    continue;
                }
                // (owner 2026-12-29) a box's find: in color got, a silhouette seen and not taken. Empty: click picks it
                // as got, right click picks it as seen; with one: click picks again, right click toggles got / seen
                bool seen = it != null && S.LevelSeen.ContainsKey(key);
                FindPic(g, it, Shrink(br, 3), seen);
                Text(g, kind == 'S' ? "S" : kind == '?' ? "?" : "F", f9, Color.FromArgb(150, 120, 120), new RectangleF(br.Right - 9, br.Bottom - 11, 9, 11));
                string where = kind == 'S' ? "a stair item" : kind == '?' ? "an item (floor or stair)" : "a floor item";
                Action<bool> pickBox = asSeen => PickFind("Level " + nm + ": " + where + (asSeen ? " (seen)" : ""), S.LevelNum(l), it, v =>
                {
                    if (v == null) { S.LevelItems.Remove(k2); S.LevelSeen.Remove(k2); return; }
                    bool keepSeen = S.LevelItems.ContainsKey(k2) ? S.LevelSeen.ContainsKey(k2) : asSeen;
                    S.LevelItems[k2] = v;
                    if (keepSeen) S.LevelSeen[k2] = true; else S.LevelSeen.Remove(k2);
                });
                var bh = Add(br, () => pickBox(false),
                    () => { if (it == null) pickBox(true); else { if (seen) S.LevelSeen.Remove(k2); else S.LevelSeen[k2] = true; Done(); } },
                    (it == null ? "Level " + nm + ": " + where + ". Click: got it, right click: seen (pick the item)"
                                : Data.FindName(it) + (seen ? " (seen, not taken)" : " (got)") + ". Click: change, right click: got / seen")
                    + (unknown ? " (middle click: floor / stair)" : ""));
                int sl2 = slot;
                if (unknown) bh.Mid = () => { string hk = l + "_" + sl2; if (S.HidKinds.ContainsKey(hk)) S.HidKinds.Remove(hk); else S.HidKinds[hk] = "S"; Done(); };
            }
        }

        /// <summary>A placed find's picture: a progressive one with a small P, a map or compass with its level.</summary>
        void FindPic(Graphics g, string it, RectangleF r, bool seen = false)
        {
            if (it == null) return;
            if (seen) Images.Draw(g, Images.Silhouette(Data.FindPic(it)), r);     // (seen, not taken)
            else Pic(g, Data.FindPic(it), r);
            if (Data.Progressive(it)) Text(g, "P", f9, Gold, new RectangleF(r.X - 2, r.Y - 3, 10, 11), StringAlignment.Near);
            if ((it.StartsWith("map") && it.Length == 4) || (it.StartsWith("comp") && it.Length == 5))
                Text(g, it.Substring(it.Length - 1), f11, Color.White, new RectangleF(r.Right - 9, r.Bottom - 12, 10, 12));
        }

        string SpotName(Spot sp) { return sp.Key.Length == 2 && sp.Key[0] == 'L' ? "Level " + S.Name(sp.Key[1] - '0') : sp.Name; }

        /// <summary>(hidden level numbers) a column's number, once known: the numbers no other column has, or back to
        /// its letter; its found items move to its boxes as they become.</summary>
        void PickNumber(int c)
        {
            var picks = new List<Pick>();
            for (int n = 1; n <= 8; n++)
            {
                bool taken = false;
                for (int o = 1; o <= 8; o++) if (o != c && S.LevelNum(o) == n) taken = true;
                if (taken) continue;
                int nn = n;
                picks.Add(new Pick { Text = n.ToString(), Name = "Level " + n, Do = () => { string b = S.Kinds(c); S.Assign[c.ToString()] = nn; S.Repack(c, b); Done(); } });
            }
            var box = new PickBox("Level " + S.Name(c) + " is level", picks);
            box.Cleared = () => { string b = S.Kinds(c); S.Assign.Remove(c.ToString()); S.Repack(c, b); Done(); };
            box.Show();
        }

        static RectangleF Shrink(RectangleF r, float d) { return new RectangleF(r.X + d, r.Y + d, r.Width - 2 * d, r.Height - 2 * d); }
        static void Toggle(List<int> l, int v) { if (l.Contains(v)) l.Remove(v); else l.Add(v); }

        // ---- the inventory: click the next level of an item, right click back
        const float IX = 432, IY = 8, IC = 36;
        void Inventory(Graphics g)
        {
            Box(g, new RectangleF(IX - 4, IY - 4, IC * 10 + 4, IC * 3 + 4), Panel, Edge);
            for (int i = 0; i < Data.Items.Length; i++)
            {
                var d = Data.Items[i];
                var r = new RectangleF(IX + (i % 10) * IC, IY + (i / 10) * IC, IC - 4, IC - 4);
                if (d.Key == "heart")
                {
                    Pic(g, "heart", Shrink(r, 4));
                    Text(g, S.Hearts.ToString(), f13, Color.White, new RectangleF(r.X, r.Bottom - 14, r.Width, 14));
                    Add(r, () => { if (S.Hearts < 16) S.Hearts++; Done(); }, () => { if (S.Hearts > 1) S.Hearts--; Done(); }, "Heart containers: " + S.Hearts);
                    continue;
                }
                int lvl = S.Shown(d);
                // (owner 2026-12-20) RPG off: the swords are the game's three (wood, white, magical - no stick)
                int off = S.RpgOff && d.Key == "sword" ? 1 : 0, max = S.RpgOff && d.Key == "sword" ? 3 : d.Max;
                lvl = Math.Min(lvl, max);
                Pic(g, d.Pic(lvl > 0 ? lvl + off : 0), Shrink(r, 2), lvl > 0);
                var dd = d;
                Add(r, () => { int v = Math.Min(S.Shown(dd), max); S.Items[dd.Key] = v >= max ? 0 : v + 1; Done(); },
                    () => { int v = S.Get(dd.Key); S.Items[dd.Key] = v > 0 ? v - 1 : 0; Done(); }, d.LevelName(Math.Max(lvl, 1) + off));
            }
        }

        // ---- the trades: the quest item each wants, what it gives (click the wanted item when done)
        void Trades(Graphics g)
        {
            float x0 = IX - 4, y0 = IY + IC * 3 + 8;
            Box(g, new RectangleF(x0, y0, IC * 10 + 4, 84), Panel, Edge);
            Text(g, "TRADES", f11, Dim, new RectangleF(x0 + 6, y0 + 2, 100, 14), StringAlignment.Near);
            for (int t = 0; t < Data.Trades.GetLength(0); t++)
            {
                string want = Data.Trades[t, 0], name = Data.Trades[t, 1], gives;
                S.TradeGives.TryGetValue(want, out gives);
                bool done; S.TradeDone.TryGetValue(want, out done);
                float x = x0 + 8 + t * 72, y = y0 + 20;
                var wr = new RectangleF(x, y, 28, 30);
                var gr = new RectangleF(x + 36, y, 30, 30);
                Box(g, gr, Color.FromArgb(40, 30, 10), gives != null ? Gold : Color.FromArgb(110, 80, 20));
                Pic(g, want, wr, !done);
                if (done) using (var p = new Pen(Green, 2.5f)) { g.DrawLine(p, wr.X + 4, wr.Y + 16, wr.X + 11, wr.Y + 24); g.DrawLine(p, wr.X + 11, wr.Y + 24, wr.Right - 2, wr.Y + 4); }
                Text(g, ">", f13, Dim, new RectangleF(x + 27, y, 10, 30));
                FindPic(g, gives, Shrink(gr, 3));
                int scr = S.ScreenOf("t_" + want);
                Text(g, scr >= 0 ? Data.ScreenName(scr) : "", f11, Gold, new RectangleF(x, y + 32, 66, 14));
                string w2 = want, nm = name;
                Add(wr, () => { bool v; S.TradeDone.TryGetValue(w2, out v); S.TradeDone[w2] = !v; Done(); },
                    () => { S.TradeDone[w2] = false; Done(); }, name + ": click when traded");
                string gv = gives;
                Add(gr, () => PickFind(nm + ": it gives", 0, gv, v => { if (v == null) S.TradeGives.Remove(w2); else S.TradeGives[w2] = v; }),
                    () => { S.TradeGives.Remove(w2); Done(); }, gives == null ? name + ": what it gives" : nm + ": " + Data.FindName(gives));
            }
        }

        // ---- the timer, the horseshoe, the upgrade woman
        public bool Running;
        public long Elapsed() { return S.TimerMs + (Running ? (long)(DateTime.UtcNow - started).TotalMilliseconds : 0); }
        DateTime started;
        public void StartStop()
        {
            if (Running) { S.TimerMs = Elapsed(); Running = false; }
            else
            {
                if (S.TimerMs == 0) pickStart = true;   // (owner 2026-12-21: a run's start - pick its start screen)
                started = DateTime.UtcNow; Running = true;
            }
            Done();
        }

        public void ResetTimer() { Running = false; S.TimerMs = 0; Done(); }

        void Side(Graphics g)
        {
            float x0 = 800, y0 = 4;
            var tr = new RectangleF(x0, y0, 164, 44);
            long ms = Elapsed();
            string t = string.Format("{0}:{1:00}:{2:00}", ms / 3600000, ms / 60000 % 60, ms / 1000 % 60);
            Text(g, t, f30, Running ? Green : Ink, tr);
            Add(tr, StartStop, () => { if (!Running) { S.TimerMs = 0; Done(); } }, "Timer: click to start or pause; right click (paused) to reset");
            // (owner 2026-12-21) beside it: pause / go on, and reset
            var pb = new RectangleF(x0 + 166, y0 + 3, 24, 18);
            var rb = new RectangleF(x0 + 166, y0 + 24, 24, 18);
            Box(g, pb, Panel, Edge); Box(g, rb, Panel, Edge);
            using (var br = new SolidBrush(Ink))
            {
                float cx = pb.X + pb.Width / 2, cy = pb.Y + pb.Height / 2;
                if (Running)
                {
                    g.FillRectangle(br, cx - 5, cy - 5, 3.5f, 10);
                    g.FillRectangle(br, cx + 1.5f, cy - 5, 3.5f, 10);
                }
                else g.FillPolygon(br, new[] { new PointF(cx - 4, cy - 6), new PointF(cx - 4, cy + 6), new PointF(cx + 6, cy) });
            }
            using (var p = new Pen(Ink, 2f))
            {
                float cx = rb.X + rb.Width / 2, cy = rb.Y + rb.Height / 2;
                g.DrawArc(p, cx - 6, cy - 6, 12, 12, -60, 300);
                using (var br = new SolidBrush(Ink))
                    g.FillPolygon(br, new[] { new PointF(cx + 1, cy - 9.5f), new PointF(cx + 6.5f, cy - 6), new PointF(cx + 1, cy - 2.5f) });
            }
            Add(pb, StartStop, null, Running ? "Pause the timer" : (S.TimerMs == 0 ? "Start the timer" : "Go on with the timer"));
            Add(rb, ResetTimer, null, "Reset the timer to 0:00:00");
            // the upgrade woman: her item, bought or not
            var ur = new RectangleF(x0, y0 + 50, 192, 66);
            Box(g, ur, Panel, Edge);
            Text(g, "UPGRADE WOMAN", f11, Dim, new RectangleF(ur.X + 6, ur.Y + 1, 120, 14), StringAlignment.Near);
            int us = S.ScreenOf("upgrade");
            Text(g, us >= 0 ? Data.ScreenName(us) : "", f11, Gold, new RectangleF(ur.Right - 44, ur.Y + 1, 40, 14), StringAlignment.Far);
            Pic(g, "oldman", new RectangleF(ur.X + 4, ur.Y + 18, 30, 30));
            string up = S.Upgrade, upPic = null, upName = "Which item does she upgrade?";
            for (int i = 0; i < Data.Upgrades.GetLength(0); i++) if (Data.Upgrades[i, 0] == up) { upPic = Data.Upgrades[i, 1]; upName = Data.Upgrades[i, 2]; }
            var ir = new RectangleF(ur.X + 40, ur.Y + 17, 34, 34);
            Box(g, ir, Color.FromArgb(40, 30, 10), up != null ? Gold : Color.FromArgb(110, 80, 20));
            Pic(g, upPic, Shrink(ir, 3), true);
            Text(g, up == null ? "click the box" : upName, f9, up == null ? Dim : Ink, new RectangleF(ur.X + 80, ur.Y + 16, 110, 16), StringAlignment.Near);
            var bb = new RectangleF(ur.X + 80, ur.Y + 36, 106, 22);
            Box(g, bb, S.UpgradeBought ? Color.FromArgb(30, 110, 40) : Color.FromArgb(34, 36, 46), S.UpgradeBought ? Green : Edge);
            Text(g, S.UpgradeBought ? "BOUGHT" : "not bought", f11, S.UpgradeBought ? Color.White : Dim, bb);
            Add(ir, PickUpgrade, () => { S.Upgrade = null; S.UpgradeBought = false; Done(); }, upName);
            Add(bb, () => { S.UpgradeBought = !S.UpgradeBought; Done(); }, () => { S.UpgradeBought = false; Done(); }, "Her upgrade bought");
            // the horseshoe, off to the side
            var hr = new RectangleF(x0, y0 + 124, 40, 40);
            Box(g, hr, Panel, Edge);
            Pic(g, "horseshoe", Shrink(hr, 5), S.Horseshoe);
            Add(hr, () => { S.Horseshoe = !S.Horseshoe; Done(); }, () => { S.Horseshoe = false; Done(); }, "The horseshoe (+10 luck)");
            // counts
            int tri = S.Tri.Count, beaten = 0;
            for (int lv = 1; lv <= 9; lv++) if (S.Level(lv) == 2) beaten++;
            Text(g, tri + "/8 triforce", f13, Gold, new RectangleF(x0 + 48, y0 + 126, 144, 18), StringAlignment.Near);
            Text(g, beaten + "/9 levels beaten", f13, Ink, new RectangleF(x0 + 48, y0 + 146, 144, 18), StringAlignment.Near);
            int left = 0;
            foreach (int s in Data.Entrances(S.OwQuest))
            {
                bool cx; S.OwX.TryGetValue(s.ToString(), out cx);
                if (!cx && !S.Ow.ContainsKey(s.ToString())) left++;
            }
            Text(g, left + " of " + Data.Entrances(S.OwQuest).Length + " entrance screens left", f11, Dim, new RectangleF(x0, y0 + 172, 192, 16), StringAlignment.Near);
            Text(g, "Left click: mark    Right click: take back", f11, Dim, new RectangleF(x0 - 368, y0 + 226, 560, 16), StringAlignment.Near);
            Text(g, "Overworld: right click an entrance screen for what's there, left click: nothing there (A: an Armos screen)", f11, Dim, new RectangleF(x0 - 368, y0 + 244, 560, 16), StringAlignment.Near);
        }

        // ---- the overworld: 16 x 8 screens over the map
        const float OY = 292, OH = 344;
        void Overworld(Graphics g)
        {
            float cw = W / Data.OwCols, ch = OH / Data.OwRows;
            var map = Images.Get(S.OwQuest == "2q" ? "overworld_2q" :        // (owner 2026-12-20: the overworld
                                 S.OwQuest == "1qmix" || S.OwQuest == "2qmix" ? "overworld_mix" : "overworld_1q");   //  quest's)
            if (map != null)
            {
                var im = g.InterpolationMode; g.InterpolationMode = InterpolationMode.HighQualityBilinear;
                g.DrawImage(map, new RectangleF(0, OY, W, OH));
                g.InterpolationMode = im;
            }
            using (var shade = new SolidBrush(Color.FromArgb(105, 0, 0, 0)))
            using (var dark = new SolidBrush(Color.FromArgb(170, 0, 0, 0)))
            using (var grid = new Pen(Color.FromArgb(60, 0, 0, 0)))
                for (int s = 0; s < 128; s++)
                {
                    var r = new RectangleF((s % 16) * cw, OY + (s / 16) * ch, cw, ch);
                    g.DrawRectangle(grid, r.X, r.Y, r.Width, r.Height);
                    if (s == Data.CoastScreen) { Coast(g, r); continue; }
                    if (!Data.IsEntrance(s, S.OwQuest)) { g.FillRectangle(shade, r); continue; }    // (no entrance in the overworld's quest)
                    bool x; S.OwX.TryGetValue(s.ToString(), out x);
                    string spot; S.Ow.TryGetValue(s.ToString(), out spot);
                    if (x) g.FillRectangle(dark, r);
                    else if (spot == null && CanCheck(s))   // (owner 2026-12-19) a screen still to check that the items
                        using (var hl = new Pen(Color.FromArgb(255, 0, 210, 255), 2.5f))     //  open: a neon blue outline
                            g.DrawRectangle(hl, r.X + 1.5f, r.Y + 1.5f, r.Width - 3, r.Height - 3);
                    if (spot == null && Array.IndexOf(Data.ArmosScreens, s) >= 0)
                        Text(g, "A", f11, Color.FromArgb(200, 255, 255, 255), new RectangleF(r.X + 2, r.Y + 1, 12, 12), StringAlignment.Near);
                    if (spot != null && spot.StartsWith("shop") && spot.Length == 5) ShopMarker(g, spot.Substring(4), r, x, s);
                    else if (spot == "tri" || spot == "armos" || spot == "wl") ItemMarker(g, spot, r, x, s);
                    else if (spot != null && spot.StartsWith("t_")) TradeMarker(g, spot.Substring(2), r, x, s);
                    else if (spot == "upgrade") UpgradeMarker(g, r, x);
                    else if (spot != null) Marker(g, Data.SpotOf(spot), r, x);
                    int sc = s;
                    // (owner 2026-12-27) left click: nothing there (dark); right click: what's there
                    Add(r, () => { bool v; S.OwX.TryGetValue(sc.ToString(), out v); S.OwX[sc.ToString()] = !v; Done(); }, () => PickSpot(sc),
                        Data.ScreenName(s) + (spot != null && Data.SpotOf(spot) != null ? ": " + SpotName(Data.SpotOf(spot)) :
                        spot != null && spot.StartsWith("t_") ? ": a trade" : ""));
                    hits.AddRange(later); later.Clear();            // (a shop's wares over its screen)
                }
            // (owner 2026-12-20) the start screen: a thin green circle; the box above the map's right end changes it
            // (click it, then the screen - any screen; right click: back to H8)
            var sr = new RectangleF((S.Start % 16) * cw, OY + (S.Start / 16) * ch, cw, ch);
            using (var gp = new Pen(Color.FromArgb(235, 60, 230, 90), 1.6f))
                g.DrawEllipse(gp, sr.X + 3, sr.Y + 2, sr.Width - 6, sr.Height - 4);
            var bx = new RectangleF(W - 168, OY - 22, 164, 18);
            Box(g, bx, pickStart ? Color.FromArgb(30, 70, 40) : Panel, Color.FromArgb(60, 230, 90), 1f);
            Text(g, pickStart ? "Click the start screen..." : "Start: " + Data.ScreenName(S.Start) + " (change)", f11,
                Color.FromArgb(120, 240, 140), bx);
            Add(bx, () => { pickStart = !pickStart; Done(); }, () => { S.Start = 119; pickStart = false; Done(); },
                "The start screen: click, then click its screen (right click: H8)");
            if (pickStart)
            {
                using (var tint = new SolidBrush(Color.FromArgb(40, 60, 230, 90)))
                    g.FillRectangle(tint, 0, OY, W, OH);
                for (int s = 0; s < 128; s++)
                {
                    int sc = s;
                    Add(new RectangleF((s % 16) * cw, OY + (s / 16) * ch, cw, ch),
                        () => { S.Start = sc; pickStart = false; Done(); }, () => { pickStart = false; Done(); },
                        "Start at " + Data.ScreenName(s));
                }
            }
        }
        bool pickStart;

        /// <summary>(owner 2026-12-19) Can the screen's entrance be checked with the items had (Data.Needs)?</summary>
        bool CanCheck(int s)
        {
            string need;
            if (!Data.Needs(S.OwQuest).TryGetValue(s, out need)) return true;
            var d = Data.Item(need);
            return d != null && S.Shown(d) > 0;
        }

        // (owner 2026-12-17) a shop's screen: its letter and up to three wares; a major ware click: bought (a check, the
        // inventory) - in every screen of that shop
        void ShopMarker(Graphics g, string letter, RectangleF cell, bool done, int screen)
        {
            var wares = new List<int>();
            for (int n = 0; n < 3; n++) if (S.ShopWares.ContainsKey(letter + "_" + n)) wares.Add(n);
            using (var b = new SolidBrush(Color.FromArgb(done ? 150 : 215, 16, 18, 26)))
                g.FillRectangle(b, cell.X + 2, cell.Y + 2, cell.Width - 4, cell.Height - 4);
            Text(g, letter, f11, Color.FromArgb(120, 200, 255), new RectangleF(cell.X + 3, cell.Y + 2, 12, 12), StringAlignment.Near);
            if (wares.Count == 0) { Text(g, "S", f16, Color.FromArgb(120, 200, 255), cell); return; }
            float w = Math.Min(19, (cell.Width - 6) / wares.Count), x0 = cell.X + (cell.Width - w * wares.Count) / 2;
            for (int i = 0; i < wares.Count; i++)
            {
                string slot = letter + "_" + wares[i], k = S.ShopWares[slot];
                bool bought; S.ShopBought.TryGetValue(slot, out bought);
                var r = new RectangleF(x0 + i * w, cell.Y + 13, w, cell.Height - 16);
                Pic(g, Data.FindPic(k), r);
                if (bought)
                    using (var p = new Pen(Green, 2.5f)) { g.DrawLine(p, r.X + 2, r.Y + r.Height / 2, r.X + w / 2.5f, r.Bottom - 3); g.DrawLine(p, r.X + w / 2.5f, r.Bottom - 3, r.Right - 1, r.Y + 3); }
                if (Data.IsMajor(k))
                {
                    string s2 = slot;
                    var h = Add(r, () => { bool v; S.ShopBought.TryGetValue(s2, out v); S.ShopBought[s2] = !v; Done(); },
                        () => { S.ShopBought.Remove(s2); Done(); }, "Shop " + letter + ": " + Data.FindName(k) + (bought ? " (bought)" : " - click when bought"));
                    hits.Remove(h); later.Add(h);
                }
            }
        }

        // the coast heart's screen (owner 2026-12-18): a click picks its item; then click: got it (lit, the inventory), right
        // click: seen, not grabbed (grey); middle click: pick again
        void Coast(Graphics g, RectangleF cell)
        {
            var r = new RectangleF(cell.X + cell.Width / 2 - 15, cell.Y + cell.Height / 2 - 14, 30, 28);
            if (S.Coast != null)
            {
                Box(g, r, Color.FromArgb(S.CoastGot ? 225 : 140, 16, 18, 26), S.CoastGot ? Green : Edge, 2);
                if (S.CoastGot) FindPic(g, S.Coast, Shrink(r, 3)); else Pic(g, Data.FindPic(S.Coast), Shrink(r, 3), false);
            }
            else Text(g, "C", f11, Color.FromArgb(200, 255, 255, 255), new RectangleF(cell.X + 2, cell.Y + 1, 12, 12), StringAlignment.Near);
            Action pick = () => PickFind("The coast's item", 0, S.Coast, v => { S.Coast = v; S.CoastGot = false; });
            var h = Add(cell, () => { if (S.Coast == null) pick(); else { S.CoastGot = true; Done(); } },
                () => { if (S.Coast == null) pick(); else { S.CoastGot = false; Done(); } },
                S.Coast == null ? "F16, the coast: click to pick its item" :
                "The coast: " + Data.FindName(S.Coast) + (S.CoastGot ? " (got)" : " (seen, not grabbed)") + ". Click: got it, right click: seen, middle click: change");
            h.Mid = pick;
        }

        // (owner 2026-12-18) a triforce cave (a triforce with how many it wants, and its item) or the Armos' item: click
        // the marker: got it (lit, the inventory), right click: seen (grey), middle click: pick again; no item yet: a click
        // picks it. Its screen's edge: what the screen holds.
        void ItemMarker(Graphics g, string spot, RectangleF cell, bool done, int screen)
        {
            string sk = screen.ToString(), it; S.OwItem.TryGetValue(sk, out it);
            bool got; S.OwGot.TryGetValue(sk, out got);
            int need; S.TriNeed.TryGetValue(sk, out need);
            var r = new RectangleF(cell.X + 3, cell.Y + 3, cell.Width - 6, cell.Height - 6);
            Box(g, r, Color.FromArgb(done ? 150 : 225, 16, 18, 26), got ? Green : Data.SpotOf(spot).Color, 2);
            var left = new RectangleF(r.X + 1, r.Y + 2, r.Width / 2 - 1, r.Height - 4);
            if (spot == "tri")
            {
                Pic(g, "triforce", left);
                Text(g, need.ToString(), f11, Color.Black, new RectangleF(left.X, left.Y + left.Height * 0.38f, left.Width, left.Height * 0.62f));
            }
            else if (spot == "wl") Pic(g, "ic_wl", left);
            else Text(g, "AR", f11, Data.SpotOf(spot).Color, left);
            var right = new RectangleF(r.X + r.Width / 2, r.Y + 3, r.Width / 2 - 2, r.Height - 6);
            if (it == null) Text(g, "?", f16, Dim, right);
            else if (got) FindPic(g, it, right);
            else Pic(g, Data.FindPic(it), right, false);
            Action pick = () => PickOwItem(spot, screen);
            var h = Add(r, () => { if (it == null) pick(); else { S.OwGot[sk] = true; Done(); } },
                () => { if (it == null) pick(); else { S.OwGot.Remove(sk); Done(); } },
                (spot == "tri" ? "Triforce cave (" + need + " triforces)" : spot == "wl" ? "Wood Sword or Letter cave" : "Armos item") + (it == null ? ": click to pick its item" :
                ": " + Data.FindName(it) + (got ? " (got)" : " (seen)") + ". Click: got it, right click: seen, middle click: change"));
            h.Mid = pick;
            hits.Remove(h); later.Add(h);
        }

        // (owner 2026-12-18) a trade on the map: what they want > their prize; click: traded (the wanted item leaves the
        // inventory, the prize lit and checked), right click: seen (the prize grey), middle click: pick again
        void TradeMarker(Graphics g, string want, RectangleF cell, bool done, int screen)
        {
            string gives; S.TradeGives.TryGetValue(want, out gives);
            bool traded; S.TradeDone.TryGetValue(want, out traded);
            var r = new RectangleF(cell.X + 3, cell.Y + 3, cell.Width - 6, cell.Height - 6);
            Box(g, r, Color.FromArgb(done ? 150 : 225, 16, 18, 26), traded ? Green : Color.FromArgb(255, 160, 60), 2);
            float w = (r.Width - 10) / 2;
            var wr = new RectangleF(r.X + 1, r.Y + 3, w, r.Height - 6);
            var gr = new RectangleF(r.Right - w - 1, r.Y + 3, w, r.Height - 6);
            Pic(g, want, wr, !traded);
            Text(g, ">", f13, Color.FromArgb(255, 160, 60), new RectangleF(wr.Right - 1, r.Y, 12, r.Height));
            if (gives == null) Text(g, "?", f16, Dim, gr);
            else if (traded) { FindPic(g, gives, gr); Check(g, gr); }
            else Pic(g, Data.FindPic(gives), gr, false);
            Action pick = () => PickTrade(screen, want);
            var h = Add(r, () => { if (gives == null) pick(); else { S.TradeDone[want] = true; Done(); } },
                () => { if (gives == null) pick(); else { S.TradeDone[want] = false; Done(); } },
                "Trade: " + Data.FindName(want) + (gives == null ? " for ? - click to pick the prize" : " for " + Data.FindName(gives) +
                (traded ? " (traded)" : " (seen)") + ". Click: traded, right click: seen, middle click: change"));
            h.Mid = pick;
            h.Removable = true;
            hits.Remove(h); later.Add(h);
            RemoveX(g, r, () =>
            {
                S.Ow.Remove(screen.ToString());
                S.TradeGives.Remove(want);
                S.TradeDone.Remove(want);
            });
        }

        void Check(Graphics g, RectangleF r)
        {
            using (var p = new Pen(Green, 2.5f)) { g.DrawLine(p, r.X + 1, r.Y + r.Height / 2, r.X + r.Width / 2.5f, r.Bottom - 2); g.DrawLine(p, r.X + r.Width / 2.5f, r.Bottom - 2, r.Right, r.Y + 2); }
        }

        /// <summary>A trade's screen: what they want (the trades not yet on the map), then their prize.</summary>
        void PickTrade(int screen, string cur)
        {
            string sk = screen.ToString();
            var picks = new List<Pick>();
            for (int t = 0; t < Data.Trades.GetLength(0); t++)
            {
                string want = Data.Trades[t, 0];
                int at = S.ScreenOf("t_" + want);
                if (at >= 0 && at != screen) continue;
                picks.Add(new Pick { Pic = want, Name = Data.Trades[t, 1] + ": they want the " + Data.FindName(want).ToLower(), Do = () =>
                {
                    S.Ow[sk] = "t_" + want; Done();
                    string gv; S.TradeGives.TryGetValue(want, out gv);
                    PickFind("Their prize for the " + Data.FindName(want).ToLower(), 0, gv,
                        v => { if (v == null) S.TradeGives.Remove(want); else S.TradeGives[want] = v; S.TradeDone[want] = false; });
                } });
            }
            var box = new PickBox("What they want", picks, false);
            box.Show();
        }

        // the enchanter woman on the map: her item, a check once enchanted (click), right click: not yet, middle: pick again
        void UpgradeMarker(Graphics g, RectangleF cell, bool done)
        {
            var r = new RectangleF(cell.X + 3, cell.Y + 3, cell.Width - 6, cell.Height - 6);
            Box(g, r, Color.FromArgb(done ? 150 : 225, 16, 18, 26), S.UpgradeBought ? Green : Color.FromArgb(255, 160, 60), 2);
            var left = new RectangleF(r.X + 1, r.Y + 2, r.Width / 2 - 1, r.Height - 4);
            var right = new RectangleF(r.X + r.Width / 2, r.Y + 3, r.Width / 2 - 2, r.Height - 6);
            Pic(g, "oldman", left);
            string upPic = null, upName = null;
            for (int i = 0; i < Data.Upgrades.GetLength(0); i++) if (Data.Upgrades[i, 0] == S.Upgrade) { upPic = Data.Upgrades[i, 1]; upName = Data.Upgrades[i, 2]; }
            if (upPic == null) Text(g, "?", f16, Dim, right);
            else { Pic(g, upPic, right); if (S.UpgradeBought) Check(g, right); }
            var h = Add(r, () => { if (S.Upgrade == null) PickUpgrade(); else { S.UpgradeBought = true; Done(); } },
                () => { if (S.Upgrade == null) PickUpgrade(); else { S.UpgradeBought = false; Done(); } },
                upName == null ? "The enchanter woman: click to pick what she enchants" : "The enchanter woman: " + upName +
                (S.UpgradeBought ? " (enchanted)" : "") + ". Click: enchanted, right click: not yet, middle click: change");
            h.Mid = PickUpgrade;
            h.Removable = true;
            hits.Remove(h); later.Add(h);
            RemoveX(g, r, () =>
            {
                foreach (var kv in new List<KeyValuePair<string, string>>(S.Ow)) if (kv.Value == "upgrade") S.Ow.Remove(kv.Key);
                S.Upgrade = null; S.UpgradeBought = false;
            });
        }

        void PickOwItem(string spot, int screen)
        {
            string sk = screen.ToString(), cur; S.OwItem.TryGetValue(sk, out cur);
            Action item = () => PickFind(spot == "tri" ? "The triforce cave's item" : spot == "wl" ? "The cave's item" : "The Armos item", 0, cur,
                v => { if (v == null) S.OwItem.Remove(sk); else S.OwItem[sk] = v; S.OwGot.Remove(sk); });
            if (spot != "tri") { item(); return; }
            var nums = new List<Pick>();
            for (int n = 0; n <= 8; n++) { int n2 = n; nums.Add(new Pick { Text = n.ToString(), Name = n + " triforces", Do = () => { S.TriNeed[sk] = n2; Done(); item(); } }); }
            new PickBox("Triforces it wants", nums, false).Show();
        }

        void Marker(Graphics g, Spot sp, RectangleF cell, bool done)
        {
            if (sp == null) return;
            var r = new RectangleF(cell.X + cell.Width / 2 - 15, cell.Y + cell.Height / 2 - 14, 30, 28);
            bool lvl = sp.Key[0] == 'L' && sp.Key.Length == 2;
            Color fill = lvl ? (S.Level(sp.Key[1] - '0') == 2 ? Color.FromArgb(40, 150, 60) : sp.Color) : Color.FromArgb(done ? 150 : 225, 16, 18, 26);
            Box(g, r, fill, lvl ? Color.Black : sp.Color, 2);
            if (lvl) Text(g, S.Name(sp.Key[1] - '0'), f22, Color.Black, r);
            else Pic(g, "ic_" + sp.Key, Shrink(r, 1));
        }

        // ---- a level's rooms: click seen / cleared, right click a mark; the tabs choose the level
        // (owner 2026-12-17) 8 x 8 rooms under LEVEL-N; thin doors between them (click in turn, right click: unknown);
        // a room: click seen / cleared, right click a mark, mouse wheel up its monsters, down its item
        const float BY = 642, BX = 8, RW = 46, RH = 28, DG = 6;
        void Board(Graphics g)
        {
            for (int lv = 1; lv <= 9; lv++)
            {
                var tr = new RectangleF(BX + (lv - 1) * 44, BY, 40, 22);
                bool cur = S.Cur == lv;
                Box(g, tr, cur ? Color.FromArgb(70, 60, 10) : Panel, cur ? Gold : Edge, cur ? 2 : 1);
                Text(g, S.Name(lv), f16, cur ? Color.White : Dim, tr);
                int l = lv;
                Add(tr, () => { S.Cur = l; Done(); }, null, "Show level " + lv + "'s rooms");
            }
            // (owner 2026-12-17) LEVEL-N as the HUD has it: a letter over each of the map's columns; (owner 2026-12-20)
            // the player's word (click it to type one): the dash and number always in their columns (six letters
            // with its first letter off to the left of the first column, as the game has it; four with a blank before
            // the dash)
            string word = string.IsNullOrEmpty(S.LevelWord) ? "LEVEL" : S.LevelWord;
            string before = (word.Length == 4 ? word + " " : word) + "-";
            if (before.Length == 7)
            {
                Text(g, before.Substring(0, 1), f22, Color.White, new RectangleF(BX + 2 - 15, BY + 24, 30, 26));
                before = before.Substring(1);
            }
            for (int i = 0; i < before.Length; i++)
                Text(g, before[i].ToString(), f22, Color.White, new RectangleF(BX + i * (RW + DG), BY + 24, RW, 26));
            Text(g, S.Name(S.Cur), f22, Color.White, new RectangleF(BX + 6 * (RW + DG), BY + 24, RW, 26));
            Add(new RectangleF(BX, BY + 24, 6 * (RW + DG), 26), () =>
            {
                string w = Prompt.Ask(FindForm(), "Level word", "The word in place of LEVEL (4 to 6 letters):", word);
                if (w == null) return;
                w = w.Trim().ToUpperInvariant();
                if (w.Length < 4 || w.Length > 6) return;
                foreach (char ch in w) if (ch < 'A' || ch > 'Z') return;
                S.LevelWord = w; Done();
            }, () => { S.LevelWord = "LEVEL"; Done(); }, "The level word: click to type yours (right click: LEVEL)");
            Text(g, "wheel up: monsters", f9, Dim, new RectangleF(BX + 7 * (RW + DG) - 70, BY + 24, RW + 70, 12), StringAlignment.Far);
            Text(g, "down: item", f9, Dim, new RectangleF(BX + 7 * (RW + DG) - 70, BY + 36, RW + 70, 12), StringAlignment.Far);
            float gy = BY + 52;
            var area = new RectangleF(BX - 3, gy - 3, 8 * (RW + DG) - DG + 6, 8 * (RH + DG) - DG + 6);
            Box(g, area, Color.FromArgb(10, 10, 14), Edge);
            Blockers(g);
            Box(g, new RectangleF(area.Right + 8, BY + 24, LW + 6, 8 * (RH + DG) + 28), Panel, Edge);
            LevelColumn(g, S.Cur, area.Right + 14, BY + 28);
            var doorHits = new List<Hit>();     // (owner 2026-12-30: over the rooms - their wider spots reach into both)
            for (int rm = 0; rm < 64; rm++)
            {
                int c = rm % 8, rw = rm / 8;
                var r = new RectangleF(BX + c * (RW + DG), gy + rw * (RH + DG), RW, RH);
                string key = S.Cur + "_" + rm;
                int st; S.Rooms.TryGetValue(key, out st);
                string ty, en, it; S.RoomType.TryGetValue(key, out ty); S.RoomEnemy.TryGetValue(key, out en); S.RoomItem.TryGetValue(key, out it);
                // (owner 2026-12-19) a room: a grey base with a light edge (seen dark, cleared light); none yet: dark,
                // a dim blue edge
                Color fill = st == 0 ? Color.FromArgb(8, 8, 12) : st == 2 ? RoomArt.LitBase : RoomArt.SeenBase;
                using (var b = new SolidBrush(fill)) g.FillRectangle(b, r);
                if (ty != null) Pic(g, "rt_" + ty, r);
                using (var p = new Pen(st == 0 ? Color.FromArgb(34, 38, 84) : st == 2 ? RoomArt.LitEdge : RoomArt.SeenEdge, st == 0 ? 1.5f : 2.5f))
                    g.DrawRectangle(p, r.X + 1.25f, r.Y + 1.25f, r.Width - 2.5f, r.Height - 2.5f);
                if (en != null) Pic(g, "en_" + en, new RectangleF(r.X + 2, r.Y + 2, 17, RH - 4));
                if (it != null) Pic(g, RoomItemPic(it), new RectangleF(r.Right - 18, r.Y + RH / 2 - 2, 16, RH / 2));
                string mk; S.RoomMark.TryGetValue(key, out mk);
                if (mk == "circle")                     // (owner 2026-12-22) middle click: a yellow circle on the square
                    using (var p = new Pen(Color.FromArgb(250, 215, 40), 3f))
                        g.DrawEllipse(p, r.X + r.Width / 2 - RH / 2 + 2, r.Y + 2, RH - 4, RH - 4);
                string k2 = key; int lv0 = S.Cur;
                string tipText = (ty == null ? "" : RoomArt.Name(ty) + ". ") + (en == null ? "" : EnemyName(en) + ". ") + (it == null ? "" : RoomItemName(it) + ".");
                var h = Add(r, () =>
                    {
                        int v; S.Rooms.TryGetValue(k2, out v);
                        if (v == 0)
                        {
                            bool first = true;
                            foreach (var kk in S.Rooms.Keys) if (kk.StartsWith(lv0 + "_")) { first = false; break; }
                            S.Rooms[k2] = 1;
                            if (first) S.RoomType[k2] = "entry";       // the level's first room: the way in
                        }
                        else S.Rooms[k2] = v == 1 ? 2 : 1;
                        Done();
                    },
                    () => PickRoomType(k2), tipText == "" ? null : tipText);
                h.Up = () => PickEnemy(k2);
                h.Down = () => PickRoomItem(k2);
                h.Mid = () => { string o; S.RoomMark.TryGetValue(k2, out o); if (o == "circle") S.RoomMark.Remove(k2); else S.RoomMark[k2] = "circle"; Done(); };
                // its doors: east and south
                if (c < 7) doorHits.Add(Door(g, "h" + key, new RectangleF(r.Right, r.Y + 3, DG, RH - 6), true));
                if (rw < 7) doorHits.Add(Door(g, "v" + key, new RectangleF(r.X + 3, r.Bottom, RW - 6, DG), false));
            }
            foreach (var dh in doorHits) { hits.Remove(dh); hits.Add(dh); }
        }

        // (owner 2026-12-17) what blocks each level: three boxes a level, three levels a row, above the notes
        static readonly string[,] BlockBy =
        {
            { "key", "key", "A key" }, { "bomb", "bomb", "Bombs" }, { "sword", "sword1", "A sword" }, { "ladder", "ladder", "The ladder" },
            { "recorder", "recorder", "The recorder" }, { "bow", "bow", "The bow" }, { "bait", "bait", "The bait" },
        };

        void Blockers(Graphics g)
        {
            float x0 = 486, y0 = 644;
            Box(g, new RectangleF(x0, y0, 506, 110), Panel, Edge);
            Text(g, "BLOCKERS", f11, Dim, new RectangleF(x0 + 6, y0 + 2, 100, 14), StringAlignment.Near);
            for (int lv = 1; lv <= 9; lv++)
            {
                float x = x0 + 10 + ((lv - 1) % 3) * 166, y = y0 + 18 + ((lv - 1) / 3) * 30;
                Text(g, S.Name(lv), f16, S.Level(lv) == 2 ? Green : Ink, new RectangleF(x, y, 18, 28));
                for (int n = 0; n < 3; n++)
                {
                    var r = new RectangleF(x + 22 + n * 34, y + 1, 30, 26);
                    string key = lv + "_" + n, b;
                    S.Blockers.TryGetValue(key, out b);
                    Box(g, r, Color.FromArgb(34, 36, 46), b != null ? Gold : Edge);
                    string pic = null, name = null;
                    for (int i = 0; i < BlockBy.GetLength(0); i++) if (BlockBy[i, 0] == b) { pic = BlockBy[i, 1]; name = BlockBy[i, 2]; }
                    Pic(g, pic, Shrink(r, 3));
                    string k2 = key; int l = lv;
                    Add(r, () =>
                    {
                        var picks = new List<Pick>();
                        for (int i = 0; i < BlockBy.GetLength(0); i++)
                        {
                            string v = BlockBy[i, 0];
                            picks.Add(new Pick { Pic = BlockBy[i, 1], Name = BlockBy[i, 2], Do = () => { S.Blockers[k2] = v; Done(); } });
                        }
                        var box = new PickBox("Level " + l + " is blocked by", picks);
                        box.Cleared = () => { S.Blockers.Remove(k2); Done(); };
                        box.Show();
                    }, () => { S.Blockers.Remove(k2); Done(); }, name == null ? "Level " + lv + ": what blocks it" : "Level " + lv + ": blocked by " + name.ToLower());
                }
            }
        }

        Hit Door(Graphics g, string key, RectangleF r, bool east)
        {
            int d; S.Doors.TryGetValue(key, out d);
            var c = r;
            // (owner 2026-12-17) open green, shutter light grey, a wall a long red line
            Color col = d == 1 ? Color.FromArgb(60, 210, 80) : d == 2 ? Gold : d == 3 ? Color.FromArgb(150, 150, 160) :
                d == 4 ? Color.FromArgb(205, 205, 215) : d == 5 ? Color.FromArgb(225, 40, 40) : d == 6 ? Color.FromArgb(170, 90, 230) : Color.Empty;
            if (d == 5) c = east ? new RectangleF(r.X, r.Y - 3, r.Width, r.Height + 6) : new RectangleF(r.X - 3, r.Y, r.Width + 6, r.Height);
            if (d != 0)
                using (var b = new SolidBrush(col))
                {
                    if (d == 3 || d == 6)       // (bombed or walked through: dashed)
                        for (int i = 0; i < 3; i++)
                            g.FillRectangle(b, east ? new RectangleF(c.X + 1, c.Y + i * c.Height / 3, c.Width - 2, c.Height / 3 - 2) : new RectangleF(c.X + i * c.Width / 3, c.Y + 1, c.Width / 3 - 2, c.Height - 2));
                    else g.FillRectangle(b, east ? new RectangleF(c.X + 1, c.Y, c.Width - 2, c.Height) : new RectangleF(c.X, c.Y + 1, c.Width, c.Height - 2));
                    if (d == 2) using (var k = new SolidBrush(Color.Black)) g.FillEllipse(k, c.X + c.Width / 2 - 1.5f, c.Y + c.Height / 2 - 1.5f, 3, 3);
                }
            string k2 = key;
            // (owner 2026-12-30) the spot to click a little thicker: 5 more each side across the gap, into the rooms
            var hit = east ? new RectangleF(c.X - 5, c.Y - 1, c.Width + 10, c.Height + 2)
                           : new RectangleF(c.X - 1, c.Y - 5, c.Width + 2, c.Height + 10);
            // (owner 2026-12-18) click: open on / off; right click: a wall on / off; middle click: a key door on / off;
            // the mouse wheel: the others in turn (locked - owner 2026-12-30 -, bombed, shutter, walk through)
            Action<int> flip = v => { int o; S.Doors.TryGetValue(k2, out o); if (o == v) S.Doors.Remove(k2); else S.Doors[k2] = v; Done(); };
            Action<int> turn = dir =>
            {
                int[] others = { 0, 2, 3, 4, 6 };
                int o; S.Doors.TryGetValue(k2, out o);
                int i = System.Array.IndexOf(others, o);
                int n = i < 0 ? (dir > 0 ? 1 : others.Length - 1) : (i + dir + others.Length) % others.Length;
                if (others[n] == 0) S.Doors.Remove(k2); else S.Doors[k2] = others[n];
                Done();
            };
            var hd = Add(hit, () => flip(1), () => flip(5), "Door: " + Data.DoorNames[d]);
            hd.Mid = () => flip(2);
            hd.Up = () => turn(1);
            hd.Down = () => turn(-1);
            return hd;
        }

        void PickRoomType(string room, string shot = null)
        {
            int lv = int.Parse(room.Split('_')[0]);
            var picks = new List<Pick>();
            for (int i = 0; i < RoomArt.Types.GetLength(0); i++)
            {
                string t = RoomArt.Types[i, 0];
                if ((t == "ganon" || t == "zelda") && lv != 9) continue;    // (owner 2026-12-22: Level 9's only)
                int left = -1;
                if (t.Length == 2 && t[0] == 's' && t != "sq")    // (owner 2026-12-18) a stairway number on two rooms at most
                {
                    int n = 0;
                    foreach (var kv in S.RoomType) if (kv.Value == t && kv.Key != room && kv.Key.StartsWith(lv + "_")) n++;
                    if (n >= 2) continue;
                    left = 2 - n;
                }
                picks.Add(new Pick { Pic = "rtp_" + t, Name = RoomArt.Types[i, 1], Left = left,
                    Do = () => { S.RoomType[room] = t; if (!S.Rooms.ContainsKey(room)) S.Rooms[room] = 1; Done(); } });
            }
            picks.Add(new Pick { Text = "X", Name = "Remove this room",
                Do = () => { S.Rooms.Remove(room); S.RoomType.Remove(room); S.RoomEnemy.Remove(room); S.RoomItem.Remove(room); S.RoomMark.Remove(room); Done(); } });
            var box = new PickBox("The room", picks, false);
            if (shot != null) { box.Snapshot(shot); return; }
            box.Show();
        }

        public void RoomShot(string path) { PickRoomType("1_27", path); }

        static string EnemyName(string k)
        {
            for (int i = 0; i < Data.Enemies.GetLength(0); i++) if (Data.Enemies[i, 0] == k) return Data.Enemies[i, 1];
            return k;
        }

        static string RoomItemPic(string k)
        {
            for (int i = 0; i < Data.RoomItems.GetLength(0); i++) if (Data.RoomItems[i, 0] == k) return Data.RoomItems[i, 1];
            return Data.FindPic(k);
        }

        static string RoomItemName(string k)
        {
            for (int i = 0; i < Data.RoomItems.GetLength(0); i++) if (Data.RoomItems[i, 0] == k) return Data.RoomItems[i, 2];
            return Data.FindName(k);
        }

        void PickEnemy(string room)
        {
            var picks = new List<Pick>();
            for (int i = 0; i < Data.Enemies.GetLength(0); i++)
            {
                string k = Data.Enemies[i, 0];
                picks.Add(new Pick { Pic = "en_" + k, Name = Data.Enemies[i, 1], Do = () => { S.RoomEnemy[room] = k; Done(); } });
            }
            var box = new PickBox("The room's monsters", picks);
            box.Cleared = () => { S.RoomEnemy.Remove(room); Done(); };
            box.Show();
        }

        void PickRoomItem(string room)
        {
            var picks = new List<Pick>();
            for (int i = 0; i < Data.RoomItems.GetLength(0); i++)
            {
                string k = Data.RoomItems[i, 0];
                picks.Add(new Pick { Pic = Data.RoomItems[i, 1], Name = Data.RoomItems[i, 2], Do = () => { S.RoomItem[room] = k; Done(); } });
            }
            for (int i = 0; i < Data.PoolItems.GetLength(0); i++)
            {
                string k = Data.PoolItems[i, 0];
                if (k == "heart") continue;
                picks.Add(new Pick { Pic = Data.PoolItems[i, 1], Name = Data.PoolItems[i, 2], Do = () => { S.RoomItem[room] = k; Done(); } });
            }
            var box = new PickBox("The room's item", picks);
            box.Cleared = () => { S.RoomItem.Remove(room); Done(); };
            box.Show();
        }

        void MarkPic(Graphics g, string mk, RectangleF r)
        {
            var c = Shrink(r, 3);
            switch (mk)
            {
                case "item": Pic(g, "rupee", c); break;
                case "oldman": Pic(g, "oldman", c); break;
                case "tri": Pic(g, "triforce", c); break;
                case "stair":
                    using (var p = new Pen(Ink, 2)) for (int i = 0; i < 3; i++) g.DrawLine(p, c.X + 4, c.Y + 4 + i * 6, c.Right - 4, c.Y + 4 + i * 6);
                    break;
                case "boss": Text(g, "B", f16, Color.FromArgb(255, 90, 90), r); break;
                case "door": Text(g, "IN", f11, Gold, r); break;
            }
        }

        // ---- pickers
        ContextMenuStrip menu;
        Point lastClick;

        void Show(ContextMenuStrip m)
        {
            if (menu != null) menu.Dispose();
            menu = m;
            m.ShowImageMargin = true;
            m.ImageScalingSize = new Size(24, 24);
            m.Show(this, lastClick);
        }

        ToolStripMenuItem Entry(string text, string pic, Action a)
        {
            var it = new ToolStripMenuItem(text, pic == null ? null : Images.Menu(pic));
            it.Click += (o, e) => { a(); Done(); };
            return it;
        }

        /// <summary>The major items left to place (a box's own item counts as left): level, its level (0 none:
        /// a map or compass then asks which level); cur, the box's item now.</summary>
        public void PickShot(string path) { PickFind("Level 1: a floor item", 1, null, v => { }, path); }

        void PickFind(string title, int level, string cur, Action<string> set, string shot = null)
        {
            var placed = S.Placed();
            if (cur != null) placed.Remove(cur);
            Func<string, int> used = key => { int n = 0; foreach (var k in placed) if (k == key) n++; return n; };
            var picks = new List<Pick>();
            Action<string> put = v => { set(v); Done(); };
            for (int i = 0; i < Data.PoolItems.GetLength(0); i++)
            {
                string key = Data.PoolItems[i, 0];
                int n = int.Parse(Data.PoolItems[i, 3]);
                if (key == "heart") n = S.HeartMode == "no" ? 1 : 9;
                if (key == "sword" && S.RpgOff) n = 3;              // (owner 2026-12-20: RPG off - the game's three swords)
                int left = n - used(key);
                if (left <= 0) continue;
                picks.Add(new Pick { Pic = Data.PoolItems[i, 1], Name = Data.PoolItems[i, 2] + (left > 1 ? " (" + left + " left)" : ""),
                    P = Data.Progressive(key), Left = Data.Progressive(key) || key == "heart" ? left : -1, Do = () => put(key) });
            }
            // maps and compasses: inside, the box's level's; full, anywhere - then which level
            if (S.MapMode == "inside" && level > 0 || S.MapMode == "full")
                foreach (var mc in new[] { "map", "comp" })
                {
                    string m = mc;
                    var free = new List<int>();
                    for (int lv = 1; lv <= 9; lv++)
                        if ((S.MapMode == "full" || lv == level) && used(m + lv) == 0) free.Add(lv);
                    if (free.Count == 0) continue;
                    string name = m == "map" ? "Map" : "Compass";
                    picks.Add(new Pick { Pic = m == "map" ? "map" : "compass", Name = S.MapMode == "full" ? name + " (which level next)" : "Level " + level + " " + name,
                        Left = S.MapMode == "full" ? free.Count : -1,
                        Do = () =>
                        {
                            if (S.MapMode != "full") { put(m + level); return; }
                            var nums = new List<Pick>();
                            foreach (int lv in free) { int l2 = lv; nums.Add(new Pick { Text = lv.ToString(), Name = "Level " + lv + " " + name, Do = () => put(m + l2) }); }
                            var nb = new PickBox(name + ": which level?", nums, false);
                            nb.Show();
                        } });
                }
            var box = new PickBox(title, picks);
            box.Cleared = () => put(null);
            if (shot != null) { box.Snapshot(shot); return; }
            box.Show();
        }

        void PickUpgrade()
        {
            var picks = new List<Pick>();
            for (int i = 0; i < Data.Upgrades.GetLength(0); i++)
            {
                string key = Data.Upgrades[i, 0];
                picks.Add(new Pick { Pic = Data.Upgrades[i, 1], Name = Data.Upgrades[i, 2], Do = () => { S.Upgrade = key; S.UpgradeBought = false; Done(); } });
            }
            var box = new PickBox("She enchants", picks);
            box.Cleared = () => { S.Upgrade = null; S.UpgradeBought = false; Done(); };
            box.Show();
        }

        // (owner 2026-12-18) what a screen holds: icons; a trade, a triforce cave, the wood sword / letter cave, the Armos
        // item, the enchanter woman then ask what (and a shop its wares)
        void PickSpot(int screen, string shot = null)
        {
            string sk = screen.ToString();
            var picks = new List<Pick>();
            foreach (var sp in Data.Spots)
            {
                string key = sp.Key;
                if (key == "armos" && Array.IndexOf(Data.ArmosScreens, screen) < 0) continue;
                if (key.StartsWith("road") || (key[0] == 'L' && key.Length == 2 && !S.Extra))  // (each any road once; a
                {                                                                      //  level once without extra entrances)
                    int at = S.ScreenOf(key);
                    if (at >= 0 && at != screen) continue;
                }
                picks.Add(new Pick { Pic = "ic_" + key, Name = SpotName(sp), Do = () =>
                {
                    if (key == "shop") { new ShopForm(this, S, screen).Show(FindForm()); return; }
                    if (key == "trade") { PickTrade(screen, null); return; }
                    // a level (extra entrances off), an any road, the enchanter woman: one screen only
                    if ((key[0] == 'L' && key.Length == 2 && !S.Extra) || key.StartsWith("road") || key == "upgrade")
                        foreach (var kv in new List<KeyValuePair<string, string>>(S.Ow)) if (kv.Value == key) S.Ow.Remove(kv.Key);
                    S.Ow[sk] = key;
                    if (key[0] == 'L' && key.Length == 2) S.Cur = key[1] - '0';   // (owner 2026-12-19: its rooms on the board)
                    Done();
                    if (key == "tri" || key == "armos" || key == "wl") PickOwItem(key, screen);
                    if (key == "upgrade" && S.Upgrade == null) PickUpgrade();
                } });
            }
            var box = new PickBox(Data.ScreenName(screen), picks);
            box.Cleared = () => { S.Ow.Remove(sk); Done(); };
            if (shot != null) { box.Snapshot(shot); return; }
            box.Show();
        }

        public void SpotShot(string path) { PickSpot(36, path); }

        // ---- the mouse
        Hit At(Point p)
        {
            var q = new PointF((p.X - ox) / k, (p.Y - oy) / k);
            for (int i = hits.Count - 1; i >= 0; i--) if (hits[i].R.Contains(q)) return hits[i];
            return null;
        }

        protected override void OnMouseDown(MouseEventArgs e)
        {
            base.OnMouseDown(e);
            lastClick = e.Location;
            Focus();
            var h = At(e.Location);
            if (h == null) return;
            if (e.Button == MouseButtons.Left && h.L != null) h.L();
            else if (e.Button == MouseButtons.Right && h.Rt != null) h.Rt();
            else if (e.Button == MouseButtons.Middle && h.Mid != null) h.Mid();
        }

        protected override void OnMouseWheel(MouseEventArgs e)
        {
            base.OnMouseWheel(e);
            var h = At(e.Location);
            if (h == null) return;
            if (e.Delta > 0 && h.Up != null) h.Up();
            else if (e.Delta < 0 && h.Down != null) h.Down();
        }

        protected override void OnMouseLeave(EventArgs e)
        {
            base.OnMouseLeave(e);
            mouseQ = new PointF(-1, -1);
            if (hotMarker != RectangleF.Empty) { hotMarker = RectangleF.Empty; Invalidate(); }
        }

        protected override void OnMouseMove(MouseEventArgs e)
        {
            base.OnMouseMove(e);
            mouseQ = new PointF((e.X - ox) / k, (e.Y - oy) / k);
            var h = At(e.Location);
            string t = h == null ? null : h.Tip;
            if (t != tipNow) { tipNow = t; tip.SetToolTip(this, t ?? ""); }
            // (a trade or the enchanter hovered or left: redrawn with or without its X)
            var hot = h != null && h.Removable ? h.R : RectangleF.Empty;
            if (h != null && !h.Removable && h.Tip == "Remove it from the map") hot = hotMarker;
            if (hot != hotMarker) { hotMarker = hot; Invalidate(); }
        }
    }
}
