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
        readonly CheckBox onTop = new CheckBox(), hidden = new CheckBox(), extra = new CheckBox();
        readonly ComboBox hearts = new ComboBox(), maps = new ComboBox(), logic = new ComboBox(), owq = new ComboBox();
        readonly CheckBox rpgOff = new CheckBox();
        static readonly string[] Modes = { "no", "inside", "full" };
        static readonly string[] Logics = { "1q", "2q", "1qchaos", "2qchaos", "total" };
        static readonly string[] Quests = { "1q", "2q", "1qmix", "2qmix" };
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
            ClientSize = new Size(1000, 980 + 34);
            MinimumSize = new Size(520, 500);

            bar.Dock = DockStyle.Top; bar.BackColor = Bar; bar.Padding = new Padding(6, 5, 6, 4); bar.WrapContents = true;
            bar.AutoSize = true; bar.AutoSizeMode = AutoSizeMode.GrowAndShrink;
            bar.Controls.Add(Btn("New run", NewRun));
            Drop(hearts, "Heart containers", new[] { "Not shuffled", "In their own level", "Anywhere" }, Modes, v => S.HeartMode = v);
            Drop(maps, "Maps and compasses", new[] { "Not shuffled", "In their own level", "Anywhere" }, Modes, v => S.MapMode = v);
            // (owner 2026-12-20) the seed's dungeon logic (the levels' boxes), overworld quest (its entrance screens) and RPG
            Drop(logic, "Dungeon logic", new[] { "1Q", "2Q", "1Q chaos", "2Q chaos", "Total chaos" }, Logics, v => S.Logic = v);
            Drop(owq, "Overworld", new[] { "1Q", "2Q", "1Q mixed", "2Q mixed" }, Quests, v => S.OwQuest = v);
            rpgOff.Text = "RPG off"; rpgOff.AutoSize = true; rpgOff.ForeColor = Ink; rpgOff.Margin = new Padding(10, 6, 4, 0);
            rpgOff.CheckedChanged += (o, e) =>
            {
                if (loading) return;
                Reshape(() =>
                {
                    S.RpgOff = rpgOff.Checked;
                    if (S.RpgOff && S.Get("sword") == 1 && S.Got("sword") == 0) S.Items["sword"] = 0;   // (no stick to start)
                    else if (!S.RpgOff && S.Get("sword") == 0) S.Items["sword"] = 1;
                });
            };
            bar.Controls.Add(rpgOff);
            hidden.Text = "Hidden level numbers"; hidden.AutoSize = true; hidden.ForeColor = Ink; hidden.Margin = new Padding(12, 6, 4, 0);
            hidden.CheckedChanged += (o, e) => { if (loading) return; Reshape(() => S.Hidden = hidden.Checked); };
            bar.Controls.Add(hidden);
            extra.Text = "Extra entrances"; extra.AutoSize = true; extra.ForeColor = Ink; extra.Margin = new Padding(10, 6, 4, 0);
            extra.CheckedChanged += (o, e) => { if (loading) return; S.Extra = extra.Checked; Changed(); };
            bar.Controls.Add(extra);
            onTop.Text = "On top"; onTop.AutoSize = true; onTop.ForeColor = Ink; onTop.Margin = new Padding(10, 6, 4, 0);
            onTop.CheckedChanged += (o, e) => { if (loading) return; TopMost = onTop.Checked; S.OnTop = onTop.Checked; Changed(); };
            bar.Controls.Add(onTop);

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
            hearts.SelectedIndex = Math.Max(0, Array.IndexOf(Modes, S.HeartMode));
            maps.SelectedIndex = Math.Max(0, Array.IndexOf(Modes, S.MapMode));
            hidden.Checked = S.Hidden;
            extra.Checked = S.Extra;
            logic.SelectedIndex = Math.Max(0, Array.IndexOf(Logics, S.LogicMode));
            owq.SelectedIndex = Math.Max(0, Array.IndexOf(Quests, S.OwQuest ?? "1q"));
            rpgOff.Checked = S.RpgOff;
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
            bool top = S.OnTop, hd = S.Hidden, ex = S.Extra, lq = S.Q2, ro = S.RpgOff; string hm = S.HeartMode, mm = S.MapMode,
                lg = S.Logic, oq = S.OwQuest, lw = S.LevelWord;
            if (View.Running) View.StartStop();
            S = new State { OnTop = top, HeartMode = hm, MapMode = mm, Hidden = hd, Extra = ex, Q2 = lq, Logic = lg, OwQuest = oq, RpgOff = ro, LevelWord = lw };
            if (ro) S.Items["sword"] = 0;               // (RPG off: no stick to start)
            Load_();
            S.Save();
        }

        void Drop(ComboBox c, string label, string[] items, string[] values, Action<string> set)
        {
            bar.Controls.Add(new Label { Text = label, AutoSize = true, ForeColor = Ink, Margin = new Padding(12, 7, 2, 0) });
            c.DropDownStyle = ComboBoxStyle.DropDownList; c.FlatStyle = FlatStyle.Flat; c.Width = 130;
            c.BackColor = Color.FromArgb(44, 48, 60); c.ForeColor = Ink; c.Margin = new Padding(2, 3, 4, 0);
            c.Items.AddRange(items);
            c.SelectedIndexChanged += (o, e) => { if (loading || c.SelectedIndex < 0) return; Reshape(() => set(values[c.SelectedIndex])); };
            bar.Controls.Add(c);
        }

        /// <summary>A change to the levels' boxes (a mode, hidden numbers): each column's found items moved to its new boxes.</summary>
        void Reshape(Action change)
        {
            var before = new string[10];
            for (int c = 1; c <= 9; c++) before[c] = S.Kinds(c);
            change();
            for (int c = 1; c <= 9; c++) S.Repack(c, before[c]);
            Changed(); View.Invalidate();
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
