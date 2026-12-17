using System;
using System.Drawing;
using System.Windows.Forms;

namespace Z1RPGTracker
{
    /// <summary>The window: a bar on top (new run, on top), the tracker, its notes box.</summary>
    class MainForm : Form
    {
        public readonly TrackerView View = new TrackerView();
        readonly TextBox notes = new TextBox();
        readonly FlowLayoutPanel bar = new FlowLayoutPanel();
        readonly Timer tick = new Timer { Interval = 250 }, saver = new Timer { Interval = 400 };
        readonly CheckBox onTop = new CheckBox();
        State S;
        bool loading;

        static readonly Color Bg = Color.FromArgb(14, 15, 20), Bar = Color.FromArgb(28, 31, 40), Ink = Color.FromArgb(226, 228, 235);

        public MainForm(State s)
        {
            S = s;
            Text = "Z1RPG Tracker (BETA)";
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch (Exception) { }
            BackColor = Bg; ForeColor = Ink; Font = new Font("Segoe UI", 9f);
            AutoScaleMode = AutoScaleMode.Dpi;
            ClientSize = new Size(1000, 900 + 34);
            MinimumSize = new Size(520, 500);

            bar.Dock = DockStyle.Top; bar.BackColor = Bar; bar.Padding = new Padding(6, 5, 6, 4); bar.WrapContents = true;
            bar.AutoSize = true; bar.AutoSizeMode = AutoSizeMode.GrowAndShrink;
            bar.Controls.Add(Btn("New run", NewRun));
            onTop.Text = "On top"; onTop.AutoSize = true; onTop.ForeColor = Ink; onTop.Margin = new Padding(10, 6, 4, 0);
            onTop.CheckedChanged += (o, e) => { if (loading) return; TopMost = onTop.Checked; S.OnTop = onTop.Checked; Changed(); };
            bar.Controls.Add(onTop);
            bar.Controls.Add(new Label { Text = "Left click marks, right click takes back. Hover for names.", AutoSize = true, ForeColor = Color.FromArgb(130, 134, 150), Margin = new Padding(14, 7, 4, 0) });

            View.Dock = DockStyle.Fill; View.S = S;
            View.Changed += Changed;
            notes.Multiline = true; notes.ScrollBars = ScrollBars.Vertical; notes.BorderStyle = BorderStyle.FixedSingle;
            notes.BackColor = Color.FromArgb(10, 10, 14); notes.ForeColor = Ink; notes.Font = new Font("Segoe UI", 10f);
            notes.TextChanged += (o, e) => { if (loading) return; S.Notes = notes.Text; saver.Stop(); saver.Start(); };
            View.Controls.Add(notes);
            View.Resize += (o, e) => PlaceNotes();
            View.Paint += (o, e) => PlaceNotes();
            Controls.Add(View);
            Controls.Add(bar);

            saver.Tick += (o, e) => { saver.Stop(); S.Save(); };
            tick.Tick += (o, e) => { if (View.Running) View.Invalidate(); };
            tick.Start();
            FormClosing += (o, e) => { if (View.Running) { S.TimerMs = View.Elapsed(); } S.Save(); };
            Load_();
        }

        void Load_()
        {
            loading = true;
            notes.Text = S.Notes ?? "";
            onTop.Checked = S.OnTop; TopMost = S.OnTop;
            View.S = S;
            loading = false;
            View.Invalidate();
        }

        void PlaceNotes()
        {
            var r = View.ToScreen(View.NotesRect);
            var b = new Rectangle((int)r.X, (int)r.Y, Math.Max(40, (int)r.Width), Math.Max(30, (int)r.Height));
            if (notes.Bounds != b) notes.Bounds = b;
        }

        void Changed() { saver.Stop(); saver.Start(); }

        void NewRun()
        {
            if (MessageBox.Show(this, "Clear everything for a new run?", "New run", MessageBoxButtons.OKCancel, MessageBoxIcon.Question) != DialogResult.OK) return;
            bool top = S.OnTop;
            if (View.Running) View.StartStop();
            S = new State { OnTop = top };
            Load_();
            S.Save();
        }

        Button Btn(string text, Action a)
        {
            var b = new Button { Text = text, AutoSize = true, FlatStyle = FlatStyle.Flat, ForeColor = Ink, BackColor = Color.FromArgb(44, 48, 60) };
            b.FlatAppearance.BorderColor = Color.FromArgb(70, 75, 92);
            b.Click += (o, e) => a();
            return b;
        }
    }
}
