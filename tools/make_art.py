#!/usr/bin/env python3
"""Draws the placeholder panoramas in art/ for The Friend of the People.

Every hotspot in index.html gets a drawing at its own x/y, so the art always lines up
with the game. Run from the repository root after moving a hotspot:

    python3 tools/make_art.py            # writes art/*.svg
    python3 tools/make_art.py --refs     # also renders gemini/*.jpg reference images

To use painted artwork instead, drop the image into art/ and point the scene's
`image:` at it, then re-place the hotspots with the gear (tune mode) in the game.
"""
import json, math, random, subprocess, os, sys

W, H = 3200, 1000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = '#2a1a10'

# ------------------------------------------------------------------ primitives
def f(v): return f'{v:.1f}'
def pts(p): return ' '.join(f'{f(x)},{f(y)}' for x, y in p)
def rect(x, y, w, h, fill, stroke=None, sw=3, rx=0, op=1, extra=''):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    o = f' opacity="{op}"' if op != 1 else ''
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="{fill}"{s}{o} {extra}/>'
def poly(p, fill, stroke=INK, sw=3, op=1):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ''
    o = f' opacity="{op}"' if op != 1 else ''
    return f'<polygon points="{pts(p)}" fill="{fill}"{s}{o}/>'
def path(d, fill='none', stroke=INK, sw=3, op=1, cap='round'):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}" stroke-linejoin="round"' if stroke else ''
    o = f' opacity="{op}"' if op != 1 else ''
    return f'<path d="{d}" fill="{fill}"{s}{o}/>'
def circ(x, y, r, fill, stroke=INK, sw=3, op=1):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    o = f' opacity="{op}"' if op != 1 else ''
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}"{s}{o}/>'
def ell(x, y, rx, ry, fill, stroke=INK, sw=3, op=1, rot=0):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    o = f' opacity="{op}"' if op != 1 else ''
    t = f' transform="rotate({rot} {f(x)} {f(y)})"' if rot else ''
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}"{s}{o}{t}/>'
def line(x1, y1, x2, y2, stroke=INK, sw=3, op=1):
    o = f' opacity="{op}"' if op != 1 else ''
    return f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{o}/>'
def text(x, y, s, size=20, fill=INK, anchor='middle', font='Georgia, serif', weight='normal', op=1, ls=2, rot=0):
    o = f' opacity="{op}"' if op != 1 else ''
    t = f' transform="rotate({rot} {f(x)} {f(y)})"' if rot else ''
    return (f'<text x="{f(x)}" y="{f(y)}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-family="{font}" font-weight="{weight}" letter-spacing="{ls}"{o}{t}>{s}</text>')
def g(items, extra=''): return f'<g {extra}>' + ''.join(items) + '</g>'

def X(fx): return fx * W
def Y(fy): return fy * H

BLUE, WHITE, RED = '#2a4a8a', '#f2efe6', '#b02a2a'

# ------------------------------------------------------------------ people (Paris, 1793)
SKINS = ['#e0b48c', '#c98f63', '#b07850', '#8d5a3b', '#d9a679', '#a96f4a', '#f0c8a0']
HAIR = ['#2b1d14', '#3d2a1a', '#5a4030', '#1a1410', '#8a8580', '#7a4a2a']
COATS = ['#3a4a6a', '#5a4a3a', '#6a5a48', '#2f3a2f', '#7a3a2a', '#4a4040', '#8a7a5a']
DRESSES = ['#8a6a5a', '#a08060', '#6a7a8a', '#b8a080', '#7a5a6a', '#c8b898', '#9a4a3a']

def person(cx, feet, h, *, skin='#d9a679', coat='#3a4a6a', legs='#e8e0cc', hair='#3d2a1a', female=False,
           dress='#8a6a5a', apron=None, fichu=True, hat=None, sash=False, arm='down', facing=1, seated=False,
           hold=None, wig=False, bald=False, waistcoat='#e8dcc0', stripes=False):
    """A standing or seated Parisian of 1793. feet = y of the soles, h = full height in px."""
    out = []
    hr = h * 0.068
    head_y = feet - h + hr * 1.05
    sh_y = feet - h * 0.80
    sw = h * 0.25
    if seated:
        seat_y = feet - h * 0.28
        knee_x = cx + facing * h * 0.20
        out.append(rect(cx - h*0.16, seat_y, h*0.32, h*0.05, '#6b4a2b', INK, 2))
        out.append(line(cx - h*0.13, seat_y + h*0.05, cx - h*0.13, feet, INK, 5))
        out.append(line(cx + h*0.13, seat_y + h*0.05, cx + h*0.13, feet, INK, 5))
        out.append(line(knee_x, seat_y, knee_x, feet - 4, dress if female else legs, h*0.06))
        out.append(ell(knee_x + facing*6, feet - 3, h*0.045, h*0.016, '#2a1a10', None))
        body_col = dress if female else coat
        body = (f'M{f(cx - sw/2)},{f(sh_y)} L{f(cx + sw/2)},{f(sh_y)} Q{f(cx + sw*0.6)},{f(seat_y - h*0.15)} '
                f'{f(cx + sw*0.55)},{f(seat_y)} L{f(knee_x + facing*h*0.05)},{f(seat_y - h*0.02)} '
                f'L{f(knee_x + facing*h*0.05)},{f(seat_y + (h*0.14 if female else h*0.05))} '
                f'L{f(cx - sw*0.55)},{f(seat_y + h*0.06)} Q{f(cx - sw*0.62)},{f(seat_y - h*0.2)} {f(cx - sw/2)},{f(sh_y)} Z')
        out.append(path(body, body_col))
        if female and apron:
            out.append(rect(cx - sw*0.3, sh_y + h*0.22, sw*0.6, h*0.2, apron, INK, 2))
    elif female:
        hem_y = feet - h * 0.03
        hw = h * 0.40
        body = (f'M{f(cx - sw/2)},{f(sh_y)} L{f(cx + sw/2)},{f(sh_y)} '
                f'L{f(cx + sw*0.36)},{f(sh_y + h*0.24)} Q{f(cx + hw*0.45)},{f(sh_y + h*0.45)} {f(cx + hw/2)},{f(hem_y)} '
                f'Q{f(cx)},{f(hem_y + h*0.015)} {f(cx - hw/2)},{f(hem_y)} '
                f'Q{f(cx - hw*0.45)},{f(sh_y + h*0.45)} {f(cx - sw*0.36)},{f(sh_y + h*0.24)} Z')
        out.append(path(body, dress))
        if stripes:
            for k in range(-3, 4):
                out.append(line(cx + k*hw*0.11, sh_y + h*0.26, cx + k*hw*0.15, hem_y - 6, '#00000022', 4))
        if apron:
            out.append(path(f'M{f(cx - sw*0.36)},{f(sh_y + h*0.25)} L{f(cx + sw*0.36)},{f(sh_y + h*0.25)} '
                            f'L{f(cx + hw*0.32)},{f(hem_y - h*0.08)} L{f(cx - hw*0.32)},{f(hem_y - h*0.08)} Z', apron, INK, 2))
        for dx in (-h*0.05, h*0.05):
            out.append(ell(cx + dx + facing*5, feet - 3, h*0.04, h*0.014, '#2a1a10', None))
    else:
        hem_y = feet - h * 0.36
        for dx in (-h*0.055, h*0.055):
            out.append(line(cx + dx, hem_y - 8, cx + dx, feet - 6, legs, h*0.068))
            out.append(ell(cx + dx + facing*6, feet - 4, h*0.05, h*0.018, '#2a1a10', None))
        if stripes:
            for dx in (-h*0.055, h*0.055):
                for k in (-1, 1):
                    out.append(line(cx + dx + k*h*0.015, hem_y, cx + dx + k*h*0.015, feet - 10, '#b02a2a', 2))
        hw = h * 0.30
        body = (f'M{f(cx - sw/2)},{f(sh_y)} L{f(cx + sw/2)},{f(sh_y)} '
                f'Q{f(cx + sw*0.6)},{f((sh_y+hem_y)/2)} {f(cx + hw/2)},{f(hem_y)} '
                f'L{f(cx + h*0.02)},{f(hem_y - h*0.06)} L{f(cx - h*0.02)},{f(hem_y - h*0.06)} '
                f'L{f(cx - hw/2)},{f(hem_y)} Q{f(cx - sw*0.6)},{f((sh_y+hem_y)/2)} {f(cx - sw/2)},{f(sh_y)} Z')
        out.append(path(body, coat))
        if waistcoat:
            out.append(rect(cx - sw*0.13, sh_y + 6, sw*0.26, h*0.26, waistcoat, INK, 1.5))
            out.append(path(f'M{f(cx - sw*0.3)},{f(sh_y)} L{f(cx - sw*0.08)},{f(sh_y + h*0.16)}', 'none', '#00000040', 3))
            out.append(path(f'M{f(cx + sw*0.3)},{f(sh_y)} L{f(cx + sw*0.08)},{f(sh_y + h*0.16)}', 'none', '#00000040', 3))
    if sash:
        y1, y2 = sh_y + h*0.04, sh_y + h*0.34
        for k, c in enumerate((BLUE, WHITE, RED)):
            out.append(line(cx - sw*0.42, y1 + k*h*0.018, cx + sw*0.42, y2 + k*h*0.018, c, h*0.02))
    # arms
    ax = cx + facing * sw * 0.48
    bx = cx - facing * sw * 0.48
    aw = h * 0.055
    sleeve = dress if female else coat
    def arm_to(sx, ex, ey):
        out.append(path(f'M{f(sx)},{f(sh_y + 8)} Q{f((sx+ex)/2 + (ex-sx)*0.1)},{f((sh_y+ey)/2)} {f(ex)},{f(ey)}', 'none', sleeve, aw * 1.25))
        out.append(path(f'M{f(sx + (ex-sx)*0.7)},{f(sh_y + (ey-sh_y)*0.7)} L{f(ex)},{f(ey)}', 'none', skin, aw))
        out.append(circ(ex, ey, aw * 0.55, skin, None))
    if arm == 'raise':
        arm_to(ax, ax + facing*h*0.12, sh_y - h*0.14); arm_to(bx, bx - facing*h*0.02, sh_y + h*0.33)
        hand = (ax + facing*h*0.12, sh_y - h*0.14)
    elif arm == 'out':
        arm_to(ax, ax + facing*h*0.20, sh_y + h*0.12); arm_to(bx, bx - facing*h*0.02, sh_y + h*0.33)
        hand = (ax + facing*h*0.20, sh_y + h*0.12)
    elif arm == 'both':
        arm_to(ax, ax + facing*h*0.16, sh_y + h*0.22); arm_to(bx, bx + facing*h*0.10, sh_y + h*0.24)
        hand = (ax + facing*h*0.16, sh_y + h*0.22)
    elif arm == 'head':
        arm_to(ax, cx + facing*hr*0.9, head_y - hr*0.3); arm_to(bx, bx - facing*h*0.02, sh_y + h*0.33)
        hand = (cx + facing*hr*0.9, head_y - hr*0.3)
    elif arm == 'fold':
        arm_to(ax, cx - facing*sw*0.15, sh_y + h*0.2); arm_to(bx, cx + facing*sw*0.15, sh_y + h*0.22)
        hand = (cx, sh_y + h*0.2)
    else:
        arm_to(ax, ax + facing*h*0.04, sh_y + h*0.32); arm_to(bx, bx - facing*h*0.03, sh_y + h*0.32)
        hand = (ax + facing*h*0.04, sh_y + h*0.32)
    if seated and arm == 'down':
        hand = (cx + facing*h*0.14, feet - h*0.33)
    # neck, cravat or fichu, head
    out.append(rect(cx - hr*0.35, head_y + hr*0.6, hr*0.7, hr*0.9, skin, None))
    if female and fichu:
        out.append(poly([(cx - sw*0.42, sh_y + 2), (cx + sw*0.42, sh_y + 2), (cx, sh_y + h*0.17)], '#f6f1e6', INK, 2))
    elif not female:
        out.append(poly([(cx - hr*0.6, sh_y - 2), (cx + hr*0.6, sh_y - 2), (cx, sh_y + h*0.07)], '#f6f1e6', INK, 1.5))
    out.append(circ(cx, head_y, hr, skin, INK, 2.5))
    hcol = '#e8e4dc' if wig else hair
    if female:
        out.append(path(f'M{f(cx - hr*1.02)},{f(head_y + hr*0.3)} Q{f(cx - hr*1.1)},{f(head_y - hr*1.15)} {f(cx)},{f(head_y - hr*1.08)} '
                        f'Q{f(cx + hr*1.1)},{f(head_y - hr*1.15)} {f(cx + hr*1.02)},{f(head_y + hr*0.3)} '
                        f'Q{f(cx + hr*0.6)},{f(head_y - hr*0.55)} {f(cx)},{f(head_y - hr*0.6)} Q{f(cx - hr*0.6)},{f(head_y - hr*0.55)} {f(cx - hr*1.02)},{f(head_y + hr*0.3)} Z', hcol, INK, 2))
    elif not bald:
        out.append(path(f'M{f(cx - hr*0.98)},{f(head_y + hr*0.2)} Q{f(cx - hr)},{f(head_y - hr*1.1)} {f(cx)},{f(head_y - hr*1.06)} '
                        f'Q{f(cx + hr)},{f(head_y - hr*1.1)} {f(cx + hr*0.98)},{f(head_y + hr*0.2)} '
                        f'Q{f(cx + hr*0.5)},{f(head_y - hr*0.5)} {f(cx)},{f(head_y - hr*0.55)} Q{f(cx - hr*0.5)},{f(head_y - hr*0.5)} {f(cx - hr*0.98)},{f(head_y + hr*0.2)} Z', hcol, INK, 2))
        if wig:
            for dy in (0.15, 0.55):
                out.append(ell(cx - facing*hr*0.95, head_y + hr*dy, hr*0.3, hr*0.18, hcol, INK, 1.5))
        out.append(path(f'M{f(cx - facing*hr*0.8)},{f(head_y + hr*0.6)} q{f(-facing*hr*0.2)},{f(hr*0.5)} 0,{f(hr*0.9)}', 'none', hcol, hr*0.35))
    # hats
    if hat == 'bicorne':
        out.append(path(f'M{f(cx - hr*2.0)},{f(head_y - hr*0.55)} Q{f(cx)},{f(head_y - hr*2.6)} {f(cx + hr*2.0)},{f(head_y - hr*0.55)} '
                        f'Q{f(cx)},{f(head_y - hr*1.0)} {f(cx - hr*2.0)},{f(head_y - hr*0.55)} Z', '#1a1612', INK, 2))
        for k, c in enumerate((BLUE, WHITE, RED)):
            out.append(circ(cx + facing*hr*0.9, head_y - hr*1.25, hr*(0.42 - k*0.12), c, None))
    elif hat == 'round':
        out.append(ell(cx, head_y - hr*0.75, hr*1.7, hr*0.32, '#1a1612', INK, 2))
        out.append(rect(cx - hr*0.95, head_y - hr*2.2, hr*1.9, hr*1.45, '#1a1612', INK, 2))
        out.append(circ(cx + facing*hr*0.6, head_y - hr*1.1, hr*0.3, BLUE, None) + circ(cx + facing*hr*0.6, head_y - hr*1.1, hr*0.18, RED, None))
    elif hat == 'tall':
        out.append(ell(cx, head_y - hr*0.75, hr*1.8, hr*0.35, '#2a2a2a', INK, 2))
        out.append(poly([(cx - hr*0.9, head_y - hr*0.75), (cx + hr*0.9, head_y - hr*0.75), (cx + hr*0.75, head_y - hr*2.9), (cx - hr*0.75, head_y - hr*2.9)], '#2a2a2a', INK, 2))
        out.append(rect(cx - hr*0.86, head_y - hr*1.35, hr*1.72, hr*0.35, '#3f6a4a', None))
    elif hat == 'redcap':
        out.append(path(f'M{f(cx - hr*1.05)},{f(head_y - hr*0.25)} Q{f(cx - hr*0.6)},{f(head_y - hr*2.0)} {f(cx + facing*hr*0.9)},{f(head_y - hr*1.7)} '
                        f'Q{f(cx + facing*hr*1.6)},{f(head_y - hr*1.2)} {f(cx + facing*hr*1.25)},{f(head_y - hr*0.7)} '
                        f'L{f(cx + hr*1.05)},{f(head_y - hr*0.25)} Z', '#b02020', INK, 2))
        out.append(circ(cx - facing*hr*0.5, head_y - hr*0.55, hr*0.25, BLUE, None))
    elif hat == 'mobcap':
        out.append(ell(cx, head_y - hr*0.55, hr*1.25, hr*0.85, '#f6f1e6', INK, 2))
        out.append(path(f'M{f(cx - hr*1.25)},{f(head_y - hr*0.3)} q{f(hr*0.42)},{f(hr*0.25)} {f(hr*0.83)},0 q{f(hr*0.42)},{f(hr*0.25)} {f(hr*0.83)},0 q{f(hr*0.42)},{f(hr*0.25)} {f(hr*0.83)},0', 'none', INK, 1.5))
    elif hat == 'blackcap':
        out.append(ell(cx, head_y - hr*0.55, hr*1.2, hr*0.8, '#1e1a1a', INK, 2))
    # face
    ex = cx + facing * hr * 0.32
    out.append(circ(ex, head_y - hr*0.05, hr*0.09, INK, None))
    out.append(circ(ex - facing*hr*0.45, head_y - hr*0.05, hr*0.08, INK, None, op=0.8))
    out.append(path(f'M{f(cx + facing*hr*0.62)},{f(head_y)} L{f(cx + facing*hr*0.78)},{f(head_y + hr*0.28)} L{f(cx + facing*hr*0.6)},{f(head_y + hr*0.3)}', 'none', INK, 2))
    out.append(path(f'M{f(cx + facing*hr*0.15)},{f(head_y + hr*0.55)} L{f(cx + facing*hr*0.5)},{f(head_y + hr*0.52)}', 'none', INK, 2))
    # held things
    hx, hy = hand
    if hold in ('paper', 'papers'):
        n = 3 if hold == 'papers' else 1
        for k in range(n):
            out.append(rect(hx - h*0.04 + k*6, hy - h*0.07 - k*6, h*0.08, h*0.1, '#f3ead2', INK, 2))
    elif hold == 'pen':
        out.append(line(hx, hy, hx + facing*h*0.05, hy - h*0.07, '#f0f0e8', 4))
    elif hold == 'keys':
        out.append(circ(hx, hy + h*0.03, h*0.035, 'none', '#555', 4))
        for k in range(3):
            out.append(line(hx - 6 + k*6, hy + h*0.06, hx - 8 + k*6, hy + h*0.11, '#555', 4))
    elif hold == 'musket':
        out.append(line(hx, hy + h*0.25, hx + facing*h*0.05, hy - h*0.45, '#5a3a20', 9))
        out.append(line(hx + facing*h*0.05, hy - h*0.45, hx + facing*h*0.06, hy - h*0.58, '#888', 4))
    elif hold == 'sickle':
        out.append(path(f'M{f(hx)},{f(hy)} l{f(facing*12)},-{f(h*0.04)} q{f(facing*h*0.08)},-{f(h*0.04)} {f(facing*h*0.04)},-{f(h*0.12)}', 'none', '#999', 5))
    elif hold == 'yoke':
        out.append(line(cx - h*0.28, sh_y - 4, cx + h*0.28, sh_y - 4, '#6b4a2b', 9))
        for dx in (-h*0.28, h*0.28):
            out.append(line(cx + dx, sh_y, cx + dx, sh_y + h*0.25, '#5a4030', 2))
            out.append(rect(cx + dx - h*0.06, sh_y + h*0.25, h*0.12, h*0.13, '#8a6a3a', INK, 2))
    elif hold == 'lantern':
        out.append(line(hx, hy, hx, hy + h*0.04, '#333', 3))
        out.append(rect(hx - h*0.035, hy + h*0.04, h*0.07, h*0.09, '#ffd070', INK, 2))
        out.append(ell(hx, hy + h*0.085, h*0.25, h*0.25, 'url(#glow)', None))
    elif hold == 'sketch':
        out.append(rect(hx - h*0.07, hy - h*0.1, h*0.12, h*0.15, '#efe6cc', INK, 2))
        out.append(path(f'M{f(hx - h*0.05)},{f(hy - h*0.02)} q{f(h*0.03)},-{f(h*0.04)} {f(h*0.07)},0', 'none', '#555', 2))
    elif hold == 'flowers':
        for k in range(5):
            out.append(circ(hx - 10 + k*5, hy - 10 - (k % 2)*8, 7, ['#e04050', '#f0e0e0', '#3050c0'][k % 3], INK, 1))
    elif hold == 'tray':
        out.append(rect(hx - h*0.12, hy - 6, h*0.24, 12, '#7a5230', INK, 2))
        for k in range(5):
            out.append(circ(hx - h*0.09 + k*h*0.045, hy - 12, 8, '#c0c0c8', INK, 1.5))
    elif hold == 'fan':
        out.append(path(f'M{f(hx)},{f(hy)} l-{f(h*0.05)},-{f(h*0.08)} q{f(h*0.05)},-{f(h*0.02)} {f(h*0.1)},0 Z', '#e8d8c0', INK, 1.5))
    elif hold == 'whip':
        out.append(path(f'M{f(hx)},{f(hy)} q{f(facing*30)},-{f(h*0.25)} {f(facing*80)},-{f(h*0.3)}', 'none', '#3a2414', 3))
    elif hold == 'plumehat':
        out.append(ell(hx, hy, h*0.09, h*0.03, '#151515', INK, 2) + ell(hx, hy - h*0.03, h*0.05, h*0.03, '#151515', None))
        for k in range(3):
            out.append(path(f'M{f(hx - h*0.02 + k*8)},{f(hy - h*0.05)} q{f(10 + k*4)},-{f(h*0.08)} {f(28 + k*6)},-{f(h*0.05)}', 'none', '#202020', 6))
    elif hold == 'hat':
        out.append(ell(hx, hy, h*0.08, h*0.025, '#2a3a2a', INK, 2) + rect(hx - h*0.045, hy - h*0.07, h*0.09, h*0.07, '#2a3a2a', INK, 2))
    elif hold == 'spoons':
        out.append(rect(hx - h*0.05, hy - h*0.03, h*0.1, h*0.06, '#d8d0c0', INK, 2))
        for k in range(3):
            out.append(line(hx - h*0.03 + k*10, hy - h*0.03, hx - h*0.035 + k*10, hy - h*0.09, '#c8c8d0', 3))
    elif hold == 'bundle':
        out.append(rect(hx - h*0.07, hy - h*0.04, h*0.14, h*0.1, '#e8e0cc', INK, 2))
        out.append(line(hx - h*0.07, hy, hx + h*0.07, hy, '#8a6a3a', 3))
    return ''.join(out)

def auto_person(hx, hy, k=0.47, **kw):
    """Figure whose chest lands on the hotspot; lower on screen = closer = larger."""
    feet = Y(hy) / (1 - 0.62 * k)
    h = feet * k
    return person(X(hx), feet, h, **kw)

def chest_person(hx, hy, h, **kw):
    """Figure of a given height whose chest lands on the hotspot."""
    return person(X(hx), Y(hy) + 0.62 * h, h, **kw)

def crowd(x0, x1, feet, h, n, seed=1, dark=0.0, caps=0.3):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        cx = x0 + (x1 - x0) * (i + rnd.random() * 0.6) / n
        hh = h * (0.9 + rnd.random() * 0.2)
        fem = rnd.random() < 0.42
        hat = rnd.choice(['mobcap', 'mobcap', None]) if fem else rnd.choice(['redcap', 'round', 'bicorne', None] if rnd.random() < caps * 2 else [None, 'round'])
        out.append(person(cx, feet + rnd.random() * 10, hh, skin=rnd.choice(SKINS), coat=rnd.choice(COATS),
                          dress=rnd.choice(DRESSES), legs=rnd.choice(['#e8e0cc', '#c8c0b0', '#5a4a3a', '#d8d0c0']),
                          hair=rnd.choice(HAIR), female=fem, hat=hat, facing=rnd.choice([1, -1]),
                          arm=rnd.choice(['down', 'down', 'out', 'raise']), stripes=not fem and rnd.random() < 0.3,
                          apron=rnd.choice([None, '#e8e0cc']) if fem else None))
    return g(out, f'opacity="{1 - dark:.2f}"')

# ------------------------------------------------------------------ architecture & props
def panelling(x0, x1, y0, y1, base='#e8dcc0', gilt='#c8a050', scars=()):
    out = [rect(x0, y0, x1 - x0, y1 - y0, base, None)]
    pw = 220
    for x in range(int(x0), int(x1), pw):
        out.append(rect(x + 20, y0 + 40, pw - 40, (y1 - y0) * 0.45, 'none', gilt, 4))
        out.append(rect(x + 20, y0 + 60 + (y1 - y0) * 0.5, pw - 40, (y1 - y0) * 0.35, 'none', gilt, 4))
    for sx, sy in scars:
        out.append(ell(sx, sy, 34, 26, '#f4ecdc', '#b8a888', 2) + path(f'M{sx-20},{sy-8} l40,16 M{sx-14},{sy+10} l30,-18', 'none', '#b8a888', 2))
    return ''.join(out)

def window(x, y, w, h, sky='#cfe0ef', frame='#e8dcc0'):
    out = [rect(x, y, w, h, sky, INK, 4)]
    for k in range(1, 3):
        out.append(line(x, y + k*h/3, x + w, y + k*h/3, frame, 6))
    out.append(line(x + w/2, y, x + w/2, y + h, frame, 6))
    return ''.join(out)

def table(x0, x1, top, floor, fill='#7a5230', cloth=None):
    out = [rect(x0, top, x1 - x0, 18, fill, INK, 3),
           rect(x0 + 20, top + 18, 16, floor - top - 18, fill, INK, 2.5),
           rect(x1 - 36, top + 18, 16, floor - top - 18, fill, INK, 2.5)]
    if cloth:
        out.insert(0, rect(x0 - 10, top - 4, x1 - x0 + 20, 70, cloth, INK, 2))
    return ''.join(out)

def paper(x, y, s=1.0, rot=0, fill='#f3ead2', lines=4, seal=None):
    out = [rect(x - 34*s, y - 24*s, 68*s, 48*s, fill, INK, 2, extra=f'transform="rotate({rot} {f(x)} {f(y)})"')]
    for k in range(lines):
        out.append(line(x - 24*s, y - 12*s + k*8*s, x + 22*s, y - 12*s + k*8*s, '#8a7a5a', 1.5))
    if seal:
        out.append(circ(x + 18*s, y + 14*s, 7*s, seal, INK, 1.5))
    return ''.join(out)

def poster(x, y, w, h, title='', cols=2, fill='#efe4c8'):
    out = [rect(x - w/2, y - h/2, w, h, fill, INK, 3)]
    if title:
        out.append(text(x, y - h/2 + 30, title, 18, INK, ls=2))
    for c in range(cols):
        cx0 = x - w/2 + 24 + c * (w - 48) / cols
        for k in range(12):
            out.append(line(cx0, y - h/2 + 52 + k*((h - 70)/12), cx0 + (w - 48)/cols - 24, y - h/2 + 52 + k*((h - 70)/12), '#6a5a40', 2))
    return ''.join(out)

def candle(x, y, h=50):
    return (rect(x - 6, y - h, 12, h, '#f0e8d0', INK, 1.5) + ell(x, y - h - 8, 5, 10, '#ffd060', None) +
            ell(x, y - h - 8, 40, 40, 'url(#glow)', None))

def bust(x, y, s=1.0, fill='#eeeae2'):
    return (rect(x - 40*s, y + 40*s, 80*s, 160*s, '#d8d0c0', INK, 3) +
            path(f'M{f(x - 60*s)},{f(y + 40*s)} Q{f(x)},{f(y - 20*s)} {f(x + 60*s)},{f(y + 40*s)} Z', fill, INK, 3) +
            circ(x, y - 30*s, 34*s, fill, INK, 3) + path(f'M{f(x - 30*s)},{f(y - 50*s)} q30,-20 60,0', 'none', '#c8c0b0', 4))

def bath(x, y, s=1.0, sheet=True, plank=True):
    out = [path(f'M{f(x - 150*s)},{f(y - 40*s)} L{f(x + 60*s)},{f(y - 40*s)} Q{f(x + 150*s)},{f(y - 70*s)} {f(x + 150*s)},{f(y - 140*s)} '
                f'L{f(x + 190*s)},{f(y - 140*s)} Q{f(x + 200*s)},{f(y + 40*s)} {f(x + 40*s)},{f(y + 50*s)} L{f(x - 140*s)},{f(y + 50*s)} Q{f(x - 170*s)},{f(y)} {f(x - 150*s)},{f(y - 40*s)} Z',
                '#b87333', INK, 4)]
    out.append(path(f'M{f(x - 140*s)},{f(y)} Q{f(x)},{f(y + 20*s)} {f(x + 160*s)},{f(y)}', 'none', '#00000030', 4))
    if sheet:
        out.append(path(f'M{f(x - 150*s)},{f(y - 42*s)} Q{f(x)},{f(y - 70*s)} {f(x + 150*s)},{f(y - 60*s)} L{f(x + 140*s)},{f(y - 10*s)} Q{f(x)},{f(y - 20*s)} {f(x - 150*s)},{f(y - 10*s)} Z', '#f3efe6', INK, 2))
    if plank:
        out.append(rect(x - 170*s, y - 62*s, 260*s, 18*s, '#a07a48', INK, 2.5))
    return ''.join(out)

def crate(x, y, s=1.0):
    return (rect(x - 50*s, y - 80*s, 100*s, 80*s, '#9a7a50', INK, 3) + line(x - 50*s, y - 40*s, x + 50*s, y - 40*s, '#6b4a2b', 2))

def tricolour(x, y, w, h):
    return rect(x, y, w/3, h, BLUE, INK, 2) + rect(x + w/3, y, w/3, h, WHITE, INK, 2) + rect(x + 2*w/3, y, w/3, h, RED, INK, 2)

def house(x, base, w, h, wall='#d8d0c0', roof='#5a6470', windows=True, seed=0):
    rnd = random.Random(seed)
    out = [rect(x, base - h, w, h, wall, INK, 2), poly([(x - 4, base - h), (x + w + 4, base - h), (x + w - 10, base - h - h*0.35), (x + 10, base - h - h*0.35)], roof, INK, 2)]
    if windows and h > 20:
        rows = max(1, int(h // 28)); cols = max(1, int(w // 24))
        for r in range(rows):
            for c in range(cols):
                if rnd.random() < 0.85:
                    out.append(rect(x + 6 + c * (w - 8) / cols, base - h + 6 + r * (h - 8) / rows, max(3, w / cols * 0.4), max(4, h / rows * 0.45), '#3a3a44', None))
    return ''.join(out)

def tree(x, base, h, fill='#4a6a3a'):
    return rect(x - h*0.04, base - h*0.4, h*0.08, h*0.4, '#5a4030', INK, 2) + ell(x, base - h*0.62, h*0.26, h*0.36, fill, INK, 2)

def torch(x, y):
    return (rect(x - 6, y, 12, 70, '#4a2e1a', INK, 2) + ell(x, y + 5, 70, 70, 'url(#glow)', None) +
            path(f'M{f(x - 12)},{f(y + 2)} Q{f(x - 8)},{f(y - 30)} {f(x)},{f(y - 44)} Q{f(x + 9)},{f(y - 24)} {f(x + 12)},{f(y + 2)} Z', '#f0a030', '#c05a10', 2))

def stone_wall(x0, x1, y0, y1, fill='#d8d2c4', seed=3):
    rnd = random.Random(seed)
    out = [rect(x0, y0, x1 - x0, y1 - y0, fill, None)]
    y = y0
    while y < y1:
        x = x0 - rnd.uniform(0, 60)
        while x < x1:
            w = rnd.uniform(70, 140)
            out.append(rect(x, y, w, 46, 'none', '#00000018', 2))
            x += w
        y += 46
    return ''.join(out)

# ------------------------------------------------------------------ defs
def defs(sky_top, sky_bot, glow='#ffb040'):
    return f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky_top}"/><stop offset="1" stop-color="{sky_bot}"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="{glow}" stop-opacity="0.55"/><stop offset="0.5" stop-color="{glow}" stop-opacity="0.18"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>
<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed="7"/><feColorMatrix type="matrix" values="0 0 0 0 0.16  0 0 0 0 0.1  0 0 0 0 0.05  0 0 0 0.10 0"/></filter>
</defs>'''

def finish(body, sky_top, sky_bot, glow='#ffb040', night=0.0):
    overlay = rect(0, 0, W, H, '#0a1430', None, op=night) if night else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + defs(sky_top, sky_bot, glow) + body + overlay
            + rect(0, 0, W, H, '#000', None, extra='filter="url(#grain)"') + '</svg>')

# ================================================================== SCENES
def committee_room(P, night=False):
    """The salon at the Hôtel de Brionne: shared by the day and night scenes."""
    b = []
    b.append(panelling(0, W, 0, 860, scars=[(X(0.70), Y(0.14)), (X(0.30), 80), (X(0.12), 80), (X(0.86), 80)]))
    b.append(rect(0, 0, W, 40, '#c8a050', INK, 3))
    b.append(rect(0, 860, W, 140, '#8a5a3a', INK, 3))
    for x in range(0, W, 120):
        b.append(line(x, 860, x - 60, 1000, '#00000025', 3))
    # stacks of files along the walls
    rnd = random.Random(5)
    for x0, x1 in ((X(0.16), X(0.26)), (X(0.43), X(0.50)), (X(0.77), X(0.80))):
        x = x0
        while x < x1:
            hh = rnd.uniform(200, 420)
            for k in range(int(hh // 30)):
                b.append(rect(x, 860 - (k + 1) * 30, 70, 28, rnd.choice(['#c8b898', '#a89070', '#d8c8a8']), INK, 1.5))
            x += 76
    # door on the left
    b.append(rect(X(0.005), 180, X(0.075), 680, '#7a5a3a', INK, 4))
    b.append(line(X(0.0425), 180, X(0.0425), 860, INK, 3))
    if not night:
        b.append(tricolour(X(0.0), 120, X(0.09), 44))
        b.append(text(X(0.045), 150, 'UNITÉ, INDIVISIBILITÉ DE LA RÉPUBLIQUE', 13, INK, ls=1))
    # window on the right
    wx = X(P.get('window_tuileries', P.get('garden_night'))[0])
    sky = '#16203a' if night else '#f2d6a8'
    b.append(window(wx - 150, 150, 300, 560, sky))
    if night:
        b.append(circ(wx + 70, 260, 34, '#f4f0dc', None))
        for k in range(3):
            b.append(tree(wx - 110 + k*110, 700, 160, '#1e2a24'))
    else:
        b.append(rect(wx - 148, 470, 296, 80, '#b8b0a0', None) + rect(wx - 148, 550, 296, 158, '#7a9a5a', None))
        for k in range(3):
            b.append(tree(wx - 110 + k*110, 690, 150, '#5a7a4a'))
    # Brutus
    bx, by = P.get('brutus', P.get('brutus_night'))
    b.append(bust(X(bx), Y(by), 1.2))
    # the long green table
    b.append(table(X(0.42), X(0.645), Y(0.68), 930, '#5a3a22', '#2f5a3a'))
    return b

def scene_committee_day(P):
    b = committee_room(P)
    # decree poster and map of France
    dx, dy = X(P['decree_june'][0]), Y(P['decree_june'][1])
    b.append(poster(dx, dy, 220, 300, 'DÉCRET'))
    mx, my = X(P['map_france'][0]), Y(P['map_france'][1])
    b.append(rect(mx - 150, my - 130, 300, 260, '#e8dcb8', INK, 4))
    b.append(path(f'M{mx-90},{my-90} L{mx-20},{my-110} L{mx+60},{my-80} L{mx+100},{my-20} L{mx+80},{my+60} L{mx+20},{my+100} L{mx-60},{my+90} L{mx-110},{my+30} L{mx-120},{my-40} Z', '#c8d8a8', INK, 3))
    rnd = random.Random(8)
    for k in range(14):
        a = k / 14 * math.tau
        b.append(circ(mx + 105*math.cos(a), my + 95*math.sin(a), 6, '#202020', None))
    for px, py in ((-80, 10), (-20, 60), (60, 50), (-70, -60), (20, -20)):
        b.append(circ(mx + px, my + py, 7, '#c02020', None))
    # bench of denouncers
    nx = X(P['denouncers'][0])
    b.append(rect(nx - 130, 780, 260, 22, '#6b4a2b', INK, 3))
    for k, (fem, col) in enumerate(((False, '#e8e0d0'), (True, '#7a6a5a'), (False, '#5a4a3a'))):
        b.append(person(nx - 85 + k*85, 900, 330, skin=SKINS[k + 1], coat=col, dress=col, female=fem, seated=True,
                        hat='mobcap' if fem else None, hold='paper', facing=1, apron='#f0ece0' if k == 0 else None))
    # gendarme
    b.append(auto_person(*P['gendarme_door'], skin='#d9a679', coat='#2a3a6a', legs='#f0ece0', hat='bicorne', facing=1, hold='musket', arm='out', k=0.5))
    # Gaspard at his high desk
    gx = X(P['gaspard'][0])
    b.append(rect(gx + 30, 560, 130, 20, '#6b4a2b', INK, 3) + rect(gx + 85, 580, 20, 320, '#6b4a2b', INK, 3))
    b.append(paper(gx + 95, 552, 0.9, -8))
    b.append(auto_person(*P['gaspard'], skin='#e0b48c', coat='#4a4040', legs='#e8e0cc', hair='#c9c4bc', wig=True, hold='pen', arm='out', facing=1, k=0.5))
    # things on the table
    kx, ky = X(P['knife'][0]), Y(P['knife'][1])
    b.append(rect(kx - 60, ky - 22, 120, 44, '#8a6a3a', INK, 3) + rect(kx - 50, ky - 14, 100, 28, '#5a3a22', None))
    b.append(line(kx - 40, ky, kx + 10, ky, '#c8c8d0', 8) + line(kx + 10, ky, kx + 44, ky, '#1a1410', 10))
    cx_, cy_ = X(P['corday_papers'][0]), Y(P['corday_papers'][1])
    b.append(paper(cx_ - 20, cy_, 0.8, -6) + paper(cx_ + 24, cy_ - 4, 0.7, 8))
    b.append(circ(cx_ - 50, cy_ + 16, 10, '#d8b040', INK, 2) + ell(cx_ + 56, cy_ + 14, 16, 8, '#e8d8c0', INK, 1.5))
    ax, ay = X(P['address_french'][0]), Y(P['address_french'][1])
    b.append(paper(ax, ay, 1.0, 4, lines=5))
    comx, comy = X(P['commission'][0]), Y(P['commission'][1])
    b.append(paper(comx, comy, 1.15, -3, '#faf4e0', 5, seal='#b02a2a'))
    if 'barbaroux_letter' in P:
        lx, ly = X(P['barbaroux_letter'][0]), Y(P['barbaroux_letter'][1])
        b.append(paper(lx, ly, 0.9, -10, '#efe6d0', 4, seal='#3a3a8a'))
    for k in range(4):
        b.append(candle(X(0.44 + k*0.06), Y(0.66), 40))
    # Liberty seal on the wall
    sx, sy = X(P['seal'][0]), Y(P['seal'][1])
    b.append(circ(sx, sy, 90, '#efe4c8', INK, 4) + circ(sx, sy, 78, 'none', '#c8a050', 3))
    b.append(person(sx, sy + 70, 130, skin='#e0b48c', female=True, dress='#f2efe6', hat=None, arm='raise', facing=1))
    b.append(line(sx + 25, sy - 70, sx + 25, sy + 70, '#5a4030', 4) + ell(sx + 25, sy - 74, 12, 9, '#b02020', None))
    # Maubert and Fouquier
    b.append(auto_person(*P['maubert'], skin='#d9a679', coat='#2a3a5a', legs='#e8e0cc', hair='#8a8580', sash=True, arm='out', facing=1, k=0.52))
    b.append(auto_person(*P['fouquier'], skin='#c98f63', coat='#1a1612', legs='#1a1612', waistcoat='#2a2420', hair='#1a1410', hold='plumehat', arm='fold', facing=-1, k=0.52))
    # Corday's trunk on the floor
    tx, ty = X(P['corday_trunk'][0]), Y(P['corday_trunk'][1])
    b.append(rect(tx - 90, ty - 40, 180, 80, '#6b4a2b', INK, 3) + poly([(tx - 90, ty - 40), (tx + 90, ty - 40), (tx + 80, ty - 110), (tx - 80, ty - 110)], '#7a5a3a', INK, 3))
    b.append(rect(tx - 70, ty - 36, 140, 20, '#c8b8a0', None))
    return finish(''.join(b), '#f2d6a8', '#fbecd0')

def scene_committee_night(P):
    b = committee_room(P, night=True)
    # the list, now with additions
    dx, dy = X(P['the_list'][0]), Y(P['the_list'][1])
    b.append(poster(dx, dy, 220, 300, 'DÉCRET'))
    for k in range(3):
        b.append(line(dx + 10, dy + 60 + k*20, dx + 90, dy + 60 + k*20, '#1a1410', 5))
    b.append(text(dx, dy + 168, 'LAUZE DE PERRET', 13, '#7a1a1a', ls=1) + text(dx, dy + 188, 'FAUCHET', 13, '#7a1a1a', ls=1))
    # stove
    sx, sy = X(P['stove'][0]), Y(P['stove'][1])
    b.append(rect(sx - 70, sy - 120, 140, 220, '#3a3a3a', INK, 3) + rect(sx - 40, sy - 40, 80, 60, '#1a1a1a', INK, 2))
    b.append(line(sx, sy - 120, sx, 60, '#3a3a3a', 26))
    b.append(paper(sx + 60, sy + 70, 0.5, 20, '#d8c8a8', 2))
    # sleeping gendarme on the bench
    gx = X(P['sleeping_gendarme'][0])
    b.append(rect(gx - 140, 790, 300, 22, '#6b4a2b', INK, 3))
    b.append(person(gx, 900, 340, skin='#d9a679', coat='#2a3a6a', legs='#f0ece0', seated=True, facing=1))
    b.append(path(f'M{gx - 40},{900 - 340 + 10} Q{gx},{900 - 340 - 30} {gx + 40},{900 - 340 + 10} Z', '#1a1612', INK, 2))
    # Gaspard with his lantern
    b.append(auto_person(*P['gaspard_night'], skin='#e0b48c', coat='#4a4040', legs='#e8e0cc', hair='#c9c4bc', wig=True, hold='lantern', arm='out', facing=1, k=0.5))
    # papers on the table
    rx, ry = X(P['prewritten_report'][0]), Y(P['prewritten_report'][1])
    b.append(paper(rx, ry, 1.3, -2, '#faf4e0', 6) + ell(rx, ry, 160, 120, 'url(#glow)', None))
    b.append(candle(rx + 90, ry - 10, 36))
    if 'copies' in P:
        cx_, cy_ = X(P['copies'][0]), Y(P['copies'][1])
        b.append(paper(cx_, cy_, 0.7, 8) + paper(cx_ + 10, cy_ - 8, 0.7, -4))
    # Maubert's desk drawer with warrants
    wx, wy = X(P['warrants'][0]), Y(P['warrants'][1])
    b.append(rect(wx - 110, wy - 30, 220, 280, '#5a3a22', INK, 3) + rect(wx - 100, wy - 10, 200, 60, '#7a5a3a', INK, 2))
    for k in range(5):
        b.append(rect(wx - 80 + k*4, wy - 6 - k*4, 150, 40, '#efe6d0', INK, 1.5))
    # portfolio and plumed hat on a chair
    fx, fy = X(P['fouquier_note'][0]), Y(P['fouquier_note'][1])
    b.append(rect(fx - 70, fy + 30, 140, 16, '#6b4a2b', INK, 3) + line(fx - 60, fy + 46, fx - 60, 930, INK, 6) + line(fx + 60, fy + 46, fx + 60, 930, INK, 6))
    b.append(rect(fx - 60, fy - 20, 120, 50, '#1a1410', INK, 3))
    b.append(ell(fx - 10, fy - 30, 60, 16, '#151515', INK, 2))
    for k in range(3):
        b.append(path(f'M{fx - 30 + k*10},{fy - 40} q20,-40 60,-30', 'none', '#202020', 7))
    wsx, wsy = X(P['witness_statement'][0]), Y(P['witness_statement'][1])
    b.append(paper(wsx, wsy, 0.85, 6, '#efe6d0', 4) + text(wsx + 18, wsy + 18, '+', 22, INK))
    # clock
    clx, cly = X(P['clock'][0]), Y(P['clock'][1])
    b.append(rect(clx - 50, cly - 80, 100, 180, '#c8a050', INK, 3) + circ(clx, cly - 20, 38, '#f6f0e0', INK, 3))
    b.append(line(clx, cly - 20, clx, cly - 50, INK, 4) + line(clx, cly - 20, clx - 16, cly - 30, INK, 4))
    # moonlight from the window
    gx2 = X(P['garden_night'][0])
    b.append(poly([(gx2 - 150, 150), (gx2 + 150, 150), (gx2 - 300, 1000), (gx2 - 800, 1000)], '#a8c0ff', None, op=0.08))
    return finish(''.join(b), '#0e1426', '#1a2440', glow='#ffc060', night=0.42)

def scene_paris_map(P):
    b = [rect(0, 0, W, H, 'url(#sky)', None)]
    hz = 300
    # distant hills
    b.append(path(f'M0,{hz} Q{X(0.2)},{hz-60} {X(0.4)},{hz-20} Q{X(0.55)},{hz-90} {X(0.62)},{hz-30} Q{X(0.8)},{hz-10} {X(0.88)},{hz-120} Q{X(0.95)},{hz-150} {W},{hz-60} L{W},{hz+20} L0,{hz+20} Z', '#9ab08a', INK, 2))
    # windmills on Montmartre
    mx, my = X(P['montmartre'][0]), Y(P['montmartre'][1])
    for k in range(3):
        x = mx - 80 + k*80
        b.append(rect(x - 10, my - 20 + k*10, 20, 50, '#e8dcc0', INK, 2))
        for a in range(4):
            ang = a * math.pi / 2 + 0.3
            b.append(line(x, my - 20 + k*10, x + 40*math.cos(ang), my - 20 + k*10 + 40*math.sin(ang), '#5a4030', 4))
    # the land: left bank and right bank
    b.append(rect(0, hz + 10, W, H - hz, '#b8aa8a', None))
    # the Seine: from the horizon toward the viewer, splitting round the island
    rx = X(0.535)
    river = (f'M{rx - 20},{hz + 15} L{rx + 20},{hz + 15} L{X(0.60)},{Y(0.50)} L{X(0.70)},{Y(0.80)} L{X(0.78)},{H} '
             f'L{X(0.66)},{H} L{X(0.56)},{Y(0.62)} L{X(0.50)},{Y(0.58)} L{X(0.42)},{Y(0.70)} L{X(0.33)},{H} L{X(0.24)},{H} L{X(0.47)},{Y(0.50)} Z')
    b.append(path(river, '#7a9ab8', INK, 3))
    # houses, smaller toward the horizon
    rnd = random.Random(11)
    for row in range(14):
        base = hz + 30 + row * 46
        scale = 0.35 + row * 0.09
        x = -40
        while x < W:
            w = rnd.uniform(40, 80) * scale
            hh = rnd.uniform(26, 44) * scale
            fx = x / W
            on_river = (fx > 0.44 and fx < 0.66 and row > 3) or (abs(fx - 0.535) < 0.02 + row * 0.006)
            if not on_river:
                b.append(house(x, base, w, hh, rnd.choice(['#ddd6c6', '#cfc6b2', '#e6dfcf']), rnd.choice(['#5a6470', '#6a707a', '#7a5a48']), windows=scale > 0.6, seed=row*100 + int(x)))
            x += w + rnd.uniform(2, 10) * scale
    # landmarks
    px, py = X(P['pantheon'][0]), Y(P['pantheon'][1])
    b.append(rect(px - 50, py, 100, 50, '#e8e0cc', INK, 2) + path(f'M{px-40},{py} Q{px},{py-80} {px+40},{py} Z', '#d8d0c0', INK, 2) + rect(px - 6, py - 90, 12, 20, '#d8d0c0', INK, 2))
    cx_, cy_ = X(P['cordeliers_church'][0]), Y(P['cordeliers_church'][1])
    b.append(rect(cx_ - 80, cy_ - 30, 160, 70, '#cfc6b2', INK, 3) + poly([(cx_ - 85, cy_ - 30), (cx_ + 85, cy_ - 30), (cx_, cy_ - 90)], '#6a707a', INK, 3))
    b.append(rect(cx_ - 60, cy_ - 20, 120, 16, '#202020', None, op=0.7))
    ax, ay = X(P['go_abbaye'][0]), Y(P['go_abbaye'][1])
    b.append(rect(ax - 70, ay - 40, 140, 80, '#cfc6b2', INK, 3) + rect(ax + 40, ay - 140, 50, 110, '#cfc6b2', INK, 3) + poly([(ax + 36, ay - 140), (ax + 94, ay - 140), (ax + 65, ay - 200)], '#5a6470', INK, 3))
    sx, sy = X(P['sections'][0]), Y(P['sections'][1])
    b.append(rect(sx - 50, sy - 30, 100, 60, '#d8d0c0', INK, 2) + line(sx + 30, sy - 30, sx + 30, sy - 90, INK, 3) + tricolour(sx + 30, sy - 90, 60, 28))
    # the island: Palais de Justice and Conciergerie towers
    ix, iy = X(P['conciergerie'][0]), Y(P['conciergerie'][1])
    b.append(rect(ix - 160, iy - 40, 320, 100, '#d8d0c0', INK, 3))
    for k in range(3):
        tx = ix - 120 + k * 60
        b.append(rect(tx - 22, iy - 120, 44, 90, '#d8d0c0', INK, 3) + poly([(tx - 26, iy - 120), (tx + 26, iy - 120), (tx, iy - 180)], '#4a5460', INK, 3))
    b.append(rect(ix + 90, iy - 170, 30, 140, '#d8d0c0', INK, 3) + poly([(ix + 86, iy - 170), (ix + 124, iy - 170), (ix + 105, iy - 260)], '#4a5460', INK, 3))
    # Pont-Neuf at the tip of the island
    bx, by = X(P['pont_neuf'][0]), Y(P['pont_neuf'][1])
    b.append(rect(bx - 200, by - 10, 400, 26, '#d8d0c0', INK, 3))
    for k in range(6):
        b.append(path(f'M{bx - 190 + k*66},{by + 16} q28,-30 56,0', '#7a9ab8', INK, 2))
    b.append(rect(bx - 16, by - 40, 32, 30, '#c8c0b0', INK, 2))
    # washing boats
    lx, ly = X(P['laundry_boats'][0]), Y(P['laundry_boats'][1])
    for k in range(3):
        b.append(rect(lx - 100 + k*30, ly - 20 + k*40, 160, 30, '#8a6a3a', INK, 2) + path(f'M{lx - 90 + k*30},{ly - 20 + k*40} q70,-30 140,0', '#efe6d0', INK, 2))
    # right bank: Louvre, Tuileries, Committee, Palais-Royal
    vx, vy = X(P['go_convention'][0]), Y(P['go_convention'][1])
    b.append(rect(X(0.58), vy - 10, X(0.12), 50, '#e0d8c4', INK, 3))
    b.append(rect(vx - 150, vy - 50, 300, 90, '#e0d8c4', INK, 3) + poly([(vx - 40, vy - 50), (vx + 40, vy - 50), (vx, vy - 110)], '#4a5460', INK, 3))
    b.append(tricolour(vx - 20, vy - 150, 70, 30) + line(vx - 20, vy - 150, vx - 20, vy - 110, INK, 3))
    for k in range(6):
        b.append(tree(vx - 260 + k * 40, vy + 70, 50, '#5a7a4a'))
    kx, ky = X(P['go_committee'][0]), Y(P['go_committee'][1])
    b.append(rect(kx - 60, ky - 40, 120, 70, '#e6dfcf', INK, 3) + poly([(kx - 64, ky - 40), (kx + 64, ky - 40), (kx + 50, ky - 70), (kx - 50, ky - 70)], '#5a6470', INK, 3))
    gx, gy = X(P['go_palais'][0]), Y(P['go_palais'][1])
    b.append(rect(gx - 170, gy - 60, 340, 130, '#e0d8c4', INK, 3) + rect(gx - 130, gy - 30, 260, 70, '#7a9a5a', INK, 2))
    for k in range(7):
        b.append(circ(gx - 110 + k * 37, gy + 4, 12, '#4a6a3a', INK, 1.5))
    # the road west to Normandy, on the horizon
    nx, ny = X(P['go_vernon'][0]), Y(P['go_vernon'][1])
    b.append(path(f'M{nx - 140},{ny + 30} Q{nx},{ny + 10} {nx + 120},{ny - 10}', 'none', '#e8dcc0', 6))
    # Notre-Dame: the tower parapet in the foreground
    b.append(rect(0, Y(0.85), W, H - Y(0.85), '#cfc6b2', INK, 4))
    for x in range(0, W, 70):
        b.append(rect(x + 8, Y(0.82), 30, Y(0.03) + 10, '#cfc6b2', INK, 2))
    kx2, ky2 = X(P['kings_judah'][0]), Y(P['kings_judah'][1])
    for k in range(9):
        b.append(person(kx2 - 280 + k * 70, Y(0.99), 110, skin='#d8d0c0', coat='#c8c0b0', legs='#c8c0b0', hair='#c8c0b0', waistcoat=None, facing=1))
        b.append(poly([(kx2 - 300 + k*70, Y(0.895)), (kx2 - 260 + k*70, Y(0.895)), (kx2 - 270 + k*70, Y(0.875)), (kx2 - 290 + k*70, Y(0.875))], '#d8b040', INK, 1.5))
    lbx, lby = X(P['bells'][0]), Y(P['bells'][1])
    b.append(line(lbx - 80, lby - 110, lbx + 80, lby - 110, '#5a4030', 14))
    b.append(path(f'M{lbx - 50},{lby + 10} Q{lbx - 50},{lby - 100} {lbx},{lby - 100} Q{lbx + 50},{lby - 100} {lbx + 50},{lby + 10} Z', '#8a7a4a', INK, 3))
    return finish(''.join(b), '#a8c8e8', '#e8eef2')

def scene_marat_rooms(P):
    b = []
    # plain plaster rooms, seen through open doorways
    b.append(rect(0, 0, W, 860, '#d8cdb4', None))
    b.append(rect(0, 860, W, 140, '#8a6a4a', INK, 3))
    for x in range(0, W, 90):
        b.append(line(x, 860, x, 1000, '#00000022', 2))
    # stair landing on the left
    b.append(rect(0, 0, X(0.11), 860, '#9a8a6a', None))
    for k in range(8):
        b.append(rect(X(0.0), 860 - k * 40, X(0.06) - k * 12, 40, '#7a6a4a', INK, 2))
    b.append(rect(X(0.105), 120, 18, 740, '#6b4a2b', INK, 3))
    # wall between anteroom and bathroom, and between bathroom and study
    for wx in (X(0.41), X(0.60)):
        b.append(rect(wx - 14, 0, 28, 860, '#b8ab90', INK, 3))
    # bathroom: patterned wallpaper
    b.append(rect(X(0.41) + 14, 0, X(0.19) - 28, 860, '#cbbf9e', None))
    for y in range(40, 860, 80):
        for x in range(int(X(0.42)), int(X(0.59)), 80):
            b.append(circ(x + 20, y, 7, '#a89870', None))
    # anteroom: Laurent's folding table and newspaper bales
    nx, ny = X(P['newspaper'][0]), Y(P['newspaper'][1])
    for k in range(4):
        b.append(rect(nx - 90 + (k % 2) * 90, ny - 40 - (k // 2) * 50, 86, 48, '#e8e0cc', INK, 2) + line(nx - 90 + (k % 2) * 90 + 43, ny - 40 - (k // 2) * 50, nx - 90 + (k % 2) * 90 + 43, ny + 8 - (k // 2) * 50, '#8a6a3a', 3))
    # broken chair
    chx, chy = X(P['chair'][0]), Y(P['chair'][1])
    b.append(poly([(chx - 60, chy + 20), (chx + 40, chy + 30), (chx + 50, chy + 10), (chx - 50, chy)], '#a07a48', INK, 3))
    b.append(line(chx - 50, chy, chx - 110, chy - 90, '#7a5230', 10) + line(chx + 40, chy + 30, chx + 100, chy + 60, '#7a5230', 10) + line(chx + 50, chy + 10, chx + 70, chy - 40, '#7a5230', 10))
    # people on the left
    b.append(auto_person(*P['portiere'], skin='#e0b48c', female=True, dress='#6a5a4a', apron='#e8e0cc', hat='mobcap', arm='out', facing=1, k=0.5))
    b.append(auto_person(*P['water_carrier'], skin='#c98f63', coat='#7a7a72', legs='#6a6a62', hair='#3d2a1a', hold='yoke', hat='round', facing=1, k=0.5))
    b.append(auto_person(*P['laurent_bas'], skin='#e0b48c', coat='#f0ece0', legs='#5a4a3a', waistcoat='#8a6a4a', hair='#5a4030', arm='both', hold='paper', facing=1, k=0.5))
    lx = X(P['laurent_bas'][0])
    b.append(table(lx - 150, lx + 110, 640, 900, '#8a6a3a'))
    for k in range(5):
        b.append(rect(lx - 130 + k*48, 616, 44, 24, '#efe6d0', INK, 1.5))
    b.append(auto_person(*P['simonne'], skin='#e0b48c', female=True, dress='#1e1a1a', hat='blackcap', hair='#1a1410', hold='paper', arm='out', facing=1, k=0.5))
    # the bath, the plank, the crate
    bx, by = X(P['bath'][0]), Y(P['bath'][1])
    b.append(bath(bx, by + 40, 1.3))
    llx, lly = X(P['last_list'][0]), Y(P['last_list'][1])
    b.append(paper(llx, lly, 0.9, -4, '#efe6d0', 5))
    crx, cry = X(P['corday_note'][0]), Y(P['corday_note'][1])
    b.append(crate(crx, cry + 110, 1.3) + paper(crx, cry, 0.7, 6) + circ(crx - 40, cry + 10, 12, '#202020', INK, 2) + line(crx - 40, cry + 2, crx - 30, cry - 40, '#f0f0e8', 3))
    b.append(rect(X(0.44), 140, 220, 160, '#e8dcb8', INK, 3) + path(f'M{X(0.44)+50},{170} L{X(0.44)+160},{180} L{X(0.44)+190},{260} L{X(0.44)+60},{280} Z', '#c8d8a8', INK, 2))
    # study on the right: shelves, the September letter, the window, the commissioner
    hx_, hy_ = X(P['heads_issue'][0]), Y(P['heads_issue'][1])
    b.append(rect(hx_ - 110, hy_ - 120, 220, 300, '#6b4a2b', INK, 3))
    for k in range(4):
        b.append(line(hx_ - 110, hy_ - 120 + k*75, hx_ + 110, hy_ - 120 + k*75, '#4a2e1a', 6))
    for k in range(3):
        for j in range(6):
            b.append(rect(hx_ - 100 + j*34, hy_ - 110 + k*75, 30, 62, '#efe6d0', INK, 1.5))
    sx_, sy_ = X(P['september_circular'][0]), Y(P['september_circular'][1])
    b.append(paper(sx_, sy_, 1.4, 0, '#efe6d0', 6))
    scx, scy = X(P['science'][0]), Y(P['science'][1])
    b.append(rect(scx - 100, scy + 40, 200, 14, '#6b4a2b', INK, 3))
    b.append(poly([(scx - 70, scy + 40), (scx - 40, scy - 20), (scx - 10, scy + 40)], '#c8e0f0', INK, 2) + circ(scx + 40, scy + 10, 28, '#c8a050', INK, 3))
    wx, wy = X(P['window_crowd'][0]), Y(P['window_crowd'][1])
    b.append(window(wx - 110, wy - 220, 220, 420, '#cfe0ef'))
    b.append(crowd(wx - 100, wx + 100, wy + 160, 120, 6, seed=4))
    cmx = X(P['commissioner'][0])
    b.append(auto_person(*P['commissioner'], skin='#d9a679', coat='#3a3a3a', legs='#e8e0cc', hair='#5a4030', sash=True, hold='pen', arm='out', facing=1, seated=False, k=0.5))
    b.append(table(cmx - 120, cmx + 260, 700, 920, '#7a5230'))
    px_, py_ = X(P['police_report'][0]), Y(P['police_report'][1])
    b.append(paper(px_, py_, 1.0, -5, '#efe6d0', 5))
    tx_, ty_ = X(P['twenty_five_sous'][0]), Y(P['twenty_five_sous'][1])
    b.append(rect(tx_ - 30, ty_ - 16, 60, 32, '#e8d8b0', INK, 2) + text(tx_, ty_ + 6, '25', 14, INK, ls=0))
    return finish(''.join(b), '#cfe0ef', '#e8f0f6')

def scene_palais_royal(P):
    b = [rect(0, 0, W, H, 'url(#sky)', None)]
    # the arcades along the back
    b.append(rect(0, 120, W, 500, '#e6dcc6', INK, 3))
    for x in range(0, W, 110):
        b.append(path(f'M{x + 10},{620} L{x + 10},{470} Q{x + 55},{410} {x + 100},{470} L{x + 100},{620} Z', '#5a4a3a', INK, 2))
    for x in range(0, W, 110):
        b.append(window(x + 25, 200, 60, 100, '#a8b8c8'))
    b.append(rect(0, 100, W, 24, '#d8ccb0', INK, 3))
    # garden floor and chestnut trees
    b.append(rect(0, 620, W, 380, '#d8c8a0', INK, 3))
    for x in range(60, W, 240):
        b.append(tree(x, 640, 260, '#4a6a3a'))
    # Café de Foy
    cfx, cfy = X(P['cafe_foy'][0]), Y(P['cafe_foy'][1])
    b.append(rect(cfx - 130, cfy - 30, 260, 36, '#2f4a3a', INK, 2) + text(cfx, cfy - 4, 'CAFÉ DE FOY', 20, '#f2e8c8'))
    for k in range(3):
        b.append(ell(cfx - 100 + k*100, 760, 40, 10, '#7a5230', INK, 2) + line(cfx - 100 + k*100, 760, cfx - 100 + k*100, 820, INK, 4))
    # print shop window
    prx, pry = X(P['prints'][0]), Y(P['prints'][1])
    b.append(rect(prx - 90, pry - 70, 180, 160, '#efe6d0', INK, 3))
    for k in range(3):
        b.append(rect(prx - 80 + k*58, pry - 55, 50, 70, '#f6f0e0', INK, 1.5) + circ(prx - 55 + k*58, pry - 30, 12, '#e0b48c', INK, 1.5) + rect(prx - 68 + k*58, pry - 48, 26, 8, '#f0f0f0', None))
    # cutler's shop
    cux = X(P['cutler'][0])
    b.append(rect(cux - 130, 300, 260, 34, '#5a3a22', INK, 2) + text(cux, 324, 'COUTELIER', 18, '#f2e8c8'))
    b.append(rect(cux + 40, 400, 110, 120, '#c8d0d8', INK, 3))
    for k in range(5):
        b.append(line(cux + 55 + k*20, 420, cux + 55 + k*20, 500, '#8a8a90', 4))
    # money changer's board
    asx, asy = X(P['assignats'][0]), Y(P['assignats'][1])
    b.append(rect(asx - 70, asy - 60, 140, 120, '#2a2a2a', INK, 3))
    for k in range(4):
        b.append(line(asx - 50, asy - 35 + k*25, asx + 50, asy - 35 + k*25, '#e8e0cc', 3))
    # slogan along the wall
    slx, sly = X(P['slogan'][0]), Y(P['slogan'][1])
    b.append(text(slx, sly, 'LIBERTÉ, ÉGALITÉ, FRATERNITÉ, OU LA MORT', 30, '#7a1a1a', ls=4))
    # the palace above
    ex, ey = X(P['egalite'][0]), Y(P['egalite'][1])
    b.append(poly([(ex - 260, 100), (ex + 260, 100), (ex, 20)], '#d8ccb0', INK, 3))
    # noon cannon
    cnx, cny = X(P['cannon'][0]), Y(P['cannon'][1])
    b.append(rect(cnx - 40, cny, 80, 90, '#d8d0c0', INK, 3) + rect(cnx - 50, cny - 26, 100, 26, '#8a6a3a', INK, 2) + line(cnx, cny - 50, cnx, cny - 26, INK, 3) + circ(cnx, cny - 60, 16, '#c8e0f0', INK, 2))
    # jeweller's window
    agx = X(P['agathe'][0])
    b.append(rect(agx + 60, 420, 120, 110, '#c8d0d8', INK, 3))
    for k in range(4):
        b.append(circ(agx + 85 + k*24, 470, 8, '#d8b040', INK, 1.5))
    # hackney cab
    cbx, cby = X(P['cab_driver'][0]), Y(P['cab_driver'][1])
    b.append(rect(cbx + 60, 600, 220, 150, '#1a1a1a', INK, 3) + rect(cbx + 90, 620, 80, 70, '#a8b8c8', INK, 2) + text(cbx + 220, 690, '147', 22, '#f2e8c8', ls=1))
    b.append(circ(cbx + 200, 780, 60, 'none', INK, 8) + circ(cbx + 200, 780, 8, INK, None))
    b.append(ell(cbx + 380, 680, 90, 40, '#7a5a3a', INK, 3) + rect(cbx + 330, 700, 14, 110, '#7a5a3a', INK, 2) + rect(cbx + 430, 700, 14, 110, '#7a5a3a', INK, 2) + ell(cbx + 470, 630, 26, 40, '#7a5a3a', INK, 3, rot=30))
    # hotel on the right
    hx = X(0.885)
    b.append(rect(hx - 200, 120, 420, 500, '#d8d0c0', INK, 3))
    b.append(rect(hx - 70, 380, 140, 240, '#4a3a2a', INK, 3))
    b.append(rect(hx - 180, 300, 360, 40, '#6b4a2b', INK, 2) + text(hx, 327, 'HÔTEL DE LA PROVIDENCE', 18, '#f2e8c8', ls=1))
    # people
    b.append(auto_person(*P['pamphleteer'], skin='#e0b48c', coat='#6a5a48', legs='#c8c0b0', stripes=True, hat='redcap', arm='raise', hold='paper', facing=1, k=0.5))
    b.append(auto_person(*P['nanette'], skin='#c98f63', female=True, dress='#a08060', apron='#e8e0cc', hat='mobcap', arm='raise', facing=1, k=0.38))
    b.append(auto_person(*P['cutler'], skin='#e0b48c', coat='#f0ece0', legs='#5a4a3a', waistcoat='#7a5230', hair='#5a4030', arm='both', facing=1, k=0.5))
    b.append(auto_person(*P['agathe'], skin='#e0b48c', female=True, dress='#3a3a4a', hat='mobcap', hold='spoons', arm='out', facing=1, k=0.5))
    b.append(auto_person(*P['cab_driver'], skin='#d9a679', coat='#5a4a3a', legs='#3a3a3a', hat='round', hold='whip', arm='out', facing=1, k=0.5))
    b.append(auto_person(*P['hostess'], skin='#e0b48c', female=True, dress='#5a4a4a', apron='#e8e0cc', hat='mobcap', hold='keys', arm='fold', facing=-1, k=0.5))
    b.append(auto_person(*P['louise'], skin='#f0c8a0', female=True, dress='#8a9aa8', apron='#f0ece0', hat='mobcap', hold='bundle', arm='both', facing=-1, k=0.48))
    b.append(crowd(X(0.40), X(0.52), 860, 260, 4, seed=9))
    return finish(''.join(b), '#8ab8e0', '#dceaf4')

def scene_convention(P):
    b = [rect(0, 0, W, H, '#cfc4a8', None)]
    # galleries under the roof
    b.append(rect(0, 0, W, 150, '#8a7a5a', INK, 3))
    b.append(crowd(0, W, 150, 120, 40, seed=21))
    b.append(rect(0, 150, W, 26, '#6b4a2b', INK, 3))
    for x in range(0, W, 200):
        b.append(tricolour(x + 20, 176, 160, 40))
    # the Mountain: steep benches on the left
    for k in range(9):
        y = 260 + k * 60
        b.append(poly([(0, y), (X(0.20) - k*10, y + 60 - 30), (X(0.20) - k*10, y + 60), (0, y + 60)], '#7a5a3a', INK, 2))
    b.append(crowd(10, X(0.18), 760, 200, 7, seed=22))
    b.append(crowd(10, X(0.17), 560, 160, 6, seed=23))
    # Le Peletier painting and Brutus
    lpx, lpy = X(P['lepeletier'][0]), Y(P['lepeletier'][1])
    b.append(rect(lpx - 120, lpy - 90, 240, 180, '#c8a050', INK, 4) + rect(lpx - 104, lpy - 74, 208, 148, '#4a4040', None))
    b.append(rect(lpx - 80, lpy + 10, 170, 40, '#efe8d8', None) + circ(lpx - 70, lpy + 6, 18, '#e8d0b8', None) + line(lpx + 10, lpy - 70, lpx + 10, lpy - 10, '#c8c8d0', 4))
    # president's desk and bell, rostrum
    bx, by = X(P['bell'][0]), Y(P['bell'][1])
    b.append(rect(bx - 170, by + 20, 340, 220, '#6b4a2b', INK, 4) + rect(bx - 190, by, 380, 26, '#7a5a3a', INK, 3))
    b.append(path(f'M{bx - 14},{by} Q{bx - 14},{by - 30} {bx},{by - 30} Q{bx + 14},{by - 30} {bx + 14},{by} Z', '#c8a050', INK, 2))
    rx = X(P['maubert_rostrum'][0])
    b.append(rect(rx - 90, 640, 180, 260, '#5a3a22', INK, 4) + tricolour(rx - 90, 660, 180, 40))
    b.append(auto_person(*P['maubert_rostrum'], skin='#d9a679', coat='#2a3a5a', legs='#e8e0cc', hair='#8a8580', sash=True, arm='raise', facing=1, k=0.42))
    # usher with decrees
    dpx, dpy = X(P['decree_perret'][0]), Y(P['decree_perret'][1])
    b.append(person(dpx - 40, 930, 360, skin='#c98f63', coat='#2a3a6a', legs='#f0ece0', hold='papers', arm='out', facing=1))
    b.append(paper(dpx + 10, dpy + 10, 0.9, 6, '#f3ead2', 5))
    # deputies on the floor
    b.append(auto_person(*P['duperret'], skin='#b07850', coat='#3a3a3a', legs='#e8e0cc', hair='#2b1d14', hold='paper', arm='out', facing=1, k=0.48))
    b.append(auto_person(*P['fauchet'], skin='#e0b48c', coat='#1a1414', legs='#1a1414', waistcoat='#1a1414', hair='#8a8580', arm='both', facing=-1, k=0.48))
    fx, fy = X(P['fauchet'][0]), Y(P['fauchet'][1])
    b.append(line(fx, fy - 20, fx, fy + 20, '#d8b040', 5) + line(fx - 12, fy - 6, fx + 12, fy - 6, '#d8b040', 5))
    # tablets and constitution
    tx, ty = X(P['constitution'][0]), Y(P['constitution'][1])
    for k in (-1, 1):
        b.append(path(f'M{tx + k*70 - 60},{ty + 120} L{tx + k*70 - 60},{ty - 60} Q{tx + k*70},{ty - 130} {tx + k*70 + 60},{ty - 60} L{tx + k*70 + 60},{ty + 120} Z', '#e8e0cc', INK, 3))
        for j in range(8):
            b.append(line(tx + k*70 - 44, ty - 40 + j*18, tx + k*70 + 44, ty - 40 + j*18, '#6a5a40', 2))
    b.append(text(tx, ty + 150, "DÉCLARATION DES DROITS DE L'HOMME", 16, INK, ls=1))
    # Robespierre seated
    b.append(auto_person(*P['robespierre'], skin='#e8c8a8', coat='#5a6a4a', legs='#f0ece0', hair='#e8e4dc', wig=True, hold='pen', arm='out', facing=-1, seated=True, k=0.42))
    # gallery figures: the laundress and Chauveau-Lagarde
    b.append(chest_person(*P['marie_moulin'], 220, skin='#d9a679', female=True, dress='#7a6a5a', apron='#e8e0cc', hat='mobcap', arm='out', facing=1))
    b.append(chest_person(*P['chauveau'], 230, skin='#e0b48c', coat='#1a1414', legs='#1a1414', hair='#3d2a1a', arm='fold', facing=-1))
    # floor
    b.append(rect(0, 900, W, 100, '#8a6a4a', INK, 3))
    return finish(''.join(b), '#cfc4a8', '#e8e0cc')

def scene_vernon(P):
    b = [rect(0, 0, W, H, 'url(#sky)', None)]
    b.append(path(f'M0,{420} Q{X(0.3)},{330} {X(0.6)},{400} Q{X(0.85)},{330} {W},{380} L{W},{520} L0,{520} Z', '#8aa070', INK, 2))
    b.append(rect(0, 500, W, 500, '#c8b870', INK, 3))
    for x in range(0, W, 30):
        b.append(line(x, 520 + (x % 90), x + 6, 500 + (x % 90), '#a89850', 2))
    # the road
    b.append(path(f'M0,{760} Q{X(0.2)},{700} {X(0.45)},{640} L{X(0.47)},{660} Q{X(0.22)},{730} 0,{820} Z', '#d8ccaa', INK, 2))
    # post house
    phx, phy = X(P['post_house'][0]), Y(P['post_house'][1])
    b.append(rect(phx - 200, phy - 60, 400, 300, '#d8d0c0', INK, 3) + poly([(phx - 210, phy - 60), (phx + 210, phy - 60), (phx + 170, phy - 160), (phx - 170, phy - 160)], '#5a6470', INK, 3))
    b.append(rect(phx - 180, phy - 30, 360, 36, '#6b4a2b', INK, 2) + text(phx, phy - 5, 'POSTE AUX CHEVAUX', 18, '#f2e8c8', ls=1))
    b.append(rect(phx - 40, phy + 80, 80, 160, '#4a3a2a', INK, 3))
    # the stagecoach
    cx_ = X(P['coachman'][0])
    b.append(rect(cx_ - 300, 540, 260, 160, '#d8b040', INK, 4) + rect(cx_ - 300, 520, 260, 30, '#1a1a1a', INK, 3) + rect(cx_ - 280, 480, 200, 40, '#8a6a3a', INK, 2))
    b.append(rect(cx_ - 270, 570, 80, 60, '#a8b8c8', INK, 2) + rect(cx_ - 170, 570, 80, 60, '#a8b8c8', INK, 2))
    for wx in (cx_ - 260, cx_ - 90):
        b.append(circ(wx, 730, 54, 'none', INK, 8) + circ(wx, 730, 8, INK, None))
    # milestone
    msx, msy = X(P['milestone'][0]), Y(P['milestone'][1])
    b.append(path(f'M{msx - 40},{msy + 60} L{msx - 40},{msy - 40} Q{msx},{msy - 80} {msx + 40},{msy - 40} L{msx + 40},{msy + 60} Z', '#e8e0cc', INK, 3) + text(msx, msy, 'PARIS', 14, INK, ls=1) + text(msx, msy + 22, '19 L.', 14, INK, ls=1))
    # little cannon
    # prisoners on the grass and their guard
    jx, jy = X(P['jb_hue'][0]), Y(P['jb_hue'][1])
    for k, dx in enumerate((-120, 110)):
        b.append(person(jx + dx, 840, 260, skin=SKINS[k + 2], coat='#2a3a5a', legs='#e8e0cc', hair=HAIR[k + 1], seated=True, facing=1 if dx < 0 else -1))
    b.append(person(jx, 900, 360, skin='#f0c8a0', coat='#2a3a5a', legs='#e8e0cc', hair='#c8a060', seated=True, facing=1))
    # camp table
    tbx = X(0.565)
    b.append(table(tbx - 130, tbx + 130, Y(0.70), 930, '#7a5230'))
    prx, pry = X(P['proclamation'][0]), Y(P['proclamation'][1])
    b.append(paper(prx, pry, 1.0, -8, '#f3ead2', 4))
    clx, cly = X(P['caen_letters'][0]), Y(P['caen_letters'][1])
    b.append(rect(clx - 40, cly - 30, 80, 50, '#6b4a2b', INK, 2) + paper(clx + 10, cly - 30, 0.6, 12))
    mrx, mry = X(P['muster_roll'][0]), Y(P['muster_roll'][1])
    b.append(rect(mrx - 30, mry - 50, 60, 100, '#efe6d0', INK, 2))
    # people
    b.append(auto_person(*P['coachman'], skin='#d9a679', coat='#6a5a48', legs='#5a4a3a', hat='round', hold='whip', arm='out', facing=1, k=0.5))
    b.append(auto_person(*P['hippolyte'], skin='#e0b48c', coat='#3f6a4a', legs='#e8e0cc', hair='#5a4030', hold='hat', arm='both', facing=-1, k=0.5))
    b.append(auto_person(*P['gunner'], skin='#d9a679', coat='#8a6a3a', legs='#5a4a3a', waistcoat='#6b4a2b', hat='redcap', arm='out', facing=-1, k=0.5))
    gnx = X(P['gunner'][0])
    b.append(rect(gnx - 70, 840, 170, 34, '#8a6a3a', INK, 3) + rect(gnx - 50, 806, 170, 38, '#a87a3a', INK, 3) + circ(gnx - 30, 880, 36, 'none', INK, 7))
    b.append(auto_person(*P['officer'], skin='#e0b48c', coat='#2a3a6a', legs='#f0ece0', hat='bicorne', arm='fold', facing=-1, k=0.5))
    ofx, ofy = X(P['officer'][0]), Y(P['officer'][1])
    b.append(rect(ofx - 70, ofy - 100, 40, 12, '#d8b040', INK, 1.5) + rect(ofx + 30, ofy - 100, 40, 12, '#d8b040', INK, 1.5))
    b.append(auto_person(*P['bellegarde'], skin='#6a4028', coat='#2a3a6a', legs='#f0ece0', hair='#1a1410', hat='bicorne', hold='musket', facing=-1, k=0.5))
    b.append(auto_person(*P['harvest'], skin='#c98f63', female=True, dress='#8a6a4a', apron='#e8e0cc', hat='mobcap', hold='sickle', arm='out', facing=-1, k=0.5))
    for k in range(4):
        hx = X(0.84) + k * 50
        b.append(poly([(hx - 18, 860), (hx + 18, 860), (hx + 8, 760), (hx - 8, 760)], '#d8b860', INK, 2))
    # the Seine with a barge, the chateau on the hill
    sx, sy = X(P['seine'][0]), Y(P['seine'][1])
    b.append(path(f'M{sx - 160},{H} Q{sx - 60},{sy} {sx + 60},{520} L{W},{520} L{W},{H} Z', '#7a9ab8', INK, 3))
    b.append(rect(sx + 20, sy - 30, 200, 40, '#6b4a2b', INK, 3))
    for k in range(4):
        b.append(ell(sx + 50 + k*45, sy - 40, 18, 14, '#8a6a3a', INK, 2))
    cx2, cy2 = X(P['brecourt'][0]), Y(P['brecourt'][1])
    b.append(rect(cx2 - 60, cy2 - 20, 120, 60, '#b8b4ac', INK, 2) + poly([(cx2 - 66, cy2 - 20), (cx2 + 66, cy2 - 20), (cx2, cy2 - 60)], '#5a6470', INK, 2))
    for k in range(4):
        b.append(tree(cx2 - 130 + k * 85, cy2 + 70, 90, '#5a7a4a'))
    return finish(''.join(b), '#e8c890', '#f6ecd8')

def scene_abbaye(P):
    b = [stone_wall(0, W, 0, 1000, '#d8d2c4')]
    # vaulted ceiling
    for x in range(0, W, 400):
        b.append(path(f'M{x},{140} Q{x + 200},{-40} {x + 400},{140}', 'none', '#a8a090', 10))
    b.append(rect(0, 770, W, 230, '#a8a090', INK, 3))
    # jailer's lodge and register
    jx = X(P['abbaye_jailer'][0])
    b.append(auto_person(*P['abbaye_jailer'], skin='#d9a679', coat='#5a4a3a', legs='#5a4a3a', hair='#3d2a1a', hold='keys', arm='out', facing=1, k=0.55))
    b.append(table(jx - 20, jx + 280, 690, 930, '#6b4a2b'))
    rgx, rgy = X(P['register'][0]), Y(P['register'][1])
    b.append(rect(rgx - 90, rgy - 30, 180, 50, '#efe6d0', INK, 3) + line(rgx, rgy - 30, rgx, rgy + 20, INK, 2))
    b.append(auto_person(*P['mouton'], skin='#e0b48c', coat='#6a6a5a', legs='#8a8070', hair='#5a4030', arm='fold', facing=1, k=0.55))
    # the cell: thick door, then the room
    dx = X(0.28)
    b.append(rect(dx - 70, 200, 140, 570, '#5a3a22', INK, 4))
    for k in range(5):
        for j in range(3):
            b.append(circ(dx - 40 + j*40, 260 + k*130, 7, '#2a2a2a', None))
    b.append(rect(X(0.30), 120, X(0.48), 650, '#e8e2d4', INK, 4))
    b.append(stone_wall(X(0.30) + 4, X(0.78) - 4, 124, 766, '#e8e2d4', seed=9))
    wx, wy = X(P['window_abbaye'][0]), Y(P['window_abbaye'][1])
    b.append(rect(wx - 70, wy - 60, 140, 120, '#a8c8e8', INK, 4))
    for k in range(4):
        b.append(line(wx - 50 + k*33, wy - 60, wx - 50 + k*33, wy + 60, '#2a2a2a', 6))
    b.append(poly([(wx - 70, wy + 60), (wx + 70, wy + 60), (wx - 120, 770), (wx - 420, 770)], '#fff6d0', None, op=0.18))
    # gendarme on his stool
    b.append(auto_person(*P['gendarme_cell'], skin='#e0b48c', coat='#2a3a6a', legs='#f0ece0', hair='#5a4030', seated=True, hold='hat', facing=1, k=0.55))
    # Corday at her table
    b.append(auto_person(*P['corday'], skin='#f0d0b0', female=True, dress='#c8c0b8', stripes=True, hat='mobcap', hair='#7a4a2a', hold='pen', arm='out', facing=1, seated=True, k=0.55))
    tbx = X(0.56)
    b.append(table(tbx - 130, tbx + 110, Y(0.64), 790, '#7a5a3a'))
    ipx, ipy = X(P['ink_paper'][0]), Y(P['ink_paper'][1])
    b.append(circ(ipx, ipy, 12, '#202020', INK, 2) + line(ipx, ipy - 8, ipx + 10, ipy - 46, '#f0f0e8', 3))
    for key, rot in (('letter_barbaroux', -6), ('letter_father', 8), ('portrait_request', -2)):
        lx, ly = X(P[key][0]), Y(P[key][1])
        b.append(paper(lx, ly, 0.75, rot, '#f6efe0', 4))
    # bed of straw
    b.append(rect(X(0.66), 690, X(0.10), 80, '#d8c070', INK, 3) + rect(X(0.66), 670, X(0.10), 30, '#7a7a72', INK, 2))
    # courtyard through the arch
    cx_, cy_ = X(P['courtyard'][0]), Y(P['courtyard'][1])
    b.append(path(f'M{cx_ - 150},{770} L{cx_ - 150},{cy_ - 120} Q{cx_},{cy_ - 300} {cx_ + 150},{cy_ - 120} L{cx_ + 150},{770} Z', '#c8d8e0', INK, 4))
    b.append(rect(cx_ - 146, 640, 292, 126, '#b8b0a0', None))
    for k in range(8):
        b.append(path(f'M{cx_ - 120 + k*34},{770} l6,-24 l6,24', 'none', '#5a7a4a', 3))
    return finish(''.join(b), '#d8d2c4', '#d8d2c4')

def scene_cordeliers_night(P):
    b = [rect(0, 0, W, H, '#2a2420', None)]
    # Gothic nave: pillars and arches
    for x in range(0, W + 1, 400):
        b.append(rect(x - 40, 0, 80, 900, '#4a4038', INK, 3))
        b.append(path(f'M{x + 40},{300} Q{x + 200},{40} {x + 360},{300}', 'none', '#4a4038', 24))
    # tall window
    fx, fy = X(P['funeral'][0]), Y(P['funeral'][1])
    b.append(path(f'M{fx - 70},{fy + 200} L{fx - 70},{fy - 80} Q{fx},{fy - 200} {fx + 70},{fy - 80} L{fx + 70},{fy + 200} Z', '#1a2440', INK, 4))
    b.append(circ(fx + 20, fy - 60, 18, '#f4f0dc', None))
    # bunting
    for x in range(0, W, 260):
        b.append(tricolour(x + 30, 60, 180, 70))
    # banner
    bnx, bny = X(P['banner'][0]), Y(P['banner'][1])
    b.append(rect(bnx - 330, bny - 40, 660, 80, '#efe6d0', INK, 4) + text(bnx, bny + 14, "MARAT, L'AMI DU PEUPLE", 34, '#7a1a1a', ls=4))
    # floor
    b.append(rect(0, 900, W, 100, '#3a322a', INK, 3))
    # crowd behind everything
    b.append(crowd(0, W, 660, 200, 34, seed=31, dark=0.4))
    # the bier on its platform
    bx, by = X(P['bier'][0]), Y(P['bier'][1])
    b.append(poly([(bx - 330, 880), (bx + 330, 880), (bx + 250, by + 80), (bx - 250, by + 80)], '#5a4a3a', INK, 3))
    for k in range(5):
        b.append(line(bx - 320 + k*20, 880 - k*((880 - by - 80)/5), bx + 320 - k*20, 880 - k*((880 - by - 80)/5), INK, 2))
    b.append(rect(bx - 260, by + 30, 520, 60, '#6b4a2b', INK, 3))
    b.append(tricolour(bx - 240, by - 10, 480, 56))
    b.append(circ(bx - 220, by - 20, 30, '#e8d0b8', INK, 2) + ell(bx - 220, by - 44, 34, 16, '#f6f1e6', INK, 2))
    b.append(line(bx - 120, by + 30, bx - 60, by + 90, '#e8d0b8', 14) + line(bx - 60, by + 90, bx - 40, by + 80, '#f0f0e8', 4))
    for k in range(8):
        b.append(candle(bx - 300 + k * 86, by + 40, 60))
    for k in (-1, 1):
        b.append(ell(bx + k*300, by + 80, 30, 14, '#8a6a3a', INK, 2) + ell(bx + k*300, by + 50, 40, 50, '#9a9080', None, op=0.25))
    # the bath on display
    btx, bty = X(P['bath_display'][0]), Y(P['bath_display'][1])
    b.append(rect(btx - 170, bty + 40, 340, 30, '#5a4a3a', INK, 3) + bath(btx, bty + 20, 0.85, sheet=False, plank=False))
    b.append(crate(btx + 200, bty + 70, 0.9))
    # urn
    ux, uy = X(P['heart_urn'][0]), Y(P['heart_urn'][1])
    b.append(rect(ux - 50, uy + 40, 100, 120, '#5a3a22', INK, 3) + path(f'M{ux - 30},{uy + 40} Q{ux - 50},{uy - 20} {ux},{uy - 40} Q{ux + 50},{uy - 20} {ux + 30},{uy + 40} Z', '#c8a050', INK, 3))
    b.append(line(ux - 30, uy - 10, ux + 30, uy - 10, '#1a1a1a', 6))
    # torches on the pillars
    for x in (400, 1200, 2000, 2800):
        b.append(torch(x, 380))
    # people
    b.append(auto_person(*P['hawker'], skin='#d9a679', coat='#6a5a48', legs='#c8c0b0', stripes=True, hat='round', hold='tray', arm='out', facing=1, k=0.5))
    spx, spy = X(P['speaker'][0]), Y(P['speaker'][1])
    b.append(rect(spx - 60, 720, 120, 18, '#6b4a2b', INK, 3) + line(spx - 50, 738, spx - 50, 900, INK, 6) + line(spx + 50, 738, spx + 50, 900, INK, 6))
    b.append(person(spx, 720, 330, skin='#c98f63', coat='#7a3a2a', legs='#e8e0cc', stripes=True, hat='redcap', arm='raise', facing=1))
    b.append(auto_person(*P['lacombe'], skin='#e0b48c', female=True, dress='#efe8d8', sash=True, hat='redcap', hair='#3d2a1a', arm='raise', facing=1, k=0.5))
    b.append(auto_person(*P['margot'], skin='#f0c8a0', female=True, dress='#c8a080', stripes=True, sash=True, hat='redcap', hair='#5a4030', hold='flowers', arm='out', facing=1, k=0.48))
    b.append(auto_person(*P['simonne_night'], skin='#e0b48c', female=True, dress='#1e1a1a', hat='blackcap', hair='#1a1410', facing=1, k=0.5))
    b.append(auto_person(*P['david'], skin='#e0b48c', coat='#3a3a4a', legs='#e8e0cc', hair='#2b1d14', hold='sketch', arm='out', facing=-1, k=0.5))
    dvx, dvy = X(P['david'][0]), Y(P['david'][1])
    b.append(circ(dvx - 16, dvy - 182, 9, '#d8a080', None))
    b.append(auto_person(*P['maubert_funeral'], skin='#d9a679', coat='#2a3a5a', legs='#e8e0cc', hair='#8a8580', sash=True, arm='out', facing=-1, k=0.5))
    b.append(auto_person(*P['gaspard_funeral'], skin='#e0b48c', coat='#2a2a2a', legs='#3a3a3a', hair='#8a8580', facing=-1, k=0.5))
    return finish(''.join(b), '#2a2420', '#2a2420', glow='#ffb040', night=0.12)

SCENES = {
    'committee_day': scene_committee_day, 'paris_map': scene_paris_map, 'marat_rooms': scene_marat_rooms,
    'palais_royal': scene_palais_royal, 'convention': scene_convention, 'vernon': scene_vernon,
    'abbaye': scene_abbaye, 'cordeliers_night': scene_cordeliers_night, 'committee_night': scene_committee_night,
}
REF_NAMES = ['committee_day', 'paris_map', 'marat_rooms', 'palais_royal', 'convention', 'vernon',
             'abbaye', 'cordeliers_night', 'committee_night']

def render_refs(paths):
    """Renders each SVG to a 3200x1000 JPEG in gemini/, numbered in scene order, using the
    pre-installed Chromium."""
    os.makedirs(os.path.join(ROOT, 'gemini'), exist_ok=True)
    jobs = []
    for i, sid in enumerate(REF_NAMES, 1):
        src = os.path.join(ROOT, 'art', sid + '.svg')
        if os.path.exists(src):
            jobs.append([src, os.path.join(ROOT, 'gemini', f'{i}_{sid}.jpg')])
    js = r'''
const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(process.argv[1]);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 3200, height: 1000 } });
  for (const [src, out] of jobs) {
    await page.goto('file://' + src);
    await page.screenshot({ path: out, type: 'jpeg', quality: 88 });
    console.log(out);
  }
  await browser.close();
})();
'''
    subprocess.run(['node', '-e', js, json.dumps(jobs)], check=True)

def main():
    data = json.loads(subprocess.check_output(['node', os.path.join(ROOT, 'tools', 'dump_scenes.js'), os.path.join(ROOT, 'index.html')]))
    os.makedirs(os.path.join(ROOT, 'art'), exist_ok=True)
    for s in data:
        fn = SCENES.get(s['id'])
        if not fn or not s['image'].endswith('.svg'):
            continue
        P = {h['id']: (h['x'], h['y']) for h in s['hotspots']}
        svg = fn(P)
        out = os.path.join(ROOT, s['image'])
        with open(out, 'w') as fh:
            fh.write(svg)
        print(f'{out}: {len(svg)//1024} KB')
    if '--refs' in sys.argv:
        render_refs([])

if __name__ == '__main__':
    main()
