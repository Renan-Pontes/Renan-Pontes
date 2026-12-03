#!/usr/bin/env python3
"""Generate the profile README SVGs in the portfolio's N <-> Zoroark style.

  assets/header-dark.svg / header-light.svg   opens as Zoroark (dark) or N (light),
                                               then the illusion flips to the other form
  assets/sections/<name>.svg                  banners that alternate N / Zoroark and
                                               flicker into the other form now and then
  assets/terminal.svg                         typed terminal
  assets/footer.svg                           closing banner

GitHub shows README SVGs as <img>, which can't load web fonts, so titles are
outlined from Space Grotesk; small mono text uses the reader's system font.
All drawings (fox, ferris wheel, mane) are original.

Usage, with the portfolio repo next to this one:
    python3 scripts/build_svgs.py [path/to/Renan-Pontes.github.io]
Needs: fonttools, brotli.
"""
import math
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
FONT = SITE / 'assets/fonts/space-grotesk.woff2'
FONTS = {w: instantiateVariableFont(TTFont(FONT), {'wght': w}) for w in (400, 700)}
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"

T = {
    'z': dict(bg1='#0f0c11', bg2='#2a1218', bg3='#7d1426', fg='#f3ebee', fg2='#cbbec4', mute='#8f8289',
              acc='#e0344c', acc2='#ff6b7d', deep='#7d1426', alt='#36c7c0', glow='#e0344c'),
    'n': dict(bg1='#f7faf4', bg2='#e3efe2', bg3='#b9dcc3', fg='#15241b', fg2='#3a4e42', mute='#6a7d71',
              acc='#3a9a5f', acc2='#2a7d4c', deep='#1d5a37', alt='#2a9d96', glow='#6cc18a'),
}

FOX = '''<symbol id="fox" viewBox="0 0 64 64">
  <path d="M7 3 L23 21 Q32 18 41 21 L57 3 L54 27 L63 37 L45 41 L32 60 L19 41 L1 37 L10 27 Z" fill="#1d1820" stroke="#4a3c50" stroke-width="1.2" stroke-linejoin="round"/>
  <path d="M7 3 L23 21 L15 25 Z M57 3 L41 21 L49 25 Z" fill="#e0344c" opacity=".85"/>
  <path d="M22 22 Q22 7 35 5 Q29 10 31 15 Q35 8 44 9 Q37 13 39 18 Q43 15 48 17 Q41 19 41 22 Q32 18 22 22 Z" fill="#e0344c"/>
  <path d="M14 31 L28 33.5 Q22 37.5 16 35 Z M50 31 L36 33.5 Q42 37.5 48 35 Z" fill="#36c7c0"/>
  <path d="M29 51 L32 55 L35 51 Z" fill="#0f0c11"/>
</symbol>'''


def text_path(text, size, x, y, weight=700, tracking=0.0):
    f = FONTS[weight]
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f['hmtx']
    s = size / f['head'].unitsPerEm
    pen, cx = SVGPathPen(gs), 0.0
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None:
            cx += size * 0.3
            continue
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, x + cx, y)))
        cx += hmtx[g][0] * s + tracking * size
    d = re.sub(r'-?\d+\.\d+', lambda m: f'{float(m.group()):.1f}'.rstrip('0').rstrip('.'), pen.getCommands())
    return d, cx - tracking * size


def centered(text, size, cx, y, weight=700, tracking=-0.03):
    _, w = text_path(text, size, 0, 0, weight, tracking)
    return text_path(text, size, cx - w / 2, y, weight, tracking)[0]


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def wheel(cx, cy, r, c, dur=60, op=1.0):
    spokes, cars = '', ''
    for i in range(12):
        a = i / 12 * math.tau
        x, y = math.cos(a), math.sin(a)
        spokes += f'<line x1="{x * r * .17:.1f}" y1="{y * r * .17:.1f}" x2="{x * r:.1f}" y2="{y * r:.1f}"/>'
        cars += f'<rect x="{x * r - r * .07:.1f}" y="{y * r - r * .05:.1f}" width="{r * .14:.1f}" height="{r * .1:.1f}" rx="{r * .03:.1f}"/>'
    return f'''<g transform="translate({cx} {cy})" opacity="{op}"><g>
  <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="{dur}s" repeatCount="indefinite"/>
  <circle r="{r}" fill="none" stroke="{c['acc']}" stroke-width="2" opacity=".6"/><circle r="{r * .9:.1f}" fill="none" stroke="{c['acc']}" stroke-width=".8" opacity=".4"/>
  <g stroke="{c['acc']}" stroke-width=".8" opacity=".45">{spokes}</g>
  <g fill="{c['bg1']}" stroke="{c['acc']}" stroke-width="1.4">{cars}</g>
  <circle r="{r * .17:.1f}" fill="{c['bg1']}" stroke="{c['acc']}" stroke-width="1.5"/></g></g>'''


def mane(cx, cy, r0, scale, c):
    def P(r, deg):
        a = math.radians(deg)
        return f'{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}'
    def strand(deg, ln, bend, w, fill, delay):
        ln *= scale
        b1, b2, tip = P(r0, deg - w), P(r0, deg + w), P(r0 + ln, deg + bend)
        c1, c2 = P(r0 + ln * .55, deg - w * .4 + bend * .35), P(r0 + ln * .5, deg + w * .9 + bend * .6)
        sw = 3 if bend > 0 else -3
        return (f'<path d="M{b1} Q{c1} {tip} Q{c2} {b2} Z" fill="{fill}">'
                f'<animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};{sw} {cx} {cy};0 {cx} {cy}" dur="5s" begin="{delay}s" repeatCount="indefinite"/></path>')
    h = ''
    for i, (a, l, b) in enumerate([(-150, 44, -16), (-122, 52, -14), (-96, 48, -6), (-70, 54, 12), (-44, 46, 16), (-20, 38, 18)]):
        h += strand(a, l, b, 11, c['deep'], -i * .4)
    for i, (a, l, b) in enumerate([(-160, 30, -18), (-135, 40, -14), (-110, 36, -8), (-84, 42, 6), (-58, 38, 12), (-32, 30, 16)]):
        h += strand(a, l, b, 9, c['acc'], -i * .5 - .2)
    h += strand(18, 60, 26, 10, c['deep'], -1.1) + strand(30, 46, 30, 8, c['acc'], -1.6)
    return h


def jag(w, h, top=True, bottom=True, step=24, depth=12):
    """Polygon with a torn top and/or bottom edge."""
    pts = []
    for i, x in enumerate(range(0, w + step, step)):
        pts.append(f'{min(x, w)} {(depth if i % 2 else 0) if top else 0}')
    for i, x in enumerate(range(w, -step, -step)):
        pts.append(f'{max(x, 0)} {(h - depth if i % 2 else h) if bottom else h}')
    return 'M' + ' L'.join(pts) + ' Z'


def defs_for(k):
    c = T[k]
    return f'''<linearGradient id="bg-{k}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c['bg1']}"/><stop offset=".6" stop-color="{c['bg2']}"/><stop offset="1" stop-color="{c['bg3']}"/></linearGradient>
  <radialGradient id="gl-{k}"><stop offset="0" stop-color="{c['glow']}" stop-opacity=".35"/><stop offset="1" stop-color="{c['glow']}" stop-opacity="0"/></radialGradient>
  <radialGradient id="gl2-{k}"><stop offset="0" stop-color="{c['alt']}" stop-opacity=".22"/><stop offset="1" stop-color="{c['alt']}" stop-opacity="0"/></radialGradient>
  <pattern id="dots-{k}" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{c['fg']}" fill-opacity=".07"/></pattern>'''


# ───────────────────────── header ─────────────────────────

def header_layer(k, W, H):
    c = T[k]
    renan = text_path('Renan', 104, 64, 192)[0]
    _, adv = text_path('Renan', 104, 0, 0)
    pontes = text_path('Pontes', 104, 64 + adv + 26, 192)[0]
    tag = text_path('Comecei na perícia digital, hoje toco uma empresa de segurança.', 24, 66, 252, 400, -.005)[0]
    deco = mane(1045, 200, 88, 1.35, c) if k == 'z' else wheel(1045, 200, 140, c, 50)
    label = 'Zoroark' if k == 'z' else 'N'
    return f'''<rect width="{W}" height="{H}" fill="url(#bg-{k})"/>
  <circle cx="300" cy="80" r="260" fill="url(#gl-{k})"/>
  <circle cx="1000" cy="330" r="240" fill="url(#gl2-{k})"/>
  <rect width="{W}" height="{H}" fill="url(#dots-{k})"/>
  {deco}
  <circle cx="1045" cy="200" r="84" fill="{c['bg1']}" stroke="{c['acc']}" stroke-width="3"/>
  <use href="#fox" x="983" y="142" width="124" height="124"/>
  <text x="66" y="80" font-family="{MONO}" font-size="17" fill="{c['fg2']}"><tspan fill="{c['acc']}">renan@request:~$</tspan> whoami <tspan fill="{c['mute']}"># forma: {label}</tspan></text>
  <path d="{renan}" fill="{c['fg']}"/>
  <path d="{pontes}" fill="{c['acc']}"/>
  <path d="{tag}" fill="{c['fg2']}"/>
  <text x="66" y="300" font-family="{MONO}" font-size="15" fill="{c['mute']}">CEO e co-fundador · Request.Coffee · São Paulo</text>'''


def header(base):
    W, H = 1200, 360
    other = 'n' if base == 'z' else 'z'
    # 12s loop: base form, then the illusion opens from the fox into the other form, holds, closes
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Renan Pontes. Comecei na perícia digital, hoje toco uma empresa de segurança.">
<defs>{FOX}
  {defs_for('z')}
  {defs_for('n')}
  <clipPath id="frame"><path d="{jag(W, H, top=False, step=30, depth=14)}"/></clipPath>
  <clipPath id="illusion"><circle cx="1045" cy="200" r="0"><animate attributeName="r" values="0;0;1400;1400;0" keyTimes="0;0.45;0.55;0.88;1" dur="12s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.6 0 .2 1;0 0 1 1;.6 0 .2 1"/></circle></clipPath>
</defs>
<g clip-path="url(#frame)">
  <g>{header_layer(base, W, H)}</g>
  <g clip-path="url(#illusion)">{header_layer(other, W, H)}</g>
</g>
</svg>
'''


# ───────────────────────── section banners ─────────────────────────

def banner(title, label, k, flick_delay):
    W, H = 1200, 140
    other = 'n' if k == 'z' else 'z'
    def layer(kk):
        cc = T[kk]
        d = centered(title, 50, W / 2, 92)
        side = (mane(80, 140, 26, 1.0, cc) + mane(1120, 140, 26, 1.0, cc)) if kk == 'z' else (wheel(90, 70, 52, cc, 30, .8) + wheel(1110, 70, 52, cc, 30, .8))
        return f'''<rect width="{W}" height="{H}" fill="url(#bg-{kk})"/><rect width="{W}" height="{H}" fill="url(#dots-{kk})"/>
  <circle cx="600" cy="70" r="300" fill="url(#gl-{kk})"/>{side}
  <text x="600" y="40" text-anchor="middle" font-family="{MONO}" font-size="15" fill="{cc['mute']}">{esc(label)}</text>
  <path d="{d}" fill="{cc['fg']}"/>
  <rect x="560" y="108" width="80" height="4" rx="2" fill="{cc['acc']}"/>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title)}">
<defs>{defs_for('z')}{defs_for('n')}<clipPath id="f"><path d="{jag(W, H, step=24, depth=10)}"/></clipPath></defs>
<g clip-path="url(#f)">
  <g>{layer(k)}</g>
  <g opacity="0">{layer(other)}
    <animate attributeName="opacity" values="0;0;1;0;1;0;0" keyTimes="0;.86;.87;.89;.9;.92;1" dur="9s" begin="{flick_delay}s" repeatCount="indefinite"/>
    <animateTransform attributeName="transform" type="translate" values="0 0;0 0;6 0;-5 0;3 0;0 0;0 0" keyTimes="0;.86;.87;.89;.9;.92;1" dur="9s" begin="{flick_delay}s" repeatCount="indefinite"/>
  </g>
</g>
</svg>
'''


# ───────────────────────── terminal ─────────────────────────

TERM_LINES = [
    ('cmd', 'whoami'),
    ('out', 'Renan Pontes · CEO e co-fundador @ Request.Coffee'),
    ('cmd', 'cat perfil.yaml'),
    ('kv', 'base', 'São Paulo, Brasil'),
    ('kv', 'caminho', 'perícia → engenharia → inteligência → Request'),
    ('kv', 'foco', '[pentest, DFIR, OSINT, software seguro]'),
    ('kv', 'estudando', '[Eng. de Software, Ciência da Computação] @ Cruzeiro do Sul'),
    ('kv', 'status', 'aceitando projetos ☕'),
    ('cmd', 'zorua'),
    ('hot', 'zorua usou ilusão. ...ou será que foi você?'),
]


def terminal():
    W, lh, top = 1200, 30, 92
    H = top + lh * len(TERM_LINES) + 40
    rows, t = [], 0.6
    for i, ln in enumerate(TERM_LINES):
        y = top + i * lh
        if ln[0] == 'cmd':
            txt = f'<tspan fill="#ff6b7d">renan@request</tspan><tspan fill="#8f8289">:</tspan><tspan fill="#36c7c0">~</tspan><tspan fill="#8f8289">$ </tspan><tspan fill="#ffffff">{esc(ln[1])}</tspan>'
            dur = 0.25 + len(ln[1]) * 0.06
        elif ln[0] == 'kv':
            txt = f'<tspan fill="#36c7c0">{esc(ln[1])}:</tspan> <tspan fill="#f3ebee">{esc(ln[2])}</tspan>'
            dur = 0.12
        elif ln[0] == 'hot':
            txt = f'<tspan fill="#ff6b7d">{esc(ln[1])}</tspan>'
            dur = 0.12
        else:
            txt = f'<tspan fill="#cbbec4">{esc(ln[1])}</tspan>'
            dur = 0.12
        rows.append(f'<clipPath id="c{i}"><rect x="40" y="{y - 22}" width="0" height="{lh}"><animate attributeName="width" from="0" to="1120" begin="{t:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>'
                    f'<text clip-path="url(#c{i})" x="44" y="{y}" font-family="{MONO}" font-size="17" xml:space="preserve">{txt}</text>')
        t += dur + (0.35 if ln[0] == 'cmd' else 0.08)
    cy = top + len(TERM_LINES) * lh
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Terminal: whoami, perfil e uma ilusão.">
<defs><linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#e0344c"/><stop offset=".5" stop-color="#7d1426"/><stop offset="1" stop-color="#3a9a5f"/></linearGradient></defs>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="16" fill="#0b090d" stroke="url(#edge)" stroke-width="2"/>
<path d="M2.5 48 V17.5 Q2.5 2.5 17.5 2.5 H{W - 17.5} Q{W - 2.5} 2.5 {W - 2.5} 17.5 V48 Z" fill="#141016"/>
<circle cx="30" cy="25" r="7" fill="#e0344c"/><circle cx="54" cy="25" r="7" fill="#e8b34b"/><circle cx="78" cy="25" r="7" fill="#3a9a5f"/>
<text x="600" y="30" text-anchor="middle" font-family="{MONO}" font-size="14" fill="#8f8289">renan@request: ~</text>
{''.join(rows)}
<text x="44" y="{cy}" font-family="{MONO}" font-size="17" opacity="0"><tspan fill="#ff6b7d">renan@request</tspan><tspan fill="#8f8289">:</tspan><tspan fill="#36c7c0">~</tspan><tspan fill="#8f8289">$ </tspan><tspan fill="#e0344c">▌<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan>
  <animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur=".01s" fill="freeze"/></text>
</svg>
'''


# ───────────────────────── footer ─────────────────────────

def footer():
    W, H = 1200, 170
    def layer(k):
        c = T[k]
        d = centered('Valeu pela visita! · Thanks for stopping by!', 34, W / 2, 116)
        return f'''<rect width="{W}" height="{H}" fill="url(#bg-{k})"/><rect width="{W}" height="{H}" fill="url(#dots-{k})"/>
  <circle cx="600" cy="120" r="320" fill="url(#gl-{k})"/>
  <path d="{d}" fill="{c['fg']}"/>
  <text x="600" y="150" text-anchor="middle" font-family="{MONO}" font-size="15" fill="{c['mute']}">renan@request:~$ exit</text>'''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Valeu pela visita! Thanks for stopping by!">
<defs>{FOX}{defs_for('z')}{defs_for('n')}
  <clipPath id="f"><path d="{jag(W, H, bottom=False, step=30, depth=14)}"/></clipPath>
  <clipPath id="ill"><rect x="0" y="0" height="{H}" width="0"><animate attributeName="width" values="0;0;{W};{W};0" keyTimes="0;.4;.5;.9;1" dur="10s" repeatCount="indefinite"/></rect></clipPath>
</defs>
<g clip-path="url(#f)"><g>{layer('z')}</g><g clip-path="url(#ill)">{layer('n')}</g>
  <g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="4s" repeatCount="indefinite"/><use href="#fox" x="570" y="22" width="60" height="60"/></g>
</g>
</svg>
'''


SECTIONS = [
    ('sobre', 'Sobre mim · About me', '~/whoami'),
    ('request-coffee', 'Request.Coffee', '~/request.coffee'),
    ('trajetoria', 'Trajetória', '~/git log --career'),
    ('projetos', 'Projetos', '~/projetos'),
    ('stack', 'Stack', '~/stack'),
    ('linkedin', 'No LinkedIn eu escrevo sobre', '~/posts'),
    ('github', 'Atividade no GitHub', '~/contribuições'),
    ('offline', 'Fora do terminal', '~/offline'),
]

if __name__ == '__main__':
    (OUT / 'sections').mkdir(parents=True, exist_ok=True)
    files = {'header-dark.svg': header('z'), 'header-light.svg': header('n'), 'terminal.svg': terminal(), 'footer.svg': footer()}
    for i, (name, title, label) in enumerate(SECTIONS):
        files[f'sections/{name}.svg'] = banner(title, label, 'z' if i % 2 == 0 else 'n', round(i * 1.3, 1))
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding='utf-8')
        print(f'{name:32} {len(svg.encode()):>7} bytes')
