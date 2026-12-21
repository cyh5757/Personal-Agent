// Build with the 64-bit .NET Framework compiler. See the portable REBUILD.md.
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.Net;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;

internal sealed class LocalServer : IDisposable
{
    private readonly Process process = new Process();
    private readonly ManualResetEvent firstLine = new ManualResetEvent(false);
    private bool started;
    public string Address { get; private set; }
    public bool Exited { get { return !started || process.HasExited; } }

    public void Start(string root)
    {
        var info = new ProcessStartInfo {
            FileName = Path.Combine(root, @"engine\python.exe"),
            WorkingDirectory = root,
            Arguments = "-I -B -X utf8 -m nexus_resume.wiki_web --desktop",
            UseShellExecute = false, CreateNoWindow = true,
            RedirectStandardInput = true, RedirectStandardOutput = true, RedirectStandardError = true
        };
        // The child must not inherit API keys, tracing, proxy, or Python configuration.
        info.EnvironmentVariables.Clear();
        foreach (var name in new[] {"SystemRoot", "WINDIR", "TEMP", "TMP", "LOCALAPPDATA",
                                    "APPDATA", "USERPROFILE", "PROGRAMDATA", "NUMBER_OF_PROCESSORS"})
        {
            var value = Environment.GetEnvironmentVariable(name);
            if (!String.IsNullOrWhiteSpace(value)) info.EnvironmentVariables[name] = value;
        }
        info.EnvironmentVariables["PATH"] = Environment.SystemDirectory;
        process.StartInfo = info;
        process.OutputDataReceived += delegate(object sender, DataReceivedEventArgs e) {
            if (firstLine.WaitOne(0)) return;
            var match = Regex.Match(e.Data ?? "", @"\Ahttp://127\.0\.0\.1:([1-9][0-9]{0,4})/\z");
            if (match.Success && Int32.Parse(match.Groups[1].Value) <= 65535)
                Address = e.Data;
            firstLine.Set();
        };
        process.ErrorDataReceived += delegate { }; // Do not persist output containing local paths.
        started = process.Start();
        if (!started) throw new InvalidOperationException();
        process.BeginOutputReadLine();
        process.BeginErrorReadLine();
    }

    public bool Ready { get { return firstLine.WaitOne(0); } }
    public bool WaitForStart() { return firstLine.WaitOne(90000); }

    public string Read(string path)
    {
        if (Address == null || Exited) throw new InvalidOperationException();
        var request = (HttpWebRequest)WebRequest.Create(Address + path);
        request.AllowAutoRedirect = false;
        request.Proxy = null;
        request.Timeout = request.ReadWriteTimeout = 3000;
        using (var response = (HttpWebResponse)request.GetResponse())
        {
            if (response.StatusCode != HttpStatusCode.OK || response.ContentLength > 32 * 1024 * 1024)
                throw new InvalidDataException();
            using (var reader = new StreamReader(response.GetResponseStream(), Encoding.UTF8))
                return reader.ReadToEnd();
        }
    }

    public bool Active()
    {
        if (Address == null || Exited) return false;
        try
        {
            var m = Regex.Match(Read("api/state"), @"(?<!\\)""status""\s*:\s*""([a-z]+)""");
            return !m.Success || m.Groups[1].Value == "running" || m.Groups[1].Value == "stopping";
        }
        catch { return true; }
    }

    public bool Stop()
    {
        if (!started || process.HasExited) return true;
        try { process.StandardInput.Close(); } catch (IOException) { }
        return process.WaitForExit(8000);
    }

    public void Dispose()
    {
        try
        {
            if (!Stop() && !process.HasExited)
            {
                // Only the child that this launcher owns and whose stdin has already been closed.
                process.Kill();
                process.WaitForExit(2000);
            }
            if (started && process.HasExited) process.WaitForExit();
        }
        finally { process.Dispose(); firstLine.Dispose(); }
    }
}

internal sealed class StudioWindow : Form
{
    private readonly Panel surface = new Panel();
    private readonly LocalServer server;
    private readonly EventWaitHandle reopen;
    private readonly Label state = new Label(), detail = new Label(), address = new Label();
    private readonly Button open = new Button();
    private readonly ProgressBar progress = new ProgressBar();
    private readonly System.Windows.Forms.Timer tick = new System.Windows.Forms.Timer();
    private readonly Stopwatch elapsed = Stopwatch.StartNew();
    private readonly Color mint = Color.FromArgb(141,235,211);
    private bool connected, failed;

    public StudioWindow(LocalServer child, EventWaitHandle signal)
    {
        server = child; reopen = signal;
        Text = "NEXUS  ·  논문 연구실";
        AutoScaleDimensions = new SizeF(96,96);
        AutoScaleMode = AutoScaleMode.Dpi;
        StartPosition = FormStartPosition.CenterScreen;
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false; ShowIcon = false;
        BackColor = Color.FromArgb(15,19,31); ForeColor = Color.White;
        ClientSize = new Size(450,260);
        // Give the entire client area an opaque child surface, even between controls.
        surface.Dock = DockStyle.Fill;
        surface.BackColor = BackColor;
        Controls.Add(surface);
        var logo = new PictureBox();
        logo.BackColor = BackColor;
        logo.SetBounds(22,20,42,42);
        logo.Paint += PaintLogo;
        surface.Controls.Add(logo);
        var title = new Label();
        AddLabel(title, "N E X U S     /     논문 지도", 72,26,11,true,mint);
        AddLabel(state, "연구실을 준비하고 있습니다", 26,75,15,true,ForeColor);
        AddLabel(detail, "로컬 서버를 시작한 후 브라우저가 열립니다.",26,112,10,false,Color.FromArgb(194,205,225));
        AddLabel(address,"",26,145,10,false,mint);
        address.Visible = false;
        progress.SetBounds(26,156,398,5);
        progress.Style = ProgressBarStyle.Marquee;
        progress.MarqueeAnimationSpeed = 25; surface.Controls.Add(progress);
        open.SetBounds(26,190,398,44);
        open.Font = new Font("Malgun Gothic",10,FontStyle.Bold);
        open.FlatStyle = FlatStyle.Flat; open.FlatAppearance.BorderSize = 0;
        open.BackColor = mint; open.ForeColor = BackColor;
        open.Text = "연결 중"; open.Enabled = false; open.Cursor = Cursors.Hand;
        open.Click += delegate { if (failed) Close(); else OpenBrowser(); };
        surface.Controls.Add(open); AcceptButton = open;
        tick.Interval = 250;
        tick.Tick += CheckServer;
        Shown += delegate { surface.Refresh(); tick.Start(); };
        FormClosed += delegate { tick.Dispose(); };
    }

    private void PaintLogo(object sender, PaintEventArgs e)
    {
        var size = ((Control)sender).ClientSize;
        var g = e.Graphics;
        g.Clear(BackColor);
        g.SmoothingMode = SmoothingMode.AntiAlias;
        g.ScaleTransform(size.Width / 42f,size.Height / 42f);
        using (var pen = new Pen(mint,1.7f))
        using (var brush = new SolidBrush(mint))
        {
            var nodes = new[]{new Point(7,12),new Point(27,6),new Point(34,26),new Point(16,34)};
            g.DrawPolygon(pen,nodes); g.DrawLine(pen,nodes[0],nodes[2]);
            foreach (var p in nodes) g.FillEllipse(brush,p.X-3,p.Y-3,6,6);
        }
    }

    private void AddLabel(Label c,string text,int x,int y,int size,bool bold,Color color)
    {
        c.SetBounds(x,y,424-x,34); c.Text = text;
        c.Font = new Font("Malgun Gothic",size,bold ? FontStyle.Bold : FontStyle.Regular);
        c.ForeColor = color; c.BackColor = BackColor; surface.Controls.Add(c);
    }

    private void CheckServer(object sender,EventArgs args)
    {
        if (reopen.WaitOne(0))
        {
            WindowState = FormWindowState.Normal;
            Activate();
            if (connected) OpenBrowser();
        }
        if (server.Exited || (!connected && elapsed.Elapsed.TotalSeconds > 90))
        {
            failed = true; connected = false; tick.Stop();
            state.Text = "연구실에 연결할 수 없습니다";
            detail.Text = "모든 파일을 쓰기 가능한 폴더에 풀고 다시 실행하세요.";
            address.Visible = false; progress.Visible = false; open.Text = "닫기"; open.Enabled = true;
        }
        else if (!connected && server.Ready && server.Address != null)
        {
            connected = true; progress.Visible = false; open.Enabled = true;
            state.Text = "논문 연구실 실행 중";
            detail.Text = "이 창을 닫으면 연구가 종료됩니다. 최소화해 두세요.";
            address.Text = "이 컴퓨터의 주소   " + server.Address;
            address.Visible = true; open.Text = "브라우저에서 다시 열기";
            surface.Refresh();
            OpenBrowser();
        }
    }

    private void OpenBrowser()
    {
        try { Process.Start(new ProcessStartInfo(server.Address) { UseShellExecute = true }); }
        catch { detail.Text = "아래 주소를 브라우저에 입력하세요."; }
    }

    protected override void OnFormClosing(FormClosingEventArgs e)
    {
        if (e.CloseReason == CloseReason.UserClosing && server.Active() &&
            MessageBox.Show(this,"창을 닫으면 진행 중인 연구가 중단됩니다. 종료할까요?",
            "NEXUS",MessageBoxButtons.YesNo,MessageBoxIcon.Warning,
            MessageBoxDefaultButton.Button2) != DialogResult.Yes) e.Cancel = true;
        base.OnFormClosing(e);
    }
}

internal static class StartNexus
{
    [STAThread]
    private static int Main(string[] args)
    {
        bool test = args.Length == 1 && args[0] == "--self-test";
        if (args.Length != 0 && !test) return 2;
        try
        {
            string root = Path.GetFullPath(AppDomain.CurrentDomain.BaseDirectory);
            string instance;
            using (var sha = SHA256.Create())
                instance = @"Local\NexusWiki-" + BitConverter.ToString(sha.ComputeHash(
                    Encoding.UTF8.GetBytes(root.ToUpperInvariant())));
            bool first;
            using (var signal = new EventWaitHandle(false,EventResetMode.AutoReset,instance,out first))
            {
                if (!first) { if (!test) signal.Set(); return test ? 3 : 0; }
                using (var server = new LocalServer())
                {
                    server.Start(root);
                    if (test)
                    {
                        if (!server.WaitForStart() || server.Address == null) return 4;
                        if (!server.Read("api/config").Contains("\"csrf\"") ||
                            !server.Read("").Contains("NEXUS")) return 5;
                        return server.Stop() ? 0 : 6;
                    }
                    Application.EnableVisualStyles();
                    Application.SetCompatibleTextRenderingDefault(false);
                    using (var window = new StudioWindow(server,signal)) Application.Run(window);
                    return 0;
                }
            }
        }
        catch
        {
            if (!test) MessageBox.Show("연구실을 시작하지 못했습니다. 압축을 모두 풀고 다시 실행하세요.",
                "NEXUS",MessageBoxButtons.OK,MessageBoxIcon.Error);
            return 1;
        }
    }
}
