"""Video 2 - What If You Grew Up on the Most Dangerous Block in America?

Documentary tone: nothing graphic (gunfire is sound rings off-screen, loss is candles and a number), no real people,
no gangs named, no weapons on screen. The neighborhood is shown with respect: people working, sweeping, raising kids,
and the systems behind the numbers (redlining maps, vouchers, programs that work).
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


# ======================= OPEN =======================
def scene_open(C):
    def Fire(c, t, st):
        # dusk, the block from across the street; fireworks far away over the rooftops
        c.save()
        cam(c, 960, 700, 1.0 + 0.03 * st)
        street(c, t, 'dusk', pan=700, lamps_on=0.0)
        for k, (fx, fy, t0, colr) in enumerate(((620, 250, 0.4, '#ffb347'), (1350, 200, 1.6, '#9fd0ff'), (980, 300, 2.7, '#ff8a7a'))):
            age = st - t0
            if 0 < age < 1.6:
                for j in range(18):
                    ang = j * math.pi / 9
                    rr = 30 + 120 * eout(age / 1.2)
                    a = 1 - age / 1.6
                    c.drawCircle(fx + math.cos(ang) * rr, fy + math.sin(ang) * rr + age * 20, 4, P(colr, a))
                c.drawCircle(fx, fy, 60, P(colr, 0.15 * (1 - age / 1.6), blur=30))
        you(c, 1180 - 700 + 700, GROUND + 50, 170, kid=True, pose=dict(rarm=130, rarm2=160))
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    def Rule(c, t, st):
        c.save()
        cam(c, 1100, 620, 1.18 + 0.03 * st)
        street(c, t, 'dusk', pan=HOME_X - 900, lamps_on=0.0, porch=0.0)
        grandma(c, 900 + 30, GROUND - 90, 190, pose=POSE_POINT)
        c.restore()
        # the streetlight she points at
        rk = clamp(st / 0.6)
        pill(c, 'INSIDE BEFORE THE STREETLIGHTS', 1260, 230, 38, accent=RED, a=rk)
        vignette(c, 0.5)
        grain(c, t)

    def Ages(c, t, st):
        fill(c, '#06070a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 1000, [('#22141a', 0.7), ('#06070a', 0)])))
        headline(c, 'WILL YOU MAKE IT OUT?', 960, 250, 120, '#ffffff', eout(st / 0.4))
        sixteen = t >= C.L(3) - 0.1
        age_tiles(c, st, AGES, y=520, sp=172, active=7 if sixteen else -1)
        if sixteen:
            k = back((t - C.L(3)) / 0.4)
            x16 = 960 + (7 - 4.5) * 172
            c.save()
            c.translate(x16, 690)
            c.scale(k, k)
            c.drawCircle(0, 0, 46, P('#ffd98a'))
            for j in range(10):
                ang = j * math.pi / 5 + st
                c.drawLine(math.cos(ang) * 60, math.sin(ang) * 60, math.cos(ang) * 82, math.sin(ang) * 82, P('#ffd98a', stroke=7))
            c.restore()
            text(c, 'ONE SUMMER', x16, 820, 40, 'black', '#ffd98a', clamp((t - C.L(3)) / 0.4))
        # a marker walks along the tiles
        mx = 960 - 4.5 * 172 + (st * 0.9 % 1.0) * 9 * 172 if not sixteen else None
        if mx is not None:
            c.drawCircle(mx, 620, 10, P(RED, 0.9))

    def Walk(c, t, st):
        c.save()
        pan = 980 - 25 * st
        cam(c, 960, 700, 1.05)
        seq = [ss(0.6 + i * 0.7, 0.8 + i * 0.7, st) for i in range(len(LAMPS))]
        street(c, t, 'dusk', pan=pan, lamp_seq=seq, mode2='night', mix_k=clamp(st / 4) * 0.6)
        kx = 2010 - 45 * st - pan
        you(c, kx, GROUND + 52, 140, kid=True, pose=pose_walk(st, 1.4), flip=True)
        # two houses away: a bracket between the kid and the porch
        k = clamp((st - 0.8) / 0.5)
        hx = HOME_X - pan
        if k > 0:
            by = GROUND - 560
            c.drawLine(hx, by, kx, by, P('#ffffff', 0.7 * k, stroke=4))
            c.drawLine(hx, by - 16, hx, by + 16, P('#ffffff', 0.7 * k, stroke=4))
            c.drawLine(kx, by - 16, kx, by + 16, P('#ffffff', 0.7 * k, stroke=4))
            text(c, '2 HOUSES', (hx + kx) / 2, by - 26, 40, 'black', '#ffffff', k, shadow=0.5)
            text(c, 'HOME', hx, by + 56, 30, 'black', WARM, k, shadow=0.5)
        c.restore()
        vignette(c, 0.55)
        grain(c, t)

    def Pops(c, t, st):
        c.save()
        sx, sy = shake(t, 2.0 * clamp(st), 3)
        cam(c, 960, 700, 1.1 + 0.02 * st, sx, sy)
        street(c, t, 'night', pan=1700, lamps_on=1.0)
        you(c, 1880 - 1700 - 30 + 300, GROUND + 52, 140, kid=True, pose=dict(larm=-30, larm2=-50, rarm=30, rarm2=50), flip=True)
        c.restore()
        # three sound rings from beyond the corner (off screen right): nothing is shown
        dur = C.ld[5]
        for k in range(3):
            t0 = C.L(5) + dur * (0.18 + k * 0.1)
            age = t - t0
            if 0 < age < 1.2:
                rr = 60 + age * 700
                c.drawCircle(1980, 420, rr, P('#ffffff', 0.5 * (1 - age / 1.2), stroke=6))
                fill(c, '#ffffff', 0.07 * (1 - age / 0.25) if age < 0.25 else 0)
        vignette(c, 0.6)
        grain(c, t)

    def Drop(c, t, st):
        c.save()
        cam(c, 900, 760, 1.45 - 0.05 * st)
        street(c, t, 'night', pan=HOME_X - 500, lamps_on=1.0, porch=clamp(st / 0.4))
        lx = 1180
        you(c, lx, GROUND + 52, 150, kid=True, pose=POSE_LIE, rot=-90)
        g = clamp((st - 1.0) / 0.8)
        grandma(c, 500 + 30, GROUND - 90, 190, pose=dict(rarm=120, rarm2=140) if g > 0 else None, alpha=g)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Title(c, t, st):
        fill(c, '#050507')
        c.save()
        cam(c, 960, 540, 1.0 + 0.02 * st)
        street(c, t, 'night', pan=1100, lamps_on=1.0, porch=1.0)
        c.restore()
        fill(c, '#050507', 0.74)
        a1 = eout(st / 0.5)
        text(c, 'WHAT IF YOU GREW UP ON THE', 960, 330 + (1 - a1) * 30, 72, 'black', '#ffffff', a1, shadow=0.4)
        sc = lerp(1.25, 1.0, eout((st - 0.25) / 0.45))
        a2 = clamp((st - 0.25) / 0.25)
        c.save()
        c.translate(960, 500)
        c.scale(sc, sc)
        text(c, 'MOST DANGEROUS BLOCK', 0, 0, 150, 'anton', RED, a2, shadow=0.6)
        text(c, 'IN AMERICA?', 0, 150, 110, 'anton', '#ffffff', a2, shadow=0.6)
        c.restore()
        for i in range(10):
            on = st > 0.9 + i * 0.14
            x0 = 960 - 5 * 92 + i * 92
            rrect(c, x0, 720, x0 + 76, 740, 4, P(RED if on else '#ffffff', 1.0 if on else 0.2))
        text(c, 'AGE 7', 960 - 5 * 92, 790, 28, 'bold', '#9aa1b0', clamp(st - 0.8), align='left')
        text(c, 'AGE 25', 960 + 5 * 92 - 16, 790, 28, 'bold', '#9aa1b0', clamp(st - 0.8), align='right')

    shots = [(0, Fire), (C.cut(1), Rule), (C.cut(2), Ages), (C.cut(4), Walk), (C.cut(5), Pops), (C.cut(6), Drop),
             (C.cut(7), Title)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C1: AGE 7 - THE BLOCK =======================
def scene_c1(C):
    def Tape(c, t, st):
        c.save()
        pan = 1450 + 30 * st
        cam(c, 960, 700, 1.0 + 0.02 * st)
        street(c, t, 'dawn', pan=pan, lamps_on=0.0)
        c.translate(-pan, 0)
        tape(c, CORNER_X - 4, GROUND - 120, 2398, GROUND - 130, t, sag=30)
        tape(c, CORNER_X - 4, GROUND - 60, 1900, GROUND - 70, t, sag=20)
        gx = 2060 - 55 * st
        grandma(c, gx, GROUND + 62, 175, pose=dict(pose_walk(st, 1.1, 0.6), larm=30, larm2=40), flip=True)
        you(c, gx + 70, GROUND + 66, 120, kid=True, pose=dict(pose_walk(st + 0.2, 1.4, 0.7), rarm=-40, rarm2=-50), flip=True)
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    def Hand(c, t, st):
        c.save()
        cam(c, 960, 640, 1.0 + 0.03 * st)
        pan = 900 + 60 * st
        street(c, t, 'dawn', pan=pan, lamps_on=0.0)
        c.restore()
        # close two-shot: grandmother and you walking, big
        fill(c, '#000000', 0.25)
        bob = math.sin(st * 6) * 3
        grandma(c, 860, 1040 + bob, 560, pose=dict(pose_walk(st, 0.9, 0.35), rarm=-30, rarm2=-20))
        you(c, 1060, 1060 - bob, 380, kid=True, pose=dict(pose_walk(st + 0.3, 1.2, 0.35), larm=40, larm2=30))
        k = clamp((st - 1.2) / 0.5)
        c.drawCircle(1000, 735, 36, P(WARM, 0.25 * k, blur=14))
        vignette(c, 0.55)
        grain(c, t)

    def Life(c, t, st):
        c.save()
        cam(c, 960, 700, 1.0)
        pan = 1450
        street(c, t, 'day', pan=pan, lamps_on=0.0)
        c.translate(-pan, 0)
        # the bus pulls in, the store's shutter rolls up, someone sweeps
        bx = lerp(1700, 2300, eout(st / 2.4))
        bus(c, bx, 940, 0.9)
        other(c, 2650, GROUND + 40, 170, body='#7a6a5a', pose=dict(larm=40 + 20 * math.sin(st * 5), larm2=60, rarm=30 + 20 * math.sin(st * 5), rarm2=50))
        c.drawLine(2650 + 40 + 20 * math.sin(st * 5), GROUND - 40, 2650 + 70 + 30 * math.sin(st * 5), GROUND + 40, P('#6b5a3a', stroke=6))
        sh = clamp(st / 2.0)
        c.drawRect(skia.Rect(2460, GROUND - 150 - 120 * (1 - sh), 2770, GROUND - 150), P('#4a4e56'))
        c.restore()
        if st > C.ld[2] * 0.15:
            pill(c, 'THE BUS DRIVER WAVES', 520, 240, 34, a=clamp((t - C.L(2)) / 0.4))
        vignette(c, 0.45)

    def People(c, t, st):
        c.save()
        pan = 300 + 40 * st
        cam(c, 960, 640, 1.0)
        street(c, t, 'day', pan=pan, lamps_on=0.0)
        c.translate(-pan, 0)
        labs = [('NIGHT SHIFT', 560, 0.2), ('PAYS THE RENT', 940, 1.0), ('RAISING 3 KIDS', 1320, 1.8), ('BUS DRIVER', 1660, 2.6)]
        for lab, x, t0 in labs:
            k = pop(st, t0, 0.35)
            other(c, x, GROUND + 40, 170, body=random.Random(x).choice(['#6f6a62', '#5d6a72', '#7a6a5a', '#62705e']), pose=pose_walk(st + x, 0.6, 0.3))
            if k > 0:
                pill(c, lab, x, GROUND - 220, 30, a=k)
        c.restore()
        vignette(c, 0.45)

    def List(c, t, st):
        fill(c, '#07080b')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 480, 900, [('#1d1f26', 0.9), ('#07080b', 0)])))
        c.save()
        c.translate(960, 500)
        c.rotate(-2)
        rrect(c, -380, -330, 380, 330, 14, P(PAPER))
        rrect(c, -380, -330, 380, -230, 14, P('#2b3f66'))
        c.drawRect(skia.Rect(-380, -250, 380, -230), P('#2b3f66'))
        text(c, 'OFFICIAL LIST:', 0, -300 + 40, 46, 'anton', '#ffffff')
        text(c, "AMERICA'S MOST DANGEROUS BLOCKS", 0, -190, 34, 'black', '#2b2a26')
        for i in range(6):
            y = -110 + i * 70
            text(c, '%d.' % (i + 1), -300, y + 10, 34, 'black', '#6f6656', align='left')
            c.drawLine(-240, y + 12, 300, y + 12, P('#a89f8c', stroke=3))
        c.restore()
        stamp(c, 'DOES NOT EXIST', 960, 560, t - C.L(4) - C.ld[4] * 0.55, size=110, color=RED, rot=-8)

    def Map(c, t, st):
        conc = ss(C.L(6) + 0.6, C.L(6) + 3.0, t)
        glow = ss(C.L(7) - 0.2, C.L(7) + 0.6, t)
        c.save()
        z = lerp(1.0, 1.25, ss(C.L(7), C.L(7) + 3, t))
        cam(c, 980, 460, z)
        crime_map(c, t, st, 1.0, conc, glow)
        c.restore()
        if t < C.L(6):
            pill(c, 'EVERY DOT: A REPORTED CRIME (ILLUSTRATION)', 960, 900 - 40, 30, a=clamp(st / 0.5))
        else:
            k = clamp((t - C.L(6)) / 0.4)
            pill(c, 'HALF OF ALL CRIME', 960, 150, 44, accent=RED, a=k)
        vignette(c, 0.4)

    def Six(c, t, st):
        fill(c, '#07080b')
        u = eout(clamp(st / 1.4))
        cols, rows, sp = 20, 5, 58
        x0 = 760 - (cols - 1) * sp / 2
        for i in range(100):
            r_, c_ = divmod(i, cols)
            x, y = x0 + c_ * sp, 330 + r_ * sp
            hot = i in (3, 17, 26, 48, 61, 84)
            on = hot and u > 0.3
            rrect(c, x - 22, y - 8, x + 22, y + 8, 4, P(RED if on else '#2a2d35', 1.0 if on else 0.8))
            if on:
                c.drawRect(skia.Rect(x - 26, y - 12, x + 26, y + 12), P(RED, 0.3, blur=8))
        text(c, '%d%%' % int(round(6 * u)), 760, 760, 220, 'anton', RED, clamp(st / 0.3), shadow=0.4)
        text(c, 'OF STREETS, OFTEN LESS', 760, 840, 44, 'black', '#ffffff', clamp(st / 0.5))
        text(c, 'EACH BAR = 1 STREET IN 100', 760, 250, 30, 'bold', DIM, clamp(st / 0.5))
        label_src(c, 'SOURCE: CRIMINOLOGY (2015), "THE LAW OF CRIME CONCENTRATION"', y=880, x=760)

    def Window(c, t, st):
        fill(c, '#050608')
        c.save()
        cam(c, 960, 520, 1.0 + 0.05 * st)
        # the corner at night, seen through the bedroom window
        c.save()
        c.translate(-260, -120)
        c.scale(1.25, 1.25)
        street(c, t, 'night', pan=1600, lamps_on=1.0)
        c.restore()
        # window frame (room wall around it)
        wall = '#14151a'
        c.drawRect(skia.Rect(0, 0, W, 140), P(wall))
        c.drawRect(skia.Rect(0, 900, W, H), P(wall))
        c.drawRect(skia.Rect(0, 0, 360, H), P(wall))
        c.drawRect(skia.Rect(1560, 0, W, H), P(wall))
        c.drawRect(skia.Rect(340, 120, 1580, 150), P('#22242b'))
        c.drawRect(skia.Rect(340, 880, 1580, 920), P('#22242b'))
        c.drawRect(skia.Rect(950, 140, 970, 890), P('#22242b'))
        c.drawRect(skia.Rect(340, 500, 1580, 520), P('#22242b'))
        you(c, 1480, 1020, 320, kid=True, back=True, pose=dict(larm=20, larm2=30, rarm=-20, rarm2=-30))
        c.restore()
        k = clamp((st - 1.2) / 0.5)
        c.drawCircle(600, 700, 170, P(RED, 0.6 * k, stroke=6))
        vignette(c, 0.6)
        grain(c, t)

    shots = [(0, Tape), (C.cut(1), Hand), (C.cut(2), Life), (C.cut(3), People), (C.cut(4), List), (C.cut(5), Map),
             (C.cut(8), Six), (C.cut(9), Window)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C2: AGE 9 - THE TEST =======================
def classroom():
    return interior('class', wall='#2c3037', floor_='#1b1c20', window=(1380, 180, 1760, 520, '#5f6b78'), seed=8)


def school_desk(c, x, y=770, paper=True):
    rrect(c, x, y - 70, x + 230, y - 56, 4, P('#6a5a46'))
    c.drawRect(skia.Rect(x + 14, y - 56, x + 26, y + 90), P('#3a3d44'))
    c.drawRect(skia.Rect(x + 204, y - 56, x + 216, y + 90), P('#3a3d44'))
    if paper:
        c.drawRect(skia.Rect(x + 40, y - 76, x + 170, y - 70), P(PAPER))


def chair_side(c, x, seat_y):
    rrect(c, x - 50, seat_y, x + 50, seat_y + 12, 4, P('#3a3d44'))
    c.drawRect(skia.Rect(x - 50, seat_y - 120, x - 38, seat_y + 120), P('#3a3d44'))
    c.drawRect(skia.Rect(x + 38, seat_y + 12, x + 50, seat_y + 120), P('#3a3d44'))


def wall_clock(c, x, y, r, t, speed=1.0):
    c.drawCircle(x, y, r, P('#e9e3d6'))
    c.drawCircle(x, y, r, P('#3a3d44', stroke=6))
    a = t * speed
    c.drawLine(x, y, x + math.sin(a) * r * 0.8, y - math.cos(a) * r * 0.8, P(RED, stroke=3))
    c.drawLine(x, y, x + math.sin(a / 12) * r * 0.5, y - math.cos(a / 12) * r * 0.5, P('#22252b', stroke=6))


def scene_c2(C):
    def Test(c, t, st):
        c.save()
        cam(c, 700, 640, 1.05 + 0.03 * st)
        draw_img(c, classroom(), 0, 0)
        rrect(c, 260, 160, 1060, 420, 8, P('#1d3a2e'))  # chalkboard
        rrect(c, 260, 160, 1060, 420, 8, P('#5a4a36', stroke=10))
        text(c, 'READING TEST', 660, 310, 60, 'anton', '#d9dcd2', 0.8)
        wall_clock(c, 1180, 250, 52, st * 3)
        for i, dx in enumerate((0, 420)):
            chair_side(c, 360 + dx, 770)
            school_desk(c, 420 + dx)
            other(c, 360 + dx, 880, 230, body=['#6f6a62', '#5d6a72'][i], pose=POSE_DESK, kid=True)
        chair_side(c, 1200, 770)
        school_desk(c, 1260)
        you(c, 1200, 880, 230, kid=True, pose=POSE_DESK)
        c.restore()
        n = min(4, int(max(0, t - C.L(0)) / (C.ld[0] / 4.2)) + 1)
        for i in range(n):
            k = pop(t, C.L(0) + i * C.ld[0] / 4.2, 0.25)
            text(c, 'x%d' % (i + 1), 1460 + i * 96, 460, 64 * k, 'anton', RED if i == 3 else '#ffffff', 1, shadow=0.4)
        vignette(c, 0.45)

    def Sirens(c, t, st):
        c.save()
        cam(c, 960, 640, 1.04 + 0.02 * st)
        street(c, t, 'night', pan=1250, lamps_on=1.0)
        c.restore()
        ph = math.sin(t * 9)
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1880, 560, 1100, [('#3a6bff', 0.30 * max(0, ph)), ('#3a6bff', 0)])))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1880, 560, 1100, [('#ff3b30', 0.26 * max(0, -ph)), ('#ff3b30', 0)])))
        pill(c, 'SUNDAY NIGHT', 960, 200, 40, a=clamp(st / 0.4))
        vignette(c, 0.6)
        grain(c, t)

    def Whisper(c, t, st):
        c.save()
        cam(c, HOME_X - 1000 + 80, 600, 1.7)
        street(c, t, 'night', pan=1000, lamps_on=1.0, porch=1.0)
        mom(c, HOME_X - 1000 + 20, GROUND - 90, 170, pose=dict(larm=10, larm2=60, rarm=20, rarm2=80))
        other(c, HOME_X - 1000 + 90, GROUND - 90, 175, body='#6b5f55', flip=True, pose=dict(larm=10, larm2=50))
        you(c, HOME_X - 1000 - 6, GROUND - 92, 110, kid=True, alpha=0.75)
        for k in range(3):
            ph = (st * 1.4 + k * 0.33) % 1.0
            x = HOME_X - 1000 + 55 + (k - 1) * 14
            c.drawArc(skia.Rect(x - 10 - ph * 30, GROUND - 300 - ph * 30, x + 10 + ph * 30, GROUND - 280 + ph * 30), 200, 140, False,
                      P('#ffffff', 0.5 * (1 - ph), stroke=3))
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Words(c, t, st):
        fill(c, '#0c0d10')
        c.save()
        c.translate(960, 520)
        c.rotate(-2)
        rrect(c, -520, -380, 520, 380, 10, P(PAPER))
        text(c, 'READ THE PASSAGE. ANSWER QUESTIONS 1-5.', -460, -300, 32, 'black', '#3a3226', align='left')
        rnd = random.Random(3)
        wob = 3 + 14 * clamp(st / 2.0)
        for r_ in range(9):
            y = -220 + r_ * 62
            x = -460
            while x < 420:
                ww = rnd.uniform(40, 150)
                dx = noise1(st * 1.3 + r_ + x * 0.01, 4) * wob
                dy = noise1(st * 1.1 + r_ * 2 + x * 0.02, 9) * wob * 0.6
                rrect(c, x + dx, y + dy, x + dx + ww, y + dy + 20, 8, P('#6f6656', 0.85))
                x += ww + 22
        c.drawRect(skia.Rect(-470, -226, 470, -170), P('#ffd21f', 0.18))
        c.restore()
        fill(c, '#0c0d10', 0.15 + 0.1 * math.sin(st * 3))
        vignette(c, 0.6)

    def Granola(c, t, st):
        c.save()
        cam(c, 1100, 640, 1.35)
        draw_img(c, classroom(), 0, 0)
        chair_side(c, 900, 770)
        school_desk(c, 960)
        you(c, 900, 880, 230, kid=True, pose=POSE_DESK)
        reach = ss(0.6, 1.6, st)
        other(c, 1330, 770, 260, body=TEACH, flip=True, pose=dict(rarm=lerp(10, 80, reach), rarm2=lerp(5, 95, reach)))
        bx = lerp(1160, 1060, ss(1.4, 2.2, st))
        rrect(c, bx - 34, 686, bx + 34, 700, 4, P('#b08a4a'))
        rrect(c, bx - 20, 686, bx + 20, 700, 2, P('#d9b26a'))
        c.restore()
        vignette(c, 0.45)

    def Study(c, t, st):
        fill(c, '#07080b')
        x0, x1, yb = 240, 1680, 760
        c.drawLine(x0, 300, x0, yb, P('#3a3e48', stroke=3))
        c.drawLine(x0, yb, x1, yb, P('#3a3e48', stroke=3))
        text(c, 'READING SCORE', x0 + 10, 280, 30, 'black', DIM, align='left')
        text(c, 'DAYS', x1, yb + 50, 30, 'black', DIM, align='right')
        hx = 820
        dip_on = ss(C.L(6) - 0.2, C.L(6) + 0.8, t)
        u = clamp(st / 2.5)
        p = skia.Path()
        first = True
        xe = lerp(x0, x1, u)
        x = x0
        while x <= xe:
            y = 400 + 8 * math.sin(x * 0.03)
            if x > hx:
                d = (x - hx) / 420.0
                y += dip_on * 230 * math.exp(-d * 2.2) * clamp((x - hx) / 30)
            if first:
                p.moveTo(x, y)
                first = False
            else:
                p.lineTo(x, y)
            x += 6
        c.drawPath(p, P('#ffffff', stroke=6))
        if xe > hx:
            c.drawCircle(hx, yb, 14, P(RED))
            text(c, 'HOMICIDE NEAR HOME', hx, yb + 50, 30, 'black', RED, clamp((xe - hx) / 80))
            c.drawLine(hx, yb, hx, 300, P(RED, 0.4, stroke=2))
        if dip_on > 0.5:
            text(c, 'ABOUT A WEEK', hx + 230, 300, 34, 'black', '#ffffff', clamp((t - C.L(6) - 0.8) / 0.4))
        label_src(c, 'ILLUSTRATION OF THE FINDING. SOURCE: PNAS (2010), CHICAGO CHILDREN', y=880)

    def Rings(c, t, st):
        fill(c, '#07080b')
        cx, cy = 620, 500
        for k in range(4):
            r = 90 + k * 110
            c.drawCircle(cx, cy, r, P('#2a2d35', stroke=3))
        for k in range(3):
            ph = (st * 0.6 + k / 3) % 1.0
            c.drawCircle(cx, cy, 60 + ph * 420, P(RED, 0.5 * (1 - ph), stroke=4))
        c.save()
        c.translate(cx, cy + 30)
        p = skia.Path()
        p.addPoly([(-50, -20), (0, -70), (50, -20)], True)
        c.drawPath(p, P(PAPER))
        c.drawRect(skia.Rect(-40, -22, 40, 40), P(PAPER))
        c.restore()
        text(c, 'HOME', cx, cy + 110, 30, 'black', '#ffffff')
        for i, (lab, h_) in enumerate((('CLOSE', 380), ('NEARBY', 230), ('FARTHER', 110))):
            k = pop(st, 0.3 + i * 0.3, 0.35)
            x = 1200 + i * 190
            bar_v(c, x, 760, 130, 400, (h_ / 400.0) * clamp(k), RED, 1)
            text(c, lab, x + 65, 810, 30, 'black', DIM)
        text(c, 'DROP IN SCORES', 1390, 300, 40, 'black', '#ffffff', clamp(st / 0.4))
        label_src(c, 'ILLUSTRATION. SOURCE: PNAS (2010)', y=880)

    def Cal(c, t, st):
        fill(c, '#08090c')
        months = ['JANUARY', 'FEBRUARY', 'MARCH', 'APRIL', 'MAY', 'JUNE', 'JULY', 'AUGUST', 'SEPTEMBER']
        m = int(st / 1.1)
        ph = (st / 1.1) % 1.0
        fog = ss(C.L(9) - 0.5, C.L(9) + 1.0, t)
        row = [1, 3, 0, 2, 4, 1, 3, 2, 0][m % 9]
        flip = 1 - ss(0.0, 0.15, ph)
        c.save()
        c.translate(1240, 500)
        c.scale(1, lerp(1, 0.2, flip * (m > 0)))
        calendar(c, -330, -330, 660, 660, months[m % 9], fog_row=row, fog=clamp(ss(0.2, 0.5, ph) + fog))
        c.restore()
        headline(c, '1 WEEK', 520, 420, 150, RED, clamp(st / 0.4))
        headline(c, 'OUT OF EVERY MONTH', 520, 500, 46, '#ffffff', clamp(st / 0.4), 'black', maxw=760)
        if fog > 0:
            c.drawRect(skia.Rect(0, 0, W, H), P('#9aa0aa', 0.22 * fog, blur=40))
        label_src(c, "THE RESEARCHER'S ESTIMATE FOR SOME CHILDREN (PNAS, 2010)", y=880, x=520)

    def Wall(c, t, st):
        c.save()
        cam(c, 900, 640, 1.05 + 0.03 * st)
        draw_img(c, interior('bed', wall='#1a1c22', floor_='#101115', seed=4), 0, 0)
        rrect(c, 300, 640, 900, 760, 12, P('#3a3f4c'))
        rrect(c, 300, 600, 480, 650, 14, P('#c9c3b4'))
        rrect(c, 280, 560, 300, 780, 6, P('#2a2d33'))
        you(c, 560, 760, 230, kid=True, pose=dict(POSE_SIT, larm=30, larm2=70, rarm=40, rarm2=80))
        # light from the next room: under the door and through the thin wall
        c.drawRect(skia.Rect(1300, 260, 1600, 760), P('#25272e'))
        c.drawRect(skia.Rect(1300, 752, 1600, 760), P(WARM, 0.85))
        c.drawRect(skia.Rect(1260, 756, 1640, 800), P(WARM, 0.2, blur=14))
        for k in range(3):
            ph = (st * 0.9 + k / 3) % 1.0
            rr = 40 + ph * 160
            c.drawArc(skia.Rect(1700 - rr, 420 - rr, 1700 + rr, 420 + rr), 150, 60, False, P(WARM, 0.5 * (1 - ph), stroke=4))
        c.restore()
        lamp_glow(c, 1450, 600, a=0.9)
        grain(c, t)

    shots = [(0, Test), (C.cut(1), Sirens), (C.cut(2), Whisper), (C.cut(3), Words), (C.cut(4), Granola), (C.cut(5), Study),
             (C.cut(7), Rings), (C.cut(8), Cal), (C.cut(10), Wall)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C3: AGE 11 - THE MAP =======================
HOLC = {'A': '#7f9a6a', 'B': '#6f8fa8', 'C': '#c9b25a', 'D': '#b5554a'}
ZONES = [('A', [(220, 160), (720, 120), (780, 380), (300, 430)]), ('B', [(780, 120), (1300, 150), (1260, 400), (800, 380)]),
         ('C', [(300, 440), (790, 390), (840, 640), (260, 700)]), ('D', [(850, 400), (1270, 410), (1330, 720), (860, 680)]),
         ('B', [(1320, 160), (1720, 200), (1700, 480), (1290, 420)]), ('C', [(1300, 440), (1700, 500), (1680, 820), (1350, 730)]),
         ('D', [(270, 720), (850, 700), (880, 900), (300, 920)])]


def old_map():
    def f(c):
        fill(c, '#cdbb96')
        rnd = random.Random(2)
        for _ in range(60):
            x, y, r = rnd.random() * W, rnd.random() * H, rnd.uniform(40, 220)
            c.drawCircle(x, y, r, P('#8a6f48', rnd.uniform(0.03, 0.08), blur=r * 0.5))
        for g, pts in ZONES:
            p = skia.Path()
            p.addPoly(pts, True)
            c.drawPath(p, P(HOLC[g], 0.55))
            c.drawPath(p, P(mix(HOLC[g], '#000000', 0.3), 0.8, stroke=3))
            cx = sum(q[0] for q in pts) / 4
            cy = sum(q[1] for q in pts) / 4
            text(c, g, cx, cy + 22, 64, 'anton', mix(HOLC[g], '#000000', 0.45), 0.9)
        for x in range(160, 1800, 64):
            c.drawLine(x, 100, x + 20, 960, P('#5a4a32', 0.25, stroke=2))
        for y in range(100, 980, 64):
            c.drawLine(140, y, 1780, y + 10, P('#5a4a32', 0.25, stroke=2))
        rrect(c, 120, 80, 1800, 980, 6, P('#5a4a32', 0.6, stroke=6))
    return cached('oldmap', f)


def row_houses(c, x0, y, n, s=1.0, color='#4a3a34', lit=0.0):
    for i in range(n):
        x = x0 + i * 150 * s
        c.drawRect(skia.Rect(x, y - 260 * s, x + 140 * s, y), P(color))
        rrect(c, x - 4 * s, y - 272 * s, x + 144 * s, y - 252 * s, 3, P(mix(color, '#000000', 0.35)))
        for wy in (y - 230 * s, y - 140 * s):
            for wx in (x + 20 * s, x + 80 * s):
                c.drawRect(skia.Rect(wx, wy, wx + 40 * s, wy + 56 * s), P('#e8c07a' if lit > 0 and (i + int(wx)) % 3 == 0 else '#1a1f29'))
        c.drawRect(skia.Rect(x + 50 * s, y - 70 * s, x + 90 * s, y), P('#2a2420'))


def scene_c3(C):
    def Map(c, t, st):
        c.save()
        z = lerp(1.0, 1.6, eio(clamp(st / 4.0)))
        cam(c, 1060, 560, z)
        draw_img(c, old_map(), 0, 0)
        k = clamp((st - 1.6) / 0.4)
        if k > 0:
            c.drawCircle(1060, 560, 18, P('#ffffff', k))
            c.drawCircle(1060, 560, 34, P('#ffffff', 0.6 * k, stroke=4))
            text(c, 'YOU', 1060, 520, 34, 'black', '#ffffff', k, shadow=0.6)
        c.restore()
        text(c, 'CITY SURVEY MAP, LATE 1930S (ILLUSTRATION)', 960, 1010 - 130, 28, 'black', '#3a2e1e', clamp(st / 0.5))
        vignette(c, 0.35)

    def Graded(c, t, st):
        c.save()
        cam(c, 1060, 560, 1.15)
        draw_img(c, old_map(), 0, 0)
        c.restore()
        fill(c, '#000000', 0.25)
        x0, y0 = 1260, 300
        rrect(c, x0, y0, x0 + 520, y0 + 380, 14, P('#efe6d0', 0.96))
        for i, (g, lab) in enumerate((('A', 'BEST'), ('B', 'STILL DESIRABLE'), ('C', 'DEFINITELY DECLINING'), ('D', 'HAZARDOUS'))):
            k = pop(st, 0.2 + i * 0.25, 0.3)
            y = y0 + 70 + i * 85
            rrect(c, x0 + 30, y - 40, x0 + 100, y + 20, 8, P(HOLC[g], k))
            text(c, g, x0 + 65, y + 8, 46, 'anton', '#ffffff', k)
            text(c, lab, x0 + 125, y + 2, 34, 'black', '#2b2a26', k, align='left')
        stamp(c, 'HAZARDOUS', 760, 560, st - 1.4, size=120, color='#9e2a24', rot=-10)

    def Same(c, t, st):
        fill(c, '#0b0c10')
        vgrad(c, ['#141822', '#1c202a'], y1=760)
        c.drawRect(skia.Rect(0, 760, W, H), P('#101115'))
        row_houses(c, 120, 760, 5, 1.0, '#4a3a34')
        row_houses(c, 1060, 760, 5, 1.0, '#4a3a34')
        c.drawLine(960, 120, 960, 820, P('#ffffff', 0.3, stroke=3))
        for x, g in ((480, 'A'), (1420, 'D')):
            k = pop(st, 0.3 if g == 'A' else 0.8, 0.35)
            c.save()
            c.translate(x, 300)
            c.scale(k, k)
            rrect(c, -150, -70, 150, 50, 14, P(HOLC[g]))
            text(c, 'GRADE ' + g, 0, 10, 70, 'anton', '#ffffff')
            c.restore()
        k = clamp((t - C.L(2) - C.ld[2] * 0.6) / 0.4)
        pill(c, 'SAME HOUSES', 960, 150, 40, a=k, accent=RED)

    def Decades(c, t, st):
        fill(c, '#0b0c10')
        vgrad(c, ['#141822', '#1c202a'], y1=760)
        c.drawRect(skia.Rect(0, 760, W, H), P('#101115'))
        dark = clamp(st / 4.0)
        row_houses(c, 620, 760, 5, 0.9, mix('#4a3a34', '#1a1614', dark * 0.6))
        c.drawRect(skia.Rect(600, 200, 1340, 770), P(RED, 0.10))
        c.drawRect(skia.Rect(600, 200, 1340, 770), P(RED, 0.6, stroke=5))
        rnd = random.Random(7)
        for i in range(22):
            ph = (st * 0.35 + i / 22) % 1.0
            x = lerp(-60, W + 60, ph)
            yb = rnd.uniform(140, 300)
            y = yb - 120 * math.sin(math.pi * clamp((x - 520) / 900)) if 520 < x < 1420 else yb
            c.drawCircle(x, y, 22, P('#c9b25a'))
            text(c, '$', x, y + 11, 30, 'black', '#5a4a1a')
        decade = ['1940S', '1950S', '1960S', '1970S', '1980S'][min(4, int(st / 0.9))]
        headline(c, decade, 960, 900 - 30, 70, '#ffffff', clamp(st / 0.3))

    def Modern(c, t, st):
        draw_img(c, city_grid_bg('m2', 31), 0, 0)
        fill(c, '#000000', 0.35)
        headline(c, 'THE RED AREAS, 80 YEARS LATER', 640, 230, 54, '#ffffff', clamp(st / 0.4), maxw=1050)
        for i in range(4):
            x = 190 + i * 240
            k = pop(st, 0.2 + i * 0.15, 0.3)
            red = i < 3 and t > C.L(5) + 0.2 + i * 0.25
            c.save()
            c.translate(x + 100, 480)
            c.scale(k, k)
            rrect(c, -100, -110, 100, 110, 16, P(RED if red else '#2a2d35'))
            row_houses(c, -80, 80, 1, 0.9, '#20232b' if red else '#3a3f48')
            c.restore()
        if t > C.L(5):
            kk = clamp((t - C.L(5)) / 0.4)
            headline(c, '3 OUT OF 4', 640, 740, 130, RED, kk)
            text(c, 'STILL LOW- TO MODERATE-INCOME', 640, 810, 38, 'black', '#ffffff', kk)
        label_src(c, 'SOURCE: NCRC, HOLC "REDLINING" MAPS STUDY (2018)', y=880, x=640)

    def Gone(c, t, st):
        draw_img(c, city_grid_bg('m2', 31), 0, 0)
        fill(c, '#000000', 0.3)
        k = 1 - clamp(st / 1.2)
        if k > 0:
            draw_img(c, old_map(), 0, 0, alpha=k)
        pts = ZONES[3][1]
        p = skia.Path()
        p.addPoly(pts, True)
        c.drawPath(p, P(RED, 0.35, stroke=26, blur=10))
        c.drawPath(p, P(RED, 1.0, stroke=7))

    def Bus(c, t, st):
        fill(c, '#08090c')
        pts = [(260, 600), (700, 600), (700, 380), (1250, 380), (1250, 600), (1660, 600)]
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            n = int(math.hypot(x1 - x0, y1 - y0) / 30)
            for j in range(n):
                u = j / max(1, n)
                c.drawCircle(lerp(x0, x1, u), lerp(y0, y1, u), 5, P('#5a5f6c'))
        c.save()
        c.translate(260, 600)
        p = skia.Path()
        p.addPoly([(-50, -10), (0, -60), (50, -10)], True)
        c.drawPath(p, P(PAPER))
        c.drawRect(skia.Rect(-40, -12, 40, 50), P(PAPER))
        c.restore()
        text(c, 'HOME', 260, 700, 32, 'black', '#ffffff')
        rrect(c, 1590, 520, 1730, 650, 12, P('#62705e'))
        text(c, 'GROCERY', 1660, 700, 32, 'black', '#ffffff')
        for i, (a0, a1) in enumerate(((0, 2), (3, 5))):
            u = clamp((st - i * 1.6) / 1.6)
            seg = a0 + u * (a1 - a0)
            j = min(int(seg), len(pts) - 2)
            f = seg - j
            bx = lerp(pts[j][0], pts[j + 1][0], f)
            by = lerp(pts[j][1], pts[j + 1][1], f)
            if st > i * 1.6 - 0.2:
                rrect(c, bx - 60, by - 40, bx + 60, by + 20, 10, P('#2f5e8c'))
                text(c, 'BUS %d' % (i + 1), bx, by - 2, 28, 'black', '#ffffff')
        pill(c, 'TRANSFER', 1250, 330, 30, a=clamp((st - 1.4) / 0.3))

    def Life(c, t, st):
        fill(c, '#07080b')
        u = eout(clamp(st / 1.6))
        x0 = 330
        bar_h(c, x0, 360, 1260, 70, 0.92 * u, '#8ea0b4')
        bar_h(c, x0, 520, 1260, 70, 0.62 * u, RED)
        text(c, 'NEIGHBORHOOD A', x0, 340, 32, 'black', DIM, align='left')
        text(c, 'NEIGHBORHOOD B', x0, 500, 32, 'black', DIM, align='left')
        if u > 0.9:
            xa, xb = x0 + 1260 * 0.62, x0 + 1260 * 0.92
            k = clamp((st - 1.5) / 0.4)
            c.drawLine(xa, 640, xb, 640, P('#ffffff', k, stroke=4))
            c.drawLine(xa, 620, xa, 660, P('#ffffff', k, stroke=4))
            c.drawLine(xb, 620, xb, 660, P('#ffffff', k, stroke=4))
            text(c, 'UP TO 30 YEARS', (xa + xb) / 2, 720, 64, 'anton', '#ffffff', k)
        text(c, 'LIFE EXPECTANCY, SAME CITY', 960, 230, 54, 'anton', '#ffffff', clamp(st / 0.4))
        if t > C.L(9):
            pill(c, 'SAME CITY', 960, 820, 40, accent=RED, a=clamp((t - C.L(9)) / 0.3))
        label_src(c, 'SOURCE: NYU LANGONE CITY HEALTH DASHBOARD ANALYSIS (2019), CHICAGO', y=880)

    def Mail(c, t, st):
        c.save()
        cam(c, 960, 560, 1.0 + 0.04 * st)
        draw_img(c, interior('hall', wall='#2a2622', floor_='#16130f', seed=6), 0, 0)
        rrect(c, 700, 180, 1220, 770, 6, P('#3a2a20'))
        rrect(c, 740, 220, 1180, 460, 4, P('#2f2219'))
        rrect(c, 740, 500, 1180, 740, 4, P('#2f2219'))
        rrect(c, 880, 470, 1040, 492, 4, P('#8a7a5a'))
        u = ss(0.3, 1.4, st)
        y = lerp(470, 720, ss(1.1, 1.8, st))
        rot = lerp(0, 70, ss(1.1, 1.8, st))
        c.save()
        c.translate(960 + lerp(-60, 0, u), y)
        c.rotate(rot)
        if u > 0:
            envelope(c, 0, 0, 0.45)
        c.restore()
        c.restore()
        lamp_glow(c, 960, 300, 0.6)
        grain(c, t)

    shots = [(0, Map), (C.cut(1), Graded), (C.cut(2), Same), (C.cut(3), Decades), (C.cut(4), Modern), (C.cut(6), Gone),
             (C.cut(7), Bus), (C.cut(8), Life), (C.cut(10), Mail)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C4: AGE 12 - THE LETTER =======================
def kitchen_bg():
    return interior('kitchen', wall='#262a30', floor_='#17181c', window=(1420, 200, 1720, 460, '#0e121a'), seed=11)


def scene_c4(C):
    def Env(c, t, st):
        fill(c, '#0b0c10')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 480, 900, [('#2a2418', 0.8), ('#0b0c10', 0)])))
        o = ss(0.5, 1.6, st)
        envelope(c, 960, 560, 1.6, rot=-3, open_=o)
        if o > 0.6:
            k = clamp((o - 0.6) / 0.4)
            c.save()
            c.translate(960, 560)
            c.rotate(-3)
            c.scale(1.6, 1.6)
            text(c, 'HOUSING CHOICE', 0, -186 - 150 * o + 150, 26, 'black', '#2b3f66', k)
            text(c, 'VOUCHER', 0, -160 - 150 * o + 150, 26, 'black', '#2b3f66', k)
            c.restore()
        vignette(c, 0.5)

    def Voucher(c, t, st):
        fill(c, '#08090c')
        rrect(c, 160, 260, 760, 760, 24, P('#2a1c1e'))
        row_houses(c, 200, 700, 3, 0.95, '#3a2a28')
        text(c, 'YOUR BLOCK', 460, 820, 40, 'black', '#ffffff')
        rrect(c, 1160, 260, 1760, 760, 24, P('#1d2a24'))
        for i in range(3):
            x = 1240 + i * 170
            c.drawRect(skia.Rect(x, 560, x + 130, 700), P('#5d6a72'))
            p = skia.Path()
            p.addPoly([(x - 10, 560), (x + 65, 490), (x + 140, 560)], True)
            c.drawPath(p, P('#4a5560'))
            c.drawCircle(x + 150, 600, 46, P('#3f6a4a'))
            c.drawRect(skia.Rect(x + 146, 640, x + 154, 700), P('#3a2f26'))
        text(c, 'LESS POVERTY', 1460, 820, 40, 'black', '#ffffff')
        u = eout(clamp((st - 0.4) / 1.2))
        c.drawLine(800, 500, lerp(800, 1110, u), 500, P(RED, stroke=10))
        if u > 0.95:
            p = skia.Path()
            p.addPoly([(1110, 470), (1150, 500), (1110, 530)], True)
            c.drawPath(p, P(RED))
        pill(c, 'HELP WITH RENT', 960, 420, 36, accent=RED, a=clamp((st - 1.2) / 0.4))

    def Kitchen(c, t, st):
        c.save()
        cam(c, 800, 620, 1.12 + 0.03 * st)
        draw_img(c, kitchen_bg(), 0, 0)
        table(c, 520, 1160, 700)
        chair_side(c, 600, 690)
        mom(c, 600, 820, 290, pose=dict(POSE_DESK, rarm=70, rarm2=120))
        desk_lamp(c, 1000, 684)
        c.save()
        c.translate(820, 640)
        c.rotate(-20)
        rrect(c, -70, -50, 70, 50, 4, P(PAPER))
        for k in range(4):
            c.drawLine(-50, -30 + k * 18, 40, -30 + k * 18, P('#8a8070', stroke=3))
        c.restore()
        you(c, 1440, 770, 230, kid=True, flip=True, alpha=0.9)
        c.restore()
        lamp_glow(c, 1070, 560, 0.95)
        grain(c, t)

    def Nineties(c, t, st):
        fill(c, '#08090c')
        headline(c, '1990S: A FEDERAL EXPERIMENT', 960, 190, 70, '#ffffff', clamp(st / 0.4))
        rnd = random.Random(4)
        split = ss(1.2, 2.6, st)
        for i in range(160):
            x = 760 + rnd.uniform(-300, 300)
            y = 520 + rnd.uniform(-200, 200)
            grp = i % 2
            tx = (520 if grp == 0 else 1400) + rnd.uniform(-220, 220)
            px = lerp(x, tx, split)
            colr = RED if grp == 0 else '#8ea0b4'
            house_mini(c, px, y, 0.32, mix('#8a8f9a', colr, split))
        if split > 0.5:
            k = clamp((split - 0.5) * 2)
            text(c, 'GOT A VOUCHER TO MOVE', 520, 820, 36, 'black', RED, k)
            text(c, 'DID NOT', 1400, 820, 36, 'black', '#8ea0b4', k)
        label_src(c, 'MOVING TO OPPORTUNITY: 4,604 FAMILIES, 1994-1998 (HUD)', y=880)

    def Years(c, t, st):
        fill(c, '#08090c')
        g = eio(clamp((st - 0.3) / 2.5))
        for i in range(5):
            x = 400 + i * 280
            h = lerp(150, 300, g)
            person(c, x, 760, h, kid=g < 0.5, band=(i == 2), body=['#6f6a62', '#5d6a72', GRAY, '#62705e', '#7a6a5a'][i],
                   pose=pose_walk(st + i * 0.2, 0.8, 0.3))
        c.drawLine(200, 830, 1720, 830, P('#3a3e48', stroke=4))
        p = skia.Path()
        p.addPoly([(1720, 812), (1760, 830), (1720, 848)], True)
        c.drawPath(p, P('#3a3e48'))
        text(c, 'YEARS LATER', 960, 230, 70, 'anton', '#ffffff', clamp(st / 0.4))

    def Guess(c, t, st):
        guess_card(c, st, 'IF THEY MOVED BEFORE AGE 13,', 'HOW MUCH MORE DID THEY EARN AS ADULTS?')

    def Reveal(c, t, st):
        fill(c, '#07080b')
        u = eout(clamp(st / 1.2))
        yb = 800
        bar_v(c, 300, yb, 220, 290, u, '#8ea0b4')
        bar_v(c, 640, yb, 220, 290 * 1.31, u, RED)
        text(c, 'STAYED', 410, yb + 50, 32, 'black', DIM)
        text(c, 'MOVED BEFORE 13', 750, yb + 50, 32, 'black', DIM)
        text(c, '+%d%%' % int(round(31 * u)), 750, yb - 290 * 1.31 * u - 30, 110, 'anton', RED, clamp(st / 0.3), shadow=0.4)
        text(c, 'AVERAGE YEARLY EARNINGS IN THEIR MID-20S', 580, 200, 34, 'black', '#ffffff', clamp(st / 0.4))
        if t > C.L(7):
            k = back((t - C.L(7)) / 0.4)
            c.save()
            c.translate(1080, 560)
            c.scale(k, k)
            p = skia.Path()
            p.addPoly([(-90, -10), (0, -50), (90, -10), (0, 30)], True)
            c.drawPath(p, P('#ffffff'))
            c.drawRect(skia.Rect(-50, 10, 50, 50), P('#ffffff'))
            c.drawLine(70, -10, 76, 50, P(RED, stroke=5))
            c.restore()
            text(c, 'MORE WENT TO COLLEGE', 1080, 680, 34, 'black', '#ffffff', clamp((t - C.L(7)) / 0.4))
        label_src(c, 'SOURCE: AMERICAN ECONOMIC REVIEW (2016), MOVING TO OPPORTUNITY', y=880, x=640)

    def Half(c, t, st):
        fill(c, '#08090c')
        u = eio(ss(0.4, 1.8, st))
        nm = ns = 0
        for i in range(100):
            r_, c_ = divmod(i, 10)
            moved = (i * 37) % 100 < 48
            x, y = 600 + c_ * 80, 280 + r_ * 56
            if moved:
                rr, cc = divmod(nm, 8)
                tx, ty = 1150 + cc * 80, 300 + rr * 70
                nm += 1
            else:
                rr, cc = divmod(ns, 8)
                tx, ty = 220 + cc * 80, 300 + rr * 70
                ns += 1
            house_mini(c, lerp(x, tx, u), lerp(y, ty, u), 0.42, mix('#5a5f6c', RED if moved else '#5a5f6c', u))
        if u > 0.9:
            k = clamp((u - 0.9) * 10)
            text(c, 'MOVED', 1430, 790, 36, 'black', RED, k)
            text(c, 'STAYED', 500, 790, 36, 'black', DIM, k)
        headline(c, 'ABOUT HALF MOVED', 960, 160, 70, '#ffffff', clamp(st / 0.4))
        label_src(c, 'MTO VOUCHER TAKE-UP: ABOUT 48% (HUD)', y=900 - 30)

    def Leave(c, t, st):
        fill(c, '#0b0c10')
        cards = [('GRANDMA', 0.2), ('YOUR SCHOOL', 0.9), ('YOUR FRIENDS', 1.6)]
        for i, (lab, t0) in enumerate(cards):
            k = eout(clamp((st - t0) / 0.5))
            if k <= 0:
                continue
            x = 400 + i * 560
            c.save()
            c.translate(x, 500 + (1 - k) * 600)
            c.rotate([-5, 3, -2][i])
            rrect(c, -230, -260, 230, 260, 8, P('#e9e3d6'))
            c.drawRect(skia.Rect(-200, -230, 200, 150), P('#1d2028'))
            if i == 0:
                grandma(c, 0, 130, 300)
            elif i == 1:
                row_houses(c, -180, 140, 2, 1.0, '#5a4038')
                rrect(c, -190, -200, 190, -150, 6, P('#2b3f66'))
                text(c, 'SCHOOL', 0, -160, 36, 'anton', '#ffffff')
            else:
                for j in range(3):
                    other(c, -120 + j * 120, 140, 220, body=['#62705e', '#7a6a5a', FRIEND][j], kid=True,
                          pose=pose_walk(st + j, 0.5, 0.3))
            text(c, lab, 0, 220, 40, 'anton', '#2b2a26')
            c.restore()

    def Choice(c, t, st):
        fill(c, '#06070a')
        # left: go (quiet street, trees); right: stay (your block, porch light)
        c.save()
        c.clipRect(skia.Rect(0, 0, 958, H))
        vgrad(c, ['#2a3546', '#55606c'], y1=760)
        c.drawRect(skia.Rect(0, 760, 958, H), P('#2a2e33'))
        for i in range(4):
            x = 80 + i * 230
            c.drawRect(skia.Rect(x, 560, x + 150, 760), P('#6d7680'))
            p = skia.Path()
            p.addPoly([(x - 10, 560), (x + 75, 480), (x + 160, 560)], True)
            c.drawPath(p, P('#58616b'))
            c.drawCircle(x + 190, 620, 50, P('#3f6a4a'))
        c.restore()
        c.save()
        c.clipRect(skia.Rect(962, 0, W, H))
        c.translate(962, 0)
        street(c, t, 'dusk', pan=HOME_X - 400, lamps_on=1.0, porch=1.0)
        c.restore()
        c.drawRect(skia.Rect(956, 0, 964, H), P('#ffffff', 0.8))
        pulse = 0.5 + 0.5 * math.sin(st * 3)
        for x, lab, a in ((480, 'GO', pulse), (1440, 'STAY', 1 - pulse)):
            rrect(c, x - 170, 190, x + 170, 330, 24, P(RED if a > 0.5 else '#15171d', 0.9))
            rrect(c, x - 170, 190, x + 170, 330, 24, P('#ffffff', 0.4 + 0.6 * a, stroke=4))
            text(c, lab, x, 300, 110, 'anton', '#ffffff')
        mom(c, 880, 860, 300, flip=False, pose=dict(rarm=60, rarm2=80))
        you(c, 1040, 860, 240, kid=True, flip=True)
        vignette(c, 0.4)

    shots = [(0, Env), (C.cut(1), Voucher), (C.cut(2), Kitchen), (C.cut(3), Nineties), (C.cut(4), Years), (C.cut(5), Guess),
             (C.cut(6), Reveal), (C.cut(8), Half), (C.cut(9), Leave), (C.cut(10), Choice)]
    return lambda c, t: run_shots(c, t, shots)


def house_mini(c, x, y, s, color, a=1.0):
    p = skia.Path()
    p.addPoly([(x - 60 * s, y - 20 * s), (x, y - 70 * s), (x + 60 * s, y - 20 * s)], True)
    c.drawPath(p, P(color, a))
    c.drawRect(skia.Rect(x - 45 * s, y - 22 * s, x + 45 * s, y + 40 * s), P(color, a))
    c.drawRect(skia.Rect(x - 12 * s, y + 8 * s, x + 12 * s, y + 40 * s), P('#0b0d12', a))


# ======================= C5: AGE 13 - STAYING =======================
def scene_c5(C):
    def Calls(c, t, st):
        c.save()
        cam(c, 700, 600, 1.1)
        draw_img(c, kitchen_bg(), 0, 0)
        table(c, 300, 900, 700)
        chair_side(c, 420, 690)
        mom(c, 420, 820, 290, pose=dict(POSE_DESK, rarm=150, rarm2=235))
        desk_lamp(c, 760, 684)
        c.restore()
        lamp_glow(c, 820, 560, 0.9)
        c.save()
        phone_big(c, 1420, 520, 1.15, rot=4)
        clip_screen(c)
        text(c, 'RECENT CALLS', -110, -236, 28, 'black', '#ffffff', align='left')
        labs = ['NO VOUCHERS', 'ALREADY RENTED', 'NO VOUCHERS', 'NOT ACCEPTED', 'NO VOUCHERS', 'CALL BACK?', 'NO VOUCHERS']
        sc = -(st * 40) % 80
        for i, lab in enumerate(labs):
            y = -170 + i * 80 + sc * 0
            k = clamp((st - i * 0.45) / 0.3)
            if k <= 0:
                continue
            c.drawCircle(-100, y, 22, P('#3a4560', k))
            text(c, 'LANDLORD', -66, y - 4, 22, 'bold', '#9fb3d1', k, align='left')
            text(c, lab, -66, y + 22, 22, 'black', RED if 'NO' in lab else '#ffffff', k, align='left')
        c.restore()
        grain(c, t)

    def Doors(c, t, st):
        fill(c, '#08090c')
        for i in range(4):
            x = 330 + i * 420
            shut = i < 3 and st > 0.5 + i * 0.5
            rrect(c, x - 130, 260, x + 130, 720, 6, P('#1d1f26'))
            if shut:
                rrect(c, x - 116, 274, x + 116, 720, 4, P('#4a3a2e'))
                c.drawCircle(x + 80, 500, 9, P('#a89a7a'))
                k = clamp((st - 0.5 - i * 0.5) / 0.2)
                c.drawLine(x - 70, 420, x + 70, 560, P(RED, k, stroke=16))
                c.drawLine(x + 70, 420, x - 70, 560, P(RED, k, stroke=16))
            else:
                c.drawRect(skia.Rect(x - 116, 274, x + 116, 720), P(WARM, 0.7))
                p = skia.Path()
                p.addPoly([(x - 116, 274), (x - 60, 300), (x - 60, 700), (x - 116, 720)], True)
                c.drawPath(p, P('#4a3a2e'))
        k = clamp((st - 2.0) / 0.4)
        headline(c, '3 OUT OF 4 SAID NO', 960, 170, 80, '#ffffff', k)
        label_src(c, 'IN SOME CITIES. SOURCE: URBAN INSTITUTE FOR HUD, LANDLORD ACCEPTANCE OF VOUCHERS (2018)', y=860)

    def Paper(c, t, st):
        c.save()
        cam(c, 760, 640, 1.35 + 0.03 * st)
        draw_img(c, kitchen_bg(), 0, 0)
        table(c, 300, 1100, 700)
        chair_side(c, 520, 690)
        mom(c, 520, 820, 290, pose=dict(POSE_DESK, larm=60, larm2=80, rarm=60, rarm2=80))
        desk_lamp(c, 960, 684)
        c.save()
        c.translate(740, 650)
        rrect(c, -90, -60, 90, 60, 4, P(PAPER))
        seal(c, 50, 25, 18)
        for k in range(3):
            c.drawLine(-70, -36 + k * 18, 30, -36 + k * 18, P('#8a8070', stroke=3))
        c.restore()
        c.restore()
        lamp_glow(c, 1000, 560, 1.0)
        grain(c, t)

    def Expire(c, t, st):
        fill(c, '#08090c')
        n = max(0, 9 - int(st * 3.2))
        headline(c, 'VOUCHER EXPIRES IN', 960, 260, 60, '#ffffff', clamp(st / 0.3), 'black')
        text(c, '%d DAYS' % n if n > 0 else '0 DAYS', 960, 560, 220, 'anton', RED if n < 4 else '#ffffff', 1, shadow=0.4)
        stamp(c, 'EXPIRED', 960, 760, st - 2.9, size=110, color=RED, rot=-6)

    def Stay(c, t, st):
        c.save()
        cam(c, 900, 640, 1.35)
        pan = HOME_X - 700 + 30 * st
        street(c, t, 'dusk', pan=pan, lamps_on=1.0, porch=1.0)
        c.translate(-pan, 0)
        grandma(c, HOME_X + 50, GROUND - 90, 175)
        you(c, HOME_X - 60, GROUND - 40, 150, kid=True, pose=dict(POSE_SIT, larm=30, larm2=70))
        fk = clamp((t - C.L(5)) / 0.8)
        if fk > 0:
            other(c, lerp(HOME_X + 500, HOME_X + 120, fk), GROUND + 50, 150, body=FRIEND, kid=True, pose=pose_walk(st, 1.2, 0.6 * (1 - fk)), flip=True)
            other(c, lerp(HOME_X + 600, HOME_X + 220, fk), GROUND + 50, 150, body='#7a6a5a', kid=True, pose=pose_walk(st + 0.3, 1.2, 0.6 * (1 - fk)), flip=True)
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    def Chart(c, t, st):
        fill(c, '#07080b')
        u = eout(clamp(st / 1.2))
        yb = 760
        bar_v(c, 420, yb, 260, 360, u, RED)
        bar_v(c, 1240, yb, 260, 360, 0.02 * u, '#8ea0b4')
        text(c, '+31%', 550, yb - 360 * u - 30, 100, 'anton', RED, clamp(st / 0.3))
        text(c, 'NO GAIN', 1370, yb - 60, 80, 'anton', '#ffffff', clamp((st - 0.6) / 0.4))
        text(c, 'MOVED BEFORE 13', 550, yb + 50, 34, 'black', DIM)
        text(c, 'MOVED AFTER 13', 1370, yb + 50, 34, 'black', DIM)
        text(c, 'ADULT EARNINGS VS. KIDS WHO STAYED', 960, 200, 40, 'black', '#ffffff', clamp(st / 0.4))
        label_src(c, 'SOURCE: AMERICAN ECONOMIC REVIEW (2016), MOVING TO OPPORTUNITY', y=880)

    def Porch(c, t, st):
        c.save()
        cam(c, 760, 640, 1.25)
        pan = HOME_X - 600
        street(c, t, 'night', pan=pan, lamps_on=1.0, porch=1.0)
        c.translate(-pan, 0)
        you(c, HOME_X + 520 - 60 * st, GROUND + 50, 160, pose=pose_walk(st, 1.3), flip=True)
        c.drawRect(skia.Rect(HOME_X + 120, GROUND - 360, HOME_X + 170, GROUND - 270), P(WARM, 0.25))
        c.restore()
        vignette(c, 0.55)
        grain(c, t)

    def Hard(c, t, st):
        fill(c, '#06070a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 1000, [('#2a1216', 0.8), ('#06070a', 0)])))
        k = clamp((st - 0.6) / 0.4)
        age_tiles(c, st, AGES, y=520, sp=172, glow={5, 6, 7, 8} if k > 0 else None)
        headline(c, 'THE HARDEST YEARS', 960, 300, 110, '#ffffff', k)
        if k > 0:
            x0 = 960 + (5 - 4.5) * 172 - 80
            x1 = 960 + (8 - 4.5) * 172 + 80
            c.drawLine(x0, 620, x1, 620, P(RED, k, stroke=5))

    def Birthday(c, t, st):
        c.save()
        cam(c, 900, 640, 1.2 + 0.03 * st)
        pan = 1400
        street(c, t, 'dusk', pan=pan, lamps_on=1.0)
        c.translate(-pan, 0)
        other(c, 2200, GROUND + 40, 178, body=OLDER, pose=POSE_WAVE, flip=True)
        yx = 1840 + 40 * st
        you(c, yx, GROUND + 52, 160, pose=dict(pose_walk(st, 1.1, 0.5), rarm=150, rarm2=165))
        bx, by = yx + 30 + 6 * math.sin(st * 2), GROUND - 330
        c.drawLine(yx + 34, GROUND - 120, bx, by + 50, P('#d9d4c4', stroke=2))
        c.drawOval(skia.Rect(bx - 44, by - 56, bx + 44, by + 50), P(RED))
        text(c, '14', bx, by + 16, 50, 'anton', '#ffffff')
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    shots = [(0, Calls), (C.cut(1), Doors), (C.cut(2), Paper), (C.cut(3), Expire), (C.cut(4), Stay), (C.cut(6), Chart),
             (C.cut(8), Porch), (C.cut(9), Hard), (C.cut(10), Birthday)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C6: AGE 14 - THE CORNER =======================
NET = network(seed=12, n=90, cx=960, cy=500, rx=760, ry=300)
_cl = [i for i, (x, y) in enumerate(NET[0]) if (x - 1250) ** 2 + ((y - 470) * 1.6) ** 2 < 210 ** 2]
CLUSTER = set(_cl)


def _bfs_depth(start):
    nodes, edges = NET
    adj = {i: [] for i in range(len(nodes))}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    d = {start: 0}
    q = [start]
    while q:
        u = q.pop(0)
        for v in adj[u]:
            if v not in d:
                d[v] = d[u] + 1
                q.append(v)
    return d


DEPTH = _bfs_depth(sorted(CLUSTER)[0] if CLUSTER else 0)


def draw_net(c, st, reveal=1.0, red=0.0, spread=None, dim_others=0.0):
    nodes, edges = NET
    for a, b in edges:
        k = clamp(reveal * 1.6 - (a % 17) / 17.0)
        if k <= 0:
            continue
        x0, y0 = nodes[a]
        x1, y1 = nodes[b]
        hot = red > 0 and a in CLUSTER and b in CLUSTER
        if spread is not None:
            da, db = DEPTH.get(a, 99), DEPTH.get(b, 99)
            hot = max(da, db) <= spread
        c.drawLine(x0, y0, x1, y1, P(RED if hot else '#3a3f4c', (0.9 if hot else 0.6 * (1 - dim_others)) * k, stroke=4 if hot else 2))
    for i, (x, y) in enumerate(nodes):
        k = clamp(reveal * 1.6 - (i % 23) / 23.0)
        if k <= 0:
            continue
        hot = red > 0 and i in CLUSTER
        if spread is not None:
            hot = DEPTH.get(i, 99) <= spread
        colr = mix('#8a92a3', RED, red if hot and spread is None else (1.0 if hot else 0.0))
        c.drawCircle(x, y, 12 if hot else 9, P(colr, k * (1 if hot else 1 - 0.6 * dim_others)))


def scene_c6(C):
    def Call(c, t, st):
        c.save()
        cam(c, 900, 640, 1.25 + 0.03 * st)
        pan = 1400
        street(c, t, 'dusk', pan=pan, lamps_on=1.0)
        c.translate(-pan, 0)
        other(c, 2200, GROUND + 40, 182, body=OLDER, pose=POSE_WAVE if int(st * 1.5) % 2 == 0 else dict(rarm=130, rarm2=150), flip=True)
        you(c, 1880 + 25 * st, GROUND + 52, 165, pose=pose_walk(st, 1.0, 0.5))
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    def Flash(c, t, st):
        c.save()
        cam(c, 960, 640, 1.2)
        pan = 900 + 40 * st
        street(c, t, 'day', pan=pan, lamps_on=0.0)
        c.translate(-pan, 0)
        x = 1650 - 50 * st
        other(c, x, GROUND + 50, 150, body=OLDER, pose=dict(pose_walk(st, 1.1, 0.5), larm=30, larm2=40), flip=True, kid=True)
        you(c, x + 70, GROUND + 52, 110, kid=True, pose=dict(pose_walk(st + 0.2, 1.4, 0.6), rarm=-40, rarm2=-50), flip=True)
        c.restore()
        fill(c, '#8a6a40', 0.28)
        vignette(c, 0.6)
        pill(c, 'AGE 7', 960, 200, 40, a=clamp(st / 0.3))

    def Offer(c, t, st):
        fill(c, '#07080b')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 900, [('#2a2418', 0.7), ('#07080b', 0)])))
        c.save()
        cam(c, 960, 700, 1.0 + 0.02 * st)
        other(c, 620, 1060, 560, body=OLDER, pose=dict(rarm=70, rarm2=95))
        you(c, 1300, 1060, 520, flip=True)
        c.restore()
        k = clamp((st - 0.6) / 0.5)
        bob = math.sin(st * 2.5) * 8
        c.save()
        c.translate(960, 420 + bob)
        for i in range(5):
            rrect(c, -90, -i * 14, 90, -i * 14 + 12, 2, P('#5f6b55' if i % 2 else '#4e5946', 0.85 * k))
        c.restore()
        text(c, '?', 960, 330 + bob, 90, 'anton', '#ffffff', k * 0.8)
        vignette(c, 0.6)

    def Wanted(c, t, st):
        c.save()
        cam(c, 960, 640, 1.4 + 0.02 * st)
        pan = 1700
        street(c, t, 'dusk', pan=pan, lamps_on=1.0)
        c.translate(-pan, 0)
        for i, (x, b) in enumerate(((2140, OLDER), (2230, '#5d6a72'), (2310, '#62705e'), (2050, '#7a6a5a'))):
            other(c, x, GROUND + 44, 172, body=b, flip=i % 2 == 1, pose=dict(larm=10 + 5 * math.sin(st + i), rarm=-8))
        you(c, 1900 + 15 * st, GROUND + 52, 165)
        c.restore()
        k = clamp((st - 0.8) / 0.5)
        c.drawArc(skia.Rect(1100, 380, 1700, 940), 150, 240, False, P(WARM, 0.35 * k, stroke=5))
        vignette(c, 0.55)
        grain(c, t)

    def Net(c, t, st):
        fill(c, '#07080b')
        red = ss(C.L(5) + 0.2, C.L(5) + 1.2, t)
        draw_net(c, st, reveal=clamp(st / 2.0), red=red, dim_others=0.3 * red)
        text(c, 'WHO GETS SHOT, AND WHO THEY SPEND TIME WITH', 680, 170, 36, 'black', '#ffffff', clamp(st / 0.4))
        if red > 0:
            c.drawOval(skia.Rect(1000, 300, 1500, 640), P(RED, 0.6 * red, stroke=4))
            text(c, '70% OF PEOPLE SHOT AND WOUNDED', 760, 860 - 40, 44, 'anton', RED, red)
        label_src(c, 'ILLUSTRATION. SOURCE: SOCIAL SCIENCE & MEDICINE (2015), SIX YEARS OF CHICAGO DATA', y=880)

    def Spread(c, t, st):
        fill(c, '#07080b')
        draw_net(c, st, reveal=1.0, spread=st * 2.2, dim_others=0.2)
        text(c, 'IT SPREADS THROUGH WHO YOU KNOW', 960, 170, 50, 'anton', '#ffffff', clamp(st / 0.4))

    pop_dots = dots_city(seed=8, n=1100)
    rnd = random.Random(15)
    centers = [(rnd.uniform(300, 1600), rnd.uniform(250, 800)) for _ in range(9)]
    red_dots = [(cx + rnd.gauss(0, 18), cy + rnd.gauss(0, 18)) for cx, cy in centers for _ in range(7)]

    def City(c, t, st):
        fill(c, '#07080b')
        k = clamp(st / 0.8)
        pth = skia.Path()
        for x, y in pop_dots:
            pth.addCircle(x, y, 5)
        c.drawPath(pth, P('#5a6070', 0.8 * k))
        rk = clamp((st - 0.8) / 0.6)
        for x, y in red_dots:
            c.drawCircle(x, y, 7, P(RED, rk))
        rrect(c, 560, 120, 1360, 230, 20, P('#07080b', 0.85))
        headline(c, 'LESS THAN 6% OF THE CITY', 960, 205, 80, '#ffffff', clamp(st / 0.4))
        label_src(c, 'ILLUSTRATION. SOURCE: SOCIAL SCIENCE & MEDICINE (2015), CHICAGO', y=880)

    def Odds(c, t, st):
        fill(c, '#07080b')
        cl = [(1260 + 120 * math.cos(a), 520 + 90 * math.sin(a)) for a in [i * 0.9 for i in range(7)]]
        for i, (x, y) in enumerate(cl):
            for j in range(i):
                if (i + j) % 3 == 0:
                    c.drawLine(x, y, cl[j][0], cl[j][1], P(RED, 0.6, stroke=3))
        for x, y in cl:
            c.drawCircle(x, y, 14, P(RED))
        yx = 760 - 160 * ss(C.L(8) + C.ld[8] * 0.5, C.E(8), t)
        reach = ss(0.4, 1.4, st) * (1 - ss(C.L(8) + C.ld[8] * 0.45, C.L(8) + C.ld[8] * 0.6, t))
        if reach > 0:
            c.drawLine(yx, 520, lerp(yx, 1140, reach), 520, P('#ffffff', 0.7, stroke=4))
        c.drawCircle(yx, 520, 20, P('#ffffff'))
        c.drawCircle(yx, 520, 30, P(RED, stroke=5))
        text(c, 'YOU', yx, 590, 36, 'black', '#ffffff')
        text(c, 'STEP IN: YOUR ODDS CHANGE', 1260, 330, 38, 'black', RED, clamp(st / 0.4))
        text(c, 'STAY OUT', yx, 420, 44, 'anton', '#ffffff', ss(C.L(8) + C.ld[8] * 0.5, C.E(8), t))

    def Home(c, t, st):
        c.save()
        cam(c, 960, 640, 1.15)
        pan = 1300 - 20 * st
        street(c, t, 'dusk', pan=pan, lamps_on=1.0, porch=1.0, mode2='night', mix_k=0.4)
        c.translate(-pan, 0)
        other(c, 2200, GROUND + 40, 182, body=OLDER, flip=True)
        you(c, 1980 - 60 * st, GROUND + 52, 165, pose=pose_walk(st, 1.2), flip=True)
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    def NoAnswer(c, t, st):
        fill(c, '#040506')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 800, [('#1b2333', 0.9), ('#040506', 0)])))
        c.save()
        phone_big(c, 960, 500, 1.1, rot=-3)
        clip_screen(c)
        text(c, 'CALLS', -110, -236, 30, 'black', '#ffffff', align='left')
        for i in range(6):
            k = clamp((st - 0.3 - i * 0.4) / 0.25)
            if k <= 0:
                continue
            y = -170 + i * 76
            c.drawCircle(-100, y, 22, P('#3a4560', k))
            text(c, 'OUTGOING CALL', -66, y - 4, 22, 'bold', '#9fb3d1', k, align='left')
            text(c, 'NO ANSWER', -66, y + 22, 24, 'black', RED, k, align='left')
        c.restore()
        pill(c, '6 WEEKS LATER', 960, 130 + 30, 40, a=clamp(st / 0.4))
        vignette(c, 0.6)

    shots = [(0, Call), (C.cut(1), Flash), (C.cut(2), Offer), (C.cut(3), Wanted), (C.cut(4), Net), (C.cut(6), Spread),
             (C.cut(7), City), (C.cut(8), Odds), (C.cut(9), Home), (C.cut(10), NoAnswer)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C7: AGE 15 - THE CANDLES =======================
def candle(c, x, y, h, t, seed=0, color='#d9d4c4'):
    rrect(c, x - 14, y - h, x + 14, y, 4, P(color))
    fl = 1 + 0.15 * noise1(t * 9, seed)
    c.drawOval(skia.Rect(x - 6, y - h - 26 * fl, x + 6, y - h + 2), P('#ffcf6a'))
    c.drawOval(skia.Rect(x - 3, y - h - 14 * fl, x + 3, y - h), P('#fff6dc'))
    c.drawCircle(x, y - h - 10, 40, P('#ffb347', 0.25, blur=18))


def tshirt(c, x, y, s, label='', a=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    p = skia.Path()
    p.addPoly([(-60, -100), (-20, -110), (0, -96), (20, -110), (60, -100), (100, -60), (70, -36), (56, -50), (56, 100),
               (-56, 100), (-56, -50), (-70, -36), (-100, -60)], True)
    c.drawPath(p, P('#e9e6e0', a))
    c.drawCircle(0, -30, 34, P('#5a6070', a))
    c.drawCircle(0, -42, 12, P('#c9ced8', a))
    rrect(c, -16, -30, 16, -6, 8, P('#c9ced8', a))
    if label:
        text(c, label, 0, 50, 30, 'anton', '#2b2a26', a)
    c.restore()


def scene_c7(C):
    def Memorial(c, t, st):
        fill(c, '#040506')
        z = 2.1 + 0.1 * st + 0.5 * ss(C.L(1) - 0.2, C.L(1) + 0.8, t)
        fx = 2130 - 1500
        c.save()
        cam(c, fx + 40, GROUND - 10, z)
        street(c, t, 'night', pan=1500, lamps_on=1.0)
        for i in range(9):
            candle(c, fx - 70 + i * 20 + (i % 2) * 6, GROUND + 42 + (i % 3) * 6, 22 + (i % 4) * 6, t, i,
                   ['#d9d4c4', '#c9483f', '#d9d4c4', '#c9b25a'][i % 4])
        for i in range(5):
            c.drawCircle(fx + 70 + i * 9, GROUND + 40, 7, P(['#c9483f', '#e9e3d6', '#c9b25a'][i % 3]))
        c.drawRect(skia.Rect(fx - 9, GROUND - 330, fx + 9, GROUND + 40), P('#2c2f36'))
        c.drawRect(skia.Rect(fx + 5, GROUND - 330, fx + 9, GROUND + 40), P('#4a4f5a'))
        for yy in (GROUND - 175, GROUND - 275):
            c.drawRect(skia.Rect(fx - 30, yy, fx + 30, yy + 8), P('#8a8578'))
        tshirt(c, fx + 2, GROUND - 120, 0.42, 'FOREVER 17' if t > C.L(1) - 0.3 else '', rot=-4)
        tshirt(c, fx + 2, GROUND - 230, 0.36, '', rot=3)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Places(c, t, st):
        fill(c, '#06070a')
        for i in range(3):
            t0 = i * (C.ld[2] / 3.0)
            k = eout(clamp((st - t0) / 0.5))
            if k <= 0:
                continue
            x0 = 80 + i * 600
            c.save()
            c.translate((1 - k) * 300, 0)
            rrect(c, x0, 220, x0 + 560, 820, 18, P('#11131a', k))
            c.save()
            c.clipRect(skia.Rect(x0, 220, x0 + 560, 820))
            vgrad(c, ['#0a0d16', '#1a1d28'], x0=x0, x1=x0 + 560, y0=220, y1=820)
            if i == 0:
                c.drawRect(skia.Rect(x0 + 120, 480, x0 + 126, 760), P('#5a5f68'))
                rrect(c, x0 + 96, 470, x0 + 150, 516, 4, P('#1c3a58'))
                rrect(c, x0 + 220, 650, x0 + 480, 672, 4, P('#3a3d44'))
                c.drawRect(skia.Rect(x0 + 240, 672, x0 + 252, 760), P('#3a3d44'))
                c.drawRect(skia.Rect(x0 + 448, 672, x0 + 460, 760), P('#3a3d44'))
                lab = 'THE BUS STOP'
            elif i == 1:
                c.drawRect(skia.Rect(x0 + 380, 360, x0 + 394, 760), P('#3a3d44'))
                rrect(c, x0 + 280, 330, x0 + 400, 410, 4, P('#d9d4c4'))
                c.drawArc(skia.Rect(x0 + 280, 400, x0 + 340, 430), 0, 180, False, P(RED, stroke=4))
                c.drawCircle(x0 + 180, 740, 22, P('#c86a2a'))
                lab = 'THE COURT'
            else:
                c.drawRect(skia.Rect(x0 + 140, 330, x0 + 420, 620), P('#e8c07a', 0.75))
                c.drawLine(x0 + 280, 330, x0 + 280, 620, P('#2a2420', stroke=8))
                c.drawLine(x0 + 140, 475, x0 + 420, 475, P('#2a2420', stroke=8))
                tint_begin(c, '#1a1410', 0.85)
                person(c, x0 + 220, 720, 260, band=False)
                c.restore()
                lab = "HIS MOM'S WINDOW"
            c.drawRect(skia.Rect(x0, 760, x0 + 560, 820), P('#0d0e11'))
            c.restore()
            text(c, lab, x0 + 280, 880 - 20, 34, 'black', '#ffffff', k)
            c.restore()

    def Chart(c, t, st):
        fill(c, '#07080b')
        x0, x1, y0, y1 = 200, 1140, 330, 760
        c.drawLine(x0, y1, x1, y1, P('#3a3e48', stroke=3))
        years = list(range(2014, 2025))
        car_ = [0.62, 0.64, 0.66, 0.64, 0.62, 0.6, 0.6, 0.64, 0.62, 0.6, 0.58]
        gun_ = [0.42, 0.46, 0.5, 0.52, 0.52, 0.54, 0.66, 0.74, 0.72, 0.7, 0.66]
        u = clamp(st / 2.4)
        for vals, colr, lab in ((car_, '#8ea0b4', 'CAR CRASHES'), (gun_, RED, 'GUNS')):
            p = skia.Path()
            n = len(vals)
            last = None
            for i in range(n):
                fx = i / (n - 1)
                if fx > u:
                    break
                x = lerp(x0, x1, fx)
                y = lerp(y1, y0, vals[i])
                if i == 0:
                    p.moveTo(x, y)
                else:
                    p.lineTo(x, y)
                last = (x, y)
            c.drawPath(p, P(colr, stroke=7))
            if last and u >= 1:
                text(c, lab, last[0] + 20, last[1] + 12, 32, 'black', colr, align='left')
        xc = lerp(x0, x1, 6 / 10)
        if u > 0.62:
            k = clamp((u - 0.62) / 0.1)
            c.drawLine(xc, y0 - 20, xc, y1, P('#ffffff', 0.5 * k, stroke=2))
            text(c, '2020', xc, y1 + 44, 34, 'anton', '#ffffff', k)
        text(c, '2014', x0, y1 + 44, 28, 'bold', DIM, clamp(st / 0.4))
        text(c, '2024', x1, y1 + 44, 28, 'bold', DIM, clamp(st / 0.4))
        text(c, 'DEATHS OF AMERICAN KIDS, AGES 17 AND UNDER', 670, 240, 38, 'black', '#ffffff', clamp(st / 0.4))
        label_src(c, 'TREND SHAPE SIMPLIFIED. SOURCE: KFF ANALYSIS OF CDC WONDER DATA', y=880, x=670)

    def Phone(c, t, st):
        fill(c, '#040506')
        c.save()
        phone_big(c, 1150, 500, 1.1, rot=3)
        clip_screen(c)
        fill(c, '#1a2230')
        for k in range(-300, 300, 50):
            c.drawLine(-140, k, 140, k + 30, P('#26324a', stroke=6))
            c.drawLine(k, -290, k + 40, 290, P('#26324a', stroke=6))
        ph = (st * 1.2) % 1.0
        c.drawCircle(0, 20, 20 + ph * 70, P('#5aa0ff', 0.5 * (1 - ph)))
        c.drawCircle(0, 20, 16, P('#5aa0ff'))
        c.drawCircle(0, 20, 16, P('#ffffff', stroke=4))
        text(c, 'YOU', 0, -20, 26, 'black', '#ffffff')
        c.restore()
        hrs = ['9:00 PM', '10:00 PM', '11:00 PM', '12:00 AM', '1:00 AM']
        h = hrs[min(4, int(st / 0.9))]
        text(c, h, 520, 520, 120, 'anton', '#ffffff', 1, shadow=0.4)
        text(c, 'CHECKING. AGAIN.', 520, 600, 36, 'black', DIM, clamp(st / 0.4))
        vignette(c, 0.6)

    def Sleep(c, t, st):
        c.save()
        cam(c, 900, 640, 1.1)
        draw_img(c, interior('bed2', wall='#14161c', floor_='#0c0d10', seed=5), 0, 0)
        rrect(c, 360, 640, 1260, 760, 12, P('#2a2f3c'))
        rrect(c, 360, 600, 560, 650, 14, P('#9a968c'))
        you(c, 820, 628, 420, pose=POSE_LIE, rot=-90)
        rrect(c, 360, 610, 1260, 680, 18, P('#3a4255'))
        rrect(c, 1320, 600, 1480, 760, 6, P('#1d2028'))
        text(c, '3:12', 1400, 590, 56, 'anton', RED)
        c.restore()
        slam = C.L(5) + C.ld[5] * 0.25
        if t > slam:
            fill(c, '#ffffff', 0.25 * (1 - clamp((t - slam) / 0.25)))
        rate = 1.0 if t < slam else 2.6
        p = skia.Path()
        first = True
        for xi in range(700, 1840, 6):
            ph = ((xi - 700) / 180.0 - st * rate) % 1.0
            y = 250
            if ph < 0.08:
                y -= 90 * math.sin(ph / 0.08 * math.pi)
            elif ph < 0.14:
                y += 40 * math.sin((ph - 0.08) / 0.06 * math.pi)
            if first:
                p.moveTo(xi, y)
                first = False
            else:
                p.lineTo(xi, y)
        c.drawPath(p, P(RED, 0.85, stroke=4))
        vignette(c, 0.6)

    def Clinic(c, t, st):
        fill(c, '#07080b')
        c.save()
        c.translate(420, 560)
        rrect(c, -220, -260, 220, 220, 10, P('#2a2f3c'))
        for r_ in range(3):
            for c_ in range(3):
                c.drawRect(skia.Rect(-170 + c_ * 120, -200 + r_ * 110, -110 + c_ * 120, -140 + r_ * 110), P('#e8c07a', 0.7))
        rrect(c, -60, -330, 60, -250, 10, P('#2b6fd6'))
        text(c, 'H', 0, -268, 64, 'anton', '#ffffff')
        c.restore()
        text(c, 'BIG PUBLIC HOSPITAL, ATLANTA', 420, 850 - 20, 30, 'black', DIM)
        for i in range(3):
            k = pop(st, 0.4 + i * 0.2, 0.3)
            x = 1050 + i * 230
            colr = RED if (i == 1 and t > C.L(6) + C.ld[6] * 0.6) else '#8a92a3'
            c.save()
            c.translate(x, 540)
            c.scale(k * 7, k * 7)
            person_icon(c, 0, 0, 1, colr)
            c.restore()
        if t > C.L(6) + C.ld[6] * 0.6:
            text(c, 'ALMOST 1 IN 3 HAD PTSD', 1280, 780, 56, 'anton', '#ffffff', clamp((t - C.L(6) - C.ld[6] * 0.6) / 0.3))
        label_src(c, 'SOURCE: GRADY TRAUMA PROJECT, 4,113 CLINIC PATIENTS (2005-2011)', y=880)

    def Vets(c, t, st):
        fill(c, '#07080b')
        for i in range(3):
            c.save()
            c.translate(360 + i * 150, 520)
            c.scale(5, 5)
            person_icon(c, 0, 0, 1, RED if i == 1 else '#8a92a3')
            c.restore()
        text(c, 'CLINIC PATIENTS', 510, 760, 36, 'black', '#ffffff')
        text(c, 'AS HIGH AS', 960, 520, 60, 'anton', '#ffffff', clamp(st / 0.4))
        person(c, 1450, 700, 320, body='#5a6450', band=False)
        c.drawArc(skia.Rect(1450 - 52, 700 - 330, 1450 + 52, 700 - 230), 180, 180, True, P('#3e4636'))
        rrect(c, 1450 - 60, 700 - 290, 1450 + 60, 700 - 278, 4, P('#3e4636'))
        text(c, 'RETURNING VETERANS', 1450, 760, 36, 'black', '#ffffff', clamp(st / 0.4))
        label_src(c, 'COMPARISON MADE BY THE STUDY AUTHORS (GRADY TRAUMA PROJECT)', y=880)

    def Treated(c, t, st):
        fill(c, '#07080b')
        for i in range(8):
            k = pop(st, 0.1 + i * 0.08, 0.3)
            x = 330 + i * 180
            colr = '#4fbf7a' if i == 0 and st > 1.2 else '#4a4f5c'
            c.save()
            c.translate(x, 520)
            c.scale(5 * k, 5 * k)
            person_icon(c, 0, 0, 1, colr)
            c.restore()
        text(c, 'EVER TREATED: ABOUT 1 IN 8', 960, 780, 64, 'anton', '#ffffff', clamp((st - 1.2) / 0.4))
        text(c, 'PATIENTS WITH PTSD', 960, 260, 44, 'black', DIM, clamp(st / 0.4))

    def Stoop(c, t, st):
        c.save()
        cam(c, 960, 640, 1.12)
        pan = 1150 + 40 * st
        street(c, t, 'dusk', pan=pan, lamps_on=1.0)
        c.translate(-pan, 0)
        door = 1480 + 360 * 0.28
        other(c, door - 70, GROUND - 38, 150, body='#62705e', pose=dict(POSE_SIT, larm=30, larm2=70))
        you(c, door - 10, GROUND - 38, 155, pose=dict(POSE_SIT, larm=20, larm2=80))
        other(c, door + 200, GROUND + 50, 150, body='#7a6a5a', kid=True, pose=dict(rarm=100 + 40 * abs(math.sin(st * 4)), rarm2=120))
        c.drawCircle(door + 260, GROUND + 50 - 60 - 120 * abs(math.sin(st * 4)), 16, P('#c86a2a'))
        for i in range(5):
            candle(c, 2090 + i * 16, GROUND + 44, 14, t, i)
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    def Flyer(c, t, st):
        c.save()
        cam(c, 960, 640, 1.08)
        draw_img(c, interior('office', wall='#2c3038', floor_='#17181c', window=(1400, 200, 1700, 460, '#6a7686'), seed=9), 0, 0)
        table(c, 600, 1320, 700, '#4a3f33')
        chair_side(c, 520, 690)
        you(c, 520, 820, 290, pose=POSE_DESK)
        chair_side(c, 1400, 690)
        other(c, 1400, 820, 290, body='#7a6a8a', flip=True, pose=dict(POSE_DESK, rarm=lerp(46, 80, ss(0.3, 1.0, st)), rarm2=lerp(100, 95, ss(0.3, 1.0, st))))
        fx = lerp(1220, 900, ss(0.4, 1.4, st))
        rrect(c, fx - 70, 676, fx + 70, 690, 2, P('#f2e9c8'))
        c.restore()
        k = clamp((st - 1.3) / 0.4)
        if k > 0:
            c.save()
            c.translate(960, 380)
            c.rotate(-3)
            c.scale(k, k)
            rrect(c, -300, -200, 300, 200, 10, P('#f2e9c8'))
            text(c, 'SUMMER JOBS', 0, -60, 100, 'anton', '#2b2a26')
            rrect(c, -120, 10, 120, 90, 12, P(RED))
            text(c, 'PAID', 0, 75, 70, 'anton', '#ffffff')
            text(c, 'AGES 14 AND UP', 0, 150, 30, 'black', '#5a5040')
            c.restore()

    shots = [(0, Memorial), (C.cut(2), Places), (C.cut(3), Chart), (C.cut(4), Phone), (C.cut(5), Sleep), (C.cut(6), Clinic),
             (C.cut(7), Vets), (C.cut(8), Treated), (C.cut(9), Stoop), (C.cut(10), Flyer)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C8: AGE 16 - THE SUMMER JOB =======================
def park_bg(key='park'):
    def f(c):
        vgrad(c, ['#7d8fa3', '#b3bcc2'], y1=700)
        rnd = random.Random(4)
        for i in range(9):
            x = rnd.uniform(0, W)
            c.drawRect(skia.Rect(x - 10, 420, x + 10, 700), P('#3a2f26'))
            for j in range(5):
                c.drawCircle(x + rnd.uniform(-90, 90), 400 + rnd.uniform(-70, 40), rnd.uniform(60, 100), P(mix('#4f6a44', '#3a5236', rnd.random())))
        c.drawRect(skia.Rect(0, 700, W, H), P(shader=lin(0, 700, 0, H, ['#5f7a4f', '#3f5236'])))
        c.drawRect(skia.Rect(0, 760, W, 800), P('#8a8578'))
    return cached(key, f)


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


def scene_c8(C):
    def Check(c, t, st):
        fill(c, '#0b0c10')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 900, [('#2a2418', 0.8), ('#0b0c10', 0)])))
        c.save()
        cam(c, 960, 520, 1.0 + 0.05 * st)
        c.translate(960, 520)
        c.rotate(-3)
        rrect(c, -560, -250, 560, 250, 14, P('#dfe8d8'))
        rrect(c, -560, -250, 560, -170, 14, P('#3f6a4a'))
        c.drawRect(skia.Rect(-560, -190, 560, -170), P('#3f6a4a'))
        text(c, 'CITY SUMMER JOBS PROGRAM', -520, -195, 40, 'anton', '#ffffff', align='left')
        text(c, 'PAY TO THE ORDER OF', -520, -80, 30, 'black', '#4a5a4a', align='left')
        k = clamp((st - 0.6) / 0.5)
        text(c, 'YOU', -120, -78, 70, 'anton', RED, k, align='left')
        c.drawLine(-160, -60, 300, -60, P('#7a8a7a', stroke=3))
        rrect(c, 340, -130, 520, -50, 8, P('#ffffff'))
        text(c, '$ ***.**', 430, -75, 40, 'black', '#2b2a26')
        c.drawLine(140, 160, 520, 160, P('#7a8a7a', stroke=3))
        text(c, 'SIGNATURE', 330, 200, 24, 'bold', '#7a8a7a')
        c.restore()
        vignette(c, 0.5)

    def Weeks(c, t, st):
        fill(c, '#08090c')
        for i in range(8):
            k = clamp((st - 0.2 - i * 0.3) / 0.25)
            x = 280 + i * 195
            rrect(c, x - 80, 380, x + 80, 560, 14, P(RED if k >= 1 else '#1b1e25'))
            rrect(c, x - 80, 380, x + 80, 560, 14, P('#3a3e48', stroke=2))
            text(c, 'WEEK', x, 450, 30, 'black', '#ffffff')
            text(c, str(i + 1), x, 530, 70, 'anton', '#ffffff')
        pill(c, 'MINIMUM WAGE', 960, 720, 44, accent=RED, a=clamp((st - 1.4) / 0.4))
        text(c, 'A CITY SUMMER JOB', 960, 250, 60, 'anton', '#ffffff', clamp(st / 0.4))

    def Park(c, t, st):
        c.save()
        cam(c, 900, 640, 1.05 + 0.03 * st)
        draw_img(c, park_bg(), 0, 0)
        bench(c, 640, 800, 1.0)
        bench(c, 1140, 800, clamp(st / 4.0))
        sw = math.sin(st * 5)
        you(c, 1040 - 40 + 130 * clamp(st / 4.0), 900, 300, pose=dict(rarm=70 + 20 * sw, rarm2=90 + 20 * sw, larm=20, larm2=30))
        sx = lerp(1900, 1520, ss(0.6, 2.2, C.ld[2] + st * 0))
        sx = lerp(1900, 1520, ss(0.6, 2.2, st))
        other(c, sx, 900, 310, body='#3f6a8a', flip=True, pose=POSE_WAVE if st > 2.2 else pose_walk(st, 1.0, 0.6))
        c.restore()
        if st > 2.2:
            k = back((st - 2.2) / 0.35)
            c.save()
            c.translate(1500, 300)
            c.scale(k, k)
            rrect(c, -200, -60, 200, 50, 26, P('#ffffff'))
            p = skia.Path()
            p.addPoly([(40, 40), (80, 100), (90, 40)], True)
            c.drawPath(p, P('#ffffff'))
            text(c, 'MORNING!', 0, 18, 56, 'black', '#14161c')
            c.restore()

    def Groceries(c, t, st):
        c.save()
        cam(c, 960, 640, 1.15)
        draw_img(c, kitchen_bg(), 0, 0)
        rrect(c, 1250, 600, 1760, 640, 4, P('#4a3f33'))
        c.drawRect(skia.Rect(1260, 640, 1750, 900), P('#3a3128'))
        grandma(c, 1100, 880, 300, flip=True, pose=dict(rarm=60, rarm2=80) if st > 1.0 else None)
        bx = lerp(760, 940, ss(0.3, 1.2, st))
        you(c, bx - 160, 880, 320, pose=dict(rarm=70, rarm2=80))
        c.save()
        c.translate(bx + 30, 640)
        p = skia.Path()
        p.addPoly([(-60, -80), (60, -80), (70, 60), (-70, 60)], True)
        c.drawPath(p, P('#b89a6a'))
        for j in range(4):
            c.drawCircle(-36 + j * 24, -90, 18, P(['#4f8a4a', '#c9483f', '#d9b26a', '#4f8a4a'][j]))
        c.restore()
        c.restore()
        lamp_glow(c, 960, 400, 0.7)

    lot = [(random.Random(i).uniform(560, 1360), random.Random(i * 3 + 1).uniform(300, 760)) for i in range(400)]

    def Lottery(c, t, st):
        fill(c, '#08090c')
        u = eio(ss(1.0, 2.6, st))
        for i, (x, y) in enumerate(lot):
            g = i % 2
            tx = (x - 960) * 0.55 + (520 if g == 0 else 1400)
            c.drawCircle(lerp(x, tx, u), y, 7, P(mix('#8a92a3', RED if g == 0 else '#8a92a3', u)))
        text(c, '1,634 TEENS, CHICAGO, 2012', 960, 220, 50, 'anton', '#ffffff', clamp(st / 0.4))
        if u > 0.6:
            k = clamp((u - 0.6) / 0.4)
            text(c, 'SUMMER JOB', 520, 840, 40, 'black', RED, k)
            text(c, 'NO JOB', 1400, 840, 40, 'black', '#8a92a3', k)
        pill(c, 'PICKED BY LOTTERY', 960, 520, 40, accent=RED, a=clamp((st - 0.4) / 0.4) * (1 - u))

    def Guess(c, t, st):
        guess_card(c, st, 'VIOLENT-CRIME ARRESTS OVER 16 MONTHS:', 'HOW MUCH LOWER WITH A SUMMER JOB?')

    def Reveal(c, t, st):
        fill(c, '#07080b')
        u = eout(clamp(st / 1.0))
        text(c, 'VIOLENT-CRIME ARRESTS', 680, 260, 50, 'anton', '#ffffff', clamp(st / 0.3))
        bar_h(c, 200, 380, 960, 90, u, '#8a92a3')
        bar_h(c, 200, 560, 960, 90, u * 0.57, RED)
        text(c, 'NO SUMMER JOB', 200, 360, 30, 'black', DIM, align='left')
        text(c, 'SUMMER JOB', 200, 540, 30, 'black', DIM, align='left')
        text(c, '-43%', 200 + 960 * 0.57 * u + 40, 640, 110, 'anton', RED, clamp((st - 0.6) / 0.3), align='left')
        label_src(c, 'SOURCE: SCIENCE (2014), ONE SUMMER CHICAGO PLUS; UCHICAGO CRIME LAB', y=880, x=680)

    def Three(c, t, st):
        fill(c, '#08090c')
        items = [('A SCHEDULE', 0.2), ('A PAYCHECK', C.ld[7] * 0.4), ('AN ADULT WHO EXPECTS YOU', C.ld[7] * 0.62)]
        for i, (lab, t0) in enumerate(items):
            k = pop(st, t0, 0.35)
            if k <= 0:
                continue
            x = 360 + i * 600
            c.save()
            c.translate(x, 500)
            c.scale(k, k)
            rrect(c, -250, -230, 250, 230, 26, P('#15171d'))
            rrect(c, -250, -230, 250, 230, 26, P(RED, stroke=4))
            if i == 0:
                calendar(c, -110, -170, 220, 220, 'JULY')
            elif i == 1:
                rrect(c, -150, -110, 150, 40, 10, P('#dfe8d8'))
                text(c, '$', -100, 0, 80, 'anton', '#3f6a4a')
                c.drawLine(-40, -20, 110, -20, P('#7a8a7a', stroke=4))
            else:
                person(c, 0, 90, 260, body='#3f6a8a', band=False, pose=POSE_WAVE)
            size = fit(lab, 40, 460, 'anton')
            text(c, lab, 0, 180, size, 'anton', '#ffffff')
            c.restore()

    def Timecard(c, t, st):
        fill(c, '#08090c')
        if t < C.L(9) - 0.1:
            rrect(c, 360, 170, 1560, 820, 16, P('#e9e3d6'))
            text(c, 'TIME CARD', 960, 240, 54, 'anton', '#2b2a26')
            days = ['MON', 'TUE', 'WED', 'THU', 'FRI']
            for j, d in enumerate(days):
                text(c, d, 560 + j * 200, 300, 28, 'black', '#6f6656')
            n = int(st * 9)
            for i in range(40):
                r_, c_ = divmod(i, 5)
                x, y = 560 + c_ * 200, 350 + r_ * 56
                rrect(c, x - 70, y - 20, x + 70, y + 24, 6, P('#d6cfbf'))
                if i < n:
                    text(c, 'IN', x, y + 16, 34, 'anton', RED)
            text(c, 'WEEK 1-8', 420, 300, 24, 'bold', '#6f6656', align='left')
        else:
            st2 = t - C.L(9) + 0.1
            age_tiles(c, st2, AGES, y=480, sp=172, active=7, delay=0.0)
            x16 = 960 + (7 - 4.5) * 172
            k = back(st2 / 0.4)
            c.save()
            c.translate(x16, 650)
            c.scale(k, k)
            c.drawCircle(0, 0, 46, P('#ffd98a'))
            for j in range(10):
                ang = j * math.pi / 5 + st2
                c.drawLine(math.cos(ang) * 60, math.sin(ang) * 60, math.cos(ang) * 82, math.sin(ang) * 82, P('#ffd98a', stroke=7))
            c.restore()
            text(c, 'ONE SUMMER', x16, 790, 44, 'black', '#ffd98a', clamp(st2 / 0.4))

    def Lights(c, t, st):
        c.save()
        cam(c, 960, 640, 1.1 + 0.03 * st)
        pan = 1100
        street(c, t, 'night', pan=pan, lamps_on=1.0)
        c.translate(-pan, 0)
        car(c, 1760, 960, 1.0, color='#1d2230', police=1.0, t=t)
        c.restore()
        ph = int(t * 4) % 2
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(700, 500, 1100, [('#3a6bff' if ph else '#ff3b30', 0.16), ('#000000', 0)])))
        pill(c, 'OCTOBER', 960, 200, 40, a=clamp(st / 0.4))
        vignette(c, 0.6)
        grain(c, t)

    shots = [(0, Check), (C.cut(1), Weeks), (C.cut(2), Park), (C.cut(3), Groceries), (C.cut(4), Lottery), (C.cut(5), Guess),
             (C.cut(6), Reveal), (C.cut(7), Three), (C.cut(8), Timecard), (C.cut(10), Lights)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C9: AGE 17 - THE RECORD =======================
def grad_cap(c, x, y, s, color='#ffffff', a=1.0):
    p = skia.Path()
    p.addPoly([(x - 90 * s, y - 10 * s), (x, y - 50 * s), (x + 90 * s, y - 10 * s), (x, y + 30 * s)], True)
    c.drawPath(p, P(color, a))
    c.drawRect(skia.Rect(x - 50 * s, y + 10 * s, x + 50 * s, y + 50 * s), P(color, a))
    c.drawLine(x + 70 * s, y - 10 * s, x + 76 * s, y + 50 * s, P(RED, a, stroke=5 * s))


def scene_c9(C):
    FD = 1480 + 360 * 0.28   # friend's front door

    def Steps(c, t, st):
        c.save()
        cam(c, 1000, 640, 1.3)
        pan = FD - 700
        street(c, t, 'night', pan=pan, lamps_on=1.0)
        c.translate(-pan, 0)
        car(c, FD + 420, 960, 1.0, color='#1d2230', police=1.0, t=t)
        other(c, FD + 60 + 60 * ss(0.5, 3.0, st), GROUND + 46, 170, body=FRIEND, pose=dict(larm=-25, larm2=-20, rarm=-25, rarm2=-20))
        cop(c, FD + 170 + 60 * ss(0.5, 3.0, st), GROUND + 46, 178, flip=True)
        c.restore()
        ph = int(t * 4) % 2
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1500, 600, 1100, [('#3a6bff' if ph else '#ff3b30', 0.16), ('#000000', 0)])))
        vignette(c, 0.6)
        grain(c, t)

    def Work(c, t, st):
        c.save()
        cam(c, 960, 640, 1.1)
        draw_img(c, interior('center', wall='#2e3238', floor_='#1b1c20', seed=12), 0, 0)
        rrect(c, 300, 180, 1100, 270, 8, P('#2f5e8c'))
        text(c, 'COMMUNITY CENTER', 700, 245, 56, 'anton', '#ffffff')
        wall_clock(c, 1400, 260, 60, 1.6 + st * 0.2, 1.0)
        text(c, '9:00 PM', 1400, 380, 40, 'anton', '#ffffff')
        for k in range(5):
            chair_side(c, 1500 + 0, 760 - k * 18)
        lift = math.sin(st * 2.5)
        you(c, 1100, 880, 300, pose=dict(rarm=80 + 20 * lift, rarm2=90, larm=70 + 20 * lift, larm2=85))
        chair_side(c, 1260, 700 - 40 * max(0, lift))
        c.restore()
        lamp_glow(c, 960, 300, 0.5)

    def Morning(c, t, st):
        c.save()
        cam(c, 960, 640, 1.2)
        pan = FD - 800
        street(c, t, 'dawn', pan=pan, lamps_on=0.0)
        c.translate(-pan, 0)
        other(c, FD + 300 - 80 * st, GROUND + 46, 170, body=FRIEND, pose=pose_walk(st, 0.9, 0.5), flip=True)
        c.restore()
        k = clamp((st - 0.8) / 0.4)
        c.save()
        c.translate(1440, 380)
        c.rotate(-4)
        c.scale(k, k)
        rrect(c, -200, -140, 200, 140, 10, P('#c9b98a'))
        rrect(c, -200, -170, -40, -130, 8, P('#b9a97a'))
        text(c, 'RECORD', 0, 30, 90, 'anton', '#3a3226')
        c.restore()
        pill(c, 'NO CHARGES', 1440, 600, 40, a=k)
        vignette(c, 0.45)

    def Study(c, t, st):
        fill(c, '#08090c')
        c.drawLine(200, 640, 1720, 640, P('#3a3e48', stroke=4))
        text(c, 'TEENS', 200, 700, 34, 'black', DIM, align='left')
        text(c, 'ADULTHOOD', 1720, 700, 34, 'black', DIM, align='right')
        for i in range(14):
            x = 240 + ((st * 160 + i * 110) % 1440)
            person_icon(c, x, 600 - (i % 3) * 40, 3, '#8a92a3')
        text(c, 'A CHICAGO STUDY FOLLOWED STUDENTS FOR YEARS', 960, 260, 50, 'anton', '#ffffff', clamp(st / 0.4))

    def Grad(c, t, st):
        fill(c, '#07080b')
        yb, hh = 800, 480
        u1 = eout(clamp((t - C.L(4)) / 1.0))
        bar_v(c, 300, yb, 240, hh, 0.64 * u1, '#8ea0b4')
        text(c, '%d%%' % int(round(64 * u1)), 420, yb - hh * 0.64 * u1 - 30, 90, 'anton', '#ffffff')
        text(c, 'NEVER ARRESTED', 420, yb + 50, 32, 'black', DIM)
        u2 = eout(clamp((t - C.L(6)) / 0.8))
        bar_v(c, 700, yb, 240, hh, 0.26 * u2, RED)
        if t < C.L(6):
            text(c, '?', 820, yb - 120, 150, 'anton', '#ffffff', clamp((t - C.L(5)) / 0.3))
        else:
            text(c, '%d%%' % int(round(26 * u2)), 820, yb - hh * 0.26 * u2 - 30, 90, 'anton', RED)
        text(c, 'ARRESTED', 820, yb + 50, 32, 'black', DIM)
        text(c, 'FINISHED HIGH SCHOOL', 620, 200, 50, 'anton', '#ffffff', clamp(st / 0.4))
        label_src(c, 'SOURCE: SOCIOLOGY OF EDUCATION (2013), CHICAGO STUDENTS; VIA EDUCATION WEEK', y=880, x=620)

    def Fork(c, t, st):
        fill(c, '#08090c')
        u = eout(clamp(st / 2.0))
        p1 = skia.Path()
        p1.moveTo(560, 560)
        p1.cubicTo(900, 560, 1100, 380, lerp(560, 1500, u), lerp(560, 380, u))
        p2 = skia.Path()
        p2.moveTo(560, 600)
        p2.cubicTo(900, 600, 1100, 760, lerp(560, 1500, u), lerp(600, 760, u))
        c.drawPath(p1, P('#8ea0b4', stroke=8))
        c.drawPath(p2, P(RED, 0.8, stroke=8))
        person(c, 400, 640, 240, body=FRIEND, band=False)
        person(c, 470, 640, 240, body=FRIEND, band=False)
        rrect(c, 490, 520, 540, 560, 4, P('#c9b98a'))
        if u > 0.95:
            grad_cap(c, 1560, 380, 0.9)
            text(c, 'DROPPED OUT', 1580, 790, 36, 'black', RED)
        text(c, 'SIMILAR KIDS. ONE ARREST.', 640, 230, 54, 'anton', '#ffffff', clamp(st / 0.4))

    def Group(c, t, st):
        c.save()
        cam(c, 960, 600, 1.05 + 0.02 * st)
        draw_img(c, interior('group', wall='#2a2e36', floor_='#18191d', seed=14), 0, 0)
        n = 8
        for i in sorted(range(n), key=lambda i: math.sin(i * 2 * math.pi / n)):
            ang = i * 2 * math.pi / n
            x = 960 + math.cos(ang) * 560
            y = 770 + math.sin(ang) * 110
            s = lerp(0.8, 1.05, (math.sin(ang) + 1) / 2)
            body = ['#5d6a72', '#62705e', GRAY, '#7a6a5a', '#6f6a62', '#3f6a8a', FRIEND, '#6b5f55'][i]
            person(c, x, y, 220 * s, pose=dict(POSE_SIT, larm=30, larm2=70), body=body, band=(i == 2), flip=math.cos(ang) > 0)
        c.restore()
        k = clamp((st - 0.8) / 0.4)
        rrect(c, 900, 200, 940, 320, 8, P('#ffffff', k))
        rrect(c, 980, 200, 1020, 320, 8, P('#ffffff', k))
        text(c, 'SLOW DOWN BEFORE YOU REACT', 960, 410, 50, 'anton', '#ffffff', k, shadow=0.5)
        text(c, 'WEEKLY GROUP AT SCHOOL', 960, 160, 36, 'black', DIM, clamp(st / 0.4))

    def Half(c, t, st):
        fill(c, '#07080b')
        text(c, 'VIOLENT-CRIME ARRESTS DURING THE PROGRAM', 960, 280, 50, 'anton', '#ffffff', clamp(st / 0.3))
        cut = ss(0.8, 1.6, st)
        rrect(c, 360, 440, 960, 560, 14, P(RED))
        c.save()
        c.translate(80 * cut, 60 * cut)
        c.rotate(6 * cut)
        rrect(c, 960, 440, 1560, 560, 14, P(RED, 1 - cut))
        c.restore()
        if cut > 0:
            c.drawLine(960, 400, 960, 600, P('#ffffff', cut, stroke=4))
        text(c, 'CUT IN HALF', 960, 720, 90, 'anton', RED, clamp((st - 1.4) / 0.4))
        label_src(c, 'SOURCE: UCHICAGO CRIME LAB, BECOMING A MAN (RANDOMIZED TRIAL, 2013-15)', y=880)

    def Promise(c, t, st):
        c.save()
        cam(c, 960, 620, 1.45)
        pan = FD - 850
        street(c, t, 'dusk', pan=pan, lamps_on=1.0)
        c.translate(-pan, 0)
        other(c, FD - 80, GROUND - 38, 160, body=FRIEND, pose=dict(POSE_SIT, rarm=70 + 10 * math.sin(st * 2), rarm2=80))
        you(c, FD + 30, GROUND - 38, 165, pose=dict(POSE_SIT, larm=70, larm2=80), flip=True)
        c.restore()
        pill(c, 'GRADUATION: 1 YEAR AWAY', 960, 190, 40, accent=RED, a=clamp((st - 0.5) / 0.4))
        vignette(c, 0.5)
        grain(c, t)

    shots = [(0, Steps), (C.cut(1), Work), (C.cut(2), Morning), (C.cut(3), Study), (C.cut(4), Grad), (C.cut(7), Fork),
             (C.cut(8), Group), (C.cut(9), Half), (C.cut(10), Promise)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C10: AGE 25 - OUT =======================
def scene_c10(C):
    def Corner(c, t, st):
        c.save()
        cam(c, 960, 700, 1.25 + 0.04 * st)
        pan = 1120
        street(c, t, 'dawn', pan=pan, lamps_on=0.0, porch=0.0)
        c.translate(-pan, 0)
        you(c, 2080, GROUND + 55, 240, body=UNIFORM)
        rrect(c, 2080 + 6, GROUND - 92, 2080 + 26, GROUND - 68, 3, P('#ffffff'))
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1400, 420, 900, [('#ffcf8a', 0.18), ('#ffcf8a', 0)])))
        vignette(c, 0.45)

    def Grad(c, t, st):
        fill(c, '#07080b')
        c.drawRect(skia.Rect(200, 180, 1720, 640), P('#2a1416'))
        for x in range(200, 1720, 60):
            c.drawLine(x, 180, x + 10, 640, P('#000000', 0.25, stroke=14))
        c.drawRect(skia.Rect(160, 620, 1760, 680), P('#3a3128'))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 420, 700, [('#ffe7b0', 0.18), ('#ffe7b0', 0)])))
        for i, (x, body) in enumerate(((860, '#1d1f2a'), (1060, '#1d1f2a'))):
            person(c, x, 630, 300, body=body, band=(i == 0), pose=dict(rarm=150 + 10 * math.sin(st * 3 + i), rarm2=170))
            _hair(c, x, 630, 300, 'gradcap')
        for r_ in range(3):
            for k in range(16):
                x = 80 + k * 115 + (r_ % 2) * 50
                y = 860 + r_ * 70
                c.drawCircle(x, y - 60, 30, P('#14161c'))
                rrect(c, x - 40, y - 34, x + 40, y + 60, 20, P('#14161c'))
        gx = 700
        up = 0.5 + 0.5 * math.sin(st * 6)
        grandma(c, gx, 960, 330, pose=dict(larm=-150 - 10 * up, larm2=-170, rarm=150 + 10 * up, rarm2=170))
        for k in range(3):
            ph = (st * 1.5 + k / 3) % 1.0
            rr = 60 + ph * 200
            c.drawArc(skia.Rect(gx - rr, 620 - rr, gx + rr, 620 + rr), 200, 140, False, P(WARM, 0.6 * (1 - ph), stroke=5))

    def Program(c, t, st):
        c.save()
        cam(c, 960, 640, 1.05 + 0.02 * st)
        draw_img(c, park_bg(), 0, 0)
        rrect(c, 600, 160, 1320, 250, 8, P('#3f6a4a'))
        text(c, 'CITY SUMMER JOBS', 960, 228, 64, 'anton', '#ffffff')
        bench(c, 520, 800, clamp(st / 3))
        bench(c, 1400, 800, clamp(st / 3 - 0.2))
        sw = math.sin(st * 5)
        other(c, 420 + 200 * clamp(st / 3), 900, 260, body='#62705e', pose=dict(rarm=70 + 20 * sw, rarm2=90 + 20 * sw))
        other(c, 1300 + 200 * clamp(st / 3 - 0.2), 900, 260, body='#7a6a5a', pose=dict(rarm=70 - 20 * sw, rarm2=90 - 20 * sw))
        you(c, 960, 900, 320, body=UNIFORM, pose=dict(larm=40, larm2=90), flip=True)
        rrect(c, 900, 700, 960, 780, 4, P('#c9b98a'))
        c.restore()

    def Q(c, t, st):
        fill(c, '#06070a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 1000, [('#22141a', 0.7), ('#06070a', 0)])))
        headline(c, 'SO, DID YOU MAKE IT OUT?', 960, 300, 110, '#ffffff', eout(st / 0.3))
        n = int(st * 8)
        age_tiles(c, st, AGES, y=560, sp=172, glow=set(range(min(10, n))), delay=0.0)

    def Circle(c, t, st):
        fill(c, '#07080b')
        pop_dots = dots_city(seed=8, n=1100)
        pth = skia.Path()
        for x, y in pop_dots:
            pth.addCircle(x, y, 5)
        c.drawPath(pth, P('#5a6070', 0.85))
        rnd = random.Random(15)
        centers = [(rnd.uniform(300, 1600), rnd.uniform(250, 800)) for _ in range(9)]
        for cx, cy in centers:
            for _ in range(7):
                c.drawCircle(cx + rnd.gauss(0, 18), cy + rnd.gauss(0, 18), 7, P(RED))
        k = clamp((t - C.L(5)) / 0.4)
        if k > 0:
            fill(c, '#07080b', 0.45 * k)
            c.drawPath(pth, P('#cfd6e2', 0.9 * k))
            rrect(c, 360, 120, 1560, 240, 20, P('#07080b', 0.85 * k))
            headline(c, 'MOST PEOPLE ARE NEVER PART OF IT', 960, 205, 72, '#ffffff', k)
        else:
            rrect(c, 560, 120, 1360, 240, 20, P('#07080b', 0.85))
            headline(c, 'THE SMALL CIRCLE', 960, 205, 80, RED, clamp(st / 0.4))

    years = [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]
    vals = [100, 128, 134, 130, 114, 95, 75, 62]

    def chart(c, st, upto, glow_last=False):
        x0, x1, y0, y1 = 180, 1160, 330, 780
        c.drawLine(x0, y1, x1, y1, P('#3a3e48', stroke=3))
        pts = [(lerp(x0, x1, i / (len(years) - 1)), lerp(y1, y0, (v - 40) / 110.0)) for i, v in enumerate(vals)]
        p = skia.Path()
        p.moveTo(*pts[0])
        for i in range(1, len(pts)):
            f = clamp(upto - (i - 1))
            if f <= 0:
                break
            x = lerp(pts[i - 1][0], pts[i][0], f)
            y = lerp(pts[i - 1][1], pts[i][1], f)
            p.lineTo(x, y)
        c.drawPath(p, P('#ffffff', stroke=7))
        for i, yr in enumerate(years):
            if i % 2 == 0 or i == len(years) - 1:
                text(c, str(yr), pts[i][0], y1 + 44, 28, 'bold', DIM)
        return pts

    def Drop(c, t, st):
        fill(c, '#07080b')
        text(c, 'MURDERS IN AMERICA', 670, 230, 56, 'anton', '#ffffff', clamp(st / 0.3))
        u = 5 + clamp(st / 1.2)
        pts = chart(c, st, u)
        if u >= 6:
            c.drawLine(pts[5][0], pts[5][1], pts[6][0], pts[6][1], P(RED, stroke=10))
            text(c, 'ABOUT -21%', pts[6][0] + 20, pts[6][1] - 30, 60, 'anton', RED, clamp((st - 1.2) / 0.3), align='left')
        label_src(c, 'TREND SHAPE SIMPLIFIED. SOURCE: COUNCIL ON CRIMINAL JUSTICE (2025-2026 REPORTS)', y=880, x=670)

    def Low(c, t, st):
        fill(c, '#07080b')
        text(c, 'MURDERS IN AMERICA', 670, 230, 56, 'anton', '#ffffff')
        u = 6 + clamp(st / 1.0)
        pts = chart(c, st, u)
        c.drawLine(pts[5][0], pts[5][1], pts[6][0], pts[6][1], P(RED, stroke=10))
        if u >= 7:
            k = clamp((st - 1.0) / 0.3)
            c.drawCircle(pts[7][0], pts[7][1], 16, P(RED, k))
            c.drawCircle(pts[7][0], pts[7][1], 30, P(RED, 0.5 * k, stroke=4))
            text(c, '2026: ON PACE FOR A HISTORIC LOW', 1200, 260, 40, 'anton', '#ffffff', k, align='left')
        label_src(c, 'TREND SHAPE SIMPLIFIED. SOURCE: COUNCIL ON CRIMINAL JUSTICE (2025-2026 REPORTS)', y=880, x=670)

    def Still(c, t, st):
        c.save()
        cam(c, 980, 460, 1.15)
        crime_map(c, t, 5.0, 0.6, 1.0, 1.0)
        c.restore()
        pill(c, 'THE SAME FEW BLOCKS', 960, 150, 44, accent=RED, a=clamp(st / 0.4))
        vignette(c, 0.4)

    def Montage(c, t, st):
        L0 = C.L(10)
        d = C.ld[10]
        times = [L0 + d * 0.36, L0 + d * 0.48, L0 + d * 0.58, L0 + d * 0.72]
        labs = ['A PORCH LIGHT', 'A PAYCHECK', 'A WEEKLY GROUP', 'PEOPLE WHO SHOWED UP']
        end_k = ss(L0 + d + 0.2, L0 + d + 1.2, t)
        c.save()
        cam(c, 960, 640, 1.08 + 0.02 * st)
        street(c, t, 'dawn', pan=HOME_X - 700, lamps_on=0.0, porch=1.0)
        you(c, 1180 - 30 * st, GROUND + 50, 175, body=UNIFORM, pose=pose_walk(st, 1.0, 0.5), flip=True)
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1400, 420, 900, [('#ffcf8a', 0.18), ('#ffcf8a', 0)])))
        dim = ss(times[0] - 0.4, times[0], t) * (1 - end_k)
        fill(c, '#07080b', 0.72 * dim)
        if end_k < 1:
            c.saveLayerAlpha(None, int(255 * (1 - end_k)))
        for i, (t0, lab) in enumerate(zip(times, labs)):
            k = pop(t, t0, 0.35)
            if k <= 0 or end_k >= 1:
                continue
            x = 300 + i * 440
            c.save()
            c.translate(x, 480)
            c.scale(k, k)
            rrect(c, -200, -220, 200, 220, 24, P('#15171d'))
            rrect(c, -200, -220, 200, 220, 24, P(RED, stroke=4))
            if i == 0:
                rrect(c, -20, -110, 20, -60, 6, P('#2a2420'))
                c.drawCircle(0, -50, 22, P('#fff1c6'))
                c.drawCircle(0, -50, 90, P('#ffd98a', 0.35, blur=30))
            elif i == 1:
                rrect(c, -140, -110, 140, 20, 10, P('#dfe8d8'))
                text(c, '$', -90, -20, 80, 'anton', '#3f6a4a')
            elif i == 2:
                for j in range(6):
                    ang = j * math.pi / 3
                    person_icon(c, math.cos(ang) * 90, -50 + math.sin(ang) * 50, 2.2, '#8a92a3' if j else RED)
            else:
                for j in range(4):
                    person_icon(c, -105 + j * 70, -30, 3.0, ['#8a6f86', MOM, '#3f6a8a', TEACH][j])
            text(c, lab, 0, 170, fit(lab, 40, 370, 'anton'), 'anton', '#ffffff')
            c.restore()
        if end_k < 1:
            c.restore()
        vignette(c, 0.4)

    shots = [(0, Corner), (C.cut(1), Grad), (C.cut(2), Program), (C.cut(3), Q), (C.cut(4), Circle), (C.cut(6), Drop),
             (C.cut(8), Low), (C.cut(9), Still), (C.cut(10), Montage)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= CLOSE =======================
def scene_close(C):
    def A(c, t, st):
        fill(c, '#06070a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 1000, [('#1d1012', 0.7), ('#06070a', 0)])))
        text(c, 'WOULD YOU MAKE IT OUT?', 960, 190, 110, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        hi = int(st * 3) % 10
        age_tiles(c, st, AGES, y=380, sp=172, active=hi)
        if t > C.L(1):
            k = back((t - C.L(1)) / 0.35)
            for x, lab in ((660, 'GO'), (1260, 'STAY')):
                c.save()
                c.translate(x, 620)
                c.scale(k, k)
                rrect(c, -170, -70, 170, 70, 24, P('#15171d'))
                rrect(c, -170, -70, 170, 70, 24, P(RED, stroke=5))
                text(c, lab, 0, 34, 100, 'anton', '#ffffff')
                c.restore()
            text(c, 'OR', 960, 650, 50, 'anton', DIM, clamp((t - C.L(1)) / 0.3))
            k2 = back((t - C.L(1) - 0.8) / 0.35)
            if k2 > 0:
                c.save()
                c.translate(960, 790)
                c.scale(k2, k2)
                rrect(c, -330, -60, 330, 50, 30, P('#ffffff'))
                p = skia.Path()
                p.moveTo(-200, 40)
                p.lineTo(-240, 90)
                p.lineTo(-150, 45)
                c.drawPath(p, P('#ffffff'))
                text(c, 'COMMENT BELOW', 0, 14, 52, 'black', '#14161c')
                c.restore()

    caps = [(random.Random(i).uniform(-150, 150), random.Random(i + 99).uniform(-40, 170)) for i in range(60)]

    def B(c, t, st):
        fill(c, '#05060a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1400, 520, 800, [('#1b2333', 0.8), ('#05060a', 0)])))
        # a glass jar of blue capsules (the 1969 draft lottery)
        jx, jy = 1460, 560
        for (dx, dy) in caps:
            c.save()
            c.translate(jx + dx, jy + dy)
            c.rotate((dx * 7) % 180)
            rrect(c, -22, -9, 22, 9, 9, P('#3a6bd6'))
            c.restore()
        rrect(c, jx - 190, jy - 230, jx + 190, jy + 230, 50, P('#cfe0ff', 0.12))
        rrect(c, jx - 190, jy - 230, jx + 190, jy + 230, 50, P('#cfe0ff', 0.5, stroke=5))
        rrect(c, jx - 120, jy - 270, jx + 120, jy - 230, 10, P('#cfe0ff', 0.35))
        hand = ss(0.6, 1.6, st)
        rrect(c, jx - 14, jy - 330 + 120 * hand, jx + 30, jy - 300 + 120 * hand, 8, P('#3a6bd6'))
        text(c, 'NEXT TIME', 640, 260, 56, 'black', RED, eout(st / 0.4))
        text(c, 'WHAT IF YOU WERE', 640, 380, 80, 'anton', '#ffffff', eout(st / 0.5), shadow=0.5)
        text(c, 'DRAFTED?', 640, 560, 200, 'anton', '#ffffff', eout((st - 0.15) / 0.5), shadow=0.5)
        text(c, 'YOUR BIRTHDAY. A GLASS JAR.', 640, 650, 40, 'black', DIM, clamp((st - 0.8) / 0.4))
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
                c8=scene_c8, c9=scene_c9, c10=scene_c10, close=scene_close)
