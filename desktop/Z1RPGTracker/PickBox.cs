using System;
using System.Collections.Generic;
using System.Drawing;
using System.Windows.Forms;

namespace Z1RPGTracker
{
    /// <summary>A choice in a PickBox: a picture (or text), its name, a small P (progressive) and how many are left.</summary>
    class Pick
    {
        public string Pic, Text, Name;
        public bool P;
        public int Left = -1;
        public Action Do;
    }

    /// <summary>A small box of pictures to choose from, at the mouse; a click picks, clicking away closes it.</summary>
    class PickBox : Form
    {
        const int C = 40, Cols = 8, Head = 22;
        readonly List<Pick> picks;
        readonly string title;
        readonly ToolTip tip = new ToolTip();
        int hover = -1;
        static readonly Color Bg = Color.FromArgb(22, 24, 32), Edge = Color.FromArgb(90, 96, 120), Ink = Color.FromArgb(226, 228, 235);

        public PickBox(string title, List<Pick> picks, bool clear = true)
        {
            this.title = title;
            this.picks = new List<Pick>(picks);
            if (clear) this.picks.Add(new Pick { Text = "Clear", Name = "Clear this box", Do = null });
            FormBorderStyle = FormBorderStyle.None; ShowInTaskbar = false; StartPosition = FormStartPosition.Manual;
            KeyPreview = true; DoubleBuffered = true; BackColor = Bg; TopMost = true;
            int rows = (this.picks.Count + Cols - 1) / Cols;
            int w = Math.Max(Cols, 1) * C + 8;
            ClientSize = new Size(Math.Min(w, this.picks.Count * C + 8 < 160 ? 160 : w), Head + rows * C + 6);
            var p = Cursor.Position;
            var sc = Screen.FromPoint(p).WorkingArea;
            Location = new Point(Math.Max(sc.Left, Math.Min(p.X - 10, sc.Right - Width)), Math.Max(sc.Top, Math.Min(p.Y - 10, sc.Bottom - Height)));
            Deactivate += (o, e) => { if (!shooting) Close(); };
            KeyDown += (o, e) => { if (e.KeyCode == Keys.Escape) Close(); };
        }

        Rectangle Cell(int i) { return new Rectangle(4 + (i % Cols) * C, Head + (i / Cols) * C, C - 2, C - 2); }

        protected override void OnPaint(PaintEventArgs e)
        {
            var g = e.Graphics;
            g.Clear(Bg);
            using (var pen = new Pen(Edge)) g.DrawRectangle(pen, 0, 0, Width - 1, Height - 1);
            using (var f = new Font("Segoe UI", 9f, FontStyle.Bold))
            using (var b = new SolidBrush(Color.FromArgb(150, 155, 175))) g.DrawString(title, f, b, 6, 3);
            using (var small = new Font("Segoe UI", 7.5f, FontStyle.Bold))
            using (var big = new Font("Segoe UI", 12f, FontStyle.Bold))
                for (int i = 0; i < picks.Count; i++)
                {
                    var c = Cell(i);
                    var k = picks[i];
                    using (var bb = new SolidBrush(i == hover ? Color.FromArgb(60, 64, 84) : Color.FromArgb(34, 36, 46))) g.FillRectangle(bb, c);
                    if (k.Pic != null) Images.Draw(g, k.P ? Images.Silhouette(k.Pic) : Images.Get(k.Pic), new RectangleF(c.X + 4, c.Y + 4, c.Width - 8, c.Height - 8));
                    if (k.P) using (var pb = new SolidBrush(Color.FromArgb(240, 200, 40))) g.DrawString("P", small, pb, c.X + 1, c.Y);
                    if (k.Left > 1) using (var lb = new SolidBrush(Ink)) g.DrawString("x" + k.Left, small, lb, c.Right - 16, c.Bottom - 13);
                    if (k.Pic == null && k.Text != null)
                        using (var tb = new SolidBrush(k.Text == "Clear" ? Color.FromArgb(200, 120, 120) : Ink))
                        using (var sf = new StringFormat { Alignment = StringAlignment.Center, LineAlignment = StringAlignment.Center })
                            g.DrawString(k.Text, k.Text.Length > 2 ? small : big, tb, c, sf);
                }
        }

        int At(Point p)
        {
            for (int i = 0; i < picks.Count; i++) if (Cell(i).Contains(p)) return i;
            return -1;
        }

        protected override void OnMouseMove(MouseEventArgs e)
        {
            int h = At(e.Location);
            if (h != hover) { hover = h; Invalidate(); tip.SetToolTip(this, h >= 0 ? picks[h].Name ?? picks[h].Text : ""); }
        }

        protected override void OnMouseDown(MouseEventArgs e)
        {
            int h = At(e.Location);
            if (h < 0) return;
            var a = picks[h].Do;
            Close();
            if (a != null) a(); else if (Cleared != null) Cleared();
        }

        public Action Cleared;
        bool shooting;

        /// <summary>A picture of it (the build's checks).</summary>
        public void Snapshot(string path)
        {
            shooting = true;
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
    }
}
