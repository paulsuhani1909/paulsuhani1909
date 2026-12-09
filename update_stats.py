#!/usr/bin/env python3
"""Rebuilds the self-hosted pastel stat images in ./assets from your public GitHub data.
Run:  python3 update_stats.py   then:  git add assets && git commit -m "update stats" && git push
"""
import re, json, urllib.request, datetime, os

USER = "paulsuhani1909"
# fallbacks used if the GitHub API is rate-limited
REPOS, FOLLOWERS, FOLLOWING, SINCE = 5, 0, 1, "Jul 2024"
# language share by repo count (edit freely)
LANGS = [("Python", 75, "#f4a6c0"), ("Jupyter Notebook", 25, "#b794f4")]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")

# ---------- data ----------
try:
    u = json.loads(get(f"https://api.github.com/users/{USER}"))
    REPOS, FOLLOWERS, FOLLOWING = u["public_repos"], u["followers"], u["following"]
    SINCE = datetime.datetime.strptime(u["created_at"][:10], "%Y-%m-%d").strftime("%b %Y")
except Exception as e:
    print("API skipped, using fallbacks:", e)

html = get(f"https://github.com/users/{USER}/contributions")
cells = re.findall(r'data-date="([\d-]+)" id="contribution-day-component-(\d+)-(\d+)" data-level="(\d)"', html)
tips = dict(re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]*)</tool-tip>', html))
days = []  # (date, row, col, level, count)
for d, r, c, l in cells:
    t = tips.get(f"contribution-day-component-{r}-{c}", "")
    m = re.match(r"(\d+) contribution", t)
    days.append((d, int(r), int(c), int(l), int(m.group(1)) if m else 0))
days.sort(key=lambda x: x[0])
total = sum(x[4] for x in days)
best = max(days, key=lambda x: x[4])
streak = 0
for x in reversed(days):
    if x[4] > 0: streak += 1
    elif streak == 0 and x is days[-1]: continue
    else: break
today = datetime.date.fromisoformat(days[-1][0])

STAR = '<path id="star" d="M0,-9 L2,-2 L9,0 L2,2 L0,9 L-2,2 L-9,0 L-2,-2Z"/>'
HEART = '<path id="heart" d="M0,8 C-14,-2 -10,-14 0,-6 C10,-14 14,-2 0,8Z"/>'
SERIF = "Georgia,'Times New Roman',serif"
MONO = "'Courier New',monospace"
CARD = '<rect x="3" y="3" width="{w}" height="{h}" rx="22" fill="#fff5f9" stroke="#ffc2d9" stroke-width="3"/>'

def write(name, s):
    os.makedirs("assets", exist_ok=True)
    open(f"assets/{name}", "w").write(s)
    print("wrote", name)

# ---------- stats card ----------
rows = [("public repos", str(REPOS)), ("contributions, last year", str(total)),
        ("current streak", f"{streak} day{'s' if streak != 1 else ''}"),
        ("best day", f"{best[4]} commits"), ("followers / following", f"{FOLLOWERS} / {FOLLOWING}"),
        ("here since", SINCE)]
body = ""
for i, (k, v) in enumerate(rows):
    y = 90 + i * 28
    body += f'''<g transform="translate(42,{y-5})"><use href="#heart" fill="{['#ffb3d1','#e0c3fc','#bfe3ff'][i%3]}"><animate attributeName="opacity" values="0.4;1;0.4" dur="{2+i*0.3}s" repeatCount="indefinite"/></use></g>
<text x="62" y="{y}" font-family="{MONO}" font-size="14" fill="#a0668a">{k}</text>
<text x="448" y="{y}" text-anchor="end" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="19" fill="#e86a9f">{v}</text>
'''
write("stats.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 490 270" width="490" height="270"><defs>{HEART}{STAR}</defs>
{CARD.format(w=484,h=264)}
<text x="245" y="52" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="24" fill="#e86a9f">sohani's github stats</text>
<g transform="translate(70,44)"><use href="#star" fill="#e8c9ff"><animate attributeName="opacity" values="0.2;1;0.2" dur="2s" repeatCount="indefinite"/></use></g>
<g transform="translate(420,44)"><use href="#star" fill="#bfe3ff"><animate attributeName="opacity" values="1;0.2;1" dur="2s" repeatCount="indefinite"/></use></g>
{body}</svg>''')

# ---------- languages card ----------
lb = ""
for i, (n, p, col) in enumerate(LANGS):
    y = 100 + i * 52; w = int(390 * p / 100)
    lb += f'''<text x="42" y="{y-10}" font-family="{MONO}" font-size="14" fill="#a0668a">{n}</text>
<text x="448" y="{y-10}" text-anchor="end" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="17" fill="#e86a9f">{p}%</text>
<rect x="42" y="{y}" width="406" height="14" rx="7" fill="#ffe0ee"/>
<rect x="42" y="{y}" width="0" height="14" rx="7" fill="{col}"><animate attributeName="width" values="0;{w};{w};0" keyTimes="0;0.3;0.9;1" dur="7s" repeatCount="indefinite"/></rect>
'''
write("languages.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 490 270" width="490" height="270"><defs>{STAR}</defs>
{CARD.format(w=484,h=264)}
<text x="245" y="52" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="24" fill="#e86a9f">most used languages</text>
<g transform="translate(60,44)"><use href="#star" fill="#e8c9ff"><animate attributeName="opacity" values="0.2;1;0.2" dur="2s" repeatCount="indefinite"/></use></g>
<g transform="translate(430,44)"><use href="#star" fill="#bfe3ff"><animate attributeName="opacity" values="1;0.2;1" dur="2s" repeatCount="indefinite"/></use></g>
{lb}<text x="245" y="240" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="14" fill="#c87fb0">by repo count</text></svg>''')

# ---------- 30 day activity graph ----------
last30 = days[-30:]
mx = max(max(x[4] for x in last30), 1)
X0, X1, YB, YT = 70, 950, 205, 60
pts = []
for i, x in enumerate(last30):
    px = X0 + (X1 - X0) * i / (len(last30) - 1)
    py = YB - (YB - YT) * x[4] / mx
    pts.append((px, py, x))
line = "M" + " L".join(f"{p[0]:.1f},{p[1]:.1f}" for p in pts)
area = line + f" L{X1},{YB} L{X0},{YB}Z"
dots = ""
for px, py, x in pts:
    if x[4] > 0:
        dots += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="#fff" stroke="#e86a9f" stroke-width="3"/><text x="{px:.1f}" y="{py-12:.1f}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="15" fill="#e86a9f">{x[4]}</text>\n'
def lab(i):
    d = datetime.date.fromisoformat(last30[i][0]); return d.strftime("%b ") + str(d.day)
ticks = "".join(f'<text x="{X0+(X1-X0)*i/(len(last30)-1):.0f}" y="235" text-anchor="middle" font-family="{MONO}" font-size="13" fill="#a0668a">{lab(i)}</text>' for i in (0, 7, 14, 22, len(last30) - 1))
grid = "".join(f'<line x1="{X0}" x2="{X1}" y1="{y}" y2="{y}" stroke="#ffd6e7" stroke-width="1.5" stroke-dasharray="4 6"/>' for y in (YT, (YT + YB) // 2, YB))
write("activity.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 260" width="1000" height="260"><defs>
<linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb3d1" stop-opacity="0.7"/><stop offset="1" stop-color="#e0c3fc" stop-opacity="0.05"/></linearGradient>
<linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffb3d1"/><stop offset="0.5" stop-color="#e86a9f"/><stop offset="1" stop-color="#b794f4"/></linearGradient></defs>
<rect x="3" y="3" width="994" height="254" rx="22" fill="#fff5f9" stroke="#ffc2d9" stroke-width="3"/>
<text x="500" y="38" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="22" fill="#e86a9f">my last 30 days</text>
{grid}
<text x="{X0-10}" y="{YT+4}" text-anchor="end" font-family="{MONO}" font-size="12" fill="#a0668a">{mx}</text><text x="{X0-10}" y="{YB+4}" text-anchor="end" font-family="{MONO}" font-size="12" fill="#a0668a">0</text>
<path d="{area}" fill="url(#ar)"><animate attributeName="opacity" values="0;1;1" keyTimes="0;0.4;1" dur="3s" fill="freeze"/></path>
<path d="{line}" fill="none" stroke="url(#ln)" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"><animate attributeName="stroke-dashoffset" values="1;0" dur="3s" fill="freeze"/></path>
{dots}{ticks}</svg>''')

# ---------- snake ----------
CS, GAP, PX, PY = 12, 4, 26, 52
ncols = max(d[2] for d in days) + 1
order = []
for c in range(ncols):
    col = sorted([d for d in days if d[2] == c], key=lambda d: d[1])
    order += col if c % 2 == 0 else col[::-1]
N = len(order)
step = 0.05; D = round(N * step + 2.5, 2)   # +2.5s rest at the end
fr = lambda i: i * step / D
PAL = ["#f7e1ec", "#f3c4d8", "#ee9cc0", "#e86a9f", "#c94b87"]
ctr = lambda d: (PX + d[2] * (CS + GAP) + CS / 2, PY + d[1] * (CS + GAP) + CS / 2)
idx = {o[0]: i for i, o in enumerate(order)}
cellsvg = ""
for d in days:
    x, y = PX + d[2] * (CS + GAP), PY + d[1] * (CS + GAP)
    if d[3] > 0:
        f = fr(idx[d[0]]); 
        cellsvg += f'<rect x="{x}" y="{y}" width="{CS}" height="{CS}" rx="3" fill="{PAL[d[3]]}"><animate attributeName="fill" calcMode="discrete" values="{PAL[d[3]]};{PAL[0]};{PAL[d[3]]};{PAL[d[3]]}" keyTimes="0;{f:.4f};0.985;1" dur="{D}s" repeatCount="indefinite"/></rect>\n'
    else:
        cellsvg += f'<rect x="{x}" y="{y}" width="{CS}" height="{CS}" rx="3" fill="{PAL[0]}"/>\n'
path = "M" + " L".join(f"{ctr(o)[0]:.1f},{ctr(o)[1]:.1f}" for o in order)
segs = ""
for k in range(7, 0, -1):
    r = 3 + (7 - k) * 0.45; lag = round(k * step * 1.6, 3)
    segs += f'<circle r="{r:.1f}" fill="{["#ffb3d1","#ff9fc4","#f58ab8","#ee79ac","#e86a9f","#e0609a","#d85690"][7-k]}" opacity="0"><set attributeName="opacity" to="1" begin="{lag}s"/><animateMotion path="{path}" dur="{D-2.5}s" begin="{lag}s" repeatCount="indefinite" calcMode="linear"/></circle>\n'
head = f'''<g opacity="0"><set attributeName="opacity" to="1" begin="0s"/><animateMotion path="{path}" dur="{D-2.5}s" repeatCount="indefinite" rotate="auto"/>
<circle r="7" fill="#d4467f"/><circle cx="2" cy="-3" r="1.6" fill="#fff"/><circle cx="2" cy="3" r="1.6" fill="#fff"/><path d="M7,0 l6,-2 M7,0 l6,2" stroke="#ff4d8d" stroke-width="1.5" stroke-linecap="round"/></g>'''
Wd = PX * 2 + ncols * (CS + GAP); Hd = PY + 7 * (CS + GAP) + 38
write("snake.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wd} {Hd}" width="{Wd}" height="{Hd}">
<rect x="3" y="3" width="{Wd-6}" height="{Hd-6}" rx="22" fill="#fff5f9" stroke="#ffc2d9" stroke-width="3"/>
<text x="{Wd/2}" y="34" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="21" fill="#e86a9f">{total} contributions in the last year</text>
{cellsvg}{segs}{head}</svg>''')
print("done:", total, "contributions, streak", streak, ", best day", best[4])
