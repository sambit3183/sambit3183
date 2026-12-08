#!/usr/bin/env python3
"""Minimal 3-colour animated glass SVGs for the GitHub profile README.

  python build.py          -> demo data (72 contributions), works offline
  python build.py --live   -> real data from the GitHub GraphQL API (needs GH_TOKEN)
"""
import argparse, datetime as dt, html, json, math, os, random, urllib.request
from collections import Counter

USER = "sambit3183"
OUT = "assets"
SANS = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"
MONO = "'Fira Code','JetBrains Mono',Consolas,'Courier New',monospace"

# The whole palette: three colours.
BASE = "#66545e"     # muted mauve background
FG = "#f6e0b5"       # cream text and glass
AC = "#aa6f73"       # dusty rose accent
esc = html.escape


def cyc(s, T=14, rise=0.02, end=0.94):
    """Looping fade-in that starts at fraction s of the cycle."""
    return (f'<animate attributeName="opacity" values="0;0;1;1;0" '
            f'keyTimes="0;{s:.4f};{s + rise:.4f};{end};1" dur="{T}s" repeatCount="indefinite"/>')


def bg(w, h):
    s = f'<rect width="{w}" height="{h}" fill="{BASE}"/><g filter="url(#blur)" opacity=".9">'
    for x, y, r, vals, d in [(.22 * w, .35 * h, 140, "0 0;70 30;0 0", 18), (.80 * w, .80 * h, 120, "0 0;-80 -30;0 0", 22)]:
        s += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{AC}"><animateTransform attributeName="transform" '
              f'type="translate" values="{vals}" dur="{d}s" repeatCount="indefinite"/></circle>')
    return s + '</g>'


def svg(w, h, body, title):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>
<style>.s{{font-family:{SANS}}}.m{{font-family:{MONO}}}</style>
<linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{FG}" stop-opacity=".10"/><stop offset="1" stop-color="{FG}" stop-opacity=".02"/></linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{FG}" stop-opacity=".4"/><stop offset=".5" stop-color="{FG}" stop-opacity=".05"/><stop offset="1" stop-color="{FG}" stop-opacity=".2"/></linearGradient>
<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{FG}" stop-opacity="0"/><stop offset=".5" stop-color="{FG}" stop-opacity=".14"/><stop offset="1" stop-color="{FG}" stop-opacity="0"/></linearGradient>
<filter id="blur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="46"/></filter>
<filter id="soft" x="-20%" y="-20%" width="140%" height="160%"><feGaussianBlur stdDeviation="10"/></filter>
<clipPath id="clip"><rect width="{w}" height="{h}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#clip)">{bg(w, h)}{body}</g>
</svg>
'''


def glass(x, y, w, h, r=20, shadow=True):
    s = ''
    if shadow:
        s += f'<rect x="{x + 4}" y="{y + 12}" width="{w - 8}" height="{h - 8}" rx="{r}" fill="#000" opacity=".25" filter="url(#soft)"/>'
    return s + (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="url(#glass)" stroke="url(#rim)" stroke-width="1"/>'
                f'<path d="M{x + r} {y + 1.2}H{x + w - r}" stroke="{FG}" stroke-opacity=".35" stroke-linecap="round"/>')


def typing(lines, x, y, size=22, hold=1.8, typ=1.3, fill=FG):
    cw = size * .6
    step = typ + hold + .6
    T = len(lines) * step
    out = ''
    for i, t in enumerate(lines):
        W = len(t) * cw
        a = (i * step + .1) / T
        b = a + typ / T
        c = b + hold / T
        d = c + .25 / T
        kt = f"0;{a:.4f};{b:.4f};{c:.4f};{d:.4f};1"
        out += (f'<clipPath id="t{i}"><rect x="{x}" y="{y - size}" height="{size * 1.5:.0f}" width="0">'
                f'<animate attributeName="width" values="0;0;{W:.1f};{W:.1f};0;0" keyTimes="{kt}" dur="{T:.1f}s" repeatCount="indefinite"/></rect></clipPath>'
                f'<text class="m" x="{x}" y="{y}" font-size="{size}" textLength="{W:.1f}" lengthAdjust="spacingAndGlyphs" '
                f'fill="{fill}" clip-path="url(#t{i})">{esc(t)}</text>'
                f'<rect y="{y - size * .85:.1f}" width="2" height="{size:.1f}" fill="{FG}" opacity="0">'
                f'<animate attributeName="x" values="{x};{x};{x + W:.1f};{x + W:.1f};{x};{x}" keyTimes="{kt}" dur="{T:.1f}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" dur="{T:.1f}s" repeatCount="indefinite"/></rect>')
    return out


def header():
    w, h = 900, 260
    b = glass(40, 36, 820, 188)
    b += ('<g><animateTransform attributeName="transform" type="translate" values="0 20;0 0" dur="1s" fill="freeze" '
          'calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/><animate attributeName="opacity" values="0;1" dur="1s" fill="freeze"/>'
          f'<text class="s" x="76" y="104" font-size="16" fill="{FG}" fill-opacity=".55">Hey, I\'m</text>'
          f'<text class="s" x="74" y="156" font-size="50" font-weight="700" fill="{FG}">Sambit Ranjan Sahoo</text></g>')
    b += f'<text class="m" x="76" y="196" font-size="22" fill="{FG}" fill-opacity=".4">&gt;</text>'
    b += typing(["BSc Computer Science student", "Aspiring software developer",
                 "HTML, CSS, JavaScript, React", "Learning by building"], 102, 196)
    return svg(w, h, b, "Sambit Ranjan Sahoo - BSc Computer Science student and aspiring software developer")


def demo_data(end):
    start = end - dt.timedelta(days=364)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    days, d = [], start
    while d <= end:
        days.append(d)
        d += dt.timedelta(days=1)
    rnd = random.Random(2026)
    active = set()
    while len(active) < 38:
        s, L = rnd.randrange(len(days)), rnd.randint(1, 5)
        active.update(range(s, min(s + L, len(days))))
    active = sorted(rnd.sample(sorted(active), 38))
    cnt = {i: 1 for i in active}
    for _ in range(72 - 38):
        cnt[rnd.choice(active)] += 1
    flat = [(x, cnt.get(i, 0)) for i, x in enumerate(days)]
    return [flat[i:i + 7] for i in range(0, len(flat), 7)], 72


def live_data(token):
    q = ('query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions '
         'weeks{contributionDays{contributionCount date}}}}}}')
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": q, "variables": {"l": USER}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for d in w["contributionDays"]]
             for w in cal["weeks"]]
    return weeks, cal["totalContributions"]


def wrapped(weeks, total):
    w, h, T = 900, 440, 14
    flat = [d for wk in weeks for d in wk]
    active = [d for d in flat if d[1] > 0]
    best = max(flat, key=lambda d: d[1])
    streak = run = 0
    for _, n in flat:
        run = run + 1 if n > 0 else 0
        streak = max(streak, run)
    months = Counter()
    for d, n in flat:
        months[d.strftime("%b")] += n
    top_m, top_n = months.most_common(1)[0]
    mx = best[1]

    b = f'<text class="s" x="40" y="44" font-size="20" font-weight="700" fill="{FG}">2026 Wrapped</text>'
    b += glass(40, 62, 330, 190)
    N = 22
    vals = [round(total * (1 - (1 - k / N) ** 3)) for k in range(N + 1)]
    for k, v in enumerate(vals):
        t0 = .04 + .17 * (k / N)
        t1 = .04 + .17 * ((k + 1) / N) if k < N else .97
        kt = f"0;{t0:.4f};{t1:.4f}" if k else f"0;0.0001;{t1:.4f}"
        b += (f'<text class="s" x="62" y="168" font-size="104" font-weight="700" fill="{FG}" opacity="0">{v}'
              f'<animate attributeName="opacity" values="0;1;0" keyTimes="{kt}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"/></text>')
    b += (f'<rect x="66" y="190" width="36" height="3" rx="1.5" fill="{AC}"/>'
          f'<text class="s" x="66" y="222" font-size="16" fill="{FG}" fill-opacity=".7">contributions in the last year</text>')
    tiles = [("Active days", str(len(active)), f"of {len(flat)}"),
             ("Longest streak", str(streak), "days"),
             ("Best day", str(best[1]), best[0].strftime("%b %-d")),
             ("Busiest month", top_m, f"{top_n} contributions")]
    for i, (lab, val, sub) in enumerate(tiles):
        x, y = 390 + (i % 2) * 245, 62 + (i // 2) * 106
        b += (f'<g opacity="0">{cyc(.20 + i * .05)}{glass(x, y, 225, 84)}'
              f'<text class="s" x="{x + 22}" y="{y + 28}" font-size="12" fill="{FG}" fill-opacity=".55">{esc(lab)}</text>'
              f'<text class="s" x="{x + 22}" y="{y + 64}" font-size="32" font-weight="700" fill="{FG}">{esc(val)}</text>'
              f'<text class="s" x="{x + 22 + 19 * len(val) + 22}" y="{y + 64}" font-size="13" fill="{FG}" fill-opacity=".75">{esc(sub)}</text></g>')
    b += glass(40, 272, 820, 140)
    x0, y0 = 40 + (820 - len(weeks) * 13) / 2, 298
    ops = [.35, .55, .8, 1]
    for i, wk in enumerate(weeks):
        for j, (d, n) in enumerate(wk):
            x, y = x0 + i * 13, y0 + j * 13
            if n <= 0:
                b += f'<rect x="{x:.1f}" y="{y}" width="10" height="10" rx="2.5" fill="{FG}" fill-opacity=".06"/>'
            else:
                lv = min(3, max(0, math.ceil(4 * n / max(mx, 1)) - 1))
                b += (f'<rect x="{x:.1f}" y="{y}" width="10" height="10" rx="2.5" fill="{FG}" fill-opacity="{ops[lv]}" opacity="0">'
                      f'<title>{n} on {d.isoformat()}</title>{cyc(.30 + .30 * i / len(weeks), T, .015)}</rect>')
    return svg(w, h, b, f"{total} contributions in the last year")


def stack():
    w, h = 900, 130
    items = ["HTML5", "CSS3", "JavaScript", "React.js", "MySQL", "Git", "Excel"]
    widths = [len(t) * 9 + 46 for t in items]
    x = (w - sum(widths) - 14 * (len(items) - 1)) / 2
    b = ''
    for i, (t, pw) in enumerate(zip(items, widths)):
        b += (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="{3.6 + i * .3:.1f}s" '
              f'begin="-{i * .7:.1f}s" repeatCount="indefinite"/>{glass(x, 42, pw, 46, 23, shadow=False)}'
              f'<circle cx="{x + 22}" cy="65" r="4" fill="{AC}"/>'
              f'<text class="s" x="{x + 36}" y="70" font-size="15" fill="{FG}">{t}</text></g>')
        x += pw + 14
    return svg(w, h, b, "Tech stack: HTML5, CSS3, JavaScript, React.js, MySQL, Git, Excel")


def projects():
    w, h = 900, 190
    repos = [("Calculator", "HTML"), ("Portfolio", "HTML"), ("React 2026", "JavaScript"), ("React Project", "JavaScript")]
    cw, gap = 195, 20
    x0 = (w - 4 * cw - 3 * gap) / 2
    b = ''
    for i, (name, lang) in enumerate(repos):
        x, ch = x0 + i * (cw + gap), 110
        b += (f'<g transform="translate({x:.0f} 40)"><g opacity="0">{cyc(.02 + i * .04, 10)}{glass(0, 0, cw, ch)}'
              f'<clipPath id="c{i}"><rect width="{cw}" height="{ch}" rx="20"/></clipPath>'
              f'<g clip-path="url(#c{i})"><rect y="-10" width="46" height="{ch + 20}" fill="url(#shine)" transform="skewX(-18)" x="-90">'
              f'<animate attributeName="x" values="-90;{cw + 60};{cw + 60}" keyTimes="0;.35;1" dur="{6 + i * .6:.1f}s" begin="{i * .8:.1f}s" repeatCount="indefinite"/></rect></g>'
              f'<text class="s" x="22" y="52" font-size="20" font-weight="700" fill="{FG}">{esc(name)}</text>'
              f'<text class="s" x="22" y="82" font-size="13" fill="{FG}" fill-opacity=".7">{lang}</text></g></g>')
    return svg(w, h, b, "Pinned repositories: Calculator, Portfolio, React 2026, React Project")


def footer():
    w, h = 900, 120
    pts = " ".join(f"{x},{92 + 7 * math.sin(2 * math.pi * x / 450):.1f}" for x in range(0, 1801, 10))
    b = (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;-450 0" dur="12s" repeatCount="indefinite"/>'
         f'<polygon points="0,{h} {pts} 1800,{h}" fill="{AC}" fill-opacity=".7"/></g>'
         f'<text class="s" x="450" y="56" text-anchor="middle" font-size="22" font-weight="600" fill="{FG}">Keep learning. Keep building. Keep growing.</text>')
    return svg(w, h, b, "Keep learning. Keep building. Keep growing.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    live = ap.parse_args().live
    weeks, total = live_data(os.environ["GH_TOKEN"]) if live else demo_data(dt.date(2026, 12, 8))
    os.makedirs(OUT, exist_ok=True)
    for name, content in [("header", header()), ("wrapped", wrapped(weeks, total)), ("stack", stack()),
                          ("projects", projects()), ("footer", footer())]:
        with open(f"{OUT}/{name}.svg", "w", encoding="utf-8") as f:
            f.write(content)
    print("built", total, "contributions", "(live)" if live else "(demo)")
