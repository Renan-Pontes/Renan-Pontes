#!/usr/bin/env python3
"""Generate the profile README SVGs in the portfolio's N theme.

Like the site, the README goes from morning to night as you scroll down:

  assets/header.svg            morning sky over the viaduct and the little train, name,
                               wind ribbons, petals, N's Void Cube and ringed-planet pendant
  assets/sections/<name>.svg   banners b1..b8: morning, afternoon, golden hour, sunset, night
  assets/terminal.svg          typed terminal in N's black
  assets/footer.svg            night closing banner

The paintings in assets/paint/ are crops of the site's three paintings (same scene,
same framing: assets/img/sky/{day,dusk,night}.webp), generated with ChatGPT image
generation (through Codex), with no characters in them. Afternoon and golden hour
are blends of the morning and sunset paintings (they line up pixel for pixel). GitHub shows README SVGs as <img>,
so they are embedded as data URIs and titles are outlined from Space Grotesk.

Usage, with the portfolio repo next to this one:
    python3 scripts/build_svgs.py [path/to/Renan-Pontes.github.io]
Needs: fonttools, brotli.
"""
import base64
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
PAINT = OUT / 'paint'
FONT = SITE / 'assets/fonts/space-grotesk.woff2'
FONTS = {w: instantiateVariableFont(TTFont(FONT), {'wght': w}) for w in (400, 700)}
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"

INK, INK2, MUTE = '#16232b', '#3d525d', '#6c838e'
LIME, GREEN, GREEN_D, GOLD, GOLD_HI = '#8fd14f', '#3f9a3a', '#2a6e2a', '#c9a14a', '#e6c878'
PEARL = '#f6f8f7'


def data_uri(name):
    p = PAINT / name
    mime = 'image/png' if p.suffix == '.png' else 'image/jpeg'
    return f'data:{mime};base64,' + base64.b64encode(p.read_bytes()).decode()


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


def rng(seed):
    x = seed
    def r():
        nonlocal x
        x = (x * 1103515245 + 12345) & 0x7fffffff
        return x / 0x7fffffff
    return r


def petals(W, H, seed, count):
    r, out = rng(seed), ''
    for _ in range(count):
        x, y, sz = r() * W, -20 - r() * H, 3.5 + r() * 4.5
        col = ['#e8512f', '#d8324a', '#f39a3a', '#c4ef86'][int(r() * 4) % 4]
        dur = 7 + r() * 7
        out += (f'<ellipse rx="{sz:.1f}" ry="{sz * .5:.1f}" fill="{col}" opacity=".8">'
                f'<animateMotion path="M{x:.0f} {y:.0f} C {x + 80:.0f} {y + H * .5:.0f}, {x + 20:.0f} {y + H:.0f}, {x + 170:.0f} {H + 30:.0f}" '
                f'dur="{dur:.1f}s" begin="-{r() * dur:.1f}s" repeatCount="indefinite" rotate="auto"/></ellipse>')
    return out


def ribbons(W, H, seed, n=3, width=(3, 7)):
    r, out = rng(seed), ''
    for i in range(n):
        y0, y1 = H * (.15 + r() * .6), H * (.1 + r() * .7)
        w = width[0] + r() * (width[1] - width[0])
        L = 2400
        out += (f'<path d="M-100 {y0:.0f} C {W * .25:.0f} {y0 - H * .3:.0f}, {W * .45:.0f} {y1 + H * .25:.0f}, {W * .65:.0f} {y1:.0f} S {W + 100:.0f} {y0 - H * .1:.0f}, {W + 200:.0f} {y1 - H * .15:.0f}" '
                f'fill="none" stroke="url(#rib)" stroke-width="{w:.1f}" stroke-linecap="round" stroke-dasharray="{L} {L}" stroke-dashoffset="{L}">'
                f'<animate attributeName="stroke-dashoffset" values="{L};0;-{L}" dur="{9 + i * 2:.0f}s" begin="-{r() * 8:.1f}s" repeatCount="indefinite"/></path>')
    return out


RIB_GRAD = (f'<linearGradient id="rib" x1="0" x2="1"><stop offset="0" stop-color="#d6f59a" stop-opacity="0"/>'
            f'<stop offset=".3" stop-color="#c4ef86" stop-opacity=".95"/><stop offset=".75" stop-color="{LIME}" stop-opacity=".7"/>'
            f'<stop offset="1" stop-color="{LIME}" stop-opacity="0"/></linearGradient>')


def cube_mark(cx, cy, r, bob=6):
    """N's Void Cube in isometric view: yellow pieces, black hollow in the middle of each face."""
    c30, s30 = math.cos(math.pi / 6) * r, 0.5 * r
    top = (0.0, -r)
    add = lambda a, b, k=1: (a[0] + b[0] * k, a[1] + b[1] * k)
    rr, ll, dn, ur = (c30, s30), (-c30, s30), (0.0, r), (c30, -s30)
    faces = [(top, rr, ll, '#ffd94f'), (add(top, ll), rr, dn, '#f2b81a'), ((0.0, 0.0), ur, dn, '#d6960b')]
    poly = lambda pts: 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'Z'
    out = ''
    for O, u, v, fill in faces:
        corner = lambda i, j: add(add(O, u, i / 3), v, j / 3)
        out += f'<path fill="#15171a" d="{poly([corner(0, 0), corner(3, 0), corner(3, 3), corner(0, 3)])}"/>'
        g, tiles = 0.09, ''
        for i in range(3):
            for j in range(3):
                if i == 1 and j == 1:
                    continue
                tiles += poly([corner(i + g, j + g), corner(i + 1 - g, j + g), corner(i + 1 - g, j + 1 - g), corner(i + g, j + 1 - g)])
        out += f'<path fill="{fill}" d="{tiles}"/>'
    anim = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -{bob};0 0" dur="7s" repeatCount="indefinite"/>' if bob else '')
    return f'<g transform="translate({cx} {cy})"><g>{anim}{out}</g></g>'


def planet_mark(cx, cy, r):
    """The ringed-planet pendant, flat."""
    return (f'<g transform="translate({cx} {cy})"><g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="9s" repeatCount="indefinite"/>'
            f'<radialGradient id="pl{cx}" cx=".35" cy=".3"><stop offset="0" stop-color="#eeeaff"/><stop offset=".45" stop-color="#9aa6f2"/><stop offset="1" stop-color="#6b5fd0"/></radialGradient>'
            f'<circle r="{r * .2:.1f}" cy="{-r * 1.08:.1f}" fill="none" stroke="{GOLD}" stroke-width="2"/>'
            f'<path d="M{-r * 1.35:.1f} 0 A{r * 1.35:.1f} {r * .38:.1f} -12 0 1 {r * 1.35:.1f} 0" fill="none" stroke="{GOLD}" stroke-width="{r * .1:.1f}" transform="rotate(-12)"/>'
            f'<circle r="{r * .82:.1f}" fill="url(#pl{cx})"/>'
            f'<path d="M{-r * 1.35:.1f} 0 A{r * 1.35:.1f} {r * .38:.1f} -12 0 0 {r * 1.35:.1f} 0" fill="none" stroke="{GOLD_HI}" stroke-width="{r * .1:.1f}" transform="rotate(-12)"/></g></g>')


# ───────────────────────── header ─────────────────────────

def header():
    W, H = 1200, 400
    renan = text_path('Renan', 112, 60, 196)[0]
    _, adv = text_path('Renan', 112, 0, 0)
    pontes = text_path('Pontes', 112, 60 + adv + 28, 196)[0]
    tag1 = text_path('Comecei na perícia digital, hoje toco', 25, 62, 252, 400, -.005)[0]
    tag2 = text_path('uma empresa de segurança.', 25, 62, 284, 400, -.005)[0]
    roles = ['pentest e ethical hacking', 'forense digital e resposta a incidente', 'OSINT e threat intel',
             'software seguro', 'treinamento e CTF na Request.Coffee']
    n, dur = len(roles), 2.8
    role_txt = ''.join(
        f'<text x="62" y="330" font-family="{MONO}" font-size="16" fill="{GREEN_D}" opacity="0">&gt; {esc(r)}'
        f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.04;{1 / n - .04:.3f};{1 / n:.3f};1" dur="{n * dur:.1f}s" begin="{i * dur:.1f}s" repeatCount="indefinite"/></text>'
        for i, r in enumerate(roles))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Renan Pontes. Comecei na perícia digital, hoje toco uma empresa de segurança.">
<defs>{RIB_GRAD}
  <linearGradient id="veil" x1="0" x2="1"><stop offset="0" stop-color="{PEARL}" stop-opacity=".94"/><stop offset=".38" stop-color="{PEARL}" stop-opacity=".72"/><stop offset=".62" stop-color="{PEARL}" stop-opacity="0"/></linearGradient>
  <linearGradient id="pt" x1="0" x2="1"><stop offset="0" stop-color="#5fb83f"/><stop offset=".5" stop-color="{GREEN}"/><stop offset="1" stop-color="{GREEN_D}"/></linearGradient>
  <linearGradient id="goldline" x1="0" x2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/><stop offset=".5" stop-color="{GOLD_HI}"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <image href="{data_uri('header.jpg')}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice">
    <animateTransform attributeName="transform" type="scale" values="1;1.035;1" dur="30s" repeatCount="indefinite"/></image>
  <rect width="{W}" height="{H}" fill="url(#veil)"/>
  {ribbons(W, H, 3, 3)}
  {cube_mark(905, 92, 46, 10)}
  <image href="{data_uri('planet.png')}" x="760" y="290" width="62" height="66"><animateTransform attributeName="transform" type="translate" values="0 0;0 -8;0 0" dur="9s" repeatCount="indefinite"/></image>
  {petals(W, H, 11, 16)}
  <rect x="62" y="44" width="350" height="32" rx="16" fill="#ffffff" fill-opacity=".85" stroke="{GOLD}" stroke-opacity=".6"/>
  <circle cx="82" cy="60" r="4.5" fill="{GREEN}"><animate attributeName="opacity" values="1;.35;1" dur="2s" repeatCount="indefinite"/></circle>
  <text x="96" y="65" font-family="{MONO}" font-size="13" letter-spacing="1.5" fill="{INK2}">CEO E CO-FUNDADOR · REQUEST.COFFEE</text>
  <path d="{renan}" fill="{INK}"/>
  <path d="{pontes}" fill="url(#pt)"/>
  <path d="{tag1}" fill="{INK2}"/><path d="{tag2}" fill="{INK2}"/>
  {role_txt}
  <rect x="0" y="{H - 3}" width="{W}" height="3" fill="url(#goldline)"/>
</g>
</svg>
'''


# ───────────────────────── section banners ─────────────────────────

def banner(title, label, strip, seed):
    W, H = 1200, 140
    d = centered(title, 50, W / 2, 96)
    dusk = strip in ('b7', 'b8')            # sunset and night: light text
    night = strip == 'b8'
    veil = (f'<radialGradient id="v" cx=".5" cy=".55" r=".55"><stop offset="0" stop-color="{PEARL}" stop-opacity="{.82 if not dusk else .2 if night else .55}"/>'
            f'<stop offset=".6" stop-color="{PEARL}" stop-opacity="{.45 if not dusk else .05 if night else .2}"/><stop offset="1" stop-color="{PEARL}" stop-opacity="0"/></radialGradient>')
    fill = INK if not dusk else '#ffffff'
    shadow = '' if not dusk else f'<filter id="s" x="-10%" y="-40%" width="120%" height="180%"><feDropShadow dx="0" dy="3" stdDeviation="6" flood-color="{"#0b1430" if night else "#8a3a20"}" flood-opacity=".5"/></filter>'
    lab = MUTE if not dusk else '#fff6ea'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title)}">
<defs>{RIB_GRAD}{veil}{shadow}
  <linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/><stop offset=".5" stop-color="{GOLD_HI}"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>
  <clipPath id="f"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<g clip-path="url(#f)">
  <image href="{data_uri(strip + '.jpg')}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice">
    <animateTransform attributeName="transform" type="translate" values="0 0;-14 0;0 0" dur="24s" repeatCount="indefinite"/></image>
  <rect width="{W}" height="{H}" fill="url(#v)"/>
  {ribbons(W, H, seed, 2, (2, 4))}
  {petals(W, H, seed + 5, 8)}
  {cube_mark(70, 70, 30)}{planet_mark(1130, 72, 26)}
  <text x="600" y="42" text-anchor="middle" font-family="{MONO}" font-size="15" fill="{lab}">{esc(label)}</text>
  <path d="{d}" fill="{fill}"{' filter="url(#s)"' if dusk else ''}/>
  <rect x="540" y="114" width="120" height="3" rx="1.5" fill="url(#g)"/>
  <rect x="0" y="0" width="{W}" height="{H}" rx="16" fill="none" stroke="{GOLD}" stroke-opacity=".45"/>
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
    ('cmd', 'n'),
    ('hot', 'verdade ou ideais? ...o mundo não é tão preto e branco quanto eu calculei.'),
]


def terminal():
    W, lh, top = 1200, 30, 92
    H = top + lh * len(TERM_LINES) + 40
    rows, t = [], 0.6
    for i, ln in enumerate(TERM_LINES):
        y = top + i * lh
        if ln[0] == 'cmd':
            txt = f'<tspan fill="{LIME}">renan@request</tspan><tspan fill="#7d929c">:</tspan><tspan fill="{GOLD_HI}">~</tspan><tspan fill="#7d929c">$ </tspan><tspan fill="#ffffff">{esc(ln[1])}</tspan>'
            dur = 0.25 + len(ln[1]) * 0.06
        elif ln[0] == 'kv':
            txt = f'<tspan fill="{GOLD_HI}">{esc(ln[1])}:</tspan> <tspan fill="#eef3f4">{esc(ln[2])}</tspan>'
            dur = 0.12
        elif ln[0] == 'hot':
            txt = f'<tspan fill="#c4ef86">{esc(ln[1])}</tspan>'
            dur = 0.12
        else:
            txt = f'<tspan fill="#c4d0d5">{esc(ln[1])}</tspan>'
            dur = 0.12
        rows.append(f'<clipPath id="c{i}"><rect x="40" y="{y - 22}" width="0" height="{lh}"><animate attributeName="width" from="0" to="1120" begin="{t:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>'
                    f'<text clip-path="url(#c{i})" x="44" y="{y}" font-family="{MONO}" font-size="17" xml:space="preserve">{txt}</text>')
        t += dur + (0.35 if ln[0] == 'cmd' else 0.08)
    cy = top + len(TERM_LINES) * lh
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Terminal: whoami e perfil.">
<defs><linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="{GOLD}"/><stop offset=".5" stop-color="{GOLD_HI}"/><stop offset="1" stop-color="{LIME}"/></linearGradient></defs>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="16" fill="#121c22" stroke="url(#edge)" stroke-width="2"/>
<path d="M2.5 48 V17.5 Q2.5 2.5 17.5 2.5 H{W - 17.5} Q{W - 2.5} 2.5 {W - 2.5} 17.5 V48 Z" fill="#0d151a"/>
<circle cx="30" cy="25" r="7" fill="#e8512f"/><circle cx="54" cy="25" r="7" fill="{GOLD}"/><circle cx="78" cy="25" r="7" fill="{LIME}"/>
<text x="600" y="30" text-anchor="middle" font-family="{MONO}" font-size="14" fill="#7d929c">renan@request: ~</text>
{''.join(rows)}
<text x="44" y="{cy}" font-family="{MONO}" font-size="17" opacity="0"><tspan fill="{LIME}">renan@request</tspan><tspan fill="#7d929c">:</tspan><tspan fill="{GOLD_HI}">~</tspan><tspan fill="#7d929c">$ </tspan><tspan fill="{LIME}">▌<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan>
  <animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur=".01s" fill="freeze"/></text>
</svg>
'''


# ───────────────────────── footer ─────────────────────────

def footer():
    W, H = 1200, 170
    d = centered('Valeu pela visita! · Thanks for stopping by!', 34, W / 2, 112)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Valeu pela visita! Thanks for stopping by!">
<defs>{RIB_GRAD}<filter id="s" x="-10%" y="-40%" width="120%" height="180%"><feDropShadow dx="0" dy="3" stdDeviation="6" flood-color="#0b1430" flood-opacity=".6"/></filter>
  <clipPath id="f"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<g clip-path="url(#f)">
  <image href="{data_uri('foot.jpg')}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>
  {ribbons(W, H, 21, 2, (2, 4))}
  {petals(W, H, 9, 10)}
  {cube_mark(600, 44, 24)}
  <path d="{d}" fill="#ffffff" filter="url(#s)"/>
  <text x="600" y="146" text-anchor="middle" font-family="{MONO}" font-size="15" fill="#fff6ea">renan@request:~$ exit</text>
</g>
</svg>
'''


SECTIONS = [
    ('sobre', 'Sobre mim · About me', '~/whoami', 'b1'),               # morning
    ('request-coffee', 'Request.Coffee', '~/request.coffee', 'b2'),
    ('trajetoria', 'Trajetória', '~/git log --career', 'b3'),          # afternoon
    ('projetos', 'Projetos', '~/projetos', 'b4'),
    ('stack', 'Stack', '~/stack', 'b5'),
    ('linkedin', 'No LinkedIn eu escrevo sobre', '~/posts', 'b6'),     # golden hour
    ('github', 'Atividade no GitHub', '~/contribuições', 'b7'),        # sunset
    ('offline', 'Fora do terminal', '~/offline', 'b8'),                # night
]

if __name__ == '__main__':
    (OUT / 'sections').mkdir(parents=True, exist_ok=True)
    files = {'header.svg': header(), 'terminal.svg': terminal(), 'footer.svg': footer()}
    for i, (name, title, label, strip) in enumerate(SECTIONS):
        files[f'sections/{name}.svg'] = banner(title, label, strip, 30 + i * 7)
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding='utf-8')
        print(f'{name:32} {len(svg.encode()) // 1024:>5} KB')
