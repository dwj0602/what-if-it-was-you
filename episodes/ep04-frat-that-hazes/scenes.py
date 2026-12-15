"""Video 4 - What If You Joined a Frat That Hazes?

Fictional house, fictional people (you, Theo, Cole). No real fraternity, letters, victims or schools named or shown.
Content rules: nothing graphic (nobody is hit, nothing is shown being done to a body; Theo's collapse is a figure
lying on a couch and a breath counter), no how-to (hazing is described only in general terms: lineups, sleep loss,
drinking games; no amounts, no methods), not glamorous (the party is dark, loud and watchful, the cost is the story).
Helpers for cards are adapted from Video 3 so this file stands alone.
"""
from engine import *
from scenekit import *

RED = '#E0332F'      # channel accent (engine.YEL is swapped to this at render time, the local YEL is not)
SIL = '#0b0c10'
WARM = '#ffcf8a'
DIM = '#8d93a0'
PAPER = '#e9e3d6'
GREEN = '#35c46a'
THEO = '#6c7f5a'     # Theo's olive hoodie
COLE = '#2c3446'     # Cole's navy quarter-zip
BRO = '#1d2029'      # the brothers: dark silhouettes
MOM = '#5f7a8c'
COP = '#2b3550'
DOC = '#d6dbe3'
DEAN = '#6a5646'
MEDIC = '#2f4f7a'
BLUE = '#3d6bff'
_bg = {}

TAGS = ['BID DAY', 'WEEK 1', 'WEEK 3', 'WEEK 5', 'WEEK 7', 'NIGHT 54', '12:41 AM', '4:00 AM', 'A YEAR LATER']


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
    if kind == 'cap':          # Cole: cap worn backwards
        rrect(c, -36, -292, 36, -270, 8, P('#141822', a))
        rrect(c, -58, -280, -12, -272, 4, P('#141822', a))
    elif kind == 'beanie':     # Theo
        p = skia.Path()
        p.addArc(skia.Rect(-37, -300, 37, -232), 180, 180)
        c.drawPath(p, P('#7a4f33', a))
        c.drawRect(skia.Rect(-38, -270, 38, -258), P('#6a4229', a))
    elif kind == 'pony':
        c.drawOval(skia.Rect(-52, -268, -26, -220), P('#3a3d45', a))
    elif kind == 'police':
        rrect(c, -36, -292, 36, -270, 8, P('#1d2436', a))
        rrect(c, 10, -278, 58, -270, 4, P('#1d2436', a))
    c.restore()


def you(c, x, y, h, pose=None, flip=False, rot=0.0, alpha=1.0, back=False):
    person(c, x, y, h, pose=pose, flip=flip, rot=rot, alpha=alpha, back=back, band=True)


def theo(c, x, y, h, pose=None, flip=False, rot=0.0, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, rot=rot, alpha=alpha, body=THEO, band=False)
    _hair(c, x, y, h, 'beanie', flip, rot=rot, a=alpha)


def cole(c, x, y, h, pose=None, flip=False, rot=0.0, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, rot=rot, alpha=alpha, body=COLE, band=False)
    _hair(c, x, y, h, 'cap', flip, rot=rot, a=alpha)


def bro(c, x, y, h, pose=None, flip=False, alpha=1.0, body=BRO):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=body, band=False)


def other(c, x, y, h, body='#565b68', pose=None, flip=False, alpha=1.0, kid=False, rot=0.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=body, band=False, kid=kid, rot=rot)


def cop(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=COP, band=False)
    _hair(c, x, y, h, 'police', flip, a=alpha)


def crowd(c, x0, x1, y, h, n, t, seed=1, body=BRO, alpha=1.0, bob=1.0, flip_frac=0.5):
    rnd = random.Random(seed)
    for i in range(n):
        x = lerp(x0, x1, (i + rnd.uniform(-0.3, 0.3)) / max(1, n - 1))
        hh = h * rnd.uniform(0.9, 1.08)
        ph = rnd.uniform(0, 6)
        pose = dict(larm=rnd.uniform(-10, 20), rarm=rnd.uniform(-20, 10) + 25 * bob * max(0, math.sin(t * 4 + ph)),
                    rarm2=rnd.uniform(-10, 10))
        bro(c, x, y + rnd.uniform(-8, 8) - 6 * bob * abs(math.sin(t * 4 + ph)), hh, pose=pose,
            flip=rnd.random() < flip_frac, alpha=alpha, body=mix(body, '#000000', rnd.uniform(0, 0.25)))


POSE_LIE = dict(larm=4, larm2=2, rarm=-4, rarm2=-2, lleg=-2, lleg2=0, rleg=2, rleg2=0)
POSE_HOLD = dict(rarm=70, rarm2=110)                # holding something in front
POSE_CUP = dict(rarm=40, rarm2=150)                 # cup raised to chest
POSE_PHONE = dict(rarm=35, rarm2=170)               # phone at the ear
POSE_SLUMP = dict(POSE_SIT, larm=40, larm2=60, rarm=44, rarm2=64)
POSE_ARMS_UP = dict(larm=-150, larm2=-170, rarm=150, rarm2=170)
POSE_POINT = dict(rarm=100, rarm2=95)
POSE_REACH_DOWN = dict(rarm=60, rarm2=40)
POSE_CROUCH = dict(lleg=60, lleg2=-30, rleg=70, rleg2=-20, rarm=60, rarm2=40)


def lying(c, fn, x, y, h, **kw):
    """a figure lying on its back, head to the left; (x, y) = feet."""
    fn(c, x, y, h, pose=POSE_LIE, rot=-90, **kw)


# ---------- the house ----------
def house_bg(mode):
    """the house with the columns, seen from the lawn. mode: dusk, night, day, dead"""
    def f(c):
        sky = {'dusk': ['#1b2033', '#4a4256', '#a8735a'], 'night': ['#04060c', '#0b1020', '#172033'],
               'day': ['#7d8fa3', '#a9b5bf', '#cfd3cf'], 'dead': ['#6f747c', '#8c9096', '#a3a5a6']}[mode]
        c.drawRect(skia.Rect(0, 0, W, 800), P(shader=lin(0, 0, 0, 800, sky, [0, 0.6, 1])))
        rnd = random.Random(4)
        tree = {'dusk': '#14161e', 'night': '#06080d', 'day': '#3e4a3c', 'dead': '#4c524a'}[mode]
        for k in range(14):
            x = rnd.uniform(-60, W + 60)
            if 380 < x < 1540:
                x = rnd.choice([rnd.uniform(-60, 360), rnd.uniform(1560, W + 60)])
            r = rnd.uniform(110, 210)
            c.drawCircle(x, 560 - rnd.uniform(0, 160), r, P(tree))
            c.drawRect(skia.Rect(x - 12, 560, x + 12, 780), P(mix(tree, '#000000', 0.3)))
        wall = {'dusk': '#c9c3b6', 'night': '#5c5f66', 'day': '#e8e4da', 'dead': '#b3b1aa'}[mode]
        trim = mix(wall, '#ffffff', 0.25) if mode != 'night' else '#7a7d84'
        shade = mix(wall, '#000000', 0.35)
        # body of the house
        c.drawRect(skia.Rect(430, 250, 1490, 760), P(shader=lin(0, 250, 0, 760, [mix(wall, '#ffffff', 0.08), wall, shade])))
        for yy in range(262, 760, 26):
            c.drawLine(430, yy, 1490, yy, P('#000000', 0.06, stroke=2))
        # roof + pediment
        roof = skia.Path()
        roof.addPoly([(400, 252), (960, 70), (1520, 252)], True)
        c.drawPath(roof, P(mix(wall, '#000000', 0.55)))
        ped = skia.Path()
        ped.addPoly([(560, 300), (960, 150), (1360, 300)], True)
        c.drawPath(ped, P(trim))
        c.drawPath(ped, P(shade, stroke=6))
        c.drawRect(skia.Rect(540, 296, 1380, 322), P(trim))
        # windows (two floors), door, plaque
        lit_rnd = random.Random(7)
        for row, wy in enumerate((380, 560)):
            for wx in (500, 640, 1260, 1400):
                lit = mode in ('night', 'dusk') and lit_rnd.random() < (0.75 if mode == 'night' else 0.45)
                gl = {'day': '#55606c', 'dead': '#2a2d31'}.get(mode, '#e8c07a' if lit else '#141821')
                rrect(c, wx - 40, wy, wx + 40, wy + 110, 3, P(shade))
                c.drawRect(skia.Rect(wx - 32, wy + 8, wx + 32, wy + 102), P(gl))
                c.drawLine(wx, wy + 8, wx, wy + 102, P(shade, stroke=4))
                c.drawLine(wx - 32, wy + 55, wx + 32, wy + 55, P(shade, stroke=4))
                if lit:
                    c.drawCircle(wx, wy + 55, 90, P('#e8c07a', 0.12, blur=30))
                if mode == 'dead' and row == 1:
                    for k in range(2):
                        c.drawLine(wx - 36, wy + 30 + k * 40, wx + 36, wy + 46 + k * 40, P('#8a7454', stroke=10))
        rrect(c, 900, 560, 1020, 760, 6, P('#2a2420' if mode != 'dead' else '#3a3632'))
        if mode in ('night', 'dusk'):
            c.drawRect(skia.Rect(912, 572, 1008, 640), P('#e8c07a', 0.6))
        # plaque above the door: a house number, never letters
        if mode == 'dead':
            rrect(c, 880, 470, 1040, 530, 6, P(mix(wall, '#ffffff', 0.15)))
            rrect(c, 880, 470, 1040, 530, 6, P(shade, 0.5, stroke=3))
        else:
            rrect(c, 880, 470, 1040, 530, 6, P('#2a2420'))
            text(c, '1408', 960, 517, 44, 'anton', '#d9c9a0')
        # columns
        for cx in (560, 690, 820, 1100, 1230, 1360):
            c.drawRect(skia.Rect(cx - 22, 322, cx + 22, 740), P(shader=lin(cx - 22, 0, cx + 22, 0, [shade, trim, mix(trim, '#ffffff', 0.3), shade], [0, 0.35, 0.5, 1])))
            c.drawRect(skia.Rect(cx - 30, 322, cx + 30, 336), P(trim))
            c.drawRect(skia.Rect(cx - 30, 728, cx + 30, 744), P(trim))
        # porch + steps
        c.drawRect(skia.Rect(470, 740, 1450, 770), P(mix(wall, '#000000', 0.2)))
        for k in range(3):
            c.drawRect(skia.Rect(860 - k * 30, 770 + k * 18, 1060 + k * 30, 788 + k * 18), P(mix(wall, '#000000', 0.25 + k * 0.08)))
        # lawn + path
        grass = {'dusk': '#1f2a1f', 'night': '#0b110c', 'day': '#4f6a45', 'dead': '#6a6a4a'}[mode]
        c.drawRect(skia.Rect(0, 770, W, H), P(shader=lin(0, 770, 0, H, [grass, mix(grass, '#000000', 0.4)])))
        path = skia.Path()
        path.addPoly([(880, 824), (1040, 824), (1200, H), (720, H)], True)
        c.drawPath(path, P(mix(wall, '#000000', 0.45)))
        if mode == 'dead':
            for k in range(60):
                x = rnd.uniform(0, W)
                c.drawLine(x, 800 + rnd.uniform(0, 260), x + rnd.uniform(-6, 6), 780 + rnd.uniform(0, 240), P('#7a7a52', stroke=3))
            rrect(c, 1560, 640, 1760, 760, 6, P('#e9e3d6'))
            c.drawRect(skia.Rect(1652, 760, 1668, 860), P('#5a5650'))
            text(c, 'CLOSED', 1660, 690, 40, 'anton', RED)
            text(c, 'BY ORDER OF', 1660, 722, 18, 'bold', '#5a564c')
            text(c, 'THE UNIVERSITY', 1660, 744, 18, 'bold', '#5a564c')
    return cached(('house', mode), f)


def house(c, t, mode='night', porch=1.0, dim_windows=0.0):
    draw_img(c, house_bg(mode), 0, 0)
    if mode in ('night', 'dusk') and porch > 0:
        for lx in (880, 1040):
            c.drawCircle(lx, 600, 10, P('#fff1c6', porch))
            c.drawCircle(lx, 600, 120, P('#ffd98a', 0.22 * porch, blur=40))
    if dim_windows > 0:
        # windows go dark one by one
        order = [(1400, 560), (500, 380), (1260, 380), (640, 560), (1400, 380), (500, 560), (640, 380), (1260, 560)]
        for i, (wx, wy) in enumerate(order):
            k = clamp(dim_windows * len(order) - i)
            if k > 0:
                c.drawRect(skia.Rect(wx - 34, wy + 6, wx + 34, wy + 104), P('#0b0d12', k))


# ---------- the basement ----------
def basement_bg(mode):
    """mode: bulb (one harsh bulb), party (blue LEDs), dark (only the stair light)"""
    def f(c):
        wall = {'bulb': '#3b3a37', 'party': '#1a1d2b', 'dark': '#16161a'}[mode]
        c.drawRect(skia.Rect(0, 0, W, 780), P(shader=lin(0, 0, 0, 780, [mix(wall, '#000000', 0.5), wall, mix(wall, '#000000', 0.2)])))
        # cinder blocks
        for r_ in range(0, 15):
            y = 150 + r_ * 44
            off = 0 if r_ % 2 else 60
            c.drawLine(0, y, W, y, P('#000000', 0.22, stroke=3))
            for x in range(-120 + off, W, 120):
                c.drawLine(x, y, x, y + 44, P('#000000', 0.18, stroke=3))
        rnd = random.Random(11)
        for _ in range(26):
            x, y, r = rnd.uniform(0, W), rnd.uniform(160, 760), rnd.uniform(30, 120)
            c.drawCircle(x, y, r, P('#000000', rnd.uniform(0.05, 0.12), blur=r * 0.7))
        # ceiling joists + pipe
        c.drawRect(skia.Rect(0, 0, W, 150), P(mix(wall, '#000000', 0.6)))
        for x in range(40, W, 150):
            c.drawRect(skia.Rect(x, 0, x + 26, 150), P(mix(wall, '#000000', 0.75)))
        c.drawRect(skia.Rect(0, 118, W, 138), P('#4a4f57'))
        # high little windows (ground level outside)
        for wx in (720, 1220):
            rrect(c, wx, 170, wx + 220, 250, 4, P('#0b0d12'))
            c.drawRect(skia.Rect(wx + 8, 178, wx + 212, 242), P('#151a24' if mode != 'bulb' else '#1c222c'))
        # stairs on the left
        st = skia.Path()
        st.addPoly([(0, 160), (120, 160), (560, 780), (0, 780)], True)
        c.drawPath(st, P('#1a1714'))
        for k in range(12):
            y = 200 + k * 50
            x = 120 + (y - 160) * (440 / 620)
            c.drawRect(skia.Rect(0, y, x, y + 10), P('#2e2924'))
        c.drawLine(140, 140, 600, 700, P('#4a4038', stroke=8))
        # floor
        fl = {'bulb': '#2a2826', 'party': '#11131b', 'dark': '#0e0e10'}[mode]
        c.drawRect(skia.Rect(0, 780, W, H), P(shader=lin(0, 780, 0, H, [fl, mix(fl, '#000000', 0.5)])))
        c.drawLine(0, 780, W, 780, P('#000000', 0.5, stroke=4))
        for _ in range(9):
            x, y = rnd.uniform(700, W), rnd.uniform(800, 1040)
            c.drawOval(skia.Rect(x - 80, y - 14, x + 80, y + 14), P('#000000', 0.18, blur=8))
        # old couch on the right
        cc = '#3d3030' if mode == 'bulb' else '#24222c'
        rrect(c, 1240, 620, 1760, 760, 24, P(cc))
        rrect(c, 1220, 580, 1290, 780, 20, P(mix(cc, '#000000', 0.2)))
        rrect(c, 1710, 580, 1780, 780, 20, P(mix(cc, '#000000', 0.2)))
        rrect(c, 1250, 540, 1750, 640, 22, P(mix(cc, '#000000', 0.1)))
        c.drawRect(skia.Rect(1260, 760, 1280, 790), P('#111111'))
        c.drawRect(skia.Rect(1720, 760, 1740, 790), P('#111111'))
    return cached(('base', mode), f)


def basement(c, t, mode='bulb', bass=0.0, lights=1.0, siren=0.0):
    draw_img(c, basement_bg(mode), 0, 0)
    if mode == 'bulb':
        sw = math.sin(t * 1.3) * 6
        c.drawLine(960, 0, 960 + sw, 230, P('#111111', stroke=3))
        c.drawCircle(960 + sw, 248, 20, P('#fff4d0', lights))
        c.drawCircle(960 + sw, 248, 90, P('#fff1c6', 0.35 * lights, blur=40))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960 + sw, 300, 1100, [('#000000', 0), ('#000000', 0.25), ('#000000', 0.75)], [0, 0.35, 1])))
    elif mode == 'party':
        pulse = 0.65 + 0.35 * max(0, math.sin(t * 2 * math.pi * 2.1)) * bass + 0.2 * (1 - bass)
        c.drawRect(skia.Rect(0, 140, W, 150), P(BLUE, 0.9 * lights))
        c.drawRect(skia.Rect(0, 0, W, 520), P(shader=lin(0, 140, 0, 520, [(BLUE, 0.35 * pulse * lights), (BLUE, 0)])))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1500, 700, 900, [('#b02a6a', 0.10 * pulse * lights), ('#b02a6a', 0)])))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 540, 1150, [('#000000', 0), ('#000000', 0.7)], [0.3, 1])))
    else:
        c.drawRect(skia.Rect(0, 0, 620, H), P(shader=rad(140, 160, 700, [('#ffe2a8', 0.20 * lights), ('#ffe2a8', 0)])))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(400, 400, 1300, [('#000000', 0.1), ('#000000', 0.8)])))
    if siren > 0:
        ph = int(t * 3) % 2
        colr = '#ff3b30' if ph else '#3a6bff'
        for wx in (720, 1220):
            c.drawRect(skia.Rect(wx + 8, 178, wx + 212, 242), P(colr, 0.8 * siren))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1100 if ph else 830, 230, 1100, [(colr, 0.28 * siren), (colr, 0)])))


def ceiling_waves(c, t, a=1.0, x0=300, x1=1700):
    """music upstairs: rings pulsing down from the ceiling"""
    for i, x in enumerate(range(x0, x1, 350)):
        for k in range(3):
            ph = (t * 1.6 + k / 3 + i * 0.2) % 1.0
            r = 20 + ph * 110
            p = skia.Path()
            p.addArc(skia.Rect(x - r, 150 - r, x + r, 150 + r), 30, 120)
            c.drawPath(p, P('#9fb4ff', a * (1 - ph) * 0.5, stroke=5))


# ---------- dorm, campus, lecture hall, hospital, dining hall ----------
def dorm_bg(mode='night'):
    def f(c):
        wall = '#2b2f3a' if mode == 'night' else '#6c6a66'
        c.drawRect(skia.Rect(0, 0, W, 760), P(shader=lin(0, 0, 0, 760, [mix(wall, '#000000', 0.35), wall])))
        rrect(c, 800, 170, 1120, 460, 6, P(mix(wall, '#000000', 0.5)))
        c.drawRect(skia.Rect(816, 186, 1104, 444), P('#0c1424' if mode == 'night' else '#a9bccb'))
        c.drawLine(960, 186, 960, 444, P(mix(wall, '#000000', 0.5), stroke=8))
        if mode == 'night':
            c.drawCircle(1050, 240, 18, P('#dfe6f0', 0.8))
        # posters
        rrect(c, 250, 220, 430, 440, 4, P('#3d4456' if mode == 'night' else '#8a8f99'))
        rrect(c, 1490, 230, 1650, 420, 4, P('#4a3d46' if mode == 'night' else '#9a8f8a'))
        c.drawRect(skia.Rect(0, 760, W, H), P('#1a1b20' if mode == 'night' else '#4a4640'))
        # two beds
        for x0 in (90, 1260):
            rrect(c, x0, 600, x0 + 570, 700, 10, P('#3a3f4c' if mode == 'night' else '#6d7280'))
            rrect(c, x0, 560, x0 + 570, 620, 14, P('#56607a' if mode == 'night' else '#8c96ac'))
            rrect(c, x0 + (20 if x0 < 900 else 430), 530, x0 + (140 if x0 < 900 else 550), 580, 16, P('#c9cdd6' if mode == 'night' else '#e6e8ee'))
            c.drawRect(skia.Rect(x0 + 10, 700, x0 + 30, 790), P('#222222'))
            c.drawRect(skia.Rect(x0 + 540, 700, x0 + 560, 790), P('#222222'))
        # desk in the middle
        rrect(c, 790, 600, 1130, 620, 4, P('#4a3d32'))
        c.drawRect(skia.Rect(810, 620, 830, 790), P('#3a2f26'))
        c.drawRect(skia.Rect(1090, 620, 1110, 790), P('#3a2f26'))
        rrect(c, 840, 520, 980, 600, 6, P('#1a1c22'))
    return cached(('dorm', mode), f)


def dorm(c, t, mode='night', glow=0.0, gx=400, gy=560):
    draw_img(c, dorm_bg(mode), 0, 0)
    if mode == 'night':
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 320, 1200, [('#6f8fd0', 0.10), ('#000000', 0.55)])))
    if glow > 0:
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(gx, gy, 700, [('#bcd2ff', 0.45 * glow), ('#bcd2ff', 0)])))
        c.drawCircle(gx, gy, 14, P('#e8f0ff', glow))


def campus_bg(mode='night'):
    def f(c):
        sky = {'night': ['#03050b', '#0a1020', '#141b2c'], 'dawn': ['#1b2236', '#4a4a5e', '#8a6a5e'],
               'gold': ['#4a5f80', '#c7a27a', '#f0c58a']}[mode]
        c.drawRect(skia.Rect(0, 0, W, 760), P(shader=lin(0, 0, 0, 760, sky, [0, 0.6, 1])))
        bld = {'night': '#0a0c12', 'dawn': '#23242e', 'gold': '#5a4a44'}[mode]
        rnd = random.Random(5)
        x = -50
        while x < W:
            bw = rnd.uniform(220, 420)
            bh = rnd.uniform(180, 330)
            c.drawRect(skia.Rect(x, 760 - bh, x + bw, 760), P(bld))
            if rnd.random() < 0.5:
                p = skia.Path()
                p.addPoly([(x + bw / 2 - 30, 760 - bh), (x + bw / 2, 760 - bh - 110), (x + bw / 2 + 30, 760 - bh)], True)
                c.drawPath(p, P(bld))
            for wy in range(int(760 - bh + 30), 730, 46):
                for wx in range(int(x + 20), int(x + bw - 30), 50):
                    if rnd.random() < (0.12 if mode == 'night' else 0.05):
                        c.drawRect(skia.Rect(wx, wy, wx + 16, wy + 22), P('#e8c88a', 0.45))
            x += bw + rnd.uniform(10, 60)
        g = {'night': '#090c0a', 'dawn': '#1c2420', 'gold': '#4d5a3a'}[mode]
        c.drawRect(skia.Rect(0, 760, W, H), P(g))
        c.drawRect(skia.Rect(0, 820, W, 880), P({'night': '#1a1c22', 'dawn': '#3a3a40', 'gold': '#8a7a62'}[mode]))
        for k in range(7):
            tx = 120 + k * 300 + rnd.uniform(-40, 40)
            c.drawCircle(tx, 600, rnd.uniform(90, 140), P(mix(bld, '#000000', 0.2)))
            c.drawRect(skia.Rect(tx - 10, 600, tx + 10, 780), P(mix(bld, '#000000', 0.3)))
    return cached(('campus', mode), f, w=W, h=H)


def campus(c, t, mode='night', lamps=True):
    draw_img(c, campus_bg(mode), 0, 0)
    if lamps and mode != 'gold':
        for lx in (260, 900, 1540):
            c.drawRect(skia.Rect(lx - 5, 560, lx + 5, 820), P('#15171c'))
            c.drawCircle(lx, 556, 14, P('#fff2c8'))
            c.drawCircle(lx, 556, 90, P('#ffd98a', 0.2, blur=30))
            c.drawOval(skia.Rect(lx - 200, 800, lx + 200, 870), P('#ffd98a', 0.12, blur=20))


def lecture_bg():
    def f(c):
        fill(c, '#0c0d12')
        rrect(c, 780, 90, 1560, 330, 6, P('#cfd8e8'))
        c.drawRect(skia.Rect(780, 90, 1560, 330), P(shader=lin(0, 90, 0, 330, [('#ffffff', 0.2), ('#7f8fa8', 0.2)])))
        for k in range(5):
            c.drawRect(skia.Rect(860, 140 + k * 34, 860 + random.Random(k).uniform(300, 600), 156 + k * 34), P('#5a6478'))
        rnd = random.Random(3)
        for r_ in range(7):
            y = 420 + r_ * 75
            c.drawRect(skia.Rect(0, y + 22, W, y + 40), P('#1d1f27'))
            n = 18 + r_ * 2
            for i in range(n):
                x = (i + 0.5) * W / n + rnd.uniform(-10, 10)
                s = 0.75 + r_ * 0.08
                c.drawCircle(x, y - 6 * s, 18 * s, P(mix('#2a2d38', '#4a4f5e', rnd.random())))
                rrect(c, x - 22 * s, y + 8 * s, x + 22 * s, y + 40 * s, 10 * s, P(mix('#22252f', '#3a3e4b', rnd.random())))
    return cached('lecture', f)


def hospital_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, 760), P(shader=lin(0, 0, 0, 760, ['#6c7a78', '#8a9896', '#7a8886'])))
        c.drawRect(skia.Rect(0, 470, W, 490), P('#5a6866'))
        c.drawRect(skia.Rect(0, 760, W, H), P(shader=lin(0, 760, 0, H, ['#9aa3a6', '#6a7376'])))
        for x in range(0, W, 160):
            c.drawLine(x, 760, x - 120, H, P('#000000', 0.06, stroke=2))
        rrect(c, 1380, 220, 1640, 600, 6, P('#d9dde0'))
        c.drawRect(skia.Rect(1500, 230, 1520, 600), P('#b9bec2'))
        rrect(c, 1400, 140, 1620, 200, 6, P(RED))
        text(c, 'EMERGENCY', 1510, 184, 40, 'anton', '#ffffff')
        rrect(c, 120, 300, 360, 720, 10, P('#2b2f36'))
        rrect(c, 140, 320, 340, 520, 6, P('#151a20'))
        for k in range(4):
            for j in range(3):
                rrect(c, 160 + j * 62, 340 + k * 44, 206 + j * 62, 376 + k * 44, 4, P(['#b83a35', '#3a7ab8', '#e0b23a'][(k + j) % 3]))
        for k in range(7):
            x = 480 + k * 120
            rrect(c, x, 640, x + 100, 700, 10, P('#2f6a9a'))
            rrect(c, x + 6, 560, x + 94, 650, 14, P('#3a7ab8'))
            c.drawRect(skia.Rect(x + 10, 700, x + 18, 780), P('#444a52'))
            c.drawRect(skia.Rect(x + 82, 700, x + 90, 780), P('#444a52'))
        c.drawRect(skia.Rect(470, 696, 1330, 706), P('#444a52'))
    return cached('hospital', f)


def hospital(c, t, flicker=True):
    draw_img(c, hospital_bg(), 0, 0)
    on = 1.0
    if flicker and (noise1(t * 7, 3) > 0.75):
        on = 0.55
    rrect(c, 700, 40, 1220, 70, 6, P('#f4fbff', on))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 60, 1100, [('#f4fbff', 0.18 * on), ('#000000', 0.45)])))


def dining_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, 760), P(shader=lin(0, 0, 0, 760, ['#5a4a3e', '#7a6656', '#6a584a'])))
        for k in range(4):
            x = 160 + k * 440
            rrect(c, x, 110, x + 300, 560, 120, P('#e8d2a8'))
            c.drawRect(skia.Rect(x, 110, x + 300, 560), P(shader=lin(0, 110, 0, 560, [('#fff2cf', 0.6), ('#e0b47a', 0.4)])))
            c.drawLine(x + 150, 110, x + 150, 560, P('#5a4a3e', stroke=8))
        c.drawRect(skia.Rect(0, 760, W, H), P(shader=lin(0, 760, 0, H, ['#4a3a2e', '#2a201a'])))
        rnd = random.Random(8)
        for k in range(6):
            x = rnd.uniform(0, W)
            person(c, x, 760, 170, pose=POSE_SIT, flip=rnd.random() < 0.5, body=mix('#4a3d34', '#6a5a4e', rnd.random()), band=False)
        c.drawRect(skia.Rect(0, 0, W, 760), P('#3a2a1e', 0.25))
    return cached('dining', f)


# ---------- props ----------
def cup(c, x, y, s=1.0, level=0.7, rot=0.0, a=1.0, color='#a8322e'):
    """plain plastic cup; (x, y) = bottom centre"""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    p = skia.Path()
    p.addPoly([(-26, 0), (26, 0), (36, -100), (-36, -100)], True)
    c.drawPath(p, P(color, a))
    c.drawRect(skia.Rect(-34, -100, 34, -92), P(mix(color, '#ffffff', 0.35), a))
    c.drawLine(-28, -20, -32, -80, P('#ffffff', 0.18 * a, stroke=4))
    c.restore()


def bid_card(c, x, y, s=1.0, rot=0.0, a=1.0, name=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    rrect(c, -230, -150, 230, 150, 10, P('#000000', 0.4 * a, blur=14))
    rrect(c, -220, -140, 220, 140, 10, P('#f1ead8', a))
    rrect(c, -204, -124, 204, 124, 6, P('#b59a5a', a, stroke=3))
    text(c, 'YOU ARE INVITED', 0, -62, 38, 'anton', '#2a2420', a)
    text(c, 'TO PLEDGE', 0, -20, 30, 'black', '#6a5a3a', a)
    # handwritten name: a hand-drawn squiggle line
    if name > 0:
        p = skia.Path()
        p.moveTo(-150, 60)
        n = int(40 * name)
        for i in range(1, n + 1):
            u = i / 40
            p.lineTo(-150 + 300 * u, 60 + 12 * math.sin(u * 23) - 8 * math.sin(u * 7))
        c.drawPath(p, P('#1f2a4a', a, stroke=5))
    c.drawLine(-160, 82, 160, 82, P('#8a7a5a', a, stroke=2))
    c.restore()


def phone_screen(c, x, y, s=1.0, rot=0.0, glow=1.0):
    """translate into phone-screen coords (-138..138, -288..288). caller save/restore."""
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    if glow > 0:
        c.drawRect(skia.Rect(-420, -520, 420, 520), P(shader=rad(0, 0, 520, [('#9fc4ff', 0.16 * glow), ('#9fc4ff', 0)])))
    rrect(c, -150, -300, 150, 300, 36, P('#0b0c10'))
    rrect(c, -138, -288, 138, 288, 28, P('#111520'))
    clip = skia.Path()
    clip.addRRect(skia.RRect.MakeRectXY(skia.Rect(-138, -288, 138, 288), 28, 28))
    c.clipPath(clip, doAntiAlias=True)


def phone_msgs(c, st, t, msgs, x=960, y=470, s=1.3, head='COLE', clock=None, buzz=False, t0=0.2, gap=0.5):
    """a chat on a phone. msgs = [(text, 'in'|'out'), ...]"""
    c.save()
    bx = math.sin(t * 70) * 5 if buzz and (t * 2) % 1.4 < 0.5 else 0
    phone_screen(c, x + bx, y, s)
    c.drawRect(skia.Rect(-138, -288, 138, 288), P(shader=lin(0, -288, 0, 288, ['#151a26', '#0b0e16'])))
    c.drawRect(skia.Rect(-138, -288, 138, -210), P('#1c2230'))
    c.drawCircle(-90, -246, 20, P('#4a5066'))
    text(c, head, -58, -236, 28, 'black', '#ffffff', align='left')
    if clock:
        text(c, clock, 100, -258, 18, 'bold', DIM, align='center')
    yy = -170
    for i, (m, side) in enumerate(msgs):
        k = back((st - t0 - i * gap) / 0.3)
        if k <= 0:
            continue
        lines = wrap(m, 24, 190, 'bold')
        hgt = 22 + len(lines) * 30
        c.save()
        if side == 'in':
            c.translate(-122, yy)
            c.scale(k, k)
            w = max(tw(l, 24, 'bold') for l in lines) + 32
            rrect(c, 0, 0, w, hgt, 16, P('#e9ecf2'))
            for j, l in enumerate(lines):
                text(c, l, 16, 34 + j * 30, 24, 'bold', '#14161c', align='left')
        else:
            w = max(tw(l, 24, 'bold') for l in lines) + 32
            c.translate(122 - w, yy)
            c.scale(k, k)
            rrect(c, 0, 0, w, hgt, 16, P(RED))
            for j, l in enumerate(lines):
                text(c, l, 16, 34 + j * 30, 24, 'bold', '#ffffff', align='left')
        c.restore()
        yy += hgt + 16
    c.restore()


def phone_lock(c, st, t, clock, items, x=960, y=470, s=1.3, buzz=False, sub=None):
    """lock screen with notifications popping in"""
    c.save()
    bx = math.sin(t * 70) * 5 if buzz and (t * 2) % 1.4 < 0.5 else 0
    phone_screen(c, x + bx, y, s)
    c.drawRect(skia.Rect(-138, -288, 138, 288), P(shader=lin(0, -288, 0, 288, ['#1b2233', '#0b0e16'])))
    text(c, clock, 0, -160, 84, 'anton', '#ffffff', 0.95)
    if sub:
        text(c, sub, 0, -122, 20, 'bold', DIM)
    for i, it in enumerate(items):
        k = back((st - 0.2 - i * 0.4) / 0.35)
        if k <= 0:
            continue
        yy = -70 + i * 88
        c.save()
        c.translate(0, yy)
        c.scale(k, k)
        rrect(c, -126, -36, 126, 40, 14, P('#e9ecf2', 0.92))
        c.drawCircle(-98, 2, 16, P(RED))
        text(c, it, -74, 12, fit(it, 24, 190, 'bold'), 'bold', '#14161c', align='left')
        c.restore()
    c.restore()


def phone_dial(c, st, t, x=960, y=470, s=1.3, typed='911', press=0.0, calling=0.0):
    c.save()
    phone_screen(c, x, y, s)
    c.drawRect(skia.Rect(-138, -288, 138, 288), P('#0c0f16'))
    if calling > 0:
        text(c, '911', 0, -150, 90, 'anton', '#ffffff')
        secs = int(max(0, st - 0.2))
        text(c, 'CALLING...' if secs < 1 else '00:%02d' % min(59, secs), 0, -100, 30, 'bold', GREEN)
        for k in range(3):
            ph = (st * 0.9 + k / 3) % 1.0
            c.drawCircle(0, 20, 40 + ph * 110, P(GREEN, (1 - ph) * 0.6, stroke=4))
        c.drawCircle(0, 200, 44, P('#e0332f'))
        c.drawLine(-18, 200, 18, 200, P('#ffffff', stroke=8))
    else:
        text(c, typed, 0, -170, 80, 'anton', '#ffffff')
        keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#']
        for i, kk in enumerate(keys):
            kx = -80 + (i % 3) * 80
            ky = -90 + (i // 3) * 66
            c.drawCircle(kx, ky, 28, P('#1f2533'))
            text(c, kk, kx, ky + 11, 30, 'bold', '#ffffff')
        pulse = 1 + 0.08 * math.sin(st * 7)
        c.drawCircle(0, 200, 40 * pulse + 10 * press, P(GREEN))
        c.drawCircle(0, 200, (40 * pulse) + 30 * (1 - press) * ((st * 1.5) % 1), P(GREEN, 0.3, stroke=4))
        rrect(c, -14, 186, 14, 214, 6, P('#ffffff'))
    c.restore()


def dtable(c, x0, x1, y, color='#3a2f26'):
    """a table seen from the front, drawn over seated figures (top at y)"""
    rrect(c, x0, y, x1, y + 22, 4, P(mix(color, '#ffffff', 0.08)))
    c.drawRect(skia.Rect(x0 + 10, y + 22, x1 - 10, y + 60), P(color))
    c.drawRect(skia.Rect(x0 + 20, y + 60, x0 + 36, 810), P(mix(color, '#000000', 0.3)))
    c.drawRect(skia.Rect(x1 - 36, y + 60, x1 - 20, 810), P(mix(color, '#000000', 0.3)))


def crate(c, x, y, w=130, h=140):
    """a milk crate to sit on; (x, y) = floor centre"""
    rrect(c, x - w / 2, y - h, x + w / 2, y, 6, P('#2b2f3a'))
    for k in range(1, 4):
        c.drawLine(x - w / 2 + k * w / 4, y - h + 10, x - w / 2 + k * w / 4, y - 10, P('#1a1d24', stroke=6))
    c.drawLine(x - w / 2 + 8, y - h / 2, x + w / 2 - 8, y - h / 2, P('#1a1d24', stroke=6))


def hand_with_phone(c, x, y, s=1.0, a=1.0):
    """a gray hand holding the bottom of the phone (drawn after the phone)"""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -170, 120, 170, 330, 80, P(GRAY, a))
    for k in range(4):
        rrect(c, -150 + k * 74, 90, -96 + k * 74, 200, 26, P(GRAY_L, a))
    rrect(c, -230, 110, -150, 250, 36, P(GRAY_L, a))
    c.drawLine(-120, 300, 100, 300, P(RED, a, stroke=26, cap='butt'))
    c.restore()


def breath_ring(c, st, x, y, r, secs, breaths, a=1.0, label='BREATHS', danger=10):
    """a 60-second ring; breaths = list of seconds when a breath happens; shows the count so far"""
    c.drawCircle(x, y, r, P('#1b1e26', a, stroke=22))
    k = clamp(secs / 60.0)
    p = skia.Path()
    p.addArc(skia.Rect(x - r, y - r, x + r, y + r), -90, 360 * k)
    c.drawPath(p, P(RED, a, stroke=22, cap='butt'))
    for b in breaths:
        if b <= secs:
            ang = math.radians(-90 + 360 * b / 60)
            c.drawCircle(x + math.cos(ang) * r, y + math.sin(ang) * r, 18, P('#ffffff', a))
    n = len([b for b in breaths if b <= secs])
    text(c, str(n), x, y + 70, 230, 'anton', '#ffffff' if n >= danger else RED, a)
    text(c, label, x, y + 130, 34, 'black', DIM, a)
    text(c, '0:%02d' % min(59, int(secs)) if secs < 60 else '1:00', x, y - r - 40, 40, 'anton', DIM, a)


def icon_grid(c, st, n, cols, x0, y0, sp, s, on=(), on_color=None, delay=0.002, base='#3a3f4c', a=1.0, dur=0.0):
    for i in range(n):
        tt = st - i * (delay if not dur else dur / n)
        if tt <= 0:
            continue
        k = clamp(tt / 0.2)
        x = x0 + (i % cols) * sp
        y = y0 + (i // cols) * sp
        person_icon(c, x, y, s, (on_color or RED) if i in on else base, a * k)


def state_grid(c, st, n_on, x0=420, y0=330, sp=108, a=1.0):
    """50 tiles (10 x 5), n_on lit in red, the rest dark"""
    for i in range(50):
        k = clamp((st - 0.1 - i * 0.02) / 0.2)
        if k <= 0:
            continue
        x = x0 + (i % 10) * sp
        y = y0 + (i // 10) * sp
        on = i < n_on
        rrect(c, x, y, x + sp - 14, y + sp - 14, 12, P(RED if on else '#23262f', a * k))
        if not on:
            rrect(c, x, y, x + sp - 14, y + sp - 14, 12, P('#4a4f5c', a * k, stroke=2))


def odds_bar(c, st, frac, big, sub, src, y=470, color=None):
    dark_card(c)
    k = eout((st - 0.2) / 1.0)
    bar_h(c, 260, y, 1400, 70, frac * k, color or RED)
    c.drawLine(260 + 1400 * 0.5, y - 20, 260 + 1400 * 0.5, y + 90, P('#ffffff', 0.25, stroke=2))
    text(c, big, 960, y - 70, 150, 'anton', '#ffffff', clamp(st / 0.3), shadow=0.4)
    headline(c, sub, 960, y + 170, 52, '#ffffff', clamp((st - 0.4) / 0.4), 'black', maxw=1500)
    label_src(c, src, y=y + 240, a=clamp((st - 0.6) / 0.4))


def report_page(c, st, rows, new_row=None, t_new=0.8, title='CAMPUS HAZING TRANSPARENCY REPORT'):
    dark_card(c, '#14202e')
    k = eout(st / 0.5)
    c.save()
    c.translate(0, (1 - k) * 60)
    rrect(c, 260, 150, 1660, 860, 16, P('#eef0f3', k))
    rrect(c, 260, 150, 1660, 210, 16, P('#c9ced6', k))
    c.drawRect(skia.Rect(260, 190, 1660, 210), P('#c9ced6', k))
    for i, colr in enumerate(('#e0605a', '#e0b23a', '#5ac46a')):
        c.drawCircle(300 + i * 34, 180, 10, P(colr, k))
    rrect(c, 420, 166, 1500, 196, 14, P('#ffffff', k))
    text(c, 'university.edu/hazing-report', 440, 190, 20, 'bold', '#6a7080', k, align='left')
    text(c, title, 320, 280, 44, 'anton', '#14161c', k, align='left')
    text(c, 'Published under the federal Stop Campus Hazing Act', 320, 320, 24, 'bold', '#6a7080', k, align='left')
    hdr = ['GROUP', 'FINDING', 'DATE']
    for j, hx in enumerate((320, 900, 1420)):
        text(c, hdr[j], hx, 380, 22, 'black', '#3a3f4c', k, align='left')
    allrows = list(rows) + ([new_row] if new_row else [])
    for i, r in enumerate(allrows):
        y = 420 + i * 70
        kk = k if r is not new_row else back((st - t_new) / 0.4)
        if kk <= 0:
            continue
        hi = r is new_row
        rrect(c, 300, y, 1620, y + 56, 8, P(RED if hi else '#dde1e7', min(1, kk)))
        for j, hx in enumerate((320, 900, 1420)):
            s_ = r[j]
            if s_ == '#':
                c.drawRect(skia.Rect(hx, y + 20, hx + (160 if j == 2 else 300), y + 36), P('#9aa0ab', min(1, kk)))
            else:
                text(c, s_, hx, y + 38, 24, 'black', '#ffffff' if hi else '#14161c', min(1, kk), align='left')
    c.restore()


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
        headline(c, sub2, 960, y + 200, 34, DIM, clamp((st - 0.6) / 0.4), 'bold')


def quote_card(c, st, lines, who, tint='#14202e'):
    dark_card(c, tint)
    k = eout(st / 0.5)
    text(c, '“', 250, 560, 320, 'anton', RED, k)
    y = 380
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


def guess_card(c, st, q1, q2):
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
    for i in range(3):
        on = int(st * 3) % 3 >= i
        c.drawCircle(900 + i * 60, 830, 12, P('#ffffff', 0.85 if on else 0.2))


def tag_tiles(c, st, labels, y=420, active=-1, sp=190, a=1.0, w=176, glow=None, delay=0.15, dark=()):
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
        off = i in dark
        rrect(c, -w / 2, -56, w / 2, 56, 14, P(RED if on else ('#0a0b0e' if off else '#15171d'), a))
        rrect(c, -w / 2, -56, w / 2, 56, 14, P('#3a3e48', a * (0.4 if off else 1), stroke=2))
        size = fit(lab, 40, w - 20, 'anton')
        text(c, lab, 0, 14, size, 'anton', '#ffffff', a * (0.25 if off else 1))
        c.restore()


def choice_cards(c, st, labels, subs, active=-1, y=520):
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
        text(c, lab, 0, 30, fit(lab, 150, 500), 'anton', '#ffffff')
        for j, ln in enumerate(wrap(sub, 32, 480, 'bold')):
            text(c, ln, 0, 110 + j * 38, 32, 'bold', '#d7dce6')
        c.restore()


def checklist(c, st, items, title, src, x=420, y=330):
    dark_card(c, '#14202e')
    text(c, title, 960, y - 90, 64, 'anton', '#ffffff', eout(st / 0.4))
    for i, it in enumerate(items):
        k = back((st - 0.3 - i * 0.5) / 0.35)
        if k <= 0:
            continue
        yy = y + i * 120
        c.save()
        c.translate(x, yy)
        c.scale(k, k)
        rrect(c, 0, -10, 1080, 90, 16, P('#15171d'))
        rrect(c, 20, 6, 88, 74, 10, P(RED))
        c.drawLine(34, 40, 52, 58, P('#ffffff', stroke=9))
        c.drawLine(52, 58, 76, 22, P('#ffffff', stroke=9))
        text(c, it, 120, 58, fit(it, 46, 920, 'black'), 'black', '#ffffff', align='left')
        c.restore()
    label_src(c, src, y=y + len(items) * 120 + 40, a=clamp((st - 0.8) / 0.4))


def speech(c, s, x, y, st, t0=0.0, size=40, color='#ffffff', bg='#0b1020', tail='down'):
    k = back((st - t0) / 0.3)
    if k <= 0:
        return
    w = tw(s, size, 'black') + 56
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    rrect(c, -w / 2, -size * 1.2, w / 2, size * 0.55, 22, P(bg, 0.92))
    rrect(c, -w / 2, -size * 1.2, w / 2, size * 0.55, 22, P(RED, stroke=3))
    p = skia.Path()
    p.addPoly([(-14, size * 0.55), (14, size * 0.55), (0, size * 0.55 + 26)], True)
    c.drawPath(p, P(bg, 0.92))
    text(c, s, 0, 0, size, 'black', color)
    c.restore()


def ecg(c, st, x0, y, w, color=GREEN, a=1.0, bpm=70):
    p = skia.Path()
    n = 220
    for i in range(n + 1):
        u = i / n
        x = x0 + u * w
        ph = (u * 4 - st * bpm / 60) % 1.0
        v = 0
        if 0.40 < ph < 0.44:
            v = -90 * math.sin((ph - 0.40) / 0.04 * math.pi)
        elif 0.44 < ph < 0.47:
            v = 40 * math.sin((ph - 0.44) / 0.03 * math.pi)
        elif 0.6 < ph < 0.7:
            v = -18 * math.sin((ph - 0.6) / 0.1 * math.pi)
        if i == 0:
            p.moveTo(x, y + v)
        else:
            p.lineTo(x, y + v)
    c.drawPath(p, P(color, a, stroke=5))


def sound_waves(c, x, y, st, color='#ffffff', a=1.0, n=3, flip=False):
    for k in range(n):
        ph = (st * 1.2 + k / n) % 1.0
        r = 30 + ph * 140
        p = skia.Path()
        ang0 = -40 if not flip else 140
        p.addArc(skia.Rect(x - r, y - r, x + r, y + r), ang0, 80)
        c.drawPath(p, P(color, a * (1 - ph) * 0.8, stroke=6))


def bar_h(c, x, y, w, h, frac, color, a=1.0, bg='#20232b'):
    rrect(c, x, y, x + w, y + h, h / 2, P(bg, a))
    if frac > 0:
        rrect(c, x, y, x + max(h, w * frac), y + h, h / 2, P(color, a))


def scene_placeholder(C):
    def d(c, t):
        dark_card(c)
        headline(c, C.sc['id'], 960, 500, 120)
    return d


# ======================= COLD OPEN =======================
def scene_open(C):
    def Couch(c, t, st):
        c.save()
        cam(c, 1400, 680, 1.3 + 0.06 * st)
        basement(c, t, 'party', bass=1.0)
        ceiling_waves(c, t, 0.8)
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1450, 640, 520, [('#8fa8ff', 0.16), ('#8fa8ff', 0)])))
        lying(c, theo, 1700, 616, 300)
        crate(c, 1150, 790)
        you(c, 1150, 790, 330, pose=dict(POSE_SIT, rarm=60, rarm2=80), flip=False)
        c.restore()
        pill(c, '12:41 AM', 960, 120, 48, accent=RED, a=eout(st / 0.3))
        vignette(c, 0.6)
        grain(c, t)

    def Dial(c, t, st):
        dark_card(c, '#101a2e')
        phone_dial(c, st, t, 960, 420, 1.25, typed='911')
        hand_with_phone(c, 960, 650, 0.9)
        grain(c, t)

    def Grip(c, t, st):
        c.save()
        cam(c, 1150, 620, 1.2 + 0.06 * st)
        basement(c, t, 'dark')
        lying(c, theo, 1700, 616, 300)
        crate(c, 1150, 790)
        you(c, 1150, 790, 330, pose=POSE_SIT)
        cole(c, 1010, 800, 380, pose=dict(rarm=82, rarm2=100), flip=False)
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(980, 420, 700, [(RED, 0.10), (RED, 0)])))
        vignette(c, 0.7)
        grain(c, t)

    def Finished(c, t, st):
        c.save()
        cam(c, 960, 480, 1.0 + 0.04 * st)
        house(c, t, 'night', porch=1 - clamp(st / 2.5), dim_windows=clamp(st / 2.6))
        c.restore()
        stamp_on(c, 'FINISHED', 960, 470, st, 1.6, 150)
        vignette(c, 0.5)
        grain(c, t)

    def Breaths(c, t, st):
        dark_card(c, '#101a2e')
        secs = 18 + st * 6
        breath_ring(c, st, 960, 450, 260, secs, [4, 14, 26, 38, 50])
        grain(c, t)

    def Rewind(c, t, st):
        dark_card(c, '#14202e')
        seq = ['NIGHT 54', 'NIGHT 40', 'NIGHT 22', 'NIGHT 9', 'BID DAY']
        i = min(len(seq) - 1, int(st / 0.42))
        jit = math.sin(t * 60) * 6 if i < len(seq) - 1 else 0
        text(c, seq[i], 960 + jit, 600, 240, 'anton', '#ffffff' if i < len(seq) - 1 else RED, 1, shadow=0.5)
        for k in range(14):
            y = (k * 80 + st * 900) % 1080
            c.drawRect(skia.Rect(0, y, W, y + 3), P('#ffffff', 0.05))
        for dx in (0, 100):
            p = skia.Path()
            p.addPoly([(800 + dx, 250), (900 + dx, 190), (900 + dx, 310)], True)
            c.drawPath(p, P('#ffffff', 0.8))
        grain(c, t)

    def Title(c, t, st):
        c.save()
        cam(c, 960, 520, 1.0 + 0.03 * st)
        house(c, t, 'dusk')
        c.restore()
        fill(c, '#050507', 0.7)
        a1 = eout(st / 0.5)
        text(c, 'WHAT IF YOU JOINED', 960, 330 + (1 - a1) * 30, 84, 'black', '#ffffff', a1, shadow=0.4)
        sc = lerp(1.25, 1.0, eout((st - 0.25) / 0.45))
        a2 = clamp((st - 0.25) / 0.25)
        c.save()
        c.translate(960, 560)
        c.scale(sc, sc)
        text(c, 'A FRAT THAT HAZES?', 0, 0, 190, 'anton', RED, a2, shadow=0.6)
        c.restore()
        for i, lab in enumerate(['BID DAY', 'WEEK 1', 'WEEK 5', 'NIGHT 54']):
            on = st > 0.9 + i * 0.25
            text(c, lab, 960 - 1.5 * 260 + i * 260, 760, 44, 'anton', RED if on else '#ffffff', 1.0 if on else 0.25)

    shots = [(0, Couch), (C.cut(2), Dial), (C.cut(3), Grip), (C.cut(4), Finished), (C.cut(5), Breaths),
             (C.cut(6), Rewind), (C.cut(7), Title)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C1: BID DAY =======================
def scene_c1(C):
    def Porch(c, t, st):
        c.save()
        cam(c, 960, 700, 1.02 + 0.05 * st)
        house(c, t, 'dusk')
        rnd = random.Random(2)
        for i in range(18):
            x = 500 + i * 52 + rnd.uniform(-10, 10)
            bro(c, x, 744 + rnd.uniform(-4, 4), 150, pose=dict(rarm=rnd.uniform(-10, 60)), flip=x > 960,
                body=mix('#3a3f4c', '#565b68', rnd.random()))
        for i in range(10):
            x = 260 + i * 150 + rnd.uniform(-30, 30)
            if 760 < x < 1160:
                continue
            bro(c, x, 900 + rnd.uniform(-20, 20), 200, flip=x > 960, body=mix('#2e323d', '#4a4f5c', rnd.random()))
        you(c, 960, 1010 - 90 * eout(st / 3.0), 230, pose=pose_walk(st, 1.4), back=True)
        c.restore()
        vignette(c, 0.45)
        grain(c, t)

    def Alone(c, t, st):
        c.save()
        cam(c, 960, 640, 1.0 + 0.04 * st)
        draw_img(c, dining_bg(), 0, 0)
        you(c, 960, 800, 250, pose=POSE_SLUMP)
        dtable(c, 760, 1160, 690)
        for gx in (330, 1590):
            for j in range(4):
                other(c, gx - 160 + j * 106, 800, 230, pose=dict(POSE_SIT, rarm=60 + 30 * math.sin(t * 3 + j)), flip=j >= 2,
                      body=mix('#4a5060', '#6a6f7c', j / 4))
            dtable(c, gx - 220, gx + 220, 690)
        c.restore()
        pill(c, 'DAY 9 ON CAMPUS', 960, 330, 50, accent=RED, a=eout(st / 0.4))
        vignette(c, 0.5)
        grain(c, t)

    def Cole(c, t, st):
        c.save()
        cam(c, 960, 600, 1.06 + 0.04 * st)
        house(c, t, 'dusk')
        c.drawRect(skia.Rect(0, 0, W, H), P('#000000', 0.35))
        cole(c, 1080, 900, 430, pose=dict(rarm=-30, rarm2=-40, larm=30), flip=True)
        you(c, 820, 900, 400)
        c.restore()
        labs = ['HOMETOWN ✓', 'YOUR HIGH SCHOOL TEAM ✓']
        for i, lab in enumerate(labs):
            k = back((st - 0.6 - i * 0.7) / 0.35)
            if k > 0:
                pill(c, lab, 1500, 220 + i * 100, 42, accent=RED, a=min(1, k))
        speech(c, 'YOU REMEMBERED?', 560, 300, st, 1.9, 40)
        vignette(c, 0.5)
        grain(c, t)

    def Card(c, t, st):
        dark_card(c, '#2a2014')
        k = eout(st / 0.6)
        bid_card(c, 960, 480 + (1 - k) * 400, 1.6, rot=-4 + 3 * k, name=clamp((st - 0.5) / 1.2))
        if C.L(4) - C.L(3) < st:
            stamp_on(c, 'A BID', 1360, 760, st, C.L(4) - C.L(3) + 0.2, 90, rot=-10)
        grain(c, t)

    def Theo(c, t, st):
        c.save()
        cam(c, 960, 640, 1.05 + 0.03 * st)
        house(c, t, 'dusk')
        c.drawRect(skia.Rect(0, 0, W, H), P('#000000', 0.3))
        you(c, 760, 920, 380, pose=POSE_HOLD)
        bid_card(c, 860, 650, 0.22, rot=-10)
        arm = eout(st / 0.5)
        theo(c, 1160, 920 - 20 * abs(math.sin(st * 5)) * (1 - clamp(st / 2)), 390,
             pose=dict(larm=lerp(10, -150, arm), larm2=lerp(4, -170, arm), rarm=lerp(-8, 150, arm), rarm2=lerp(-2, 170, arm)))
        bid_card(c, 1160 + 120 * arm, 540 - 120 * arm, 0.22, rot=12)
        c.restore()
        pill(c, 'THEO, YOUR ROOMMATE', 1160, 300, 44, accent=RED, a=clamp((st - 0.4) / 0.3))
        vignette(c, 0.5)
        grain(c, t)

    def Number(c, t, st):
        big_number(c, st, '350,000', 'STUDENTS IN NIC FRATERNITIES', sub2='US AND CANADA, NORTH AMERICAN INTERFRATERNITY CONFERENCE (2021)', y=560)
        grain(c, t)

    def Friends(c, t, st):
        c.save()
        cam(c, 960, 620, 1.0 + 0.04 * st)
        house(c, t, 'dusk')
        c.drawRect(skia.Rect(0, 0, W, H), P('#000000', 0.25))
        for i in range(9):
            x = 560 + i * 100
            arms = dict(larm=-60, larm2=-80, rarm=60, rarm2=80)
            if i == 4:
                you(c, x, 900, 300, pose=arms)
            else:
                other(c, x, 900, 290 + (i % 3) * 8, pose=arms, body=mix('#4a5060', '#6a6f7c', (i % 4) / 4))
        c.restore()
        headline(c, 'FRIENDS FOR LIFE', 960, 300, 110, '#ffffff', eout(st / 0.4))
        vignette(c, 0.45)
        grain(c, t)

    def Shake(c, t, st):
        c.save()
        cam(c, 960, 560, 1.1 + 0.04 * st)
        house(c, t, 'dusk')
        c.restore()
        fill(c, '#050507', 0.55)
        bob = math.sin(st * 10) * 5 * clamp(1 - st / 1.4)
        cole(c, 840, 700, 420, pose=dict(rarm=78 + bob, rarm2=88 + bob))
        you(c, 1080, 700, 410, pose=dict(rarm=78 - bob, rarm2=88 - bob), flip=True)
        c.drawCircle(960, 420 + bob * 0.6, 26, P(GRAY_L))
        tag_tiles(c, st, ['WK 1', 'WK 2', 'WK 3', 'WK 4', 'WK 5', 'WK 6', 'WK 7', 'WK 8'], y=810, sp=170, w=150,
                  active=min(7, int(max(0, st - 0.6) * 5)))
        grain(c, t)

    def Rule(c, t, st):
        dark_card(c, '#101a2e')
        phone_lock(c, st, t, '6:12', ['RULE #1: PHONE ON.', 'ALWAYS.'], x=960, y=430, s=1.2, sub='FROM: COLE')
        hand_with_phone(c, 960, 640, 0.9)
        grain(c, t)

    def Nights(c, t, st):
        c.save()
        cam(c, 960, 560, 1.0 + 0.05 * st)
        dorm(c, t, 'night', glow=0.6 + 0.4 * math.sin(st * 3), gx=1000, gy=520)
        lying(c, you, 600, 570, 280)
        lying(c, theo, 1780, 570, 280)
        c.restore()
        n = max(0, 54 - int(st * 22))
        text(c, '%d NIGHTS' % (54 - n) if n > 0 else '54 NIGHTS', 960, 330, 130, 'anton', RED, eout(st / 0.3), shadow=0.5)
        vignette(c, 0.6)
        grain(c, t)

    shots = [(0, Porch), (C.cut(1), Alone), (C.cut(2), Cole), (C.cut(3), Card), (C.cut(5), Theo), (C.cut(6), Number),
             (C.cut(7), Friends), (C.cut(8), Shake), (C.cut(9), Rule), (C.cut(10), Nights)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C2: WEEK 1 - THE RULES =======================
def scene_c2(C):
    def Dorm(c, t, st):
        c.save()
        cam(c, 500, 560, 1.12 + 0.05 * st)
        on = 1.0 if st > 0.3 else 0.0
        dorm(c, t, 'night', glow=on * (0.7 + 0.3 * math.sin(st * 10)), gx=330, gy=540)
        sit = eout((st - 0.6) / 0.6)
        if sit < 0.5:
            lying(c, you, 600, 570, 280)
        else:
            you(c, 400, 640, 300, pose=dict(POSE_SIT, rarm=60, rarm2=120))
        lying(c, theo, 1780, 570, 280)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Text(c, t, st):
        dark_card(c, '#101a2e')
        phone_msgs(c, st, t, [('Basement.', 'in'), ('10 minutes.', 'in'), ('Run.', 'in')], x=760, y=470, s=1.25,
                   head='COLE', clock='2:14 AM', buzz=st < 0.8)
        left = max(0, 600 - st * 60)
        text(c, '%d:%02d' % (left // 60, left % 60), 1350, 560, 220, 'anton', RED, eout(st / 0.4), shadow=0.4)
        text(c, 'TO GET THERE', 1350, 630, 40, 'black', DIM, eout(st / 0.4))
        grain(c, t)

    def Run(c, t, st):
        c.save()
        cam(c, 960, 700, 1.05)
        campus(c, t, 'night')
        x = -100 + st * 520
        you(c, x, 860, 240, pose=pose_run(st))
        theo(c, x - 160, 860, 240, pose=pose_run(st + 0.2))
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Dark(c, t, st):
        c.save()
        cam(c, 960, 640, 1.04 + 0.03 * st)
        basement(c, t, 'dark')
        for i in range(6):
            person(c, 700 + i * 130, 830, 260, body='#3a3f4c', band=(i == 2), flip=False, back=True)
        c.restore()
        vignette(c, 0.7)
        grain(c, t)

    def Lights(c, t, st):
        sx, sy = shake(t, 10 * clamp(1 - st / 1.0), 3)
        c.save()
        cam(c, 960, 640, 1.04, sx, sy)
        basement(c, t, 'bulb')
        for i in range(6):
            person(c, 700 + i * 130, 830, 260, body='#4a4f5c', band=(i == 2), back=True)
        rnd = random.Random(4)
        for i in range(10):
            x = (200 + i * 90) if i < 5 else (1440 + (i - 5) * 90)
            x += rnd.uniform(-15, 15)
            bro(c, x, 880, 320, pose=dict(rarm=100 + 30 * math.sin(t * 9 + i), rarm2=90), flip=x > 960)
            sound_waves(c, x + (60 if x < 960 else -60), 600, st + i * 0.13, '#ffffff', 0.5, n=2, flip=x > 960)
        c.restore()
        fill(c, '#ffffff', 0.8 * clamp(1 - st / 0.25))
        grain(c, t)

    def Quiz(c, t, st):
        dark_card(c, '#1a1a14')
        c.save()
        c.translate(960, 470)
        c.rotate(-2)
        rrect(c, -480, -320, 480, 330, 10, P('#efe9dc'))
        text(c, 'HOUSE HISTORY', -420, -230, 54, 'anton', '#2b2a26', align='left')
        rnd = random.Random(3)
        for i in range(6):
            y = -140 + i * 70
            c.drawRect(skia.Rect(-420, y - 18, -420 + rnd.uniform(380, 760), y + 4), P('#9a958a', 0.6))
            if i == 3:
                text(c, 'FOUNDED 19??', -420, y, 40, 'black', '#14161c', clamp((st - 0.4) / 0.3), align='left')
                if st > 1.2:
                    c.drawLine(-430, y - 14, -100, y - 14, P(RED, stroke=8))
        c.restore()
        stamp_on(c, 'START OVER', 1220, 760, st, 1.6, 100)
        grain(c, t)

    def Shadows(c, t, st):
        c.save()
        cam(c, 960, 600, 1.06 + 0.06 * st)
        basement(c, t, 'bulb')
        # long shadows of the brothers on the wall, looming over the line of pledges
        for i in range(5):
            x = 500 + i * 260
            c.save()
            c.translate(x, 780)
            c.scale(1.0, 1.0 + 0.08 * eout(st / 3))
            c.saveLayer(None, P('#000000', 1.0, blur=10))
            person(c, 0, 0, 560, body='#000000', alpha=0.38, band=False, pose=dict(rarm=20 + 10 * math.sin(t + i)))
            c.restore()
            c.restore()
        for i in range(6):
            person(c, 700 + i * 130, 830, 260, body='#4a4f5c', band=(i == 2), back=True)
        c.restore()
        vignette(c, 0.7)
        grain(c, t)

    def Walk(c, t, st):
        c.save()
        cam(c, 960, 700, 1.06)
        campus(c, t, 'dawn')
        x = 640 + st * 40
        you(c, x, 860, 300, pose=pose_walk(st, 0.8, 0.5))
        theo(c, x + 260, 860, 300, pose=pose_walk(st + 0.3, 0.8, 0.5), flip=True)
        c.restore()
        pill(c, '4:00 AM', 960, 140, 44, accent=RED, a=eout(st / 0.3))
        speech(c, 'IS THIS HAZING?', x + 260, 470, st, 0.5, 44)
        t2 = C.L(8) - C.L(7)
        if st > t2:
            speech(c, "IT'S JUST PLEDGING.", x - 40, 380, st, t2, 44)
        vignette(c, 0.55)
        grain(c, t)

    def Nine(c, t, st):
        dark_card(c)
        for i in range(10):
            x = 960 + (i - 4.5) * 150
            k = back((st - 0.1 - i * 0.06) / 0.3)
            if k <= 0:
                continue
            hit = i == 9
            c.save()
            c.translate(x, 560)
            c.scale(k, k)
            person_icon(c, 0, 0, 5.0, RED if hit else '#4a4f5c')
            c.restore()
            if st > 1.0:
                text(c, 'HAZING' if hit else 'PLEDGING', x, 700, 26, 'black', RED if hit else DIM, clamp((st - 1.0) / 0.3))
        headline(c, '9 IN 10 HAZED STUDENTS', 960, 330, 90, '#ffffff', eout(st / 0.4))
        headline(c, "DIDN'T CALL IT HAZING", 960, 420, 60, RED, eout((st - 0.3) / 0.4), 'black')
        if st > C.L(10) - C.L(9):
            k = back((st - (C.L(10) - C.L(9))) / 0.3)
            pill(c, 'YOU', 960 + (2 - 4.5) * 150, 820, 40, bg=RED, a=min(1, k))
        label_src(c, 'NATIONAL STUDY OF STUDENT HAZING (ALLAN & MADDEN, 2008): 11,482 STUDENTS, 53 SCHOOLS', y=780 if st < 1 else 880)
        grain(c, t)

    shots = [(0, Dorm), (C.cut(1), Text), (C.cut(2), Run), (C.cut(3), Dark), (C.cut(4), Lights), (C.cut(5), Quiz),
             (C.cut(6), Shadows), (C.cut(7), Walk), (C.cut(9), Nine)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C3: WEEK 3 - NO SLEEP =======================
def scene_c3(C):
    def Lecture(c, t, st):
        c.save()
        cam(c, 1040, 700, 1.0 + 0.35 * eio(st / 3.5))
        draw_img(c, lecture_bg(), 0, 0)
        # you: head down on the desk in row 4
        c.drawCircle(1040, 700, 110, P('#fff1c6', 0.10, blur=30))
        c.drawCircle(1040, 690, 30, P('#000000', 0.5, blur=10))
        rrect(c, 1000, 700, 1080, 740, 14, P(GRAY))
        c.drawCircle(1040, 694, 22, P('#b9c1cd'))
        c.drawLine(1064, 722, 1090, 728, P(RED, stroke=10, cap='butt'))
        text(c, 'z', 1100, 650 - (st * 30) % 60, 40, 'anton', '#ffffff', 0.6 * (0.5 + 0.5 * math.sin(st * 3)))
        c.restore()
        vignette(c, 0.55)
        grain(c, t)

    def Sleep(c, t, st):
        dark_card(c, '#101a2e')
        cx, cy, r = 760, 470, 240
        c.drawCircle(cx, cy, r, P('#15171d'))
        c.drawCircle(cx, cy, r, P('#3a3e48', stroke=6))
        k = eout((st - 0.3) / 1.0)
        p = skia.Path()
        p.moveTo(cx, cy)
        p.arcTo(skia.Rect(cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14), -90, 120 * k, False)
        p.close()
        c.drawPath(p, P(RED))
        for h in range(12):
            ang = math.radians(h * 30 - 90)
            c.drawLine(cx + math.cos(ang) * (r - 30), cy + math.sin(ang) * (r - 30), cx + math.cos(ang) * (r - 10),
                       cy + math.sin(ang) * (r - 10), P('#ffffff', 0.5, stroke=5))
        text(c, '4 HRS', 1340, 470, 200, 'anton', '#ffffff', eout(st / 0.4), shadow=0.4)
        text(c, 'OF SLEEP A NIGHT', 1340, 550, 44, 'black', DIM, eout((st - 0.2) / 0.4))
        grain(c, t)

    def Texts(c, t, st):
        dark_card(c, '#101a2e')
        items = [('12:58 AM', 'Lineup. Now.'), ('2:40 AM', 'Answer faster.'), ('5:15 AM', 'House. 6 AM.')]
        phone_msgs(c, st, t, [(b, 'in') for _, b in items] + [('on my way', 'out')], x=960, y=470, s=1.25,
                   head='PLEDGE CHAT', buzz=True, gap=0.55)
        for i, (tm, _) in enumerate(items):
            k = clamp((st - 0.2 - i * 0.55) / 0.3)
            text(c, tm, 520, 330 + i * 110, 54, 'anton', DIM, k, align='right')
        k = clamp((st - 2.0) / 0.3)
        text(c, 'UNDER 1 MIN', 1420, 640, 54, 'anton', RED, k, align='left')
        grain(c, t)

    def Grades(c, t, st):
        dark_card(c)
        for i, (who, a, b) in enumerate((('YOU', 'B', 'C'), ('THEO', 'B', 'D'))):
            x = 640 + i * 640
            k = eout((st - 0.2 - i * 0.6) / 0.5)
            text(c, who, x, 300, 60, 'anton', DIM, clamp(st / 0.3))
            text(c, a, x - 150, 560, 220, 'anton', '#ffffff', 1 - 0.6 * k)
            text(c, '→', x, 520, 90, 'sym', DIM, k)
            text(c, b, x + 150, 560 + (1 - k) * 60, 220, 'anton', RED, k)
        text(c, 'CHEMISTRY', 960, 760, 50, 'black', DIM, clamp(st / 0.4))
        grain(c, t)

    def Mom(c, t, st):
        c.save()
        cam(c, 600, 600, 1.08 + 0.04 * st)
        dorm(c, t, 'day')
        you(c, 400, 640, 300, pose=dict(POSE_SIT, rarm=170, rarm2=200))
        c.restore()
        phone_lock(c, st, t, 'MOM', ['INCOMING CALL'], x=1350, y=470, s=1.0, buzz=st < 1.0, sub='SUNDAY 11:02 AM')
        vignette(c, 0.4)
        grain(c, t)

    def Lie(c, t, st):
        c.save()
        cam(c, 500, 560, 1.25 + 0.03 * st)
        dorm(c, t, 'day')
        you(c, 400, 640, 300, pose=dict(POSE_SIT, rarm=170, rarm2=200))
        c.restore()
        speech(c, 'JUST MIDTERMS.', 760, 360, st, 0.2, 54)
        vignette(c, 0.45)
        grain(c, t)

    def Graph(c, t, st):
        dark_card(c, '#14202e')
        x0, y0, w, h = 360, 780, 1200, 480
        c.drawLine(x0, y0, x0 + w, y0, P('#4a4f5c', stroke=4))
        c.drawLine(x0, y0, x0, y0 - h, P('#4a4f5c', stroke=4))
        k = eout((st - 0.2) / 1.6)
        for j, (lab, colr, off) in enumerate((('HOW BAD IT GETS', '#8d93a0', 0), ('HOW MUCH YOU WANT IN', RED, 40))):
            p = skia.Path()
            n = int(60 * k)
            for i in range(n + 1):
                u = i / 60
                x = x0 + u * w
                y = y0 - 30 - off - (h - 120) * (u ** 1.3) + 10 * math.sin(u * 9 + j)
                if i == 0:
                    p.moveTo(x, y)
                else:
                    p.lineTo(x, y)
            c.drawPath(p, P(colr, stroke=10))
            if k > 0.95:
                text(c, lab, x0 + 40, y0 - h + 40 + 50 * (1 - j), 38, 'black', colr, align='left')
        text(c, 'WEEKS 1 → 8', x0 + w / 2, y0 + 60, 32, 'black', DIM)
        grain(c, t)

    def Dissonance(c, t, st):
        dark_card(c, '#1d1012')
        headline(c, 'COGNITIVE DISSONANCE', 960, 300, 110, '#ffffff', eout(st / 0.4))
        k1 = back((st - 0.6) / 0.35)
        k2 = back((st - 1.4) / 0.35)
        if k1 > 0:
            pill(c, 'YOU SUFFER FOR IT', 560, 560, 50, accent=RED, a=min(1, k1))
        if k2 > 0:
            text(c, '→', 960, 548, 90, 'sym', DIM, min(1, k2))
            pill(c, 'IT MUST BE WORTH IT', 1380, 560, 50, bg=RED, a=min(1, k2))
        label_src(c, 'ELON UNIVERSITY HAZING PREVENTION: THEORIES AND RESEARCH', y=760, a=clamp((st - 1.0) / 0.4))
        grain(c, t)

    def Third(c, t, st):
        odds_bar(c, st, 0.31, '31%', 'OF HAZED STUDENTS FELT MORE "PART OF THE GROUP"',
                 'NATIONAL STUDY OF STUDENT HAZING (ALLAN & MADDEN, 2008)')
        grain(c, t)

    def Cups(c, t, st):
        c.save()
        cam(c, 960, 700, 1.05 + 0.05 * st)
        basement(c, t, 'bulb')
        rrect(c, 560, 700, 1360, 724, 4, P('#3a2f26'))
        c.drawRect(skia.Rect(600, 724, 620, 860), P('#2a2018'))
        c.drawRect(skia.Rect(1300, 724, 1320, 860), P('#2a2018'))
        for i in range(12):
            k = back((st - 0.1 - i * 0.12) / 0.25)
            if k > 0:
                c.save()
                c.translate(620 + i * 62, 700)
                c.scale(k, k)
                cup(c, 0, 0, 0.7)
                c.restore()
        c.restore()
        vignette(c, 0.65)
        grain(c, t)

    shots = [(0, Lecture), (C.cut(1), Sleep), (C.cut(2), Texts), (C.cut(3), Grades), (C.cut(4), Mom), (C.cut(5), Lie),
             (C.cut(6), Graph), (C.cut(7), Dissonance), (C.cut(8), Third), (C.cut(10), Cups)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C4: WEEK 5 - EVERYBODY FINISHES =======================
def scene_c4(C):
    def Line(c, t, st):
        c.save()
        cam(c, 960, 640, 1.02 + 0.06 * st)
        basement(c, t, 'bulb')
        for i in range(7):
            x = 560 + i * 135
            if i == 2:
                you(c, x, 830, 270, pose=POSE_CUP)
            elif i == 4:
                theo(c, x, 830, 270, pose=POSE_CUP)
            else:
                person(c, x, 830, 270, body='#4a4f5c', band=False, pose=POSE_CUP)
            cup(c, x + 42, 640, 0.55)
        crowd(c, 120, 440, 880, 320, 4, t, seed=6, bob=0.2, flip_frac=0.0)
        crowd(c, 1500, 1820, 880, 320, 4, t, seed=7, bob=0.2, flip_frac=1.0)
        c.restore()
        vignette(c, 0.65)
        grain(c, t)

    def Tradition(c, t, st):
        c.save()
        cam(c, 960, 600, 1.1 + 0.04 * st)
        basement(c, t, 'bulb')
        cole(c, 960, 960, 520, pose=dict(rarm=70, rarm2=100))
        cup(c, 1163, 640, 0.8)
        c.restore()
        fill(c, '#000000', 0.25)
        k = back((st - 0.3) / 0.35)
        if k > 0:
            pill(c, '"TRADITION"', 560, 380, 60, accent=RED, a=min(1, k))
        k2 = clamp((st - 1.4) / 0.4)
        if k2 > 0:
            text(c, 'ORDER', 1380, 400, 80, 'anton', DIM, k2)
            c.drawLine(1270, 372, 1490, 372, P(RED, k2, stroke=8))
        vignette(c, 0.6)
        grain(c, t)

    def Rank(c, t, st):
        dark_card(c, '#14202e')
        text(c, 'MOST COMMON HAZING', 120, 380, 70, 'anton', '#ffffff', eout(st / 0.4), align='left')
        text(c, 'BEHAVIOR IN THE STUDY', 120, 450, 44, 'black', DIM, eout(st / 0.4), align='left')
        for i in range(4):
            y = 520 + i * 84
            k = clamp((st - 0.3 - i * 0.12) / 0.3)
            if i == 0:
                rrect(c, 120, y, 1100, y + 68, 12, P(RED, k))
                text(c, '#1', 150, y + 50, 46, 'anton', '#ffffff', k, align='left')
                text(c, 'DRINKING GAMES', 240, y + 50, 46, 'black', '#ffffff', k, align='left')
            else:
                rrect(c, 120, y, 1100, y + 68, 12, P('#151a24', k))
                text(c, '#%d' % (i + 1), 150, y + 48, 40, 'anton', DIM, k, align='left')
                c.drawRect(skia.Rect(240, y + 26, 240 + random.Random(i).uniform(300, 600), y + 42), P('#2a3242', k))
        for j in range(5):
            cup(c, 1300 + j * 90, 860, 0.9, rot=-6 + j * 3)
        label_src(c, 'NATIONAL STUDY OF STUDENT HAZING, 2008', y=900, x=120, align='left')
        grain(c, t)

    def TheoCup(c, t, st):
        c.save()
        cam(c, 1100, 620, 1.18 + 0.04 * st)
        basement(c, t, 'bulb')
        you(c, 880, 830, 300, pose=POSE_CUP)
        cup(c, 926, 618, 0.6)
        theo(c, 1180, 830, 300, pose=dict(POSE_CUP, larm=20))
        cup(c, 1226, 618, 0.6)
        c.restore()
        pill(c, 'THEO', 1180, 300, 44, accent=RED, a=eout(st / 0.3))
        vignette(c, 0.6)
        grain(c, t)

    def Plant(c, t, st):
        c.save()
        cam(c, 700, 660, 1.3)
        basement(c, t, 'bulb')
        rrect(c, 520, 700, 640, 830, 10, P('#5a3d2a'))
        for k in range(7):
            ang = -70 + k * 22
            c.drawLine(580, 700, 580 + math.sin(math.radians(ang)) * 160, 700 - math.cos(math.radians(ang)) * 150,
                       P('#3d5a35', stroke=16))
        tilt = eout((st - 0.4) / 0.8) * 60
        theo(c, 820, 900, 360, pose=dict(rarm=50 + tilt * 0.4, rarm2=110), flip=True)
        cup(c, 700, 640, 0.75, rot=-tilt)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Watch(c, t, st):
        c.save()
        cam(c, 960, 600, 1.05 + 0.05 * st)
        basement(c, t, 'bulb', lights=0.5)
        p = skia.Path()
        p.addPoly([(240, 220), (300, 220), (1260, 860), (900, 860)], True)
        c.drawPath(p, P(shader=lin(240, 220, 1100, 860, [('#fff1c6', 0.0), ('#fff1c6', 0.22)])))
        bro(c, 280, 620, 420, body='#0a0b0e')
        theo(c, 1080, 860, 300, flip=True)
        c.restore()
        vignette(c, 0.7)
        grain(c, t)

    def Refill(c, t, st):
        dark_card(c, '#1d1012')
        cup(c, 960, 800, 3.2)
        k = eout((st - 0.3) / 1.2)
        c.save()
        c.translate(960, 800)
        c.scale(3.2, 3.2)
        c.clipRect(skia.Rect(-40, -100 * k - 2, 40, 0))
        p = skia.Path()
        p.addPoly([(-24, -2), (24, -2), (33, -94), (-33, -94)], True)
        c.drawPath(p, P('#c9a04a', 0.85))
        c.restore()
        text(c, 'TO THE TOP', 960, 330, 90, 'anton', '#ffffff', clamp((st - 1.0) / 0.4))
        grain(c, t)

    def Again(c, t, st):
        c.save()
        cam(c, 960, 640, 1.0 + 0.06 * st)
        basement(c, t, 'bulb')
        theo(c, 960, 840, 300, pose=POSE_CUP)
        cup(c, 1006, 628, 0.6)
        rnd = random.Random(9)
        for i in range(10):
            ang = math.pi * (0.1 + 0.8 * i / 9)
            x = 960 + math.cos(ang) * 760
            y = 900 - math.sin(ang) * 80
            bro(c, x, y, 320, flip=x > 960, body=mix('#0b0c10', '#1d2029', rnd.random()))
        c.restore()
        k = back(st / 0.3)
        if k > 0:
            c.save()
            c.translate(960, 330)
            c.scale(k, k)
            text(c, '"AGAIN."', 0, 0, 160, 'anton', RED, 1, shadow=0.5)
            c.restore()
        vignette(c, 0.65)
        grain(c, t)

    def Eight(c, t, st):
        dark_card(c)
        for i in range(8):
            x = 960 + (i - 3.5) * 170
            k = back((st - 0.1 - i * 0.08) / 0.3)
            if k <= 0:
                continue
            c.save()
            c.translate(x, 600)
            c.scale(k, k)
            cup(c, 0, 0, 1.4, rot=(70 if i == 6 else 0), color=(RED if i == 6 else '#4a4f5c'))
            c.restore()
        headline(c, '1 IN 8', 960, 330, 150, RED, eout(st / 0.4))
        headline(c, 'DRANK UNTIL SICK OR PASSED OUT', 960, 740, 52, '#ffffff', clamp((st - 0.6) / 0.4), 'black')
        label_src(c, 'STUDENTS IN CAMPUS CLUBS, TEAMS AND GROUPS. NATIONAL STUDY OF STUDENT HAZING, 2008', y=810, a=clamp((st - 0.9) / 0.4))
        grain(c, t)

    def Home(c, t, st):
        c.save()
        cam(c, 960, 700, 1.06)
        campus(c, t, 'night')
        x = 300 + st * 110
        wob = math.sin(st * 3) * 8
        theo(c, x + 140, 860, 290, pose=pose_walk(st, 0.7, 0.4), rot=wob)
        you(c, x, 860, 300, pose=dict(pose_walk(st + 0.4, 0.7, 0.4), rarm=60, rarm2=40))
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Spot(c, t, st):
        c.save()
        cam(c, 960, 640, 1.0 + 0.12 * eio(st / 3))
        basement(c, t, 'bulb', lights=0.4)
        c.drawRect(skia.Rect(0, 0, W, H), P('#000000', 0.4))
        c.drawOval(skia.Rect(780, 790, 1140, 870), P('#fff1c6', 0.25, blur=10))
        p = skia.Path()
        p.addPoly([(930, 120), (990, 120), (1150, 840), (770, 840)], True)
        c.drawPath(p, P(shader=lin(0, 120, 0, 840, [('#fff1c6', 0.05), ('#fff1c6', 0.22)])))
        theo(c, 960, 830, 300)
        for i in range(8):
            ang = math.pi * 2 * i / 8 + 0.2
            x = 960 + math.cos(ang) * 620
            y = 820 + math.sin(ang) * 70
            bro(c, x, y, 300 + 30 * math.sin(ang), flip=x > 960, body='#07080b')
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 560, 1000, [(RED, 0), (RED, 0.18)])))
        grain(c, t)

    shots = [(0, Line), (C.cut(1), Tradition), (C.cut(2), Rank), (C.cut(3), TheoCup), (C.cut(4), Plant), (C.cut(5), Watch),
             (C.cut(6), Refill), (C.cut(7), Again), (C.cut(8), Eight), (C.cut(9), Home), (C.cut(10), Spot)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C5: WEEK 7 - HIGHER THAN YOU THINK =======================
def scene_c5(C):
    def Missed(c, t, st):
        c.save()
        cam(c, 1500, 600, 1.0 + 0.03 * st)
        dorm(c, t, 'night')
        c.restore()
        fill(c, '#050507', 0.55)
        phone_lock(c, st, t, '11:40', ['MOM: MISSED CALL', 'MOM: MISSED CALL', 'MOM: MISSED CALL', 'MOM: CALL ME?'],
                   x=960, y=450, s=1.2, buzz=st < 1.2, sub="THEO'S PHONE")
        grain(c, t)

    def Thin(c, t, st):
        c.save()
        cam(c, 1500, 640, 1.2 + 0.05 * st)
        dorm(c, t, 'night')
        theo(c, 1480, 700, 300, pose=POSE_SLUMP, flip=True)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Days(c, t, st):
        dark_card(c)
        n = max(9, 15 - int(st * 6))
        text(c, '%d DAYS' % n, 960, 500, 230, 'anton', RED if n == 9 else '#ffffff', 1, shadow=0.5)
        text(c, 'TO INITIATION', 960, 590, 56, 'black', DIM, eout(st / 0.4))
        tag_tiles(c, st, ['SAT', 'SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT'], y=760, sp=170, w=150, active=7 if st > 1 else -1)
        grain(c, t)

    def Quote(c, t, st):
        quote_card(c, st, ['THE LAST NIGHT IS THE ONE', "YOU'LL NEVER FORGET."], '— THE BROTHERS, EVERY DAY THIS WEEK', '#1d1012')
        grain(c, t)

    def Rehook(c, t, st):
        dark_card(c, '#14202e')
        headline(c, "THE WORST PART ISN'T THE DRINKING.", 960, 380, 76, '#ffffff', eout(st / 0.5), 'black')
        k = clamp((st - 2.2) / 0.5)
        headline(c, "IT'S WHAT THE ROOM DECIDES", 960, 500, 100, RED, k)
        headline(c, 'WHEN SOMEONE NEEDS HELP.', 960, 590, 60, '#ffffff', clamp((st - 2.6) / 0.5), 'black')
        for i in range(12):
            x = 300 + i * 120
            bro(c, x, 880, 190, body='#16181f', alpha=clamp((st - 2.4 - i * 0.05) / 0.4))
        grain(c, t)

    def Guess(c, t, st):
        guess_card(c, st, 'HOW MANY STUDENTS HAVE DIED FROM HAZING', 'IN THE US SINCE 2000?')
        t6 = C.L(6) - C.L(5)
        if st > t6:
            k = back((st - t6) / 0.35)
            c.save()
            c.translate(1460, 560)
            c.rotate(-6)
            c.scale(k, k)
            pill(c, 'HIGHER THAN YOU THINK', 0, 0, 46, bg=RED)
            c.restore()
        grain(c, t)

    def Count(c, t, st):
        dark_card(c)
        n = int(122 * eout(st / 2.2))
        text(c, str(n), 960, 330, 200, 'anton', RED, 1, shadow=0.5)
        text(c, 'HAZING DEATHS IN THE US SINCE 2000', 960, 400, 40, 'black', '#ffffff', eout(st / 0.4))
        for i in range(n):
            x = 420 + (i % 25) * 45
            y = 490 + (i // 25) * 70
            person_icon(c, x, y, 2.0, '#c9cdd6')
        label_src(c, 'UNIVERSITY OF MAINE / HAZINGINFO.ORG DATABASE (THROUGH 2025)', y=860)
        grain(c, t)

    def Faces(c, t, st):
        dark_card(c)
        hi = {7: 'ROOMMATE', 58: 'SON', 96: 'DAUGHTER'}
        for i in range(122):
            x = 420 + (i % 25) * 45
            y = 400 + (i // 25) * 80
            on = i in hi and st > 0.3 + list(hi).index(i) * 0.6
            person_icon(c, x, y, 2.0, WARM if on else '#4a4f5c')
            if on:
                pill(c, hi[i], x, y - 34, 26, accent=WARM)
        grain(c, t)

    def Alcohol(c, t, st):
        odds_bar(c, st, 0.57, 'MORE THAN HALF', 'OF THOSE DEATHS INVOLVED ALCOHOL',
                 "HANK NUWER'S HAZING DEATHS RECORDS, AS REPORTED BY BESTCOLLEGES")
        grain(c, t)

    def Friday(c, t, st):
        c.save()
        cam(c, 1300, 600, 1.1 + 0.04 * st)
        dorm(c, t, 'night')
        theo(c, 1480, 700, 300, pose=POSE_SLUMP, flip=True)
        you(c, 440, 700, 300, pose=POSE_SLUMP)
        c.restore()
        k = back((st - 0.3) / 0.35)
        if k > 0:
            c.save()
            c.translate(960, 300)
            c.scale(k, k)
            rrect(c, -260, -130, 260, 130, 16, P(PAPER))
            rrect(c, -260, -130, 260, -60, 16, P(RED))
            c.drawRect(skia.Rect(-260, -80, 260, -60), P(RED))
            text(c, 'FRIDAY', 0, -78, 52, 'anton', '#ffffff')
            text(c, 'BIG BROTHER NIGHT', 0, 30, 46, 'anton', '#2b2a26')
            c.drawOval(skia.Rect(-230, -20, 230, 60), P(RED, stroke=6))
            c.restore()
        vignette(c, 0.6)
        grain(c, t)

    shots = [(0, Missed), (C.cut(1), Thin), (C.cut(2), Days), (C.cut(3), Quote), (C.cut(4), Rehook), (C.cut(5), Guess),
             (C.cut(7), Count), (C.cut(8), Faces), (C.cut(9), Alcohol), (C.cut(10), Friday)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C6: NIGHT 54 - BIG BROTHER NIGHT =======================
def party(c, t, st, zoom=1.0, fx=960, fy=600, shake_amp=0.0, n=12, crowd_on=True):
    sx, sy = shake(t, shake_amp, 2)
    c.save()
    cam(c, fx, fy, zoom, sx, sy)
    basement(c, t, 'party', bass=1.0)
    ceiling_waves(c, t, 0.9)
    if crowd_on:
        crowd(c, 640, 1250, 820, 280, n, t, seed=12, body='#141722', bob=1.0)
    return sx, sy


def scene_c6(C):
    def Bass(c, t, st):
        party(c, t, st, zoom=1.05 + 0.04 * st, shake_amp=4 * max(0, math.sin(t * 2 * math.pi * 2.1)))
        crowd(c, 200, 600, 900, 340, 4, t + 0.3, seed=13, body='#0b0c12', bob=1.0)
        crowd(c, 1300, 1760, 900, 340, 4, t + 0.6, seed=14, body='#0b0c12', bob=1.0)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Big(c, t, st):
        party(c, t, st, zoom=1.2, fy=560, n=8)
        cole(c, 880, 900, 420, pose=dict(rarm=118, rarm2=95))
        you(c, 1040, 900, 410)
        c.restore()
        pill(c, 'YOUR BIG: COLE', 760, 300, 46, accent=RED, a=eout((st - 0.3) / 0.3))
        vignette(c, 0.6)
        grain(c, t)

    def Finish(c, t, st):
        dark_card(c, '#101a2e')
        k = eout(st / 0.4)
        text(c, 'LOOKING OUT FOR YOU', 960, 330, 80, 'anton', '#ffffff', k)
        if st > 0.9:
            c.drawLine(560, 300, 1360, 300, P(RED, clamp((st - 0.9) / 0.2), stroke=10))
        text(c, '=', 960, 460, 90, 'anton', DIM, clamp((st - 1.1) / 0.3))
        headline(c, 'MAKING SURE YOU FINISH', 960, 590, 100, RED, clamp((st - 1.3) / 0.4))
        for j in range(5):
            cup(c, 760 + j * 100, 820, 1.0, color='#5a2a28')
        grain(c, t)

    def Behind(c, t, st):
        party(c, t, st, zoom=1.25, fx=1100, fy=600, n=6)
        bro(c, 1300, 900, 430, pose=dict(rarm=110, rarm2=100), flip=True, body='#1a1d27')
        sway = math.sin(st * 2.4) * 7
        theo(c, 1060, 900, 400, pose=dict(larm=20, rarm=-20), rot=sway)
        cup(c, 1250, 560, 0.7)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Stairs(c, t, st):
        c.save()
        cam(c, 520, 640, 1.5 + 0.05 * st)
        basement(c, t, 'party', bass=0.6)
        rrect(c, 330, 690, 660, 790, 4, P('#3a3128'))
        c.drawRect(skia.Rect(330, 690, 660, 700), P('#5a4a3a'))
        theo(c, 560, 787, 230, pose=dict(POSE_SLUMP, larm=60, larm2=120, rarm=64, rarm2=124))
        c.restore()
        pill(c, '11:58 PM', 1300, 300, 50, accent=RED, a=eout(st / 0.3))
        vignette(c, 0.6)
        grain(c, t)

    def Carry(c, t, st):
        party(c, t, st, zoom=1.15, fx=1300, fy=600, n=5)
        k = eout(st / 2.6)
        if k < 0.98:
            x = lerp(700, 1600, k)
            bro(c, x - 300, 820, 300, pose=dict(rarm=60, rarm2=90), body='#1a1d27')
            bro(c, x + 40, 820, 300, pose=dict(larm=-60, larm2=-90), flip=True, body='#1a1d27')
            lying(c, theo, x + 40, 690, 280)
        else:
            lying(c, theo, 1700, 616, 300)
        c.restore()
        speech(c, "HE'S GOOD.", 1250, 330, st, 0.8, 50)
        vignette(c, 0.6)
        grain(c, t)

    def Louder(c, t, st):
        party(c, t, st, zoom=1.05, shake_amp=3, n=14)
        lying(c, theo, 1700, 616, 300)
        c.restore()
        lvl = 4 + int(eout(st / 1.2) * 6)
        for i in range(10):
            on = i < lvl
            rrect(c, 1560 + i * 26, 460 - i * 22, 1580 + i * 26, 480, 4, P(RED if i >= 7 and on else ('#ffffff' if on else '#2a2d36')))
        text(c, 'VOLUME', 1680, 520, 30, 'black', DIM)
        vignette(c, 0.6)
        grain(c, t)

    def Never(c, t, st):
        dark_card(c, '#14202e')
        headline(c, 'NEVER LET SOMEONE', 960, 360, 80, '#ffffff', eout(st / 0.4), 'black')
        k = back((st - 0.4) / 0.4)
        c.save()
        c.translate(960, 540)
        c.scale(max(0, k), max(0, k))
        text(c, '"SLEEP IT OFF."', 0, 0, 170, 'anton', RED, 1, shadow=0.5)
        c.restore()
        label_src(c, 'NORTHWESTERN UNIVERSITY: WHAT TO DO IN AN ALCOHOL EMERGENCY', y=700, a=clamp((st - 0.9) / 0.4))
        grain(c, t)

    def Echo(c, t, st):
        dark_card(c, '#0d0d12')
        rnd = random.Random(5)
        for i in range(14):
            k = clamp((st - i * 0.22) / 0.4)
            if k <= 0:
                continue
            x, y = rnd.uniform(300, 1620), rnd.uniform(220, 820)
            size = rnd.uniform(40, 110)
            text(c, 'SLEEP IT OFF', x, y, size, 'anton', '#ffffff', 0.18 * k * (1 - 0.5 * (i / 14)))
        text(c, 'SLEEP IT OFF', 960, 560, 150, 'anton', '#ffffff', 0.9 * eout(st / 0.4), shadow=0.5)
        grain(c, t)

    def Lips(c, t, st):
        c.save()
        cam(c, 1300, 600, 1.8 + 0.06 * st, -340, 0)
        basement(c, t, 'party', bass=0.3)
        lying(c, theo, 1700, 616, 300)
        c.drawCircle(1410, 590, 46, P('#5f8fcf', 0.22, blur=14))
        crate(c, 1150, 790)
        you(c, 1150, 790, 330, pose=POSE_SIT)
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P('#1a2a5a', 0.25))
        vignette(c, 0.7)
        grain(c, t)

    def Hand(c, t, st):
        c.save()
        cam(c, 1450, 620, 1.7 + 0.06 * st)
        basement(c, t, 'party', bass=0.3)
        lying(c, theo, 1700, 616, 300)
        crate(c, 1150, 790)
        you(c, 1150, 790, 330, pose=dict(POSE_SIT, rarm=70, rarm2=55))
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P('#1a2a5a', 0.2))
        breath_ring(c, st, 420, 420, 150, max(0, st - 0.4) * 2, [], a=clamp((st - 0.3) / 0.3), label='COUNTING')
        vignette(c, 0.6)
        grain(c, t)

    shots = [(0, Bass), (C.cut(1), Big), (C.cut(2), Finish), (C.cut(3), Behind), (C.cut(4), Stairs), (C.cut(5), Carry),
             (C.cut(6), Louder), (C.cut(7), Never), (C.cut(8), Echo), (C.cut(9), Lips), (C.cut(10), Hand)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C7: 12:41 AM - THE CALL =======================
def scene_c7(C):
    BR = [3, 13, 23, 33, 45, 56]

    def Count(c, t, st):
        dark_card(c, '#101a2e')
        secs = min(60, 36 + st * 9)
        breath_ring(c, st, 960, 450, 270, secs, BR)
        grain(c, t)

    def Scale(c, t, st):
        dark_card(c, '#14202e')
        x0, x1, y = 260, 1660, 560
        k = eout(st / 0.6)
        rrect(c, x0, y, x0 + (x1 - x0) * 0.5, y + 60, 30, P(RED, k))
        rrect(c, x0 + (x1 - x0) * 0.5, y, x1, y + 60, 30, P('#2a3a2e', k))
        for v in range(0, 21, 5):
            x = lerp(x0, x1, v / 20)
            text(c, str(v), x, y + 120, 40, 'anton', DIM, k)
        text(c, 'BREATHS PER MINUTE', 960, y + 190, 36, 'black', DIM, k)
        text(c, 'CALL 911', lerp(x0, x1, 0.25), y - 40, 60, 'anton', '#ffffff', clamp((st - 0.6) / 0.3))
        mk = back((st - 1.0) / 0.4)
        if mk > 0:
            mx = lerp(x0, x1, 6 / 20)
            c.save()
            c.translate(mx, y + 30)
            c.scale(mk, mk)
            c.drawCircle(0, 0, 44, P('#ffffff'))
            text(c, '6', 0, 18, 52, 'anton', RED)
            c.restore()
            text(c, 'THEO', mx, y + 120 + 60 * 0, 1, 'anton', '#ffffff', 0)
        grain(c, t)

    def Signs(c, t, st):
        checklist(c, st, ["WON'T WAKE UP", 'BREATHING UNDER 10 A MINUTE', 'COLD, CLAMMY OR BLUISH SKIN'],
                  'SIGNS OF AN ALCOHOL EMERGENCY', 'NORTHWESTERN UNIVERSITY ALCOHOL EMERGENCY GUIDANCE: ANY ONE SIGN MEANS CALL 911')
        grain(c, t)

    def Shake(c, t, st):
        sx, sy = shake(t, 12 if st < 1.6 else 0, 5)
        c.save()
        cam(c, 1450, 620, 1.6, sx, sy)
        basement(c, t, 'party', bass=0.2)
        lying(c, theo, 1700, 616, 300)
        crate(c, 1150, 790)
        you(c, 1150, 790, 330, pose=dict(POSE_SIT, rarm=60 + 15 * math.sin(t * 20), rarm2=50))
        c.restore()
        text(c, 'THEO!', 640, 420, 170, 'anton', '#ffffff', clamp(st / 0.2) * (1 - ss(1.4, 1.8, st)), shadow=0.5)
        vignette(c, 0.6)
        grain(c, t)

    def Phone(c, t, st):
        dark_card(c, '#101a2e')
        k = clamp(st / 0.6)
        for i, ln in enumerate(['RULE #1:', 'PHONE ON.', 'ALWAYS.']):
            text(c, ln, 560, 380 + i * 110, 96, 'anton', '#ffffff', 0.3 * clamp((st - i * 0.3) / 0.5))
        phone_lock(c, st, t, '12:43', [], x=1250, y=450, s=1.2, sub='YOUR PHONE')
        hand_with_phone(c, 1250, 670, 0.9)
        grain(c, t)

    def Crouch(c, t, st):
        c.save()
        cam(c, 1150, 640, 1.45 + 0.04 * st)
        basement(c, t, 'dark')
        lying(c, theo, 1700, 616, 300)
        crate(c, 1150, 790)
        you(c, 1150, 790, 330, pose=dict(POSE_SIT, rarm=40, rarm2=150))
        cole(c, 960, 876, 360, pose=dict(lleg=-2, lleg2=-88, rleg=88, rleg2=0, rarm=72, rarm2=60, larm=20))
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(700, 400, 700, [(RED, 0.14), (RED, 0)])))
        pill(c, 'COLE', 640, 230, 44, accent=RED, a=eout(st / 0.3))
        vignette(c, 0.7)
        grain(c, t)

    def Weeks(c, t, st):
        dark_card(c, '#1d1012')
        off = int(max(0, st - 0.4) * 4)
        tag_tiles(c, st, ['WK 1', 'WK 2', 'WK 3', 'WK 4', 'WK 5', 'WK 6', 'WK 7', 'WK 8'], y=480, sp=190, w=170,
                  dark=set(range(min(8, off))))
        headline(c, 'FOR NOTHING?', 960, 700, 110, RED, clamp((st - 1.6) / 0.4))
        grain(c, t)

    def Amnesty(c, t, st):
        dark_card(c, '#14202e')
        state_grid(c, st, 49, x0=420, y0=300, sp=108)
        headline(c, '49 STATES HAVE MEDICAL AMNESTY LAWS', 960, 250, 70, '#ffffff', eout(st / 0.4))
        label_src(c, 'PROTECTION FOR PEOPLE WHO CALL FOR HELP. GORDIE CENTER, UNIVERSITY OF VIRGINIA (AS OF 2024)', y=880,
                  a=clamp((st - 0.8) / 0.4))
        grain(c, t)

    def Room(c, t, st):
        c.save()
        cam(c, 1300, 640, 1.0 + 0.2 * eio(st / 2.5))
        basement(c, t, 'party', bass=0.4)
        lying(c, theo, 1700, 616, 300)
        crate(c, 1150, 790)
        you(c, 1150, 790, 330, pose=dict(POSE_SIT, rarm=40, rarm2=150))
        for i in range(7):
            x = 300 + i * 120
            bro(c, x, 860, 330, body='#0b0c12', flip=False)
        c.restore()
        vignette(c, 0.7)
        grain(c, t)

    def Choice(c, t, st):
        dark_card(c, '#1d1012')
        headline(c, 'WHAT DO YOU DO?', 960, 200, 90, '#ffffff', eout(st / 0.4))
        choice_cards(c, st, ['CALL 911', 'PUT IT AWAY'], ['AND THE HOUSE IS DONE', 'AND HOPE HE WAKES UP'], y=540)
        grain(c, t)

    def Press(c, t, st):
        dark_card(c, '#0d2a18')
        phone_dial(c, st, t, 960, 450, 1.25, typed='911', press=clamp((st - 0.3) / 0.2))
        hand_with_phone(c, 960, 680, 0.9)
        fill(c, '#ffffff', 0.5 * clamp(1 - abs(st - 0.6) / 0.15))
        grain(c, t)

    def Calling(c, t, st):
        dark_card(c, '#0d2a18')
        phone_dial(c, st, t, 960, 450, 1.25, calling=1.0)
        hand_with_phone(c, 960, 680, 0.9)
        grain(c, t)

    shots = [(0, Count), (C.cut(1), Scale), (C.cut(2), Signs), (C.cut(3), Shake), (C.cut(4), Phone), (C.cut(5), Crouch),
             (C.cut(6), Weeks), (C.cut(7), Amnesty), (C.cut(8), Room), (C.cut(9), Choice), (C.cut(10), Press),
             (C.cut(11), Calling)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C8: 4:00 AM - THE WAITING ROOM =======================
def ambulance(c, x, y, s, t, lights=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -330, -300, 200, -40, 18, P('#e9ecf0'))
    p = skia.Path()
    p.addPoly([(200, -220), (300, -200), (340, -120), (340, -40), (200, -40)], True)
    c.drawPath(p, P('#e9ecf0'))
    p2 = skia.Path()
    p2.addPoly([(214, -206), (290, -192), (318, -130), (214, -130)], True)
    c.drawPath(p2, P('#1a2230'))
    c.drawRect(skia.Rect(-330, -150, 340, -120), P(RED))
    text(c, 'AMBULANCE', -65, -180, 52, 'anton', RED)
    for wx in (-200, 220):
        c.drawCircle(wx, -40, 46, P('#0c0c0e'))
        c.drawCircle(wx, -40, 20, P('#5c6170'))
    ph = int(t * 4) % 2
    rrect(c, -300, -322, -200, -300, 4, P('#ff3b30' if ph else '#551a18'))
    rrect(c, 60, -322, 160, -300, 4, P('#3a6bff' if not ph else '#1a2a55'))
    c.drawCircle(-250 if ph else 110, -310, 260, P('#ff3b30' if ph else '#3a6bff', 0.25 * lights, blur=60))
    c.restore()


def courthouse_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, 800), P(shader=lin(0, 0, 0, 800, ['#2a3243', '#6d6d78', '#c09a7a'], [0, 0.6, 1])))
        stone = '#9a968c'
        c.drawRect(skia.Rect(360, 260, 1560, 720), P(shader=lin(0, 260, 0, 720, [stone, mix(stone, '#000000', 0.3)])))
        roof = skia.Path()
        roof.addPoly([(320, 262), (960, 90), (1600, 262)], True)
        c.drawPath(roof, P(mix(stone, '#000000', 0.15)))
        c.drawRect(skia.Rect(340, 250, 1580, 300), P(mix(stone, '#ffffff', 0.1)))
        text(c, 'COUNTY COURTHOUSE', 960, 290, 40, 'anton', '#4a463e')
        for k in range(8):
            cx = 450 + k * 145
            c.drawRect(skia.Rect(cx - 26, 310, cx + 26, 720), P(shader=lin(cx - 26, 0, cx + 26, 0, ['#7a766c', '#c9c5ba', '#7a766c'])))
        for k in range(5):
            c.drawRect(skia.Rect(300 - k * 30, 720 + k * 24, 1620 + k * 30, 744 + k * 24), P(mix(stone, '#000000', 0.15 + k * 0.06)))
        c.drawRect(skia.Rect(0, 840, W, H), P('#2a2a2e'))
    return cached('court', f)


def scene_c8(C):
    def Lights(c, t, st):
        c.save()
        cam(c, 960, 500, 1.05 + 0.03 * st)
        basement(c, t, 'party', bass=0.0, lights=0.4, siren=1.0)
        crowd(c, 700, 1200, 820, 280, 6, t, seed=21, body='#141722', bob=0.0)
        lying(c, theo, 1700, 616, 300)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Gone(c, t, st):
        c.save()
        cam(c, 700, 560, 1.1)
        basement(c, t, 'party', bass=0.0, lights=0.4, siren=1.0)
        for i in range(5):
            k = clamp(st / 2.4 - i * 0.12)
            x = lerp(560, 300, k) - i * 20
            y = lerp(780, 420, k)
            if k < 1:
                bro(c, x, y, 220, pose=pose_run(st + i * 0.2), flip=True, body='#141722', alpha=1 - k)
        k2 = clamp((st - 2.2) / 0.4)
        if k2 > 0:
            c.save()
            c.translate(1000, 820)
            for a_ in range(0, 360, 20):
                pass
            c.restore()
            person(c, 1000, 820, 300, body='#ffffff', alpha=0.10 * k2, band=False)
        c.restore()
        k3 = clamp((st - 2.4) / 0.3)
        if k3 > 0:
            pill(c, 'COLE: GONE', 1100, 380, 44, accent=RED, a=k3)
        vignette(c, 0.6)
        grain(c, t)

    def Ride(c, t, st):
        c.save()
        cam(c, 960, 700, 1.05)
        campus(c, t, 'night')
        ambulance(c, -300 + st * 600, 880, 1.0, t)
        c.restore()
        speech(c, 'WHAT DID HE DRINK?', 1300, 330, st, 0.6, 44)
        vignette(c, 0.5)
        grain(c, t)

    def Wait(c, t, st):
        c.save()
        cam(c, 960, 620, 1.05 + 0.04 * st)
        hospital(c, t)
        you(c, 1010, 750, 260, pose=POSE_SLUMP)
        c.restore()
        vignette(c, 0.45)
        grain(c, t)

    def Doctor(c, t, st):
        c.save()
        cam(c, 960, 620, 1.1)
        hospital(c, t, flicker=False)
        you(c, 1010, 750, 260, pose=POSE_SLUMP)
        x = lerp(1650, 1300, eout(st / 1.2))
        person(c, x, 820, 330, body=DOC, band=False, pose=pose_walk(st, 1.2, 1 - clamp(st / 1.2)), flip=True)
        c.restore()
        pill(c, '4:00 AM', 960, 150, 46, accent=RED, a=eout(st / 0.3))
        k = back((st - 1.4) / 0.35)
        if k > 0:
            pill(c, 'BREATHING ON HIS OWN', 960, 300, 50, bg='#0d2a18', accent=GREEN, a=min(1, k))
        grain(c, t)

    def Monitor(c, t, st):
        dark_card(c, '#0d1a14')
        rrect(c, 360, 250, 1560, 760, 20, P('#0a0f0d'))
        rrect(c, 360, 250, 1560, 760, 20, P('#2a3a32', stroke=6))
        ecg(c, st, 420, 500, 1080, GREEN, 1.0, bpm=64)
        text(c, 'HEART RATE  64', 420, 680, 34, 'black', GREEN, align='left')
        text(c, 'STABLE', 1500, 680, 34, 'black', DIM, align='right')
        grain(c, t)

    def Questions(c, t, st):
        c.save()
        cam(c, 1100, 620, 1.12 + 0.03 * st)
        hospital(c, t, flicker=False)
        you(c, 890, 750, 260, pose=POSE_SLUMP)
        person(c, 1130, 750, 260, pose=POSE_SLUMP, body=DEAN, band=False, flip=True)
        cop(c, 1330, 830, 330, flip=True, pose=dict(rarm=50, rarm2=120))
        c.restore()
        pill(c, 'CAMPUS POLICE', 1500, 250, 36, accent=RED, a=clamp((st - 0.6) / 0.3))
        pill(c, 'THE DEAN', 1180, 330, 36, accent=RED, a=clamp((st - 1.0) / 0.3))
        vignette(c, 0.45)
        grain(c, t)

    def Hands(c, t, st):
        c.save()
        cam(c, 900, 640, 2.0 + 0.05 * st)
        hospital(c, t, flicker=False)
        jx, jy = shake(t, 3, 9)
        you(c, 890 + jx, 750 + jy, 260, pose=dict(POSE_SLUMP, larm=50 + 4 * math.sin(t * 31), rarm=54 + 4 * math.sin(t * 29 + 1)))
        person(c, 1130, 750, 260, pose=POSE_SLUMP, body=DEAN, band=False, flip=True)
        c.restore()
        rrect(c, 160, 300, 440, 640, 8, P(PAPER))
        for k in range(6):
            c.drawLine(190, 350 + k * 46, 190 + random.Random(k).uniform(120, 220) * clamp(st / 2), 350 + k * 46,
                       P('#3a3f4c', stroke=4))
        vignette(c, 0.5)
        grain(c, t)

    def Law(c, t, st):
        dark_card(c, '#14202e')
        k = eout(st / 0.5)
        c.save()
        c.translate(700, 560 + (1 - k) * 200)
        c.rotate(-2)
        rrect(c, -360, -300, 360, 300, 8, P('#efe9dc', k))
        text(c, 'PUBLIC LAW 118-173', 0, -220, 34, 'black', '#5a564c', k)
        text(c, 'STOP CAMPUS', 0, -120, 80, 'anton', '#14161c', k)
        text(c, 'HAZING ACT', 0, -30, 80, 'anton', '#14161c', k)
        for i in range(4):
            c.drawRect(skia.Rect(-280, 40 + i * 44, -280 + random.Random(i).uniform(380, 560), 56 + i * 44), P('#9a958a', 0.6 * k))
        c.restore()
        stamp_on(c, 'SIGNED DEC 2024', 760, 820, st, 0.8, 70, rot=-6)
        kk = back((st - 1.4) / 0.4)
        if kk > 0:
            c.save()
            c.translate(1450, 560)
            c.scale(kk, kk)
            rrect(c, -300, -150, 300, 150, 20, P('#15171d'))
            rrect(c, -300, -150, 300, 150, 20, P(RED, stroke=4))
            text(c, 'COLLEGES MUST', 0, -60, 44, 'anton', '#ffffff')
            text(c, 'PUBLISH GROUPS', 0, 0, 44, 'anton', '#ffffff')
            text(c, 'FOUND RESPONSIBLE', 0, 60, 44, 'anton', RED)
            c.restore()
        grain(c, t)

    def Report(c, t, st):
        rows = [('#', '#', '#'), ('#', '#', '#'), ('#', '#', '#')]
        report_page(c, st, rows, new_row=('CHAPTER AT 1408 ELM ST.', 'HAZING: ALCOHOL', 'UNDER REVIEW'), t_new=0.9)
        grain(c, t)

    def Court(c, t, st):
        c.save()
        cam(c, 960, 600, 1.0 + 0.04 * st)
        draw_img(c, courthouse_bg(), 0, 0)
        for i in range(3):
            person(c, 760 + i * 180, 830 - 20 * i, 240, body='#1d2029', band=False, back=True, pose=pose_walk(st + i * 0.3, 0.8, 0.5))
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    shots = [(0, Lights), (C.cut(1), Gone), (C.cut(2), Ride), (C.cut(3), Wait), (C.cut(4), Doctor), (C.cut(5), Monitor),
             (C.cut(6), Questions), (C.cut(7), Hands), (C.cut(8), Law), (C.cut(9), Report), (C.cut(10), Court)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C9: A YEAR LATER - THE BROTHER =======================
def scene_c9(C):
    def Empty(c, t, st):
        c.save()
        cam(c, 960, 520, 1.0 + 0.06 * st)
        house(c, t, 'dead')
        c.restore()
        vignette(c, 0.45)
        grain(c, t)

    def Charter(c, t, st):
        dark_card(c, '#1a1512')
        k = eout(st / 0.5)
        c.save()
        c.translate(960, 480)
        rrect(c, -420, -300, 420, 300, 10, P('#3a2a1e', k))
        rrect(c, -380, -260, 380, 260, 6, P('#efe6cf', k))
        text(c, 'CHARTER', 0, -150, 90, 'anton', '#2b2a26', k)
        text(c, 'GRANTED TO THE CHAPTER AT 1408 ELM ST.', 0, -80, 26, 'bold', '#5a564c', k)
        for i in range(4):
            c.drawRect(skia.Rect(-300, -20 + i * 40, 300 - i * 50, -6 + i * 40), P('#a89f8a', 0.6 * k))
        c.restore()
        stamp_on(c, 'REVOKED', 1000, 560, st, 1.0, 150)
        grain(c, t)

    def States(c, t, st):
        dark_card(c, '#14202e')
        state_grid(c, st, 44, x0=420, y0=300, sp=108)
        headline(c, 'HAZING IS A CRIME IN 44 STATES', 960, 250, 74, '#ffffff', eout(st / 0.4))
        label_src(c, 'IN 15, A FELONY WHEN IT CAUSES SERIOUS INJURY OR DEATH. STATELINE, 2023', y=880, a=clamp((st - 0.8) / 0.4))
        grain(c, t)

    def Pleas(c, t, st):
        dark_card(c, '#1d1012')
        for i in range(3):
            x = 360 + i * 300
            person(c, x, 820, 380, body='#2a2e3a', band=False)
            stamp_on(c, 'PLEA', x, 430, st, 0.3 + i * 0.5, 60, rot=-8)
        x = lerp(1450, 1720, clamp(st / 4))
        cole(c, x, 820, 360, pose=pose_walk(st, 1.0, 0.6), flip=False)
        rrect(c, x + 30, 640, x + 110, 720, 8, P('#4a3d32'))
        pill(c, 'TRANSFERRED', 1560, 330, 40, accent=DIM, a=clamp((st - 2.0) / 0.3))
        grain(c, t)

    def Fade(c, t, st):
        c.save()
        cam(c, 960, 620, 1.0 + 0.03 * st)
        house(c, t, 'dead')
        c.drawRect(skia.Rect(0, 0, W, H), P('#000000', 0.35))
        for i in range(9):
            x = 560 + i * 100
            arms = dict(larm=-60, larm2=-80, rarm=60, rarm2=80)
            if i == 4:
                you(c, x, 900, 300)
            else:
                a_ = 1 - clamp((st - 0.3 - abs(i - 4) * 0.25) / 0.5)
                if a_ > 0:
                    other(c, x, 900, 290 + (i % 3) * 8, pose=arms, body=mix('#4a5060', '#6a6f7c', (i % 4) / 4), alpha=a_)
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    def Dining(c, t, st):
        c.save()
        cam(c, 960, 640, 1.08 + 0.04 * st)
        draw_img(c, dining_bg(), 0, 0)
        you(c, 760, 800, 280, pose=dict(POSE_SIT, rarm=60, rarm2=100))
        theo(c, 1160, 800, 280, pose=dict(POSE_SIT, rarm=70 + 30 * math.sin(t * 4), rarm2=120 + 20 * math.sin(t * 4 + 1)), flip=True)
        dtable(c, 700, 1220, 690)
        rrect(c, 900, 670, 1020, 690, 3, P('#2f5e8c'))
        text(c, 'CHEM', 960, 686, 16, 'black', '#ffffff')
        c.restore()
        vignette(c, 0.35)
        grain(c, t)

    def Alive(c, t, st):
        c.save()
        cam(c, 1160, 560, 1.6 + 0.06 * st)
        draw_img(c, dining_bg(), 0, 0)
        you(c, 760, 800, 280, pose=dict(POSE_SIT, rarm=60, rarm2=100))
        theo(c, 1160, 800 - 6 * abs(math.sin(t * 6)), 280, pose=dict(POSE_SIT, rarm=140, rarm2=150, larm=-30), flip=True)
        dtable(c, 700, 1220, 690)
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1100, 300, 1100, [('#ffd98a', 0.18), ('#ffd98a', 0)])))
        vignette(c, 0.4)
        grain(c, t)

    def NinetyFive(c, t, st):
        odds_bar(c, st, 0.95, '95%', 'OF STUDENTS WHO KNEW THEY WERE HAZED NEVER REPORTED IT',
                 'NATIONAL STUDY OF STUDENT HAZING (ALLAN & MADDEN, 2008)')
        grain(c, t)

    def Phones(c, t, st):
        dark_card(c, '#0d0d12')
        for i in range(12):
            x = 960 + (i - 5.5) * 140
            on = i == 7 and st > 1.2
            k = clamp((st - i * 0.05) / 0.3)
            rrect(c, x - 44, 430, x + 44, 610, 12, P('#0b0c10', k))
            rrect(c, x - 38, 438, x + 38, 602, 8, P('#1b4a2a' if on else '#14161c', k))
            if on:
                c.drawCircle(x, 520, 90, P(GREEN, 0.25, blur=30))
                c.drawCircle(x, 560, 14, P(GREEN))
        headline(c, 'MOST STORIES END QUIETLY', 960, 300, 70, '#ffffff', eout(st / 0.4), 'black')
        grain(c, t)

    def Connected(c, t, st):
        dark_card(c, '#0d2a18')
        phone_dial(c, st + 42, t, 960, 450, 1.25, calling=1.0)
        text(c, 'IN TIME', 1500, 500, 120, 'anton', GREEN, eout((st - 0.4) / 0.4), shadow=0.4)
        grain(c, t)

    def Walk(c, t, st):
        c.save()
        cam(c, 960, 640, 1.05 + 0.04 * st)
        campus(c, t, 'gold', lamps=False)
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1500, 500, 1100, [('#ffd98a', 0.25), ('#ffd98a', 0)])))
        x = 820 + st * 30
        you(c, x, 860, 300, pose=pose_walk(st, 0.8, 0.5), back=True)
        theo(c, x + 170, 860, 300, pose=pose_walk(st + 0.25, 0.8, 0.5))
        c.restore()
        vignette(c, 0.4)
        fill(c, '#000000', ss(C.dur - 1.2, C.dur, t))

    shots = [(0, Empty), (C.cut(1), Charter), (C.cut(2), States), (C.cut(3), Pleas), (C.cut(4), Fade), (C.cut(5), Dining),
             (C.cut(6), Alive), (C.cut(7), NinetyFive), (C.cut(8), Phones), (C.cut(9), Connected), (C.cut(10), Walk)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= CLOSE =======================
def jar(c, x, y, s, st):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rnd = random.Random(3)
    for i in range(60):
        cx = rnd.uniform(-120, 120)
        cy = rnd.uniform(-40, 160)
        rrect(c, cx - 22, cy - 9, cx + 22, cy + 9, 9, P(rnd.choice(['#3a6bff', '#2f5e8c', '#4a7ad8'])))
    rrect(c, -160, -200, 160, 200, 40, P('#cfe3f0', 0.22))
    rrect(c, -160, -200, 160, 200, 40, P('#e8f2f8', 0.6, stroke=6))
    rrect(c, -120, -230, 120, -196, 8, P('#e8f2f8', 0.5))
    k = eout((st - 0.6) / 0.8)
    c.save()
    c.translate(60 * k, -250 - 110 * k)
    c.scale(1 + 1.2 * k, 1 + 1.2 * k)
    rrect(c, -22, -9, 22, 9, 9, P('#3a6bff'))
    c.restore()
    c.restore()


def scene_close(C):
    def A(c, t, st):
        fill(c, '#06070a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 1000, [('#1d1012', 0.7), ('#06070a', 0)])))
        text(c, 'WOULD YOU MAKE IT OUT?', 960, 190, 110, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        hi = int(st * 3) % 9
        tag_tiles(c, st, TAGS, y=360, sp=192, w=176, active=hi)
        if t > C.L(1):
            k = back((t - C.L(1)) / 0.35)
            text(c, 'WOULD YOU HAVE MADE THE CALL?', 960, 530, 58, 'black', '#ffffff', clamp((t - C.L(1)) / 0.3))
            for x, lab in ((660, 'CALL'), (1260, 'PUT IT AWAY')):
                c.save()
                c.translate(x, 650)
                c.scale(k, k)
                rrect(c, -230, -70, 230, 70, 24, P('#15171d'))
                rrect(c, -230, -70, 230, 70, 24, P(RED, stroke=5))
                text(c, lab, 0, 34, fit(lab, 100, 420), 'anton', '#ffffff')
                c.restore()
            k2 = back((t - C.L(1) - 0.8) / 0.35)
            if k2 > 0:
                c.save()
                c.translate(960, 810)
                c.scale(k2, k2)
                rrect(c, -330, -60, 330, 50, 30, P('#ffffff'))
                text(c, 'COMMENT BELOW', 0, 14, 52, 'black', '#14161c')
                c.restore()

    def B(c, t, st):
        fill(c, '#05060a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1400, 520, 800, [('#1b2333', 0.8), ('#05060a', 0)])))
        jar(c, 1440, 540, 1.2, st)
        text(c, 'NEXT TIME', 640, 260, 56, 'black', RED, eout(st / 0.4))
        text(c, 'WHAT IF YOU WERE', 640, 380, 80, 'anton', '#ffffff', eout(st / 0.5), shadow=0.5)
        text(c, 'DRAFTED?', 640, 560, 200, 'anton', '#ffffff', eout((st - 0.15) / 0.5), shadow=0.5)
        text(c, 'YOUR BIRTHDAY, PULLED FROM A GLASS JAR', 640, 650, 32, 'black', DIM, clamp((st - 0.8) / 0.4))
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



IDS = ['open', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8', 'c9', 'close']
BUILDERS = {sid: globals().get('scene_' + sid, scene_placeholder) for sid in IDS}
