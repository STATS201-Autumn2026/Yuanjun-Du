"""A0 course poster. Usage: python build_poster.py <data_dir> <frames_dir> <out.html>"""
import base64, csv, json, os, sys

DATA, FRAMES, OUT = sys.argv[1:4]
fv = json.load(open(os.path.join(DATA, "figure_values.json")))
eps = list(csv.DictReader(open(os.path.join(DATA, "handover_episodes.csv"))))

INK, TEAL, RED, GREY, LIGHT, MUTED = "#183447", "#003a81", "#c4472c", "#8a959c", "#e4e8eb", "#395361"

# ---------------- data checks ----------------
tasks = fv["so"]["tasks"]
full = sum(v[1] for v in tasks.values()); three = sum(v[2] for v in tasks.values())
assert (full, three) == (7, 41)
code = {"Observed delivery": "D", "Visible miss": "M", "Unresolved": "?"}
strip = [code[e["delivery_judgment"]] for e in eps]
assert (strip.count("D"), strip.count("M"), strip.count("?")) == (3, 3, 4)
on_table = {0, 1, 2, 5, 6, 7, 8, 9}
secs = sum(int(e["takeover_frames"]) for e in eps) / 30
assert round(secs, 2) == 61.17
pts = [(p["id"], p["assist"][0] - p["direct"][0], p["assist"][1] - p["direct"][1]) for p in fv["harmonic"]["people"]]
rev = [p for p in pts if p[1] < 0 and p[2] > 0]
assert len(pts) == 24 and len(rev) == 2
assert sum(1 for p in pts if p[1] < 0 and p[2] < 0) == 17 and sum(1 for p in pts if p[1] > 0 and p[2] > 0) == 5
p113 = next(p for p in fv["harmonic"]["people"] if p["id"] == "p113")
d_att, a_att, d_pk, a_pk = p113["direct"][0], p113["assist"][0], p113["direct"][1], p113["assist"][1]

# ---------------- icons (line art, 100x100) ----------------
def icon(kind):
    st = f'fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "score":
        return (f'<svg viewBox="0 0 100 100" class="ic"><rect x="22" y="14" width="56" height="74" rx="5" {st}/>'
                f'<rect x="38" y="8" width="24" height="12" rx="3" {st} fill="white"/>'
                f'<path d="M32 40 l6 6 l10 -12" {st}/><line x1="54" y1="42" x2="68" y2="42" {st}/>'
                f'<path d="M32 62 l6 6 l10 -12" {st}/><line x1="54" y1="64" x2="68" y2="64" {st}/></svg>')
    if kind == "frame":
        return (f'<svg viewBox="0 0 100 100" class="ic">'
                f'<path d="M14 30 V16 H30 M70 16 H86 V30 M86 70 V84 H70 M30 84 H14 V70" {st}/>'
                f'<ellipse cx="50" cy="60" rx="17" ry="9" {st}/><ellipse cx="50" cy="60" rx="6" ry="3" {st}/>'
                f'<line x1="14" y1="74" x2="86" y2="74" stroke="{GREY}" stroke-width="3" stroke-dasharray="4 5"/></svg>')
    if kind == "clock":
        return (f'<svg viewBox="0 0 100 100" class="ic"><circle cx="50" cy="56" r="30" {st}/>'
                f'<line x1="50" y1="26" x2="50" y2="14" {st}/><line x1="42" y1="12" x2="58" y2="12" {st}/>'
                f'<line x1="74" y1="30" x2="80" y2="24" {st}/><path d="M50 56 L50 38 M50 56 L62 64" {st}/></svg>')

# ---------------- teaser ----------------
faster = sum(1 for p in pts if p[1] < 0)
assert faster == 19
ROWS = [
    ("frame", "Check the last frame", "a roll on the table looks delivered", "10 handover episodes",
     '<b class="g">8</b><span class="ar">→</span><b class="t">3</b>', "look delivered → confirmed on video"),
    ("score", "Score only full credit", "partial progress counts as zero", "90 matched pairs, 10 tasks",
     '<b class="g">7</b><span class="ar">→</span><b class="r">+34</b>', "pairs differ → more with partial credit"),
    ("clock", "Time each attempt", "assistance looks easier", "24 people, 227 attempts",
     '<b class="g">19</b><span class="ar">→</span><b class="r">2</b>', "faster per attempt → slower per success"),
]
def teaser():
    rows = []
    for k, a, b2, rec, num, cap in ROWS:
        n = len(rows) + 1
        rows.append(f'<div class="tr"><span class="bd">{n}</span>{icon(k)}<div class="ta"><div class="tk">{a}</div><div class="te">{b2} · <span class="rec">{rec}</span></div></div>'
                    f'<div class="tres"><div class="tf">{num}</div><div class="tcap">{cap}</div></div></div>')
    return "".join(rows)

# ---------------- photos ----------------
ROLL = {"e0-f736.jpg": (300, 205), "e0-f744.jpg": (348, 252), "e0-f949.jpg": (134, 324),
        "e5-f875.jpg": (330, 215), "e5-f901.jpg": (378, 228), "e5-f1202.jpg": (380, 228)}
import cv2
CW, CH = 480, 175
def crop(n):
    cx, cy = ROLL[n]
    x0 = min(max(cx - CW // 2, 0), 640 - CW); y0 = min(max(cy - int(CH * .55), 0), 360 - CH)
    img = cv2.imread(os.path.join(FRAMES, n))[y0:y0 + CH, x0:x0 + CW]
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    return "data:image/jpeg;base64," + base64.b64encode(buf.tobytes()).decode(), cx - x0, cy - y0
def photo(n, col, ep, cap):
    src, cx, cy = crop(n)
    x0, y0, x1, y1 = cx - 80, cy - 80, cx - 32, cy - 32
    mid = n.replace(".", "_")
    a = (f'<svg viewBox="0 0 {CW} {CH}" preserveAspectRatio="none"><defs><marker id="m{mid}" viewBox="0 0 10 10" refX="7" refY="5" '
         f'markerWidth="4" markerHeight="4" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{col}"/></marker></defs>'
         f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="white" stroke-width="13" stroke-linecap="round"/>'
         f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="{col}" stroke-width="7" marker-end="url(#m{mid})"/></svg>')
    cls = "e0" if ep == 0 else "e5"
    return (f'<figure class="{cls}"><div class="pb"><img src="{src}"/>{a}</div>'
            f'<figcaption><span class="ep {cls}">Ep. {ep}</span> <b>{n.split("-f")[1][:-4]}</b> {cap}</figcaption></figure>')

def strip_html():
    top = "".join(f'<span class="c ft {"on" if i in on_table else "off"}">{"✓" if i in on_table else "–"}</span>' for i in range(10))
    bot = "".join(f'<span class="c j {dict(D="d",M="m")[c] if c in "DM" else "u"}">{c}</span>' for c in strip)
    num = "".join(f'<span class="c en">{i}</span>' for i in range(10))
    return (f'<div class="srow"><span class="sl">Last frame shows roll on table</span>{top}</div>'
            f'<div class="srow"><span class="sl">Full video: delivered?</span>{bot}</div>'
            f'<div class="srow"><span class="sl">Episode</span>{num}</div>')

# ---------------- SO-101 waffle ----------------
def waffle():
    cells = ["full"] * 7 + ["part"] * 34 + ["tie"] * 49
    s, gap, rows = 13.4, 2.6, 3
    W = 30 * (s + gap); H = rows * (s + gap)
    o = [f'<svg viewBox="0 0 {W} {H}" class="chart">']
    col = {"full": "#6b747c", "part": RED, "tie": "#e2ded5"}
    for i, c in enumerate(cells):
        x = (i // rows) * (s + gap); y = (i % rows) * (s + gap)
        o.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="1.6" fill="{col[c]}"/>')
    o.append("</svg>")
    return "".join(o)

# ---------------- SO-101 per task
TN = {"write S with pen": "Write S with pen", "pen into glass": "Put pen in glass", "pick highlighter cap": "Pick highlighter cap",
      "pick paper ball": "Pick paper ball", "pick highlighter": "Pick highlighter", "pick pen": "Pick pen", "pick bit": "Pick bit",
      "bit into empty hole": "Insert bit into hole", "kettle start": "Start kettle", "kettle open": "Open kettle"}
def taskbars():
    rows = sorted(tasks.items(), key=lambda kv: (-kv[1][2], -(kv[1][2] - kv[1][1]), TN[kv[0]]))
    assert all(v[2] > v[1] for _, v in rows) and sum(v[2] - v[1] for _, v in rows) == 34
    W, rh, L = 534, 8.7, 178
    u = (W - L - 72) / 6
    H = rh * len(rows) + 24
    o = [f'<svg viewBox="0 0 {W} {H}" class="chart">']
    for n in (0, 2, 4, 6):
        o.append(f'<line x1="{L+n*u}" y1="0" x2="{L+n*u}" y2="{H-22}" stroke="#d8d3c8" stroke-width=".4"/>'
                 f'<text x="{L+n*u}" y="{H-12}" class="ax" text-anchor="middle">{n}</text>')
    o.append(f'<text x="{L+3*u}" y="{H-1}" class="ax" text-anchor="middle">pairs with different scores (9 per task)</text>')
    for i, (k, (n, f, t)) in enumerate(rows):
        y = i * rh + 2
        o.append(f'<text x="{L-5}" y="{y+5.2}" class="ax2" text-anchor="end">{TN[k]}</text>')
        if f: o.append(f'<rect x="{L}" y="{y}" width="{f*u}" height="{rh-3.0}" fill="#6b747c"/>')
        o.append(f'<rect x="{L+f*u}" y="{y}" width="{(t-f)*u}" height="{rh-3.0}" fill="{RED}"/>')
        o.append(f'<text x="{L+t*u+4}" y="{y+5.2}" class="ax2" style="font-weight:700">{t}</text>')
    o.append("</svg>")
    return "".join(o)

# ---------------- HARMONIC scatter ----------------
def scatter():
    W, H, L, R, T, B = 380, 106, 38, 6, 6, 28
    xmin, xmax, ymin, ymax = -30, 25, -130, 100
    X = lambda v: L + (W - L - R) * (v - xmin) / (xmax - xmin)
    Y = lambda v: T + (H - T - B) * (ymax - v) / (ymax - ymin)
    o = [f'<svg viewBox="0 0 {W} {H}" class="chart">',
         f'<rect x="{X(xmin)}" y="{Y(ymax)}" width="{X(0)-X(xmin)}" height="{Y(0)-Y(ymax)}" fill="#f8e6e0"/>',
         f'<text x="{X(xmin)+3}" y="{Y(ymax)+9}" class="ax" style="fill:{RED}">faster per attempt, slower per success</text>']
    for v in (-120, -60, 0, 60):
        o.append(f'<text x="{L-3}" y="{Y(v)+2.4}" class="ax" text-anchor="end">{v:+d}</text>'.replace("+0<", "0<"))
    for v in (-30, -20, -10, 0, 10, 20):
        o.append(f'<text x="{X(v)}" y="{H-B+9}" class="ax" text-anchor="middle">{v:+d}</text>'.replace("+0<", "0<"))
    o.append(f'<line x1="{X(0)}" y1="{T}" x2="{X(0)}" y2="{H-B}" stroke="{GREY}" stroke-width=".6"/>'
             f'<line x1="{L}" y1="{Y(0)}" x2="{W-R}" y2="{Y(0)}" stroke="{GREY}" stroke-width=".6"/>')
    o.append(f'<text x="{(L+W-R)/2}" y="{H-2}" class="ax" text-anchor="middle">Δ seconds per attempt (assisted − direct)</text>')
    o.append(f'<text transform="translate(6 {(T+H-B)/2}) rotate(-90)" class="ax rot" text-anchor="middle">Δ s per success</text>')
    for pid, dx, dy in pts:
        if dx < 0 and dy > 0:
            cx, cy = X(dx), Y(dy)
            o.append(f'<rect x="{cx-3.6}" y="{cy-3.6}" width="7.2" height="7.2" transform="rotate(45 {cx} {cy})" fill="{RED}"/>')
            if pid == "p113":
                o.append(f'<text x="{cx+6}" y="{cy+2.5}" class="lab" style="fill:{RED}">p113</text>')
            else:
                o.append(f'<text x="{cx-5}" y="{cy-6}" class="lab" text-anchor="end" style="fill:{RED}">{pid}</text>')
        else:
            o.append(f'<circle cx="{X(dx)}" cy="{Y(dy)}" r="2.7" fill="{TEAL}" fill-opacity=".8"/>')
    o.append("</svg>")
    return "".join(o)

def qr(url):
    import qrcode
    q = qrcode.QRCode(border=0); q.add_data(url); q.make(fit=True); m = q.get_matrix(); n = len(m)
    r = "".join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02"/>' for y, row in enumerate(m) for x, v in enumerate(row) if v)
    return f'<svg viewBox="0 0 {n} {n}" class="qr" shape-rendering="crispEdges"><g fill="{INK}">{r}</g></svg>'

TAG = "measurement-2026-12-06"; GH = "https://github.com/STATS201-Autumn2026/Yuanjun-Du"
HF = "https://huggingface.co/datasets/DKU-STATS201-Autumn2026/yuanjun-du-robot-metrics-pilot"
U1 = f"{GH}/blob/{TAG}/{TAG}/01_Progress_Report.pdf"; U2 = f"{GH}/tree/{TAG}-poster-v27/{TAG}"; U3 = f"{HF}/tree/4c1ef820c736ca9e9836a0458002deef1a17a46e/measurement-2026-12-04"

tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")).read()
rep = {
    "{{TEASER}}": teaser(), "{{STRIP}}": strip_html(), "{{WAFFLE}}": waffle(), "{{TASKS}}": taskbars(), "{{SCATTER}}": scatter(),
    "{{LOGO}}": "data:image/png;base64," + base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo.png"), "rb").read()).decode(),
    "{{FONTDIR}}": "file://" + os.path.dirname(os.path.abspath(__file__)),
    "{{PH4}}": photo("e0-f744.jpg", RED, 0, "falls from the gripper") + photo("e5-f901.jpg", TEAL, 5, "placed, then released")
              + photo("e0-f949.jpg", RED, 0, "roll on the table") + photo("e5-f1202.jpg", TEAL, 5, "roll on the table"),
    "{{SECS}}": f"{secs:.2f}", "{{LO}}": f"{secs/7:.2f}", "{{HI}}": f"{secs/3:.2f}",
    "{{DATT}}": f"{d_att:.1f}", "{{AATT}}": f"{a_att:.1f}", "{{DPK}}": f"{d_pk:.1f}", "{{APK}}": f"{a_pk:.1f}",
    "{{MAP}}": f"{GH}/blob/{TAG}/{TAG}/04_Method_Map.drawio",
    "{{QR1}}": qr(U1), "{{QR2}}": qr(U2), "{{QR3}}": qr(U3), "{{U1}}": U1, "{{U2}}": U2, "{{U3}}": U3,
}
for k, v in rep.items(): tpl = tpl.replace(k, v)
assert "{{" not in tpl
open(OUT, "w").write(tpl)
print("ok")
