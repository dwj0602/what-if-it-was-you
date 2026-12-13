"""Video 3 - What If You Lived Next Door to King Von?

Real person, so: only publicly reported facts, said as reported; no likeness (Von is a faceless gray figure like
everyone else, shown mostly from behind or far away), none of his music, no living associates named, nothing graphic
(the Atlanta shooting is a phone notification and a date, never shown), no weapons on screen, no glorification
(the crew is shown as watchful and tense, the cost is shown through the family next door).
Helpers below are copied from Video 2 (ep02-most-dangerous-block) so this file stands alone.
"""
from engine import *
from scenekit import *

RED = '#E0332F'      # channel accent (engine.YEL is swapped to this at render time, the local YEL is not)
SIL = '#0b0c10'
WARM = '#ffcf8a'
DIM = '#8d93a0'
PAPER = '#e9e3d6'
GMA = '#8a6f86'      # grandmother's cardigan
MOM = '#5f7a8c'
FRIEND = '#6f7f5f'
OLDER = '#565b68'
TEACH = '#8c7a5a'
UNIFORM = '#3f6f8f'
COP = '#2b3550'
_bg = {}


def cached(key, fn, w=W, h=H):
    if key not in _bg:
        _bg[key] = layer(w, h, fn)
    return _bg[key]


def tint_begin(c, color, a=1.0):
    p = skia.Paint()
    p.setColorFilter(skia.ColorFilters.Blend(col(color, a), skia.BlendMode.kSrcIn))
    c.saveLayer(None, p)


def grain(c, t, a=0.045):
    particles(c, t * 3, 70, int(t * 12) % 7, (0, 0, W, H), '#ffffff', a=a, rmin=0.8, rmax=1.6, vx=0, vy=0)


def label_src(c, s, y=868, a=1.0, x=960, align='center'):
    text(c, s, x, y, 24, 'bold', '#7d8494', a, align=align)


def fit(s, size, maxw, f='anton'):
    while tw(s, size, f) > maxw and size > 20:
        size -= 2
    return size


def headline(c, s, x, y, size, color='#ffffff', a=1.0, f='anton', maxw=1700):
    text(c, s, x, y, fit(s, size, maxw, f), f, color, a, shadow=0.45)


def person_icon(c, x, y, s, color, a=1.0):
    c.drawCircle(x, y - 13 * s, 6 * s, P(color, a))
    rrect(c, x - 8 * s, y - 5 * s, x + 8 * s, y + 13 * s, 6 * s, P(color, a))


# ---------- the cast (faceless gray figures, told apart by clothing colour) ----------
def _hair(c, x, y, h, kind, flip=False, rot=0.0, a=1.0):
    c.save()
    c.translate(x, y)
    if rot:
        c.rotate(rot)
    if flip:
        c.scale(-1, 1)
    c.scale(h / 300.0, h / 300.0)
    if kind == 'bun':
        c.drawCircle(-30, -282, 15, P('#9aa0aa', a))
    elif kind == 'pony':
        c.drawOval(skia.Rect(-52, -268, -26, -220), P('#3a3d45', a))
    elif kind == 'cap':
        rrect(c, -36, -292, 36, -270, 8, P('#1d2436', a))
        rrect(c, 10, -278, 58, -270, 4, P('#1d2436', a))
    elif kind == 'gradcap':
        p = skia.Path()
        p.addPoly([(-50, -290), (0, -306), (50, -290), (0, -276)], True)
        c.drawPath(p, P('#15171d', a))
        c.drawLine(40, -290, 46, -262, P(RED, a, stroke=3))
    c.restore()


def you(c, x, y, h, pose=None, kid=False, flip=False, rot=0.0, alpha=1.0, body=None, back=False):
    person(c, x, y, h, pose=pose, kid=kid, flip=flip, rot=rot, alpha=alpha, body=body, back=back, band=True)


def grandma(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=GMA, band=False)
    _hair(c, x, y, h, 'bun', flip, a=alpha)


def mom(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=MOM, band=False)
    _hair(c, x, y, h, 'pony', flip, a=alpha)


def other(c, x, y, h, body=OLDER, pose=None, flip=False, alpha=1.0, kid=False, rot=0.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=body, band=False, kid=kid, rot=rot)


def cop(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=COP, band=False)
    _hair(c, x, y, h, 'cap', flip, a=alpha)


POSE_LIE = dict(larm=170, larm2=175, rarm=165, rarm2=170, lleg=-4, lleg2=-2, rleg=4, rleg2=2)
POSE_WAVE = dict(rarm=150, rarm2=175)
POSE_POINT = dict(rarm=110, rarm2=100)
POSE_HOLD = dict(larm=60, larm2=70)
POSE_DESK = dict(POSE_SIT, larm=40, larm2=95, rarm=46, rarm2=100)


# ---------- the street (side view; a 3400 px wide strip, panned by the camera) ----------
SW = 3400
GROUND = 770
CORNER_X = 2160          # the corner: cross street between 2160 and 2420
HOME_X = 1192            # grandmother's front door (house 3: 1080 + 0.28 * 400)
LAMPS = [520, 1500, 2130, 3000]
HOUSES = [(0, 360, 500), (360, 380, 540), (740, 340, 470), (1080, 400, 520), (1480, 360, 500), (1840, 320, 480),
          (2940, 460, 520)]
BRICK = ['#4a3a34', '#3d3a3a', '#55463e', '#3b3f45', '#47403a', '#3f3a40', '#4b4038']


def _sky(c, mode, w):
    stops = {'day': ['#6f7b8a', '#9aa3ad', '#b9b6ad'], 'dusk': ['#161b2b', '#3b3a4a', '#8a5f4a'],
             'night': ['#04060c', '#0a0e18', '#161a25'], 'dawn': ['#2a3243', '#6d6d78', '#c09a7a']}[mode]
    c.drawRect(skia.Rect(0, 0, w, GROUND), P(shader=lin(0, 0, 0, GROUND, stops, [0, 0.6, 1])))


def _skyline(c, mode, w):
    rnd = random.Random(9)
    colr = {'day': '#7d8590', 'dusk': '#242633', 'night': '#0a0c13', 'dawn': '#4a4d5a'}[mode]
    x = -40
    while x < w:
        bw = rnd.uniform(120, 300)
        bh = rnd.uniform(120, 380)
        c.drawRect(skia.Rect(x, GROUND - 260 - bh, x + bw, GROUND), P(colr))
        if mode in ('night', 'dusk'):
            for wy in range(int(GROUND - 250 - bh), GROUND - 300, 34):
                for wx in range(int(x + 14), int(x + bw - 20), 30):
                    if rnd.random() < 0.18:
                        c.drawRect(skia.Rect(wx, wy, wx + 10, wy + 14), P('#e8c88a', 0.35))
        x += bw + rnd.uniform(-20, 30)


def _house(c, x0, w, h, i, mode):
    rnd = random.Random(i * 7 + 3)
    base = BRICK[i % len(BRICK)]
    if mode == 'day':
        base = mix(base, '#9a8f86', 0.35)
    elif mode == 'dawn':
        base = mix(base, '#7a6a62', 0.2)
    top = GROUND - h
    c.drawRect(skia.Rect(x0, top, x0 + w - 8, GROUND), P(shader=lin(0, top, 0, GROUND, [mix(base, '#ffffff', 0.06), base, mix(base, '#000000', 0.3)])))
    for yy in range(int(top + 12), GROUND, 22):
        c.drawLine(x0, yy, x0 + w - 8, yy, P('#000000', 0.08, stroke=1.2))
    rrect(c, x0 - 6, top - 18, x0 + w - 2, top + 6, 3, P(mix(base, '#000000', 0.35)))
    porch_y = GROUND - 90
    door_x = x0 + w * 0.28
    # windows: two floors
    cols = [x0 + w * 0.55, x0 + w * 0.8] if w > 330 else [x0 + w * 0.62]
    rows = [top + 70, top + 70 + (h - 260) * 0.5 + 40]
    for ry in rows:
        for cx in cols + ([door_x] if ry == rows[0] else []):
            lit = mode in ('night', 'dusk') and rnd.random() < (0.55 if mode == 'night' else 0.35)
            gl = '#e8c07a' if lit else {'day': '#4d5866', 'dawn': '#3a4250'}.get(mode, '#10141d')
            rrect(c, cx - 34, ry, cx + 34, ry + 96, 3, P(mix(base, '#000000', 0.45)))
            c.drawRect(skia.Rect(cx - 28, ry + 6, cx + 28, ry + 90), P(gl, 0.85 if lit else 1))
            c.drawLine(cx, ry + 6, cx, ry + 90, P(mix(base, '#000000', 0.4), stroke=4))
            c.drawLine(cx - 28, ry + 48, cx + 28, ry + 48, P(mix(base, '#000000', 0.4), stroke=4))
            if lit:
                c.drawCircle(cx, ry + 48, 70, P('#e8c07a', 0.10, blur=26))
    # porch: steps, deck, posts, roof
    c.drawRect(skia.Rect(door_x - 70, porch_y, door_x + 90, porch_y + 14), P(mix(base, '#000000', 0.5)))
    for k in range(3):
        sy = porch_y + 14 + k * 25
        c.drawRect(skia.Rect(door_x - 70 - k * 18, sy, door_x - 10, sy + 25), P(mix('#6b6660', '#000000', 0.2 + k * 0.1)))
    for px in (door_x - 64, door_x + 84):
        c.drawRect(skia.Rect(px - 5, porch_y - 150, px + 5, porch_y), P(mix(base, '#000000', 0.55)))
    c.drawRect(skia.Rect(door_x - 80, porch_y - 162, door_x + 96, porch_y - 148), P(mix(base, '#000000', 0.6)))
    rrect(c, door_x - 26, porch_y - 132, door_x + 26, porch_y, 3, P('#2a2420'))
    c.drawCircle(door_x + 16, porch_y - 64, 3.5, P('#a89a7a'))


def _store(c, mode):
    x0, x1 = 2420, 2930
    top = GROUND - 420
    base = '#3a3f46' if mode != 'day' else '#7b7f86'
    c.drawRect(skia.Rect(x0, top, x1, GROUND), P(base))
    rrect(c, x0 - 6, top - 16, x1 + 6, top + 8, 3, P(mix(base, '#000000', 0.35)))
    # sign + awning
    rrect(c, x0 + 40, top + 40, x1 - 40, top + 120, 6, P('#1c1f25' if mode != 'day' else '#2a2e35'))
    text(c, 'FOOD MART', (x0 + x1) / 2, top + 100, 58, 'anton', '#e9d9b0' if mode != 'day' else '#d9c9a0')
    aw = skia.Path()
    aw.addPoly([(x0 + 20, top + 170), (x1 - 20, top + 170), (x1 + 10, top + 240), (x0 - 10, top + 240)], True)
    c.drawPath(aw, P('#5e2b29' if mode != 'day' else '#7e4a46'))
    for k in range(8):
        xx = x0 + 20 + k * (x1 - x0 - 40) / 8
        c.drawLine(xx, top + 170, xx - 4, top + 240, P('#000000', 0.18, stroke=8))
    lit = mode in ('night', 'dusk')
    shop = '#d9c08a' if lit else ('#56606c' if mode == 'day' else '#2a2f38')
    c.drawRect(skia.Rect(x0 + 40, top + 270, x1 - 160, GROUND - 20), P(shop, 0.8 if lit else 1))
    for xx in range(x0 + 50, x1 - 160, 26):
        c.drawLine(xx, top + 270, xx, GROUND - 20, P('#15171c', 0.55, stroke=3))
    rrect(c, x1 - 130, top + 280, x1 - 50, GROUND, 3, P('#20232a'))
    if lit:
        c.drawRect(skia.Rect(x0 - 40, GROUND - 40, x1 + 40, GROUND + 60), P('#e8c07a', 0.16, blur=30))


def _ground(c, mode, w):
    side = {'day': '#8a8782', 'dusk': '#3a3a3e', 'night': '#1c1d22', 'dawn': '#5e5c5c'}[mode]
    road = {'day': '#4b4d52', 'dusk': '#1b1c21', 'night': '#0d0e11', 'dawn': '#2f3036'}[mode]
    c.drawRect(skia.Rect(0, GROUND, w, 836), P(side))
    for xx in range(0, w, 120):
        c.drawLine(xx, GROUND, xx - 20, 836, P('#000000', 0.12, stroke=2))
    c.drawRect(skia.Rect(0, 836, w, 850), P(mix(side, '#ffffff', 0.08)))
    c.drawRect(skia.Rect(0, 850, w, H), P(road))
    for xx in range(0, w, 220):
        c.drawRect(skia.Rect(xx, 975, xx + 110, 983), P('#b7a46a', 0.45 if mode != 'night' else 0.25))
    # the cross street opening at the corner
    p = skia.Path()
    p.addPoly([(CORNER_X, GROUND), (2420, GROUND), (2470, 850), (CORNER_X - 50, 850)], True)
    c.drawPath(p, P(road))


def street_bg(mode):
    def f(c):
        _sky(c, mode, SW)
        _skyline(c, mode, SW)
        # cross street: far side visible through the gap
        c.drawRect(skia.Rect(CORNER_X, GROUND - 160, 2420, GROUND), P({'day': '#6b7079', 'dusk': '#1d1f29', 'night': '#090b11', 'dawn': '#3e4150'}[mode]))
        for i, (x0, w_, h_) in enumerate(HOUSES):
            _house(c, x0, w_, h_, i, mode)
        _store(c, mode)
        _ground(c, mode, SW)
        # bus stop sign near the corner
        c.drawRect(skia.Rect(2396, GROUND - 230, 2402, GROUND + 40), P('#5a5f68'))
        rrect(c, 2372, GROUND - 236, 2426, GROUND - 190, 4, P('#2f5e8c' if mode != 'night' else '#1c3a58'))
        text(c, 'BUS', 2399, GROUND - 205, 22, 'black', '#ffffff', 0.9)
    return cached(('street', mode), f, w=SW, h=H)


def lamp(c, x, on=1.0, flick=0.0, t=0.0):
    c.drawRect(skia.Rect(x - 7, GROUND - 390, x + 7, GROUND + 40), P('#1a1c21'))
    c.drawLine(x, GROUND - 386, x + 70, GROUND - 400, P('#1a1c21', stroke=10))
    rrect(c, x + 50, GROUND - 410, x + 110, GROUND - 392, 6, P('#2a2d33'))
    a = on
    if flick > 0:
        a *= 0.55 + 0.45 * (1 if math.sin(t * 47) > -0.2 else 0)
    if a > 0:
        c.drawRect(skia.Rect(x + 56, GROUND - 394, x + 104, GROUND - 386), P('#fff2c8', a))
        p = skia.Path()
        p.addPoly([(x + 56, GROUND - 390), (x + 104, GROUND - 390), (x + 240, GROUND + 60), (x - 80, GROUND + 60)], True)
        c.drawPath(p, P(shader=lin(0, GROUND - 390, 0, GROUND + 60, [('#ffd98a', 0.20 * a), ('#ffd98a', 0.04 * a)])))
        c.drawOval(skia.Rect(x - 110, GROUND + 10, x + 250, GROUND + 90), P('#ffd98a', 0.16 * a, blur=20))
        c.drawCircle(x + 80, GROUND - 390, 40, P('#fff1c6', 0.45 * a, blur=18))


def porch_light(c, x=HOME_X, on=1.0):
    y = GROUND - 220
    rrect(c, x + 34, y - 14, x + 50, y + 14, 4, P('#2a2420'))
    if on > 0:
        c.drawCircle(x + 42, y, 8, P('#fff1c6', on))
        c.drawCircle(x + 42, y, 70, P('#ffd98a', 0.28 * on, blur=26))
        c.drawCircle(x + 42, y + 120, 170, P('#ffd98a', 0.08 * on, blur=40))


def street(c, t, mode='night', pan=0.0, lamps_on=1.0, porch=0.0, mode2=None, mix_k=0.0, lamp_seq=None):
    """draw the block; pan = left edge of the view in strip coords. Returns nothing; caller translates for figures."""
    draw_img(c, street_bg(mode), -pan, 0)
    if mode2 is not None and mix_k > 0:
        draw_img(c, street_bg(mode2), -pan, 0, alpha=mix_k)
    c.save()
    c.translate(-pan, 0)
    for i, lx in enumerate(LAMPS):
        on = lamps_on if lamp_seq is None else lamp_seq[i]
        lamp(c, lx, on, 0, t)
    if porch > 0:
        porch_light(c, HOME_X, porch)
    c.restore()


def tape(c, x0, y0, x1, y1, t, a=1.0, sag=40):
    """police tape between two points (strip or screen coords), gently moving."""
    n = 24
    pts = []
    for k in range(n + 1):
        u = k / n
        x = lerp(x0, x1, u)
        y = lerp(y0, y1, u) + sag * math.sin(math.pi * u) + 4 * math.sin(t * 2 + u * 6)
        pts.append((x, y))
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    c.drawPath(p, P('#e8c62e', a, stroke=16, cap='butt'))
    for k in range(0, n, 3):
        xm, ym = pts[k]
        xn, yn = pts[k + 1]
        c.drawLine(xm + 2, ym, xn - 2, yn, P('#1a1a1a', a * 0.8, stroke=4, cap='butt'))


def car(c, x, y, s=1.0, color='#3a3f48', lights=0.0, police=0.0, t=0.0, wheel_rot=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    body = skia.Path()
    body.moveTo(-230, -40)
    body.lineTo(-234, -96)
    body.quadTo(-228, -112, -198, -114)
    body.lineTo(-120, -116)
    body.lineTo(-70, -166)
    body.quadTo(-60, -176, -40, -176)
    body.lineTo(50, -176)
    body.quadTo(72, -176, 86, -166)
    body.lineTo(140, -118)
    body.lineTo(210, -110)
    body.quadTo(236, -104, 238, -82)
    body.lineTo(238, -40)
    body.close()
    c.drawPath(body, P(shader=lin(0, -176, 0, -40, [mix(color, '#ffffff', 0.15), color, mix(color, '#000000', 0.45)], [0, 0.45, 1])))
    win = skia.Path()
    win.addPoly([(-106, -120), (-62, -162), (40, -162), (118, -120)], True)
    c.drawPath(win, P('#121821'))
    for wx in (-140, 142):
        c.drawCircle(wx, -40, 44, P('#08090b'))
        c.drawCircle(wx, -40, 24, P('#4c515c'))
        for k in range(5):
            a_ = wheel_rot + k * 1.2566
            c.drawLine(wx, -40, wx + math.cos(a_) * 20, -40 + math.sin(a_) * 20, P('#2a2d35', stroke=4))
    if police > 0:
        ph = int(t * 4) % 2
        rrect(c, -40, -192, 40, -176, 4, P('#20242c'))
        c.drawRect(skia.Rect(-38, -190, -2, -178), P('#3a6bff' if ph else '#1a2a55'))
        c.drawRect(skia.Rect(2, -190, 38, -178), P('#ff3b30' if not ph else '#551a18'))
        c.drawCircle(-20 if ph else 20, -184, 220, P('#3a6bff' if ph else '#ff3b30', 0.20 * police, blur=60))
    if lights > 0:
        c.drawCircle(232, -84, 10, P('#fff6dc', lights))
    c.restore()


def bus(c, x, y, s=1.0, t=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -380, -250, 380, -40, 20, P('#c9c3b4'))
    c.drawRect(skia.Rect(-380, -110, 380, -90), P('#2f5e8c'))
    for k in range(7):
        xx = -340 + k * 95
        rrect(c, xx, -224, xx + 80, -140, 6, P('#1f2630'))
    rrect(c, 300, -224, 370, -60, 6, P('#1f2630'))
    for wx in (-260, 250):
        c.drawCircle(wx, -40, 40, P('#0c0c0e'))
        c.drawCircle(wx, -40, 18, P('#5c6170'))
    c.restore()


# ---------- interiors ----------
def interior(key, wall='#2a2b31', floor_='#15161a', window=None, seed=3):
    def f(c):
        vgrad(c, [mix(wall, '#000000', 0.3), wall, mix(wall, '#000000', 0.4)], [0, 0.55, 1], y1=760)
        rnd = random.Random(seed)
        for _ in range(160):
            x, y, r = rnd.random() * W, rnd.random() * 760, rnd.uniform(20, 120)
            c.drawCircle(x, y, r, P(rnd.choice(['#000000', '#ffffff']), rnd.uniform(0.012, 0.035), blur=r * 0.6))
        c.drawRect(skia.Rect(0, 760, W, H), P(shader=lin(0, 760, 0, H, [floor_, mix(floor_, '#000000', 0.5)])))
        c.drawLine(0, 760, W, 760, P(mix(wall, '#ffffff', 0.08), stroke=3))
        if window:
            x0, y0, x1, y1, glass = window
            rrect(c, x0 - 14, y0 - 14, x1 + 14, y1 + 14, 4, P(mix(wall, '#000000', 0.5)))
            c.drawRect(skia.Rect(x0, y0, x1, y1), P(glass))
            c.drawLine((x0 + x1) / 2, y0, (x0 + x1) / 2, y1, P(mix(wall, '#000000', 0.55), stroke=8))
            c.drawLine(x0, (y0 + y1) / 2, x1, (y0 + y1) / 2, P(mix(wall, '#000000', 0.55), stroke=8))
    return cached(('int', key), f)


def lamp_glow(c, x, y, a=1.0, r=900, warm='#ffcf7a'):
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(x, y + 200, r, [('#000000', 0), ('#000000', 0.25 * a), ('#000000', 0.78 * a)], [0, 0.4, 1])))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(x, y + 80, 600, [(warm, 0.12 * a), (warm, 0)])))


def table(c, x0, x1, y, color='#3a2f26'):
    rrect(c, x0, y - 16, x1, y + 6, 4, P(color))
    c.drawRect(skia.Rect(x0 + 20, y + 6, x0 + 40, 900), P(mix(color, '#000000', 0.3)))
    c.drawRect(skia.Rect(x1 - 40, y + 6, x1 - 20, 900), P(mix(color, '#000000', 0.3)))


def desk_lamp(c, x, y, on=1.0):
    c.drawLine(x, y, x + 40, y - 140, P('#2a2d33', stroke=8))
    p = skia.Path()
    p.addPoly([(x + 10, y - 150), (x + 90, y - 170), (x + 110, y - 110), (x + 40, y - 110)], True)
    c.drawPath(p, P('#3a3d44'))
    rrect(c, x - 40, y - 6, x + 50, y + 6, 4, P('#2a2d33'))
    if on > 0:
        c.drawCircle(x + 70, y - 108, 90, P('#ffe2a8', 0.25 * on, blur=36))


def envelope(c, x, y, s=1.0, rot=0.0, open_=0.0, a=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    rrect(c, -170, -100, 170, 100, 8, P(PAPER, a))
    if open_ > 0:
        rrect(c, -150, -100 - 150 * open_, 150, 60 - 150 * open_, 4, P('#f7f3ea', a))
        for k in range(4):
            c.drawLine(-120, -60 - 150 * open_ + k * 26, 110 - (k % 2) * 40, -60 - 150 * open_ + k * 26, P('#8a8070', a, stroke=4))
        rrect(c, -170, -20, 170, 100, 8, P(PAPER, a))
    p = skia.Path()
    p.addPoly([(-170, -100), (0, 10 if open_ <= 0 else -100), (170, -100)], False)
    c.drawPath(p, P('#b9b0a0', a, stroke=4))
    seal(c, 100, 50, 30, a)
    c.restore()


def seal(c, x, y, r, a=1.0):
    c.drawCircle(x, y, r, P('#2b3f66', a))
    c.drawCircle(x, y, r * 0.78, P('#d9cfa8', a, stroke=3))
    for k in range(10):
        ang = k * math.pi / 5
        c.drawCircle(x + math.cos(ang) * r * 0.55, y + math.sin(ang) * r * 0.55, r * 0.08, P('#d9cfa8', a))


def phone_big(c, x, y, s=1.0, rot=0.0, glow=1.0):
    """translates the canvas into phone-screen coords (-138..138, -288..288); caller must save/restore."""
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    if glow > 0:
        c.drawRect(skia.Rect(-420, -520, 420, 520), P(shader=rad(0, 0, 520, [('#9fc4ff', 0.16 * glow), ('#9fc4ff', 0)])))
    rrect(c, -150, -300, 150, 300, 36, P('#0b0c10'))
    rrect(c, -138, -288, 138, 288, 28, P('#111520'))


def clip_screen(c):
    clip = skia.Path()
    clip.addRRect(skia.RRect.MakeRectXY(skia.Rect(-138, -288, 138, 288), 28, 28))
    c.clipPath(clip, doAntiAlias=True)


# ---------- data visuals ----------
def bar_h(c, x, y, w, h, frac, color, a=1.0, bg='#20232b'):
    rrect(c, x, y, x + w, y + h, h / 2, P(bg, a))
    if frac > 0:
        rrect(c, x, y, x + max(h, w * frac), y + h, h / 2, P(color, a))


def bar_v(c, x, y_base, w, h_full, frac, color, a=1.0):
    rrect(c, x, y_base - h_full, x + w, y_base, 10, P('#1b1e25', a))
    hh = h_full * frac
    if hh > 2:
        rrect(c, x, y_base - hh, x + w, y_base, 10, P(color, a))


def guess_card(c, st, q1, q2, y=420):
    """the 'Guess' beat: big pulsing question mark and the question in two lines."""
    fill(c, '#07080b')
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 480, 900, [('#24161a', 0.8), ('#07080b', 0)])))
    k = eout(st / 0.4)
    headline(c, q1, 960, 200, 60, '#ffffff', k, 'black')
    headline(c, q2, 960, 280, 60, '#ffffff', k, 'black')
    pulse = 1 + 0.06 * math.sin(st * 6)
    c.save()
    c.translate(960, 640)
    c.scale(pulse * k, pulse * k)
    text(c, '?', 0, 120, 380, 'anton', RED, 1, shadow=0.5)
    c.restore()
    # thinking dots
    for i in range(3):
        on = int(st * 3) % 3 >= i
        c.drawCircle(900 + i * 60, 830, 12, P('#ffffff', 0.85 if on else 0.2))
    text(c, 'GUESS', 960, 880, 34, 'black', DIM, k)


def age_tiles(c, st, labels, y=420, active=-1, sp=170, a=1.0, w=150, glow=None, delay=0.15):
    n = len(labels)
    x0 = 960 - (n - 1) * sp / 2
    for i, lab in enumerate(labels):
        k = pop(st, delay + i * 0.06, 0.3)
        if k <= 0:
            continue
        x = x0 + i * sp
        c.save()
        c.translate(x, y)
        c.scale(k, k)
        on = (i == active) or (glow is not None and i in glow)
        rrect(c, -w / 2, -56, w / 2, 56, 14, P(RED if on else '#15171d', a))
        rrect(c, -w / 2, -56, w / 2, 56, 14, P('#3a3e48', a, stroke=2))
        size = fit(lab, 40, w - 20, 'anton')
        text(c, lab, 0, 14, size, 'anton', '#ffffff', a)
        c.restore()


AGES = ['AGE 7', 'AGE 9', 'AGE 11', 'AGE 12', 'AGE 13', 'AGE 14', 'AGE 15', 'AGE 16', 'AGE 17', 'AGE 25']


def dots_city(seed=4, n=1400, x0=160, y0=150, x1=1760, y1=840):
    rnd = random.Random(seed)
    return [(rnd.uniform(x0, x1), rnd.uniform(y0, y1)) for _ in range(n)]


def network(seed=12, n=70, cx=960, cy=480, rx=700, ry=300):
    rnd = random.Random(seed)
    nodes = []
    for i in range(n):
        ang = rnd.random() * 6.283
        rr = math.sqrt(rnd.random())
        nodes.append((cx + math.cos(ang) * rx * rr, cy + math.sin(ang) * ry * rr))
    edges = set()
    for i, (x, y) in enumerate(nodes):
        d = sorted(range(n), key=lambda j: (nodes[j][0] - x) ** 2 + (nodes[j][1] - y) ** 2)
        for j in d[1:3]:
            edges.add((min(i, j), max(i, j)))
    return nodes, sorted(edges)


def city_grid_bg(key='grid', seed=21, tint='#0e1219'):
    def f(cc):
        fill(cc, '#07090d')
        for x in range(0, W, 120):
            cc.drawLine(x, 0, x, H, P('#121722', stroke=10))
        for y in range(0, H, 120):
            cc.drawLine(0, y, W, y, P('#121722', stroke=10))
        rnd = random.Random(seed)
        for bx in range(0, W, 120):
            for by in range(0, H, 120):
                rrect(cc, bx + 10, by + 10, bx + 110, by + 110, 6, P(tint, 0.95))
                for _ in range(3):
                    x = bx + 18 + rnd.random() * 70
                    y = by + 18 + rnd.random() * 70
                    cc.drawRect(skia.Rect(x, y, x + 16, y + 16), P('#151b26'))
    return cached(('grid', key, seed, tint), f)


# segments (street pieces) used for the crime-concentration map: horizontal and vertical street bits
def _segments():
    segs = []
    for x in range(0, W, 120):
        for y in range(0, H - 120, 120):
            segs.append((x, y + 10, x, y + 110))
    for y in range(0, H, 120):
        for x in range(0, W - 120, 120):
            segs.append((x + 10, y, x + 110, y))
    return segs


SEGS = _segments()
_rs = random.Random(33)
HOT = set(_rs.sample(range(len(SEGS)), int(len(SEGS) * 0.05)))


def crime_map(c, t, st, show_dots=1.0, concentrate=0.0, hot_glow=0.0, seed=5, zoom=None):
    draw_img(c, city_grid_bg(), 0, 0)
    rnd = random.Random(seed)
    hot = sorted(HOT)
    n = 260
    for i in range(n):
        # each dot sits on a random segment; when concentrating, half of them slide onto the hot segments
        si = rnd.randrange(len(SEGS))
        u = rnd.random()
        x0, y0, x1, y1 = SEGS[si]
        px, py = lerp(x0, x1, u), lerp(y0, y1, u)
        if i % 2 == 0:
            hx0, hy0, hx1, hy1 = SEGS[hot[i % len(hot)]]
            qx, qy = lerp(hx0, hx1, u), lerp(hy0, hy1, u)
            px, py = lerp(px, qx, concentrate), lerp(py, qy, concentrate)
        k = clamp(st * 1.5 - i / n * 1.2) * show_dots
        if k > 0:
            c.drawCircle(px, py, 6, P(RED, 0.85 * k))
    if hot_glow > 0:
        for hi in hot:
            x0, y0, x1, y1 = SEGS[hi]
            c.drawLine(x0, y0, x1, y1, P(RED, 0.35 * hot_glow, stroke=26, blur=8))
            c.drawLine(x0, y0, x1, y1, P('#ff8a7a', 0.9 * hot_glow, stroke=8))


def calendar(c, x, y, w, h, month, fog_row=None, fog=0.0, a=1.0):
    rrect(c, x, y, x + w, y + h, 16, P('#e9e3d6', a))
    rrect(c, x, y, x + w, y + 80, 16, P(RED, a))
    c.drawRect(skia.Rect(x, y + 60, x + w, y + 80), P(RED, a))
    text(c, month, x + w / 2, y + 56, 44, 'anton', '#ffffff', a)
    cw, ch = w / 7, (h - 100) / 5
    for r_ in range(5):
        for c_ in range(7):
            cx = x + c_ * cw
            cy = y + 90 + r_ * ch
            rrect(c, cx + 6, cy + 6, cx + cw - 6, cy + ch - 6, 6, P('#d6cfbf', a))
            text(c, str(r_ * 7 + c_ + 1) if r_ * 7 + c_ < 30 else '', cx + 18, cy + 32, 24, 'bold', '#6f6656', a, align='left')
    if fog_row is not None and fog > 0:
        cy = y + 90 + fog_row * ch
        c.drawRect(skia.Rect(x + 2, cy, x + w - 2, cy + ch), P('#8a8f9a', 0.85 * fog * a))
        c.drawRect(skia.Rect(x - 30, cy - 20, x + w + 30, cy + ch + 20), P('#b9bec8', 0.35 * fog * a, blur=24))

def candle(c, x, y, h, t, seed=0, color='#d9d4c4'):
    rrect(c, x - 14, y - h, x + 14, y, 4, P(color))
    fl = 1 + 0.15 * noise1(t * 9, seed)
    c.drawOval(skia.Rect(x - 6, y - h - 26 * fl, x + 6, y - h + 2), P('#ffcf6a'))
    c.drawOval(skia.Rect(x - 3, y - h - 14 * fl, x + 3, y - h), P('#fff6dc'))
    c.drawCircle(x, y - h - 10, 40, P('#ffb347', 0.25, blur=18))


def bench(c, x, y, paint=0.0, color='#3f7a5a'):
    old = '#6b665e'
    for k in range(3):
        yy = y - 90 + k * 22
        c.drawRect(skia.Rect(x - 160, yy, x + 160, yy + 14), P(old))
        if paint > 0:
            c.drawRect(skia.Rect(x - 160, yy, x - 160 + 320 * paint, yy + 14), P(color))
    c.drawRect(skia.Rect(x - 160, y - 24, x + 160, y - 10), P(mix(old, color, clamp(paint * 1.5 - 0.5))))
    for lx in (x - 140, x + 130):
        c.drawRect(skia.Rect(lx, y - 10, lx + 12, y + 40), P('#2a2d33'))



# ======================= Video 3: new cast, places and props =======================
DRE = '#c9772f'        # little brother's orange hoodie
CREW = '#1f2127'
VONC = '#17181c'
VMOM = '#7a5f6e'
CHAIN = '#d9dde6'
PW = 3200              # Parkway Gardens strip width
YOUR_DOOR = 1000
VON_DOOR = 1250
GATE_X = 2050


def hooded(c, x, y, h, flip=False, a=1.0):
    c.save()
    c.translate(x, y)
    if flip:
        c.scale(-1, 1)
    c.scale(h / 300.0, h / 300.0)
    c.drawCircle(0, -256, 46, P('#14151a', a))
    c.drawCircle(10, -250, 27, P('#050608', a))
    c.restore()


def dre(c, x, y, h, pose=None, flip=False, alpha=1.0, older=False):
    person(c, x, y, h, pose=pose, kid=not older, flip=flip, alpha=alpha, body=DRE, band=False)


def crew_man(c, x, y, h, pose=None, flip=False, alpha=1.0, t=0.0, seed=0):
    sway = 2.5 * math.sin(t * 1.3 + seed)
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=CREW, band=False, rot=sway * 0.4)
    hooded(c, x, y, h, flip, alpha)


def crew(c, x, y, h, n=5, t=0.0, sp=70, flip=False, alpha=1.0, look=None):
    """a loose group; `look` = list of flips per man (who is watching which way)."""
    for i in range(n):
        xx = x + (i - (n - 1) / 2) * sp + 10 * math.sin(i * 2.1)
        yy = y + (i % 2) * 14
        fl = look[i % len(look)] if look else (flip if i % 3 else not flip)
        crew_man(c, xx, yy, h * (0.96 + 0.05 * ((i * 7) % 3) / 2), flip=fl, alpha=alpha, t=t, seed=i)


def von(c, x, y, h, pose=None, flip=False, alpha=1.0, back=True):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=VONC, band=False, back=back)
    c.save()
    c.translate(x, y)
    if flip:
        c.scale(-1, 1)
    s = h / 300.0
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(-24, -222)
    p.quadTo(0, -176, 24, -222)
    c.drawPath(p, P(CHAIN, alpha * (0.5 if back else 1.0), stroke=5))
    if not back:
        c.drawCircle(0, -182, 9, P(CHAIN, alpha))
    c.restore()


def vmom(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=VMOM, band=False)


def suv(c, x, y, s=1.0, lights=1.0, color='#0d0e11', flip=False):
    c.save()
    c.translate(x, y)
    if flip:
        c.scale(-1, 1)
    c.scale(s, s)
    body = skia.Path()
    body.addPoly([(-250, -40), (-252, -120), (-190, -128), (-150, -206), (150, -206), (196, -134), (250, -120), (252, -40)], True)
    c.drawPath(body, P(shader=lin(0, -206, 0, -40, [mix(color, '#ffffff', 0.18), color, mix(color, '#000000', 0.5)], [0, 0.4, 1])))
    for (a0, a1) in ((-140, -20), (0, 140)):
        win = skia.Path()
        win.addPoly([(a0, -194), (a1, -194), (a1 + (36 if a1 > 100 else 0), -134), (a0 - (30 if a0 < -100 else 0), -134)], True)
        c.drawPath(win, P('#05060a'))
    for wx in (-160, 160):
        c.drawCircle(wx, -40, 46, P('#060607'))
        c.drawCircle(wx, -40, 22, P('#3c4049'))
    if lights > 0:
        c.drawCircle(244, -100, 11, P('#fff6dc', lights))
        p = skia.Path()
        p.addPoly([(244, -110), (700, -170), (700, 40), (244, -90)], True)
        c.drawPath(p, P(shader=lin(244, 0, 700, 0, [('#fff1c6', 0.22 * lights), ('#fff1c6', 0)])))
    c.restore()


# ---------- Parkway Gardens (side view strip, 3-story brick courtyard buildings, a gate on King Drive) ----------
BLDGS = [(-60, 700), (760, 820), (1700, 300), (2380, 880)]


def _pg_building(c, x0, w, mode, seed):
    rnd = random.Random(seed)
    base = {'day': '#7a5a4a', 'dusk': '#4a372f', 'night': '#2a211d', 'dawn': '#5a4339'}[mode]
    top = GROUND - 430
    c.drawRect(skia.Rect(x0, top, x0 + w, GROUND), P(shader=lin(0, top, 0, GROUND, [mix(base, '#ffffff', 0.05), base, mix(base, '#000000', 0.35)])))
    for yy in range(int(top + 10), GROUND, 18):
        c.drawLine(x0, yy, x0 + w, yy, P('#000000', 0.07, stroke=1.2))
    c.drawRect(skia.Rect(x0 - 8, top - 14, x0 + w + 8, top + 4), P(mix(base, '#000000', 0.45)))
    for row in range(3):
        wy = top + 40 + row * 120
        for wx in range(int(x0 + 40), int(x0 + w - 60), 110):
            lit = mode in ('night', 'dusk', 'dawn') and rnd.random() < {'night': 0.45, 'dusk': 0.3, 'dawn': 0.2}[mode]
            gl = '#e8c07a' if lit else {'day': '#56616e'}.get(mode, '#0f131b')
            rrect(c, wx - 4, wy - 4, wx + 64, wy + 84, 3, P(mix(base, '#000000', 0.5)))
            c.drawRect(skia.Rect(wx, wy, wx + 60, wy + 80), P(gl, 0.85 if lit else 1))
            c.drawLine(wx + 30, wy, wx + 30, wy + 80, P(mix(base, '#000000', 0.5), stroke=4))
            if lit:
                c.drawCircle(wx + 30, wy + 40, 60, P('#e8c07a', 0.08, blur=24))


def _pg_entry(c, x, mode):
    base = {'day': '#3a3a3e', 'dusk': '#24242a', 'night': '#16161a', 'dawn': '#2e2e34'}[mode]
    rrect(c, x - 60, GROUND - 190, x + 60, GROUND, 4, P('#141416'))
    c.drawRect(skia.Rect(x - 52, GROUND - 182, x + 52, GROUND), P('#1d1c1f'))
    c.drawLine(x, GROUND - 182, x, GROUND, P('#0e0e10', stroke=4))
    c.drawRect(skia.Rect(x - 90, GROUND - 214, x + 90, GROUND - 196), P(base))
    for k in range(3):
        c.drawRect(skia.Rect(x - 80 - k * 14, GROUND + k * 12, x + 80 + k * 14, GROUND + 12 + k * 12), P(mix('#6b6660', '#000000', 0.25 + k * 0.1)))
    c.drawCircle(x, GROUND - 230, 8, P('#fff1c6', 0.9 if mode != 'day' else 0.3))
    if mode != 'day':
        c.drawCircle(x, GROUND - 200, 110, P('#ffd98a', 0.12, blur=30))


def _pg_ground(c, mode):
    grass = {'day': '#58704a', 'dusk': '#2c3527', 'night': '#141912', 'dawn': '#3b4634'}[mode]
    side = {'day': '#8a8782', 'dusk': '#3a3a3e', 'night': '#1c1d22', 'dawn': '#5e5c5c'}[mode]
    road = {'day': '#4b4d52', 'dusk': '#1b1c21', 'night': '#0d0e11', 'dawn': '#2f3036'}[mode]
    c.drawRect(skia.Rect(0, GROUND + 36, PW, 800), P(grass))
    c.drawRect(skia.Rect(0, 800, PW, 850), P(side))
    c.drawRect(skia.Rect(0, 850, PW, H), P(road))
    for xx in range(0, PW, 220):
        c.drawRect(skia.Rect(xx, 975, xx + 110, 983), P('#b7a46a', 0.4 if mode != 'night' else 0.22))


def _pg_fence(c, mode, gate=False):
    colr = '#0b0b0d' if mode != 'day' else '#25262a'
    c.drawLine(0, 760, PW, 760, P(colr, stroke=6))
    c.drawLine(0, 800, PW, 800, P(colr, stroke=6))
    for xx in range(0, PW, 26):
        if gate and GATE_X - 100 < xx < GATE_X + 100:
            continue
        c.drawLine(xx, 700, xx, 806, P(colr, stroke=4))
        c.drawCircle(xx, 700, 4, P(colr))
    if gate:
        for gx in (GATE_X - 110, GATE_X + 110):
            c.drawRect(skia.Rect(gx - 10, 640, gx + 10, 810), P(colr))
        rrect(c, GATE_X - 120, 610, GATE_X + 120, 650, 6, P(colr))
        for xx in range(GATE_X - 96, GATE_X + 100, 22):
            c.drawLine(xx, 650, xx, 806, P(colr, stroke=5))
        rrect(c, GATE_X + 70, 690, GATE_X + 100, 740, 4, P('#2a3240'))
        c.drawCircle(GATE_X + 85, 705, 5, P('#56e08a', 0.9))


def pg_bg(mode, gate=False):
    def f(c):
        _sky(c, mode, PW)
        _skyline(c, mode, PW)
        for i, (x0, w_) in enumerate(BLDGS):
            _pg_building(c, x0, w_, mode, i + 4)
        for x in (300, YOUR_DOOR, VON_DOOR, 2650, 2950):
            _pg_entry(c, x, mode)
        _pg_ground(c, mode)
        # King Drive street sign
        c.drawRect(skia.Rect(1880, 560, 1888, 850), P('#4a4f58'))
        rrect(c, 1800, 540, 1990, 580, 4, P('#2f6a3a'))
        text(c, 'S KING DR', 1895, 570, 26, 'black', '#ffffff', 0.95)
        _pg_fence(c, mode, gate)
    return cached(('pg', mode, gate), f, w=PW, h=H)


def block(c, t, mode='day', pan=0.0, mode2=None, mix_k=0.0, gate=False):
    pan = clamp(pan, 0, PW - W)
    draw_img(c, pg_bg(mode, gate), -pan, 0)
    if mode2 is not None and mix_k > 0:
        draw_img(c, pg_bg(mode2, gate), -pan, 0, alpha=mix_k)


def squad(c, x, y, s, t, a=1.0):
    car(c, x, y, s, color='#1d2433', police=a, t=t, lights=0.6)


def flashes(c, t, seed, region, rate=2.0, a=1.0):
    rnd = random.Random(seed + int(t * rate))
    if rnd.random() < 0.7:
        x = rnd.uniform(region[0], region[2])
        y = rnd.uniform(region[1], region[3])
        c.drawCircle(x, y, 26, P('#ffffff', 0.85 * a))
        c.drawCircle(x, y, 120, P('#ffffff', 0.18 * a, blur=40))


def phone_up(c, x, y, s=1.0, a=1.0):
    rrect(c, x - 14 * s, y - 26 * s, x + 14 * s, y + 26 * s, 5 * s, P('#0b0c10', a))
    rrect(c, x - 11 * s, y - 22 * s, x + 11 * s, y + 20 * s, 3 * s, P('#9fc4ff', 0.75 * a))


# ---------- the wall: your apartment (left) and theirs (right), cut away ----------
def duplex_bg(mode='night', right='dark'):
    def f(c):
        L = interior(('dl', mode), wall='#3a3034' if mode != 'day' else '#5a4c4a', floor_='#1d1714', window=(160, 250, 420, 520, '#0d1220' if mode != 'day' else '#7f93a8'), seed=5)
        draw_img(c, L, 0, 0)
        c.save()
        c.clipRect(skia.Rect(990, 0, W, H))
        R = interior(('dr', mode, right), wall='#262a33' if right != 'warm' else '#3e3532', floor_='#121318', window=(1520, 250, 1780, 520, '#0d1220' if mode != 'day' else '#7f93a8'), seed=8)
        draw_img(c, R, 0, 0)
        c.restore()
        c.drawRect(skia.Rect(930, 0, 990, H), P('#4a3d36'))
        for yy in range(0, H, 28):
            off = 0 if (yy // 28) % 2 else 20
            c.drawLine(930, yy, 990, yy, P('#2a211d', stroke=3))
            c.drawLine(930 + off + 10, yy, 930 + off + 10, yy + 28, P('#2a211d', stroke=2))
        c.drawRect(skia.Rect(926, 0, 934, H), P('#000000', 0.35))
        c.drawRect(skia.Rect(986, 0, 994, H), P('#000000', 0.35))
        # your side: couch; their side: a small table
        rrect(c, 380, 640, 820, 770, 26, P('#4b3f5a'))
        rrect(c, 360, 600, 420, 770, 20, P('#433852'))
        rrect(c, 780, 600, 840, 770, 20, P('#433852'))
        table(c, 1300, 1600, 680)
    return cached(('duplex', mode, right), f)


def duplex(c, t, mode='night', right='dark', tv=0.0, lamp=1.0):
    draw_img(c, duplex_bg(mode, right), 0, 0)
    if lamp > 0:
        c.drawRect(skia.Rect(0, 0, 930, H), P(shader=rad(560, 380, 700, [('#ffcf7a', 0.16 * lamp), ('#ffcf7a', 0)])))
    if tv > 0:
        fl = 0.8 + 0.2 * noise1(t * 6, 3)
        rrect(c, 1700, 520, 1880, 640, 6, P('#0a0b0f'))
        rrect(c, 1712, 532, 1868, 628, 4, P('#7fb0ff', 0.75 * tv * fl))
        c.drawRect(skia.Rect(990, 0, W, H), P(shader=rad(1790, 580, 700, [('#7fb0ff', 0.20 * tv * fl), ('#7fb0ff', 0)])))
    if right == 'dark':
        c.drawRect(skia.Rect(990, 0, W, H), P('#000000', 0.35))


def sound_waves(c, x, y, st, color='#ffffff', a=1.0, n=3, flip=False):
    for k in range(n):
        ph = (st * 1.2 + k / n) % 1.0
        r = 30 + ph * 140
        p = skia.Path()
        ang0 = -40 if not flip else 140
        p.addArc(skia.Rect(x - r, y - r, x + r, y + r), ang0, 80)
        c.drawPath(p, P(color, a * (1 - ph) * 0.8, stroke=6))


# ---------- cards ----------
def dark_card(c, tint='#22141a', x=960, y=480):
    fill(c, '#07080b')
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(x, y, 950, [(tint, 0.85), ('#07080b', 0)])))


def big_number(c, st, num, sub, color=None, sub2=None, y=520, size=300):
    dark_card(c)
    k = back(st / 0.45)
    c.save()
    c.translate(960, y)
    c.scale(k, k)
    text(c, num, 0, 0, fit(num, size, 1600), 'anton', color or RED, 1, shadow=0.5)
    c.restore()
    headline(c, sub, 960, y + 120, 56, '#ffffff', clamp((st - 0.3) / 0.4), 'black')
    if sub2:
        headline(c, sub2, 960, y + 200, 40, DIM, clamp((st - 0.6) / 0.4), 'bold')


def quote_card(c, st, lines, who, tint='#14202e'):
    dark_card(c, tint)
    k = eout(st / 0.5)
    text(c, '“', 300, 380, 320, 'anton', RED, k)
    y = 330
    for i, ln in enumerate(lines):
        kk = clamp((st - 0.15 - i * 0.25) / 0.4)
        headline(c, ln, 960, y + i * 96 + (1 - kk) * 20, 72, '#ffffff', kk, 'black', maxw=1400)
    text(c, who, 960, y + len(lines) * 96 + 60, 34, 'bold', DIM, clamp((st - 0.6) / 0.4))


def stamp_on(c, s, x, y, st, t0, size=110, color=None, rot=-8):
    if st < t0:
        return
    k = st - t0
    sc = lerp(1.8, 1.0, eout(k / 0.18))
    a = clamp(k / 0.12)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(sc, sc)
    w = tw(s, size, 'anton')
    rrect(c, -w / 2 - 30, -size * 0.95, w / 2 + 30, size * 0.3, 10, P(color or RED, a, stroke=10))
    text(c, s, 0, 0, size, 'anton', color or RED, a)
    c.restore()


def tv_set(c, x, y, s, st, head, sub='', t=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -330, -200, 330, 200, 16, P('#0b0c10'))
    rrect(c, -310, -182, 310, 182, 8, P('#16233a'))
    c.drawRect(skia.Rect(-310, 60, 310, 130), P(RED))
    text(c, 'BREAKING', -290, 108, 40, 'anton', '#ffffff', align='left')
    hs = fit(head, 40, 380, 'black')
    text(c, head, 60, 108, hs, 'black', '#ffffff')
    c.drawRect(skia.Rect(-310, 130, 310, 182), P('#0b0f18'))
    if sub:
        off = (st * 160) % 900
        text(c, sub, 300 - off, 166, 30, 'bold', '#d9dde6', align='left')
    # anchor silhouette
    person(c, 0, 60, 230, body='#2c3446', band=False)
    c.restore()


def phone_alerts(c, st, t, items, x=960, y=470, s=1.25, buzz=True, clock='6:00'):
    c.save()
    bx = (math.sin(t * 70) * 5 if buzz and (t * 2) % 1.4 < 0.5 else 0)
    phone_big(c, x + bx, y, s)
    clip_screen(c)
    c.drawRect(skia.Rect(-138, -288, 138, 288), P(shader=lin(0, -288, 0, 288, ['#1b2233', '#0b0e16'])))
    text(c, clock, 0, -170, 90, 'anton', '#ffffff', 0.95)
    for i, it in enumerate(items):
        k = back((st - 0.2 - i * 0.35) / 0.35)
        if k <= 0:
            continue
        yy = -90 + i * 92
        c.save()
        c.translate(0, yy)
        c.scale(k, k)
        rrect(c, -126, -36, 126, 40, 14, P('#e9ecf2', 0.92))
        c.drawCircle(-98, 2, 16, P(RED))
        text(c, it, -74, 12, fit(it, 24, 190, 'bold'), 'bold', '#14161c', align='left')
        c.restore()
    c.restore()


def map_route(c, st, t, labels=('CHICAGO', 'ATLANTA'), pin_text=None, color=None):
    fill(c, '#070a10')
    # a stylised eastern-US outline: just a soft land blob and state-ish grid
    land = skia.Path()
    land.addPoly([(380, 120), (1500, 100), (1620, 300), (1560, 620), (1300, 880), (1140, 860), (900, 760), (600, 700), (360, 520)], True)
    c.drawPath(land, P('#121a26'))
    c.drawPath(land, P('#26344a', stroke=3))
    for xx in range(400, 1600, 120):
        c.drawLine(xx, 100, xx, 880, P('#1a2433', 0.6, stroke=2))
    a = (820, 260)
    b = (1220, 700)
    k = eout(st / 1.0)
    p = skia.Path()
    p.moveTo(*a)
    mx, my = lerp(a[0], b[0], 0.5) + 120, lerp(a[1], b[1], 0.5) - 120
    n = 40
    for i in range(1, int(n * k) + 1):
        u = i / n
        x = (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * mx + u * u * b[0]
        y = (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * my + u * u * b[1]
        p.lineTo(x, y)
    c.drawPath(p, P(color or RED, 0.9, stroke=7))
    for (pt, lab) in ((a, labels[0]), (b, labels[1])):
        c.drawCircle(pt[0], pt[1], 16, P('#ffffff'))
        c.drawCircle(pt[0], pt[1], 40 + 8 * math.sin(t * 4), P('#ffffff', 0.25, stroke=3))
        text(c, lab, pt[0] - 30, pt[1] + 8, 40, 'anton', '#ffffff', align='right')
    if pin_text:
        kk = back((st - 0.9) / 0.4)
        if kk > 0:
            c.save()
            c.translate(b[0] + 40, b[1] - 120)
            c.scale(kk, kk)
            w = tw(pin_text, 40, 'black')
            rrect(c, 0, -46, w + 48, 18, 14, P(RED))
            text(c, pin_text, 24, 0, 40, 'black', '#ffffff', align='left')
            c.restore()


def police_file(c, st, t, show_name=0.0, show_wit=0.0, stamp=None, t_stamp=0.0, slide=1.0):
    dark_card(c, '#1a1a14')
    c.save()
    c.translate(960, 470 + (1 - eout(slide)) * 500)
    c.rotate(-2)
    rrect(c, -520, -360, 520, 380, 10, P('#c9b98f'))
    rrect(c, -540, -390, -260, -340, 8, P('#b9a97f'))
    rrect(c, -480, -320, 480, 360, 4, P('#efe9dc'))
    text(c, 'CHICAGO POLICE DEPARTMENT', -440, -250, 34, 'black', '#2b2a26', align='left')
    text(c, 'CASE REPORT  -  2014', -440, -205, 28, 'bold', '#5a564c', align='left')
    rnd = random.Random(3)
    for i in range(9):
        y = -140 + i * 52
        w = rnd.uniform(500, 860)
        if i == 2:
            c.drawRect(skia.Rect(-440, y - 26, -440 + 860, y + 10), P('#ffe36a', 0.75 * show_name))
            text(c, 'NAMED:  BENNETT, DAYVON', -430, y, 34, 'black', '#14161c', clamp(show_name * 2), align='left')
        elif i in (4, 5):
            c.drawRect(skia.Rect(-440, y - 26, -440 + w, y + 10), P('#0d0d0f'))
            if i == 4 and show_wit > 0:
                c.drawRect(skia.Rect(-440, y - 26, -440 + 860, y + 10), P('#ffe36a', 0.75 * show_wit))
                text(c, 'WITNESSES NAMED HIM', -430, y, 34, 'black', '#14161c', show_wit, align='left')
        else:
            c.drawRect(skia.Rect(-440, y - 20, -440 + w, y + 4), P('#9a958a', 0.6))
    c.restore()
    if stamp:
        stamp_on(c, stamp, 1180, 700, st, t_stamp, 96)


def chart_list(c, st, title, entries, hi, move=None):
    """a top-10 style list; `hi` = highlighted entry text; move=(from_rank, to_rank) animates it climbing."""
    dark_card(c, '#14202e')
    text(c, title, 960, 150, 70, 'anton', '#ffffff', eout(st / 0.4))
    rank = None
    if move:
        rank = lerp(move[0], move[1], eout((st - 0.5) / 1.4))
    for i in range(8):
        y = 230 + i * 78
        k = clamp((st - 0.1 - i * 0.05) / 0.3)
        rrect(c, 520, y, 1400, y + 64, 10, P('#151a24', k))
        text(c, str(i + 1), 570, y + 46, 40, 'anton', DIM, k)
        rnd = random.Random(i + 11)
        c.drawRect(skia.Rect(640, y + 24, 640 + rnd.uniform(300, 600), y + 40), P('#2a3242', k))
    if rank is not None:
        y = 230 + (rank - 1) * 78
        rrect(c, 510, y - 6, 1410, y + 70, 12, P(RED))
        text(c, str(int(round(rank))), 570, y + 46, 44, 'anton', '#ffffff')
        text(c, hi, 640, y + 46, fit(hi, 40, 740, 'black'), 'black', '#ffffff', align='left')


def bars_compare(c, st, items, title, maxv):
    dark_card(c, '#1d1012')
    text(c, title, 960, 170, 64, 'anton', '#ffffff', eout(st / 0.4))
    n = len(items)
    for i, (lab, v, colr) in enumerate(items):
        x = 960 + (i - (n - 1) / 2) * 360 - 100
        k = eout((st - 0.3 - i * 0.7) / 0.9)
        bar_v(c, x, 800, 200, 440, v / maxv * k, colr)
        text(c, '%d' % round(v * k), x + 100, 800 - 440 * v / maxv * k - 24, 80, 'anton', '#ffffff', clamp(k * 3))
        text(c, lab, x + 100, 860, 44, 'anton', DIM)


def choice_cards(c, st, labels, subs, active=-1, y=520, stamp_no=None):
    for i, (lab, sub) in enumerate(zip(labels, subs)):
        x = 620 + i * 680
        k = back((st - 0.1 - i * 0.25) / 0.4)
        if k <= 0:
            continue
        c.save()
        c.translate(x, y)
        c.scale(k, k)
        on = i == active
        rrect(c, -280, -200, 280, 200, 30, P(RED if on else '#15171d'))
        rrect(c, -280, -200, 280, 200, 30, P('#ffffff' if on else RED, stroke=5))
        text(c, lab, 0, 30, 170, 'anton', '#ffffff')
        for j, ln in enumerate(wrap(sub, 32, 480, 'bold')):
            text(c, ln, 0, 110 + j * 38, 32, 'bold', '#d7dce6')
        c.restore()


def mural_wall(c, t, st, paint=1.0, gone=0.0, crowd=0.0, mode='day'):
    vgrad(c, ['#7d8fa3', '#b3bcc2'] if mode == 'day' else ['#1b2232', '#3d3a46'], y1=760)
    c.drawRect(skia.Rect(0, 760, W, H), P('#77746f' if mode == 'day' else '#2e2d31'))
    c.drawRect(skia.Rect(0, 760, W, 790), P('#000000', 0.18))
    c.drawRect(skia.Rect(260, 150, 1660, 800), P('#8a7a6a' if mode == 'day' else '#4a4038'))
    for yy in range(160, 800, 26):
        c.drawLine(260, yy, 1660, yy, P('#000000', 0.06, stroke=1.5))
    rrect(c, 300, 690, 1620, 790, 4, P('#2a2d33'))
    text(c, 'SUPERMARKET', 960, 760, 64, 'anton', '#d9c9a0')
    c.save()
    c.clipRect(skia.Rect(300, 190, 300 + 1320 * paint, 670))
    c.drawRect(skia.Rect(300, 190, 1620, 670), P(shader=lin(300, 0, 1620, 0, ['#2f2140', '#7a2a2a', '#2a3550'])))
    # crown + words; no portrait
    cr = skia.Path()
    cr.addPoly([(760, 470), (780, 300), (860, 390), (960, 260), (1060, 390), (1140, 300), (1160, 470)], True)
    c.drawPath(cr, P('#e8c45a'))
    for x in (780, 960, 1140):
        c.drawCircle(x, 300 if x != 960 else 260, 16, P('#ffffff'))
    text(c, 'KING VON', 960, 600, 120, 'anton', '#ffffff', 1, shadow=0.4)
    text(c, 'O BLOCK', 960, 650, 40, 'black', '#e8c45a')
    c.restore()
    if gone > 0:
        c.drawRect(skia.Rect(300, 190, 300 + 1320 * gone, 670), P('#77706a'))
        if gone < 1:
            x = 300 + 1320 * gone
            c.drawRect(skia.Rect(x - 20, 180, x + 20, 680), P('#8a837c'))
    if crowd > 0:
        for i in range(9):
            x = 380 + i * 150
            k = clamp(crowd * 3 - i * 0.25)
            if k > 0:
                other(c, x, 880, 230, body=['#4a5468', '#6a5048', '#3f5a4a', '#5a4a6a'][i % 4], alpha=k,
                      pose=dict(rarm=150, rarm2=165) if i % 3 == 0 else None, flip=i % 2 == 0)
                if i % 3 == 0:
                    phone_up(c, x + 40, 880 - 230 * 0.98, 1.4, k)
        flashes(c, t, 4, (400, 500, 1500, 700), 2.5, crowd)


def notebook(c, x, y, s, st, lines=4):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -180, -130, 180, 130, 8, P('#efe9dc'))
    c.drawLine(0, -130, 0, 130, P('#bcb4a2', stroke=4))
    for i in range(lines):
        k = clamp(st * 1.2 - i * 0.3)
        yy = -80 + i * 44
        c.drawLine(-160, yy, -160 + 140 * k, yy, P('#2b3f66', stroke=4))
        c.drawLine(20, yy, 20 + 140 * clamp(k - 0.5) * 2, yy, P('#2b3f66', stroke=4))
    c.restore()


def beat_pads(c, x, y, s, st, t):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -220, -150, 220, 150, 18, P('#15171d'))
    for r in range(4):
        for q in range(4):
            on = int(t * 4) % 16 == r * 4 + q or (r + q + int(t * 2)) % 7 == 0
            rrect(c, -190 + q * 96, -120 + r * 66, -110 + q * 96, -66 + r * 66, 8, P(RED if on else '#2a2e38'))
    c.restore()


def paper_pile(c, st, n_max=80):
    dark_card(c, '#1a1a14')
    n = int(clamp(st / 2.4) * n_max)
    rnd = random.Random(8)
    for i in range(n):
        x = 960 + rnd.uniform(-420, 420)
        y = 760 - (i // 10) * 6 + rnd.uniform(-180, 40)
        c.save()
        c.translate(x, y)
        c.rotate(rnd.uniform(-25, 25))
        rrect(c, -90, -120, 90, 120, 3, P('#e9e3d6'))
        for k in range(6):
            c.drawLine(-70, -90 + k * 30, 60 - (k % 3) * 30, -90 + k * 30, P('#6a6a7a', stroke=3))
        c.restore()
    label = '50 SHEETS' if n < 60 else '80 SHEETS'
    text(c, label, 960, 250, 120, 'anton', '#ffffff', clamp(st / 0.4), shadow=0.6)
    text(c, 'OF SONGS', 960, 330, 52, 'black', WARM, clamp((st - 0.3) / 0.4), shadow=0.6)


def album_square(c, x, y, s, a=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -200, -200, 200, 200, 6, P('#1b1d24', a))
    c.drawRect(skia.Rect(-200, 40, 200, 200), P('#2a211d', a))
    for i in range(5):
        c.drawRect(skia.Rect(-180 + i * 76, -40 - (i % 2) * 40, -120 + i * 76, 40), P('#3a2c26', a))
    text(c, "WELCOME TO", 0, -120, 40, 'black', '#ffffff', a)
    text(c, "O'BLOCK", 0, -50, 90, 'anton', RED, a)
    c.restore()


# ======================= OPEN =======================
def scene_open(C):
    def Phone(c, t, st):
        fill(c, '#05060a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 480, 700, [('#1b2840', 0.6), ('#05060a', 0)])))
        phone_alerts(c, st, t, ['NOV 6, 2020', '12 MISSED MESSAGES', 'CALL: DRE'], clock='6:00')
        grain(c, t)

    def Door(c, t, st):
        fill(c, '#06070a')
        c.save()
        cam(c, 960, 560, 1.0 + 0.04 * st)
        rrect(c, 1180, 160, 1520, 800, 4, P('#e8c88a', 0.85))
        c.drawRect(skia.Rect(1100, 760, 1700, 900), P(shader=lin(0, 760, 0, 900, [('#e8c88a', 0.35), ('#e8c88a', 0)])))
        tint_begin(c, '#050507')
        dre(c, 1350, 800, 420, pose=dict(rarm=40, rarm2=60))
        c.restore()
        phone_up(c, 1385, 600, 1.6)
        rrect(c, 260, 700, 900, 820, 18, P('#2a2f3d'))
        rrect(c, 260, 650, 330, 820, 14, P('#232836'))
        you(c, 560, 760, 330, pose=POSE_SIT, flip=True)
        c.restore()
        grain(c, t)

    def Wall(c, t, st):
        c.save()
        cam(c, 960, 500, 1.0 + 0.08 * st)
        duplex(c, t, 'night', 'dark', lamp=0.4)
        you(c, 700, 780, 300, flip=False)
        c.restore()
        k = clamp((st - 0.6) / 0.5)
        text(c, 'GONE', 1450, 480, 160, 'anton', RED, k, shadow=0.5)
        vignette(c, 0.6)
        grain(c, t)

    def Name(c, t, st):
        c.save()
        cam(c, 1100, 600, 1.08 + 0.03 * st)
        block(c, t, 'dawn', pan=500)
        c.restore()
        fill(c, '#000000', 0.45)
        k = back(st / 0.45)
        c.save()
        c.translate(960, 470)
        c.scale(k, k)
        text(c, 'KING VON', 0, 0, 230, 'anton', '#ffffff', 1, shadow=0.6)
        c.restore()
        text(c, 'YOUR NEXT-DOOR NEIGHBOR', 960, 580, 48, 'black', WARM, clamp((st - 0.4) / 0.4))
        grain(c, t)

    def Montage(c, t, st):
        c.save()
        pan = 1500 + 40 * st
        cam(c, 960, 640, 1.12)
        block(c, t, 'night', pan=pan, gate=True)
        squad(c, GATE_X + 520 - pan, 930, 0.9, t)
        crew(c, 560, GROUND + 40, 230, n=5, t=t)
        c.restore()
        flashes(c, t, 2, (200, 300, 1700, 700), 3.0)
        labs = ['CAMERAS', 'COPS', 'THE CREW']
        for i, lab in enumerate(labs):
            k = back((st - 0.2 - i * 0.45) / 0.35)
            if k > 0:
                pill(c, lab, 420 + i * 520, 230, 46, accent=RED, a=min(1, k))
        vignette(c, 0.55)
        grain(c, t)

    def Afternoon(c, t, st):
        c.save()
        cam(c, 960, 640, 1.05 + 0.04 * st)
        block(c, t, 'day', pan=1400, gate=True)
        for i in range(3):
            suv(c, 900 + i * 380 - 60 * st, 960, 0.8, lights=0.0)
        dre(c, 330, GROUND + 50, 210)
        c.restore()
        headline(c, 'ONE AFTERNOON', 960, 250, 90, '#ffffff', eout(st / 0.4))
        vignette(c, 0.45)
        grain(c, t)

    def Rewind(c, t, st):
        dark_card(c, '#14202e')
        yrs = ['2020', '2019', '2018', '2017']
        i = min(3, int(st / 0.38))
        jitter = math.sin(t * 60) * 6 if i < 3 else 0
        text(c, yrs[i], 960 + jitter, 600, 320, 'anton', '#ffffff' if i < 3 else RED, 1, shadow=0.5)
        for k in range(14):
            y = (k * 80 + st * 900) % 1080
            c.drawRect(skia.Rect(0, y, W, y + 3), P('#ffffff', 0.05))
        p = skia.Path()
        p.addPoly([(760, 220), (860, 160), (860, 280)], True)
        c.drawPath(p, P('#ffffff', 0.8))
        p2 = skia.Path()
        p2.addPoly([(860, 220), (960, 160), (960, 280)], True)
        c.drawPath(p2, P('#ffffff', 0.8))
        grain(c, t)

    def Title(c, t, st):
        c.save()
        cam(c, 960, 540, 1.0 + 0.02 * st)
        block(c, t, 'night', pan=600)
        c.restore()
        fill(c, '#050507', 0.72)
        a1 = eout(st / 0.5)
        text(c, 'WHAT IF YOU LIVED', 960, 300 + (1 - a1) * 30, 80, 'black', '#ffffff', a1, shadow=0.4)
        text(c, 'NEXT DOOR TO', 960, 390 + (1 - a1) * 30, 80, 'black', '#ffffff', a1, shadow=0.4)
        sc = lerp(1.25, 1.0, eout((st - 0.25) / 0.45))
        a2 = clamp((st - 0.25) / 0.25)
        c.save()
        c.translate(960, 600)
        c.scale(sc, sc)
        text(c, 'KING VON?', 0, 0, 210, 'anton', RED, a2, shadow=0.6)
        c.restore()
        for i, yr in enumerate(['2017', '2018', '2019', '2020']):
            on = st > 0.9 + i * 0.25
            x0 = 960 - 1.5 * 200 + i * 200
            text(c, yr, x0, 780, 44, 'anton', RED if on else '#ffffff', 1.0 if on else 0.25)

    shots = [(0, Phone), (C.cut(1), Door), (C.cut(2), Wall), (C.cut(3), Name), (C.cut(4), Montage), (C.cut(5), Afternoon),
             (C.cut(6), Rewind), (C.cut(7), Title)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C1: DEC 2017 - HOME =======================
def scene_c1(C):
    def Wall(c, t, st):
        c.save()
        cam(c, 960, 560, 1.0 + 0.03 * st)
        duplex(c, t, 'night', 'warm', tv=0.3)
        you(c, 560, 780, 290)
        dre(c, 860, 780, 220, pose=dict(larm=150, larm2=170), flip=True)
        k = clamp((st - 0.4) / 0.6)
        vmom(c, 1360, 780, 280, pose=dict(larm=-130, larm2=-160, rarm=130, rarm2=160))
        von(c, 1700 - 200 * k, 780, 300, alpha=k, back=True, flip=True)
        c.restore()
        sound_waves(c, 1000, 380, st, WARM, 0.8, flip=True)
        vignette(c, 0.5)
        grain(c, t)

    def Jail(c, t, st):
        dark_card(c, '#1a1a1f')
        for xx in range(320, 1700, 110):
            c.drawRect(skia.Rect(xx, 120, xx + 22, 820), P('#3a3e48'))
        c.drawRect(skia.Rect(300, 120, 1720, 150), P('#3a3e48'))
        c.drawRect(skia.Rect(300, 790, 1720, 820), P('#3a3e48'))
        days = int(clamp(st / 1.8) * 1200)
        text(c, '%d DAYS' % days if days < 1200 else '3+ YEARS', 960, 470, 170, 'anton', '#ffffff', 1, shadow=0.7)
        text(c, 'COOK COUNTY JAIL, 2014 - 2017', 960, 560, 44, 'black', DIM, clamp(st / 0.5))

    def Verdict(c, t, st):
        dark_card(c, '#1a1a1f')
        text(c, 'THE CHARGE: MURDER', 960, 300, 80, 'anton', '#ffffff', eout(st / 0.4))
        stamp_on(c, 'NOT GUILTY', 960, 600, st, C.ld[2] * 0.45, 170, '#e8e3d8', rot=-6)
        text(c, 'JURY VERDICT, DECEMBER 2017', 960, 760, 34, 'bold', DIM, clamp((st - 1.0) / 0.4))

    def Name(c, t, st):
        c.save()
        cam(c, VON_DOOR - 500 + 260, 600, 1.3 + 0.04 * st)
        block(c, t, 'dusk', pan=VON_DOOR - 500)
        von(c, 500 + 40, GROUND + 40, 250, back=True)
        c.restore()
        k = back(st / 0.4)
        nm = 'DAYVON BENNETT' if st < C.ld[3] * 0.55 else 'VON'
        if k > 0:
            pill(c, nm, 760, 300, 54, accent=RED, a=min(1, k))
        vignette(c, 0.5)
        grain(c, t)

    def Block(c, t, st):
        pan = 200 + 260 * st
        c.save()
        cam(c, 960, 600, 1.0)
        block(c, t, 'day', pan=pan, gate=True)
        other(c, 600 + 40 * st, GROUND + 50, 200, body='#5a4a6a', pose=pose_walk(st))
        other(c, 1300 - 30 * st, GROUND + 50, 120, body='#6a5048', kid=True, pose=pose_walk(st, 2), flip=True)
        c.restore()
        k = eout(st / 0.5)
        text(c, 'PARKWAY GARDENS', 960, 210, 110, 'anton', '#ffffff', k, shadow=0.6)
        text(c, "CHICAGO'S SOUTH SIDE", 960, 280, 44, 'black', WARM, k, shadow=0.6)
        if t > C.L(5):
            kk = clamp((t - C.L(5)) / 1.4)
            n = int(kk * 35)
            for i in range(35):
                x = 360 + (i % 18) * 70
                y = 350 + (i // 18) * 70
                if i < n:
                    rrect(c, x, y, x + 54, y + 54, 6, P(RED if i == n - 1 else '#e9e3d6', 0.95))
            text(c, '%d BUILDINGS' % n, 960, 560, 70, 'anton', '#ffffff', 1, shadow=0.6)
        grain(c, t)

    def Obama(c, t, st):
        c.save()
        cam(c, 960, 560, 1.06 + 0.03 * st)
        duplex(c, t, 'day', 'dark')
        mom(c, 600, 780, 300, pose=POSE_POINT, flip=False)
        c.restore()
        k = back(st / 0.4)
        if k > 0:
            pill(c, 'A FUTURE FIRST LADY LIVED HERE', 520, 200, 40, accent=RED, a=min(1, k))
            pill(c, 'AS A TODDLER', 520, 270, 40, a=min(1, k))
        grain(c, t)

    def Ear(c, t, st):
        c.save()
        cam(c, 900, 520, 1.35 + 0.05 * st)
        duplex(c, t, 'night', 'warm', tv=0.5)
        dre(c, 870, 780, 230, pose=dict(rarm=120, rarm2=170), flip=True)
        c.restore()
        sound_waves(c, 960, 330, st, '#ffffff', 0.7, flip=True)
        pill(c, 'DRE, AGE 12', 560, 220, 46, accent=DRE, a=clamp(st / 0.3))
        vignette(c, 0.55)
        grain(c, t)

    def Papers(c, t, st):
        paper_pile(c, st)
        grain(c, t)

    def Whisper(c, t, st):
        c.save()
        cam(c, 930, 470, 1.6 + 0.06 * st)
        duplex(c, t, 'night', 'warm', tv=0.6)
        dre(c, 870, 780, 230, pose=dict(rarm=120, rarm2=170), flip=True)
        c.restore()
        k = back((st - 0.3) / 0.4)
        if k > 0:
            c.save()
            c.translate(1300, 330)
            c.scale(k, k)
            text(c, '?', 0, 80, 260, 'anton', RED, 1, shadow=0.5)
            c.restore()
        vignette(c, 0.6)
        grain(c, t)

    shots = [(0, Wall), (C.cut(1), Jail), (C.cut(2), Verdict), (C.cut(3), Name), (C.cut(4), Block), (C.cut(6), Obama),
             (C.cut(7), Ear), (C.cut(8), Papers), (C.cut(9), Whisper)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C2: DEC 2018 - CRAZY STORY =======================
def scene_c2(C):
    def Plays(c, t, st):
        c.save()
        cam(c, 700, 560, 1.15 + 0.03 * st)
        duplex(c, t, 'night', 'warm')
        dre(c, 600, 780, 230, pose=POSE_SIT)
        c.restore()
        sound_waves(c, 700, 520, st, DRE, 0.9)
        n = min(9, 1 + int(st / (C.ld[0] / 9)))
        text(c, 'PLAY  x%d' % n, 1450, 330, 110, 'anton', '#ffffff', 1, shadow=0.6)
        grain(c, t)

    def Track(c, t, st):
        dark_card(c, '#14202e')
        rrect(c, 360, 330, 1560, 650, 30, P('#121722'))
        text(c, 'CRAZY STORY', 960, 450, 130, 'anton', '#ffffff', eout(st / 0.4), shadow=0.4)
        for i in range(60):
            x = 420 + i * 18.5
            h = 20 + 80 * abs(noise1(i * 0.7 + t * 3, 5))
            on = i / 60 < (st / C.dur) * 3
            c.drawRect(skia.Rect(x, 560 - h / 2, x + 10, 560 + h / 2), P(RED if on else '#3a4050'))
        grain(c, t)

    def Confess(c, t, st):
        c.save()
        cam(c, 960, 560, 1.1)
        duplex(c, t, 'night', 'warm')
        you(c, 820, 780, 290, flip=True)
        c.restore()
        sound_waves(c, 980, 380, st, '#ffffff', 0.9, flip=True)
        k = back((st - 0.4) / 0.4)
        if k > 0:
            pill(c, 'LIKE HE IS RIGHT NEXT TO YOU', 520, 220, 40, accent=RED, a=min(1, k))
        vignette(c, 0.6)
        grain(c, t)

    def Strangers(c, t, st):
        c.save()
        pan = 600 + 50 * st
        cam(c, 960, 620, 1.06)
        block(c, t, 'day', pan=pan)
        for i in range(6):
            x = 400 + i * 220
            other(c, x, GROUND + 60 + (i % 2) * 18, 220, body=['#4a5468', '#6a5048', '#3f5a4a'][i % 3],
                  pose=dict(rarm=150, rarm2=170), flip=i % 2 == 0)
            phone_up(c, x + (40 if i % 2 else -40), GROUND + 60 - 230, 1.4)
        c.restore()
        flashes(c, t, 7, (300, 400, 1600, 700), 3)
        pill(c, 'BREAKOUT HIT', 960, 220, 52, accent=RED, a=clamp(st / 0.3))
        grain(c, t)

    def Crew(c, t, st):
        c.save()
        cam(c, VON_DOOR - 700 + 960, 620, 1.2 + 0.04 * st)
        block(c, t, 'dusk', pan=VON_DOOR - 700)
        n = min(6, 1 + int(st / 0.35))
        crew(c, 700, GROUND + 46, 240, n=n, t=t, sp=78)
        c.restore()
        k = clamp(st / 0.3)
        text(c, '%d' % n, 1600, 360, 220, 'anton', RED, k, shadow=0.6)
        text(c, 'ALWAYS WITH HIM', 1600, 440, 40, 'black', '#ffffff', k, shadow=0.6)
        vignette(c, 0.5)
        grain(c, t)

    def Checkpoint(c, t, st):
        c.save()
        cam(c, VON_DOOR - 700 + 700, 560, 1.5 + 0.03 * st)
        block(c, t, 'night', pan=VON_DOOR - 700)
        crew(c, 700, GROUND + 46, 240, n=5, t=t, sp=78, look=[True, False])
        c.restore()
        sweep = (st * 0.6) % 1
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=lin(0, 0, W, 0, [('#ff3b30', 0), ('#ff3b30', 0.12), ('#ff3b30', 0)], [max(0, sweep - 0.1), sweep, min(1, sweep + 0.1)])))
        pill(c, 'CHECKPOINT', 960, 220, 52, accent=RED, a=clamp(st / 0.3))
        vignette(c, 0.6)
        grain(c, t)

    def Walk(c, t, st):
        c.save()
        cam(c, 960, 600, 1.25)
        block(c, t, 'night', pan=VON_DOOR - 700)
        turn = st > 0.8
        crew(c, 1000, GROUND + 46, 240, n=5, t=t, sp=78, look=[not turn, False] if turn else [True, False])
        you(c, 300 + 160 * clamp(st / 2.0), GROUND + 52, 250, pose=pose_walk(st, 1.2))
        c.restore()
        if turn:
            for i in range(5):
                x = 1000 + (i - 2) * 78 + 10 * math.sin(i * 2.1)
                c.drawLine(x * 1.25 - 960 * 0.25, 560, (300 + 160 * clamp(st / 2.0)) * 1.25 - 960 * 0.25, 560, P(RED, 0.25 * clamp((st - 0.8) * 2), stroke=3))
        vignette(c, 0.6)
        grain(c, t)

    def Nod(c, t, st):
        c.save()
        cam(c, 960, 520, 1.6)
        block(c, t, 'dawn', pan=VON_DOOR - 700)
        nod = 6 * math.sin(clamp(st / 0.6) * math.pi)
        crew_man(c, 960, GROUND + 46, 260, t=t, flip=True, pose=None)
        c.restore()
        c.save()
        c.translate(960, 300)
        c.rotate(nod)
        c.restore()
        pill(c, 'NAME: ?', 1300, 260, 46, accent=RED, a=clamp((st - 0.6) / 0.3))
        vignette(c, 0.55)
        grain(c, t)

    def Rule(c, t, st):
        c.save()
        cam(c, 960, 560, 1.08)
        duplex(c, t, 'night', 'warm')
        mom(c, 560, 780, 300, pose=POSE_POINT)
        dre(c, 800, 780, 220, flip=True)
        c.restore()
        k = back(st / 0.4)
        if k > 0:
            pill(c, 'NOBODY HANGS IN THAT HALLWAY', 960, 220, 46, accent=RED, a=min(1, k))
        grain(c, t)

    def Breaks(c, t, st):
        c.save()
        cam(c, 960, 600, 1.2)
        block(c, t, 'night', pan=VON_DOOR - 700)
        crew(c, 900, GROUND + 46, 240, n=4, t=t, sp=78)
        dre(c, 1300 - 120 * clamp(st / 1.2), GROUND + 52, 180, pose=pose_walk(st, 1.8), flip=True)
        c.restore()
        stamp_on(c, 'WEEK 1', 1460, 300, st, 0.6, 100)
        vignette(c, 0.6)
        grain(c, t)

    shots = [(0, Plays), (C.cut(1), Track), (C.cut(2), Confess), (C.cut(3), Strangers), (C.cut(4), Crew),
             (C.cut(5), Checkpoint), (C.cut(6), Walk), (C.cut(7), Nod), (C.cut(8), Rule), (C.cut(9), Breaks)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C3: MAY 2019 - THE ARREST =======================
def scene_c3(C):
    def TV(c, t, st):
        c.save()
        cam(c, 960, 520, 1.0 + 0.04 * st)
        duplex(c, t, 'day', 'dark')
        tv_set(c, 600, 380, 0.75, st, 'CHICAGO RAPPER ARRESTED IN ATLANTA', 'ROBBERY AND SHOOTING CASE  -  BOND HEARING  -', t)
        mom(c, 300, 780, 290, pose=POSE_REACH, flip=True)
        c.restore()
        grain(c, t)

    def Map(c, t, st):
        map_route(c, st, t, pin_text='FEB 2019: ROBBERY + SHOOTING')
        grain(c, t)

    def Bond(c, t, st):
        dark_card(c, '#14201a')
        v = int(clamp(st / 1.2) * 300000)
        text(c, '$%s' % format(v, ','), 960, 480, 220, 'anton', '#ffffff', 1, shadow=0.6)
        text(c, 'BOND', 960, 230, 70, 'black', DIM, eout(st / 0.4))
        stamp_on(c, 'OUT', 960, 720, st, 1.4, 130, '#56e08a')

    def DA(c, t, st):
        quote_card(c, st, ['IF HE HAD NOT DIED,', 'HE WOULD HAVE BEEN', 'INDICTED.'], 'FULTON COUNTY DA\'S OFFICE, 2022 (PARAPHRASED)', '#1d1012')

    def Silent(c, t, st):
        c.save()
        pan = 900 + 30 * st
        cam(c, 960, 620, 1.1)
        block(c, t, 'dusk', pan=pan)
        for i in range(4):
            other(c, 300 + i * 360 + 20 * st * (1 if i % 2 else -1), GROUND + 56, 230, body=['#4a5468', '#6a5048', '#3f5a4a', '#5a4a6a'][i],
                  pose=pose_walk(st + i, 1.2), flip=i % 2 == 0)
        c.restore()
        pill(c, 'NOT OUT LOUD', 960, 230, 50, accent=RED, a=clamp((st - 0.5) / 0.3))
        vignette(c, 0.5)
        grain(c, t)

    def Life(c, t, st):
        c.save()
        cam(c, 960, 620, 1.04)
        block(c, t, 'day', pan=2200 - 40 * st)
        bus(c, 1300 + 90 * st, 930, 0.7)
        mom(c, 500, GROUND + 56, 260, pose=pose_walk(st))
        other(c, 600, GROUND + 56, 130, kid=True, body='#3f5a7a', pose=pose_walk(st, 2))
        other(c, 900, GROUND + 56, 250, body='#5a6a4a', pose=pose_walk(st + 0.5))
        c.restore()
        labs = ['DOUBLE SHIFTS', 'THE BUS', 'RAISING KIDS']
        for i, lab in enumerate(labs):
            k = back((st - 0.2 - i * 0.5) / 0.35)
            if k > 0:
                pill(c, lab, 420 + i * 540, 230, 42, a=min(1, k))
        grain(c, t)

    def Nick(c, t, st):
        c.save()
        cam(c, 960, 560, 1.0 + 0.05 * st)
        block(c, t, 'night', pan=800)
        c.restore()
        fill(c, '#000000', 0.5)
        k = back(st / 0.4)
        c.save()
        c.translate(960, 520)
        c.scale(k, k)
        text(c, 'O BLOCK', 0, 0, 280, 'anton', '#ffffff', 1, shadow=0.6)
        c.restore()
        grain(c, t)

    def Guess(c, t, st):
        guess_card(c, st, 'SINCE 2010, WHERE DOES IT RANK', 'FOR SHOOTINGS IN CHICAGO?')

    def First(c, t, st):
        big_number(c, st, '#1', 'OF EVERY BLOCK IN CHICAGO', sub2='MOST PEOPLE SHOT SINCE 2010', size=420)

    def MapDot(c, t, st):
        draw_img(c, city_grid_bg(), 0, 0)
        rnd = random.Random(4)
        for i in range(140):
            x, y = rnd.uniform(80, 1840), rnd.uniform(80, 860)
            c.drawCircle(x, y, 5, P(RED, 0.35))
        k = eout(st / 0.8)
        c.drawCircle(980, 500, 30 + 40 * k, P(RED, 0.9))
        c.drawCircle(980, 500, 120 + 60 * math.sin(t * 4), P(RED, 0.25, stroke=6))
        pill(c, 'YOUR BLOCK', 980, 380, 46, accent=RED, a=k)
        grain(c, t)

    def Ask(c, t, st):
        c.save()
        cam(c, 760, 560, 1.25 + 0.04 * st)
        duplex(c, t, 'night', 'warm')
        you(c, 520, 780, 290, flip=False)
        dre(c, 760, 780, 220, flip=True, pose=dict(rarm=120, rarm2=140))
        c.restore()
        k = back((st - 0.3) / 0.4)
        if k > 0:
            pill(c, 'WOULD HE PUT ME IN A VIDEO?', 960, 220, 46, accent=DRE, a=min(1, k))
        vignette(c, 0.55)
        grain(c, t)

    shots = [(0, TV), (C.cut(1), Map), (C.cut(2), Bond), (C.cut(3), DA), (C.cut(4), Silent), (C.cut(5), Life),
             (C.cut(6), Nick), (C.cut(7), Guess), (C.cut(8), First), (C.cut(9), MapDot), (C.cut(10), Ask)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C4: FEB 2020 - THE O =======================
def scene_c4(C):
    def Track(c, t, st):
        dark_card(c, '#14202e')
        rrect(c, 360, 330, 1560, 650, 30, P('#121722'))
        text(c, 'TOOK HER TO THE O', 960, 470, 110, 'anton', '#ffffff', eout(st / 0.4), shadow=0.4)
        for i in range(60):
            x = 420 + i * 18.5
            h = 20 + 80 * abs(noise1(i * 0.7 + t * 3, 9))
            c.drawRect(skia.Rect(x, 570 - h / 2, x + 10, 570 + h / 2), P(RED if i % 7 else '#ffffff'))
        grain(c, t)

    def Hot(c, t, st):
        big_number(c, st, 'HOT 100', 'HIS FIRST SOLO SONG ON THE CHART', color='#ffffff', sub2='BILLBOARD, FEBRUARY 2020', size=260)
        stamp_on(c, 'FIRST', 1500, 300, st, 0.7, 90)

    def Plates(c, t, st):
        c.save()
        cam(c, 960, 620, 1.08 + 0.03 * st)
        block(c, t, 'day', pan=GATE_X - 960, gate=True)
        car(c, 520 + 40 * st, 930, 0.8, color='#6a2a2a')
        car(c, 1460 - 30 * st, 930, 0.8, color='#2a4a6a')
        for x in (700, 1200):
            other(c, x, GROUND + 56, 220, body='#4a5468', pose=dict(rarm=150, rarm2=170))
            phone_up(c, x + 40, GROUND + 56 - 220, 1.4)
        c.restore()
        flashes(c, t, 9, (500, 400, 1400, 700), 2.5)
        pill(c, 'OUT-OF-STATE PLATES', 960, 220, 48, accent=RED, a=clamp(st / 0.3))
        grain(c, t)

    def Grows(c, t, st):
        c.save()
        cam(c, 960, 600, 1.1)
        block(c, t, 'dusk', pan=VON_DOOR - 900)
        n = 4 + int(clamp(st / 2.0) * 6)
        crew(c, 900, GROUND + 46, 230, n=n, t=t, sp=80)
        c.restore()
        text(c, '%d' % n, 1660, 360, 200, 'anton', RED, 1, shadow=0.6)
        vignette(c, 0.5)
        grain(c, t)

    def Squads(c, t, st):
        c.save()
        cam(c, 960, 640, 1.08 + 0.03 * st)
        block(c, t, 'night', pan=GATE_X - 960, gate=True)
        suv(c, 400, 930, 0.75, lights=1.0)
        squad(c, 1450, 930, 0.85, t)
        crew(c, 700, GROUND + 46, 220, n=5, t=t, sp=75)
        c.restore()
        labs = ['MORE CARS', 'MORE EYES', 'MORE SQUAD CARS']
        for i, lab in enumerate(labs):
            k = back((st - 0.1 - i * 0.6) / 0.35)
            if k > 0:
                pill(c, lab, 420 + i * 540, 350, 42, accent=RED if i == 2 else None, a=min(1, k))
        vignette(c, 0.55)
        grain(c, t)

    def Trash(c, t, st):
        c.save()
        cam(c, 760, 560, 1.15)
        duplex(c, t, 'night', 'warm')
        dre(c, 400, 780, 220, pose=dict(larm=20, larm2=10))
        rrect(c, 340, 700, 400, 780, 10, P('#0b0b0d'))
        mom(c, 760, 780, 300, pose=dict(rarm=90, rarm2=90), flip=True)
        c.restore()
        stamp_on(c, 'NOT AFTER DARK', 1400, 360, st, 0.5, 90)
        grain(c, t)

    def Moved(c, t, st):
        map_route(c, st, t, labels=('CHICAGO', 'ATLANTA'), pin_text='VON MOVES SOUTH', color='#e8c45a')
        grain(c, t)

    def Quote(c, t, st):
        quote_card(c, st, ['I LOVE ATLANTA BECAUSE', 'I CAN LIVE THERE', 'WITH NO PROBLEMS.'], 'KING VON, INTERVIEW (VIA NPR)')

    def Window(c, t, st):
        c.save()
        cam(c, 300, 400, 1.6 + 0.04 * st)
        duplex(c, t, 'dusk', 'dark')
        you(c, 300, 780, 290, back=True)
        c.restore()
        vignette(c, 0.55)
        grain(c, t)

    def Waits(c, t, st):
        c.save()
        cam(c, 960, 600, 1.15 + 0.03 * st)
        block(c, t, 'night', pan=VON_DOOR - 900)
        crew(c, 1100, GROUND + 46, 230, n=5, t=t, sp=78)
        c.restore()
        # Dre's lit window, upstairs
        wx, wy = 360, 360
        c.drawRect(skia.Rect(wx, wy, wx + 90, wy + 110), P('#e8c07a', 0.9))
        c.save()
        c.clipRect(skia.Rect(wx, wy, wx + 90, wy + 110))
        tint_begin(c, '#2a1a10')
        dre(c, wx + 45, wy + 170, 150, kid=None) if False else person(c, wx + 45, wy + 175, 150, kid=True, body=DRE, band=False)
        c.restore()
        c.restore()
        pill(c, 'DRE STILL WAITS', 760, 250, 44, accent=DRE, a=clamp((st - 0.4) / 0.3))
        vignette(c, 0.6)
        grain(c, t)

    shots = [(0, Track), (C.cut(1), Hot), (C.cut(2), Plates), (C.cut(3), Grows), (C.cut(4), Squads), (C.cut(5), Trash),
             (C.cut(6), Moved), (C.cut(7), Quote), (C.cut(8), Window), (C.cut(9), Waits)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C5: JUNE 2020 - THE SHOOT =======================
def scene_c5(C):
    def SUVs(c, t, st):
        c.save()
        cam(c, 960, 640, 1.05 + 0.03 * st)
        block(c, t, 'day', pan=GATE_X - 1100, gate=True)
        for i in range(4):
            arrive = eout(clamp((st - i * 0.45) / 0.9))
            suv(c, -500 + (400 + i * 420 + 500) * arrive, 940, 0.72, lights=0.6)
        c.restore()
        text(c, '%d' % min(4, 1 + int(st / 0.45)), 1700, 330, 200, 'anton', RED, 1, shadow=0.6)
        grain(c, t)

    def Shoot(c, t, st):
        c.save()
        cam(c, 960, 600, 1.1 + 0.03 * st)
        block(c, t, 'day', pan=VON_DOOR - 900)
        # camera rig
        c.drawLine(1500, 760, 1460, 900, P('#1a1c21', stroke=8))
        c.drawLine(1500, 760, 1540, 900, P('#1a1c21', stroke=8))
        rrect(c, 1440, 690, 1580, 770, 10, P('#111216'))
        c.drawCircle(1440, 730, 30, P('#2a2d35'))
        von(c, 1000, GROUND + 46, 260, back=True)
        crew(c, 1000, GROUND + 60, 240, n=6, t=t, sp=120)
        c.restore()
        pill(c, 'MUSIC VIDEO  -  ONE DAY ONLY', 960, 220, 46, accent=RED, a=clamp(st / 0.3))
        grain(c, t)

    def Quote(c, t, st):
        quote_card(c, st, ['I JUST WANT TO GET MY MONEY RIGHT', 'AND TAKE CARE OF MY PEOPLE.'], 'KING VON, JUNE 2020 INTERVIEW (VIA COMPLEX)')

    def Crowd(c, t, st):
        c.save()
        cam(c, 960, 620, 1.05)
        block(c, t, 'day', pan=600 + 40 * st)
        for i in range(8):
            x = 260 + i * 200
            other(c, x, GROUND + 60 + (i % 2) * 16, 210, body=['#4a5468', '#6a5048', '#3f5a4a', '#5a4a6a'][i % 4],
                  pose=dict(rarm=150, rarm2=170), flip=i % 2 == 0)
            phone_up(c, x + (40 if i % 2 else -40), GROUND + 60 - 220, 1.3)
        for i in range(3):
            other(c, (200 + st * 300 + i * 500) % 1900, GROUND + 70, 120, kid=True, body='#3f5a7a', pose=pose_run(st + i))
        c.restore()
        flashes(c, t, 11, (200, 400, 1700, 700), 3)
        grain(c, t)

    def Point(c, t, st):
        c.save()
        cam(c, 960, 600, 1.25)
        block(c, t, 'day', pan=VON_DOOR - 900)
        crew_man(c, 760, GROUND + 46, 270, pose=POSE_POINT, t=t)
        crew(c, 520, GROUND + 50, 250, n=2, t=t)
        dre(c, 1300, GROUND + 52, 200, flip=True)
        c.restore()
        k = back((st - 0.3) / 0.35)
        if k > 0:
            pill(c, 'LITTLE MAN. YOU WANT TO BE IN IT?', 960, 230, 46, accent=RED, a=min(1, k))
        grain(c, t)

    def Turns(c, t, st):
        c.save()
        cam(c, 1100, 520, 1.6 + 0.05 * st)
        block(c, t, 'day', pan=VON_DOOR - 900)
        dre(c, 1100, GROUND + 52, 220, flip=st < 0.5)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Alone(c, t, st):
        dark_card(c, '#14202e')
        rrect(c, 460, 300, 1460, 700, 24, P('#151a24'))
        text(c, 'MOM', 760, 450, 80, 'anton', DIM)
        text(c, 'AT WORK', 760, 560, 70, 'anton', '#ffffff')
        text(c, 'YOU', 1160, 450, 80, 'anton', DIM)
        text(c, 'DECIDE', 1160, 560, 70, 'anton', RED, clamp((st - 0.4) / 0.3))
        c.drawLine(960, 360, 960, 640, P('#2a3242', stroke=4))
        grain(c, t)

    def Choice(c, t, st):
        dark_card(c, '#1d1012')
        act = 0 if t < C.L(8) else 1
        choice_cards(c, st, ['YES', 'NO'], ['In a video with the biggest name on the block. Forever.',
                                           'He might not forgive you for a long time.'], active=act)
        grain(c, t)

    def Say(c, t, st):
        dark_card(c, '#1d1012')
        k = back(st / 0.4)
        c.save()
        c.translate(960, 500)
        c.scale(k, k)
        text(c, 'WHAT DO YOU SAY?', 0, 0, 160, 'anton', '#ffffff', 1, shadow=0.6)
        c.restore()
        for i, lab in enumerate(['YES', 'NO']):
            pulse = 0.6 + 0.4 * math.sin(t * 5 + i * 3)
            text(c, lab, 760 + i * 400, 700, 110, 'anton', RED, pulse)
        grain(c, t)

    def Street(c, t, st):
        c.save()
        cam(c, 960, 600, 1.2)
        block(c, t, 'day', pan=VON_DOOR - 900)
        crew(c, 900, GROUND + 46, 250, n=5, t=t, sp=90, look=[False])
        c.restore()
        k = clamp((st - 0.3) / 0.5)
        for i in range(5):
            x = (900 + (i - 2) * 90) * 1.2 - 960 * 0.2
            c.drawLine(x + 20, 380, 1900, 940, P(RED, 0.45 * k, stroke=3))
        pill(c, 'WATCHING THE STREET', 1300, 230, 44, accent=RED, a=k)
        pill(c, 'NOT THE CAMERA', 1300, 300, 44, a=k)
        vignette(c, 0.55)
        grain(c, t)

    def No(c, t, st):
        c.save()
        cam(c, 960, 600, 1.12)
        block(c, t, 'day', pan=VON_DOOR - 900, mode2='dusk', mix_k=clamp(st / 3))
        you(c, 760, GROUND + 52, 260)
        dre(c, 1000 + 200 * clamp((st - 0.4) / 2), GROUND + 52, 200, pose=pose_walk(st, 1.4))
        c.restore()
        stamp_on(c, 'NO', 600, 350, st, 0.2, 180)
        k = clamp((st - 1.6) / 0.5)
        text(c, 'THE HARDEST PART IS STILL COMING', 1200, 300, 44, 'black', '#ffffff', k, shadow=0.6)
        vignette(c, 0.55)
        grain(c, t)

    shots = [(0, SUVs), (C.cut(1), Shoot), (C.cut(2), Quote), (C.cut(3), Crowd), (C.cut(4), Point), (C.cut(5), Turns),
             (C.cut(6), Alone), (C.cut(7), Choice), (C.cut(9), Say), (C.cut(10), Street), (C.cut(11), No)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C6: OCT 30, 2020 - THE ALBUM =======================
def scene_c6(C):
    def Silent(c, t, st):
        c.save()
        cam(c, 760, 560, 1.12)
        duplex(c, t, 'night', 'warm')
        you(c, 460, 780, 290)
        dre(c, 820, 780, 220, back=True) if False else person(c, 820, 780, 220, kid=True, body=DRE, band=False, back=True, flip=True)
        c.restore()
        d = int(clamp(st / 2.0) * 130)
        text(c, '%d DAYS' % d, 1450, 360, 120, 'anton', '#ffffff', 1, shadow=0.6)
        text(c, 'OF SILENCE', 1450, 430, 44, 'black', DRE, clamp(st / 0.4))
        grain(c, t)

    def Sirens(c, t, st):
        fill(c, '#04060c')
        c.save()
        cam(c, 960, 540, 1.0 + 0.04 * st)
        _skyline(c, 'night', W)
        c.restore()
        for k in range(4):
            ph = int(t * 3 + k) % 2
            c.drawCircle(300 + k * 440, 700, 300, P('#3a6bff' if ph else '#ff3b30', 0.10, blur=80))
        pill(c, 'SIRENS EVERY NIGHT', 960, 230, 50, accent=RED, a=clamp(st / 0.3))
        grain(c, t)

    def Bars(c, t, st):
        bars_compare(c, st if t < C.L(3) else st + 2, [('2019', 495, '#5a6070'), ('2020', 769, RED)], 'PEOPLE KILLED IN CHICAGO', 800)
        if t > C.L(3):
            pill(c, 'WORST IN OVER 20 YEARS', 1480, 520, 44, accent=RED, a=clamp((t - C.L(3)) / 0.3))

    def Drop(c, t, st):
        dark_card(c, '#1d1012')
        calendar(c, 260, 240, 520, 520, 'OCTOBER', a=eout(st / 0.4))
        k = back((st - 0.4) / 0.4)
        c.save()
        c.translate(1300, 500)
        c.scale(max(0, k), max(0, k))
        album_square(c, 0, 0, 1.0)
        c.restore()
        c.drawCircle(260 + 520 / 7 * 1.5, 240 + 90 + 4 * (520 - 100) / 5 + 40, 40, P(RED, 0.9 * clamp(st), stroke=6))
        grain(c, t)

    def Apps(c, t, st):
        dark_card(c, '#14202e')
        for i in range(12):
            r, q = i // 4, i % 4
            x = 480 + q * 240
            y = 360 + r * 170
            k = back((st - i * 0.06) / 0.3)
            if k <= 0:
                continue
            c.save()
            c.translate(x + 110, y + 100)
            c.scale(k, k)
            rrect(c, -85, -80, 85, 80, 18, P(['#1d2b44', '#2a1d3a', '#1a3328'][i % 3]))
            album_square(c, 0, -6, 0.3)
            c.restore()
        grain(c, t)

    def Couch(c, t, st):
        c.save()
        cam(c, 600, 600, 1.15)
        duplex(c, t, 'night', 'warm')
        you(c, 500, 760, 280, pose=POSE_SIT)
        dre(c, 700, 760, 220, pose=POSE_SIT, flip=True)
        c.restore()
        sound_waves(c, 600, 380, st, DRE, 0.9)
        sound_waves(c, 600, 380, st + 0.5, '#ffffff', 0.5, flip=True)
        grain(c, t)

    def TV(c, t, st):
        c.save()
        cam(c, 1300, 560, 1.15 + 0.04 * st)
        duplex(c, t, 'night', 'warm', tv=1.0)
        vmom(c, 1400, 780, 280, pose=POSE_SIT)
        c.restore()
        sound_waves(c, 1000, 400, st, '#7fb0ff', 0.8, flip=True)
        grain(c, t)

    def Sunset(c, t, st):
        c.save()
        cam(c, 960, 600, 1.04 + 0.03 * st)
        block(c, t, 'dusk', pan=1200)
        for i in range(5):
            other(c, 300 + i * 320, GROUND + 56, 220, body=['#4a5468', '#6a5048', '#3f5a4a', '#5a4a6a', '#6a5a4a'][i], pose=dict(rarm=150, rarm2=165) if i % 2 else None)
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P('#ffb066', 0.08))
        pill(c, 'SOMEBODY FROM HERE MADE IT', 960, 230, 46, accent=WARM, a=clamp(st / 0.4))
        grain(c, t)

    def Seven(c, t, st):
        dark_card(c, '#1d1012')
        n = min(7, int(st / 0.28))
        for i in range(7):
            x = 330 + i * 210
            on = i < n
            last = i == 6 and n >= 7
            rrect(c, x - 90, 380, x + 90, 560, 16, P(RED if last else ('#2a2e38' if on else '#14161c')))
            text(c, 'NOV %d' % (i + 0) if i else 'OCT 31', x, 450, 34, 'black', '#ffffff', 0.5 + 0.5 * on)
            text(c, str(i + 1), x, 530, 70, 'anton', '#ffffff', 0.4 + 0.6 * on)
        if n >= 7:
            bx = math.sin(t * 70) * 5
            c.save()
            phone_big(c, 960 + bx, 760, 0.4)
            c.restore()
            text(c, '7 DAYS LATER', 960, 300, 90, 'anton', RED, clamp((st - 2.0) / 0.3), shadow=0.5)
        grain(c, t)

    shots = [(0, Silent), (C.cut(1), Sirens), (C.cut(2), Bars), (C.cut(4), Drop), (C.cut(5), Apps), (C.cut(6), Couch),
             (C.cut(7), TV), (C.cut(8), Sunset), (C.cut(9), Seven)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C7: NOV 6, 2020 - THE NEWS =======================
def scene_c7(C):
    def Phone(c, t, st):
        fill(c, '#05060a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 480, 700, [('#1b2840', 0.6), ('#05060a', 0)])))
        phone_alerts(c, st, t, ['NOV 6, 2020', 'DRE: ARE YOU UP', 'BREAKING NEWS'], clock='6:00')
        grain(c, t)

    def Map(c, t, st):
        map_route(c, st + 1, t, pin_text='ABOUT 3:20 AM')
        grain(c, t)

    def Rings(c, t, st):
        fill(c, '#05060a')
        # two groups as dots, facing each other; the moment itself is sound only
        for g, (cx, colr) in enumerate(((700, '#9aa1b0'), (1220, '#9aa1b0'))):
            for i in range(6):
                x = cx + (i % 3) * 40 * (1 if g else -1)
                y = 460 + (i // 3) * 60
                c.drawCircle(x, y, 16, P(colr, 0.8))
        if t > C.L(2) + 0.3:
            age = (t - C.L(2) - 0.3)
            for k in range(3):
                a = age - k * 0.18
                if 0 < a < 1.2:
                    c.drawCircle(960, 490, 60 + a * 800, P('#ffffff', 0.5 * (1 - a / 1.2), stroke=6))
            fill(c, '#ffffff', 0.06 * clamp(1 - age / 0.3))
        text(c, 'TWO GROUPS. AN ARGUMENT.', 960, 250, 60, 'anton', '#ffffff', clamp(st / 0.4))

    def Age(c, t, st):
        big_number(c, st, '26', 'YEARS OLD', color='#ffffff', sub2='DAYVON BENNETT, 1994 - 2020', size=420)

    def Fade(c, t, st):
        fill(c, '#05060a')
        for i in range(6):
            a = clamp(1 - st / 1.6 + i * 0.05)
            crew_man(c, 460 + i * 200, 820, 300, t=t, seed=i, alpha=a)
        text(c, 'IT TOOK SECONDS', 960, 380, 80, 'anton', RED, clamp((st - 0.5) / 0.4))

    def Cold(c, t, st):
        c.save()
        cam(c, 960, 620, 1.05 + 0.03 * st)
        block(c, t, 'dawn', pan=GATE_X - 960, gate=True)
        for i in range(6):
            x = 400 + i * 220
            other(c, x, GROUND + 56, 220, body=['#4a5468', '#6a5048', '#3f5a4a', '#5a4a6a'][i % 4], flip=i % 2 == 0)
            # breath
            c.drawCircle(x + (30 if i % 2 else -30), GROUND + 56 - 210 + math.sin(t * 2 + i) * 4, 14, P('#ffffff', 0.12, blur=6))
        c.restore()
        grain(c, t)

    def Candles(c, t, st):
        c.save()
        cam(c, 960, 700, 1.4 + 0.04 * st)
        block(c, t, 'night', pan=GATE_X - 960, gate=True)
        for i in range(7):
            k = clamp(st * 2 - i * 0.2)
            if k > 0:
                candle(c, 820 + i * 46, 800, 40 + (i % 3) * 14, t, seed=i)
        c.restore()
        wx, wy = 1500, 300
        c.drawRect(skia.Rect(wx, wy, wx + 120, wy + 150), P('#e8c07a', 0.85))
        c.save()
        c.clipRect(skia.Rect(wx, wy, wx + 120, wy + 150))
        tint_begin(c, '#2a1a10')
        person(c, wx + 60, wy + 220, 190, kid=True, body=DRE, band=False)
        c.restore()
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Climb(c, t, st):
        chart_list(c, st, 'BILLBOARD 200', None, "WELCOME TO O'BLOCK", move=(8, 5))

    def Worth(c, t, st):
        c.save()
        cam(c, 960, 500, 1.6 + 0.05 * st)
        duplex(c, t, 'dawn' if False else 'night', 'dark')
        dre(c, 900, 780, 230, flip=True)
        c.restore()
        k = back((st - 0.6) / 0.4)
        if k > 0:
            pill(c, 'WAS IT WORTH IT?', 1350, 300, 60, accent=RED, a=min(1, k))
        vignette(c, 0.65)
        grain(c, t)

    shots = [(0, Phone), (C.cut(1), Map), (C.cut(2), Rings), (C.cut(3), Age), (C.cut(4), Fade), (C.cut(5), Cold),
             (C.cut(6), Candles), (C.cut(7), Climb), (C.cut(8), Worth)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C8: SUMMER 2021 - THE FILES =======================
def scene_c8(C):
    def File(c, t, st):
        police_file(c, st, t, slide=clamp(st / 0.8))
        grain(c, t)

    def Name(c, t, st):
        dark_card(c, '#1a1a14')
        c.save()
        c.translate(-200, 0)
        police_file(c, st, t, show_name=clamp(st / 0.6))
        c.restore()
        k = clamp((st - 0.6) / 0.3)
        text(c, '2014', 1610, 430, 120, 'anton', RED, k, shadow=0.5)
        text(c, 'A 17-YEAR-OLD', 1610, 500, 46, 'black', '#ffffff', k)
        text(c, 'GIRL WAS KILLED', 1610, 552, 46, 'black', '#ffffff', k)
        grain(c, t)

    def Wit(c, t, st):
        police_file(c, st, t, show_name=1.0, show_wit=clamp(st / 0.6))
        grain(c, t)

    def Back(c, t, st):
        dark_card(c, '#1a1a1f')
        text(c, '2014', 960, 300, 140, 'anton', DIM, eout(st / 0.4))
        for i, lab in enumerate(['WITNESS A', 'WITNESS B', 'WITNESS C']):
            k = back((st - 0.3 - i * 0.3) / 0.35)
            if k <= 0:
                continue
            x = 480 + i * 480
            c.save()
            c.translate(x, 560)
            c.scale(k, k)
            c.rotate((i - 1) * 6)
            rrect(c, -190, -120, 190, 120, 12, P('#efe9dc'))
            text(c, lab, 0, -60, 40, 'black', '#2b2a26')
            for j in range(3):
                c.drawLine(-150, -10 + j * 36, 150 - (i + j) % 3 * 50, -10 + j * 36, P('#6a6a7a', stroke=5))
            c.restore()
        if st > 1.2:
            text(c, "DIDN'T LINE UP", 960, 790, 80, 'anton', RED, clamp((st - 1.2) / 0.3))

    def Never(c, t, st):
        police_file(c, st, t, show_name=1.0, show_wit=1.0, stamp='NEVER CHARGED', t_stamp=0.3)
        grain(c, t)

    def Paint(c, t, st):
        mural_wall(c, t, st, paint=eout(st / 2.5))
        grain(c, t)

    def Visit(c, t, st):
        c.save()
        cam(c, 960, 500, 1.0 + 0.03 * st)
        mural_wall(c, t, st, crowd=clamp(st / 1.5))
        c.restore()
        grain(c, t)

    def Pastor(c, t, st):
        quote_card(c, st, ["IT'S A GREAT ADVERTISEMENT", 'FOR GANG ACTIVITY.'], 'A LOCAL PASTOR, ON THE MURAL (WBEZ)', '#1d1012')

    def Split(c, t, st):
        c.save()
        cam(c, 960, 520, 1.0)
        mural_wall(c, t, st, mode='dusk')
        c.restore()
        fill(c, '#000000', 0.35)
        k = back((st - 0.2) / 0.4)
        if k > 0:
            pill(c, 'TAKE IT DOWN', 560, 380, 50, accent=RED, a=min(1, k))
        k2 = back((st - 0.8) / 0.4)
        if k2 > 0:
            pill(c, 'HE WAS ONE OF US', 1360, 380, 50, accent=WARM, a=min(1, k2))
        grain(c, t)

    def Worst(c, t, st):
        dark_card(c, '#1d1012')
        yrs = list(range(2012, 2022))
        vals = [9, 8, 5, 6, 10, 9, 8, 10, 14, 22]
        k = eout(st / 1.6)
        for i, (y, v) in enumerate(zip(yrs, vals)):
            x = 380 + i * 120
            hv = v / 22 * k if i < 9 else (v / 22 * clamp((st - 1.0) / 0.8))
            bar_v(c, x, 780, 80, 460, hv, RED if i == 9 else '#4a5060')
            text(c, str(y)[2:], x + 40, 830, 32, 'bold', DIM)
        text(c, 'WORST YEAR ON RECORD', 960, 200, 70, 'anton', '#ffffff', eout(st / 0.4))
        text(c, 'ILLUSTRATIVE TREND - 2021 FIGURE: CHICAGO SUN-TIMES', 960, 260, 26, 'bold', DIM, clamp(st))

    def TwentyTwo(c, t, st):
        big_number(c, st, '22', 'PEOPLE SHOT ON THE BLOCK IN 2021', size=420)

    def Notebook(c, t, st):
        c.save()
        cam(c, 960, 520, 1.0)
        mural_wall(c, t, st, mode='day')
        dre(c, 760, 900, 300, older=True, pose=dict(larm=60, larm2=80, rarm=60, rarm2=80))
        c.restore()
        notebook(c, 1360, 520, 0.9, st)
        grain(c, t)

    shots = [(0, File), (C.cut(1), Name), (C.cut(2), Wit), (C.cut(3), Back), (C.cut(4), Never), (C.cut(5), Paint),
             (C.cut(6), Visit), (C.cut(7), Pastor), (C.cut(8), Split), (C.cut(9), TwentyTwo), (C.cut(11), Notebook)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C9: 2025 - THE GATE =======================
def scene_c9(C):
    def Ages(c, t, st):
        dark_card(c, '#14202e')
        age_tiles(c, st, ['YOU 23', 'DRE 20'], y=500, sp=420, w=360, glow={1})
        text(c, '2025', 960, 260, 120, 'anton', '#ffffff', eout(st / 0.4))

    def Gone(c, t, st):
        mural_wall(c, t, st, paint=1.0, gone=eout(st / 2.0))
        stamp_on(c, '2024', 1500, 260, st, 1.6, 90, '#e8e3d8')
        grain(c, t)

    def Gate(c, t, st):
        c.save()
        cam(c, 960, 620, 1.04 + 0.03 * st)
        block(c, t, 'day', pan=GATE_X - 960, gate=True)
        for i in range(4):
            other(c, (300 + st * 200 + i * 420) % 1900, GROUND + 70, 120, kid=True, body=['#3f5a7a', '#7a3f5a', '#5a7a3f', '#7a6a3f'][i], pose=pose_run(st + i))
        bench(c, 360, GROUND + 60)
        grandma(c, 300, GROUND + 50, 220, pose=POSE_SIT)
        other(c, 430, GROUND + 50, 220, body='#5a6a7a', pose=POSE_SIT)
        c.restore()
        pill(c, 'A SECURITY GATE NOW', 1400, 230, 44, accent='#56e08a', a=clamp(st / 0.3))
        grain(c, t)

    def Two(c, t, st):
        big_number(c, st, '2', 'PEOPLE SHOT ON THE BLOCK, 2025', color='#ffffff', sub2='BY LATE AUGUST (CHICAGO SUN-TIMES)', size=420)

    def Every(c, t, st):
        dark_card(c, '#1a1a1f')
        days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
        for i, d in enumerate(days):
            k = back((st - i * 0.1) / 0.3)
            if k <= 0:
                continue
            x = 330 + i * 210
            c.save()
            c.translate(x, 500)
            c.scale(k, k)
            rrect(c, -90, -90, 90, 90, 14, P('#3a1d20'))
            text(c, d, 0, 18, 56, 'anton', '#ffffff')
            c.restore()
        text(c, 'SHOOTINGS EVERY DAY OF THE WEEK', 960, 260, 56, 'anton', '#ffffff', clamp(st / 0.4))
        text(c, 'HOW ONE RESIDENT REMEMBERS THE WORST YEARS', 960, 700, 34, 'bold', DIM, clamp((st - 0.6) / 0.4))

    def Home(c, t, st):
        quote_card(c, st, ["IT'S NOT A JAIL.", "IT'S A HOME."], 'A PARKWAY GARDENS RESIDENT (CHICAGO SUN-TIMES, PARAPHRASED)', '#14201a')

    def NoVideo(c, t, st):
        c.save()
        cam(c, 960, 620, 1.12 + 0.03 * st)
        block(c, t, 'day', pan=VON_DOOR - 900, gate=False)
        dre(c, 900, GROUND + 52, 270, older=True, pose=pose_walk(st, 1.1))
        c.restore()
        pill(c, 'NEVER IN THAT VIDEO', 960, 230, 50, accent=DRE, a=clamp((st - 0.3) / 0.3))
        grain(c, t)

    def Beats(c, t, st):
        c.save()
        cam(c, 960, 560, 1.05)
        draw_img(c, interior('studio', wall='#23262e', floor_='#121318', window=None, seed=12), 0, 0)
        beat_pads(c, 960, 640, 1.0, st, t)
        dre(c, 960, 900, 300, older=True, pose=dict(larm=60, larm2=80, rarm=60, rarm2=80), back=True) if False else person(c, 960, 900, 300, body=DRE, band=False, back=True, pose=dict(larm=40, larm2=60, rarm=40, rarm2=60))
        for i in range(3):
            other(c, 560 + i * 120 + (500 if i == 2 else 0), 900, 170, kid=True, body=['#3f5a7a', '#7a3f5a', '#5a7a3f'][i], flip=i == 2)
        c.restore()
        grain(c, t)

    def Plays(c, t, st):
        c.save()
        cam(c, 760, 560, 1.12)
        duplex(c, t, 'day', 'warm')
        you(c, 500, 760, 280, pose=POSE_SIT)
        dre(c, 720, 760, 280, older=True, pose=POSE_SIT, flip=True)
        c.restore()
        sound_waves(c, 620, 380, st, DRE, 0.9)
        for i in range(40):
            x = 1100 + i * 18
            h = 20 + 70 * abs(noise1(i * 0.7 + t * 3, 2))
            c.drawRect(skia.Rect(x, 330 - h / 2, x + 10, 330 + h / 2), P(DRE, 0.9))
        grain(c, t)

    def Ending(c, t, st):
        c.save()
        cam(c, 960, 560, 1.0 + 0.04 * st)
        block(c, t, 'dusk', pan=VON_DOOR - 900, mode2='day', mix_k=0.4)
        dre(c, 900 + 120 * clamp(st / 3), GROUND + 52, 260, older=True, pose=pose_walk(st, 1.1))
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P('#ffb066', 0.06))
        k = clamp((st - 1.2) / 0.5)
        text(c, 'A DIFFERENT ENDING', 960, 280, 110, 'anton', '#ffffff', k, shadow=0.6)
        grain(c, t)

    shots = [(0, Ages), (C.cut(1), Gone), (C.cut(2), Gate), (C.cut(3), Two), (C.cut(4), Every), (C.cut(5), Home),
             (C.cut(6), NoVideo), (C.cut(7), Beats), (C.cut(8), Plays), (C.cut(9), Ending)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= CLOSE =======================
TAGS = ['DEC 2017', 'DEC 2018', 'MAY 2019', 'FEB 2020', 'JUNE 2020', 'OCT 2020', 'NOV 2020', '2021', '2025']


def scene_close(C):
    def A(c, t, st):
        fill(c, '#06070a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 1000, [('#1d1012', 0.7), ('#06070a', 0)])))
        text(c, 'WOULD YOU MAKE IT OUT?', 960, 190, 110, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        hi = int(st * 3) % 9
        age_tiles(c, st, TAGS, y=360, sp=192, w=176, active=hi)
        if t > C.L(1):
            k = back((t - C.L(1)) / 0.35)
            text(c, 'WOULD YOU LET HIM BE IN THE VIDEO?', 960, 530, 54, 'black', '#ffffff', clamp((t - C.L(1)) / 0.3))
            for x, lab in ((660, 'YES'), (1260, 'NO')):
                c.save()
                c.translate(x, 650)
                c.scale(k, k)
                rrect(c, -170, -70, 170, 70, 24, P('#15171d'))
                rrect(c, -170, -70, 170, 70, 24, P(RED, stroke=5))
                text(c, lab, 0, 34, 100, 'anton', '#ffffff')
                c.restore()
            k2 = back((t - C.L(1) - 0.8) / 0.35)
            if k2 > 0:
                c.save()
                c.translate(960, 810)
                c.scale(k2, k2)
                rrect(c, -330, -60, 330, 50, 30, P('#ffffff'))
                text(c, 'COMMENT BELOW', 0, 14, 52, 'black', '#14161c')
                c.restore()

    caps = [(random.Random(i).uniform(-150, 150), random.Random(i + 99).uniform(-40, 170)) for i in range(60)]

    def B(c, t, st):
        fill(c, '#05060a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1400, 520, 800, [('#1b2333', 0.8), ('#05060a', 0)])))
        k0 = eout(st / 0.6)
        envelope(c, 1440, 540, 1.6, rot=-6, open_=k0, a=1.0)
        seal(c, 1440, 600, 46, a=k0)
        stamp_on(c, 'SELECTED', 1460, 820, st, 0.8, 70)
        text(c, 'NEXT TIME', 640, 260, 56, 'black', RED, eout(st / 0.4))
        text(c, 'WHAT IF YOU WERE', 640, 380, 80, 'anton', '#ffffff', eout(st / 0.5), shadow=0.5)
        text(c, 'DRAFTED?', 640, 560, 200, 'anton', '#ffffff', eout((st - 0.15) / 0.5), shadow=0.5)
        text(c, 'THE LETTER COMES ON YOUR BIRTHDAY', 640, 650, 36, 'black', DIM, clamp((st - 0.8) / 0.4))
        k = back((st - 1.0) / 0.4)
        if k > 0:
            c.save()
            c.translate(640, 780)
            c.scale(k, k)
            rrect(c, -190, -50, 190, 50, 14, P(RED))
            text(c, 'SUBSCRIBE', 0, 18, 52, 'black', '#ffffff')
            c.restore()
        fill(c, '#000000', ss(C.dur - 0.9, C.dur, t))

    shots = [(0, A), (C.cut(2), B)]
    return lambda c, t: run_shots(c, t, shots)


BUILDERS = dict(open=scene_open, c1=scene_c1, c2=scene_c2, c3=scene_c3, c4=scene_c4, c5=scene_c5, c6=scene_c6, c7=scene_c7,
                c8=scene_c8, c9=scene_c9, close=scene_close)
