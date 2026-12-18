"""Video 5 - What If You Were Drafted?

A what-if: there is no draft today. The story follows the process Selective Service publishes for a return to the
draft (lottery of birthdays, induction order, claims, MEPS, the oath) and real numbers from the Vietnam-era draft.
Fictional people only (you, Jay, Grandpa, recruits, a drill sergeant, board volunteers); no real person is named or
shown, no real unit, no named country. Content rules: nothing graphic (no weapons drawn, no combat; the deployment is
a bunker drill, heat and boredom, the odds are a number), no politics (Congress and the President are only words).
"""
from engine import *
from scenekit import *

RED = '#E0332F'      # channel accent (engine.YEL is swapped to this at render time, the local YEL is not)
DIM = '#8d93a0'
PAPER = '#ece6d6'
SEPIA_P = '#d9c7a0'
INK = '#1f2a4a'
GREEN = '#35c46a'
JAY = '#2f6f74'       # Jay's teal hoodie
GRAMPS = '#6b5a45'    # Grandpa's good brown jacket
ARMY = '#56603f'      # training uniform
OFFICER = '#26324a'
DRILL = '#4f5a3a'
BLUE = '#3d6bff'
_bg = {}

TAGS = ['LOTTERY NIGHT', 'DAY 1', 'DAY 160', 'DAY 171', 'DAY 193', 'DAY 200', 'DAY 270', 'DAY 600', 'DAY 923']
YOUR_DAY = 'MAR 9'
JAY_DAY = 'MAR 10'


def cached(key, fn, w=W, h=H):
    if key not in _bg:
        _bg[key] = layer(w, h, fn)
    return _bg[key]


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


def sepia_begin(c, a=1.0):
    m = [0.393, 0.769, 0.189, 0, 0,
         0.349, 0.686, 0.168, 0, 0,
         0.272, 0.534, 0.131, 0, 0,
         0, 0, 0, 1, 0]
    p = skia.Paint()
    p.setColorFilter(skia.ColorFilters.Matrix(m))
    c.saveLayer(None, p)


def old_film(c, t, a=1.0):
    """scratches + flicker for 1969 shots (call after sepia restore)"""
    fl = 0.06 + 0.05 * noise1(t * 9, 4)
    fill(c, '#1a1208', fl * a)
    rnd = random.Random(int(t * 8))
    for _ in range(3):
        x = rnd.uniform(0, W)
        c.drawLine(x, 0, x + rnd.uniform(-20, 20), H, P('#ffffff', 0.07 * a, stroke=2))
    vignette(c, 0.7)


# ---------- the cast (faceless gray figures, told apart by clothing colour) ----------
def _hair(c, x, y, h, kind, flip=False, rot=0.0, a=1.0):
    c.save()
    c.translate(x, y)
    if rot:
        c.rotate(rot)
    if flip:
        c.scale(-1, 1)
    c.scale(h / 300.0, h / 300.0)
    if kind == 'curls':          # Jay
        for i in range(9):
            ang = math.radians(195 + i * 18.75)
            c.drawCircle(math.cos(ang) * 30, -254 + math.sin(ang) * 30, 11, P('#1b1b20', a))
    elif kind == 'gramps':       # thin white hair on top
        c.drawArc(skia.Rect(-31, -285, 31, -223), 195, 150, False, P('#e8e8e4', a, stroke=12))
        c.drawCircle(-24, -270, 7, P('#e8e8e4', a))
        c.drawCircle(24, -270, 7, P('#e8e8e4', a))
    elif kind == 'campaign':     # drill sergeant hat
        c.drawOval(skia.Rect(-62, -292, 62, -276), P('#5b4a2e', a))
        pth = skia.Path()
        pth.addPoly([(-32, -284), (-20, -312), (-6, -320), (0, -312), (6, -320), (20, -312), (32, -284)], True)
        c.drawPath(pth, P('#6b5836', a))
        c.drawRect(skia.Rect(-32, -290, 32, -284), P('#3a2f1e', a))
    elif kind == 'cap':          # officer's cap
        rrect(c, -38, -298, 38, -274, 8, P('#1a2236', a))
        c.drawOval(skia.Rect(-30, -282, 44, -268), P('#10151f', a))
        c.drawCircle(0, -288, 5, P('#d9c07a', a))
    elif kind == 'mask':         # gas mask over the face
        c.drawOval(skia.Rect(-30, -282, 30, -222), P('#2a2f26', a))
        c.drawCircle(-12, -262, 9, P('#8fa0a8', a))
        c.drawCircle(12, -262, 9, P('#8fa0a8', a))
        c.drawCircle(0, -230, 12, P('#1a1d18', a))
    elif kind == 'bald':         # fresh buzz cut: a darker scalp shadow
        c.drawArc(skia.Rect(-34, -288, 34, -220), 200, 140, False, P('#6f7685', a, stroke=6))
    c.restore()


def you(c, x, y, h, pose=None, flip=False, rot=0.0, alpha=1.0, uniform=False, buzz=False, back=False):
    person(c, x, y, h, pose=pose, flip=flip, rot=rot, alpha=alpha, back=back, band=True, body=ARMY if uniform else None)
    if buzz or uniform:
        _hair(c, x, y, h, 'bald', flip, rot, alpha)


def jay(c, x, y, h, pose=None, flip=False, rot=0.0, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, rot=rot, alpha=alpha, body=JAY, band=False)
    _hair(c, x, y, h, 'curls', flip, rot, alpha)


def gramps(c, x, y, h, pose=None, flip=False, rot=0.0, alpha=1.0, cane=False):
    pz = dict(larm=14, larm2=8, rarm=-6, rarm2=-2)
    if pose:
        pz.update(pose)
    person(c, x, y, h, pose=pz, flip=flip, rot=rot, alpha=alpha, body=GRAMPS, band=False)
    _hair(c, x, y, h, 'gramps', flip, rot, alpha)
    if cane:
        k = h / 300.0
        sx = -1 if flip else 1
        c.drawLine(x + sx * 62 * k, y - 120 * k, x + sx * 70 * k, y, P('#2a2018', alpha, stroke=7 * k))
        c.drawLine(x + sx * 50 * k, y - 122 * k, x + sx * 66 * k, y - 122 * k, P('#2a2018', alpha, stroke=7 * k))


def other(c, x, y, h, body='#565b68', pose=None, flip=False, alpha=1.0, rot=0.0, hair=None):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=body, band=False, rot=rot)
    if hair:
        _hair(c, x, y, h, hair, flip, rot, alpha)


def drill_sgt(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=DRILL, band=False)
    _hair(c, x, y, h, 'campaign', flip, a=alpha)


def officer(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=OFFICER, band=False)
    _hair(c, x, y, h, 'cap', flip, a=alpha)


POSE_LIE = dict(larm=4, larm2=2, rarm=-4, rarm2=-2, lleg=-2, lleg2=0, rleg=2, rleg2=0)
POSE_HOLD = dict(rarm=70, rarm2=110)
POSE_HOLD2 = dict(rarm=60, rarm2=120, larm=-60, larm2=-120)
POSE_PHONE = dict(rarm=35, rarm2=170)
POSE_SLUMP = dict(POSE_SIT, larm=40, larm2=60, rarm=44, rarm2=64)
POSE_OATH = dict(rarm=95, rarm2=178)
POSE_POINT = dict(rarm=100, rarm2=95)
POSE_HUG = dict(larm=-80, larm2=-100, rarm=80, rarm2=100)
POSE_BENT = dict(larm=30, larm2=10, rarm=-30, rarm2=-10)
POSE_ATT = dict(larm=4, larm2=2, rarm=-4, rarm2=-2, lleg=-3, lleg2=-2, rleg=3, rleg2=2)
POSE_CROUCH = dict(lleg=70, lleg2=-40, rleg=76, rleg2=-36, larm=40, larm2=70, rarm=44, rarm2=74)


def lying(c, fn, x, y, h, **kw):
    fn(c, x, y, h, pose=POSE_LIE, rot=-90, **kw)


# ---------- grandpa's living room ----------
def living_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, 800), P(shader=lin(0, 0, 0, 800, ['#1a1714', '#2c2520', '#231e1a'])))
        for x in range(0, W, 48):          # old wallpaper stripes
            c.drawRect(skia.Rect(x, 0, x + 20, 800), P('#000000', 0.06))
        c.drawRect(skia.Rect(0, 760, W, 800), P('#3a2f26'))
        c.drawRect(skia.Rect(0, 800, W, H), P(shader=lin(0, 800, 0, H, ['#2a211b', '#120e0b'])))
        # window with night outside
        rrect(c, 1280, 150, 1600, 460, 6, P('#3a2f26'))
        c.drawRect(skia.Rect(1296, 166, 1584, 444), P('#0a1222'))
        c.drawCircle(1500, 230, 16, P('#dfe6f0', 0.7))
        c.drawLine(1440, 166, 1440, 444, P('#3a2f26', stroke=8))
        c.drawLine(1296, 305, 1584, 305, P('#3a2f26', stroke=8))
        # framed photos: a young man in uniform (silhouette), a family
        rrect(c, 330, 190, 470, 360, 4, P('#6a5434'))
        c.drawRect(skia.Rect(344, 204, 456, 346), P('#b9a27a'))
        c.drawCircle(400, 250, 20, P('#5a4a32'))
        rrect(c, 372, 272, 428, 346, 12, P('#5a4a32'))
        rrect(c, 520, 230, 640, 330, 4, P('#6a5434'))
        c.drawRect(skia.Rect(532, 242, 628, 318), P('#8a9aa6'))
        for i, hx in enumerate((560, 585, 605)):
            c.drawCircle(hx, 270, 9 - i, P('#3c4650'))
        # lamp
        c.drawLine(180, 520, 180, 780, P('#2a2420', stroke=8))
        p = skia.Path()
        p.addPoly([(120, 520), (240, 520), (210, 440), (150, 440)], True)
        c.drawPath(p, P('#c9a46a'))
        # couch (centre), recliner (right)
        rrect(c, 700, 600, 1260, 780, 30, P('#4a3b33'))
        rrect(c, 720, 520, 1240, 640, 30, P('#5a483e'))
        rrect(c, 670, 580, 740, 790, 24, P('#40332c'))
        rrect(c, 1220, 580, 1290, 790, 24, P('#40332c'))
        rrect(c, 1440, 560, 1700, 790, 40, P('#3e4a3a'))
        rrect(c, 1450, 480, 1690, 640, 40, P('#4a5a46'))
        rrect(c, 1410, 620, 1470, 790, 22, P('#36412f'))
        rrect(c, 1670, 620, 1730, 790, 22, P('#36412f'))
        # rug
        c.drawOval(skia.Rect(500, 860, 1500, 1000), P('#4a2a22', 0.6))
    return cached('living', f)


def living(c, t, tv=1.0, lamp=1.0):
    draw_img(c, living_bg(), 0, 0)
    if lamp > 0:
        c.drawCircle(180, 470, 160, P('#ffd98a', 0.18 * lamp, blur=50))
    if tv > 0:
        fl = 0.75 + 0.25 * noise1(t * 5, 2)
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 1150, 1100, [('#7fa6ff', 0.22 * tv * fl), ('#7fa6ff', 0)])))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 560, 1250, [('#000000', 0), ('#000000', 0.55)], [0.35, 1])))


def tv_back(c, x=360, y=1080, s=1.0, t=0.0):
    """the back of the TV set in the foreground, its glow spilling up"""
    c.drawCircle(x, y - 200 * s, 260 * s, P('#9fc0ff', 0.18 + 0.05 * noise1(t * 6, 3), blur=80 * s))
    rrect(c, x - 230 * s, y - 300 * s, x + 230 * s, y + 40 * s, 18 * s, P('#0a0a0c'))
    rrect(c, x - 160 * s, y - 330 * s, x + 160 * s, y - 280 * s, 10 * s, P('#0a0a0c'))


def family_couch(c, t, st, jay_pose=None, you_pose=None, gramps_pose=None, pizza=True, jay_flip=False):
    """you and Jay on the couch, Grandpa in the recliner"""
    you(c, 880, 790, 330, pose=you_pose or POSE_SIT)
    jay(c, 1090, 790, 330, pose=jay_pose or dict(POSE_SIT, rarm=60, rarm2=110), flip=jay_flip)
    gramps(c, 1570, 790, 330, pose=gramps_pose or dict(POSE_SIT, rarm=50, rarm2=120))
    if pizza:
        rrect(c, 900, 780, 1080, 800, 4, P('#c9a46a'))
        c.drawRect(skia.Rect(900, 778, 1080, 784), P('#8a6a3a'))


# ---------- the lottery broadcast ----------
def machine(c, x, y, r, t, n=60, seed=1, ball='#f2f2f2', a=1.0, spin=1.0):
    """an air-mix lottery machine: glass sphere, balls swirling, a tube on top"""
    c.drawRect(skia.Rect(x - r * 0.5, y + r * 0.85, x + r * 0.5, y + r * 1.35), P('#22262f', a))
    rrect(c, x - r * 0.8, y + r * 1.3, x + r * 0.8, y + r * 1.5, 8, P('#2e3340', a))
    c.drawCircle(x, y, r, P('#0d1320', 0.6 * a))
    rnd = random.Random(seed)
    for i in range(n):
        ph = rnd.uniform(0, 6.28)
        ph2 = rnd.uniform(0, 6.28)
        sp = rnd.uniform(0.8, 2.2) * spin
        sp2 = rnd.uniform(0.9, 2.6) * spin
        rr = rnd.uniform(0.15, 0.82) * r
        bx = x + math.cos(t * sp + ph) * rr + noise1(t * 3 + i, seed) * r * 0.08
        by = y + math.sin(t * sp2 + ph2) * rr * 0.9 + noise1(t * 3 + i + 40, seed) * r * 0.08
        br = r * 0.075
        c.drawCircle(bx, by, br, P(ball, a))
        c.drawCircle(bx - br * 0.3, by - br * 0.3, br * 0.35, P('#ffffff', 0.6 * a))
    c.drawCircle(x, y, r, P(shader=rad(x - r * 0.35, y - r * 0.4, r * 1.3, [('#ffffff', 0.22 * a), ('#9fc0ff', 0.05 * a), ('#9fc0ff', 0.18 * a)], [0, 0.6, 1])))
    c.drawCircle(x, y, r, P('#cfe3ff', 0.5 * a, stroke=5))
    c.drawOval(skia.Rect(x - r * 0.55, y - r * 0.8, x - r * 0.1, y - r * 0.5), P('#ffffff', 0.18 * a))
    rrect(c, x - r * 0.09, y - r * 1.55, x + r * 0.09, y - r * 0.95, 10, P('#cfe3ff', 0.25 * a))
    rrect(c, x - r * 0.09, y - r * 1.55, x + r * 0.09, y - r * 0.95, 10, P('#cfe3ff', 0.6 * a, stroke=3))


def ball(c, x, y, r, label, col='#f2f2f2', fg='#14161c', a=1.0, ring=None):
    c.drawCircle(x + r * 0.08, y + r * 0.12, r, P('#000000', 0.35 * a, blur=r * 0.15))
    c.drawCircle(x, y, r, P(shader=rad(x - r * 0.35, y - r * 0.4, r * 1.5, [mix(col, '#ffffff', 0.5), col, mix(col, '#000000', 0.35)], [0, 0.5, 1])))
    if ring:
        c.drawCircle(x, y, r * 1.12, P(ring, a, stroke=r * 0.08))
    s = fit(label, r * 0.62, r * 1.5, 'anton')
    text(c, label, x, y + s * 0.36, s, 'anton', fg, a)


def broadcast_bg():
    def f(c):
        fill(c, '#060912')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 380, 1100, [('#18305a', 0.9), ('#060912', 0)])))
        for x in range(0, W, 80):
            c.drawLine(x, 0, x - 200, 700, P('#2a4a8a', 0.08, stroke=2))
        c.drawRect(skia.Rect(0, 700, W, H), P(shader=lin(0, 700, 0, H, ['#0c1426', '#03050a'])))
        c.drawOval(skia.Rect(300, 690, 1620, 780), P('#3a5fa8', 0.25, blur=30))
    return cached('broadcast', f)


def broadcast(c, t, st, rise=0.0, rise_label=YOUR_DAY, lower='NATIONAL DRAFT LOTTERY', live=True, zoom=1.0, fx=960, fy=470):
    c.save()
    cam(c, fx, fy, zoom)
    draw_img(c, broadcast_bg(), 0, 0)
    machine(c, 620, 420, 200, t, n=70, seed=1)
    machine(c, 1300, 420, 200, t * 1.1, n=70, seed=2, ball='#ffd9d6')
    text(c, 'BIRTHDAYS', 620, 776, 34, 'black', '#cfd8e8')
    text(c, 'NUMBERS', 1300, 776, 34, 'black', '#cfd8e8')
    c.restore()
    if rise > 0:
        k = eout(rise)
        bx = lerp(620, 960, k)
        by = lerp(130, 430, k) - 210 * math.sin(math.pi * k)
        ball(c, bx, by, lerp(16, 170, eout(k)), rise_label if k > 0.45 else '')
    if lower:
        rrect(c, 260, 820, 1660, 880, 8, P('#0b1020', 0.85))
        c.drawRect(skia.Rect(260, 820, 300, 880), P(RED))
        text(c, lower, 330, 864, 40, 'anton', '#ffffff', align='left')
        if live:
            on = int(t * 1.5) % 2 == 0
            text(c, 'LIVE', 1600, 864, 40, 'anton', RED if on else '#ff8a84', align='right')
    for y in range(0, H, 6):
        c.drawLine(0, y, W, y, P('#000000', 0.05, stroke=1))


# ---------- 1969: the glass jar ----------
def jar1969(c, x, y, s, st, lift=0.0, label=None):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rnd = random.Random(3)
    for i in range(110):
        cx = rnd.uniform(-130, 130)
        cy = rnd.uniform(-30, 190)
        rot = rnd.uniform(-60, 60)
        c.save()
        c.translate(cx, cy)
        c.rotate(rot)
        rrect(c, -20, -8, 20, 8, 8, P(rnd.choice(['#2f5fd0', '#3a6bff', '#2a4fae'])))
        c.restore()
    rrect(c, -170, -220, 170, 220, 40, P('#cfe3f0', 0.18))
    rrect(c, -170, -220, 170, 220, 40, P('#e8f2f8', 0.65, stroke=6))
    c.drawRect(skia.Rect(-140, -200, -120, 180), P('#ffffff', 0.18))
    rrect(c, -130, -250, 130, -214, 8, P('#e8f2f8', 0.5))
    if lift > 0:
        k = eout(lift)
        c.save()
        c.translate(40 * k, -240 - 140 * k)
        c.scale(1 + 1.6 * k, 1 + 1.6 * k)
        rrect(c, -22, -9, 22, 9, 9, P('#3a6bff'))
        c.restore()
        if label and k > 0.6:
            text(c, label, 40 * k + 150, -390, 56, 'anton', '#ffffff', clamp((k - 0.6) / 0.3))
    c.restore()


def stage1969(c, t, st):
    fill(c, '#2a241c')
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 300, 900, [('#7a6a52', 0.7), ('#2a241c', 0)])))
    c.drawRect(skia.Rect(0, 760, W, H), P('#3a3024'))
    # the board of dates behind
    rrect(c, 1150, 140, 1820, 720, 6, P('#1e1a14'))
    for r_ in range(12):
        for k in range(6):
            x = 1180 + k * 106
            y = 170 + r_ * 44
            c.drawRect(skia.Rect(x, y, x + 92, y + 32), P('#4a4030'))
    # flash bulbs
    if noise1(t * 4, 9) > 0.6:
        fill(c, '#ffffff', 0.08)


# ---------- kitchen, shop, car, bus ----------
def kitchen_bg(mode='night'):
    def f(c):
        wall = '#2a2a2c' if mode == 'night' else '#6a675e'
        c.drawRect(skia.Rect(0, 0, W, 780), P(shader=lin(0, 0, 0, 780, [mix(wall, '#000000', 0.4), wall])))
        # cabinets + fridge
        for x in range(80, 700, 150):
            rrect(c, x, 120, x + 140, 330, 6, P(mix(wall, '#3a2f26', 0.6)))
        c.drawRect(skia.Rect(60, 470, 720, 500), P('#4a4440'))
        for x in range(80, 700, 150):
            rrect(c, x, 510, x + 140, 760, 6, P(mix(wall, '#3a2f26', 0.5)))
        rrect(c, 1560, 160, 1800, 780, 14, P('#b9bdc2' if mode == 'night' else '#d8dbde'))
        c.drawLine(1580, 420, 1780, 420, P('#7a7f86', stroke=4))
        for i, (px, py) in enumerate(((1600, 220), (1680, 250), (1620, 460))):
            rrect(c, px, py, px + 60, py + 74, 2, P(['#e9d9a0', '#dfe6f0', '#f0c8c0'][i]))
        # window
        rrect(c, 900, 140, 1240, 420, 6, P('#3a2f26'))
        c.drawRect(skia.Rect(914, 154, 1226, 406), P('#0a1222' if mode == 'night' else '#a8bccc'))
        c.drawLine(1070, 154, 1070, 406, P('#3a2f26', stroke=8))
        c.drawRect(skia.Rect(0, 780, W, H), P(shader=lin(0, 780, 0, H, ['#3a3430', '#1a1614'])))
        for x in range(-400, W + 400, 120):
            c.drawLine(x, 780, x - 300, H, P('#000000', 0.12, stroke=2))
    return cached(('kitchen', mode), f)


def kitchen_table(c, x0=620, x1=1300, y=700):
    rrect(c, x0, y, x1, y + 24, 6, P('#6a4a32'))
    c.drawRect(skia.Rect(x0 + 10, y + 24, x1 - 10, y + 50), P('#4a3424'))
    c.drawRect(skia.Rect(x0 + 30, y + 50, x0 + 50, 880), P('#3a2a1e'))
    c.drawRect(skia.Rect(x1 - 50, y + 50, x1 - 30, 880), P('#3a2a1e'))


def kitchen(c, t, lamp=1.0, mode='night'):
    draw_img(c, kitchen_bg(mode), 0, 0)
    sw = math.sin(t * 1.1) * 4
    c.drawLine(960, 0, 960 + sw, 250, P('#111111', stroke=3))
    p = skia.Path()
    p.addPoly([(900 + sw, 300), (1020 + sw, 300), (990 + sw, 250), (930 + sw, 250)], True)
    c.drawPath(p, P('#2f3a33'))
    if lamp > 0:
        c.drawCircle(960 + sw, 302, 14, P('#fff1c6', lamp))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960 + sw, 560, 900, [('#ffd98a', 0.20 * lamp), ('#000000', 0.0)], [0, 1])))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 560, 1200, [('#000000', 0), ('#000000', 0.6)], [0.35, 1])))


def shop_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, 800), P(shader=lin(0, 0, 0, 800, ['#2b2e33', '#3c4046'])))
        # open garage door with daylight
        c.drawRect(skia.Rect(1250, 160, 1860, 800), P(shader=lin(0, 160, 0, 800, ['#c9d4dc', '#e8ecef'])))
        for y in range(170, 300, 26):
            c.drawRect(skia.Rect(1250, y, 1860, y + 12), P('#9aa3ab'))
        # tool wall
        rrect(c, 120, 200, 700, 520, 6, P('#3a4a5a'))
        rnd = random.Random(4)
        for i in range(18):
            x = 150 + (i % 9) * 60
            y = 240 + (i // 9) * 140
            c.drawLine(x, y, x + rnd.uniform(-10, 10), y + rnd.uniform(60, 110), P('#b9c1cd', stroke=rnd.uniform(6, 12)))
        # radio on a shelf
        c.drawRect(skia.Rect(760, 330, 1060, 346), P('#5a4a3a'))
        rrect(c, 820, 250, 990, 330, 10, P('#8a3a2e'))
        c.drawCircle(860, 290, 24, P('#3a1a14'))
        rrect(c, 900, 270, 970, 300, 4, P('#e8c07a', 0.6))
        c.drawLine(960, 250, 1000, 190, P('#222222', stroke=3))
        c.drawRect(skia.Rect(0, 800, W, H), P(shader=lin(0, 800, 0, H, ['#4a4c50', '#2a2c30'])))
        c.drawOval(skia.Rect(300, 880, 700, 940), P('#000000', 0.3))
        # car on a lift
        for lx in (420, 980):
            c.drawRect(skia.Rect(lx, 560, lx + 22, 800), P('#c9a23a'))
        rrect(c, 380, 540, 1040, 560, 6, P('#8a7a3a'))
        body = skia.Path()
        body.moveTo(360, 540)
        body.lineTo(370, 470)
        body.quadTo(470, 440, 540, 440)
        body.lineTo(620, 360)
        body.lineTo(860, 360)
        body.lineTo(960, 440)
        body.quadTo(1060, 450, 1070, 540)
        body.close()
        c.drawPath(body, P('#5f6f86'))
        c.drawPath(body, P('#3a4658', stroke=4))
        p2 = skia.Path()
        p2.addPoly([(640, 372), (740, 372), (740, 438), (580, 438)], True)
        c.drawPath(p2, P('#1c2430'))
        p3 = skia.Path()
        p3.addPoly([(760, 372), (850, 372), (930, 438), (760, 438)], True)
        c.drawPath(p3, P('#1c2430'))
        for wx in (500, 920):
            c.drawCircle(wx, 545, 48, P('#15171c'))
            c.drawCircle(wx, 545, 22, P('#8a8f99'))
    return cached('shop', f)


def car_side(c, x, y, s, t, color='#5f6f86', moving=True, driver=None, passenger=None):
    """a sedan seen from the side, facing right; (x, y) = road under the middle"""
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    body = skia.Path()
    body.moveTo(-300, -40)
    body.lineTo(-290, -110)
    body.quadTo(-190, -140, -120, -140)
    body.lineTo(-40, -220)
    body.lineTo(180, -220)
    body.lineTo(270, -140)
    body.quadTo(330, -130, 310, -40)
    body.close()
    # people inside (heads in the windows)
    if passenger:
        c.drawCircle(-40, -170, 30, P(passenger))
        rrect(c, -70, -150, -10, -100, 14, P(passenger))
    if driver:
        c.drawCircle(130, -170, 30, P(driver))
        rrect(c, 100, -150, 160, -100, 14, P(driver))
    win = skia.Path()
    win.addPoly([(-110, -136), (-34, -208), (60, -208), (60, -136)], True)
    win2 = skia.Path()
    win2.addPoly([(76, -136), (76, -208), (172, -208), (240, -136)], True)
    for wp in (win, win2):
        c.drawPath(wp, P('#9fb4c8', 0.25))
    body.setFillType(skia.PathFillType.kWinding)
    clip_out = skia.Path()
    clip_out.addPath(body)
    c.save()
    c.clipPath(win, skia.ClipOp.kDifference, True)
    c.clipPath(win2, skia.ClipOp.kDifference, True)
    c.drawPath(body, P(shader=lin(0, -220, 0, -40, [mix(color, '#ffffff', 0.15), color, mix(color, '#000000', 0.3)])))
    c.restore()
    c.drawPath(body, P(mix(color, '#000000', 0.45), stroke=4))
    c.drawCircle(300, -90, 10, P('#ffe9a8'))
    for wx in (-180, 190):
        c.drawCircle(wx, -36, 46, P('#111318'))
        c.drawCircle(wx, -36, 20, P('#8a8f99'))
        ang = (-t * 8 if moving else 0)
        c.drawLine(wx + math.cos(ang) * 18, -36 + math.sin(ang) * 18, wx - math.cos(ang) * 18, -36 - math.sin(ang) * 18, P('#4a4f58', stroke=5))
    c.restore()


def road_bg(c, t, mode='day', speed=300):
    sky = {'day': ['#6f8aa8', '#b8c6d2'], 'dusk': ['#2a2f4a', '#c48a6a'], 'night': ['#04060c', '#141b2c'],
           'autumn': ['#7a7a8a', '#c9a88a'], 'winter': ['#8a96a3', '#d6dbe0']}[mode]
    c.drawRect(skia.Rect(0, 0, W, 760), P(shader=lin(0, 0, 0, 760, sky)))
    rnd = random.Random(6)
    tree = {'day': '#3e5a3c', 'dusk': '#1a1d22', 'night': '#06080d', 'autumn': '#8a5a2a', 'winter': '#5a6066'}[mode]
    off = (t * speed * 0.4) % 400
    for k in range(-1, 7):
        x = k * 400 - off + rnd.uniform(-60, 60)
        c.drawCircle(x, 620, 130, P(tree))
        c.drawRect(skia.Rect(x - 10, 620, x + 10, 760), P(mix(tree, '#000000', 0.4)))
    c.drawRect(skia.Rect(0, 740, W, H), P('#2a2c30'))
    off2 = (t * speed) % 240
    for k in range(-1, 10):
        x = k * 240 - off2
        c.drawRect(skia.Rect(x, 900, x + 120, 912), P('#d9d4c0', 0.7))
    if mode == 'night':
        fill(c, '#000010', 0.35)


def bus_side(c, x, y, s, t, lit=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -520, -300, 520, -40, 26, P('#d8d8d0'))
    c.drawRect(skia.Rect(-520, -120, 520, -96), P('#2b3550'))
    for k in range(9):
        wx = -470 + k * 104
        rrect(c, wx, -270, wx + 84, -150, 8, P('#ffe9b0' if lit > 0 else '#1c2430', 0.85 if lit > 0 else 1))
        if lit > 0 and k % 2 == 0:
            c.drawCircle(wx + 42, -196, 22, P('#3a3f4c'))
    rrect(c, 430, -270, 500, -60, 8, P('#1c2430'))
    for wx in (-340, 340):
        c.drawCircle(wx, -40, 52, P('#111318'))
        c.drawCircle(wx, -40, 22, P('#8a8f99'))
    c.drawCircle(512, -80, 12, P('#fff2c8'))
    c.restore()


# ---------- MEPS, oath room, barracks, gas chamber, parade field ----------
def meps_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, 780), P(shader=lin(0, 0, 0, 780, ['#9aa6a8', '#b9c3c4'])))
        c.drawRect(skia.Rect(0, 440, W, 456), P('#7a8688'))
        for x in range(200, W, 520):
            rrect(c, x, 220, x + 200, 300, 6, P('#2b3550'))
        text(c, 'HEARING', 300, 274, 40, 'anton', '#ffffff')
        text(c, 'VISION', 820, 274, 40, 'anton', '#ffffff')
        text(c, 'MEDICAL', 1340, 274, 40, 'anton', '#ffffff')
        text(c, 'LAB', 1860, 274, 40, 'anton', '#ffffff')
        c.drawRect(skia.Rect(0, 780, W, H), P(shader=lin(0, 780, 0, H, ['#c9cfcf', '#8a9294'])))
        for x in range(-600, W + 600, 160):
            c.drawLine(x, 780, x - 400, H, P('#000000', 0.06, stroke=2))
        for x in range(160, W, 400):
            rrect(c, x, 40, x + 260, 70, 6, P('#f4fbff'))
    return cached('meps', f)


def meps(c, t):
    draw_img(c, meps_bg(), 0, 0)
    on = 0.85 if noise1(t * 6, 5) > 0.8 else 1.0
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 60, 1300, [('#f4fbff', 0.12 * on), ('#000000', 0.35)])))


def flag(c, x, y, w, h, t, a=1.0):
    """a waving striped flag (x, y = top-left); 13 stripes, a blue canton with dots"""
    n = 13
    for i in range(n):
        p = skia.Path()
        y0 = y + i * h / n
        y1 = y0 + h / n
        steps = 24
        pts = []
        for k in range(steps + 1):
            u = k / steps
            pts.append((x + u * w, y0 + math.sin(u * 5 - t * 3) * 10 * u))
        for k in range(steps, -1, -1):
            u = k / steps
            pts.append((x + u * w, y1 + math.sin(u * 5 - t * 3) * 10 * u))
        p.addPoly(pts, True)
        c.drawPath(p, P(RED if i % 2 == 0 else '#f2f2f2', a))
    cw, ch = w * 0.42, h * 7 / 13
    p = skia.Path()
    pts = [(x + u / 20 * cw, y + math.sin(u / 20 * cw / w * 5 - t * 3) * 10 * (u / 20 * cw / w)) for u in range(21)]
    pts += [(x + u / 20 * cw, y + ch + math.sin(u / 20 * cw / w * 5 - t * 3) * 10 * (u / 20 * cw / w)) for u in range(20, -1, -1)]
    p.addPoly(pts, True)
    c.drawPath(p, P('#24346a', a))
    for r_ in range(5):
        for k in range(6):
            sx = x + 16 + k * (cw - 32) / 5
            sy = y + 14 + r_ * (ch - 28) / 4 + math.sin((sx - x) / w * 5 - t * 3) * 10 * ((sx - x) / w)
            c.drawCircle(sx, sy, 4, P('#ffffff', a))
    c.drawLine(x, y - 10, x, y + h + 340, P('#b9a27a', a, stroke=10))


def oath_room(c, t, st, arms=0.0, cam_z=1.0):
    c.save()
    cam(c, 960, 520, cam_z)
    c.drawRect(skia.Rect(0, 0, W, 800), P(shader=lin(0, 0, 0, 800, ['#2a2e3a', '#3c4252'])))
    c.drawRect(skia.Rect(0, 800, W, H), P(shader=lin(0, 800, 0, H, ['#4a3a2e', '#22190f'])))
    flag(c, 760, 130, 400, 230, t)
    officer(c, 1200, 760, 330, pose=dict(rarm=lerp(-6, 95, arms), rarm2=lerp(-2, 178, arms)), flip=True)
    rnd = random.Random(5)
    for i in range(5):
        x = 960 + (i - 2) * 330
        k = clamp(arms * 1.4 - rnd.uniform(0, 0.4))
        pose = dict(rarm=lerp(-6, 95, k), rarm2=lerp(-2, 178, k))
        if i == 2:
            you(c, x, 1040, 380, pose=pose, back=True, buzz=True)
        else:
            other(c, x, 1040, 370, pose=pose, body=mix('#4a5060', '#6a6f7c', rnd.random()), hair='bald')
    c.restore()
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 300, 1200, [('#fff1d0', 0.12), ('#000000', 0.5)])))


def barracks_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, 760), P(shader=lin(0, 0, 0, 760, ['#3a3f36', '#4a5044'])))
        for x in range(0, W, 140):
            c.drawLine(x, 0, x, 760, P('#000000', 0.08, stroke=3))
        c.drawRect(skia.Rect(0, 760, W, H), P(shader=lin(0, 760, 0, H, ['#6a6a5e', '#3a3a32'])))
        # doorway
        c.drawRect(skia.Rect(840, 200, 1080, 760), P('#d9dccf'))
        for k, x0 in enumerate((80, 380, 1180, 1480)):
            # bunk beds
            c.drawRect(skia.Rect(x0, 400, x0 + 18, 800), P('#2a2e2a'))
            c.drawRect(skia.Rect(x0 + 262, 400, x0 + 280, 800), P('#2a2e2a'))
            for by in (470, 700):
                rrect(c, x0, by, x0 + 280, by + 40, 6, P('#5a6448'))
                rrect(c, x0 + 10, by - 20, x0 + 70, by + 4, 8, P('#e8e8e0'))
            rrect(c, x0 + 40, 800, x0 + 240, 860, 4, P('#2f3a2a'))
    return cached('barracks', f)


def barracks(c, t, lights=1.0, door=1.0):
    draw_img(c, barracks_bg(), 0, 0)
    for x in (300, 960, 1620):
        c.drawLine(x, 0, x, 60, P('#111111', stroke=3))
        rrect(c, x - 90, 60, x + 90, 78, 6, P('#f4fbff', 0.3 + 0.7 * lights))
    if lights < 1:
        fill(c, '#02030a', 0.85 * (1 - lights))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 120, 1300, [('#f4fbff', 0.12 * lights), ('#000000', 0.45)])))


def gas_house(c, t, st, haze=1.0):
    c.drawRect(skia.Rect(0, 0, W, 760), P(shader=lin(0, 0, 0, 760, ['#8a96a3', '#c9ccc6'])))
    rnd = random.Random(8)
    for k in range(9):
        x = k * 240 + rnd.uniform(-40, 40)
        c.drawCircle(x, 640, 140, P('#4a5a42'))
    c.drawRect(skia.Rect(0, 740, W, H), P(shader=lin(0, 740, 0, H, ['#8a7a5a', '#5a4e3a'])))
    rrect(c, 640, 380, 1280, 760, 4, P('#9a9a92'))
    for y in range(400, 760, 36):
        c.drawLine(640, y, 1280, y, P('#000000', 0.12, stroke=3))
    p = skia.Path()
    p.addPoly([(610, 390), (960, 300), (1310, 390)], True)
    c.drawPath(p, P('#5a5a52'))
    rrect(c, 900, 560, 1020, 760, 4, P('#3a3a34'))
    for k in range(14):
        ph = (st * 0.12 + k / 14) % 1.0
        x = 960 + math.sin(k * 2.1 + st) * 160 * ph + (k - 7) * 30
        y = 600 - ph * 360
        c.drawCircle(x, y, 60 + ph * 160, P('#e6e8e0', 0.16 * haze * (1 - ph)))


def field_bg(mode='day'):
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, 640), P(shader=lin(0, 0, 0, 640, ['#7d9ab8', '#c9d6df'])))
        rnd = random.Random(12)
        for k in range(12):
            x = k * 180 + rnd.uniform(-40, 40)
            c.drawCircle(x, 560, rnd.uniform(70, 120), P('#4a6040'))
        # bleachers
        for r_ in range(6):
            y = 430 + r_ * 40
            c.drawRect(skia.Rect(1000, y, 1900, y + 14), P('#9aa0a6'))
            c.drawRect(skia.Rect(1000, y + 14, 1900, y + 40), P('#5a6066'))
        c.drawRect(skia.Rect(0, 660, W, H), P(shader=lin(0, 660, 0, H, ['#5f7a45', '#3f5a2e'])))
        for x in range(-400, W + 400, 200):
            c.drawLine(x, 660, x - 260, H, P('#ffffff', 0.06, stroke=4))
    return cached(('field', mode), f)


def crowd_seated(c, x0, x1, rows, t, seed=3, skip=()):
    rnd = random.Random(seed)
    for r_ in range(rows):
        y = 470 + r_ * 40
        n = 10
        for i in range(n):
            if (r_, i) in skip:
                continue
            x = lerp(x0, x1, (i + 0.5) / n) + rnd.uniform(-14, 14)
            other(c, x, y + 46, 120, pose=dict(POSE_SIT, rarm=rnd.uniform(20, 60) + 8 * math.sin(t * 2 + i)),
                  body=mix('#4a5060', '#8a7a6a', rnd.random()))


def airport_bg(mode='gate'):
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, 800), P(shader=lin(0, 0, 0, 800, ['#3a4250', '#5a6474'])))
        if mode == 'gate':
            c.drawRect(skia.Rect(0, 120, W, 640), P(shader=lin(0, 120, 0, 640, ['#1a2440', '#d08a5a', '#f0c08a'], [0, 0.75, 1])))
            for x in range(0, W, 240):
                c.drawRect(skia.Rect(x, 120, x + 14, 640), P('#2a303a'))
            c.drawRect(skia.Rect(0, 560, W, 640), P('#5a5a5a'))
            rrect(c, 120, 40, 520, 100, 8, P('#11151d'))
            text(c, 'GATE 9', 180, 88, 44, 'anton', '#ffd24a', align='left')
            text(c, 'BOARDING', 500, 88, 30, 'black', GREEN, align='right')
        else:
            c.drawRect(skia.Rect(0, 140, W, 300), P('#2a303a'))
            text(c, 'ARRIVALS', 960, 250, 90, 'anton', '#ffd24a')
            c.drawRect(skia.Rect(700, 320, 1220, 780), P('#9fb4c8', 0.35))
            c.drawLine(960, 320, 960, 780, P('#2a303a', stroke=10))
        c.drawRect(skia.Rect(0, 800, W, H), P(shader=lin(0, 800, 0, H, ['#9aa0a8', '#6a7078'])))
    return cached(('airport', mode), f)


def bunker(c, t, st, siren=1.0, lights=0.0):
    c.drawRect(skia.Rect(0, 0, W, H), P('#2a2a28'))
    for y in range(0, 800, 90):
        c.drawLine(0, y, W, y, P('#000000', 0.25, stroke=3))
    for x in range(0, W, 220):
        c.drawLine(x, 0, x, 800, P('#000000', 0.15, stroke=3))
    c.drawRect(skia.Rect(0, 800, W, H), P('#1c1c1a'))
    # opening with sandbags on the right
    c.drawRect(skia.Rect(1500, 260, 1760, 800), P('#0a0c12'))
    for r_ in range(6):
        for k in range(3):
            y = 760 - r_ * 46
            x = 1440 + k * 120 + (r_ % 2) * 50
            rrect(c, x, y, x + 116, y + 44, 20, P('#8a7a5a'))
            rrect(c, x, y, x + 116, y + 44, 20, P('#5a4e3a', stroke=3))
    if lights > 0:
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(700, 120, 1200, [('#fff1c6', 0.25 * lights), ('#000000', 0)])))
    if siren > 0:
        ang = (t * 4) % (2 * math.pi)
        c.drawCircle(700, 90, 26, P('#ff3b30', siren))
        bx = 700 + math.cos(ang) * 1400
        p = skia.Path()
        p.addPoly([(700, 90), (bx, 90 + math.sin(ang) * 900 - 200), (bx, 90 + math.sin(ang) * 900 + 200)], True)
        c.drawPath(p, P('#ff3b30', 0.12 * siren))
        fill(c, '#ff1a10', 0.10 * siren * (0.6 + 0.4 * math.sin(t * 8)))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(800, 500, 1200, [('#000000', 0), ('#000000', 0.7)], [0.3, 1])))


def base_day(c, t):
    c.drawRect(skia.Rect(0, 0, W, 700), P(shader=lin(0, 0, 0, 700, ['#c9a878', '#e6d2a8'])))
    c.drawCircle(1500, 180, 90, P('#fff4d6', 0.85))
    c.drawCircle(1500, 180, 220, P('#fff4d6', 0.2, blur=60))
    c.drawRect(skia.Rect(0, 640, W, H), P(shader=lin(0, 640, 0, H, ['#b08a5a', '#7a5a3a'])))
    for k, x in enumerate((180, 640, 1120)):
        p = skia.Path()
        p.addPoly([(x, 700), (x + 90, 560), (x + 330, 560), (x + 420, 700)], True)
        c.drawPath(p, P('#8a7a52'))
        c.drawRect(skia.Rect(x, 700, x + 420, 760), P('#7a6a46'))
        c.drawRect(skia.Rect(x + 180, 640, x + 240, 760), P('#3a3020'))
    # guard tower
    c.drawRect(skia.Rect(1640, 380, 1660, 720), P('#4a3a26'))
    c.drawRect(skia.Rect(1760, 380, 1780, 720), P('#4a3a26'))
    rrect(c, 1610, 320, 1810, 400, 4, P('#5a4a32'))
    p = skia.Path()
    p.addPoly([(1600, 320), (1710, 270), (1820, 320)], True)
    c.drawPath(p, P('#4a3a26'))
    particles(c, t, 60, 4, (0, 300, W, 900), '#e8d2a8', a=0.35, rmin=1.5, rmax=4, vx=60, vy=-4)
    for k in range(5):
        y = 690 + k * 8
        c.drawLine(0, y + math.sin(t * 3 + k) * 3, W, y + math.sin(t * 3 + k + 1) * 3, P('#ffffff', 0.04, stroke=3))


# ---------- props ----------
def envelope(c, x, y, s=1.0, rot=0.0, a=1.0, official=True, note=None, sepia=False, open_=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    rrect(c, -230, -140, 230, 140, 8, P('#000000', 0.35 * a, blur=14))
    paper = SEPIA_P if sepia else '#f1ede2'
    rrect(c, -220, -130, 220, 130, 6, P(paper, a))
    if open_ > 0:
        p = skia.Path()
        p.addPoly([(-220, -130), (0, -130 - 120 * open_), (220, -130)], True)
        c.drawPath(p, P(mix(paper, '#000000', 0.1), a))
    else:
        c.drawLine(-220, -130, 0, 10, P('#000000', 0.1 * a, stroke=3))
        c.drawLine(220, -130, 0, 10, P('#000000', 0.1 * a, stroke=3))
    if official:
        text(c, 'OFFICIAL BUSINESS', -196, -90, 22, 'black', '#3a3f4c', a, align='left')
        text(c, 'SELECTIVE SERVICE SYSTEM', -196, -62, 18, 'bold', '#6a7080', a, align='left')
        rrect(c, -60, -10, 170, 70, 4, P('#ffffff', a))
        rrect(c, -60, -10, 170, 70, 4, P('#9aa0ab', a, stroke=2))
        for k in range(3):
            c.drawRect(skia.Rect(-44, 6 + k * 20, 100 - k * 30, 16 + k * 20), P('#5a6070', a))
    if note:
        text(c, note, 0, 30, fit(note, 40, 400, 'bold'), 'bold', INK, a)
    c.restore()


def doc(c, x, y, w, h, title, rows, a=1.0, rot=0.0, sepia=False, sub=None, k_rows=1.0):
    """a paper document; rows = list of (label, value) strings, value '#' draws a filled bar, '' an empty line"""
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    rrect(c, -w / 2 + 8, -h / 2 + 12, w / 2 + 8, h / 2 + 12, 8, P('#000000', 0.35 * a, blur=14))
    rrect(c, -w / 2, -h / 2, w / 2, h / 2, 6, P(SEPIA_P if sepia else PAPER, a))
    text(c, title, 0, -h / 2 + 70, fit(title, 46, w - 80), 'anton', '#1c1f26', a)
    if sub:
        text(c, sub, 0, -h / 2 + 108, fit(sub, 24, w - 80, 'bold'), 'bold', '#5a606e', a)
    c.drawLine(-w / 2 + 40, -h / 2 + 130, w / 2 - 40, -h / 2 + 130, P('#1c1f26', a, stroke=3))
    n = len(rows)
    for i, (lab, val) in enumerate(rows):
        kk = clamp(k_rows * n - i)
        if kk <= 0:
            continue
        yy = -h / 2 + 190 + i * ((h - 230) / max(1, n))
        text(c, lab, -w / 2 + 50, yy, 24, 'black', '#3a3f4c', a * kk, align='left')
        vx = -w / 2 + 50 + tw(lab, 24, 'black') + 20
        if val == '#':
            c.drawRect(skia.Rect(vx, yy - 16, w / 2 - 60, yy - 4), P('#9aa0ab', a * kk))
        elif val == '':
            c.drawLine(vx, yy, w / 2 - 50, yy, P('#7a7f88', a * kk, stroke=2))
        elif val.startswith('~'):
            sq = skia.Path()
            sq.moveTo(vx, yy - 6)
            for j in range(1, 41):
                u = j / 40
                sq.lineTo(vx + (w / 2 - 70 - vx) * u * kk, yy - 6 + 6 * math.sin(u * 30) - 4 * math.sin(u * 9))
            c.drawPath(sq, P(INK, a, stroke=4))
            c.drawLine(vx, yy + 4, w / 2 - 50, yy + 4, P('#7a7f88', a * kk, stroke=2))
        else:
            text(c, val.lstrip('!'), vx, yy, 28, 'black', RED if val.startswith('!') else '#14161c', a * kk, align='left')
    c.restore()


def scribble(c, x0, y, w, k=1.0, color=INK, a=1.0, seed=1, stroke=4):
    if k <= 0:
        return
    sq = skia.Path()
    sq.moveTo(x0, y)
    rnd = random.Random(seed)
    f1, f2 = rnd.uniform(20, 34), rnd.uniform(6, 11)
    for j in range(1, 61):
        u = j / 60
        if u > k:
            break
        sq.lineTo(x0 + w * u, y + 7 * math.sin(u * f1) - 5 * math.sin(u * f2))
    c.drawPath(sq, P(color, a, stroke=stroke))


def pen(c, x, y, rot=-35, a=1.0, s=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    rrect(c, -8, -150, 8, 0, 6, P('#1c2440', a))
    p = skia.Path()
    p.addPoly([(-8, 0), (8, 0), (0, 26)], True)
    c.drawPath(p, P('#c9ccd6', a))
    c.drawRect(skia.Rect(-9, -150, 9, -130), P('#c9a23a', a))
    c.restore()


def phone_screen(c, x, y, s=1.0, rot=0.0, glow=1.0):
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


def phone_trending(c, st, t, x=960, y=470, s=1.3):
    c.save()
    phone_screen(c, x, y, s)
    c.drawRect(skia.Rect(-138, -288, 138, 288), P(shader=lin(0, -288, 0, 288, ['#151a26', '#0b0e16'])))
    text(c, 'TRENDING', -110, -230, 34, 'anton', '#ffffff', align='left')
    items = [('#1', 'March 9', '1.2M posts'), ('#2', 'Draft lottery', '980K posts'), ('#3', 'Number 1', '640K posts'),
             ('#4', 'March 10', '210K posts')]
    for i, (n, s1, s2) in enumerate(items):
        k = back((st - 0.2 - i * 0.3) / 0.3)
        if k <= 0:
            continue
        yy = -170 + i * 104
        c.save()
        c.translate(0, yy)
        c.scale(k, k)
        rrect(c, -124, -10, 124, 84, 14, P('#1f2533' if i else RED))
        text(c, n, -108, 30, 24, 'black', '#ffffff' if i == 0 else DIM, align='left')
        text(c, s1, -62, 34, 30, 'black', '#ffffff', align='left')
        text(c, s2, -62, 66, 20, 'bold', '#ffffff' if i == 0 else DIM, align='left')
        c.restore()
    c.restore()


def hand_with_phone(c, x, y, s=1.0, a=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -170, 120, 170, 330, 80, P(GRAY, a))
    for k in range(4):
        rrect(c, -150 + k * 74, 90, -96 + k * 74, 200, 26, P(GRAY_L, a))
    rrect(c, -230, 110, -150, 250, 36, P(GRAY_L, a))
    c.drawLine(-120, 300, 100, 300, P(RED, a, stroke=26, cap='butt'))
    c.restore()


def icon_grid(c, st, n, cols, x0, y0, sp, s, on=(), on_color=None, delay=0.004, base='#3a3f4c', a=1.0, spy=None):
    for i in range(n):
        tt = st - i * delay
        if tt <= 0:
            continue
        k = clamp(tt / 0.2)
        x = x0 + (i % cols) * sp
        y = y0 + (i // cols) * (spy or sp)
        hit = i in on
        person_icon(c, x, y, s, (on_color or RED) if hit else base, a * k)


def icon_cross(c, x, y, s, a=1.0, color='#ffffff'):
    c.drawRect(skia.Rect(x - 12 * s, y - 36 * s, x + 12 * s, y + 36 * s), P(color, a))
    c.drawRect(skia.Rect(x - 36 * s, y - 12 * s, x + 36 * s, y + 12 * s), P(color, a))


def icon_school(c, x, y, s, a=1.0, color='#ffffff'):
    p = skia.Path()
    p.addPoly([(x - 60 * s, y - 10 * s), (x, y - 50 * s), (x + 60 * s, y - 10 * s)], True)
    c.drawPath(p, P(color, a))
    c.drawRect(skia.Rect(x - 50 * s, y - 10 * s, x + 50 * s, y + 44 * s), P(color, a))
    c.drawRect(skia.Rect(x - 12 * s, y + 10 * s, x + 12 * s, y + 44 * s), P('#15171d', a))


def icon_farm(c, x, y, s, a=1.0, color='#ffffff'):
    p = skia.Path()
    p.addPoly([(x - 50 * s, y - 10 * s), (x - 30 * s, y - 44 * s), (x + 30 * s, y - 44 * s), (x + 50 * s, y - 10 * s)], True)
    c.drawPath(p, P(color, a))
    c.drawRect(skia.Rect(x - 50 * s, y - 10 * s, x + 50 * s, y + 44 * s), P(color, a))
    c.drawLine(x - 24 * s, y + 6 * s, x + 24 * s, y + 40 * s, P('#15171d', a, stroke=6 * s))
    c.drawLine(x + 24 * s, y + 6 * s, x - 24 * s, y + 40 * s, P('#15171d', a, stroke=6 * s))


def icon_ear(c, x, y, s, a=1.0, color='#ffffff'):
    p = skia.Path()
    p.addArc(skia.Rect(x - 30 * s, y - 44 * s, x + 30 * s, y + 20 * s), 160, 260)
    c.drawPath(p, P(color, a, stroke=10 * s))
    c.drawLine(x - 4 * s, y + 18 * s, x - 16 * s, y + 42 * s, P(color, a, stroke=10 * s))


def icon_eye(c, x, y, s, a=1.0, color='#ffffff'):
    p = skia.Path()
    p.moveTo(x - 50 * s, y)
    p.quadTo(x, y - 44 * s, x + 50 * s, y)
    p.quadTo(x, y + 44 * s, x - 50 * s, y)
    c.drawPath(p, P(color, a, stroke=8 * s))
    c.drawCircle(x, y, 14 * s, P(color, a))


def icon_drop(c, x, y, s, a=1.0, color='#ffffff'):
    p = skia.Path()
    p.moveTo(x, y - 46 * s)
    p.quadTo(x + 40 * s, y + 4 * s, x + 30 * s, y + 22 * s)
    p.quadTo(x, y + 56 * s, x - 30 * s, y + 22 * s)
    p.quadTo(x - 40 * s, y + 4 * s, x, y - 46 * s)
    c.drawPath(p, P(color, a))


def icon_cup(c, x, y, s, a=1.0, color='#ffffff'):
    p = skia.Path()
    p.addPoly([(x - 30 * s, y - 40 * s), (x + 30 * s, y - 40 * s), (x + 22 * s, y + 44 * s), (x - 22 * s, y + 44 * s)], True)
    c.drawPath(p, P(color, a))
    c.drawRect(skia.Rect(x - 30 * s, y - 50 * s, x + 30 * s, y - 38 * s), P(mix(color, '#000000', 0.3), a))


def icon_tile(c, st, t0, x, y, fn, label, s=1.0, checked=False, on=False):
    k = back((st - t0) / 0.35)
    if k <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    rrect(c, -130, -130, 130, 130, 26, P(RED if on else '#15171d'))
    rrect(c, -130, -130, 130, 130, 26, P('#3a3e48' if not on else '#ffffff', stroke=3))
    fn(c, 0, -20, s)
    text(c, label, 0, 100, fit(label, 34, 230, 'black'), 'black', '#ffffff')
    if checked:
        c.drawCircle(104, -104, 30, P(GREEN))
        c.drawLine(90, -104, 100, -94, P('#ffffff', stroke=7))
        c.drawLine(100, -94, 118, -116, P('#ffffff', stroke=7))
    c.restore()


# ---------- cards ----------
def dark_card(c, tint='#22141a', x=960, y=480):
    fill(c, '#07080b')
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(x, y, 950, [(tint, 0.85), ('#07080b', 0)])))


def big_number(c, st, num, sub, color=None, sub2=None, y=520, size=300, tint='#22141a'):
    dark_card(c, tint)
    k = back(st / 0.45)
    c.save()
    c.translate(960, y)
    c.scale(k, k)
    text(c, num, 0, 0, fit(num, size, 1600), 'anton', color or RED, 1, shadow=0.5)
    c.restore()
    headline(c, sub, 960, y + 120, 56, '#ffffff', clamp((st - 0.3) / 0.4), 'black')
    if sub2:
        headline(c, sub2, 960, y + 190, 30, DIM, clamp((st - 0.6) / 0.4), 'bold')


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
    headline(c, q1, 960, 220, 60, '#ffffff', k, 'black')
    headline(c, q2, 960, 300, 60, '#ffffff', k, 'black')
    pulse = 1 + 0.06 * math.sin(st * 6)
    c.save()
    c.translate(960, 640)
    c.scale(pulse * k, pulse * k)
    text(c, '?', 0, 120, 380, 'anton', RED, 1, shadow=0.5)
    c.restore()
    for i in range(3):
        on = int(st * 3) % 3 >= i
        c.drawCircle(900 + i * 60, 830, 12, P('#ffffff', 0.85 if on else 0.2))


def tag_tiles(c, st, labels, y=420, active=-1, sp=190, a=1.0, w=176, delay=0.15):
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
        on = i == active
        rrect(c, -w / 2, -56, w / 2, 56, 14, P(RED if on else '#15171d', a))
        rrect(c, -w / 2, -56, w / 2, 56, 14, P('#3a3e48', a, stroke=2))
        size = fit(lab, 40, w - 20, 'anton')
        text(c, lab, 0, 14, size, 'anton', '#ffffff', a)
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
        text(c, lab, 0, 30, fit(lab, 130, 500), 'anton', '#ffffff')
        for j, ln in enumerate(wrap(sub, 32, 480, 'bold')):
            text(c, ln, 0, 110 + j * 38, 32, 'bold', '#d7dce6')
        c.restore()


def speech(c, s, x, y, st, t0=0.0, size=40, color='#ffffff', bg='#0b1020'):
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


def bar_h(c, x, y, w, h, frac, color, a=1.0, bg='#20232b'):
    rrect(c, x, y, x + w, y + h, h / 2, P(bg, a))
    if frac > 0:
        rrect(c, x, y, x + max(h, w * frac), y + h, h / 2, P(color, a))


def two_balls(c, st, show_jay=True, y=500, note=None):
    """your ball and number, Jay's ball and number"""
    dark_card(c, '#14202e')
    k1 = back(st / 0.4)
    k2 = back((st - 0.7) / 0.4)
    for (x, d, n, k, hot, who) in ((560, YOUR_DAY, '1', k1, True, 'YOU'), (1360, JAY_DAY, '358', k2, False, 'JAY')):
        if k <= 0 or (who == 'JAY' and not show_jay):
            continue
        c.save()
        c.translate(x, y)
        c.scale(k, k)
        ball(c, -150, 0, 100, d)
        text(c, '→', 10, 30, 80, 'black', DIM)
        ball(c, 170, 0, 100, n, col=RED if hot else '#f2f2f2', fg='#ffffff' if hot else '#14161c', ring=RED if hot else None)
        text(c, who, 15, 200, 54, 'anton', RED if hot else '#ffffff')
        c.restore()
    if note:
        headline(c, note, 960, 820, 44, DIM, clamp((st - 1.2) / 0.4), 'black')


def scene_placeholder(C):
    def d(c, t):
        dark_card(c)
        headline(c, C.sc['id'], 960, 500, 120)
    return d


def icon_paper(c, x, y, s, a=1.0, color='#ffffff'):
    rrect(c, x - 36 * s, y - 50 * s, x + 36 * s, y + 50 * s, 6 * s, P(color, a))
    for k in range(4):
        c.drawLine(x - 22 * s, y - 26 * s + k * 18 * s, x + 22 * s, y - 26 * s + k * 18 * s, P('#15171d', a, stroke=5 * s))


def icon_scales(c, x, y, s, a=1.0, color='#ffffff'):
    c.drawLine(x, y - 50 * s, x, y + 44 * s, P(color, a, stroke=8 * s))
    c.drawLine(x - 50 * s, y - 34 * s, x + 50 * s, y - 34 * s, P(color, a, stroke=8 * s))
    for sx in (-1, 1):
        p = skia.Path()
        p.addArc(skia.Rect(x + sx * 50 * s - 26 * s, y - 20 * s, x + sx * 50 * s + 26 * s, y + 24 * s), 0, 180)
        c.drawPath(p, P(color, a))
    c.drawRect(skia.Rect(x - 30 * s, y + 40 * s, x + 30 * s, y + 50 * s), P(color, a))


def icon_clippers(c, x, y, s, a=1.0, color='#ffffff'):
    rrect(c, x - 24 * s, y - 40 * s, x + 24 * s, y + 50 * s, 16 * s, P(color, a))
    for k in range(5):
        c.drawLine(x - 20 * s + k * 10 * s, y - 40 * s, x - 20 * s + k * 10 * s, y - 56 * s, P(color, a, stroke=4 * s))


def icon_syringe(c, x, y, s, a=1.0, color='#ffffff'):
    c.save()
    c.translate(x, y)
    c.rotate(-40)
    rrect(c, -14 * s, -40 * s, 14 * s, 40 * s, 4 * s, P(color, a))
    c.drawLine(0, 40 * s, 0, 66 * s, P(color, a, stroke=4 * s))
    c.drawLine(0, -40 * s, 0, -60 * s, P(color, a, stroke=8 * s))
    c.drawLine(-16 * s, -60 * s, 16 * s, -60 * s, P(color, a, stroke=8 * s))
    c.restore()


def icon_shirt(c, x, y, s, a=1.0, color='#ffffff'):
    p = skia.Path()
    p.addPoly([(x - 20 * s, y - 46 * s), (x - 56 * s, y - 28 * s), (x - 44 * s, y), (x - 32 * s, y - 8 * s),
               (x - 32 * s, y + 48 * s), (x + 32 * s, y + 48 * s), (x + 32 * s, y - 8 * s), (x + 44 * s, y),
               (x + 56 * s, y - 28 * s), (x + 20 * s, y - 46 * s), (x, y - 36 * s)], True)
    c.drawPath(p, P(color, a))


def night_street(c, t):
    c.drawRect(skia.Rect(0, 0, W, 760), P(shader=lin(0, 0, 0, 760, ['#03050b', '#0c1324', '#182236'])))
    c.drawCircle(1500, 170, 30, P('#dfe6f0', 0.8))
    p = skia.Path()
    p.addPoly([(200, 760), (200, 420), (520, 260), (840, 420), (840, 760)], True)
    c.drawPath(p, P('#0d1018'))
    c.drawRect(skia.Rect(300, 480, 380, 560), P('#e8c07a', 0.5))
    c.drawRect(skia.Rect(0, 760, W, H), P(shader=lin(0, 760, 0, H, ['#111418', '#07080a'])))
    c.drawRect(skia.Rect(1700, 300, 1712, 780), P('#15171c'))
    c.drawCircle(1706, 296, 14, P('#fff2c8'))
    c.drawOval(skia.Rect(1500, 760, 1900, 840), P('#ffd98a', 0.12, blur=20))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1706, 300, 900, [('#ffd98a', 0.12), ('#000000', 0)])))


def mailbox(c, x, y, s=1.0, door=1.0, flag_up=False):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawRect(skia.Rect(-12, -10, 12, 260), P('#3a3226'))
    p = skia.Path()
    p.addRect(skia.Rect(-110, -120, 110, -10))
    p.addOval(skia.Rect(-110, -180, 110, -60))
    c.drawPath(p, P('#4a5060'))
    c.drawRect(skia.Rect(-110, -120, 110, -10), P('#4a5060'))
    c.drawOval(skia.Rect(-110, -180, 110, -60), P('#5a6070'))
    if door > 0:
        c.drawOval(skia.Rect(100 - 20 * door, -170, 120 + 40 * door, -20), P('#2a2e38'))
    c.drawRect(skia.Rect(-80, -150, -70, -80 if flag_up else -110), P(RED))
    c.restore()


def newspaper(c, x, y, s, st, circle=0.0, rot=-3):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    rrect(c, -420, -300, 420, 300, 4, P('#000000', 0.4, blur=14))
    rrect(c, -410, -290, 410, 290, 4, P('#e6dcc2'))
    text(c, 'DRAFT LOTTERY RESULTS', 0, -220, 64, 'anton', '#2a2418')
    c.drawLine(-380, -190, 380, -190, P('#2a2418', stroke=3))
    rnd = random.Random(9)
    for col_ in range(4):
        for r_ in range(14):
            x0 = -380 + col_ * 192
            yy = -160 + r_ * 30
            scribble(c, x0, yy, 80, 1.0, '#4a4234', 0.8, seed=col_ * 30 + r_, stroke=3)
            text(c, str(rnd.randint(42, 366)), x0 + 150, yy + 8, 22, 'black', '#4a4234', align='right')
    # Grandpa's line
    yy = -160 + 5 * 30
    x0 = -380 + 192
    c.drawRect(skia.Rect(x0 - 8, yy - 14, x0 + 172, yy + 14), P('#e6dcc2'))
    scribble(c, x0, yy, 80, 1.0, '#2a2418', 1.0, seed=77, stroke=4)
    text(c, '41', x0 + 150, yy + 9, 28, 'black', '#2a2418', align='right')
    if circle > 0:
        p = skia.Path()
        p.addArc(skia.Rect(x0 - 30, yy - 34, x0 + 200, yy + 30), -90, 360 * eout(circle))
        c.drawPath(p, P(RED, stroke=8))
    c.restore()


def letter_paper(c, x, y, s, rot, lines, st, sign=None, sign_k=1.0, seed=3):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    rrect(c, -330, -420, 330, 420, 6, P('#000000', 0.4, blur=16))
    rrect(c, -320, -410, 320, 410, 4, P('#f4f1e8'))
    for k in range(18):
        c.drawLine(-300, -340 + k * 42, 300, -340 + k * 42, P('#9fb4d8', 0.5, stroke=2))
    c.drawLine(-250, -410, -250, 410, P('#e0a0a0', 0.6, stroke=2))
    for i in range(lines):
        scribble(c, -230, -352 + i * 42, 480 - (i % 3) * 60, clamp(st * 2.2 - i * 0.25), INK, 0.9, seed=seed + i, stroke=4)
    if sign:
        k = clamp(sign_k)
        if k > 0:
            text(c, sign, -200, -352 + lines * 42 + 70, 56, 'bold', INK, k, align='left')
    c.restore()


def keys(c, x, y, s=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    c.drawCircle(0, 0, 40, P('#c9ccd6', stroke=8))
    for k, ang in enumerate((30, 70)):
        c.save()
        c.rotate(ang)
        rrect(c, 34, -14, 70, 14, 10, P('#d9b45a' if k else '#b9bec8'))
        c.drawRect(skia.Rect(70, -6, 170, 6), P('#d9b45a' if k else '#b9bec8'))
        for j in range(3):
            c.drawRect(skia.Rect(120 + j * 16, 6, 128 + j * 16, 18), P('#d9b45a' if k else '#b9bec8'))
        c.restore()
    c.restore()


def table_top(c, tint='#3a2a1e'):
    fill(c, tint)
    for y in range(0, H, 70):
        c.drawLine(0, y, W, y + 20, P('#000000', 0.12, stroke=3))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 460, 900, [('#ffd98a', 0.22), ('#000000', 0.55)], [0, 1])))


def flip_x(c, x, y, k):
    """scale around a vertical axis at x: k in [-1, 1]"""
    c.translate(x, y)
    c.scale(max(0.02, abs(k)), 1)
    c.translate(-x, -y)


# ======================= COLD OPEN =======================
def scene_open(C):
    def Machines(c, t, st):
        broadcast(c, t, st, zoom=1.02 + 0.03 * st)
        pill(c, '365 BIRTHDAYS', 960, 130, 50, accent=RED, a=eout(st / 0.3))
        grain(c, t)

    def Living(c, t, st):
        c.save()
        cam(c, 1100, 620, 1.05 + 0.03 * st)
        living(c, t)
        family_couch(c, t, st, gramps_pose=dict(POSE_SIT, rarm=70, rarm2=150))
        c.restore()
        tv_back(c, 300, 1100, 0.9, t)
        k = clamp((st - 0.6) / 1.2)
        rrect(c, 760, 110, 1160, 160, 12, P('#0b1020', 0.8 * clamp(st / 0.3)))
        text(c, 'VOL', 790, 148, 30, 'black', '#ffffff', clamp(st / 0.3), align='left')
        bar_h(c, 870, 122, 260, 26, 0.35 + 0.6 * k, RED, a=clamp(st / 0.3))
        grain(c, t)

    def Faces(c, t, st):
        c.save()
        cam(c, 990, 560, 1.55 + 0.08 * st)
        living(c, t, tv=1.4)
        family_couch(c, t, st)
        c.restore()
        vignette(c, 0.7)
        grain(c, t)

    def Rise(c, t, st):
        broadcast(c, t, st, rise=clamp(st / 1.6), zoom=1.0 + 0.04 * st)
        grain(c, t)

    def One(c, t, st):
        dark_card(c, '#2a0e10')
        k = back(st / 0.4)
        c.save()
        c.translate(960, 470)
        c.scale(k, k)
        ball(c, -260, 0, 150, YOUR_DAY)
        text(c, '→', -20, 40, 120, 'black', DIM)
        ball(c, 260, 0, 190, '1', col=RED, fg='#ffffff', ring=RED)
        c.restore()
        headline(c, 'YOUR BIRTHDAY. NUMBER 1.', 960, 800, 64, '#ffffff', clamp((st - 0.9) / 0.3), 'anton')
        fill(c, '#ffffff', 0.5 * (1 - clamp(st / 0.25)))
        grain(c, t)

    def Jar(c, t, st):
        sepia_begin(c)
        stage1969(c, t, st)
        c.restore()
        jar1969(c, 760, 520, 1.15, st, lift=clamp((st - 0.4) / 1.2))
        text(c, '1969', 1480, 820, 120, 'anton', '#f0e0c0', eout(st / 0.4))
        old_film(c, t)

    def Clock(c, t, st):
        dark_card(c, '#14202e')
        k = clamp(st / 0.6)
        r = 230
        c.drawCircle(960, 470, r, P('#1b1e26', stroke=26))
        p = skia.Path()
        p.addArc(skia.Rect(960 - r, 470 - r, 960 + r, 470 + r), -90, 360 * (1 - 0.02 * st) * k)
        c.drawPath(p, P(RED, stroke=26, cap='butt'))
        text(c, '193', 960, 520, 190, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        text(c, 'DAYS', 960, 590, 50, 'black', DIM, eout(st / 0.4))
        grain(c, t)

    def Line(c, t, st):
        fill(c, '#0a0c12')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(700, 300, 1100, [('#2a3550', 0.7), ('#0a0c12', 0)])))
        c.drawRect(skia.Rect(0, 780, W, H), P('#11141a'))
        rnd = random.Random(4)
        for i in range(9, 0, -1):
            x = 520 + i * 150 + 20 * st
            h = 330 - i * 18
            other(c, x, 820 - i * 14, h, body=mix('#3a3f4c', '#565b68', rnd.random()), alpha=clamp(1.2 - i * 0.08))
        you(c, 470 + 20 * st, 830, 360)
        c.drawCircle(470 + 20 * st, 830 - 360 - 60, 40, P(RED))
        text(c, '#1', 470 + 20 * st, 830 - 360 - 44, 44, 'anton', '#ffffff')
        headline(c, 'FIRST DRAFTEES REPORT', 1200, 220, 70, '#ffffff', eout(st / 0.4))
        vignette(c, 0.5)
        grain(c, t)

    def Title(c, t, st):
        c.save()
        cam(c, 960, 520, 1.0 + 0.03 * st)
        living(c, t, tv=1.2)
        family_couch(c, t, st)
        c.restore()
        fill(c, '#050507', 0.74)
        a1 = eout(st / 0.5)
        text(c, 'WHAT IF YOU WERE', 960, 360 + (1 - a1) * 30, 92, 'black', '#ffffff', a1, shadow=0.4)
        sc = lerp(1.25, 1.0, eout((st - 0.25) / 0.45))
        a2 = clamp((st - 0.25) / 0.25)
        c.save()
        c.translate(960, 600)
        c.scale(sc, sc)
        text(c, 'DRAFTED?', 0, 0, 250, 'anton', RED, a2, shadow=0.6)
        c.restore()
        for i, lab in enumerate(['LOTTERY NIGHT', 'DAY 160', 'DAY 193', 'DAY 923']):
            on = st > 0.9 + i * 0.25
            text(c, lab, 960 - 1.5 * 330 + i * 330, 780, 46, 'anton', RED if on else '#ffffff', 1.0 if on else 0.25)

    shots = [(0, Machines), (C.cut(1), Living), (C.cut(2), Faces), (C.cut(3), Rise), (C.cut(4), One), (C.cut(5), Jar),
             (C.cut(6), Clock), (C.cut(7), Line), (C.cut(8), Title)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C1: LOTTERY NIGHT =======================
def scene_c1(C):
    def Lease(c, t, st):
        table_top(c)
        c.save()
        cam(c, 960, 480, 1.0 + 0.04 * st)
        doc(c, 900, 470, 760, 640, 'RESIDENTIAL LEASE', [('TENANT:', '~'), ('TENANT:', '~'), ('RENT:', 'SPLIT 50/50'), ('MOVE-IN:', 'NEXT MONTH')],
            rot=-3, k_rows=clamp(st / 1.5))
        keys(c, 1440, 600, 1.2, rot=20 + 5 * st)
        c.restore()
        pill(c, 'FIRST APARTMENT', 960, 860, 44, accent=RED, a=clamp((st - 0.8) / 0.3))
        grain(c, t)

    def Couch(c, t, st):
        c.save()
        cam(c, 1100, 620, 1.04 + 0.03 * st)
        living(c, t)
        family_couch(c, t, st, jay_pose=dict(POSE_SIT, rarm=70 + 20 * math.sin(st * 3), rarm2=150))
        c.restore()
        tv_back(c, 300, 1100, 0.9, t)
        pill(c, 'JAY', 1090 * 1.0 + 4, 330, 46, accent=RED, a=clamp((st - 0.3) / 0.3))
        grain(c, t)

    def Since(c, t, st):
        big_number(c, st, '1973', 'THE LAST YEAR ANYONE WAS DRAFTED', sub2='SELECTIVE SERVICE SYSTEM', y=560)
        grain(c, t)

    def Law(c, t, st):
        dark_card(c, '#14202e')
        k = eout(st / 0.5)
        doc(c, 960, 470 + (1 - k) * 80, 900, 560, 'MILITARY SELECTIVE SERVICE ACT', [('AMENDED:', 'AUTHORITY TO INDUCT'), ('VOTE:', 'PASSED'), ('PRESIDENT:', '~')],
            sub='WHAT IF CONGRESS BROUGHT THE DRAFT BACK?', k_rows=clamp((st - 0.3) / 1.2))
        stamp_on(c, 'SIGNED', 1260, 640, st, 2.0, 100, rot=-10)
        pill(c, 'A WHAT-IF: THERE IS NO DRAFT TODAY', 960, 860, 36, accent=RED, a=clamp((st - 0.5) / 0.3))
        grain(c, t)

    def Machines(c, t, st):
        broadcast(c, t, st, zoom=1.0 + 0.04 * st)
        grain(c, t)

    def Ages(c, t, st):
        dark_card(c, '#14202e')
        headline(c, 'ORDER OF CALL', 960, 260, 80, '#ffffff', eout(st / 0.3))
        tag_tiles(c, st, ['AGE 20', '21', '22', '23', '24', '25', '19', '18'], y=470, active=0, sp=200, w=180)
        k = back((st - 1.0) / 0.35)
        if k > 0:
            c.save()
            c.translate(260, 640)
            c.scale(k, k)
            pill(c, 'YOU + JAY', 0, 0, 44, bg=RED)
            c.restore()
        label_src(c, 'SELECTIVE SERVICE SYSTEM: MEN TURNING 20 THAT YEAR ARE CALLED FIRST', y=780, a=clamp((st - 0.6) / 0.4))
        grain(c, t)

    def Balls(c, t, st):
        two_balls(c, st)
        grain(c, t)

    def JayCU(c, t, st):
        c.save()
        cam(c, 990, 560, 1.5 + 0.05 * st)
        living(c, t, tv=1.3)
        laugh = max(0, 1 - st / 1.2)
        jay(c, 1090 + 20 * clamp((st - 1.2) / 0.6), 790 - 8 * abs(math.sin(st * 14)) * laugh, 330, pose=POSE_SIT, rot=8 * clamp((st - 1.2) / 0.6))
        you(c, 880, 790, 330, pose=POSE_SIT)
        c.restore()
        vignette(c, 0.65)
        grain(c, t)

    def Write(c, t, st):
        table_top(c, '#2a2018')
        envelope(c, 940, 480, 1.5, rot=-4, official=False, sepia=True)
        k = clamp((st - 0.2) / 1.8)
        c.save()
        c.translate(940, 480)
        c.rotate(-4)
        c.scale(1.5, 1.5)
        scribble(c, -150, 10, 300, k, INK, 1.0, seed=5, stroke=4)
        scribble(c, -110, 50, 220, clamp(k * 2 - 1), INK, 1.0, seed=6, stroke=4)
        c.restore()
        px = 940 - 220 + 440 * k
        pen(c, px, 520 + 10 * math.sin(st * 20), rot=-30)
        grain(c, t)

    def Hand(c, t, st):
        c.save()
        cam(c, 960, 600, 1.15 + 0.03 * st)
        living(c, t, tv=0.6, lamp=1.4)
        k = eout(st / 1.0)
        gramps(c, 1110, 860, 400, pose=dict(rarm=lerp(-6, 80, k), rarm2=lerp(-2, 100, k)), flip=True)
        you(c, 780, 860, 400, pose=dict(rarm=lerp(-8, 70, k), rarm2=lerp(-2, 100, k)))
        envelope(c, lerp(1060, 950, k), lerp(720, 640, k), 0.18, rot=-8, official=False, sepia=True)
        c.restore()
        vignette(c, 0.55)
        grain(c, t)

    def WhenNotIf(c, t, st):
        table_top(c, '#2a2018')
        c.save()
        cam(c, 960, 480, 1.0 + 0.05 * st)
        envelope(c, 960, 480, 1.7, rot=3, official=False, sepia=True, note='OPEN WHEN YOU COME HOME')
        c.restore()
        grain(c, t)

    shots = [(0, Lease), (C.cut(1), Couch), (C.cut(2), Since), (C.cut(3), Law), (C.cut(4), Machines), (C.cut(5), Ages),
             (C.cut(6), Balls), (C.cut(7), JayCU), (C.cut(8), Write), (C.cut(9), Hand), (C.cut(10), WhenNotIf)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C2: DAY 1 - THE GLASS JAR =======================
def scene_c2(C):
    def Trending(c, t, st):
        dark_card(c, '#101a2e')
        phone_trending(c, st, t, 960, 440, 1.25)
        hand_with_phone(c, 960, 640, 0.9)
        grain(c, t)

    def Thousands(c, t, st):
        dark_card(c, '#22141a')
        n = 13 * 4
        for i in range(n):
            k = clamp((st - i * 0.012) / 0.2)
            x = 360 + (i % 13) * 100
            y = 380 + (i // 13) * 115
            hot = st > 1.4
            person_icon(c, x, y, 3.0, RED if hot else '#c9cdd6', k)
        headline(c, 'BORN ON MARCH 9, TURNING 20', 960, 230, 56, '#ffffff', eout(st / 0.4), 'black')
        if st > 1.4:
            headline(c, 'ALL OF THEM: NUMBER 1', 960, 860, 60, RED, clamp((st - 1.4) / 0.3))
        grain(c, t)

    def Registry(c, t, st):
        dark_card(c, '#14202e')
        rrect(c, 360, 170, 1560, 800, 16, P('#0e1420'))
        text(c, 'SELECTIVE SERVICE REGISTRY', 400, 240, 44, 'anton', '#ffffff', align='left')
        for i in range(8):
            y = 300 + i * 60 - (st * 40) % 60
            if y < 270 or y > 760:
                continue
            c.drawRect(skia.Rect(400, y, 400 + 260 + (i * 37) % 200, y + 18), P('#4a5266'))
            c.drawRect(skia.Rect(900, y, 1040, y + 18), P('#4a5266'))
            text(c, 'REGISTERED ✓', 1180, y + 20, 30, 'black', GREEN, align='left')
        pill(c, 'AUTOMATIC SINCE DEC 2026', 960, 870, 40, bg=RED, a=clamp((st - 0.4) / 0.3))
        grain(c, t)

    def Shop(c, t, st):
        c.save()
        cam(c, 900, 560, 1.05 + 0.03 * st)
        draw_img(c, shop_bg(), 0, 0)
        you(c, 700, 860, 330, pose=dict(rarm=170, rarm2=175, larm=-150, larm2=-170))
        reach = eout((st - 0.8) / 0.6)
        other(c, 1080, 860, 340, body='#3a4a5a', pose=dict(rarm=lerp(-8, 140, reach), rarm2=lerp(-2, 150, reach)), flip=True)
        if st < 1.5:
            for k in range(3):
                ph = (st * 1.3 + k / 3) % 1.0
                p = skia.Path()
                p.addArc(skia.Rect(905 - 40 - ph * 90, 290 - 40 - ph * 90, 905 + 40 + ph * 90, 290 + 40 + ph * 90), -40, 80)
                c.drawPath(p, P('#ffffff', (1 - ph) * 0.7, stroke=5))
        c.restore()
        vignette(c, 0.45)
        grain(c, t)

    def Kitchen(c, t, st):
        c.save()
        cam(c, 960, 620, 1.05 + 0.03 * st)
        kitchen(c, t)
        gramps(c, 760, 850, 320, pose=dict(POSE_SIT, rarm=60, rarm2=100))
        you(c, 1160, 850, 320, pose=POSE_SIT, flip=True)
        kitchen_table(c, 620, 1300, 700)
        rrect(c, 860, 680, 1060, 704, 2, P('#e6dcc2'))
        c.restore()
        grain(c, t)

    def Jar(c, t, st):
        sepia_begin(c)
        c.save()
        cam(c, 760, 500, 1.1 + 0.05 * st)
        stage1969(c, t, st)
        c.restore()
        c.restore()
        c.save()
        cam(c, 760, 500, 1.1 + 0.05 * st)
        jar1969(c, 760, 520, 1.15, st, lift=clamp((st - 0.6) / 1.4))
        c.restore()
        old_film(c, t)
        pill(c, '1969', 400, 200, 60, a=eout(st / 0.3))

    def Clipping(c, t, st):
        sepia_begin(c)
        fill(c, '#3a3024')
        c.restore()
        c.save()
        cam(c, 960, 500, 1.0 + 0.06 * st)
        newspaper(c, 960, 480, 1.05, st, circle=clamp((st - 0.6) / 0.6))
        c.restore()
        vignette(c, 0.55)
        grain(c, t)

    def Guess(c, t, st):
        guess_card(c, st, 'IN 1969, HOW FAR DOWN', 'THE LIST DID THEY CALL?')
        t8 = C.L(8) - C.L(7)
        if st > t8:
            k = back((st - t8) / 0.35)
            c.save()
            c.translate(1460, 560)
            c.rotate(-6)
            c.scale(k, k)
            pill(c, 'FURTHER THAN YOU THINK', 0, 0, 46, bg=RED)
            c.restore()
        grain(c, t)

    def Calendar(c, t, st):
        dark_card(c, '#22141a')
        n_on = int(195 * eout(st / 2.0))
        cols = 31
        for i in range(366):
            x = 400 + (i % cols) * 36
            y = 330 + (i // cols) * 36
            on = i < n_on
            rrect(c, x, y, x + 28, y + 28, 5, P(RED if on else '#262a33'))
        text(c, str(max(1, n_on)), 960, 250, 150, 'anton', '#ffffff', 1, shadow=0.5)
        label_src(c, 'HIGHEST LOTTERY NUMBER CALLED, 1970 DRAFT: 195 OF 366 BIRTHDAYS (SELECTIVE SERVICE SYSTEM)', y=820)
        grain(c, t)

    def Mailbox(c, t, st):
        c.save()
        cam(c, 1100, 600, 1.05 + 0.05 * st)
        night_street(c, t)
        mailbox(c, 1150, 600, 1.4, door=1.0)
        you(c, 900, 860, 360, pose=dict(rarm=70, rarm2=90), flip=False)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    shots = [(0, Trending), (C.cut(1), Thousands), (C.cut(2), Registry), (C.cut(3), Shop), (C.cut(4), Kitchen),
             (C.cut(5), Jar), (C.cut(6), Clipping), (C.cut(7), Guess), (C.cut(9), Calendar), (C.cut(10), Mailbox)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C3: DAY 160 - THE LETTER =======================
CLAIM_ROWS = [('NAME:', '~'), ('DEPENDENT:', '~'), ('RELATIONSHIP:', '~'), ('CARE YOU PROVIDE:', '~'), ('SIGNATURE:', '')]


def scene_c3(C):
    def Arrive(c, t, st):
        c.save()
        cam(c, 960, 600, 1.04 + 0.03 * st)
        kitchen(c, t)
        gramps(c, 700, 850, 320, pose=dict(POSE_SIT, rarm=50, rarm2=60))
        kitchen_table(c, 620, 1300, 700)
        envelope(c, 960, 680, 0.32, rot=-6)
        c.drawCircle(960, 680, 120, P('#fff1c6', 0.12, blur=30))
        you(c, lerp(1700, 1420, eout(st / 1.6)), 860, 360, pose=pose_walk(st, 1.3, 1 - clamp(st / 1.6)), flip=True)
        c.restore()
        grain(c, t)

    def Days(c, t, st):
        dark_card(c, '#14202e')
        d = int(round(lerp(1, 160, eout(st / 1.6))))
        rrect(c, 760, 260, 1160, 680, 20, P('#eef0f3'))
        rrect(c, 760, 260, 1160, 360, 20, P(RED))
        c.drawRect(skia.Rect(760, 330, 1160, 360), P(RED))
        text(c, 'DAY', 960, 335, 60, 'anton', '#ffffff')
        text(c, str(d), 960, 600, 220, 'anton', '#14161c')
        for k in range(3):
            ph = (st * 2.5 + k / 3) % 1.0
            if st < 1.6:
                c.save()
                c.translate(960, 260)
                c.rotate(-ph * 70)
                rrect(c, -200, 0, 200, 60 * (1 - ph), 4, P('#d9dce2', 1 - ph))
                c.restore()
        grain(c, t)

    def Stare(c, t, st):
        c.save()
        cam(c, 820, 620, 1.45 + 0.06 * st)
        kitchen(c, t)
        gramps(c, 700, 850, 320, pose=dict(POSE_SIT, rarm=50, rarm2=60))
        kitchen_table(c, 620, 1300, 700)
        envelope(c, 960, 680, 0.32, rot=-6)
        c.restore()
        vignette(c, 0.7)
        grain(c, t)

    def Mail(c, t, st):
        dark_card(c, '#14202e')
        for i in range(8):
            x = 1500 - i * 300 + st * 120
            k = 1.0 if i else 1.15
            envelope(c, x, 470, 0.55 * k, rot=0, official=True)
            pill(c, '#%d' % (i + 1), x, 340, 44, bg=RED if i == 0 else '#15171d')
        label_src(c, 'INDUCTION NOTICES GO OUT BY MAIL IN LOTTERY ORDER (SELECTIVE SERVICE SYSTEM)', y=760, a=clamp((st - 0.4) / 0.4))
        grain(c, t)

    def Order(c, t, st):
        table_top(c, '#2a2018')
        k = eout(st / 0.5)
        c.save()
        cam(c, 960, 480, 1.0 + 0.04 * st)
        doc(c, 960, 470 + (1 - k) * 80, 980, 720, 'ORDER TO REPORT FOR INDUCTION',
            [('LOTTERY NUMBER:', '!1'), ('REPORT TO:', 'MILITARY ENTRANCE PROCESSING STATION'), ('REPORT DATE:', '!DAY 193'),
             ('CLAIMS:', 'FILE BEFORE YOUR REPORT DATE')], sub='SELECTIVE SERVICE SYSTEM', k_rows=clamp((st - 0.2) / 1.2))
        c.restore()
        grain(c, t)

    def Three(c, t, st):
        dark_card(c, '#14202e')
        headline(c, 'THREE TESTS', 960, 230, 80, '#ffffff', eout(st / 0.3))
        icon_tile(c, st, 0.2, 560, 520, icon_cross, 'PHYSICAL', 1.0)
        icon_tile(c, st, 0.6, 960, 520, icon_paper, 'MENTAL', 1.0)
        icon_tile(c, st, 1.0, 1360, 520, icon_scales, 'MORAL', 1.0)
        grain(c, t)

    def Army(c, t, st):
        dark_card(c, '#1a2014')
        k = eout((st - 0.4) / 0.8)
        you(c, 700, 820, 440, alpha=1 - 0.6 * k)
        text(c, '→', 960, 560, 140, 'black', DIM, clamp(st / 0.3))
        you(c, 1220, 820, 440, uniform=True, alpha=k)
        pill(c, 'U.S. ARMY', 1220, 300, 50, bg=ARMY, a=k)
        grain(c, t)

    def Claim(c, t, st):
        dark_card(c, '#14202e')
        k = eout(st / 0.5)
        doc(c, 960, 480 + (1 - k) * 80, 980, 680, 'CLAIM FOR CLASSIFICATION', [('[  ]', 'CONSCIENTIOUS OBJECTOR'), ('[  ]', 'HARDSHIP TO A DEPENDENT'),
            ('[  ]', 'MINISTER OR MINISTRY STUDENT')], sub='DECIDED BY YOUR LOCAL BOARD', k_rows=clamp((st - 0.2) / 1.2))
        grain(c, t)

    def Drive(c, t, st):
        road_bg(c, t, 'day', speed=260)
        car_side(c, 900, 900, 1.25, t, driver=GRAY, passenger='#d8d8d4')
        pill(c, 'EVERY APPOINTMENT', 960, 160, 48, accent=RED, a=clamp((st - 0.3) / 0.3))
        grain(c, t)

    def Dependents(c, t, st):
        dark_card(c, '#14202e')
        headline(c, 'HARDSHIP: WHO COUNTS AS A DEPENDENT', 960, 210, 60, '#ffffff', eout(st / 0.3))
        items = ['WIFE', 'CHILD', 'PARENT', 'GRANDPARENT', 'BROTHER', 'SISTER']
        for i, it in enumerate(items):
            k = back((st - 0.2 - i * 0.12) / 0.3)
            if k <= 0:
                continue
            x = 500 + (i % 3) * 460
            y = 380 + (i // 3) * 170
            c.save()
            c.translate(x, y)
            c.scale(k, k)
            hot = it == 'GRANDPARENT' and st > 1.2
            rrect(c, -200, -60, 200, 60, 20, P(RED if hot else '#15171d'))
            rrect(c, -200, -60, 200, 60, 20, P('#3a3e48', stroke=3))
            text(c, it + (' ✓' if hot else ''), 0, 18, fit(it + ' ✓', 50, 360), 'anton', '#ffffff')
            c.restore()
        label_src(c, 'HARDSHIP INCLUDES LOSING YOUR PERSONAL CARE OR COMPANIONSHIP (32 CFR 1642.1)', y=780, a=clamp((st - 0.8) / 0.4))
        grain(c, t)

    def Form(c, t, st):
        table_top(c, '#241a14')
        c.save()
        cam(c, 960, 520, 1.0 + 0.05 * st)
        doc(c, 960, 470, 900, 720, 'CLAIM: HARDSHIP TO A DEPENDENT', CLAIM_ROWS, k_rows=clamp(st / 1.6))
        c.restore()
        pen(c, 1240 + 30 * math.sin(st * 2), 700 + 10 * math.sin(st * 3), rot=-30)
        grain(c, t)

    shots = [(0, Arrive), (C.cut(1), Days), (C.cut(2), Stare), (C.cut(3), Mail), (C.cut(4), Order), (C.cut(5), Three),
             (C.cut(6), Army), (C.cut(7), Claim), (C.cut(8), Drive), (C.cut(9), Dependents), (C.cut(10), Form)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C4: DAY 171 - THE CHOICE =======================
def scene_c4(C):
    def FormCU(c, t, st):
        table_top(c, '#241a14')
        c.save()
        cam(c, 960, 560, 1.02 + 0.05 * st)
        doc(c, 960, 520, 900, 720, 'CLAIM: HARDSHIP TO A DEPENDENT', CLAIM_ROWS)
        a = 0.5 + 0.5 * math.sin(st * 5)
        yy = 520 - 360 + 190 + 4 * ((720 - 230) / 5)
        rrect(c, 680, yy - 40, 1390, yy + 20, 10, P(RED, a, stroke=5))
        c.restore()
        pen(c, 1300, yy + 60, rot=-30, s=1.3)
        grain(c, t)

    def Board(c, t, st):
        c.save()
        cam(c, 960, 560, 1.03 + 0.03 * st)
        fill(c, '#2a2a2e')
        c.drawRect(skia.Rect(0, 0, W, 760), P(shader=lin(0, 0, 0, 760, ['#3a3d44', '#4a4d54'])))
        c.drawRect(skia.Rect(0, 760, W, H), P('#2a2622'))
        for i, (x, body) in enumerate(((660, '#6a5a4a'), (960, '#4a5a6a'), (1260, '#5a6a4a'))):
            other(c, x, 800, 340, pose=dict(POSE_SIT, rarm=60, rarm2=100), body=body, hair='gramps' if i == 1 else None)
        rrect(c, 420, 640, 1500, 680, 6, P('#5a4030'))
        c.drawRect(skia.Rect(440, 680, 1480, 800), P('#4a3426'))
        rrect(c, 820, 690, 1100, 750, 6, P('#e6dcc2'))
        text(c, 'LOCAL BOARD', 960, 736, 38, 'anton', '#2a2418')
        c.restore()
        pill(c, 'VOLUNTEERS FROM YOUR COMMUNITY', 960, 880, 38, accent=RED, a=clamp((st - 0.6) / 0.3))
        grain(c, t)

    def CO(c, t, st):
        dark_card(c, '#14202e')
        k = eout(st / 0.4)
        headline(c, 'CONSCIENTIOUS OBJECTOR', 960, 420, 120, '#ffffff', k)
        headline(c, 'OPPOSED TO PARTICIPATION IN WAR IN ANY FORM', 960, 520, 46, RED, clamp((st - 0.5) / 0.4), 'black')
        label_src(c, 'SELECTIVE SERVICE SYSTEM, ALTERNATIVE SERVICE PROGRAM', y=620, a=clamp((st - 0.8) / 0.4))
        grain(c, t)

    def Service(c, t, st):
        dark_card(c, '#14202e')
        headline(c, '24 MONTHS OF CIVILIAN WORK', 960, 230, 80, '#ffffff', eout(st / 0.3))
        icon_tile(c, st, 0.3, 560, 520, icon_cross, 'HOSPITALS', 1.0)
        icon_tile(c, st, 0.7, 960, 520, icon_school, 'SCHOOLS', 1.0)
        icon_tile(c, st, 1.1, 1360, 520, icon_farm, 'FARMS', 1.0)
        grain(c, t)

    def Doorway(c, t, st):
        c.save()
        cam(c, 1300, 600, 1.1 + 0.04 * st)
        living(c, t, tv=1.0)
        gramps(c, 1570, 790, 330, pose=dict(POSE_SIT, rarm=50, rarm2=120))
        c.restore()
        c.drawRect(skia.Rect(0, 0, 520, H), P('#0a0908'))
        c.drawRect(skia.Rect(1820, 0, W, H), P('#0a0908'))
        c.drawRect(skia.Rect(0, 0, W, 70), P('#0a0908'))
        you(c, 420, 1150, 700, pose=dict(rarm=50, rarm2=90), back=True)
        rrect(c, 640, 640, 760, 790, 4, P(PAPER))
        for k in range(4):
            c.drawLine(656, 670 + k * 26, 744, 670 + k * 26, P('#7a7f88', stroke=3))
        grain(c, t)

    def Angry(c, t, st):
        c.save()
        cam(c, 960, 620, 1.06 + 0.03 * st)
        kitchen(c, t)
        kitchen_table(c, 620, 1300, 700)
        you(c, 1160, 850, 320, pose=POSE_SIT, flip=True)
        sh = math.sin(st * 30) * 3
        gramps(c, 760 + sh, 870, 380, pose=dict(rarm=80, rarm2=120, larm=-30, larm2=-60))
        rrect(c, 840 + sh, 500, 960 + sh, 600, 4, P(PAPER))
        c.restore()
        grain(c, t)

    def Dare(c, t, st):
        c.save()
        cam(c, 780, 500, 1.7 + 0.08 * st)
        kitchen(c, t)
        gramps(c, 760, 870, 380, pose=dict(rarm=100, rarm2=95))
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(900, 400, 900, [(RED, 0.12), (RED, 0)])))
        vignette(c, 0.75)
        grain(c, t)

    def JayIn(c, t, st):
        c.save()
        cam(c, 960, 620, 1.08 + 0.03 * st)
        kitchen(c, t)
        kitchen_table(c, 620, 1300, 700)
        gramps(c, 760, 870, 380, pose=dict(rarm=10, rarm2=4))
        k = eout(st / 1.2)
        jx = lerp(1850, 1440, k)
        jay(c, jx, 870, 390, pose=dict(pose_walk(st, 1.3, 1 - k), rarm=20, rarm2=10))
        rrect(c, jx + 30, 740, jx + 170, 820, 20, P('#2a3a3e'))
        c.drawLine(jx + 60, 740, jx + 34, 660, P('#1a2224', stroke=6))
        c.restore()
        pill(c, 'JAY', jx * 1.0 - 20, 360, 44, accent=RED, a=clamp((st - 0.6) / 0.3))
        grain(c, t)

    def JayOdds(c, t, st):
        dark_card(c, '#14202e')
        ball(c, 400, 470, 130, '358')
        text(c, 'JAY', 400, 680, 60, 'anton', '#ffffff')
        x0, x1 = 640, 1700
        y = 480
        bar_h(c, x0, y - 20, x1 - x0, 40, 0, RED)
        cut = x0 + (x1 - x0) * 195 / 366
        rrect(c, x0, y - 20, x0 + (cut - x0) * eout(st / 0.8), y + 20, 20, P(RED))
        c.drawLine(cut, y - 60, cut, y + 60, P('#ffffff', stroke=4))
        text(c, '1970 CUTOFF: 195', cut, y - 80, 34, 'black', '#ffffff')
        jx = x0 + (x1 - x0) * 358 / 366
        c.drawCircle(jx, y, 26, P('#f2f2f2'))
        text(c, '358', jx, y + 80, 40, 'anton', '#ffffff')
        text(c, '1', x0, y + 80, 40, 'anton', RED)
        headline(c, 'PROBABLY NEVER CALLED', 1170, 720, 60, '#ffffff', clamp((st - 0.6) / 0.3))
        grain(c, t)

    def Choice(c, t, st):
        dark_card(c, '#22141a')
        headline(c, 'WHAT DO YOU DO?', 960, 220, 90, '#ffffff', eout(st / 0.3))
        choice_cards(c, st, ['SIGN', "DON'T SIGN"], ['MAYBE YOU STAY HOME', 'YOU REPORT ON DAY 193'], y=560)
        grain(c, t)

    def PenDown(c, t, st):
        table_top(c, '#241a14')
        c.save()
        cam(c, 960, 560, 1.05 + 0.04 * st)
        doc(c, 960, 470, 900, 720, 'CLAIM: HARDSHIP TO A DEPENDENT', CLAIM_ROWS)
        k = eout(st / 0.8)
        pen(c, lerp(1300, 1250, k), lerp(760, 800, k), rot=lerp(-30, -95, k), s=1.4)
        c.restore()
        grain(c, t)

    shots = [(0, FormCU), (C.cut(1), Board), (C.cut(2), CO), (C.cut(3), Service), (C.cut(4), Doorway), (C.cut(5), Angry),
             (C.cut(6), Dare), (C.cut(7), JayIn), (C.cut(8), JayOdds), (C.cut(9), Choice), (C.cut(10), PenDown)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C5: DAY 193 - THE OATH =======================
def scene_c5(C):
    def Bus(c, t, st):
        road_bg(c, t, 'night', speed=420)
        bus_side(c, 960, 900, 1.2, t)
        pill(c, '4:00 AM', 960, 170, 50, accent=RED, a=clamp((st - 0.3) / 0.3))
        vignette(c, 0.5)
        grain(c, t)

    def Curb(c, t, st):
        c.save()
        cam(c, 960, 600, 1.03 + 0.03 * st)
        night_street(c, t)
        bus_side(c, 1300, 790, 0.7, t)
        car_side(c, 420, 880, 0.7, t, moving=False, color='#4a5a6a')
        jay(c, 700, 880, 330, pose=dict(rarm=30, rarm2=20))
        gramps(c, 860, 880, 320, cane=True)
        you(c, 1040, 880, 340, pose=dict(rarm=10, rarm2=4))
        rrect(c, 1060, 760, 1180, 830, 20, P('#2a3020'))
        c.restore()
        vignette(c, 0.55)
        grain(c, t)

    def Tests(c, t, st):
        meps(c, t)
        fill(c, '#0a0c12', 0.55)
        for i, (fn, lab) in enumerate(((icon_ear, 'HEARING'), (icon_eye, 'VISION'), (icon_drop, 'BLOOD'), (icon_cup, 'DRUG TEST'))):
            icon_tile(c, st, 0.15 + i * 0.4, 420 + i * 360, 520, fn, lab, 1.0, checked=st > 0.6 + i * 0.4)
        grain(c, t)

    def LineUp(c, t, st):
        c.save()
        cam(c, 900, 560, 1.05 + 0.03 * st)
        meps(c, t)
        rnd = random.Random(7)
        for i in range(7):
            x = 1700 - i * 190 + 12 * st
            if i == 3:
                you(c, x, 880, 360, pose=POSE_HOLD)
                rrect(c, x + 30, 680, x + 110, 760, 4, P('#e6dcc2'))
                text(c, '#1', x + 70, 732, 34, 'anton', RED)
            else:
                other(c, x, 880, 350 + rnd.uniform(-20, 20), body=mix('#4a5060', '#7a7f8a', rnd.random()))
        c.restore()
        grain(c, t)

    def Grid77(c, t, st):
        dark_card(c, '#14202e')
        on = set(range(77, 100))
        icon_grid(c, st, 100, 20, 295, 450, 70, 2.3, on=on, on_color='#ffffff', base='#7a2a2a', delay=0.008, spy=88)
        text(c, '77%', 520, 330, 150, 'anton', RED, eout(st / 0.4), shadow=0.5)
        headline(c, "CAN'T JOIN WITHOUT A WAIVER", 960, 310, 48, '#ffffff', clamp((st - 0.3) / 0.3), 'black', maxw=560)
        label_src(c, 'AMERICANS AGED 17-24, PENTAGON 2020 QUALIFIED MILITARY AVAILABLE STUDY (VIA MOAA)', y=868, a=clamp((st - 0.6) / 0.4))
        grain(c, t)

    def Pass(c, t, st):
        c.save()
        cam(c, 960, 560, 1.06 + 0.03 * st)
        meps(c, t)
        you(c, 700, 880, 420)
        c.restore()
        for i, lab in enumerate(['HEARING ✓', 'VISION ✓', 'MEDICAL ✓', 'LAB ✓']):
            k = back((st - 0.2 - i * 0.3) / 0.3)
            if k > 0:
                c.save()
                c.translate(1300, 380 + i * 110)
                c.scale(k, k)
                pill(c, lab, 0, 0, 50, bg='#15171d', accent=GREEN)
                c.restore()
        grain(c, t)

    def Oath(c, t, st):
        oath_room(c, t, st, arms=clamp((st - 0.6) / 1.0), cam_z=1.03 + 0.04 * st)
        grain(c, t)

    def Date1973(c, t, st):
        sepia_begin(c)
        fill(c, '#3a3024')
        rrect(c, 700, 200, 1220, 800, 12, P('#e6dcc2'))
        rrect(c, 700, 200, 1220, 330, 12, P('#7a2a22'))
        c.drawRect(skia.Rect(700, 300, 1220, 330), P('#7a2a22'))
        text(c, 'JUNE', 960, 300, 90, 'anton', '#ffffff')
        text(c, '30', 960, 640, 300, 'anton', '#2a2418')
        text(c, '1973', 960, 750, 80, 'anton', '#4a4234')
        c.restore()
        old_film(c, t)
        headline(c, 'THE LAST DRAFTEE', 960, 140, 70, '#ffffff', eout(st / 0.3))

    def Since(c, t, st):
        dark_card(c, '#14202e')
        k = eout(st / 1.2)
        c.drawLine(300, 520, 300 + 1320 * k, 520, P('#3a3f4c', stroke=10))
        c.drawCircle(300, 520, 26, P('#c9cdd6'))
        text(c, '1973', 300, 600, 60, 'anton', '#c9cdd6')
        text(c, 'LAST DRAFTEE', 300, 450, 34, 'black', DIM)
        text(c, 'NO ONE DRAFTED', 960, 480, 40, 'black', DIM, clamp((st - 0.6) / 0.4))
        if k > 0.95:
            kk = back((st - 1.2) / 0.35)
            c.save()
            c.translate(1620, 520)
            c.scale(kk, kk)
            c.drawCircle(0, 0, 44, P(RED))
            text(c, 'YOU', 0, 110, 70, 'anton', RED)
            c.restore()
        grain(c, t)

    def Ominous(c, t, st):
        fill(c, '#050507')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 480, 700, [('#2a0e10', 0.9 * clamp(st / 1.5)), ('#050507', 0)])))
        envelope(c, 960, 480, 1.3 + 0.05 * st, rot=-3, official=False, a=0.25 + 0.5 * clamp(st / 1.5))
        text(c, '?', 960, 560, 260, 'anton', RED, clamp((st - 0.8) / 0.5))
        grain(c, t)

    def Bag(c, t, st):
        dark_card(c, '#101a2e')
        k = eout(st / 0.7)
        c.save()
        c.translate(960, lerp(260, 520, k))
        c.scale(0.7, 0.7)
        rrect(c, -150, -300, 150, 300, 36, P('#0b0c10'))
        rrect(c, -138, -288, 138, 288, 28, P('#151a26'))
        c.restore()
        rrect(c, 700, 380, 1220, 860, 20, P('#cfe3f0', 0.25))
        rrect(c, 700, 380, 1220, 860, 20, P('#e8f2f8', 0.6, stroke=5))
        c.drawRect(skia.Rect(700, 380, 1220, 400), P('#3a6bff', 0.6))
        rrect(c, 780, 760, 1140, 830, 6, P('#ffffff', 0.85))
        text(c, 'RECRUIT #1', 960, 810, 40, 'black', '#14161c')
        grain(c, t)

    def BusHwy(c, t, st):
        road_bg(c, t, 'night', speed=600)
        bus_side(c, 960, 900, 1.0, t)
        pill(c, 'TO BASIC TRAINING', 960, 170, 46, accent=RED, a=clamp(st / 0.3))
        vignette(c, 0.6)
        grain(c, t)

    shots = [(0, Bus), (C.cut(1), Curb), (C.cut(2), Tests), (C.cut(3), LineUp), (C.cut(4), Grid77), (C.cut(5), Pass),
             (C.cut(6), Oath), (C.cut(7), Date1973), (C.cut(8), Since), (C.cut(9), Ominous), (C.cut(10), Bag),
             (C.L(10) + C.ld[10] * 0.5, BusHwy)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C6: DAY 200 - RED PHASE =======================
def scene_c6(C):
    def Lights(c, t, st):
        on = 0.0 if st < 0.35 else 1.0
        barracks(c, t, lights=on)
        rnd = random.Random(3)
        for i, x in enumerate((230, 530, 1330, 1630)):
            up = eout((st - 0.4 - i * 0.08) / 0.35)
            other(c, x, 860 - 12 * up, 300, pose=POSE_ATT if up > 0.5 else POSE_SIT, body=mix('#5a6070', '#7a7f8a', rnd.random()), alpha=on)
        drill_sgt(c, 960, 760, 380, pose=dict(rarm=100, rarm2=95), alpha=max(0.2, on))
        if on > 0:
            for k in range(3):
                ph = (st * 1.6 + k / 3) % 1.0
                p = skia.Path()
                p.addArc(skia.Rect(960 - 60 - ph * 160, 470 - 60 - ph * 160, 960 + 60 + ph * 160, 470 + 60 + ph * 160), -40, 80)
                c.drawPath(p, P('#ffffff', (1 - ph) * 0.6, stroke=6))
        fill(c, '#ffffff', 0.5 * clamp(1 - (st - 0.35) / 0.2) if st > 0.35 else 0)
        grain(c, t)

    def Reception(c, t, st):
        dark_card(c, '#1a2014')
        headline(c, 'RECEPTION', 960, 230, 90, '#ffffff', eout(st / 0.3))
        icon_tile(c, st, 0.2, 560, 520, icon_clippers, 'HAIRCUT', 1.0)
        icon_tile(c, st, 0.6, 960, 520, icon_syringe, 'SHOTS', 1.0)
        icon_tile(c, st, 1.0, 1360, 520, icon_shirt, 'UNIFORMS', 1.0)
        grain(c, t)

    def Clip(c, t, st):
        fill(c, '#2a2e2a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 300, 900, [('#f4fbff', 0.18), ('#000000', 0.5)])))
        c.save()
        cam(c, 960, 400, 1.0 + 0.04 * st)
        person(c, 960, 1500, 1500, body='#8a8f99', band=False)
        k = clamp((st - 0.2) / 2.0)
        hx, hy, hr = 960, 1500 - 1270, 170
        cx = hx - hr - 20 + (2 * hr + 40) * k
        c.save()
        c.clipRect(skia.Rect(cx, 0, W, hy - hr * 0.3))
        c.drawCircle(hx, hy - 8, hr + 14, P('#1b1b20'))
        for j in range(9):
            ang = math.radians(200 + j * 17.5)
            c.drawCircle(hx + math.cos(ang) * (hr + 8), hy - 8 + math.sin(ang) * (hr + 8), 16, P('#1b1b20'))
        c.restore()
        cape = skia.Path()
        cape.addPoly([(hx - 150, hy + hr - 10), (hx + 150, hy + hr - 10), (hx + 330, 1100), (hx - 330, 1100)], True)
        c.drawPath(cape, P('#9aa0aa'))
        c.drawLine(hx - 120, hy + hr - 6, hx + 120, hy + hr - 6, P('#b9bec8', stroke=10))
        rrect(c, cx - 34, hy - hr - 150, cx + 34, hy - hr + 10, 18, P('#d9dce2'))
        rrect(c, cx - 30, hy - hr + 4, cx + 30, hy - hr + 24, 4, P('#8a8f99'))
        rnd = random.Random(int(st * 20))
        for j in range(14):
            fx = cx + rnd.uniform(-60, 20)
            fy = hy - hr + rnd.uniform(0, 300)
            c.drawLine(fx, fy, fx + 6, fy + 18, P('#1b1b20', 0.8, stroke=4))
        c.restore()
        grain(c, t)

    def Phases(c, t, st):
        dark_card(c, '#14202e')
        headline(c, 'BASIC TRAINING: 10 WEEKS', 960, 230, 80, '#ffffff', eout(st / 0.3))
        cols = [RED] * 3 + ['#f2f2f2'] * 3 + ['#3d6bff'] * 4
        for i in range(10):
            k = back((st - 0.2 - i * 0.08) / 0.3)
            if k <= 0:
                continue
            x = 330 + i * 140
            c.save()
            c.translate(x, 500)
            c.scale(k, k)
            rrect(c, -60, -70, 60, 70, 14, P(cols[i]))
            text(c, 'W%d' % (i + 1), 0, 18, 46, 'anton', '#14161c' if i in (3, 4, 5) else '#ffffff')
            c.restore()
        for lab, x in (('RED', 470), ('WHITE', 890), ('BLUE', 1380)):
            text(c, lab, x, 660, 54, 'anton', '#ffffff', clamp((st - 1.2) / 0.3))
        label_src(c, 'ARMY BASIC COMBAT TRAINING (ARMY.MIL)', y=760, a=clamp((st - 1.0) / 0.4))
        grain(c, t)

    def Bunkmate(c, t, st):
        c.save()
        cam(c, 960, 640, 1.15 + 0.03 * st)
        barracks(c, t)
        you(c, 640, 880, 330, pose=POSE_SIT, uniform=True)
        other(c, 1280, 880, 340, pose=dict(POSE_SIT, rarm=70, rarm2=130), body=ARMY, flip=True, hair='bald')
        c.restore()
        pill(c, 'VOLUNTEERED', 1300, 260, 44, accent=RED, a=clamp((st - 0.3) / 0.3))
        speech(c, "YOU DIDN'T SIGN IT?", 1180, 380, st, 0.9, 40)
        grain(c, t)

    def Gas(c, t, st):
        c.save()
        cam(c, 960, 560, 1.02 + 0.04 * st)
        gas_house(c, t, st)
        for i in range(5):
            x = 400 + i * 120 + st * 60
            other(c, x, 840, 300, body=ARMY, hair='mask', pose=pose_walk(st + i * 0.3, 1.2))
        you(c, 1400, 860, 330, uniform=True)
        _hair(c, 1400, 860, 330, 'mask')
        c.restore()
        pill(c, 'WEEK 3: GAS CHAMBER', 960, 170, 46, accent=RED, a=clamp(st / 0.3))
        grain(c, t)

    def Cough(c, t, st):
        c.save()
        cam(c, 960, 600, 1.05 + 0.04 * st)
        gas_house(c, t, st + 10, haze=1.4)
        rnd = random.Random(2)
        up = eout((st - 1.4) / 0.6)
        for i in range(6):
            x = 300 + i * 260
            bob = abs(math.sin(st * 9 + i)) * 10 * up
            fn = you if i == 3 else None
            pose = POSE_BENT if up < 0.5 else dict(larm=-40, larm2=-60, rarm=40, rarm2=60)
            rot = lerp(14, 0, up)
            if fn:
                you(c, x, 880 - bob, 330, pose=pose, rot=rot, uniform=True)
            else:
                other(c, x, 880 - bob, 320 + rnd.uniform(-10, 10), body=ARMY, pose=pose, rot=rot, hair='bald')
        c.restore()
        grain(c, t)

    def MailCall(c, t, st):
        c.save()
        cam(c, 960, 560, 1.06 + 0.03 * st)
        barracks(c, t)
        drill_sgt(c, 760, 880, 380, pose=dict(rarm=150, rarm2=170))
        for k in range(4):
            envelope(c, 860 + k * 12, 430 - k * 6, 0.14, rot=-10 + k * 6, official=False)
        you(c, lerp(1500, 1120, eout(st / 1.0)), 880, 370, pose=dict(rarm=lerp(-8, 100, eout((st - 0.8) / 0.4)), rarm2=lerp(-2, 120, eout((st - 0.8) / 0.4))), uniform=True)
        c.restore()
        pill(c, 'MAIL CALL', 960, 170, 46, accent=RED, a=clamp(st / 0.3))
        grain(c, t)

    def Letter(c, t, st):
        table_top(c, '#2a2a22')
        c.save()
        cam(c, 960, 480, 1.0 + 0.05 * st)
        letter_paper(c, 960, 470, 0.95, -3, 8, st, sign='- Jay', sign_k=clamp((st - 1.6) / 0.4))
        c.restore()
        grain(c, t)

    def Read(c, t, st):
        c.save()
        cam(c, 520, 640, 1.5 + 0.04 * st)
        barracks(c, t, lights=0.25)
        lying(c, lambda cc, x, y, h, **kw: you(cc, x, y, h, uniform=True, **kw), 660, 676, 280)
        rrect(c, 380, 690, 660, 730, 6, P('#5a6448'))
        fold = clamp((st - 1.2) / 0.6)
        rrect(c, 430, 560, 430 + 80 * (1 - 0.5 * fold), 640 - 40 * fold, 4, P('#f4f1e8'))
        c.drawCircle(470, 600, 200, P('#fff1c6', 0.16, blur=60))
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Weeks(c, t, st):
        dark_card(c, '#14202e')
        for i in range(10):
            x = 330 + i * 140
            done = i < 3
            rrect(c, x - 60, 430, x + 60, 570, 14, P('#15171d'))
            rrect(c, x - 60, 430, x + 60, 570, 14, P('#3a3e48', stroke=2))
            text(c, 'W%d' % (i + 1), x, 518, 46, 'anton', '#ffffff', 0.35 if done else 1)
            if done:
                k = clamp((st - 0.2 - i * 0.2) / 0.3)
                c.drawLine(x - 50, 440, x - 50 + 100 * k, 560, P(RED, stroke=10))
        k = back((st - 1.2) / 0.4)
        if k > 0:
            c.save()
            c.translate(330 + 6 * 140, 300)
            c.scale(k, k)
            envelope(c, 0, 0, 0.35, official=False)
            text(c, 'ORDERS', 0, -70, 40, 'anton', RED)
            c.restore()
        headline(c, '7 WEEKS TO GO', 960, 720, 80, '#ffffff', clamp((st - 0.6) / 0.3))
        grain(c, t)

    shots = [(0, Lights), (C.cut(1), Reception), (C.cut(2), Clip), (C.cut(3), Phases), (C.cut(4), Bunkmate), (C.cut(5), Gas),
             (C.cut(6), Cough), (C.cut(7), MailCall), (C.cut(8), Letter), (C.cut(9), Read), (C.cut(10), Weeks)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C7: DAY 270 - THE ORDERS =======================
def scene_c7(C):
    def Split(c, t, st):
        k = eout((st - 0.3) / 0.9)
        xs = lerp(W, 960, k)
        c.save()
        c.clipRect(skia.Rect(0, 0, xs, H))
        draw_img(c, shop_bg(), 0, 0)
        you(c, 700, 860, 330, pose=dict(rarm=170, rarm2=175, larm=-150, larm2=-170))
        c.restore()
        if k > 0:
            c.save()
            c.clipRect(skia.Rect(xs, 0, W, H))
            draw_img(c, field_bg(), 0, 0)
            you(c, 1440, 900, 420, pose=POSE_ATT, uniform=True)
            c.restore()
            c.drawRect(skia.Rect(xs - 6, 0, xs + 6, H), P(RED))
        text(c, 'THEN', 480, 200, 70, 'anton', '#ffffff', clamp(st / 0.3), shadow=0.5)
        text(c, 'NOW', 1440, 200, 70, 'anton', '#ffffff', k, shadow=0.5)
        grain(c, t)

    def Bleachers(c, t, st):
        c.save()
        cam(c, 1300, 560, 1.12 + 0.04 * st)
        draw_img(c, field_bg(), 0, 0)
        crowd_seated(c, 1020, 1880, 5, t, skip={(2, 4), (2, 5)})
        jay(c, 1440, 600, 150, pose=dict(POSE_SIT, rarm=150, rarm2=170))
        gramps(c, 1520, 600, 150, pose=POSE_SIT)
        for i in range(8):
            other(c, 200 + i * 110, 980, 300, body=ARMY, pose=POSE_ATT, hair='bald')
        c.restore()
        pill(c, 'JAY + GRANDPA', 1300, 220, 44, accent=RED, a=clamp((st - 0.4) / 0.3))
        grain(c, t)

    def Stands(c, t, st):
        c.save()
        cam(c, 1480, 600, 1.6 + 0.06 * st)
        draw_img(c, field_bg(), 0, 0)
        crowd_seated(c, 1020, 1880, 5, t, skip={(2, 4), (2, 5)})
        jay(c, 1440, 600, 150, pose=POSE_SIT)
        gramps(c, 1520, 620 - 60 * eout(st / 0.8), 170, pose=POSE_ATT, cane=True)
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    def Collar(c, t, st):
        c.save()
        cam(c, 960, 520, 1.25 + 0.03 * st)
        draw_img(c, field_bg(), 0, 0)
        wig = math.sin(st * 4) * 6
        gramps(c, 900, 980, 520, pose=dict(rarm=95 + wig, rarm2=130 + wig, larm=-10, larm2=-6))
        you(c, 1080, 980, 540, pose=POSE_ATT, uniform=True)
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    def Orders(c, t, st):
        c.save()
        cam(c, 960, 560, 1.1 + 0.04 * st)
        draw_img(c, field_bg(), 0, 0)
        jay(c, 600, 900, 380, pose=dict(rarm=10, rarm2=4))
        gramps(c, 800, 900, 370, cane=True)
        you(c, 1250, 900, 410, pose=dict(larm=40, larm2=-40), uniform=True)
        rrect(c, 1150, 660, 1230, 760, 4, P(PAPER))
        c.restore()
        pill(c, 'ORDERS CAME IN WEEK 7', 960, 180, 46, accent=RED, a=clamp((st - 0.3) / 0.3))
        grain(c, t)

    def Map(c, t, st):
        fill(c, '#06101c')
        for k in range(16):
            y = 300 + k * 40
            p = skia.Path()
            p.moveTo(0, y)
            for x in range(0, W + 40, 40):
                p.lineTo(x, y + math.sin(x / 120 + t * 1.5 + k) * 6)
            c.drawPath(p, P('#1a3a5a', 0.5, stroke=2))
        for (x0, x1, y0) in ((0, 420, 400), (1500, W, 420)):
            rrect(c, x0 - 40, y0, x1, y0 + 360, 120, P('#1c2a22'))
        k = eout(st / 1.8)
        p = skia.Path()
        p.moveTo(380, 560)
        p.quadTo(960, 160, 1560, 560)
        meas = skia.PathMeasure(p, False)
        L_ = meas.getLength()
        seg = skia.Path()
        meas.getSegment(0, L_ * k, seg, True)
        c.drawPath(seg, P(RED, stroke=6))
        pos, tan = meas.getPosTan(L_ * k)
        c.drawCircle(pos.x(), pos.y(), 14, P('#ffffff'))
        c.drawCircle(380, 560, 18, P('#ffffff'))
        c.drawCircle(1560, 560, 18, P(RED))
        text(c, 'HOME', 380, 640, 54, 'anton', '#ffffff')
        text(c, 'OVERSEAS', 1560, 640, 54, 'anton', RED, clamp((st - 1.4) / 0.3))
        grain(c, t)

    def Fold(c, t, st):
        table_top(c, '#2a2a22')
        k = clamp((st - 0.6) / 1.6)
        steps = int(k * 3)
        w, h = 700 / (1.6 ** steps), 860 / (1.4 ** steps)
        doc(c, 960, 480, max(160, w), max(200, h), 'ORDERS', [('UNIT:', '#'), ('DEPLOY:', '!OVERSEAS'), ('LENGTH:', 'NINE MONTHS')] if steps == 0 else [],
            rot=-4 + steps * 6)
        grain(c, t)

    def OneIn3(c, t, st):
        dark_card(c, '#14202e')
        for i in range(3):
            k = back((st - 0.2 - i * 0.25) / 0.35)
            if k <= 0:
                continue
            x = 560 + i * 400
            c.save()
            c.translate(x, 560)
            c.scale(k, k)
            person_icon(c, 0, 0, 14, RED if i == 0 else '#5a5f6b')
            text(c, 'DRAFTED' if i == 0 else 'VOLUNTEERED', 0, 290, 46, 'anton', RED if i == 0 else '#c9cdd6')
            c.restore()
        headline(c, 'VIETNAM: ABOUT 1 IN 3 WHO SERVED WAS DRAFTED', 960, 180, 54, '#ffffff', eout(st / 0.3), 'black')
        label_src(c, 'VIETNAM VETERANS MEMORIAL FUND', y=920 - 40)
        grain(c, t)

    def Same(c, t, st):
        dark_card(c, '#14202e')
        for i, (x, lab) in enumerate(((560, 'DRAFTED'), (1360, 'VOLUNTEERED'))):
            k = eout((st - i * 0.3) / 0.5)
            doc(c, x, 470 + (1 - k) * 60, 520, 600, 'ORDERS', [('UNIT:', '#'), ('DEPLOY:', 'OVERSEAS'), ('DATE:', '#')], a=k)
            text(c, lab, x, 830, 50, 'anton', RED if i == 0 else '#c9cdd6', k)
        text(c, '=', 960, 520, 160, 'anton', '#ffffff', clamp((st - 0.8) / 0.3))
        grain(c, t)

    def Hug(c, t, st):
        c.save()
        cam(c, 960, 560, 1.12 + 0.04 * st)
        draw_img(c, airport_bg('gate'), 0, 0)
        jet(c, 1300, 470, 0.8)
        for x in range(0, W, 240):
            c.drawRect(skia.Rect(x, 120, x + 14, 640), P('#2a303a'))
        c.drawRect(skia.Rect(0, 560, W, 640), P('#5a5a5a'))
        jay(c, 560, 900, 390, pose=dict(rarm=10, rarm2=4))
        k = eout(st / 0.8)
        gramps(c, lerp(820, 900, k), 900, 380, pose=dict(rarm=lerp(-6, 80, k), rarm2=lerp(-2, 100, k)))
        you(c, lerp(1160, 1060, k), 900, 410, pose=dict(larm=lerp(10, -80, k), larm2=lerp(4, -100, k)), uniform=True)
        c.restore()
        vignette(c, 0.45)
        grain(c, t)

    def Takeoff(c, t, st):
        c.drawRect(skia.Rect(0, 0, W, 760), P(shader=lin(0, 0, 0, 760, ['#1a2440', '#8a5a6a', '#f0b07a'], [0, 0.6, 1])))
        c.drawCircle(1500, 760, 120, P('#ffd9a0', 0.9))
        c.drawCircle(1500, 760, 300, P('#ffd9a0', 0.2, blur=80))
        c.drawRect(skia.Rect(0, 740, W, H), P('#2a2c30'))
        for k in range(10):
            x = k * 220 - (st * 300) % 220
            c.drawRect(skia.Rect(x, 880, x + 120, 892), P('#d9d4c0', 0.6))
        k = eout(st / 2.2)
        jet(c, lerp(300, 1500, k), lerp(760, 420, ein(st / 2.2)), 1.0, rot=lerp(0, -10, clamp(st / 1.0)))
        grain(c, t)

    shots = [(0, Split), (C.cut(1), Bleachers), (C.cut(2), Stands), (C.cut(3), Collar), (C.cut(4), Orders), (C.cut(5), Map),
             (C.cut(6), Fold), (C.cut(7), OneIn3), (C.cut(8), Same), (C.cut(9), Hug), (C.cut(10), Takeoff)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C8: DAY 600 - OVERSEAS =======================
def scene_c8(C):
    def Siren(c, t, st):
        c.save()
        cam(c, 800, 620, 1.05 + 0.04 * st)
        bunker(c, t, st, siren=1.0)
        rrect(c, 220, 740, 1300, 770, 6, P('#3a3a36'))
        for i, x in enumerate((360, 620, 880, 1140)):
            pose = dict(POSE_SIT, larm=30, larm2=80, rarm=34, rarm2=84)
            if i == 2:
                you(c, x, 880, 300, pose=pose, uniform=True)
            else:
                other(c, x, 880, 300, pose=pose, body=ARMY, hair='bald')
        c.restore()
        pill(c, '3:00 AM', 960, 170, 48, accent=RED, a=clamp(st / 0.3))
        grain(c, t)

    def Drill(c, t, st):
        c.save()
        cam(c, 800, 620, 1.05)
        k = clamp(st / 0.6)
        bunker(c, t, st, siren=1 - k, lights=k)
        rrect(c, 220, 740, 1300, 770, 6, P('#3a3a36'))
        for i, x in enumerate((360, 620, 880, 1140)):
            up = eout((st - 0.8 - i * 0.1) / 0.5)
            pose = dict(POSE_SIT, larm=30, larm2=80, rarm=34, rarm2=84) if up < 0.5 else POSE_ATT
            if i == 2:
                you(c, x, 880, 300, pose=pose, uniform=True)
            else:
                other(c, x, 880, 300, pose=pose, body=ARMY, hair='bald')
        c.restore()
        stamp_on(c, 'DRILL', 1300, 400, st, 0.6, 120, rot=-8)
        grain(c, t)

    def Heat(c, t, st):
        c.save()
        cam(c, 960, 600, 1.03 + 0.03 * st)
        base_day(c, t)
        rrect(c, 800, 726, 960, 870, 6, P('#5a4a32'))
        you(c, 880, 860, 320, pose=dict(POSE_SIT, rarm=60, rarm2=120 + 40 * abs(math.sin(st * 2))), uniform=True)
        py = 640 - abs(math.sin(st * 2)) * 140
        c.drawCircle(960, py, 10, P('#5a4a32'))
        c.restore()
        pill(c, 'HEAT. DUST. WAITING.', 960, 170, 46, accent=RED, a=clamp((st - 0.3) / 0.3))
        grain(c, t)

    def Letters(c, t, st):
        table_top(c, '#3a2e22')
        n = int(clamp(st / 2.4) * 30)
        rnd = random.Random(4)
        for i in range(n):
            envelope(c, 960 + rnd.uniform(-160, 160), 560 - i * 6 + rnd.uniform(-10, 10), 0.5, rot=rnd.uniform(-14, 14), official=False)
        rrect(c, 700, 120, 1220, 220, 20, P('#0b1020', 0.85))
        text(c, '%d LETTERS' % max(1, n), 960, 192, 64, 'anton', '#ffffff')
        grain(c, t)

    def ComeHome(c, t, st):
        table_top(c, '#2a2a22')
        c.save()
        cam(c, 960, 700, 1.25 + 0.06 * st)
        letter_paper(c, 960, 470, 0.95, 2, 8, 10.0, sign=None)
        c.save()
        c.translate(960, 470)
        c.rotate(2)
        c.scale(0.95, 0.95)
        k = clamp(st / 0.8)
        text(c, 'Come home.', -200, 300, 64, 'bold', INK, k, align='left')
        text(c, '- Grandpa', 40, 370, 40, 'bold', INK, clamp((st - 0.6) / 0.4), align='left')
        c.restore()
        c.restore()
        grain(c, t)

    def Guess(c, t, st):
        guess_card(c, st, 'OUT OF EVERY 100 VIETNAM-ERA DRAFTEES,', "HOW MANY DIDN'T COME HOME?")
        t6 = C.L(6) - C.L(5)
        if st > t6:
            k = back((st - t6) / 0.35)
            c.save()
            c.translate(1460, 560)
            c.rotate(-6)
            c.scale(k, k)
            pill(c, 'FEWER THAN YOU THINK', 0, 0, 46, bg=RED)
            c.restore()
        grain(c, t)

    def Grid(c, t, st):
        dark_card(c, '#14202e')
        icon_grid(c, st, 100, 20, 295, 450, 70, 2.3, on={47} if st > 1.0 else set(), base='#c9cdd6', delay=0.006, spy=88)
        text(c, 'ABOUT 1 IN 100', 700, 330, 110, 'anton', RED, clamp((st - 1.0) / 0.3), shadow=0.5)
        label_src(c, 'NATIONAL ARCHIVES: 17,671 DRAFTEES AMONG 58,220 US DEATHS. SSS: 1,857,304 INDUCTED, 1964-73', y=880)
        grain(c, t)

    def Alone(c, t, st):
        c.save()
        cam(c, 880, 680, 1.3 + 0.06 * st)
        bunker(c, t * 0.3, st, siren=0.35)
        rrect(c, 620, 740, 1140, 770, 6, P('#3a3a36'))
        you(c, 880, 880, 300, pose=dict(POSE_SIT, larm=30, larm2=80, rarm=34, rarm2=84), uniform=True)
        c.restore()
        vignette(c, 0.75)
        grain(c, t)

    def Birthdays(c, t, st):
        fill(c, '#06070a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 900, [('#1a1d2a', 0.8), ('#06070a', 0)])))
        rnd = random.Random(11)
        months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
        for i in range(46):
            x = rnd.uniform(140, 1780)
            y0 = rnd.uniform(200, 1000)
            y = (y0 - st * rnd.uniform(20, 50)) % 680 + 190
            r = rnd.uniform(34, 60)
            a = clamp((st - i * 0.03) / 0.4) * 0.85
            lab = '%s %d' % (rnd.choice(months), rnd.randint(1, 28))
            c.drawCircle(x, y, r, P('#e9ecf2', a * 0.9))
            text(c, lab, x, y + r * 0.2, r * 0.5, 'anton', '#14161c', a)
        grain(c, t)

    def List(c, t, st):
        c.save()
        cam(c, 960, 560, 1.04 + 0.03 * st)
        base_day(c, t)
        fill(c, '#1a1020', 0.25)
        other(c, 600, 880, 380, body=DRILL, pose=dict(rarm=60, rarm2=150), hair='cap')
        rrect(c, 640, 560, 720, 650, 4, P(PAPER))
        for i in range(6):
            x = 900 + i * 150
            if i == 2:
                you(c, x, 880, 340, pose=POSE_ATT, uniform=True)
            else:
                other(c, x, 880, 330, pose=POSE_ATT, body=ARMY, hair='bald')
        c.restore()
        k = back((st - 0.8) / 0.4)
        if k > 0:
            c.save()
            c.translate(1500, 260)
            c.scale(k, k)
            pill(c, 'GOING HOME', 0, 0, 56, bg=RED)
            c.restore()
        grain(c, t)

    shots = [(0, Siren), (C.cut(1), Drill), (C.cut(2), Heat), (C.cut(3), Letters), (C.cut(4), ComeHome), (C.cut(5), Guess),
             (C.cut(7), Grid), (C.cut(8), Alone), (C.cut(9), Birthdays), (C.cut(10), List)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C9: DAY 923 - HOME =======================
def jay_sign(c, x, y, s=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    rrect(c, -220, -120, 220, 120, 6, P('#c9a46a'))
    text(c, 'WELCOME HOME', 0, -40, 54, 'anton', '#1c1f26')
    scribble(c, -150, 40, 300, 1.0, '#1c1f26', 1.0, seed=31, stroke=7)
    c.drawLine(-40, 20, 0, 70, P(RED, stroke=6))
    c.drawLine(0, 20, -40, 70, P(RED, stroke=6))
    p = skia.Path()
    p.addPoly([(-30, 96), (-20, 80), (-10, 96)], False)
    c.drawPath(p, P(RED, stroke=5))
    c.restore()


def scene_c9(C):
    def Arrivals(c, t, st):
        c.save()
        cam(c, 960, 560, 1.04 + 0.04 * st)
        draw_img(c, airport_bg('arrivals'), 0, 0)
        k = eout(st / 1.6)
        you(c, 960, lerp(780, 900, k), lerp(260, 380, k), pose=pose_walk(st, 1.2, 1 - k * 0.6), uniform=True)
        rnd = random.Random(3)
        for i in range(6):
            x = 200 + i * 140 if i < 3 else 1300 + (i - 3) * 160
            other(c, x, 960, 360, body=mix('#4a5060', '#7a6a5a', rnd.random()), alpha=0.9)
        jay(c, 1500, 960, 380, pose=dict(rarm=150, rarm2=170, larm=-150, larm2=-170))
        jay_sign(c, 1500, 520, 0.6)
        c.restore()
        grain(c, t)

    def Sign(c, t, st):
        c.save()
        cam(c, 960, 500, 1.0 + 0.04 * st)
        draw_img(c, airport_bg('arrivals'), 0, 0)
        fill(c, '#000000', 0.3)
        bob = abs(math.sin(st * 5)) * 10
        jay(c, 960, 1260 - bob, 900, pose=dict(rarm=150, rarm2=170, larm=-150, larm2=-170))
        jay_sign(c, 960, 360 - bob, 1.6)
        c.restore()
        grain(c, t)

    def Gramps(c, t, st):
        c.save()
        cam(c, 1100, 560, 1.25 + 0.05 * st)
        draw_img(c, airport_bg('arrivals'), 0, 0)
        jay(c, 860, 960, 380, pose=dict(rarm=150, rarm2=170, larm=-150, larm2=-170))
        jay_sign(c, 860, 520, 0.6)
        gramps(c, 1180, 960, 370, cane=True, rot=2)
        c.restore()
        vignette(c, 0.5)
        grain(c, t)

    def Months(c, t, st):
        dark_card(c, '#14202e')
        for i in range(24):
            k = clamp((st - 0.1 - i * 0.05) / 0.2)
            x = 360 + (i % 12) * 110
            y = 380 + (i // 12) * 130
            rrect(c, x - 46, y - 50, x + 46, y + 50, 12, P(RED if k >= 1 else '#15171d'))
            rrect(c, x - 46, y - 50, x + 46, y + 50, 12, P('#3a3e48', stroke=2))
            text(c, str(i + 1), x, y + 16, 44, 'anton', '#ffffff', 0.4 + 0.6 * k)
        headline(c, '24 MONTHS', 960, 240, 110, '#ffffff', eout(st / 0.3))
        stamp_on(c, 'HOME', 960, 760, st, 1.5, 110, rot=-6)
        grain(c, t)

    def Kitchen(c, t, st):
        c.save()
        cam(c, 960, 600, 1.1 + 0.04 * st)
        kitchen(c, t)
        you(c, 960, 850, 330, pose=dict(POSE_SIT, rarm=70, rarm2=130, larm=-70, larm2=-130), uniform=True)
        kitchen_table(c, 620, 1300, 700)
        envelope(c, 960, 690, 0.3, sepia=True, official=False, open_=clamp((st - 0.6) / 0.8), note='OPEN WHEN YOU COME HOME')
        c.restore()
        grain(c, t)

    def Order1970(c, t, st):
        sepia_begin(c)
        fill(c, '#3a3024')
        c.save()
        cam(c, 960, 480, 1.0 + 0.04 * st)
        k = eout(st / 0.5)
        doc(c, 960, 470 + (1 - k) * 80, 900, 720, 'ORDER TO REPORT FOR INDUCTION', [('YEAR:', '1970'), ('LOTTERY NUMBER:', '41'), ('REPORT TO:', '#'),
            ('LOCAL BOARD:', '#')], sub='SELECTIVE SERVICE SYSTEM', sepia=True, k_rows=clamp((st - 0.2) / 1.0))
        c.restore()
        c.restore()
        old_film(c, t, 0.7)

    def Back(c, t, st):
        fill(c, '#3a3024')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 460, 900, [('#ffd98a', 0.2), ('#000000', 0.5)])))
        k = clamp(st / 0.8)
        fx = math.cos(k * math.pi)
        c.save()
        flip_x(c, 960, 470, fx)
        if fx > 0:
            doc(c, 960, 470, 900, 720, 'ORDER TO REPORT FOR INDUCTION', [('YEAR:', '1970'), ('LOTTERY NUMBER:', '41')], sepia=True)
        else:
            rrect(c, 510, 110, 1410, 830, 6, P(SEPIA_P))
            dur = C.ld[6]
            for i, (ln, y) in enumerate((('Number 41.', 330), ('I came home.', 470), ('So will you.', 610))):
                kk = 0.18 + 0.82 * clamp((st - dur * (0.46 + i * 0.17)) / 0.35)
                text(c, ln, 600, y, 96, 'bold', INK, kk, align='left')
        c.restore()
        grain(c, t)

    def Flashback(c, t, st):
        c.save()
        cam(c, 1450, 620, 1.35 + 0.04 * st)
        living(c, t, tv=1.4)
        family_couch(c, t, st, gramps_pose=dict(POSE_SIT, rarm=70, rarm2=110))
        envelope(c, 1600, 700, 0.12, sepia=True, official=False)
        c.restore()
        fill(c, '#1a2440', 0.25)
        pill(c, 'LOTTERY NIGHT', 960, 170, 46, accent=RED, a=clamp(st / 0.3))
        vignette(c, 0.65)
        grain(c, t)

    def JayDrives(c, t, st):
        dur = C.ld[8]
        mode = ['autumn', 'winter', 'day'][min(2, int(st / max(0.1, dur / 3)))]
        road_bg(c, t, mode, speed=260)
        car_side(c, 900, 900, 1.25, t, driver=JAY, passenger='#d8d8d4')
        pill(c, 'TWO YEARS OF APPOINTMENTS', 960, 160, 46, accent=RED, a=clamp((st - 0.3) / 0.3))
        grain(c, t)

    def Balls(c, t, st):
        two_balls(c, st, note='NEITHER OF YOU CHOSE THESE NUMBERS')
        grain(c, t)

    def Table(c, t, st):
        c.save()
        cam(c, 960, 640, 1.18 - 0.06 * st)
        kitchen(c, t)
        you(c, 960, 850, 320, pose=POSE_SIT, uniform=True)
        jay(c, 1250, 850, 320, pose=dict(POSE_SIT, rarm=70, rarm2=120), flip=True)
        gramps(c, 680, 850, 320, pose=dict(POSE_SIT, rarm=60, rarm2=100))
        kitchen_table(c, 560, 1360, 700)
        doc(c, 960, 690, 120, 30, '', [], sepia=True)
        c.restore()
        fill(c, '#000000', 0.5 * ss(C.dur - 2.0, C.dur, t))
        grain(c, t)

    shots = [(0, Arrivals), (C.cut(1), Sign), (C.cut(2), Gramps), (C.cut(3), Months), (C.cut(4), Kitchen), (C.cut(5), Order1970),
             (C.cut(6), Back), (C.cut(7), Flashback), (C.cut(8), JayDrives), (C.cut(9), Balls), (C.cut(10), Table)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= CLOSE =======================
def scene_close(C):
    def A(c, t, st):
        fill(c, '#06070a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 1000, [('#1d1012', 0.7), ('#06070a', 0)])))
        text(c, 'WOULD YOU MAKE IT OUT?', 960, 190, 110, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        hi = int(st * 3) % 9
        tag_tiles(c, st, TAGS, y=360, sp=196, w=184, active=hi)
        if t > C.L(1):
            k = back((t - C.L(1)) / 0.35)
            text(c, 'WOULD YOU HAVE SIGNED THE FORM?', 960, 530, 58, 'black', '#ffffff', clamp((t - C.L(1)) / 0.3))
            for x, lab in ((660, 'SIGN'), (1260, "DON'T SIGN")):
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
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1420, 520, 800, [('#1b2333', 0.8), ('#05060a', 0)])))
        # a dark corner under one streetlight, nobody there
        c.drawRect(skia.Rect(1100, 820, 1800, 840), P('#2a2c30'))
        c.drawRect(skia.Rect(1500, 300, 1512, 830), P('#15171c'))
        c.drawCircle(1506, 296, 14, P('#fff2c8'))
        p = skia.Path()
        p.addPoly([(1506, 300), (1300, 830), (1720, 830)], True)
        c.drawPath(p, P('#ffd98a', 0.10))
        text(c, 'NEXT TIME', 640, 260, 56, 'black', RED, eout(st / 0.4))
        text(c, 'WHAT IF YOU', 640, 380, 80, 'anton', '#ffffff', eout(st / 0.5), shadow=0.5)
        text(c, 'STARTED SELLING DRUGS?', 640, 520, fit('STARTED SELLING DRUGS?', 130, 1100), 'anton', '#ffffff', eout((st - 0.15) / 0.5), shadow=0.5)
        text(c, 'WHERE THE MONEY REALLY GOES', 640, 610, 34, 'black', DIM, clamp((st - 0.8) / 0.4))
        k = back((st - 1.0) / 0.4)
        if k > 0:
            c.save()
            c.translate(640, 760)
            c.scale(k, k)
            rrect(c, -190, -50, 190, 50, 14, P(RED))
            text(c, 'SUBSCRIBE', 0, 18, 52, 'black', '#ffffff')
            c.restore()
        fill(c, '#000000', ss(C.dur - 0.9, C.dur, t))

    shots = [(0, A), (C.cut(2), B)]
    return lambda c, t: run_shots(c, t, shots)


IDS = ['open', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6', 'c7', 'c8', 'c9', 'close']
BUILDERS = {sid: globals().get('scene_' + sid, scene_placeholder) for sid in IDS}
