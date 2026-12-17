using System;
using System.Drawing;
using System.Windows.Forms;

namespace Z1RPGTracker
{
    /// <summary>
    /// (owner 2026-12-17) A shop on the map: the four shops A-D, three wares each (click a ware box: the item; a
    /// letter: the shop this screen is); OK places it. The wares are each shop's, wherever it stands.
    /// </summary>
    class ShopForm : Form
    {
        const int PW = 150, PH = 92, Gap = 10, Top = 30;
        readonly TrackerView view;
        readonly State S;
        readonly int screen;
        string sel;
        static readonly string[] Letters = { "A", "B", "C", "D" };
        static readonly Color Bg = Color.FromArgb(22, 24, 32), Edge = Color.FromArgb(70, 75, 92), Gold = Color.FromArgb(240, 200, 40),
            Ink = Color.FromArgb(226, 228, 235);

        public ShopForm(TrackerView view, State s, int screen)
        {
            this.view = view; S = s; this.screen = screen;
            string cur; S.Ow.TryGetValue(screen.ToString(), out cur);
            sel = cur != null && cur.StartsWith("shop") ? cur.Substring(4) : "A";
            Text = "Shop at " + Data.ScreenName(screen);
            FormBorderStyle = FormBorderStyle.FixedToolWindow; StartPosition = FormStartPosition.Manual; ShowInTaskbar = false;
            BackColor = Bg; ForeColor = Ink; DoubleBuffered = true; TopMost = true; KeyPreview = true;
            ClientSize = new Size(4 * PW + 5 * Gap, Top + PH + 50);
            var p = Cursor.Position; var sc = Screen.FromPoint(p).WorkingArea;
            Location = new Point(Math.Max(sc.Left, Math.Min(p.X - Width / 2, sc.Right - Width)), Math.Max(sc.Top, Math.Min(p.Y - 20, sc.Bottom - Height)));
            var ok = new Button { Text = "OK: shop " + sel, Width = 130, Height = 28, FlatStyle = FlatStyle.Flat, BackColor = Color.FromArgb(44, 48, 60), ForeColor = Ink };
            ok.Location = new Point(ClientSize.Width / 2 - 140, Top + PH + 12);
            ok.Click += (o, e) => { Place(); Close(); };
            var cancel = new Button { Text = "Cancel", Width = 100, Height = 28, FlatStyle = FlatStyle.Flat, BackColor = Color.FromArgb(44, 48, 60), ForeColor = Ink };
            cancel.Location = new Point(ClientSize.Width / 2 + 10, Top + PH + 12);
            cancel.Click += (o, e) => Close();
            Controls.Add(ok); Controls.Add(cancel);
            OkButton = ok;
            KeyDown += (o, e) => { if (e.KeyCode == Keys.Escape) Close(); else if (e.KeyCode == Keys.Enter) { Place(); Close(); } };
        }

        readonly Button OkButton;

        /// <summary>A picture of it (the build's checks).</summary>
        public void Snapshot(string path)
        {
            Location = new Point(-20000, -20000);
            Show();
            Application.DoEvents();
            using (var b = new Bitmap(Width, Height))
            {
                DrawToBitmap(b, new Rectangle(0, 0, Width, Height));
                b.Save(path, System.Drawing.Imaging.ImageFormat.Png);
            }
            Hide();
        }

        void Place()
        {
            string k = "shop" + sel;
            S.Ow[screen.ToString()] = k;
            view.Touch();
        }

        Rectangle Panel(int i) { return new Rectangle(Gap + i * (PW + Gap), Top, PW, PH); }
        Rectangle Head(int i) { var p = Panel(i); return new Rectangle(p.X, p.Y, p.Width, 26); }
        Rectangle Ware(int i, int n) { var p = Panel(i); return new Rectangle(p.X + 8 + n * 46, p.Y + 34, 42, 46); }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(Bg);
            using (var f = new Font("Segoe UI", 9f))
            using (var b = new SolidBrush(Color.FromArgb(140, 145, 165)))
                g.DrawString("Click a letter for the shop on " + Data.ScreenName(screen) + "; click a box for its ware.", f, b, Gap, 8);
            using (var big = new Font("Segoe UI", 13f, FontStyle.Bold))
            using (var small = new Font("Segoe UI", 7.5f, FontStyle.Bold))
                for (int i = 0; i < 4; i++)
                {
                    var p = Panel(i);
                    bool on = Letters[i] == sel;
                    using (var pb = new SolidBrush(Color.FromArgb(30, 33, 44))) g.FillRectangle(pb, p);
                    using (var pen = new Pen(on ? Gold : Edge, on ? 2.5f : 1)) g.DrawRectangle(pen, p);
                    var h = Head(i);
                    using (var hb = new SolidBrush(on ? Color.FromArgb(90, 75, 10) : Color.FromArgb(40, 43, 56))) g.FillRectangle(hb, h);
                    using (var tb = new SolidBrush(on ? Color.White : Ink))
                    using (var sf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center })
                        g.DrawString(Letters[i], big, tb, h, sf);
                    for (int n = 0; n < 3; n++)
                    {
                        var w = Ware(i, n);
                        string k; S.ShopWares.TryGetValue(Letters[i] + "_" + n, out k);
                        using (var wb = new SolidBrush(Color.FromArgb(20, 22, 30))) g.FillRectangle(wb, w);
                        using (var pen = new Pen(k != null ? Gold : Edge)) g.DrawRectangle(pen, w);
                        if (k != null) Images.Draw(g, Images.Get(Data.FindPic(k)), new RectangleF(w.X + 5, w.Y + 5, w.Width - 10, w.Height - 10));
                    }
                }
        }

        protected override void OnMouseDown(MouseEventArgs e)
        {
            for (int i = 0; i < 4; i++)
            {
                if (Head(i).Contains(e.Location) || (Panel(i).Contains(e.Location) && e.Location.Y < Panel(i).Y + 32))
                { sel = Letters[i]; OkButton.Text = "OK: shop " + sel; Invalidate(); return; }
                for (int n = 0; n < 3; n++)
                    if (Ware(i, n).Contains(e.Location))
                    {
                        string slot = Letters[i] + "_" + n;
                        sel = Letters[i]; OkButton.Text = "OK: shop " + sel;
                        if (e.Button == MouseButtons.Right) { S.ShopWares.Remove(slot); S.ShopBought.Remove(slot); view.Touch(); Invalidate(); return; }
                        view.PickWare(slot, () => { Invalidate(); });
                        Invalidate();
                        return;
                    }
            }
        }
    }
}
