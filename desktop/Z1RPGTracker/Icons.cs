using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;

namespace Z1RPGTracker
{
    /// <summary>(owner 2026-12-18) The overworld screens' icons, drawn here ("ic_KEY", 32 x 32): the picker's and the
    /// map's. Levels a big number in a gold box, the any roads in a purple one, the secrets on the levels' gold, the
    /// hints on the roads' purple.</summary>
    static class Icons
    {
        public static readonly Color LvGold = Color.FromArgb(240, 220, 40), Road = Color.FromArgb(170, 110, 240),
            ShopBlue = Color.FromArgb(120, 200, 255);

        public static Bitmap Make(string name)
        {
            string k = name.Substring(3);
            var b = new Bitmap(32, 32, PixelFormat.Format32bppArgb);
            using (var g = Graphics.FromImage(b))
            {
                g.SmoothingMode = SmoothingMode.AntiAlias;
                g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
                if (k.Length == 2 && k[0] == 'L') Boxed(g, LvGold, k.Substring(1), Color.Black, 26);
                else if (k.StartsWith("road")) Boxed(g, Road, k.Substring(4), Color.White, 26);
                else switch (k)
                {
                    case "sec1": Boxed(g, LvGold, "\u00A2", Color.Black, 26); break;
                    case "sec2": Boxed(g, LvGold, "", Color.Black, 26); Img(g, "rupee", new RectangleF(7, 4, 18, 24)); break;
                    case "sec3": Boxed(g, LvGold, "$", Color.Black, 26); break;
                    case "secq": Boxed(g, LvGold, "?", Color.Black, 26); break;
                    case "hint": Boxed(g, Road, "?", Color.White, 26); break;
                    case "shop": Boxed(g, ShopBlue, "S", Color.Black, 24); break;
                    case "armos": Boxed(g, Color.FromArgb(150, 150, 160), "AR", Color.Black, 15); break;
                    case "door":
                        using (var f = new SolidBrush(Color.FromArgb(60, 40, 24))) g.FillRectangle(f, 6, 2, 20, 29);
                        using (var f = new SolidBrush(Color.FromArgb(160, 100, 50))) g.FillRectangle(f, 9, 5, 14, 26);
                        using (var p = new Pen(Color.FromArgb(110, 66, 30), 1.5f)) { g.DrawLine(p, 16, 5, 16, 31); g.DrawLine(p, 9, 17, 23, 17); }
                        using (var f = new SolidBrush(Color.FromArgb(240, 210, 60))) g.FillEllipse(f, 18.5f, 17, 3.5f, 3.5f);
                        break;
                    case "money":                       // a die
                        using (var path = Round(new RectangleF(3, 3, 26, 26), 6))
                        {
                            using (var f = new SolidBrush(Color.FromArgb(245, 245, 245))) g.FillPath(f, path);
                            using (var p = new Pen(Color.FromArgb(40, 40, 40), 1.5f)) g.DrawPath(p, path);
                        }
                        using (var f = new SolidBrush(Color.FromArgb(200, 30, 30)))
                            foreach (var pt in new[] { new PointF(10, 10), new PointF(22, 10), new PointF(16, 16), new PointF(10, 22), new PointF(22, 22) })
                                g.FillEllipse(f, pt.X - 2.5f, pt.Y - 2.5f, 5, 5);
                        break;
                    case "trade":                       // two curved arrows making a circle
                        using (var p = new Pen(Color.FromArgb(255, 160, 60), 3.5f))
                        {
                            g.DrawArc(p, 5, 5, 22, 22, 200, 130);
                            g.DrawArc(p, 5, 5, 22, 22, 20, 130);
                        }
                        using (var f = new SolidBrush(Color.FromArgb(255, 160, 60)))
                        {
                            g.FillPolygon(f, new[] { new PointF(23, 3), new PointF(30, 11), new PointF(20, 12) });
                            g.FillPolygon(f, new[] { new PointF(9, 29), new PointF(2, 21), new PointF(12, 20) });
                        }
                        break;
                    case "tri":
                        using (var f = new SolidBrush(Color.FromArgb(240, 170, 30)))
                            g.FillPolygon(f, new[] { new PointF(16, 1), new PointF(31, 30), new PointF(1, 30) });
                        Txt(g, "?", Color.Black, 20, new RectangleF(0, 9, 32, 23));
                        break;
                    case "potion": Img(g, "potion2", new RectangleF(4, 1, 24, 30)); break;
                    case "wl":                          // the wood sword and the letter: which one is it?
                        Img(g, "sword1", new RectangleF(-3, 0, 20, 32));
                        Img(g, "letter", new RectangleF(11, 3, 22, 26));
                        break;
                    case "upgrade": Img(g, "oldman", new RectangleF(1, 1, 30, 30)); break;
                    case "take": Img(g, "heart", new RectangleF(3, 3, 26, 26)); break;
                }
            }
            return b;
        }

        static void Boxed(Graphics g, Color c, string s, Color ink, float size)
        {
            using (var path = Round(new RectangleF(1, 1, 30, 30), 5))
            {
                using (var f = new SolidBrush(c)) g.FillPath(f, path);
                using (var p = new Pen(Color.FromArgb(20, 20, 26), 1.5f)) g.DrawPath(p, path);
            }
            if (s != "") Txt(g, s, ink, size, new RectangleF(0, 0, 32, 32));
        }

        static void Txt(Graphics g, string s, Color c, float size, RectangleF r)
        {
            using (var f = new Font("Segoe UI", size, FontStyle.Bold, GraphicsUnit.Pixel))
            using (var b = new SolidBrush(c))
            using (var sf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center })
                g.DrawString(s, f, b, new RectangleF(r.X, r.Y + 1, r.Width, r.Height), sf);
        }

        static void Img(Graphics g, string n, RectangleF r)
        {
            var sm = g.SmoothingMode;
            Images.Draw(g, Images.Get(n), r);
            g.SmoothingMode = sm;
        }

        static GraphicsPath Round(RectangleF r, float d)
        {
            var p = new GraphicsPath();
            p.AddArc(r.X, r.Y, d, d, 180, 90); p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
            p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90); p.AddArc(r.X, r.Bottom - d, d, d, 90, 90);
            p.CloseFigure();
            return p;
        }
    }
}
