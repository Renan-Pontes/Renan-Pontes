#!/usr/bin/env python3
"""Generate the README header (dark + light) in the same style as the portfolio.

GitHub renders README SVGs as <img>, which can't load web fonts, so the name and
tagline are converted to outlines from Space Grotesk. Small mono text uses the
reader's system monospace font.

Usage (from this repo, with the portfolio repo checked out next to it):
    python3 scripts/build_svgs.py [path/to/Renan-Pontes.github.io]

Needs: fonttools, brotli, Pillow.
"""
import re
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = Path(__file__).resolve().parent.parent
SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / 'Renan-Pontes.github.io'
OUT = HERE / 'assets'

THEMES = {
    'dark':  dict(bg='#0d0a12', fg='#ece6f5', mute='#8a7f9c', vi='#9b6bff', vi_hi='#c7adff', line='#2a2433', ok='#b8f26b'),
    'light': dict(bg='#f7f4fc', fg='#1a0f33', mute='#6e6384', vi='#7c4dff', vi_hi='#6a3df0', line='#ddd5ea', ok='#3f9a1c'),
}
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"

base = TTFont(SITE / 'assets/fonts/space-grotesk.woff2')
FONTS = {w: instantiateVariableFont(TTFont(SITE / 'assets/fonts/space-grotesk.woff2'), {'wght': w}) for w in (400, 600)}


def text_path(text, size, x, y, weight=600, tracking=0.0):
    """Outline `text` with its baseline at (x, y). Returns (path_d, advance_width)."""
    f = FONTS[weight]
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f['hmtx']
    upm = f['head'].unitsPerEm
    s = size / upm
    pen = SVGPathPen(gs)
    cx = 0.0
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None:
            cx += size * 0.3
            continue
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x + cx, y)))
        cx += hmtx[g][0] * s + tracking * size
    d = re.sub(r'-?\d+\.\d+', lambda m: f'{float(m.group()):.1f}'.rstrip('0').rstrip('.'), pen.getCommands())
    return d, cx - tracking * size


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


ROLES = ['pentest e ethical hacking', 'forense digital e resposta a incidente', 'OSINT e threat intel',
         'software seguro', 'treinamento e CTF']
CARD = [('base', 'são paulo'), ('agora', 'CEO · Request.Coffee'), ('estudo', 'Cruzeiro do Sul'), ('status', 'aceitando projetos')]


def header(theme):
    c = THEMES[theme]
    W, H = 1200, 300
    x0 = 56
    renan, adv = text_path('Renan', 104, x0, 166, 600, -0.06)
    pontes, _ = text_path('Pontes', 104, x0 + adv + 26, 166, 600, -0.06)
    tag, _ = text_path('Comecei na perícia digital, hoje toco uma empresa de segurança.', 21, x0 + 2, 214, 400, -0.005)
    n, dur = len(ROLES), 2.8
    roles = ''.join(f'<text class="role" style="animation-delay:{i * dur:.1f}s" x="{x0 + 2}" y="256">→ {esc(r)}</text>'
                    for i, r in enumerate(ROLES))
    cx, cy, cw = 846, 64, 300
    rows = []
    for i, (k, v) in enumerate(CARD):
        y = cy + 44 + i * 40
        dot = f'<tspan class="live" fill="{c["ok"]}">● </tspan>' if k == 'status' else ''
        rows.append(f'<text class="mono sm" x="{cx + 20}" y="{y}" fill="{c["mute"]}">{k}</text>'
                    f'<text class="mono sm" x="{cx + 86}" y="{y}" fill="{c["fg"]}">{dot}{esc(v)}</text>')
        if i < len(CARD) - 1:
            rows.append(f'<path d="M{cx + 20} {y + 16}H{cx + cw - 20}" stroke="{c["line"]}"/>')
    ch = 44 + (len(CARD) - 1) * 40 + 30
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Renan Pontes. Comecei na perícia digital, hoje toco uma empresa de segurança.">
<style>
  .mono{{font-family:{MONO};font-size:16px}}
  .sm{{font-size:14.5px}}
  .caret{{animation:blink 1s steps(1) infinite}}
  @keyframes blink{{50%{{opacity:0}}}}
  .role{{font-family:{MONO};font-size:16px;fill:{c["vi_hi"]};opacity:0;animation:role {n * dur:.1f}s infinite}}
  @keyframes role{{0%{{opacity:0}}3%,{100 / n - 3:.1f}%{{opacity:1}}{100 / n:.1f}%,100%{{opacity:0}}}}
  .outline{{fill:none;stroke:{c["vi"]};stroke-width:1.6;stroke-dasharray:2600;stroke-dashoffset:2600;animation:draw 2.2s .2s cubic-bezier(.2,.9,.25,1) forwards}}
  .fill{{fill:{c["vi"]};opacity:0;animation:fill 1s 2.2s ease forwards}}
  @keyframes draw{{to{{stroke-dashoffset:0}}}}
  @keyframes fill{{to{{opacity:1}}}}
  .live{{animation:live 2s infinite}}
  @keyframes live{{0%,100%{{opacity:1}}60%{{opacity:.3}}}}
  @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.outline{{stroke-dashoffset:0}}.fill{{opacity:1}}.role:first-of-type{{opacity:1}}}}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{c["bg"]}" stroke="{c["line"]}"/>
<text class="mono" x="{x0 + 2}" y="62" fill="{c["fg"]}"><tspan fill="{c["vi"]}">renan@request:~$</tspan> whoami<tspan class="caret" fill="{c["vi"]}">_</tspan></text>
<path d="{renan}" fill="{c["fg"]}"/>
<path class="fill" d="{pontes}"/>
<path class="outline" d="{pontes}"/>
<path d="{tag}" fill="{c["fg"]}"/>
{roles}
<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="6" fill="none" stroke="{c["line"]}"/>
{''.join(rows)}
</svg>
'''


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for t in THEMES:
        f = OUT / f'header-{t}.svg'
        f.write_text(header(t), encoding='utf-8')
        print(f.name, f.stat().st_size, 'bytes')
