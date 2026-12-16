#!/usr/bin/env python3
"""Generate the animated cyberpunk SVGs used by the profile README.

Usage:  python3 scripts/build_assets.py
Output: assets/*.svg (overwritten every run)

Everything is self-contained SVG with CSS/SMIL animation, because GitHub
renders README images through <img>, which blocks external fonts/images
but keeps animations running.
"""

import math
from xml.sax.saxutils import escape
import random
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

# ── Palette: cyberpunk neon ────────────────────────────────────────────────
BG = "#0d0221"
BG2 = "#1a0b3d"
PINK = "#ff2a6d"
CYAN = "#05d9e8"
YELLOW = "#f9f002"
PURPLE = "#9d4edd"
WHITE = "#f2f2ff"
MONO = "'JetBrains Mono','Fira Code','DejaVu Sans Mono',Consolas,monospace"
SANS = "'Orbitron','Segoe UI','Arial Black','DejaVu Sans',sans-serif"

random.seed(24)  # stable output → clean git diffs


def svg(w, h, body, style=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" fill="none">\n<style>{style}</style>\n{body}\n</svg>\n'
    )


GLOW = """
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="3.5" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="softglow" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="8"/>
</filter>"""


# ── Skill icons (embedded inline, ids namespaced) ──────────────────────────
_icon_cache: dict[str, str] = {}


def icon(name: str, size: int) -> str:
    if name not in _icon_cache:
        url = f"https://skillicons.dev/icons?i={name}"
        req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-builder"})
        raw = urllib.request.urlopen(req, timeout=30).read().decode()
        inner = re.search(r"<g[^>]*>\s*(<svg.*</svg>)\s*</g>", raw, re.S).group(1)
        inner = re.sub(r'id="([^"]+)"', rf'id="{name}-\1"', inner)
        inner = re.sub(r"url\(#([^)]+)\)", rf"url(#{name}-\1)", inner)
        inner = re.sub(r'href="#([^"]+)"', rf'href="#{name}-\1"', inner)
        _icon_cache[name] = inner
    s = _icon_cache[name]
    return re.sub(r'width="256" height="256"', f'width="{size}" height="{size}"', s, count=1)


# ── 1. Hero banner ─────────────────────────────────────────────────────────
def hero():
    W, H, HZ = 1000, 380, 262  # HZ = horizon line
    cx = W / 2
    parts = [f"""<defs>{GLOW}
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{BG}"/><stop offset=".7" stop-color="#2a0845"/><stop offset="1" stop-color="#4a0d5c"/>
</linearGradient>
<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{YELLOW}"/><stop offset=".55" stop-color="#ff7b00"/><stop offset="1" stop-color="{PINK}"/>
</linearGradient>
<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#2a0845"/><stop offset="1" stop-color="{BG}"/>
</linearGradient>
<linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".08"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/>
</linearGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".035"/></pattern>
<clipPath id="floorclip"><rect x="0" y="{HZ}" width="{W}" height="{H-HZ}"/></clipPath>
<mask id="sunmask"><rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>"""]
    # sun stripes that slide upward
    for i in range(7):
        parts.append(
            f'<rect class="stripe" style="animation-delay:-{i*0.6:.1f}s" x="{cx-130}" y="{HZ-4}" width="260" height="{3+i*0.6:.1f}" fill="#000"/>'
        )
    parts.append("</mask></defs>")
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')

    # stars
    for _ in range(70):
        x, y = random.uniform(0, W), random.uniform(0, HZ - 40)
        r = random.choice([0.6, 0.8, 1.1, 1.5])
        d = random.uniform(0, 4)
        col = random.choice([WHITE, WHITE, CYAN, PINK])
        parts.append(f'<circle class="star" style="animation-delay:-{d:.2f}s" cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{col}"/>')

    # sun
    parts.append(f'<circle cx="{cx}" cy="{HZ+4}" r="112" fill="{PINK}" opacity=".35" filter="url(#softglow)"/>')
    parts.append(f'<circle cx="{cx}" cy="{HZ+4}" r="94" fill="url(#sun)" mask="url(#sunmask)"/>')

    # skyline silhouettes with blinking windows
    def city(x0, x1, seed):
        rnd = random.Random(seed)
        out, x = [], x0
        while x < x1:
            bw, bh = rnd.randint(28, 62), rnd.randint(40, 150)
            out.append(f'<rect x="{x}" y="{HZ-bh}" width="{bw}" height="{bh}" fill="#12052b" stroke="{PINK}" stroke-opacity=".35"/>')
            for wy in range(HZ - bh + 8, HZ - 6, 12):
                for wx in range(x + 5, x + bw - 6, 9):
                    if rnd.random() < 0.28:
                        c = rnd.choice([CYAN, YELLOW, PINK])
                        out.append(f'<rect class="win" style="animation-delay:-{rnd.uniform(0,6):.1f}s" x="{wx}" y="{wy}" width="4" height="5" fill="{c}"/>')
            if rnd.random() < 0.3:
                out.append(f'<line x1="{x+bw/2}" y1="{HZ-bh}" x2="{x+bw/2}" y2="{HZ-bh-18}" stroke="{PINK}"/>'
                           f'<circle class="beacon" cx="{x+bw/2}" cy="{HZ-bh-19}" r="2.5" fill="{PINK}" filter="url(#glow)"/>')
            x += bw + rnd.randint(2, 10)
        return "".join(out)

    parts.append(city(0, 330, 1))
    parts.append(city(670, W, 2))

    # floor + perspective grid
    parts.append(f'<rect x="0" y="{HZ}" width="{W}" height="{H-HZ}" fill="url(#floor)"/>')
    parts.append(f'<g clip-path="url(#floorclip)" stroke="{CYAN}" stroke-width="1.2" opacity=".75">')
    for k in range(-14, 15):
        parts.append(f'<line x1="{cx}" y1="{HZ}" x2="{cx + k*160}" y2="{H+40}"/>')
    for i in range(8):
        parts.append(f'<line class="hl" style="animation-delay:-{i*0.35:.2f}s" x1="0" y1="{HZ}" x2="{W}" y2="{HZ}" stroke="{PINK}"/>')
    parts.append("</g>")
    parts.append(f'<line x1="0" y1="{HZ}" x2="{W}" y2="{HZ}" stroke="{PINK}" stroke-width="2" filter="url(#glow)"/>')

    # glitch title
    ty = 106
    t = f'font-family="{SANS}" font-size="104" font-weight="900" text-anchor="middle" letter-spacing="14"'
    parts.append(f'<g class="flick"><text class="gA" x="{cx}" y="{ty}" {t} fill="{CYAN}" opacity=".85">EDO</text>')
    parts.append(f'<text class="gB" x="{cx}" y="{ty}" {t} fill="{PINK}" opacity=".85">EDO</text>')
    parts.append(f'<text x="{cx}" y="{ty}" {t} fill="{WHITE}" filter="url(#glow)">EDO</text></g>')
    parts.append(f'<rect x="{cx-335}" y="{ty+19}" width="670" height="30" rx="15" fill="{BG}" fill-opacity=".8" stroke="{PINK}" stroke-opacity=".5"/>')
    parts.append(
        f'<text x="{cx}" y="{ty+40}" font-family="{MONO}" font-size="16" font-weight="700" text-anchor="middle" '
        f'letter-spacing="4" fill="{CYAN}" filter="url(#glow)">INFORMATICS @ ITB<tspan fill="{PINK}">  //  </tspan>'
        f'BUILDER<tspan fill="{PINK}">  //  </tspan>ML<tspan fill="{PINK}">  //  </tspan>SYSTEMS<tspan class="cur" fill="{YELLOW}">_</tspan></text>'
    )

    # overlays
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#scan)"/>')
    parts.append(f'<rect class="sweep" x="0" y="-120" width="{W}" height="120" fill="url(#sweep)"/>')
    parts.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" stroke="{PINK}" stroke-opacity=".5" stroke-width="2"/>')

    style = f"""
.star{{animation:tw 3.2s ease-in-out infinite}}
@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:1}}}}
.win{{animation:win 6s steps(1) infinite}}
@keyframes win{{0%,70%{{opacity:1}}71%,85%{{opacity:.1}}86%{{opacity:1}}}}
.beacon{{animation:tw 1.4s ease-in-out infinite}}
.stripe{{animation:stripe 4.2s linear infinite}}
@keyframes stripe{{from{{transform:translateY(0)}}to{{transform:translateY(-110px)}}}}
.hl{{animation:hl 2.8s cubic-bezier(.55,0,1,.45) infinite}}
@keyframes hl{{from{{transform:translateY(0);opacity:.2}}to{{transform:translateY({H-HZ}px);opacity:1}}}}
.gA{{animation:gA 3.5s steps(1) infinite}}
.gB{{animation:gB 3.5s steps(1) infinite}}
@keyframes gA{{0%,86%,100%{{transform:translate(0,0)}}88%{{transform:translate(-7px,2px)}}91%{{transform:translate(5px,-3px)}}94%{{transform:translate(-3px,0)}}97%{{transform:translate(2px,1px)}}}}
@keyframes gB{{0%,86%,100%{{transform:translate(0,0)}}88%{{transform:translate(7px,-2px)}}91%{{transform:translate(-5px,3px)}}94%{{transform:translate(4px,0)}}97%{{transform:translate(-2px,-1px)}}}}
.flick{{animation:flick 7s linear infinite}}
@keyframes flick{{0%,42%,44%,46%,100%{{opacity:1}}43%,45%{{opacity:.55}}}}
.cur{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.sweep{{animation:sweep 5s linear infinite}}
@keyframes sweep{{from{{transform:translateY(0)}}to{{transform:translateY({H+120}px)}}}}
"""
    return svg(W, H, "\n".join(parts), style)


# ── 2. Section headers ─────────────────────────────────────────────────────
def header(num: str, label: str):
    W, H = 1000, 64
    tx = 26
    label_w = len(f"{num} // {label}") * 16.5 + 62
    body = f"""<defs>{GLOW}
<linearGradient id="ln" gradientUnits="userSpaceOnUse" x1="{label_w}" y1="0" x2="{W-10}" y2="0"><stop offset="0" stop-color="{PINK}"/><stop offset=".5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient></defs>
<path d="M4 14 L14 4 M4 50 L14 60" stroke="{CYAN}" stroke-width="2"/>
<text class="fl" x="{tx}" y="42" font-family="{MONO}" font-size="26" font-weight="800" letter-spacing="2" fill="{WHITE}" filter="url(#glow)"><tspan fill="{PINK}">{num}</tspan><tspan fill="{CYAN}"> // </tspan>{label}<tspan class="cur" fill="{YELLOW}">█</tspan></text>
<line x1="{label_w}" y1="33" x2="{W-10}" y2="33" stroke="url(#ln)" stroke-width="2"/>
<circle class="dot" cx="{label_w}" cy="33" r="4" fill="{YELLOW}" filter="url(#glow)"/>"""
    style = f"""
.cur{{animation:blink 1.1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.fl{{animation:fl 5s linear infinite}}@keyframes fl{{0%,60%,64%,100%{{opacity:1}}62%{{opacity:.4}}}}
.dot{{animation:run 3.2s cubic-bezier(.6,0,.4,1) infinite}}
@keyframes run{{0%{{transform:translateX(0);opacity:0}}10%{{opacity:1}}85%{{opacity:1}}100%{{transform:translateX({W-10-label_w:.0f}px);opacity:0}}}}
"""
    return svg(W, H, body, style)


# ── 3. Animated terminal (about me) ────────────────────────────────────────
TERMINAL = [
    # (kind, text)  kind: cmd | out | hi
    ("cmd", "whoami"),
    ("out", "edo  ·  informatics @ ITB '24  ·  bandung, ID"),
    ("cmd", "cat focus.txt"),
    ("hi", "▸ full-stack     Go + React/TypeScript"),
    ("hi", "▸ machine learn  PyTorch · boosting · transformers"),
    ("hi", "▸ low-level      wrote a toy OS kernel in C/asm"),
    ("cmd", "now --building"),
    ("out", "NetBox → Containerlab CI  (network digital twin)"),
]


def terminal():
    W, LH, TOP, CH = 1000, 30, 70, 10.3
    H = TOP + LH * len(TERMINAL) + 34
    T = 18.0  # full loop seconds
    parts = [f"<defs>{GLOW}"]
    t, rows = 0.6, []
    for i, (kind, text) in enumerate(TERMINAL):
        y = TOP + i * LH
        full = (len(text) + (2 if kind == "cmd" else 0)) * CH + 14
        dur = len(text) * 0.06 if kind == "cmd" else 0.35
        s, e = t / T, (t + dur) / T
        parts.append(
            f'<clipPath id="c{i}"><rect x="30" y="{y-22}" height="{LH}" width="0">'
            f'<animate attributeName="width" dur="{T}s" repeatCount="indefinite" '
            f'values="0;0;{full:.0f};{full:.0f};0" keyTimes="0;{s:.4f};{e:.4f};0.95;1"/></rect></clipPath>'
        )
        rows.append((i, y, kind, text))
        t += dur + (0.25 if kind == "cmd" else 0.45)
    parts.append(f'<linearGradient id="tsw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".07"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>')
    parts.append("</defs>")
    parts.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{BG}" stroke="{CYAN}" stroke-opacity=".6" stroke-width="2"/>')
    parts.append(f'<rect x="1" y="1" width="{W-2}" height="38" rx="14" fill="{BG2}"/><rect x="1" y="26" width="{W-2}" height="13" fill="{BG2}"/>')
    for k, c in enumerate([PINK, YELLOW, CYAN]):
        parts.append(f'<circle cx="{26+k*22}" cy="20" r="6.5" fill="{c}"/>')
    parts.append(f'<text x="{W/2}" y="25" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{WHITE}" opacity=".6">edo@itb: ~/profile</text>')
    for i, y, kind, text in rows:
        f = f'font-family="{MONO}" font-size="17" xml:space="preserve"'
        if kind == "cmd":
            line = f'<tspan fill="{PINK}" font-weight="700">$ </tspan><tspan fill="{WHITE}">{text}</tspan>'
        elif kind == "hi":
            head, tail = text[:16], text[16:]
            line = f'<tspan fill="{YELLOW}">{head}</tspan><tspan fill="{CYAN}">{tail}</tspan>'
        else:
            line = f'<tspan fill="{CYAN}">{text}</tspan>'
        parts.append(f'<text x="34" y="{y}" {f} clip-path="url(#c{i})">{line}</text>')
    ly = TOP + LH * len(TERMINAL)
    parts.append(f'<text x="34" y="{ly}" font-family="{MONO}" font-size="17" font-weight="700" fill="{PINK}">$ <tspan class="cur" fill="{YELLOW}">█</tspan></text>')
    parts.append(f'<rect class="sweep" x="2" y="0" width="{W-4}" height="60" fill="url(#tsw)"/>')
    style = f"""
.cur{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.sweep{{animation:sweep 4s linear infinite}}@keyframes sweep{{from{{transform:translateY(-60px)}}to{{transform:translateY({H}px)}}}}
"""
    return svg(W, H, "\n".join(parts), style)


# ── 4. 3D tech orbit ───────────────────────────────────────────────────────
RINGS = [
    # (rx, ry, seconds/rev, direction, icon size, icons)
    (190, 62, 20, 1, 46, ["go", "ts", "py", "java", "c", "cpp", "js", "haskell"]),
    (320, 100, 30, -1, 50, ["react", "nextjs", "astro", "vite", "tailwind", "fastapi", "flask"]),
    (450, 138, 42, 1, 50, ["pytorch", "sklearn", "postgres", "mysql", "sqlite", "docker", "linux", "git", "cloudflare", "azure"]),
]


def orbit():
    W, H = 1000, 380
    cx, cy = W / 2, H / 2
    steps = 48
    style = [f"""
.ring{{animation:dash 6s linear infinite}}@keyframes dash{{to{{stroke-dashoffset:-60}}}}
.core{{animation:pulse 2.4s ease-in-out infinite;transform-origin:0 0}}
@keyframes pulse{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.08)}}}}
.wave{{animation:wave 3s ease-out infinite;transform-origin:0 0}}
@keyframes wave{{from{{transform:scale(.6);opacity:.9}}to{{transform:scale(2.6);opacity:0}}}}
.p{{animation:drift 9s linear infinite}}
@keyframes drift{{from{{transform:translateY(0);opacity:0}}20%{{opacity:.9}}to{{transform:translateY(-120px);opacity:0}}}}
"""]
    for r, (rx, ry, sec, d, size, _) in enumerate(RINGS):
        frames = []
        for k in range(steps + 1):
            th = d * 2 * math.pi * k / steps
            x, y = rx * math.cos(th), ry * math.sin(th)
            depth = (1 + math.sin(th)) / 2  # 0 = back, 1 = front
            sc = 0.62 + 0.38 * depth
            op = 0.3 + 0.7 * depth
            frames.append(f"{100*k/steps:.2f}%{{transform:translate({x:.1f}px,{y:.1f}px) scale({sc:.3f});opacity:{op:.2f}}}")
        style.append(f".o{r}{{animation:o{r} {sec}s linear infinite}}@keyframes o{r}{{{''.join(frames)}}}")

    parts = [f"""<defs>{GLOW}
<radialGradient id="bgg" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#2a0845"/><stop offset="1" stop-color="{BG}"/></radialGradient>
<linearGradient id="coreg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{PINK}"/><stop offset="1" stop-color="{PURPLE}"/></linearGradient>
</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="url(#bgg)" stroke="{PURPLE}" stroke-opacity=".6" stroke-width="2"/>"""]
    for _ in range(40):
        x, y = random.uniform(20, W - 20), random.uniform(60, H - 10)
        parts.append(f'<circle class="p" style="animation-delay:-{random.uniform(0,9):.1f}s" cx="{x:.0f}" cy="{y:.0f}" r="{random.choice([1,1.4,2])}" fill="{random.choice([CYAN,PINK,YELLOW])}"/>')
    parts.append(f'<g transform="translate({cx},{cy}) rotate(-7)">')
    cols = [CYAN, PINK, YELLOW]
    for r, (rx, ry, *_rest) in enumerate(RINGS):
        parts.append(f'<ellipse class="ring" rx="{rx}" ry="{ry}" stroke="{cols[r]}" stroke-opacity=".55" stroke-width="1.6" stroke-dasharray="6 9" filter="url(#glow)"/>')
    # core
    hexa = " ".join(f"{46*math.cos(math.pi/3*i+math.pi/6):.1f},{46*math.sin(math.pi/3*i+math.pi/6):.1f}" for i in range(6))
    parts.append(f'<circle class="wave" r="40" stroke="{PINK}" stroke-width="2"/><circle class="wave" style="animation-delay:-1.5s" r="40" stroke="{CYAN}" stroke-width="2"/>')
    parts.append(f'<g class="core"><polygon points="{hexa}" fill="url(#coreg)" stroke="{WHITE}" stroke-width="2" filter="url(#glow)"/>'
                 f'<text y="9" text-anchor="middle" font-family="{MONO}" font-size="26" font-weight="900" fill="{WHITE}">&lt;/&gt;</text></g>')
    for r, (rx, ry, sec, d, size, names) in enumerate(RINGS):
        n = len(names)
        for j, name in enumerate(names):
            delay = sec * j / n
            parts.append(
                f'<g class="o{r}" style="animation-delay:-{delay:.2f}s"><g transform="translate({-size/2},{-size/2})">{icon(name, size)}</g></g>'
            )
    parts.append("</g>")
    return svg(W, H, "\n".join(parts), "\n".join(style))


# ── 5. Project cards (with a tiny animated visual each) ────────────────────
def vis_db():
    out = []
    for i, c in enumerate([CYAN, PINK, YELLOW]):
        y = 40 + i * 34
        out.append(f'<g class="bob" style="animation-delay:-{i*0.4}s"><path d="M40 {y} v22 a40 11 0 0 0 80 0 v-22" fill="{BG2}" stroke="{c}" stroke-width="2"/>'
                   f'<ellipse cx="80" cy="{y}" rx="40" ry="11" fill="{BG}" stroke="{c}" stroke-width="2"/></g>')
    for k in range(4):
        out.append(f'<circle r="3.5" fill="{YELLOW}" filter="url(#glow)"><animateMotion dur="2.4s" begin="-{k*0.6}s" repeatCount="indefinite" path="M128 50 C150 70 150 110 128 130"/></circle>')
    return "".join(out)


def vis_net():
    pts = [(80, 30), (135, 80), (80, 135), (25, 80)]
    out = []
    for i in range(4):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 4]
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{PURPLE}" stroke-width="2"/>')
        out.append(f'<circle r="3.5" fill="{CYAN}" filter="url(#glow)"><animateMotion dur="1.6s" begin="-{i*0.4}s" repeatCount="indefinite" path="M{x1} {y1} L{x2} {y2}"/></circle>')
    for i, (x, y) in enumerate(pts):
        out.append(f'<rect class="blinkn" style="animation-delay:-{i*0.7}s" x="{x-14}" y="{y-11}" width="28" height="22" rx="5" fill="{BG2}" stroke="{PINK}" stroke-width="2"/>'
                   f'<text x="{x}" y="{y+4}" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{WHITE}">R{i+1}</text>')
    return "".join(out)


def vis_tree():
    nodes = [(80, 28), (45, 75), (115, 75), (25, 125), (65, 125), (95, 125), (135, 125)]
    edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
    out = [f'<line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" stroke="{PURPLE}" stroke-width="2"/>' for a, b in edges]
    for i, (x, y) in enumerate(nodes):  # BFS order lights up
        out.append(f'<circle cx="{x}" cy="{y}" r="12" fill="{BG2}" stroke="{CYAN}" stroke-width="2"/>'
                   f'<circle class="bfs" style="animation-delay:{i*0.45:.2f}s" cx="{x}" cy="{y}" r="7" fill="{YELLOW}" filter="url(#glow)"/>')
    return "".join(out)


def vis_moon():
    out = [f'<circle cx="80" cy="80" r="34" fill="{YELLOW}" filter="url(#glow)"/><circle cx="96" cy="70" r="30" fill="{BG}"/>']
    for k, c in enumerate([PINK, CYAN, PURPLE]):
        out.append(f'<g class="spin" style="animation-duration:{6+k*2}s"><rect x="{126+k*4}" y="72" width="10" height="18" rx="2" fill="{c}"/></g>')
    for _ in range(8):
        out.append(f'<circle class="tws" style="animation-delay:-{random.uniform(0,3):.1f}s" cx="{random.uniform(10,150):.0f}" cy="{random.uniform(10,150):.0f}" r="1.4" fill="{WHITE}"/>')
    return "".join(out)


def vis_chip():
    out = [f'<rect x="40" y="40" width="80" height="80" rx="8" fill="{BG2}" stroke="{CYAN}" stroke-width="2"/>']
    for k in range(5):
        p = 50 + k * 15
        for (x1, y1, x2, y2) in [(p, 40, p, 26), (p, 120, p, 134), (40, p, 26, p), (120, p, 134, p)]:
            out.append(f'<line class="pin" style="animation-delay:-{random.uniform(0,2):.1f}s" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{PINK}" stroke-width="3"/>')
    out.append(f'<text x="80" y="78" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="800" fill="{WHITE}">tapOS</text>'
               f'<text class="bootl" x="80" y="98" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{YELLOW}">booting…</text>')
    return "".join(out)


def vis_nn():
    layers = [[45, 80, 115], [30, 63, 97, 130], [60, 100]]
    xs = [25, 80, 135]
    out = []
    for li in range(2):
        for a in layers[li]:
            for b in layers[li + 1]:
                out.append(f'<line x1="{xs[li]}" y1="{a}" x2="{xs[li+1]}" y2="{b}" stroke="{PURPLE}" stroke-opacity=".6"/>')
                if random.random() < 0.45:
                    out.append(f'<circle r="2.6" fill="{YELLOW}"><animateMotion dur="1.8s" begin="-{random.uniform(0,1.8):.2f}s" repeatCount="indefinite" path="M{xs[li]} {a} L{xs[li+1]} {b}"/></circle>')
    for li, ys in enumerate(layers):
        for y in ys:
            out.append(f'<circle class="neur" style="animation-delay:-{random.uniform(0,2):.1f}s" cx="{xs[li]}" cy="{y}" r="9" fill="{BG2}" stroke="{[CYAN,PINK,YELLOW][li]}" stroke-width="2.5"/>')
    return "".join(out)


PROJECTS = [
    ("db", "DB PLATFORM", ["Shared DB access, schema", "explorer & safe migrations"], ["Go", "React", "Postgres"], CYAN, vis_db),
    ("sdn", "NET TWIN CI", ["Tests NetBox changes on a", "virtual FRR router lab"], ["Python", "FastAPI", "Clab"], PINK, vis_net),
    ("dom", "DOM VISUALIZER", ["CSS-selector search over", "the DOM with BFS / DFS"], ["Go", "Gin", "React"], YELLOW, vis_tree),
    ("lunar", "LUNARSHELF", ["E-library with LSA search", "& PCA cover similarity"], ["Go", "React", "SVD"], PURPLE, vis_moon),
    ("os", "tapOS", ["A tiny operating system", "kernel built from scratch"], ["C", "x86 asm"], CYAN, vis_chip),
    ("ml", "CANCEL PREDICTOR", ["5 ML models written", "from scratch in NumPy"], ["Python", "NumPy"], PINK, vis_nn),
]


def card(key, title, lines, chips, accent, vis):
    W, H = 480, 190
    per = 2 * (W - 4 + H - 4)
    fit = 'textLength="238" lengthAdjust="spacingAndGlyphs"' if len(title) * 18.5 > 238 else ""
    body = [f"""<defs>{GLOW}
<linearGradient id="cbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/></linearGradient></defs>
<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="14" fill="url(#cbg)" stroke="{accent}" stroke-opacity=".35" stroke-width="2"/>
<rect class="run" x="2" y="2" width="{W-4}" height="{H-4}" rx="14" stroke="{accent}" stroke-width="3" stroke-dasharray="{per*0.18:.0f} {per*0.82:.0f}" filter="url(#glow)"/>
<g transform="translate(14,15)">{vis()}</g>
<text x="190" y="58" {fit} font-family="{SANS}" font-size="23" font-weight="900" letter-spacing="1.5" fill="{WHITE}" filter="url(#glow)">{escape(title)}</text>
<line x1="190" y1="70" x2="{W-24}" y2="70" stroke="{accent}" stroke-opacity=".6"/>"""]
    for i, ln in enumerate(lines):
        body.append(f'<text x="190" y="{96+i*21}" font-family="{MONO}" font-size="14" fill="{WHITE}" opacity=".85">{escape(ln)}</text>')
    x = 190
    for c in chips:
        w = len(c) * 8.6 + 18
        body.append(f'<rect x="{x}" y="146" width="{w:.0f}" height="24" rx="12" fill="{accent}" fill-opacity=".14" stroke="{accent}"/>'
                    f'<text x="{x + w/2:.0f}" y="162.5" text-anchor="middle" font-family="{MONO}" font-size="12.5" font-weight="700" fill="{accent}">{escape(c)}</text>')
        x += w + 8
    body.append(f'<text x="{W-22}" y="36" text-anchor="end" font-family="{MONO}" font-size="16" fill="{accent}" class="arrow">↗</text>')
    style = f"""
.run{{animation:run 4s linear infinite}}@keyframes run{{to{{stroke-dashoffset:-{per}}}}}
.arrow{{animation:arr 1.6s ease-in-out infinite}}@keyframes arr{{50%{{transform:translate(3px,-3px)}}}}
.bob{{animation:bob 2.4s ease-in-out infinite}}@keyframes bob{{50%{{transform:translateY(-4px)}}}}
.blinkn{{animation:bn 2.8s steps(1) infinite}}@keyframes bn{{0%,80%{{stroke:{PINK}}}81%,100%{{stroke:{YELLOW};fill:#3a2a00}}}}
.bfs{{opacity:0;animation:bfs 4.5s linear infinite}}@keyframes bfs{{0%{{opacity:0}}4%,60%{{opacity:1}}70%,100%{{opacity:0}}}}
.spin{{transform-origin:80px 80px;animation:spin 6s linear infinite}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
.tws{{animation:tw 2.5s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.1}}}}
.pin{{animation:pin 1.8s steps(1) infinite}}@keyframes pin{{50%{{stroke:{CYAN}}}}}
.bootl{{animation:tw 1.2s steps(1) infinite}}
.neur{{animation:neur 2s ease-in-out infinite}}@keyframes neur{{50%{{fill:{PINK};fill-opacity:.6}}}}
"""
    return svg(W, H, "\n".join(body), style)


# ── 6. Connect buttons ─────────────────────────────────────────────────────
def globe(accent):
    """Spinning wireframe globe (40×40) for links without a brand logo."""
    meridians = "".join(
        f'<ellipse cx="20" cy="20" rx="17" ry="17" stroke="{accent}" stroke-width="1.6">'
        f'<animate attributeName="rx" values="17;0;17" dur="3s" begin="-{k*1.5}s" repeatCount="indefinite"/></ellipse>'
        for k in range(2)
    )
    return (
        f'<rect width="40" height="40" rx="9" fill="{BG2}"/>'
        f'<circle cx="20" cy="20" r="17" stroke="{accent}" stroke-width="2" filter="url(#glow)"/>{meridians}'
        f'<path d="M3 20 H37 M6 11.5 H34 M6 28.5 H34" stroke="{accent}" stroke-width="1.3" opacity=".8"/>'
    )


def button(name, label, accent):
    W, H = 260, 70
    glyph = globe(accent) if name == "globe" else icon(name, 40)
    body = f"""<defs>{GLOW}</defs>
<rect class="glowb" x="4" y="4" width="{W-8}" height="{H-8}" rx="16" fill="{BG}" stroke="{accent}" stroke-width="2.5" filter="url(#glow)"/>
<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="16" fill="{BG}" stroke="{accent}" stroke-width="2"/>
<g transform="translate(18,15)">{glyph}</g>
<text x="74" y="43" font-family="{MONO}" font-size="19" font-weight="800" letter-spacing="1" fill="{WHITE}">{label}<tspan class="cur" fill="{accent}">_</tspan></text>"""
    style = f"""
.glowb{{animation:g 2s ease-in-out infinite}}@keyframes g{{50%{{opacity:.25}}}}
.cur{{animation:b 1s steps(1) infinite}}@keyframes b{{50%{{opacity:0}}}}"""
    return svg(W, H, body, style)


# ── 7. Footer waves ────────────────────────────────────────────────────────
def footer():
    W, H = 1000, 150

    def wave(amp, y, length):
        d = f"M0 {y}"
        x = 0
        while x < 2 * W + length:
            d += f" q{length/4} {-amp} {length/2} 0 t{length/2} 0"
            x += length
        return d + f" V{H} H0 Z"

    body = f"""<defs>{GLOW}
<linearGradient id="fw" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{PINK}"/><stop offset="1" stop-color="{YELLOW}"/></linearGradient></defs>
<path class="w1" d="{wave(16, 70, 250)}" fill="url(#fw)" opacity=".25"/>
<path class="w2" d="{wave(12, 88, 200)}" fill="url(#fw)" opacity=".45"/>
<path class="w3" d="{wave(9, 104, 160)}" fill="{BG2}"/>
<text x="{W/2}" y="136" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="5" fill="{CYAN}" class="fl">// END_OF_TRANSMISSION</text>"""
    style = """
.w1{animation:mv 14s linear infinite}.w2{animation:mv 9s linear infinite reverse}.w3{animation:mv 6s linear infinite}
@keyframes mv{from{transform:translateX(0)}to{transform:translateX(-500px)}}
.fl{animation:fl 3s steps(1) infinite}@keyframes fl{0%,70%{opacity:1}72%{opacity:.3}74%,100%{opacity:1}}"""
    return svg(W, H, body, style)


def main():
    OUT.mkdir(exist_ok=True)
    files = {
        "hero.svg": hero(),
        "terminal.svg": terminal(),
        "orbit.svg": orbit(),
        "footer.svg": footer(),
        "btn-github.svg": button("github", "GITHUB", CYAN),
        "btn-linkedin.svg": button("linkedin", "LINKEDIN", PINK),
        "btn-instagram.svg": button("instagram", "INSTAGRAM", PURPLE),
        "btn-portfolio.svg": button("globe", "PORTFOLIO", YELLOW),
    }
    for i, label in enumerate(["WHO_AM_I", "TECH_ORBIT", "PROJECTS", "ACTIVITY", "CONNECT"], 1):
        files[f"h{i}.svg"] = header(f"0{i}", label)
    for key, *rest in PROJECTS:
        files[f"card-{key}.svg"] = card(key, *rest)
    for name, content in files.items():
        (OUT / name).write_text(content)
        print(f"{name:20s} {len(content)/1024:6.1f} KB")


if __name__ == "__main__":
    main()
