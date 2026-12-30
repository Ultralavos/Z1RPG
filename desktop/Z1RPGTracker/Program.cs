using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Windows.Forms;

namespace Z1RPGTracker
{
    static class Program
    {
        /// <summary>
        /// Z1RPGTracker.exe: the tracker. Z1RPGTracker.exe --shot FILE.png [demo] [WIDTHxHEIGHT]: a picture of it (the
        /// build's checks; "demo" a run with things marked), nothing kept.
        /// </summary>
        [STAThread]
        static int Main(string[] args)
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            if (args.Length >= 2 && args[0] == "--shot")
            {
                Application.SetUnhandledExceptionMode(UnhandledExceptionMode.ThrowException);
                try { return Shot(args); }
                catch (Exception e) { Console.Error.WriteLine(e); System.IO.File.WriteAllText("shot-error.txt", e.ToString()); return 1; }
            }
            Application.ThreadException += (o, e) =>
            {
                try { System.IO.Directory.CreateDirectory(State.Folder); System.IO.File.AppendAllText(System.IO.Path.Combine(State.Folder, "error.log"), DateTime.Now + " " + e.Exception + "\r\n"); } catch (Exception) { }
            };
            Application.Run(new MainForm(State.Load()));
            return 0;
        }

        static int Shot(string[] args)
        {
            var s = Array.IndexOf(args, "demo") >= 0 ? Demo() : new State();
            if (Array.IndexOf(args, "hidden") >= 0)
            {
                string[] b = new string[10];
                for (int c = 1; c <= 9; c++) b[c] = s.Kinds(c);
                s.Hidden = true; s.MapMode = "inside";
                for (int c = 1; c <= 9; c++) s.Repack(c, b[c]);
                string k2 = s.Kinds(2); s.Assign["2"] = 5; s.Repack(2, k2);
                s.HidKinds["3_2"] = "F"; s.HidKinds["4_1"] = "S";
            }
            if (Array.IndexOf(args, "modes") >= 0)
            {
                s.HeartMode = "inside"; s.MapMode = "full"; s.LevelItems.Clear();
                s.LevelItems["1_0"] = "bow"; s.LevelItems["1_1"] = "candle"; s.LevelItems["1_2"] = "map3"; s.LevelItems["1_3"] = "comp1";
                s.LevelItems["2_0"] = "sword"; s.LevelItems["2_1"] = "heart"; s.LevelItems["9_0"] = "map9";
                s.LevelSeen["1_1"] = true;          // (the demo: a seen, not taken box)
            }
            int w = 1000, h = 1014;
            foreach (var a in args)
            {
                var p = a.Split('x');
                int pw, ph;
                if (p.Length == 2 && int.TryParse(p[0], out pw) && int.TryParse(p[1], out ph)) { w = pw; h = ph; }
            }
            using (var f = new MainForm(s))
            {
                if (Array.IndexOf(args, "pick") >= 0) { f.Show(); f.View.PickShot(args[1]); f.Hide(); return 0; }
                if (Array.IndexOf(args, "spots") >= 0) { f.Show(); f.View.SpotShot(args[1]); f.Hide(); return 0; }
                if (Array.IndexOf(args, "rooms") >= 0) { f.Show(); f.View.RoomShot(args[1]); f.Hide(); return 0; }
                if (Array.IndexOf(args, "shop") >= 0) { f.Show(); new ShopForm(f.View, s, 13).Snapshot(args[1]); f.Hide(); return 0; }
                f.StartPosition = FormStartPosition.Manual; f.Location = new Point(-20000, -20000);
                f.ClientSize = new Size(w, h);
                f.Show();
                Application.DoEvents();
                using (var b = new Bitmap(f.Width, f.Height))
                {
                    f.DrawToBitmap(b, new Rectangle(0, 0, f.Width, f.Height));
                    b.Save(args[1], ImageFormat.Png);
                }
                f.Hide();
            }
            return 0;
        }

        /// <summary>A run part way through, for the build's pictures (never saved).</summary>
        static State Demo()
        {
            var s = new State();
            s.Items["sword"] = 3; s.Items["boom"] = 1; s.Items["bow"] = 1; s.Items["arrow"] = 1; s.Items["candle"] = 1;
            s.Items["raft"] = 1; s.Items["ring"] = 1; s.Items["icerod"] = 1; s.Items["broom"] = 1; s.Items["book"] = 1;
            s.Hearts = 7; s.Horseshoe = true;
            s.Tri.AddRange(new[] { 1, 2, 4 }); s.Maps.AddRange(new[] { 1, 2, 8 }); s.Compasses.AddRange(new[] { 1, 3 });
            s.LevelState["1"] = 2; s.LevelState["2"] = 2; s.LevelState["4"] = 2;
            s.LevelItems["1_0"] = "heart"; s.LevelItems["1_1"] = "bow"; s.LevelItems["1_2"] = "candle"; s.LevelItems["2_0"] = "heart";
            s.LevelItems["2_1"] = "sword"; s.LevelItems["3_1"] = "raft"; s.LevelItems["4_1"] = "arrow"; s.LevelItems["8_1"] = "ladder";
            s.Ow["5"] = "L1"; s.Ow["86"] = "L2"; s.Ow["33"] = "L3"; s.Ow["3"] = "L4"; s.Ow["119"] = "L6";
            s.Ow["44"] = "tri"; s.TriNeed["44"] = 4; s.OwItem["44"] = "bow"; s.Ow["36"] = "armos"; s.OwItem["36"] = "bracelet"; s.OwGot["36"] = true;
            s.Extra = true; s.Ow["28"] = "L4";                                 // (extra entrances: Level 4 at B13 too)
            s.Ow["100"] = "t_broom"; s.Ow["10"] = "t_pineapple"; s.Ow["117"] = "upgrade"; s.Ow["4"] = "wl"; s.OwItem["4"] = "sword";
            s.Ow["13"] = "shopA"; s.ShopWares["A_0"] = "mpot"; s.ShopWares["A_1"] = "bombs"; s.ShopWares["A_2"] = "book"; s.ShopBought["A_2"] = true;
            s.ShopWares["C_0"] = "skey"; s.ShopWares["C_1"] = "bow"; s.ShopWares["C_2"] = "pheart"; s.Ow["116"] = "shopC"; s.Ow["120"] = "hint"; s.Ow["113"] = "sec3"; s.Ow["22"] = "take"; s.Ow["16"] = "road1"; s.Ow["1"] = "door"; s.Ow["7"] = "money"; s.Ow["11"] = "sec1"; s.Ow["12"] = "potion"; s.Ow["14"] = "secq"; s.Ow["15"] = "road3";
            s.OwX["113"] = true; s.OwX["22"] = true; s.OwX["70"] = true; s.OwX["71"] = true;
            s.TradeGives["broom"] = "firerod"; s.TradeDone["broom"] = true; s.TradeGives["hibiscus"] = "map";
            s.Upgrade = "raft"; s.UpgradeBought = true; s.Coast = "ladder";
            int[] rooms = { 59, 58, 57, 51, 50, 49, 43, 42, 44, 35, 36 };
            foreach (var r in rooms) s.Rooms["1_" + r] = 1;
            s.Rooms["1_27"] = 1; s.Rooms["1_28"] = 1; s.Rooms["1_50"] = 2; s.Rooms["1_42"] = 2;
            s.RoomType["1_59"] = "entry"; s.RoomType["1_49"] = "s1"; s.RoomType["1_44"] = "s1"; s.RoomType["1_51"] = "hmoat"; s.RoomType["1_43"] = "push";
            s.RoomType["1_57"] = "vchute"; s.RoomType["1_35"] = "chevy"; s.RoomType["1_36"] = "sitem"; s.Rooms["1_59"] = 1;
            s.RoomType["1_27"] = "sq"; s.RoomMark["1_44"] = "circle";      // (owner 2026-12-22)
            s.RoomEnemy["1_58"] = "stalfos"; s.RoomEnemy["1_50"] = "keese"; s.RoomEnemy["1_42"] = "goriya_r"; s.RoomEnemy["1_28"] = "aquamentus";
            s.RoomEnemy["1_35"] = "gel"; s.RoomItem["1_58"] = "key"; s.RoomItem["1_42"] = "boom"; s.RoomItem["1_36"] = "compass"; s.RoomItem["1_28"] = "heart";
            s.Doors["v1_51"] = 1; s.Doors["h1_58"] = 2; s.Doors["h1_57"] = 1; s.Doors["v1_43"] = 3; s.Doors["h1_42"] = 4; s.Doors["v1_35"] = 5; s.Doors["h1_50"] = 6;
            s.Blockers["3_0"] = "ladder"; s.Blockers["5_0"] = "recorder"; s.Blockers["7_0"] = "bait"; s.Blockers["7_1"] = "key";
            s.Notes = "Shop A (A14): book 161.\r\nHint: no recorder in level 1.";
            s.TimerMs = 1000L * (53 * 60 + 18);
            return s;
        }
    }
}
