"""Pure Python: generate animated SVGs (CSS inside the SVG) + update the project table in README.md.
Usage: GH_USER=username [GITHUB_TOKEN=xxx] python generate.py
Uses only the Python standard library."""
import datetime, json, os, random, re, sys, urllib.request
from collections import Counter
from html import escape

USER = os.environ.get("GH_USER", "0xmanda")
TOKEN = os.environ.get("GITHUB_TOKEN")
RECENT_COUNT = 5  # jumlah repo di tabel "Latest Projects"
# repo yang tidak ditampilkan di tabel (repo profil ini dan repo website/portofolio)
EXCLUDE = {USER.lower(), f"{USER}.github.io".lower()}
TAGLINES = [
    "Website & App Developer",
    "CSS • JavaScript • Python",
    "Flutter • Swift • SwiftUI",
    "PHP • C • C++ • C# • Lua",
    "Objective-C • Theos • Logos",
    "Hackintosh • OpenCore • macOS",
    "React • Bootstrap • Tailwind CSS",
    "Building things that people use",
]

# ---------- GitHub API ----------
def api(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json", "User-Agent": "profile-gen"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def fetch():
    user = api(f"https://api.github.com/users/{USER}")
    repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&sort=created&direction=desc")
    repos = [r for r in repos if not r["fork"]]
    langs = Counter(r["language"] for r in repos if r["language"])
    recent = sorted((r for r in repos if r["name"].lower() not in EXCLUDE),
                    key=lambda r: r["created_at"] or "", reverse=True)[:RECENT_COUNT]
    return {
        "name": user.get("name") or USER,
        "repos": user["public_repos"],
        "followers": user["followers"],
        "stars": sum(r["stargazers_count"] for r in repos),
        "langs": langs.most_common(5),
        "recent": recent,
    }

# ---------- Header SVG ----------
def header_svg():
    W, H = 900, 240
    n = len(TAGLINES)
    win, cycle = 100 / n, 3 * n
    css, body = "", ""
    for i, text in enumerate(TAGLINES):
        w = round(len(text) * 13.2) + 8
        s, e, end = i * win, i * win + win * 0.55, (i + 1) * win
        pre = max(s - 0.01, 0)
        css += (
            f"@keyframes t{i}{{0%,{s:.2f}%{{width:0}}{e:.2f}%,{end-0.5:.2f}%{{width:{w}px}}{end:.2f}%,100%{{width:0}}}}"
            f".c{i}{{animation:t{i} {cycle}s steps({len(text)},end) infinite}}"
            f"@keyframes m{i}{{0%,{pre:.2f}%{{opacity:0;transform:translateX(0)}}"
            f"{s:.2f}%{{opacity:1;transform:translateX(0)}}"
            f"{e:.2f}%,{end-0.5:.2f}%{{opacity:1;transform:translateX({w}px)}}"
            f"{end:.2f}%,100%{{opacity:0;transform:translateX(0)}}}}"
            f".m{i}{{animation:m{i} {cycle}s steps({len(text)},end) infinite}}"
        )
        body += (
            f'<clipPath id="k{i}"><rect class="c{i}" x="60" y="108" height="40" width="0"/></clipPath>'
            f'<text x="60" y="138" class="line" clip-path="url(#k{i})">{escape(text)}</text>'
            f'<g class="m{i}" opacity="0"><rect class="blink" x="60" y="116" width="3" height="26" rx="1.5" fill="#58a6ff"/></g>'
        )
    rnd = random.Random(7)
    dots = ""
    for _ in range(20):
        x, y, r = rnd.randint(20, 880), rnd.randint(15, 160), rnd.choice([1.5, 2, 2.5, 3])
        dots += (f'<circle class="dot" cx="{x}" cy="{y}" r="{r}" fill="#9ecbff" '
                 f'style="animation-delay:-{rnd.uniform(0,4):.1f}s;animation-duration:{rnd.uniform(3,6):.1f}s"/>')
    wave = lambda y: (f"M0 {y} Q112 {y-30} 225 {y} T450 {y} T675 {y} T900 {y} T1125 {y} T1350 {y} V240 H0Z")
    static_css = """
.title{font:800 40px 'Segoe UI',Arial,sans-serif;animation:float 3s ease-in-out infinite alternate}
.line{font:600 22px 'Courier New',monospace;fill:#e6edf3}
.ghost{font:800 110px 'Courier New',monospace;fill:#fff;opacity:.05}
.blink{animation:blink 1s steps(1) infinite}
.dot{animation-name:tw;animation-timing-function:ease-in-out;animation-iteration-count:infinite;animation-direction:alternate;opacity:.15}
.w1{animation:wv 7s linear infinite}
.w2{animation:wv 11s linear infinite reverse}
@keyframes wv{to{transform:translateX(-450px)}}
@keyframes blink{50%{opacity:0}}
@keyframes float{from{transform:translateY(0)}to{transform:translateY(-4px)}}
@keyframes tw{from{opacity:.1;transform:translateY(0)}to{opacity:.9;transform:translateY(-8px)}}
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f0c29"/><stop offset=".5" stop-color="#302b63"/><stop offset="1" stop-color="#24243e"/></linearGradient>
<linearGradient id="tg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#58a6ff"/><stop offset=".55" stop-color="#d2a8ff"/><stop offset="1" stop-color="#ff7eb6"/></linearGradient>
<clipPath id="round"><rect width="{W}" height="{H}" rx="20"/></clipPath>
</defs>
<style>{static_css}{css}</style>
<g clip-path="url(#round)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{dots}
<text x="640" y="170" class="ghost">&lt;/&gt;</text>
<g class="w1"><path d="{wave(200)}" fill="#58a6ff" opacity=".18"/></g>
<g class="w2"><path d="{wave(215)}" fill="#d2a8ff" opacity=".18"/></g>
<text x="60" y="80" class="title" fill="url(#tg)">Hi, I'm {escape(USER)} 👋</text>
{body}
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="20" fill="none" stroke="#3b3f6b"/>
</svg>"""

# ---------- Stats SVG ----------
def stats_svg(d=None):
    d = d or {"name": USER, "repos": "–", "stars": "–", "followers": "–", "langs": []}
    pal = [("#58a6ff", "#1f6feb"), ("#3fb950", "#238636"), ("#d2a8ff", "#8957e5"),
           ("#ff7b72", "#da3633"), ("#e3b341", "#9e6a03")]
    tiles_def = [("📦", "Repositories", d["repos"], "#58a6ff"),
                 ("⭐", "Total Stars", d["stars"], "#e3b341"),
                 ("👥", "Followers", d["followers"], "#3fb950")]
    tiles = ""
    for i, (ic, lb, v, c) in enumerate(tiles_def):
        x = 30 + i * 255
        tiles += (
            f'<g class="tile" style="animation-delay:{i*0.2}s">'
            f'<rect x="{x}" y="75" width="235" height="95" rx="14" fill="#161b22" stroke="#30363d"/>'
            f'<rect x="{x+14}" y="75" width="207" height="4" rx="2" fill="{c}"/>'
            f'<text x="{x+20}" y="127" class="num" fill="{c}">{v}</text>'
            f'<text x="{x+20}" y="154" class="lbl">{ic} {lb}</text></g>')
    langs = d["langs"]
    total = sum(c for _, c in langs) or 1
    defs, rows = "", ""
    for i, (lang, cnt) in enumerate(langs):
        y = 236 + i * 34
        w = max(8, int(500 * cnt / total))
        a, b = pal[i % 5]
        defs += f'<linearGradient id="g{i}" x1="0" x2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
        rows += (
            f'<text x="40" y="{y+12}" class="lbl2">{escape(lang)}</text>'
            f'<rect x="170" y="{y}" width="500" height="14" rx="7" fill="#21262d"/>'
            f'<rect class="bar" x="170" y="{y}" height="14" rx="7" fill="url(#g{i})" '
            f'style="--w:{w}px;animation-delay:{0.6+i*0.2}s"/>'
            f'<text x="690" y="{y+12}" class="lbl2">{round(100*cnt/total)}%</text>')
    if not langs:
        rows = '<text x="40" y="248" class="lbl">Language data appears after the Python workflow runs.</text>'
    H = 236 + max(len(langs), 1) * 34 + 38
    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{H}" viewBox="0 0 800 {H}">
<defs>
<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#58a6ff"/><stop offset=".5" stop-color="#d2a8ff"/><stop offset="1" stop-color="#ff7eb6"/></linearGradient>
<linearGradient id="hd" x1="0" x2="1"><stop offset="0" stop-color="#58a6ff"/><stop offset="1" stop-color="#d2a8ff"/></linearGradient>
{defs}
</defs>
<style>
.hd{{font:800 22px 'Segoe UI',Arial,sans-serif}}
.num{{font:800 36px 'Segoe UI',Arial,sans-serif}}
.lbl{{font:500 14px 'Segoe UI',Arial,sans-serif;fill:#8b949e}}
.lbl2{{font:600 14px 'Segoe UI',Arial,sans-serif;fill:#c9d1d9}}
.sec{{font:700 15px 'Segoe UI',Arial,sans-serif;fill:#c9d1d9;letter-spacing:1px}}
.tile{{opacity:0;animation:rise .7s ease forwards}}
.bar{{width:0;animation:grow 1.2s cubic-bezier(.2,.8,.2,1) forwards}}
.pulse{{animation:pulse 2s ease-in-out infinite}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
@keyframes grow{{to{{width:var(--w)}}}}
@keyframes pulse{{50%{{opacity:.25}}}}
</style>
<rect x="1" y="1" width="798" height="{H-2}" rx="18" fill="#0d1117" stroke="url(#bd)" stroke-width="2"/>
<circle class="pulse" cx="40" cy="42" r="5" fill="#3fb950"/>
<text x="56" y="49" class="hd" fill="url(#hd)">{escape(str(d['name']))} · GitHub Stats</text>
<rect x="30" y="62" width="740" height="1" fill="#30363d"/>
{tiles}
<text x="40" y="212" class="sec">TOP LANGUAGES</text>
{rows}
<text x="40" y="{H-16}" class="lbl">Auto-updated with Python • {today}</text>
</svg>"""

# ---------- Update the "Latest Projects" table in README.md ----------
def update_readme(recent, path="README.md"):
    rows = []
    for r in recent:
        desc = (r["description"] or "-").replace("|", "\\|")
        rows.append(f"| [{r['name']}]({r['html_url']}) | {desc} | "
                    f"{r['language'] or '-'} | ⭐ {r['stargazers_count']} | {r['created_at'][:10]} |")
    table = "\n".join(["| Repo | Description | Language | Stars | Created |", "|---|---|---|---|---|", *rows])
    md = open(path, encoding="utf-8").read()
    pattern = re.compile(r"<!--REPOS:START-->.*?<!--REPOS:END-->", re.S)
    if not pattern.search(md):
        raise SystemExit("REPOS markers not found in README.md")
    md = pattern.sub(lambda _: f"<!--REPOS:START-->\n{table}\n<!--REPOS:END-->", md)
    open(path, "w", encoding="utf-8").write(md)

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    open("assets/header.svg", "w", encoding="utf-8").write(header_svg())
    print("OK: assets/header.svg")
    try:
        data = fetch()
    except Exception as e:  # header is still generated if the API fails
        print(f"FAILED to fetch GitHub data: {e}", file=sys.stderr)
        if not os.path.exists("assets/stats.svg"):
            open("assets/stats.svg", "w", encoding="utf-8").write(stats_svg())
        sys.exit(1)
    open("assets/stats.svg", "w", encoding="utf-8").write(stats_svg(data))
    update_readme(data["recent"])
    print("OK: assets/stats.svg, README.md")
