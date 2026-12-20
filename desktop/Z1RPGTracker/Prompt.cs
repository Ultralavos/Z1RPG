using System.Drawing;
using System.Windows.Forms;

namespace Z1RPGTracker
{
    /// <summary>(owner 2026-12-20) A small box asking for a line of text (the level word). Null: cancelled.</summary>
    static class Prompt
    {
        public static string Ask(IWin32Window owner, string title, string question, string now)
        {
            using (var f = new Form())
            {
                f.Text = title; f.FormBorderStyle = FormBorderStyle.FixedDialog; f.MinimizeBox = false; f.MaximizeBox = false;
                f.StartPosition = FormStartPosition.CenterParent; f.ClientSize = new Size(300, 104);
                f.BackColor = Color.FromArgb(28, 31, 40); f.ForeColor = Color.FromArgb(226, 228, 235);
                f.Font = new Font("Segoe UI", 9f);
                var l = new Label { Text = question, AutoSize = false, Bounds = new Rectangle(10, 8, 280, 20) };
                var t = new TextBox { Text = now ?? "", Bounds = new Rectangle(10, 32, 280, 24), MaxLength = 6,
                    CharacterCasing = CharacterCasing.Upper, BackColor = Color.FromArgb(44, 48, 60), ForeColor = Color.White };
                var ok = new Button { Text = "OK", DialogResult = DialogResult.OK, Bounds = new Rectangle(134, 68, 74, 26), FlatStyle = FlatStyle.Flat };
                var no = new Button { Text = "Cancel", DialogResult = DialogResult.Cancel, Bounds = new Rectangle(216, 68, 74, 26), FlatStyle = FlatStyle.Flat };
                f.Controls.AddRange(new Control[] { l, t, ok, no });
                f.AcceptButton = ok; f.CancelButton = no;
                return f.ShowDialog(owner) == DialogResult.OK ? t.Text : null;
            }
        }
    }
}
