"""Generate the Cyberpunk 2077-inspired GitHub profile visuals and project table.
Usage: GH_USER=username GITHUB_TOKEN=xxx python generate.py
Uses only the Python standard library.
"""
import datetime
import json
import os
import random
import re
import sys
import urllib.request
from collections import Counter
from html import escape

USER = os.environ.get("GH_USER", "0xmanda")
TOKEN = os.environ.get("GITHUB_TOKEN")
RECENT_COUNT = 5
EXCLUDE = {USER.lower(), f"{USER}.github.io".lower()}

YELLOW = "#fcee0a"
CYAN = "#00f0ff"
MAGENTA = "#ff2a6d"
DARK = "#07090f"
PANEL = "#0b1220"

TAGLINES = [
    "WEB / APP DEVELOPER",
    "OBJECTIVE-C / THEOS / LOGOS",
    "FLUTTER / SWIFT / SWIFTUI",
    "PHP / PYTHON / JAVASCRIPT",
    "BUILDING TOOLS FOR THE REAL WORLD",
    "WELCOME TO MY NIGHT CITY",
]


# ---------- GitHub API ----------
def api(url):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "0xmanda-profile-generator",
    })
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def fetch():
    user = api(f"https://api.github.com/users/{USER}")
    repos = api(
        f"https://api.github.com/users/{USER}/repos"
        "?per_page=100&type=owner&sort=created&direction=desc"
    )
    repos = [repo for repo in repos if not repo["fork"]]
    languages = Counter(repo["language"] for repo in repos if repo["language"])
    recent = sorted(
        (repo for repo in repos if repo["name"].lower() not in EXCLUDE),
        key=lambda repo: repo["created_at"] or "",
        reverse=True,
    )[:RECENT_COUNT]
    return {
        "name": user.get("name") or USER,
        "repos": user["public_repos"],
        "followers": user["followers"],
        "stars": sum(repo["stargazers_count"] for repo in repos),
        "langs": languages.most_common(5),
        "recent": recent,
    }


# ---------- Header SVG ----------
def header_svg():
    width, height = 1000, 280
    count = len(TAGLINES)
    segment = 100 / count
    cycle = 3 * count
    css, typewriter = "", ""

    for index, tagline in enumerate(TAGLINES):
        text_width = round(len(tagline) * 13.2) + 10
        start = index * segment
        finish = start + segment * 0.55
        end = (index + 1) * segment
        previous = max(start - 0.01, 0)

        css += (
            f"@keyframes type{index}{{0%,{start:.2f}%{{width:0}}"
            f"{finish:.2f}%,{end - 0.5:.2f}%{{width:{text_width}px}}"
            f"{end:.2f}%,100%{{width:0}}}}"
            f".clip{index}{{animation:type{index} {cycle}s steps({len(tagline)},end) infinite}}"
            f"@keyframes caret{index}{{0%,{previous:.2f}%{{opacity:0;transform:translateX(0)}}"
            f"{start:.2f}%{{opacity:1;transform:translateX(0)}}"
            f"{finish:.2f}%,{end - 0.5:.2f}%{{opacity:1;transform:translateX({text_width}px)}}"
            f"{end:.2f}%,100%{{opacity:0;transform:translateX(0)}}}}"
            f".caret{index}{{animation:caret{index} {cycle}s steps({len(tagline)},end) infinite}}"
        )
        typewriter += (
            f'<clipPath id="text-clip-{index}"><rect class="clip{index}" '
            f'x="58" y="174" width="0" height="40"/></clipPath>'
            f'<text x="58" y="202" class="tagline" clip-path="url(#text-clip-{index})">'
            f'{escape(tagline)}</text>'
            f'<g class="caret{index}" opacity="0"><rect x="58" y="180" width="3" '
            f'height="27" rx="1" fill="{CYAN}"/></g>'
        )

    rng = random.Random(2077)
    particles = ""
    for _ in range(28):
        x = rng.randint(18, 980)
        y = rng.randint(15, 235)
        radius = rng.choice([1, 1.5, 2, 2.5])
        delay = rng.uniform(0, 5)
        duration = rng.uniform(2.5, 5.5)
        particles += (
            f'<circle class="particle" cx="{x}" cy="{y}" r="{radius}" '
            f'fill="{CYAN}" style="animation-delay:-{delay:.1f}s;'
            f'animation-duration:{duration:.1f}s"/>'
        )

    buildings = ""
    skyline = [
        (0, 38, 75), (44, 48, 106), (100, 34, 68), (143, 55, 126),
        (207, 40, 87), (255, 58, 112), (322, 35, 72), (366, 54, 138),
        (430, 38, 91), (476, 52, 116), (536, 35, 75), (580, 56, 132),
        (645, 40, 94), (693, 50, 119), (751, 36, 80), (794, 58, 143),
        (860, 38, 91), (906, 48, 111), (962, 38, 76),
    ]
    for index, (x, building_width, building_height) in enumerate(skyline):
        y = 248 - building_height
        fill = "#0b1422" if index % 2 else "#101327"
        buildings += (
            f'<rect x="{x}" y="{y}" width="{building_width}" '
            f'height="{building_height}" fill="{fill}" stroke="#14263a" stroke-width="1"/>'
        )
        for row in range(max(1, building_height // 22)):
            for col in range(max(1, building_width // 15)):
                wx = x + 7 + col * 14
                wy = y + 10 + row * 20
                if wx < x + building_width - 3 and wy < 244:
                    color = YELLOW if (index + row + col) % 5 == 0 else CYAN
                    buildings += (
                        f'<rect x="{wx}" y="{wy}" width="4" height="7" '
                        f'fill="{color}" opacity=".32"/>'
                    )

    static_css = """
.title{font:700 68px 'Ubuntu Mono','DejaVu Sans Mono','Liberation Mono',monospace;letter-spacing:3px}
.title-shadow{font:700 68px 'Ubuntu Mono','DejaVu Sans Mono','Liberation Mono',monospace;letter-spacing:3px;opacity:.55}
.eyebrow{font:700 13px 'Courier New',monospace;letter-spacing:3px}
.subtitle{font:600 14px 'Courier New',monospace;letter-spacing:2px}
.tagline{font:700 20px 'Courier New',monospace;fill:#f4f7fb}
.particle{opacity:.18;animation:twinkle 3s ease-in-out infinite alternate}
.scan{opacity:.12}
.wave-a{animation:wave 8s linear infinite}
.wave-b{animation:wave 12s linear infinite reverse}
.status-light{animation:blink 1.3s steps(1) infinite}
@keyframes wave{to{transform:translateX(-500px)}}
@keyframes blink{50%{opacity:.15}}
@keyframes twinkle{from{opacity:.12;transform:translateY(0)}to{opacity:.8;transform:translateY(-7px)}}
"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<defs>
  <linearGradient id="night-bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#05070d"/>
    <stop offset=".55" stop-color="#0b1020"/>
    <stop offset="1" stop-color="#1c0a20"/>
  </linearGradient>
  <linearGradient id="neon-title" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{YELLOW}"/>
    <stop offset=".52" stop-color="#fff58a"/>
    <stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
  <pattern id="city-grid" width="42" height="42" patternUnits="userSpaceOnUse">
    <path d="M42 0H0V42" fill="none" stroke="#1c3448" stroke-width="1"/>
  </pattern>
  <pattern id="scanlines" width="3" height="5" patternUnits="userSpaceOnUse">
    <rect width="3" height="1" fill="#d7faff"/>
  </pattern>
  <clipPath id="round"><rect width="{width}" height="{height}" rx="15"/></clipPath>
</defs>
<style>{static_css}{css}</style>
<g clip-path="url(#round)">
  <rect width="{width}" height="{height}" fill="url(#night-bg)"/>
  <rect width="{width}" height="{height}" fill="url(#city-grid)" opacity=".48"/>
  <path d="M0 210L210 125L390 205L560 105L760 205L1000 105V280H0Z" fill="#09101b" opacity=".65"/>
  {particles}
  {buildings}
  <path class="wave-a" d="M0 237L250 237L310 222L365 237L600 237L660 215L720 237L1000 237V280H0Z" fill="{CYAN}" opacity=".08"/>
  <path class="wave-b" d="M0 248L300 248L360 232L420 248L700 248L770 228L830 248L1000 248V280H0Z" fill="{MAGENTA}" opacity=".12"/>
  <rect width="{width}" height="{height}" fill="url(#scanlines)" class="scan"/>
  <path d="M35 30H250M35 30V54M965 30H750M965 30V54M35 250H250M35 250V226M965 250H750M965 250V226" fill="none" stroke="{CYAN}" stroke-width="1.5" opacity=".75"/>
  <text x="58" y="52" class="eyebrow" fill="{CYAN}">NIGHT CITY // 2077 // PERSONAL DATA TERMINAL</text>
  <rect x="811" y="37" width="132" height="28" rx="2" fill="#101b24" stroke="{YELLOW}"/>
  <circle class="status-light" cx="827" cy="51" r="4" fill="{YELLOW}"/>
  <text x="839" y="55" class="eyebrow" fill="{YELLOW}" style="font-size:10px;letter-spacing:1px">PROFILE ONLINE</text>
  <text x="60" y="128" class="title-shadow" fill="{MAGENTA}">{escape(USER.lower())}</text>
  <text x="56" y="124" class="title" fill="url(#neon-title)">{escape(USER.lower())}</text>
  <text x="60" y="151" class="subtitle" fill="{CYAN}">WEB / APP DEVELOPER  ·  iOS TWEAK ENGINEER</text>
  {typewriter}
  <path d="M58 220H430" stroke="{YELLOW}" stroke-width="2"/>
  <text x="58" y="245" class="eyebrow" fill="#a6b7c9" style="font-size:10px;letter-spacing:1.5px">ACCESS GRANTED // BUILDING THE FUTURE, ONE COMMIT AT A TIME</text>
  <text x="945" y="245" text-anchor="end" class="eyebrow" fill="{MAGENTA}" style="font-size:10px">ID: 0X-2077</text>
</g>
<rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="15" fill="none" stroke="{CYAN}" stroke-opacity=".7"/>
</svg>"""


# ---------- Statistics SVG ----------
def stats_svg(data=None):
    data = data or {
        "name": USER,
        "repos": "—",
        "stars": "—",
        "followers": "—",
        "langs": [],
    }
    palette = [
        (YELLOW, "#b7a900"),
        (CYAN, "#087f91"),
        (MAGENTA, "#9c1644"),
        ("#b3ff5c", "#448d22"),
        ("#b58cff", "#6840a5"),
    ]
    tiles_data = [
        ("PUBLIC REPOSITORIES", data["repos"], YELLOW),
        ("TOTAL STARS", data["stars"], CYAN),
        ("FOLLOWERS", data["followers"], MAGENTA),
    ]

    tiles = ""
    for index, (label, value, accent) in enumerate(tiles_data):
        x = 30 + index * 255
        tiles += (
            f'<g class="tile" style="animation-delay:{index * 0.16}s">'
            f'<rect x="{x}" y="78" width="235" height="96" rx="5" '
            f'fill="{PANEL}" stroke="{accent}" stroke-opacity=".65"/>'
            f'<path d="M{x} 78H{x + 70}L{x + 82} 84H{x + 235}" '
            f'fill="none" stroke="{accent}" stroke-width="3"/>'
            f'<text x="{x + 18}" y="132" class="number" fill="{accent}">{escape(str(value))}</text>'
            f'<text x="{x + 18}" y="156" class="label">{escape(label)}</text>'
            f'</g>'
        )

    languages = data["langs"]
    total = sum(count for _, count in languages) or 1
    gradients, rows = "", ""
    for index, (language, count) in enumerate(languages):
        y = 238 + index * 34
        bar_width = max(8, int(500 * count / total))
        start_color, end_color = palette[index % len(palette)]
        gradients += (
            f'<linearGradient id="language-{index}" x1="0" x2="1">'
            f'<stop offset="0" stop-color="{start_color}"/>'
            f'<stop offset="1" stop-color="{end_color}"/>'
            f'</linearGradient>'
        )
        rows += (
            f'<text x="40" y="{y + 12}" class="language">{escape(language)}</text>'
            f'<rect x="185" y="{y}" width="500" height="13" rx="2" fill="#172231"/>'
            f'<rect class="bar" x="185" y="{y}" height="13" rx="2" '
            f'fill="url(#language-{index})" style="--bar-width:{bar_width}px;'
            f'animation-delay:{0.5 + index * 0.15}s"/>'
            f'<text x="704" y="{y + 12}" class="percentage">{round(100 * count / total)}%</text>'
        )

    if not languages:
        rows = (
            '<text x="40" y="252" class="label">'
            'Language data will appear after the profile workflow runs.</text>'
        )

    height = 238 + max(len(languages), 1) * 34 + 42
    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{height}" viewBox="0 0 800 {height}">
<defs>
  <linearGradient id="frame" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{YELLOW}"/>
    <stop offset=".5" stop-color="{CYAN}"/>
    <stop offset="1" stop-color="{MAGENTA}"/>
  </linearGradient>
  <linearGradient id="heading" x1="0" x2="1">
    <stop offset="0" stop-color="{YELLOW}"/>
    <stop offset="1" stop-color="{CYAN}"/>
  </linearGradient>
  {gradients}
</defs>
<style>
.heading{{font:700 21px 'Ubuntu Mono','DejaVu Sans Mono','Liberation Mono',monospace;letter-spacing:1.5px}}
.number{{font:900 36px 'Arial Black','Segoe UI',Arial,sans-serif}}
.label{{font:600 12px 'Courier New',monospace;fill:#9eafc2;letter-spacing:1px}}
.language{{font:600 14px 'Courier New',monospace;fill:#e4edf7}}
.percentage{{font:700 13px 'Courier New',monospace;fill:{CYAN}}}
.tile{{opacity:0;animation:rise .65s ease forwards}}
.bar{{width:0;animation:grow 1.15s cubic-bezier(.2,.8,.2,1) forwards}}
.online{{animation:pulse 1.8s ease-in-out infinite}}
@keyframes rise{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}
@keyframes grow{{to{{width:var(--bar-width)}}}}
@keyframes pulse{{50%{{opacity:.25}}}}
</style>
<rect x="1" y="1" width="798" height="{height-2}" rx="8" fill="{DARK}" stroke="url(#frame)" stroke-width="2"/>
<path d="M18 18H150M18 18V40M782 18H650M782 18V40" stroke="{CYAN}" fill="none" opacity=".8"/>
<circle class="online" cx="42" cy="48" r="5" fill="{YELLOW}"/>
<text x="58" y="55" class="heading" fill="url(#heading)">{escape(str(data['name']).lower())} // NETRUNNER METRICS</text>
<text x="760" y="53" text-anchor="end" class="label" fill="{MAGENTA}">LIVE DATA / NC-2077</text>
<path d="M30 66H770" stroke="#23384b"/>
{tiles}
<text x="40" y="218" class="label" fill="{YELLOW}">01 / TOP LANGUAGES</text>
{rows}
<text x="40" y="{height-16}" class="label">SYSTEM UPDATE // PYTHON + GITHUB ACTIONS // {today}</text>
</svg>"""


# ---------- Update the recent-projects table ----------
def update_readme(recent, path="README.md"):
    rows = []
    for repo in recent:
        description = (repo["description"] or "-").replace("|", "\\|")
        rows.append(
            f"| [{repo['name']}]({repo['html_url']}) | {description} | "
            f"{repo['language'] or '-'} | ⭐ {repo['stargazers_count']} | "
            f"{repo['created_at'][:10]} |"
        )

    table = "\n".join([
        "| Repo | Description | Language | Stars | Created |",
        "|---|---|---|---|---|",
        *rows,
    ])
    with open(path, encoding="utf-8") as file:
        markdown = file.read()

    marker = re.compile(r"<!--REPOS:START-->.*?<!--REPOS:END-->", re.S)
    if not marker.search(markdown):
        raise SystemExit("REPOS markers not found in README.md")

    markdown = marker.sub(
        lambda _: f"<!--REPOS:START-->\n{table}\n<!--REPOS:END-->",
        markdown,
    )
    with open(path, "w", encoding="utf-8") as file:
        file.write(markdown)


if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    with open("assets/header-terminal.svg", "w", encoding="utf-8") as file:
        file.write(header_svg())
    print("OK: assets/header.svg")

    try:
        profile_data = fetch()
    except Exception as error:
        print(f"FAILED to fetch GitHub data: {error}", file=sys.stderr)
        if not os.path.exists("assets/stats-terminal.svg"):
            with open("assets/stats-terminal.svg", "w", encoding="utf-8") as file:
                file.write(stats_svg())
        sys.exit(1)

    with open("assets/stats-terminal.svg", "w", encoding="utf-8") as file:
        file.write(stats_svg(profile_data))
    update_readme(profile_data["recent"])
    print("OK: assets/stats.svg, README.md")
