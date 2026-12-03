#!/usr/bin/env python3
"""Draw profile.svg: one green phosphor terminal, from data/profile.json.

The words below are the hand-written part; every number is fetched.
STATIC=1 drops the animation (for a PNG preview).
"""
import html
import json
import os

# ---- the hand-written part -------------------------------------------------
ABOUT = [
    ("role", "full-stack developer"),
    ("langs", "Rust · TypeScript · Python · Solidity"),
    ("believe", "decentralize everything, AI = <3"),
    ("into", "decentralization, local AI, robots"),
    ("also", "onchain trading, gardening"),
]
PROJECTS = [  # (repo, one line); shown by live star count
    ("trading-platform", "Solana DEX and Hyperliquid trading services"),
    ("dungeondraft-mcp", "lets Claude build maps in a running Dungeondraft"),
    ("wallet-tools", "Solana wallet CLI with encrypted mnemonics"),
]
# ---------------------------------------------------------------------------

W = 860
G = "#39ff6a"      # phosphor
MID = "#25b04a"
DIM = "#1a7a35"
BG = "#040a05"
PANE = "#071209"
EDGE = "#134d24"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
STATIC = os.environ.get("STATIC") == "1"

GLYPHS = {  # 5x7 pixel letters for the logo
    "b": ["X....", "X....", "XXXX.", "X...X", "X...X", "X...X", "XXXX."],
    "r": [".....", ".....", "X.XXX", "XX...", "X....", "X....", "X...."],
    "a": [".....", ".....", ".XXX.", "....X", ".XXXX", "X...X", ".XXXX"],
    "n": [".....", ".....", "XXXX.", "X...X", "X...X", "X...X", "X...X"],
}

CSS = (
    "@keyframes on{to{opacity:1}}"
    ".t{opacity:0;animation:on .01s linear forwards}"
    "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
    ".r{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:rise .4s ease-out forwards}"
    "@keyframes blink{50%{opacity:0}}"
    ".k{animation:blink 1.1s steps(1) infinite}"
    "@keyframes sweep{from{transform:translateY(-60px)}to{transform:translateY(var(--h))}}"
    ".s{animation:sweep 6s linear infinite}"
    "@keyframes flick{0%,100%{opacity:1}50%{opacity:.96}}"
    ".fl{animation:flick .15s infinite}"
    "@media (prefers-reduced-motion:reduce){.t,.r{animation:none;opacity:1;transform:none}.k,.s,.fl{animation:none}.s{display:none}}"
)


def esc(s):
    return html.escape(str(s), quote=False)


def at(cls, delay):
    return "" if STATIC else f' class="{cls}" style="animation-delay:{delay:.2f}s"'


class Term:
    """Lays lines down the pane and times each one."""

    def __init__(self):
        self.out, self.t = [], 0.3

    def typed(self, x, y, cmd):
        s = (f'<text x="{x}" y="{y}" xml:space="preserve"><tspan fill="{MID}">bran@github</tspan>'
             f'<tspan fill="{DIM}">:~$ </tspan>')
        for c in cmd:
            s += f'<tspan{at("t", self.t)} fill="{G}">{esc(c)}</tspan>'
            self.t += 0.045
        self.out.append(s + "</text>")
        self.t += 0.25

    def line(self, svg, step=0.06):
        self.out.append(svg.replace("<g>", f'<g{at("t", self.t)}>', 1))
        self.t += step


def main():
    p = json.load(open("data/profile.json"))
    T = Term()
    y = 42
    T.typed(28, y, "neofetch")

    # logo, left
    px, top = 12, y + 76
    lx = 34
    logo = []
    for i, ch in enumerate("bran"):
        for r, row in enumerate(GLYPHS[ch]):
            for c, cell in enumerate(row):
                if cell == "X":
                    logo.append(f'<rect x="{lx + (i * 6 + c) * px}" y="{top + r * px}" '
                                f'width="{px - 1}" height="{px - 1}" fill="{G}"/>')
    T.line("<g>" + "".join(logo) + "</g>", 0.2)

    # info, right
    rows = ABOUT + [("since", p["since"]),
                    ("stars", f'{p["stars"]} across {p["public_repos"]} public repos')]
    ix = 370
    T.line(f'<g><text x="{ix}" y="{y + 36}" font-weight="700" fill="{G}">bran<tspan fill="{DIM}">@</tspan>github</text>'
           f'<text x="{ix}" y="{y + 54}" fill="{DIM}">{"-" * 15}</text></g>')
    for i, (k, v) in enumerate(rows):
        T.line(f'<g><text x="{ix}" y="{y + 78 + i * 21}" xml:space="preserve">'
               f'<tspan fill="{MID}">{k.ljust(9)}</tspan><tspan fill="{G}">{esc(v)}</tspan></text></g>')
    y += 78 + len(rows) * 21 + 22

    # projects
    T.typed(28, y, "ls --sort=stars ~/projects")
    shown = sorted(PROJECTS, key=lambda r: -p["repos"].get(r[0], {}).get("stars", 0))
    for i, (name, desc) in enumerate(shown):
        r = p["repos"].get(name, {})
        yy = y + 30 + i * 24
        T.line(f'<g><text x="58" y="{yy}" text-anchor="end" fill="{G}">{r.get("stars", 0)}<tspan fill="{MID}">★</tspan></text>'
               f'<text x="72" y="{yy}" font-weight="700" fill="{G}">{esc(name)}</text>'
               f'<text x="300" y="{yy}" fill="{DIM}">{esc(r.get("language") or "")}</text>'
               f'<text x="400" y="{yy}" fill="{MID}">{esc(desc)}</text></g>')
    y += 30 + len(shown) * 24 + 18

    # contributions, one bar a week
    T.typed(28, y, "git log --since=1.year | spark")
    weeks = p["weeks"]
    peak = max(weeks) or 1
    bx, bw, base, bh = 34, (W - 68) / len(weeks), y + 74, 52
    bars = []
    for i, n in enumerate(weeks):
        h = max(2, n / peak * bh) if n else 1
        fill = G if n else EDGE
        bars.append(f'<rect{at("r", T.t + i * 0.012)} x="{bx + i * bw:.1f}" y="{base - h:.1f}" '
                    f'width="{bw - 2:.1f}" height="{h:.1f}" fill="{fill}"/>')
    T.out += bars
    T.t += len(weeks) * 0.012 + 0.2
    T.line(f'<g><text x="34" y="{base + 24}" xml:space="preserve" fill="{G}">{p["contributions"]}'
           f'<tspan fill="{MID}"> contributions in the last year · busiest week {peak}</tspan></text>'
           f'<text x="{W - 34}" y="{base + 24}" text-anchor="end" fill="{DIM}">refreshed {p["fetched"]}</text></g>')
    y = base + 52

    # prompt and cursor
    T.typed(28, y, "")
    cur = f'<rect{"" if STATIC else f" class=\"k\""} x="155" y="{y - 12}" width="8" height="15" fill="{G}"/>'
    T.out.append(cur if STATIC else f'<g{at("t", T.t)}>{cur}</g>')

    H = y + 24
    scan = "".join(f'<rect y="{i}" width="{W}" height="1" fill="#000" opacity=".28"/>' for i in range(0, H, 3))
    sweep = "" if STATIC else (f'<rect class="s" style="--h:{H}px" width="{W}" height="60" '
                               f'fill="url(#sw)" opacity=".07"/>')
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'font-family="{FONT}" font-size="13">'
        + ("" if STATIC else f"<style>{CSS}</style>")
        + f'<defs><filter id="glow" x="-5%" y="-5%" width="110%" height="110%">'
          f'<feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/>'
          f'<feMergeNode in="SourceGraphic"/></feMerge></filter>'
          f'<radialGradient id="vig" cx="50%" cy="50%" r="75%"><stop offset="60%" stop-color="#000" stop-opacity="0"/>'
          f'<stop offset="100%" stop-color="#000" stop-opacity=".55"/></radialGradient>'
          f'<linearGradient id="sw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{G}" stop-opacity="0"/>'
          f'<stop offset="1" stop-color="{G}"/></linearGradient>'
          f'<clipPath id="c"><rect width="{W}" height="{H}" rx="12"/></clipPath></defs>'
        + f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/>'
        + f'<rect x="6" y="6" width="{W - 12}" height="{H - 12}" rx="10" fill="{PANE}" stroke="{EDGE}"/>'
        + f'<g filter="url(#glow)"{"" if STATIC else " class=\"fl\""}>' + "\n".join(T.out) + "</g>"
        + scan + sweep + f'<rect width="{W}" height="{H}" fill="url(#vig)"/></g></svg>'
    )
    with open("profile.svg", "w") as f:
        f.write(svg)
    print(f"wrote profile.svg ({len(svg)} bytes, {H}px tall)")


if __name__ == "__main__":
    main()
