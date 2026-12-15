"""Murni Python: generate SVG animasi (CSS) + update tabel proyek di README.md.
Usage: GH_USER=username [GITHUB_TOKEN=xxx] python generate.py
Only uses Python standard library."""
import json, os, re, urllib.request
from collections import Counter
from html import escape

USER = os.environ.get("GH_USER", "Brahmandawijnaya")
TOKEN = os.environ.get("GITHUB_TOKEN")
TAGLINES = [
    "Website & App Developer",
    "CSS • JavaScript • Python",
    "Flutter • Swift • SwiftUI",
    "PHP • C • C++ • C# • Lua",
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
    repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    repos = [r for r in repos if not r["fork"]]
    langs = Counter(r["language"] for r in repos if r["language"])
    recent = sorted(
        (r for r in repos if r["name"].lower() != USER.lower()),
        key=lambda r: r["pushed_at"] or "", reverse=True)[:5]
    return {
        "recent": recent,
        "name": user.get("name") or USER,
        "repos": user["public_repos"],
        "followers": user["followers"],
        "stars": sum(r["stargazers_count"] for r in repos),
        "langs": langs.most_common(5),
    }

# ---------- Header SVG: efek mengetik ----------
def header_svg():
    n, win, cycle = len(TAGLINES), 100 / len(TAGLINES), 3 * len(TAGLINES)
    css, body = "", ""
    for i, text in enumerate(TAGLINES):
        w = len(text) * 13 + 10
        s, e, end = i * win, i * win + win * 0.55, (i + 1) * win
        css += (
            f"@keyframes t{i}{{0%,{s:.2f}%{{width:0}}"
            f"{e:.2f}%,{end - 0.5:.2f}%{{width:{w}px}}{end:.2f}%,100%{{width:0}}}}"
            f".c{i}{{animation:t{i} {cycle}s steps({len(text)},end) infinite}}"
        )
        body += (
            f'<clipPath id="k{i}"><rect class="c{i}" x="60" y="70" height="40" width="0"/></clipPath>'
            f'<text x="60" y="98" class="line" clip-path="url(#k{i})">{escape(text)}</text>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="200" viewBox="0 0 900 200">
<style>
.bg{{fill:#0d1117}}
.title{{font:700 38px 'Segoe UI',sans-serif;fill:#58a6ff;animation:glow 3s ease-in-out infinite alternate}}
.line{{font:500 22px 'Courier New',monospace;fill:#c9d1d9}}
.cursor{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes glow{{from{{fill:#58a6ff}}to{{fill:#d2a8ff}}}}
{css}
</style>
<rect class="bg" width="900" height="200" rx="14"/>
<text x="60" y="55" class="title">Hi, I'm {escape(USER)} 👋</text>
{body}
</svg>"""

# ---------- Stats SVG: kartu statistik + bar bahasa ----------
def stats_svg(d):
    colors = ["#58a6ff", "#3fb950", "#d2a8ff", "#f78166", "#e3b341"]
    total = sum(c for _, c in d["langs"]) or 1
    items = [("Repositories", d["repos"]), ("Stars", d["stars"]), ("Followers", d["followers"])]
    stat = "".join(
        f'<g class="fade" style="animation-delay:{i*0.2}s"><text x="{40+i*270}" y="85" class="num">{v}</text>'
        f'<text x="{40+i*270}" y="108" class="lbl">{k}</text></g>'
        for i, (k, v) in enumerate(items))
    bars = ""
    for i, (lang, cnt) in enumerate(d["langs"]):
        y = 150 + i * 30
        w = int(520 * cnt / total)
        bars += (
            f'<text x="40" y="{y+12}" class="lbl">{escape(lang)}</text>'
            f'<rect x="170" y="{y}" height="14" rx="7" fill="#21262d" width="520"/>'
            f'<rect class="bar" x="170" y="{y}" height="14" rx="7" fill="{colors[i%5]}" '
            f'style="--w:{w}px;animation-delay:{0.6+i*0.2}s"/>'
            f'<text x="705" y="{y+12}" class="lbl">{cnt*100//total}%</text>')
    h = 150 + len(d["langs"]) * 30 + 20
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{h}" viewBox="0 0 800 {h}">
<style>
.bg{{fill:#0d1117;stroke:#30363d}}
.hd{{font:700 20px 'Segoe UI',sans-serif;fill:#c9d1d9}}
.num{{font:700 34px 'Segoe UI',sans-serif;fill:#58a6ff}}
.lbl{{font:14px 'Segoe UI',sans-serif;fill:#8b949e}}
.fade{{opacity:0;animation:fade .8s ease forwards}}
.bar{{width:0;animation:grow 1.2s ease forwards}}
@keyframes fade{{to{{opacity:1}}}}
@keyframes grow{{to{{width:var(--w)}}}}
</style>
<rect class="bg" x=".5" y=".5" width="799" height="{h-1}" rx="14"/>
<text x="40" y="45" class="hd">{escape(d['name'])} · GitHub Stats</text>
{stat}
{bars}
</svg>"""

# ---------- Update tabel "Proyek Terbaru" di README.md ----------
def update_readme(recent, path="README.md"):
    rows = []
    for r in recent:
        desc = (r["description"] or "-").replace("|", "\\|")
        rows.append(f"| [{r['name']}]({r['html_url']}) | {desc} | "
                    f"{r['language'] or '-'} | ⭐ {r['stargazers_count']} |")
    table = "\n".join(["| Repo | Deskripsi | Bahasa | Star |", "|---|---|---|---|", *rows])
    md = open(path, encoding="utf-8").read()
    pattern = re.compile(r"<!--REPOS:START-->.*?<!--REPOS:END-->", re.S)
    if not pattern.search(md):
        raise SystemExit("Marker REPOS tidak ditemukan di README.md")
    md = pattern.sub(lambda _: f"<!--REPOS:START-->\n{table}\n<!--REPOS:END-->", md)
    open(path, "w", encoding="utf-8").write(md)

if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    data = fetch()
    open("assets/header.svg", "w", encoding="utf-8").write(header_svg())
    open("assets/stats.svg", "w", encoding="utf-8").write(stats_svg(data))
    update_readme(data["recent"])
    print("OK: assets/header.svg, assets/stats.svg, README.md")
