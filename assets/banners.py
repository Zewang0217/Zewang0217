#!/usr/bin/env python3
"""Build the four local README banner assets (no third-party endpoint)."""
from pathlib import Path
from robot import PALETTES

ROOT = Path(__file__).resolve().parent

def banner(theme, footer=False):
    bg, panel, edge, ink, muted, leaf, amber, glass = PALETTES[theme]
    if footer:
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="58" viewBox="0 0 800 58">
<rect x="1" y="1" width="798" height="56" rx="12" fill="{bg}" stroke="{edge}"/>
<path d="M18 40c97 3 149-25 233-19s168 20 252 14 196-25 279-13M18 46c94 0 157-20 234-16s172 19 254 14 194-20 276-13" fill="none" stroke="{edge}"/>
<path d="M235 15l5 5-5 5-5-5zm339 18l4 4-4 4-4-4z" fill="{amber}"/>
<circle cx="400" cy="29" r="3" fill="{leaf}"/>
</svg>
'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="214" viewBox="0 0 800 214" role="img" aria-labelledby="title desc">
<title id="title">Zewang · Field Notes of a Wanderer</title><desc id="desc">A quiet contour map with a glowing lantern on the trail.</desc>
<rect x="1" y="1" width="798" height="212" rx="17" fill="{bg}" stroke="{edge}"/>
<path d="M414 180c100-3 120-80 217-67 57 8 88 25 152 1m-370 80c103-7 128-76 217-66 62 8 91 23 153 4m-350 68c96-10 121-62 194-57 65 4 92 26 156 5m-330 56c78-14 107-48 175-47 59 2 95 25 155 9" fill="none" stroke="{edge}"/>
<ellipse cx="636" cy="111" rx="120" ry="59" transform="rotate(-16 636 111)" fill="none" stroke="{leaf}" stroke-dasharray="2 6" opacity=".65"/>
<circle cx="633" cy="104" r="46" fill="{amber}" opacity=".10"/><circle cx="633" cy="104" r="33" fill="{amber}" opacity=".14"/>
<path d="M633 73l26 31-26 31-26-31z" fill="{panel}" stroke="{amber}" stroke-width="2"/>
<path d="M633 82l18 22-18 22-18-22z" fill="{amber}" opacity=".80"/>
<path d="M633 43v13m-6-6h12m76 15v10m-5-5h10" stroke="{leaf}" stroke-linecap="round"/>
<circle cx="729" cy="98" r="3" fill="{amber}"/>
<circle cx="546" cy="136" r="3" fill="{leaf}"/>
<text x="43" y="52" fill="{leaf}" font-family="monospace" font-size="12" letter-spacing="3.5">FIELD NOTES OF A WANDERER</text>
<text x="42" y="113" fill="{ink}" font-family="system-ui,sans-serif" font-size="57" font-weight="700">Zewang</text>
<text x="45" y="153" fill="{muted}" font-family="system-ui,sans-serif" font-size="17">Agents · Systems · Play</text>
<path d="M45 179h24m8 0h8" stroke="{amber}" stroke-width="2" stroke-linecap="round"/>
</svg>
'''

if __name__ == "__main__":
    for theme in PALETTES:
        for footer in (False, True):
            name = "trail-end" if footer else "trailhead"
            (ROOT / f"{name}-{theme}.svg").write_text(banner(theme, footer), encoding="utf-8")
