#!/usr/bin/env python3
"""Generate the README SVGs (header + marquee) in the same style as the portfolio.

GitHub renders README SVGs as <img>, which can't load web fonts, so display text
is converted to outlines from Space Grotesk. The portrait is the same ASCII
treatment as the site's hero.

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
from PIL import Image

HERE = Path(__file__).resolve().parent.parent
SITE = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / 'Renan-Pontes.github.io'
OUT = HERE / 'assets'

INK, PAPER, MUTE, VI, VI_HI, VI_INK, OK = '#0d0a12', '#ece6f5', '#8a7f9c', '#9b6bff', '#c7adff', '#1a0f33', '#b8f26b'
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


def ascii_rows(img_path, cols):
    ramp = " .'`:-~=+*cxo#%@"
    rows = round(cols / 1.55)
    im = Image.open(img_path).convert('L').resize((cols, rows), Image.LANCZOS)
    px = list(im.tobytes())
    lo, hi = min(px), max(px)
    out = []
    for r in range(rows):
        line = []
        for c in range(cols):
            v = ((px[r * cols + c] - lo) / max(1, hi - lo)) ** 0.72
            line.append((ramp[min(len(ramp) - 1, int(v * len(ramp)))] if v >= 0.16 else ' ', v))
        out.append(line)
    return out


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def ascii_svg(x0, y0, size, cols):
    """ASCII portrait as <text> rows; each run of same-tone glyphs is one <tspan>."""
    rows = ascii_rows(SITE / 'assets/img/renan.jpg', cols)
    lh = size / len(rows)
    fs = lh * 1.02
    parts = []
    for r, line in enumerate(rows):
        spans, cur, buf = [], None, ''
        for ch, v in line:
            tone = 'hi' if v > 0.72 else 'mid' if v > 0.45 else 'lo'
            if tone != cur and buf:
                spans.append((cur, buf)); buf = ''
            cur = tone; buf += ch
        spans.append((cur, buf))
        ts = ''.join(f'<tspan class="{t}">{esc(b)}</tspan>' for t, b in spans)
        parts.append(f'<text x="{x0}" y="{y0 + (r + 1) * lh:.2f}" textLength="{size}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{ts}</text>')
    return f'<g font-family="{MONO}" font-size="{fs:.2f}">' + ''.join(parts) + '</g>'


def header():
    W, H = 1200, 504
    renan, _ = text_path('Renan', 150, 52, 215, 600, -0.065)
    pontes, _ = text_path('Pontes', 150, 52, 345, 600, -0.065)
    tag1, _ = text_path('De Hacker Ético a CEO — segurança ofensiva,', 22, 58, 398, 400, -0.01)
    tag2, _ = text_path('forense digital e software seguro.', 22, 58, 426, 400, -0.01)
    roles = ['Ethical Hacker → CEO @ Request.Coffee', 'Forense Digital & Resposta a Incidentes',
             'OSINT · Threat Intelligence', 'Desenvolvimento de Software Seguro', 'CTF Labs & Treinamentos em Cyber']
    n, dur = len(roles), 3.2
    role_txt = ''.join(
        f'<text class="role" style="animation-delay:{i * dur:.1f}s" x="58" y="462">→ {esc(r)}</text>' for i, r in enumerate(roles))
    ax, ay, asz = 712, 40, 420
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Renan Pontes — Ethical Hacker → CEO @ Request.Coffee">
<style>
  .lo{{fill:{VI};opacity:.42}} .mid{{fill:{VI};opacity:.85}} .hi{{fill:{PAPER}}}
  .mono{{font-family:{MONO};font-size:15px}}
  .caret{{animation:blink 1s steps(1) infinite}}
  @keyframes blink{{50%{{opacity:0}}}}
  .role{{font-family:{MONO};font-size:15px;fill:{VI_HI};opacity:0;animation:role {n * dur:.1f}s infinite}}
  @keyframes role{{0%{{opacity:0;transform:translateY(6px)}}2%,{100 / n - 2:.1f}%{{opacity:1;transform:none}}{100 / n:.1f}%,100%{{opacity:0}}}}
  .scan{{animation:scan 5s linear infinite}}
  @keyframes scan{{from{{transform:translateY(-60px)}}to{{transform:translateY({asz + 20}px)}}}}
  .glitch{{animation:glitch 4.2s steps(1) infinite}}
  @keyframes glitch{{0%,86%,100%{{opacity:0}}88%{{opacity:1;transform:translateX(6px)}}90%{{opacity:1;transform:translateX(-4px)}}92%{{opacity:0}}}}
  .outline{{fill:none;stroke:{VI};stroke-width:1.6;stroke-dasharray:3200;stroke-dashoffset:3200;animation:draw 2.4s .3s cubic-bezier(.2,.9,.25,1) forwards}}
  .outline-fill{{fill:{VI};opacity:0;animation:fill 6s 2.6s ease-in-out infinite}}
  @keyframes draw{{to{{stroke-dashoffset:0}}}}
  @keyframes fill{{0%,40%,100%{{opacity:0}}55%,80%{{opacity:1}}}}
  .live{{animation:live 2s infinite}}
  @keyframes live{{0%{{opacity:1}}70%{{opacity:.25}}100%{{opacity:1}}}}
  @media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.outline{{stroke-dashoffset:0}}.role:first-of-type{{opacity:1}}}}
</style>
<rect width="{W}" height="{H}" fill="{INK}"/>
<text class="mono" x="58" y="64" fill="{PAPER}"><tspan fill="{VI}">renan@request:~$</tspan> whoami<tspan class="caret" fill="{VI}">_</tspan></text>
<path d="{renan}" fill="{PAPER}"/>
<path class="outline-fill" d="{pontes}"/>
<path class="outline" d="{pontes}"/>
<path d="{tag1}" fill="{PAPER}"/>
<path d="{tag2}" fill="{PAPER}"/>
{role_txt}
<g>
  <path d="M{ax - 10} {ay + 12}V{ay - 10}H{ax + 12}M{ax + asz + 10} {ay + asz - 12}V{ay + asz + 10}H{ax + asz - 12}" fill="none" stroke="{VI}" stroke-width="1.2"/>
  {ascii_svg(ax, ay, asz, 62)}
  <clipPath id="c"><rect x="{ax}" y="{ay}" width="{asz}" height="{asz}"/></clipPath>
  <g clip-path="url(#c)"><rect class="scan" x="{ax}" y="{ay}" width="{asz}" height="26" fill="{VI_HI}" opacity=".14"/></g>
  <text class="glitch mono" x="{ax + 40}" y="{ay + asz * .47:.0f}" fill="{VI_HI}" font-size="13">0x52 0x50 &lt;/&gt; #$% 01101 &amp;&amp; ?=/\\ 0xFF</text>
</g>
<text class="mono" x="{ax}" y="{ay + asz + 30}" font-size="12" fill="{MUTE}"><tspan class="live" fill="{OK}">●</tspan> são paulo, br · aberto a projetos</text>
</svg>
'''


def marquee():
    W, H = 1200, 84
    words = ['Ethical Hacking & Pentest', 'DFIR — Forense & Resposta', 'OSINT & Threat Intelligence',
             'Desenvolvimento Seguro', 'Malware & Cloud Security', 'Treinamentos & CTF', 'Request.Coffee']
    paths, stars, x = [], [], 0.0
    for w in words:
        d, adv = text_path(w, 40, x, 56, 600, -0.04)
        paths.append(d)
        x += adv + 24
        stars.append(f'M{x} 40h20M{x + 10} 30v20M{x + 3} 33l14 14M{x + 17} 33l-14 14')
        x += 20 + 24
    half = x
    d = ' '.join(paths)
    sd = ' '.join(stars)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(' · '.join(words))}">
<style>
  .t{{animation:slide 38s linear infinite}}
  @keyframes slide{{to{{transform:translateX(-{half:.1f}px)}}}}
  @media (prefers-reduced-motion:reduce){{.t{{animation:none}}}}
</style>
<rect width="{W}" height="{H}" fill="{VI}"/>
<g class="t" fill="{VI_INK}" stroke="{VI_INK}" stroke-width="2.4" stroke-linecap="round">
  <g id="m"><path stroke="none" d="{d}"/><path fill="none" d="{sd}"/></g>
  <use href="#m" transform="translate({half:.1f} 0)"/>
</g>
</svg>
'''


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    (OUT / 'header.svg').write_text(header(), encoding='utf-8')
    (OUT / 'marquee.svg').write_text(marquee(), encoding='utf-8')
    for f in ('header.svg', 'marquee.svg'):
        print(f, (OUT / f).stat().st_size, 'bytes')
