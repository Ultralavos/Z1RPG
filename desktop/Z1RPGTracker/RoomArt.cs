using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;

namespace Z1RPGTracker
{
    /// <summary>(owner 2026-12-18) The dungeon room types' pictures, drawn here: a room is 12 x 7 tiles, 4 pixels a tile
    /// (48 x 28, the board's room). "rt_TYPE" with its floor clear (the board's room colour shows through), "rtp_TYPE"
    /// with a floor (the picker).</summary>
    static class RoomArt
    {
        // the types, in the picker's order: the way in, the room looks, the stairs 1-8, the item stairs
        public static readonly string[,] Types =
        {
            { "entry", "The way in" }, { "plain", "Plain room" }, { "push", "Possible push block (two blocks)" },
            { "vmoat", "Vertical moat" }, { "hmoat", "Horizontal moat" }, { "dmoat", "Double moat" }, { "tmoat", "T moat" },
            { "circle", "Circle moat" }, { "lava", "Lava moat" }, { "chevy", "Chevy moat" }, { "hchute", "Horizontal chute" }, { "vchute", "Vertical chute" },
            { "oldman", "Old man room" }, { "mugger", "Mugger" }, { "baitblock", "Bait block (hungry Goriya)" },
            { "sq", "Possible stairs" }, { "s1", "Stairs 1" }, { "s2", "Stairs 2" }, { "s3", "Stairs 3" }, { "s4", "Stairs 4" },
            { "s5", "Stairs 5" }, { "s6", "Stairs 6" }, { "s7", "Stairs 7" }, { "s8", "Stairs 8" }, { "sitem", "Item stairs" },
            { "ganon", "Ganon's room (Level 9)" }, { "zelda", "Zelda's room (Level 9)" },   // (owner 2026-12-22)
        };

        public static string Name(string t)
        {
            for (int i = 0; i < Types.GetLength(0); i++) if (Types[i, 0] == t) return Types[i, 1];
            return t;
        }

        // each stairway number its own colour
        public static readonly Color[] Stair =
        {
            Color.FromArgb(230, 50, 50), Color.FromArgb(245, 140, 20), Color.FromArgb(240, 210, 30), Color.FromArgb(60, 190, 70),
            Color.FromArgb(30, 200, 210), Color.FromArgb(70, 110, 245), Color.FromArgb(180, 80, 230), Color.FromArgb(240, 110, 180),
        };

        // (owner 2026-12-19) the board's rooms: a grey base and a light edge, seen (dark) and cleared (light)
        public static readonly Color SeenBase = Color.FromArgb(84, 84, 88), SeenEdge = Color.FromArgb(165, 165, 170),
            LitBase = Color.FromArgb(150, 150, 154), LitEdge = Color.FromArgb(228, 228, 232);

        static readonly Color Block = Color.FromArgb(34, 52, 100), BlockHi = Color.FromArgb(90, 120, 190),
            Water = Color.FromArgb(28, 90, 225), Lava = Color.FromArgb(235, 90, 20), Floor = Color.FromArgb(150, 150, 154),
            Arrow = Color.FromArgb(40, 225, 70);

        // the rooms' squares as the game lays them out (zora's FLOORS: ~ water, B a block), 12 x 7
        static readonly System.Collections.Generic.Dictionary<string, string[]> Grids = new System.Collections.Generic.Dictionary<string, string[]>
        {
            { "push", new[] { "............", "............", "............", "....B..B....", "............", "............", "............" } },
            { "vmoat", new[] { "........~...", "........~...", "........~...", "........~...", "........~...", "........~...", "........~..." } },
            { "hmoat", new[] { "............", "............", "~~~~~~~~~~~~", "............", "............", "............", "............" } },
            { "dmoat", new[] { "............", "~~~~~~~~~~~~", "............", "............", "............", "~~~~~~~~~~~~", "............" } },
            { "tmoat", new[] { "............", ".~~~~~~~~~~.", ".~~~~~~~~~~.", ".~~......~~.", ".~~......~~.", ".~~~~..~~~~.", ".~~~~..~~~~." } },
            { "lava", new[] { ".~~.........", ".~~~~~~~~~~.", ".~~~~~~~~~~.", ".~.......~~.", ".~~......~~.", ".~~......~~.", ".~~......~~." } },
            { "circle", new[] { "............", ".~~~~~~~~~~.", ".~........~.", ".~........~.", ".~........~.", ".~~~~~~~~~~.", "............" } },
            { "chevy", new[] { "~~~~~..~~~~~", "~...~~~~...~", "~.~~~..~~~.~", "..~......~..", "~.~~~..~~~.~", "~...~~~~...~", "~~~~~..~~~~~" } },
            { "hchute", new[] { "............", "............", "BBBBBBBBBBBB", "............", "BBBBBBBBBBBB", "............", "............" } },
            { "vchute", new[] { "....B..B....", "....B..B....", "....B..B....", "....B..B....", "....B..B....", "....B..B....", "....B..B...." } },
        };

        public static Bitmap Make(string name)
        {
            bool floor = name.StartsWith("rtp_");
            string t = name.Substring(floor ? 4 : 3);
            var b = new Bitmap(48, 28, PixelFormat.Format32bppArgb);
            using (var g = Graphics.FromImage(b))
            {
                if (floor && t != "entry") using (var f = new SolidBrush(Floor)) g.FillRectangle(f, 0, 0, 48, 28);
                if (floor && t == "entry") using (var f = new SolidBrush(SeenBase)) g.FillRectangle(f, 0, 0, 48, 28);
                switch (t)
                {
                    case "entry":
                        using (var br = new SolidBrush(Arrow))
                        {
                            g.FillRectangle(br, 21, 15, 6, 13);                                  // the shaft, from the room below
                            g.FillPolygon(br, new[] { new PointF(13, 16), new PointF(24, 5), new PointF(35, 16) });
                        }
                        break;
                    case "plain": break;
                    case "oldman": case "mugger": case "baitblock":      // (owner 2026-12-19) the people's rooms
                        using (var fl = new SolidBrush(Lava)) { g.FillRectangle(fl, 9, 12, 5, 7); g.FillRectangle(fl, 34, 12, 5, 7); }
                        if (t == "baitblock")
                        {
                            Images.Draw(g, Images.Get("en_goriya_r"), new RectangleF(15, 2, 18, 16));
                            Images.Draw(g, Images.Get("bait"), new RectangleF(19, 18, 10, 10));
                        }
                        else Images.Draw(g, Images.Get("oldman"), new RectangleF(15, 3, 18, 20));
                        if (t == "mugger") Num(g, "$", 36, 4, Color.FromArgb(230, 40, 40));
                        break;
                    case "push": case "vmoat": case "hmoat": case "dmoat": case "tmoat": case "circle":
                    case "lava": case "chevy": case "hchute": case "vchute":
                        var rows = Grids[t];
                        for (int y = 0; y < 7; y++)
                            for (int x = 0; x < 12; x++)
                                if (rows[y][x] == 'B') Blk(g, x, y);
                                else if (rows[y][x] == '~') Wet(g, t == "lava" ? Lava : Water, x, y, 1, 1);
                        break;
                    case "sq":                  // (owner 2026-12-22) a room that may be a stair room: a grey ?
                        using (var br = new SolidBrush(Color.FromArgb(96, 98, 110))) g.FillRectangle(br, 3, 2, 42, 24);
                        using (var p = new Pen(Color.FromArgb(20, 20, 26))) g.DrawRectangle(p, 3, 2, 41, 23);
                        Num(g, "?", 17, 1, Color.White);
                        break;
                    case "ganon":               // (owner 2026-12-22, Level 9) Ganon's room and Zelda's
                        Images.Draw(g, Images.Get("en_ganon"), new RectangleF(13, 2, 22, 24));
                        break;
                    case "zelda":
                        using (var br = new SolidBrush(Color.FromArgb(235, 120, 180))) g.FillEllipse(br, 12, 2, 24, 24);
                        Num(g, "Z", 16, 1, Color.White);
                        break;
                    case "sitem":
                        Steps(g, 4, 5, Color.FromArgb(230, 230, 240));
                        Num(g, "I", 22, 1, Color.FromArgb(60, 62, 70));
                        break;
                    default:
                        if (t.Length == 2 && t[0] == 's')
                        {
                            int n = t[1] - '1';
                            using (var br = new SolidBrush(Stair[n])) g.FillRectangle(br, 3, 2, 42, 24);
                            using (var p = new Pen(Color.FromArgb(20, 20, 26))) g.DrawRectangle(p, 3, 2, 41, 23);
                            Num(g, t.Substring(1), 17, 1, n == 2 || n == 4 ? Color.Black : Color.White);
                        }
                        break;
                }
            }
            return b;
        }

        static void Blk(Graphics g, int x, int y)
        {
            using (var b = new SolidBrush(Block)) g.FillRectangle(b, x * 4, y * 4, 4, 4);
            using (var h = new SolidBrush(BlockHi)) { g.FillRectangle(h, x * 4, y * 4, 4, 1); g.FillRectangle(h, x * 4, y * 4, 1, 4); }
        }

        static void Wet(Graphics g, Color c, int x, int y, int w, int h)
        {
            using (var b = new SolidBrush(c)) g.FillRectangle(b, x * 4, y * 4, w * 4, h * 4);
        }

        static void Steps(Graphics g, int x, int y, Color c)
        {
            using (var b = new SolidBrush(c))
                for (int i = 0; i < 4; i++) g.FillRectangle(b, x + i * 3, y + i * 4, 15 - i * 3, 3);
            using (var b = new SolidBrush(Color.FromArgb(60, 60, 70))) g.FillRectangle(b, x, y + 16, 15, 3);
        }

        static void Num(Graphics g, string s, float x, float y, Color c)
        {
            g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
            g.SmoothingMode = SmoothingMode.AntiAlias;
            using (var f = new Font("Segoe UI", 20f, FontStyle.Bold, GraphicsUnit.Pixel))
            using (var b = new SolidBrush(c)) g.DrawString(s, f, b, x, y - 3);
        }
    }
}
