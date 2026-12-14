#!/usr/bin/env python3
"""Render Wanderer's Lantern, a standalone SVG for the GitHub README."""
import argparse
import html
import unicodedata
from pathlib import Path

W, H = 800, 294
FONT = "system-ui, 'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', sans-serif"
MONO = "ui-monospace, 'Cascadia Code', Consolas, monospace"
PALETTES = {
    "dark": ("#202A30", "#2B3940", "#45565B", "#EFF1E7", "#B5C3BA", "#91B8AD", "#F5CE8C", "#263338"),
    "light": ("#F4EFE2", "#EAE4D5", "#C3C1AA", "#2A3A39", "#4E6560", "#466E63", "#906122", "#E1D9C7"),
}
MODES = {
    "idle": ("LISTEN", "0", "M-22 6q4-7 8 0m28 0q4-7 8 0", "·"),
    "wave": ("WELCOME", "-7", "M-22 6q4-8 8 0m28 0q4-8 8 0", "+"),
    "coding": ("ASSEMBLE", "-5", "M-21 0v7m39-7v7", "//"),
    "thinking": ("OBSERVE", "8", "M-20 0v6m40-8v10", "?"),
    "running": ("ROAM", "-10", "M-21 1v6m40-6v6", "»"),
    "celebrating": ("FOUND", "-9", "M-24 6q5-9 10 0m27 0q5-9 10 0", "✧"),
    "building": ("MAKE", "-4", "M-22 0v8m40-8v8", "#"),
    "ship": ("SIGNAL", "5", "M-23 6q5-7 10 0m27 0q5-7 10 0", "↑"),
    "sleeping": ("REST", "10", "M-22 6q4 4 8 0m28 0q4 4 8 0", "z"),
}
ACTIONS = list(MODES)

def esc(s):
    return html.escape(str(s), quote=True)

def clean(s):
    return " ".join("".join(ch for ch in str(s) if unicodedata.category(ch) not in {"Cc", "Cf", "Cs"} or ch.isspace()).split())

def wrap_text(line, width=27, max_lines=3):
    lines, current, used = [], "", 0
    for ch in clean(line):
        cell = 2 if unicodedata.east_asian_width(ch) in {"W", "F"} else 1
        if used + cell > width:
            lines.append(current.strip())
            current, used = "", 0
        current += ch
        used += cell
    if current:
        lines.append(current.strip())
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][:-1].rstrip() + "…"
    return lines or ["…"]

def render_svg(action="idle", line="我把今天没解开的题放进灯里。", theme="dark", motion=True):
    bg, panel, edge, ink, muted, leaf, amber, glass = PALETTES[theme]
    mode, tilt, eyes, mark = MODES.get(action, MODES["idle"])
    lines = wrap_text(line)
    drift = '<animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" keyTimes="0;.5;1" calcMode="spline" keySplines=".42 0 .58 1;.42 0 .58 1" dur="5.8s" repeatCount="indefinite"/>' if motion else ""
    twinkle = '<animate attributeName="opacity" values=".38;.88;.38" dur="4.7s" repeatCount="indefinite"/>' if motion else ""
    blink = '<animate attributeName="opacity" values="1;1;.15;1;1" keyTimes="0;.82;.84;.86;1" dur="6.3s" repeatCount="indefinite"/>' if motion and action != "sleeping" else ""
    words = "".join(f'<text x="374" y="{131 + i * 28}" font-size="21" fill="{ink}">{esc(txt)}</text>' for i, txt in enumerate(lines))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc" font-family="{esc(FONT)}">
<title id="title">Wanderer’s Lantern · {mode}</title><desc id="desc">{esc(clean(line))}</desc>
<defs><radialGradient id="lamp"><stop stop-color="{amber}" stop-opacity=".20"/><stop offset="1" stop-color="{amber}" stop-opacity="0"/></radialGradient></defs>
<rect x="1" y="1" width="798" height="292" rx="17" fill="{bg}" stroke="{edge}"/>
<path d="M26 215c33-5 57-33 94-29s56 11 93-11 61-16 99-38M26 229c36-5 61-29 96-23s59 2 90-14 59-19 100-33M26 245c42-10 65-24 97-20s63-2 91-14 52-21 98-28" fill="none" stroke="{edge}" opacity=".68"/>
<ellipse cx="165" cy="133" rx="118" ry="103" fill="url(#lamp)"/>
<ellipse cx="165" cy="130" rx="117" ry="63" fill="none" stroke="{leaf}" stroke-dasharray="2 6" opacity=".43" transform="rotate(-20 165 130)"/>
<circle cx="251" cy="81" r="4" fill="{amber}" opacity=".60">{twinkle}</circle>
<circle cx="61" cy="146" r="3" fill="{leaf}"/><circle cx="249" cy="169" r="2" fill="{leaf}"/>
<path d="M70 69v16m-8-8h16m200 8v12m-6-6h12" stroke="{leaf}" stroke-width="1.2" opacity=".68"/>
<ellipse cx="165" cy="216" rx="57" ry="9" fill="{glass}" stroke="{edge}" opacity=".7"/>
<g>{drift}<g transform="translate(165 132) rotate({tilt})">
<path d="M-14 36L-32 58l32 7 32-7-18-22" fill="{panel}" stroke="{leaf}" stroke-width="1.4"/>
<path d="M-58 6l-12 20 19-7m109-13l12 20-19-7" fill="{panel}" stroke="{leaf}" stroke-width="1.4"/>
<path d="M0-68v12m0 0-15 17m15-17 15 17" fill="none" stroke="{leaf}" stroke-width="1.8" stroke-linecap="round"/>
<circle cx="0" cy="-71" r="4" fill="{amber}"/>
<path d="M-30-41h60l25 24v43L30 46h-60l-25-20v-43z" fill="{panel}" stroke="{leaf}" stroke-width="2"/>
<path d="M-28-30h56l15 15v33l-15 14h-56l-15-14v-33z" fill="{glass}" stroke="{edge}" stroke-width="1.5"/>
<path d="{eyes}" fill="none" stroke="{amber}" stroke-width="3.8" stroke-linecap="round">{blink}</path>
<path d="M-4 17q4 3 8 0" fill="none" stroke="{leaf}" stroke-width="1.5" stroke-linecap="round"/>
<path d="M-29 37h15m43 0h-15" stroke="{leaf}" opacity=".55"/>
</g></g>
<text x="164" y="253" text-anchor="middle" font-family="{esc(MONO)}" font-size="12" letter-spacing="2" fill="{muted}">FIELD UNIT 01</text>
<path d="M324 42v208" stroke="{edge}" stroke-dasharray="2 6"/>
<rect x="350" y="39" width="420" height="216" rx="13" fill="{panel}" stroke="{edge}"/>
<circle cx="375" cy="65" r="3.5" fill="{leaf}"/><text x="389" y="69" font-family="{esc(MONO)}" font-size="12" letter-spacing="1.8" fill="{muted}">WANDERER'S LANTERN</text>
<text x="747" y="69" text-anchor="end" font-family="{esc(MONO)}" font-size="13" fill="{amber}">{esc(mark)}</text>
<path d="M374 89h372" stroke="{edge}"/>
{words}
<path d="M374 209h372" stroke="{edge}"/><text x="374" y="234" font-family="{esc(MONO)}" font-size="12" letter-spacing="2" fill="{leaf}">{mode}</text>
<text x="747" y="234" text-anchor="end" font-family="{esc(MONO)}" font-size="11" fill="{muted}">FIELD NOTES</text>
</svg>
'''

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--action", default="idle", choices=ACTIONS)
    p.add_argument("--line", default="我把今天没解开的题放进灯里。")
    p.add_argument("--theme", default="dark", choices=PALETTES)
    p.add_argument("--static", action="store_true")
    p.add_argument("-o", "--out", default="robot.svg", type=Path)
    args = p.parse_args()
    args.out.write_text(render_svg(args.action, args.line, args.theme, not args.static), encoding="utf-8")

if __name__ == "__main__":
    main()
