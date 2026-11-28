# draws the weekly line graph for the readme
# runs every night from .github/workflows/graphs.yml
import datetime as dt
import json
import math
import os
import urllib.request

USER = os.environ.get("GH_USER", "lakshaykhanna16")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = os.environ.get("OUT_DIR", "assets/generated")

MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
BG, BORDER, TEXT, MUTED, FAINT = "#0d1117", "#30363d", "#e6edf3", "#8b949e", "#6e7681"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { date contributionCount } } } } } }"""


def fetch():
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-graphs"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def card(w, h, inner):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="{BG}" stroke="{BORDER}"/>\n'
            f'{inner}\n</svg>\n')


def month_labels(weeks, x_of):
    # skip a label if it would overlap the previous one
    out, last_m, last_x = [], None, -999
    for i, wk in enumerate(weeks):
        d = dt.date.fromisoformat(wk[0]["date"])
        if d.month != last_m:
            if x_of(i) - last_x >= 36 and not (i == 0 and d.day > 7):
                out.append((x_of(i), MONTHS[d.month - 1]))
                last_x = x_of(i)
            last_m = d.month
    return out


def monotone_path(pts):
    # monotone cubic, so the curve never dips below 0 between weeks
    n = len(pts)
    if n < 2:
        return f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    h = [pts[i+1][0] - pts[i][0] for i in range(n - 1)]
    d = [(pts[i+1][1] - pts[i][1]) / h[i] for i in range(n - 1)]
    m = [d[0]] + [(d[i-1] + d[i]) / 2 if d[i-1] * d[i] > 0 else 0 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i+1] = 0
        else:
            a, b = m[i] / d[i], m[i+1] / d[i]
            if a * a + b * b > 9:
                t = 3 / math.hypot(a, b)
                m[i], m[i+1] = t * a * d[i], t * b * d[i]
    path = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i+1]
        path += (f" C{x1 + h[i]/3:.1f} {y1 + m[i]*h[i]/3:.1f} {x2 - h[i]/3:.1f} {y2 - m[i+1]*h[i]/3:.1f}"
                 f" {x2:.1f} {y2:.1f}")
    return path


def nice_max(v):
    if v <= 0:
        return 10
    mag = 10 ** math.floor(math.log10(v))
    for f in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if f * mag >= v:
            return f * mag


def line_graph(cal):
    weeks = [w["contributionDays"] for w in cal["weeks"]]
    totals = [sum(d["contributionCount"] for d in wk) for wk in weeks]
    W, H, left, right, top, bottom = 880, 268, 64, 852, 76, 214
    ymax = nice_max(max(totals) * 1.08)
    x_of = lambda i: left + i * (right - left) / (len(totals) - 1)
    y_of = lambda v: bottom - v / ymax * (bottom - top)
    pts = [(x_of(i), y_of(v)) for i, v in enumerate(totals)]
    line = monotone_path(pts)
    area = f"{line} L{pts[-1][0]:.1f} {bottom} L{pts[0][0]:.1f} {bottom} Z"
    peak_i = max(range(len(totals)), key=totals.__getitem__)
    px, py = pts[peak_i]
    avg = sum(totals) / len(totals)
    parts = [
        '<defs><linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#2f81f7" stop-opacity="0.35"/><stop offset="1" stop-color="#2f81f7" stop-opacity="0"/>'
        '</linearGradient></defs>',
        '<style>.ln{stroke-dasharray:1;animation:draw 2.2s ease-out backwards}'
        '@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}'
        '.ar{animation:fade 1.2s ease-out .8s backwards}.pk{animation:fade .6s ease-out 1.9s backwards}'
        '@keyframes fade{from{opacity:0}to{opacity:1}}</style>',
        f'<text x="24" y="40" font-family="{MONO}" font-size="15" fill="{TEXT}">Weekly contributions</text>',
        f'<text x="{W-24}" y="40" text-anchor="end" font-family="{MONO}" font-size="12" fill="{FAINT}">'
        f'peak <tspan fill="#f85149">{totals[peak_i]:,}</tspan> · avg {avg:,.0f}/week</text>',
    ]
    for k in range(5):
        v = ymax * k / 4
        y = y_of(v)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="#21262d" stroke-dasharray="{"" if k == 0 else "3 4"}"/>')
        parts.append(f'<text x="{left-10}" y="{y+4:.1f}" text-anchor="end" font-family="{SANS}" font-size="11" fill="{FAINT}">{v:,.0f}</text>')
    for x, label in month_labels(weeks, x_of):
        parts.append(f'<text x="{x:.1f}" y="{bottom+24}" font-family="{SANS}" font-size="11" fill="{MUTED}">{label}</text>')
    parts += [
        f'<path class="ar" d="{area}" fill="url(#fill)"/>',
        f'<path class="ln" d="{line}" pathLength="1" fill="none" stroke="#58a6ff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
        f'<g class="pk"><circle cx="{px:.1f}" cy="{py:.1f}" r="9" fill="#f85149" opacity="0.18"/>'
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="#f85149" stroke="{BG}" stroke-width="2"/></g>',
    ]
    return card(W, H, "\n".join(parts))


if __name__ == "__main__":
    cal = fetch()
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "activity.svg"), "w") as f:
        f.write(line_graph(cal))
    print(f"{cal['totalContributions']} contributions; wrote {OUT}/activity.svg")
