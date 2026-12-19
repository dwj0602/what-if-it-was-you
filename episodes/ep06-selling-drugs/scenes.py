"""Video 6 - What If You Started Selling Drugs?

Documentary, not glamour. A fictional story (you, your brother Eli, your friend Cole, Jordan from school, his mom),
a fictional town; no real person, gang or place is shown. No how-to: no amounts, prices, packaging, methods or slang.
The overdose is never shown: a dark window at dawn, a phone, a number. Arrest without weapons.
Facts: DEA (fake pills look identical; 2022 lab tests: 6 in 10 fentanyl pills held a potentially deadly dose; 2 mg),
CDC (about 70,000 US overdose deaths in 2025, provisional), DOJ (federal 20-year minimum when death results),
CPHLR (31 states + DC with drug-induced homicide laws, 2024), Levitt & Venkatesh (street sellers earned under
minimum wage), USSC (FY2025 average drug trafficking sentence 87 months; 97% prison; overdose cases average
149 months), BJS (77% of released drug offenders rearrested within 5 years, 2005 cohort).
"""
import math
import random

from engine import *
from scenekit import *

RED = '#E0332F'
DIM = '#8d93a0'
PAPER = '#ece6d6'
SEPIA_P = '#d9c7a0'
INK = '#1f2a4a'
GREEN = '#35c46a'
BLUE = '#3d6bff'
ELI = '#3f6fb5'       # Eli's blue hoodie
COLE = '#6b4a8a'      # Cole's purple jacket
JORDAN = '#4f7a5a'    # Jordan's green work shirt
MOM = '#8a5a5a'       # Jordan's mom
AGENT = '#1d2638'
LAWYER = '#2b2f3a'
PILL = '#5d8fd6'
_bg = {}

TAGS = ['DAY 1', 'DAY 30', 'DAY 61', 'DAY 62', 'DAY 63', 'DAY 140', 'MONTH 9', 'YEAR 3', 'YEAR 10']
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


def other(c, x, y, h, body='#565b68', pose=None, flip=False, alpha=1.0, rot=0.0, hair=None):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=body, band=False, rot=rot)
    if hair:
        _hair(c, x, y, h, hair, flip, rot, alpha)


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


# ======================= cast =======================
def you(c, x, y, h, pose=None, flip=False, rot=0.0, alpha=1.0, back=False, body=None):
    person(c, x, y, h, pose=pose, flip=flip, rot=rot, alpha=alpha, back=back, band=True, body=body)


def eli(c, x, y, h, pose=None, flip=False, alpha=1.0, grown=False):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=ELI, band=False, kid=not grown)


def cole(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=COLE, band=False)
    k = h / 300.0
    c.drawArc(skia.Rect(x - 36 * k, y - 290 * k, x + 36 * k, y - 220 * k), 180, 180, True, P('#2a1f36', alpha))
    rrect(c, x - 38 * k, y - 262 * k, x + 38 * k, y - 248 * k, 6 * k, P('#3a2b4a', alpha))


def jordan(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=JORDAN, band=False)


def mom(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=MOM, band=False)
    k = h / 300.0
    c.drawCircle(x + (-1 if flip else 1) * 26 * k, y - 268 * k, 16 * k, P('#3b2a24', alpha))


def agent(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=AGENT, band=False)
    k = h / 300.0
    text(c, 'AGENT', x, y - 150 * k, 16 * k, 'black', '#e8d46a', alpha)


def lawyer(c, x, y, h, pose=None, flip=False, alpha=1.0):
    person(c, x, y, h, pose=pose, flip=flip, alpha=alpha, body=LAWYER, band=False)
    k = h / 300.0
    p = skia.Path()
    p.addPoly([(x - 6 * k, y - 222 * k), (x + 6 * k, y - 222 * k), (x + 4 * k, y - 160 * k), (x, y - 150 * k), (x - 4 * k, y - 160 * k)], True)
    c.drawPath(p, P(RED, alpha))


POSE_SITT = dict(POSE_SIT)
POSE_HANDS_BACK = dict(larm=-25, larm2=-60, rarm=25, rarm2=60)
POSE_ARMS_UP = dict(larm=-150, larm2=-165, rarm=150, rarm2=165)
POSE_WAVE = dict(rarm=140, rarm2=170)
POSE_PHONE_LOOK = dict(rarm=40, rarm2=160, larm=-30, larm2=-140)
POSE_WRENCH = dict(rarm=70, rarm2=100, larm=50, larm2=80)


def ground_shadow(c, x, y, w=90, a=0.35):
    c.drawOval(skia.Rect(x - w, y - 10, x + w, y + 10), P('#000000', a, blur=6))


# ======================= props =======================
def pill(c, x, y, r, color=PILL, a=1.0, rot=0.0, mark=True):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.drawCircle(3, 5, r, P('#000000', 0.35 * a, blur=4))
    c.drawCircle(0, 0, r, P(shader=rad(-r * 0.4, -r * 0.4, r * 1.6, ['#ffffff', color, mix(color, '#000000', 0.35)], [0, 0.35, 1]), a=a))
    if mark:
        c.drawLine(-r * 0.55, 0, r * 0.55, 0, P(mix(color, '#000000', 0.45), a, stroke=max(2, r * 0.12)))
    c.restore()


def money(c, x, y, s=1.0, a=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    rrect(c, -70, -32, 70, 32, 4, P('#6f8f62', a))
    rrect(c, -62, -24, 62, 24, 3, P('#86a879', a, stroke=3))
    c.drawCircle(0, 0, 14, P('#5c7a50', a))
    c.restore()


def phone_obj(c, x, y, s=1.0, rot=0.0, lit=0.0, a=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    if lit > 0:
        c.drawCircle(0, 0, 160, P('#9fc4ff', 0.25 * lit * a, blur=40))
    rrect(c, -40, -78, 40, 78, 12, P('#0b0c10', a))
    rrect(c, -34, -70, 34, 70, 8, P(mix('#111520', '#bcd4ff', 0.7 * lit), a))
    c.restore()


def clock_card(c, s, x, y, size=70, a=1.0, color='#ffffff'):
    w = tw(s, size, 'anton') + 60
    rrect(c, x - w / 2, y - size * 1.05, x + w / 2, y + size * 0.35, 14, P('#0b0e15', 0.85 * a))
    rrect(c, x - w / 2, y - size * 1.05, x + w / 2, y + size * 0.35, 14, P(RED, a, stroke=4))
    text(c, s, x, y, size, 'anton', color, a)


def src(c, s, a=1.0, y=868):
    text(c, s, 960, y, 24, 'bold', '#7d8494', a)


def big_label(c, s, x, y, size, a=1.0, color='#ffffff', maxw=1500):
    text(c, s, x, y, fit(s, size, maxw), 'anton', color, a, shadow=0.55)


def streetlight(c, x, ground, t, a=1.0, flick=False):
    fl = 1.0 if not flick else 0.85 + 0.15 * noise1(t * 7, 3)
    c.drawRect(skia.Rect(x - 6, ground - 520, x + 6, ground), P('#15181e', a))
    c.drawLine(x, ground - 520, x + 70, ground - 540, P('#15181e', a, stroke=10))
    c.drawCircle(x + 80, ground - 534, 14, P('#fff1c4', a * fl))
    p = skia.Path()
    p.addPoly([(x + 80, ground - 530), (x - 170, ground + 6), (x + 330, ground + 6)], True)
    c.drawPath(p, P('#ffdf9a', 0.10 * a * fl))
    c.drawOval(skia.Rect(x - 170, ground - 24, x + 330, ground + 30), P('#ffdf9a', 0.10 * a * fl, blur=10))


# ======================= places =======================
def apt_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, 800), P(shader=lin(0, 0, 0, 800, ['#16181d', '#20232a', '#1b1d22'])))
        for x in range(0, W, 140):
            c.drawRect(skia.Rect(x, 0, x + 4, 800), P('#000000', 0.12))
        c.drawRect(skia.Rect(0, 790, W, 806), P('#2b2a2a'))
        c.drawRect(skia.Rect(0, 806, W, H), P(shader=lin(0, 806, 0, H, ['#25211d', '#0f0d0b'])))
        # window, street outside
        rrect(c, 1230, 170, 1560, 470, 6, P('#2c2e33'))
        c.drawRect(skia.Rect(1246, 186, 1544, 454), P('#0a1020'))
        for i, (lx, ly) in enumerate(((1300, 380), (1420, 340), (1500, 400))):
            c.drawCircle(lx, ly, 6, P('#ffd98a', 0.8))
        c.drawLine(1395, 186, 1395, 454, P('#2c2e33', stroke=8))
        # door (left)
        rrect(c, 140, 250, 400, 800, 6, P('#2e2a26'))
        rrect(c, 160, 270, 380, 800, 4, P('#3a342e'))
        c.drawCircle(350, 540, 10, P('#b9a27a'))
        # couch
        rrect(c, 700, 600, 1200, 780, 30, P('#3b3f4a'))
        rrect(c, 720, 520, 1180, 640, 30, P('#474c58'))
        rrect(c, 670, 580, 740, 790, 24, P('#33363f'))
        rrect(c, 1160, 580, 1230, 790, 24, P('#33363f'))
        # fridge with notes (right)
        rrect(c, 1640, 300, 1860, 800, 10, P('#c9ccd2'))
        c.drawLine(1640, 480, 1860, 480, P('#9aa0aa', stroke=4))
        rrect(c, 1690, 340, 1790, 420, 3, P('#f2e7b8'))
        c.drawOval(skia.Rect(520, 860, 1400, 990), P('#2a2622', 0.7))
    return cached('apt', f)


def apt(c, t, tv=1.0, dawn=0.0):
    draw_img(c, apt_bg(), 0, 0)
    if dawn > 0:
        c.drawRect(skia.Rect(1246, 186, 1544, 454), P('#8a7a96', 0.6 * dawn))
    if tv > 0:
        fl = 0.75 + 0.25 * noise1(t * 5, 2)
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 1150, 1000, [('#7fa6ff', 0.20 * tv * fl), ('#7fa6ff', 0)])))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 560, 1250, [('#000000', 0), ('#000000', 0.55)], [0.35, 1])))


def bedroom_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=lin(0, 0, 0, H, ['#14161b', '#1b1e25', '#0d0e11'])))
        rrect(c, 260, 150, 560, 420, 6, P('#262a31'))
        c.drawRect(skia.Rect(276, 166, 544, 404), P('#0a0f1c'))
        c.drawCircle(470, 230, 18, P('#e6ebf2', 0.7))
        # bed
        rrect(c, 520, 600, 1500, 760, 20, P('#2f3340'))
        rrect(c, 540, 560, 1480, 640, 24, P('#d4d7de'))
        rrect(c, 560, 520, 760, 600, 30, P('#e8eaee'))
        rrect(c, 500, 480, 540, 800, 8, P('#26221e'))
        rrect(c, 1480, 560, 1520, 800, 8, P('#26221e'))
        # nightstand
        rrect(c, 1560, 620, 1760, 800, 8, P('#2b2520'))
        c.drawRect(skia.Rect(0, 800, W, H), P('#100e0c'))
    return cached('bedroom', f)


def bedroom(c, t, moon=1.0):
    draw_img(c, bedroom_bg(), 0, 0)
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(410, 280, 700, [('#9fb4d8', 0.10 * moon), ('#9fb4d8', 0)])))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 560, 1250, [('#000000', 0), ('#000000', 0.55)], [0.35, 1])))


def street(c, t, ground=820, light_x=900, dawn=0.0):
    vgrad(c, [mix('#05070c', '#3a3550', dawn), mix('#0c1018', '#8a6f7a', dawn)], y1=ground)
    c.drawRect(skia.Rect(0, ground, W, H), P(shader=lin(0, ground, 0, H, ['#16181c', '#07080a'])))
    # houses / blocks
    rr = random.Random(3)
    x = -40
    while x < W:
        w = rr.uniform(220, 360)
        h = rr.uniform(260, 420)
        c.drawRect(skia.Rect(x, ground - h, x + w - 20, ground), P('#0e1117'))
        for wy in range(int(ground - h + 40), int(ground - 80), 90):
            for wx in range(int(x + 30), int(x + w - 60), 90):
                if rr.random() < 0.25:
                    c.drawRect(skia.Rect(wx, wy, wx + 36, wy + 46), P('#ffd98a', 0.35))
        x += w
    c.drawRect(skia.Rect(0, ground, W, ground + 14), P('#24272d'))
    streetlight(c, light_x, ground, t)


def carwash(c, t):
    vgrad(c, ['#2b3550', '#6a6e8a', '#b08a7a'], [0, 0.6, 1], y1=760)
    c.drawRect(skia.Rect(0, 760, W, H), P(shader=lin(0, 760, 0, H, ['#3a3d44', '#1a1c20'])))
    # the bay
    c.drawRect(skia.Rect(120, 220, 1800, 260), P('#c9ccd2'))
    text(c, 'CAR WASH', 960, 252, 34, 'black', '#22252c')
    for x in (160, 1760):
        c.drawRect(skia.Rect(x - 16, 260, x + 16, 780), P('#8d929c'))
    # a car
    cx, cy = 960, 700
    rrect(c, cx - 380, cy - 90, cx + 380, cy + 30, 40, P('#5f6f86'))
    rrect(c, cx - 220, cy - 200, cx + 200, cy - 70, 50, P('#5f6f86'))
    rrect(c, cx - 190, cy - 180, cx + 170, cy - 90, 30, P('#1a2232'))
    for wx in (cx - 240, cx + 240):
        c.drawCircle(wx, cy + 36, 66, P('#14171d'))
        c.drawCircle(wx, cy + 36, 26, P('#8a93a3'))
    rp = random.Random(9)
    for i in range(40):
        bx = cx - 360 + rp.uniform(0, 720)
        by = cy - 200 + rp.uniform(0, 220)
        c.drawCircle(bx, by + math.sin(t * 2 + i) * 3, rp.uniform(8, 22), P('#ffffff', 0.35))


def interrog_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, H), P('#0d0f13'))
        c.drawRect(skia.Rect(0, 0, W, 720), P(shader=lin(0, 0, 0, 720, ['#1a1d23', '#23272e'])))
        rrect(c, 1380, 200, 1760, 440, 6, P('#0a0c10'))
        c.drawRect(skia.Rect(1392, 212, 1748, 428), P('#141a22'))
        c.drawRect(skia.Rect(0, 700, W, H), P('#121418'))
        # table
        p = skia.Path()
        p.addPoly([(380, 700), (1540, 700), (1700, 860), (220, 860)], True)
        c.drawPath(p, P('#3b3e45'))
        c.drawRect(skia.Rect(220, 860, 1700, 890), P('#2a2c31'))
    return cached('interrog', f)


def interrog_table(c):
    p = skia.Path()
    p.addPoly([(380, 700), (1540, 700), (1700, 860), (220, 860)], True)
    c.drawPath(p, P(shader=lin(0, 700, 0, 860, ['#45484f', '#33363c'])))
    c.drawRect(skia.Rect(220, 860, 1700, 890), P('#24262b'))


def interrog(c, t, lamp=1.0):
    draw_img(c, interrog_bg(), 0, 0)
    c.drawLine(960, 0, 960, 140, P('#111111', stroke=6))
    p = skia.Path()
    p.addPoly([(900, 170), (1020, 170), (990, 140), (930, 140)], True)
    c.drawPath(p, P('#2a2d33'))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 620, 900, [('#ffe7b0', 0.22 * lamp), ('#ffe7b0', 0)])))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 560, 1250, [('#000000', 0), ('#000000', 0.6)], [0.3, 1])))


def church(c, t, ground=820):
    vgrad(c, ['#5a6270', '#8a909a'], y1=ground)
    c.drawRect(skia.Rect(0, ground, W, H), P('#2c2f35'))
    c.drawRect(skia.Rect(1000, 300, 1700, ground), P('#4a4440'))
    p = skia.Path()
    p.addPoly([(980, 310), (1350, 120), (1720, 310)], True)
    c.drawPath(p, P('#3c3733'))
    c.drawRect(skia.Rect(1300, 60, 1400, 300), P('#3c3733'))
    rrect(c, 1270, 520, 1430, ground, 70, P('#241f1c'))
    for i in range(4):
        c.drawRect(skia.Rect(1200 - i * 30, ground - 12 * (i + 1) + 12, 1500 + i * 30, ground - 12 * i + 12), P('#5a5550'))
    for wx in (1100, 1560):
        rrect(c, wx - 40, 420, wx + 40, 600, 40, P('#d9c48a', 0.5))
    rp = random.Random(2)
    for i in range(60):
        x = (rp.uniform(0, W) + t * 20) % W
        y = (rp.uniform(0, H) + t * 60 * rp.uniform(0.7, 1.3)) % H
        c.drawLine(x, y, x - 4, y + 18, P('#cfd6e0', 0.25, stroke=2))


def court(c, t):
    fill(c, '#16120f')
    c.drawRect(skia.Rect(0, 0, W, 700), P(shader=lin(0, 0, 0, 700, ['#2a211b', '#3a2d24'])))
    for x in range(100, W, 260):
        c.drawRect(skia.Rect(x, 80, x + 30, 700), P('#4a3a2e'))
    rrect(c, 560, 420, 1360, 820, 10, P('#4a3626'))
    rrect(c, 540, 400, 1380, 440, 8, P('#5a4330'))
    person(c, 960, 520, 260, body='#121214', band=False, pose=dict(rarm=30, rarm2=60, larm=-30, larm2=-60))
    c.drawCircle(960, 230, 70, P('#c9a23a', 0.7, stroke=6))
    c.drawRect(skia.Rect(0, 820, W, H), P('#100d0b'))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 1200, [('#000000', 0), ('#000000', 0.5)], [0.4, 1])))


def cell_bg():
    def f(c):
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=lin(0, 0, 0, H, ['#2a2d31', '#1d1f23', '#121316'])))
        for x in range(0, W, 120):
            for y in range(0, 800, 60):
                c.drawRect(skia.Rect(x + (60 if (y // 60) % 2 else 0), y, x + (60 if (y // 60) % 2 else 0) + 116, y + 56), P('#33363b', 0.5))
        c.drawRect(skia.Rect(0, 800, W, H), P('#18191c'))
        rrect(c, 860, 140, 1060, 230, 4, P('#0c0e12'))
        c.drawRect(skia.Rect(872, 152, 1048, 218), P('#3a4a66'))
        # bunk
        c.drawRect(skia.Rect(300, 380, 1000, 420), P('#5a5f68'))
        c.drawRect(skia.Rect(300, 640, 1000, 680), P('#5a5f68'))
        rrect(c, 310, 350, 990, 384, 10, P('#8a8f96'))
        rrect(c, 310, 608, 990, 642, 10, P('#8a8f96'))
        for x in (300, 990):
            c.drawRect(skia.Rect(x, 330, x + 14, 800), P('#4a4f58'))
        # toilet/sink
        rrect(c, 1380, 620, 1520, 800, 20, P('#9aa0a8'))
    return cached('cell', f)


def cell(c, t, bars=1.0):
    draw_img(c, cell_bg(), 0, 0)
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 200, 900, [('#a9c0e8', 0.10), ('#a9c0e8', 0)])))
    if bars > 0:
        for x in range(40, W, 110):
            c.drawRect(skia.Rect(x, 0, x + 14, H), P('#0b0c0e', 0.85 * bars))
        c.drawRect(skia.Rect(0, 60, W, 76), P('#0b0c0e', 0.85 * bars))


def shop(c, t):
    fill(c, '#15171b')
    c.drawRect(skia.Rect(0, 780, W, H), P('#0e0f11'))
    for x in range(200, W, 400):
        c.drawLine(x, 0, x, 120, P('#111111', stroke=4))
        c.drawCircle(x, 130, 26, P('#ffe7b0', 0.9))
        c.drawCircle(x, 300, 300, P('#ffe7b0', 0.06, blur=60))
    # engine block on a stand
    ex, ey = 1180, 560
    c.drawRect(skia.Rect(ex - 20, ey + 120, ex + 20, 780), P('#3a3d44'))
    c.drawRect(skia.Rect(ex - 160, 760, ex + 160, 780), P('#3a3d44'))
    rrect(c, ex - 220, ey - 120, ex + 220, ey + 130, 18, P('#4e5560'))
    for i in range(4):
        rrect(c, ex - 190 + i * 98, ey - 190, ex - 110 + i * 98, ey - 110, 10, P('#666e7a'))
    c.drawCircle(ex - 240, ey + 30, 60, P('#3c424c'))
    c.drawCircle(ex - 240, ey + 30, 24, P('#8a93a3'))


def gate_scene(c, t, open_=0.0, sun=1.0, ground=800):
    vgrad(c, ['#2a3550', mix('#6a6e8a', '#e8a97a', 0.5 * sun), mix('#b08a7a', '#ffd9a0', sun)], [0, 0.6, 1], y1=ground)
    c.drawCircle(1500, ground - 60, 110, P('#ffe2a8', 0.9 * sun))
    c.drawCircle(1500, ground - 60, 260, P('#ffd59a', 0.25 * sun, blur=60))
    c.drawRect(skia.Rect(0, ground, W, H), P(shader=lin(0, ground, 0, H, ['#3a3633', '#191715'])))
    # fence
    for x in range(-20, W, 60):
        c.drawLine(x, ground - 420, x, ground, P('#1b1d22', stroke=6))
    c.drawLine(0, ground - 420, W, ground - 420, P('#1b1d22', stroke=8))
    for x in range(0, W, 40):
        c.drawCircle(x, ground - 440, 14, P('#1b1d22', stroke=3))
    # gate opening in the middle
    gw = 300
    off = gw * eio(clamp(open_))
    c.drawRect(skia.Rect(960 - gw, ground - 420, 960 + gw, ground), P(shader=lin(0, ground - 420, 0, ground, [mix('#6a6e8a', '#e8a97a', 0.5 * sun), '#3a3633'])))
    for side in (-1, 1):
        x0 = 960 + side * off
        x1 = x0 + side * gw
        c.drawRect(skia.Rect(min(x0, x1), ground - 430, max(x0, x1), ground), P('#24272d'))
        for x in range(int(min(x0, x1)) + 20, int(max(x0, x1)), 36):
            c.drawLine(x, ground - 430, x, ground, P('#3a3e46', stroke=5))


def car_side(c, x, y, s, t, color='#5f6f86', moving=True, people=()):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    rrect(c, -260, -60, 260, 30, 30, P(color))
    rrect(c, -150, -150, 140, -50, 40, P(color))
    rrect(c, -130, -136, 120, -64, 22, P('#141a24'))
    for i, (px, body) in enumerate(people):
        c.drawCircle(px, -104, 20, P('#b9c1cd'))
        rrect(c, px - 18, -86, px + 18, -64, 8, P(body))
    for wx in (-160, 160):
        c.drawCircle(wx, 34, 46, P('#14171d'))
        c.drawCircle(wx, 34, 18, P('#8a93a3'))
        if moving:
            a = t * 12
            c.drawLine(wx, 34, wx + math.cos(a) * 16, 34 + math.sin(a) * 16, P('#2a2f38', stroke=5))
    c.restore()


# ======================= UI cards =======================
def phone_chat(c, st, title, msgs, x=960, y=470, s=1.3, clock=None, lit=1.0):
    """msgs: list of (side 'in'/'out', text, t0). Bubbles pop in at t0 (shot time)."""
    c.save()
    phone_screen(c, x, y, s, glow=lit)
    c.drawRect(skia.Rect(-138, -288, 138, 288), P(shader=lin(0, -288, 0, 288, ['#151a26', '#0b0e16'])))
    rrect(c, -138, -288, 138, -210, 0, P('#1f2533'))
    text(c, title, 0, -232, 30, 'black', '#ffffff')
    if clock:
        text(c, clock, 0, -258, 18, 'bold', DIM)
    yy = -170
    for side, msg, t0 in msgs:
        k = back((st - t0) / 0.3)
        if k <= 0:
            continue
        lines = wrap(msg, 22, 180, 'bold')
        h = 22 + 28 * len(lines)
        wmax = max(tw(l, 22, 'bold') for l in lines) + 32
        c.save()
        if side == 'out':
            c.translate(124 - wmax / 2, yy + h / 2)
        else:
            c.translate(-124 + wmax / 2, yy + h / 2)
        c.scale(k, k)
        rrect(c, -wmax / 2, -h / 2, wmax / 2, h / 2, 16, P(BLUE if side == 'out' else '#2a3142'))
        for j, l in enumerate(lines):
            text(c, l, -wmax / 2 + 16, -h / 2 + 34 + j * 28, 22, 'bold', '#ffffff', align='left')
        c.restore()
        yy += h + 16
    c.restore()


def pyramid(c, st, lit_bottom=False, top_label='???', names=('YOU', 'COLE'), swap=0.0, a=1.0):
    """who works for whom: you at the bottom, Cole in the middle, someone you never meet at the top."""
    tiers = [(960, 340, 1, top_label, '#2a2d36'), (960, 530, 3, names[1], COLE), (960, 720, 7, names[0], GRAY)]
    for i, (cx, cy, n, lab, colr) in enumerate(tiers):
        k = pop(st, 0.1 + i * 0.25, 0.35)
        if k <= 0:
            continue
        sp = 130
        x0 = cx - (n - 1) * sp / 2
        for j in range(n):
            xx = x0 + j * sp
            mine = (i == 2 and j == 3)
            body = colr if (i != 2 or mine) else '#4a4f5a'
            al = a * k
            if i == 2 and not mine and swap > 0:
                al *= 1 - 0.7 * clamp(math.sin(st * 3 + j) * swap)
            if i == 0:
                c.drawCircle(xx, cy, 90, P(RED, 0.18 * al, blur=24))
            person(c, xx, cy + 80, 150, body=body, band=mine, alpha=al)
            if i == 0:
                text(c, '?', xx, cy - 100, 70, 'anton', RED, al)
        if i == 2 and lit_bottom:
            c.drawCircle(x0 + 3 * sp, cy, 90, P(RED, 0.25 * a * k, blur=20))
        text(c, lab, cx + (n - 1) * sp / 2 + 120, cy + 20, 44, 'anton', '#ffffff', a * k, align='left')
    for i in range(2):
        y0 = 430 + i * 190
        c.drawLine(960, y0, 960, y0 + 20, P('#5a606e', a, stroke=4))


def state_tiles(c, st, lit=32, n=51, cols=13, x0=330, y0=300, sp=105):
    order = list(range(n))
    random.Random(4).shuffle(order)
    on = set(order[:lit])
    for i in range(n):
        k = pop(st, 0.05 + i * 0.012, 0.25)
        if k <= 0:
            continue
        x = x0 + (i % cols) * sp
        y = y0 + (i // cols) * sp
        hit = i in on and st > 0.9 + i * 0.01
        c.save()
        c.translate(x, y)
        c.scale(k, k)
        rrect(c, -42, -42, 42, 42, 10, P(RED if hit else '#262a33'))
        c.restore()


def counter(c, st, v0, v1, x, y, size, dur=1.2, fmt='{:,}', color='#ffffff', f='anton'):
    v = v0 + (v1 - v0) * eout(clamp(st / dur))
    text(c, fmt.format(int(round(v))), x, y, size, f, color, shadow=0.5)


def vig(c, t, a=0.55):
    vignette(c, a)
    grain(c, t)


# ======================= OPEN =======================
def scene_open(C):
    def A(c, t, st):   # detective slides your phone across the table
        interrog(c, t)
        c.save()
        cam(c, 960, 600, 1.0 + 0.04 * st)
        other(c, 520, 980, 560, body=AGENT, pose=dict(rarm=70, rarm2=80))
        you(c, 1420, 980, 560, flip=True, pose=POSE_SLUMP)
        interrog_table(c)
        k = eout(clamp((st - 0.3) / 1.4))
        phone_obj(c, lerp(700, 1080, k), 770, 0.9, rot=80, lit=0.6)
        c.restore()
        vig(c, t, 0.6)

    def B(c, t, st):   # a text you sent at 2 AM
        dark_card(c, '#141a26')
        phone_chat(c, st, 'JORDAN', [('in', 'you up? my back is killing me', 0.1), ('out', 'omw. 2 min', 0.7)],
                   s=1.35, clock='2:04 AM')
        clock_card(c, '2:04 AM', 1500, 480, 90, clamp(st / 0.3))
        vig(c, t)

    def Cc(c, t, st):  # the person you sent it to is dead
        dark_card(c, '#0f1116')
        a = 1 - 0.6 * clamp((st - 0.8) / 1.2)
        c.save()
        cam(c, 960, 470, 1.0 + 0.05 * st)
        jordan(c, 960, 760, 420, alpha=a)
        c.restore()
        big_label(c, 'JORDAN', 960, 860, 70, clamp(st / 0.4), '#ffffff')
        vig(c, t, 0.7)

    def D(c, t, st):   # 20 years, minimum
        dark_card(c, '#22141a')
        k = back(st / 0.45)
        c.save()
        c.translate(960, 470)
        c.scale(k, k)
        text(c, '20 YEARS', 0, 0, 260, 'anton', '#ffffff', shadow=0.5)
        c.restore()
        stamp_on(c, 'MINIMUM', 960, 700, st, 0.9, 120)
        vig(c, t)

    def E(c, t, st):   # 19, two months
        interrog(c, t, 0.8)
        c.save()
        cam(c, 1100, 600, 1.08 + 0.04 * st)
        you(c, 1100, 980, 560, pose=POSE_SLUMP)
        interrog_table(c)
        c.restore()
        pill_ = pop(st, 0.2)
        if pill_ > 0:
            clock_card(c, 'AGE 19', 560, 420, 90, pill_)
        if st > 1.4:
            clock_card(c, '2 MONTHS SELLING', 560, 580, 60, pop(st, 1.4))
        vig(c, t)

    def F(c, t, st):   # who really paid?
        dark_card(c, '#1a1418')
        for i, (fn, x, h) in enumerate(((mom, 560, 460), (eli, 960, 320), (you, 1360, 460))):
            k = clamp((st - 0.1 - i * 0.25) / 0.4)
            if k > 0:
                fn(c, x, 760, h, alpha=k)
        big_label(c, 'WHO REALLY PAID?', 960, 200, 110, clamp((st - 0.8) / 0.4))
        vig(c, t)

    def G(c, t, st):   # title
        street(c, t)
        fill(c, '#000000', 0.45)
        big_label(c, 'WHAT IF YOU', 960, 360, 110, eout(st / 0.4))
        big_label(c, 'STARTED SELLING DRUGS?', 960, 560, 170, eout((st - 0.2) / 0.4), RED)
        vig(c, t, 0.6)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Cc), (C.cut(3), D), (C.cut(4), E), (C.cut(5), F), (C.cut(6), G)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C1: THE OFFER =======================
def scene_c1(C):
    def A(c, t, st):   # text from a friend, at the car wash
        carwash(c, t)
        c.save()
        cam(c, 700, 620, 1.0 + 0.03 * st)
        you(c, 560, 820, 360, pose=dict(rarm=60 + 20 * math.sin(st * 4), rarm2=90))
        c.restore()
        buzz = math.sin(st * 40) * 4 if st % 1.2 < 0.5 else 0
        c.save()
        phone_chat(c, st, 'COLE', [('in', 'still behind on rent?', 0.4), ('in', 'i know a way', 1.2)], x=1450 + buzz, y=470, s=1.05)
        c.restore()
        vig(c, t, 0.45)

    def B(c, t, st):   # 19, two months behind on rent
        apt(c, t, 0.3)
        c.save()
        cam(c, 1750, 420, 1.0 + 0.10 * eio(clamp(st / 3)))
        doc(c, 960, 470, 620, 520, 'RENT NOTICE', [('PAST DUE:', '!2 MONTHS'), ('UNIT', '#'), ('', '')], rot=-3)
        stamp_on(c, 'LATE', 1100, 620, st, 0.8, 110)
        c.restore()
        clock_card(c, 'AGE 19', 1560, 840, 64, pop(st, 1.4))
        vig(c, t)

    def Cc(c, t, st):  # Cole: easy money
        street(c, t, light_x=820)
        c.save()
        cam(c, 960, 640, 1.04 + 0.04 * st)
        you(c, 820, 820, 380, flip=True)
        cole(c, 1120, 820, 390, pose=dict(rarm=60, rarm2=80))
        c.restore()
        speech(c, 'EASY MONEY', 1160, 330, st, 0.4, 56)
        vig(c, t)

    def D(c, t, st):   # selling for someone above him
        dark_card(c, '#161a24')
        pyramid(c, st)
        big_label(c, "SOMEONE YOU'LL NEVER MEET", 960, 170, 64, clamp((st - 1.0) / 0.4), DIM)
        vig(c, t)

    def E(c, t, st):   # Eli on the couch, homework, 12
        apt(c, t)
        c.save()
        cam(c, 960, 640, 1.0 + 0.05 * st)
        eli(c, 900, 760, 260, pose=POSE_SIT)
        doc(c, 1010, 640, 120, 150, 'MATH', [('', '')], rot=8)
        you(c, 270, 800, 400, pose=dict(larm=10, rarm=-10))
        c.restore()
        if t > C.L(5):
            clock_card(c, 'ELI, 12', 960, 300, 70, pop(t - C.L(5), 0.1))
        vig(c, t)

    def F(c, t, st):   # just until the rent's caught up / almost everyone
        apt(c, t, 0.4)
        c.save()
        cam(c, 960, 600, 1.06 + 0.04 * st)
        you(c, 960, 790, 420, pose=POSE_SLUMP)
        c.restore()
        big_label(c, '"JUST UNTIL THE RENT\'S CAUGHT UP"', 960, 240, 70, clamp(st / 0.4))
        if t > C.L(7):
            stamp_on(c, 'ALMOST EVERYONE', 1420, 560, t - C.L(7), 0.1, 80)
        vig(c, t)

    def G(c, t, st):   # one word: okay
        dark_card(c, '#141a26')
        t0 = st - (t - C.L(9))
        msgs = [('in', 'still behind on rent?', -1), ('in', 'i know a way', -1), ('out', 'okay', t0)]
        phone_chat(c, st, 'COLE', msgs, s=1.35)
        if t < C.L(9):
            typed = 'okay'[:int(clamp((st - 0.3) / 1.2) * 4)]
            rrect(c, 760, 760, 1160, 820, 20, P('#1f2533'))
            text(c, typed + ('|' if int(st * 3) % 2 else ''), 790, 800, 30, 'bold', '#ffffff', align='left')
        vig(c, t)

    def Hh(c, t, st):   # a stranger just got a new worker
        dark_card(c, '#161a24')
        pyramid(c, st + 2, lit_bottom=True)
        big_label(c, 'A NEW WORKER', 960, 170, 80, clamp(st / 0.4), RED)
        vig(c, t)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Cc), (C.cut(3), D), (C.cut(4), E), (C.cut(6), F), (C.cut(8), G), (C.cut(10), Hh)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C2: THE MONEY =======================
def scene_c2(C):
    def A(c, t, st):   # count the money on the bed
        bedroom(c, t)
        c.save()
        cam(c, 960, 620, 1.0 + 0.05 * st)
        you(c, 1200, 760, 360, pose=dict(POSE_SIT, rarm=40, rarm2=60), flip=True)
        rr = random.Random(3)
        for i in range(9):
            k = clamp((st - 0.3 - i * 0.12) / 0.3)
            if k > 0:
                money(c, 700 + rr.uniform(-120, 260), 590 + rr.uniform(-20, 20), 0.8, k, rr.uniform(-25, 25))
        c.restore()
        vig(c, t)

    def B(c, t, st):   # it looks like a lot
        dark_card(c, '#14181a')
        c.save()
        cam(c, 960, 520, 1.0 + 0.12 * eio(clamp(st / 3)))
        rr = random.Random(7)
        for i in range(14):
            money(c, 960 + rr.uniform(-380, 380), 520 + rr.uniform(-160, 160), 1.3, 1, rr.uniform(-30, 30))
        c.restore()
        big_label(c, 'LOOKS LIKE A LOT', 960, 220, 90, clamp(st / 0.4))
        vig(c, t)

    def Cc(c, t, st):  # count the hours
        dark_card(c, '#141826')
        cx, cy, R = 640, 500, 250
        c.drawCircle(cx, cy, R, P('#1a1f2b'))
        c.drawCircle(cx, cy, R, P('#3a4252', stroke=8))
        for i in range(12):
            ang = math.radians(-90 + i * 30)
            c.drawLine(cx + math.cos(ang) * (R - 40), cy + math.sin(ang) * (R - 40), cx + math.cos(ang) * (R - 12), cy + math.sin(ang) * (R - 12), P('#ffffff', 0.7, stroke=6))
        ang = math.radians(-90 + st * 360)
        c.drawLine(cx, cy, cx + math.cos(ang) * (R - 60), cy + math.sin(ang) * (R - 60), P(RED, stroke=10))
        ang2 = math.radians(-90 + st * 30)
        c.drawLine(cx, cy, cx + math.cos(ang2) * (R - 110), cy + math.sin(ang2) * (R - 110), P('#ffffff', stroke=14))
        big_label(c, 'LATE NIGHTS', 1320, 420, 110, eout(st / 0.4))
        big_label(c, 'WAITING', 1320, 560, 90, eout((st - 0.5) / 0.4), DIM)
        phone_obj(c, 1300, 760, 0.7, lit=0.5 + 0.5 * (int(st * 2) % 2))
        vig(c, t)

    def D(c, t, st):   # economists studied the real books
        dark_card(c, '#1a1712')
        c.save()
        cam(c, 960, 480, 1.0 + 0.05 * st)
        doc(c, 960, 480, 760, 600, "A DRUG GANG'S REAL BOOKS", [('INCOME', '#'), ('WAGES', '#'), ('WHO GETS PAID', '!?')],
            sub='ECONOMIC STUDY, CHICAGO, 1990s', k_rows=clamp(st / 1.5))
        c.restore()
        if t > C.L(4):
            big_label(c, 'WHO GOT RICH?', 960, 860 - 40, 80, clamp((t - C.L(4)) / 0.3), RED)
        vig(c, t)

    def E(c, t, st):   # street sellers: less than minimum wage
        dark_card(c, '#14161c')
        text(c, 'PAY PER HOUR', 960, 340, 60, 'anton', '#ffffff', eout(st / 0.3))
        k = eout(clamp((st - 0.3) / 1.0))
        text(c, 'MINIMUM WAGE', 320, 500, 40, 'black', DIM, align='left')
        bar_h(c, 320, 520, 1100, 60, 1.0 * k, '#5a606e')
        text(c, 'STREET SELLERS', 320, 680, 40, 'black', '#ffffff', align='left')
        bar_h(c, 320, 700, 1100, 60, 0.72 * k, RED)
        stamp_on(c, 'LESS', 1300, 760, st, 1.4, 90)
        src(c, 'Levitt & Venkatesh, economic study of one drug-selling gang (2000)', clamp(st / 0.6))
        vig(c, t)

    def F(c, t, st):   # the few at the top
        dark_card(c, '#1a1610')
        pyramid(c, st + 2)
        c.drawCircle(960, 330, 140, P('#ffd98a', 0.25 * clamp(st / 0.6), blur=30))
        big_label(c, 'THE FEW AT THE TOP', 960, 160, 70, clamp(st / 0.4), '#ffd98a')
        vig(c, t)

    def G(c, t, st):   # easy to replace
        dark_card(c, '#161a24')
        pyramid(c, st + 2, swap=1.0, lit_bottom=True)
        big_label(c, 'EASY TO REPLACE', 960, 170, 80, clamp(st / 0.4), RED)
        vig(c, t)

    def Hh(c, t, st):   # rent paid, sneakers for Eli
        apt(c, t)
        c.save()
        cam(c, 900, 620, 1.04 + 0.03 * st)
        k = clamp((st - 0.5) / 0.4)
        pose = {kk: lerp(DEFAULT_POSE.get(kk, 0), v, k) for kk, v in POSE_ARMS_UP.items()}
        eli(c, 860, 800, 280, pose=pose)
        rrect(c, 960, 720, 1120, 800, 10, P('#e6e8ec'))
        rrect(c, 960, 700, 1120, 730, 8, P(RED))
        you(c, 560, 800, 400)
        c.restore()
        stamp_on(c, 'RENT: PAID', 1500, 330, st, 0.3, 70, GREEN, rot=-6)
        vig(c, t)

    def I(c, t, st):   # pills that look exactly like the real thing
        dark_card(c, '#121622')
        c.save()
        cam(c, 960, 500, 1.0 + 0.03 * st)
        rr = random.Random(11)
        for i in range(9):
            pill(c, 960 + (i % 3 - 1) * 140 + rr.uniform(-10, 10), 500 + (i // 3 - 1) * 120, 46, a=clamp((st - i * 0.06) / 0.3), rot=rr.uniform(0, 180))
        c.restore()
        big_label(c, 'LOOK EXACTLY LIKE THE REAL THING', 960, 200, 70, clamp(st / 0.4))
        if t > C.L(10):
            big_label(c, "WHAT'S IN THEM?", 960, 800, 80, clamp((t - C.L(10)) / 0.3), RED)
        vig(c, t)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Cc), (C.cut(3), D), (C.cut(5), E), (C.cut(6), F), (C.cut(7), G),
             (C.cut(8), Hh), (C.cut(9), I)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C3: THE PILLS =======================
def scene_c3(C):
    def A(c, t, st):   # look exactly like prescriptions
        dark_card(c, '#121622')
        for x, lab, colr in ((620, 'REAL', GREEN), (1300, 'FAKE', RED)):
            c.save()
            cam(c, x, 500, 1.0 + 0.05 * st)
            pill(c, x, 500, 150)
            c.restore()
            k = clamp((st - 1.2) / 0.3) if lab == 'FAKE' else clamp((st - 0.6) / 0.3)
            text(c, lab, x, 780, 80, 'anton', colr, k)
        text(c, '=', 960, 540, 160, 'anton', '#ffffff', clamp((st - 0.3) / 0.3))
        vig(c, t)

    def B(c, t, st):   # nobody here is a pharmacist
        street(c, t, light_x=1100)
        c.save()
        cam(c, 1150, 600, 1.05 + 0.05 * st)
        you(c, 1180, 820, 380, pose=POSE_PHONE_LOOK)
        c.restore()
        big_label(c, 'NO PHARMACIST', 700, 300, 100, clamp(st / 0.4))
        big_label(c, 'NO LAB. NO LABEL.', 700, 420, 60, clamp((st - 0.6) / 0.4), DIM)
        vig(c, t)

    def Cc(c, t, st):  # DEA warning
        dark_card(c, '#1a1414')
        c.save()
        cam(c, 960, 480, 1.0 + 0.04 * st)
        doc(c, 960, 480, 820, 560, 'DEA PUBLIC SAFETY ALERT', [('FAKE PILLS', '!LOOK IDENTICAL'), ('TO', 'REAL MEDICINE'), ('', '')],
            k_rows=clamp(st / 1.2))
        c.restore()
        src(c, 'DEA, Counterfeit Pills', clamp(st / 0.5))
        vig(c, t)

    def D(c, t, st):   # guess
        guess_card(c, st, 'HOW MANY FAKE FENTANYL PILLS', 'CARRY A DOSE THAT CAN KILL?')

    def E(c, t, st):   # 6 out of 10
        dark_card(c, '#121622')
        for i in range(10):
            x = 520 + (i % 5) * 220
            y = 410 + (i // 5) * 200
            k = clamp((st - 0.1 - i * 0.06) / 0.3)
            red = i < 6 and st > 0.9 + i * 0.12
            pill(c, x, y, 80, RED if red else PILL, k)
        text(c, '6 OUT OF 10', 960, 260, 110, 'anton', '#ffffff', clamp((st - 1.2) / 0.3), shadow=0.5)
        src(c, 'DEA lab testing of fentanyl pills, 2022', clamp(st / 0.6))
        if t > C.L(5):
            big_label(c, 'MOST OF THEM', 960, 770, 70, clamp((t - C.L(5)) / 0.3), RED)
        vig(c, t)

    def F(c, t, st):   # 2 mg, tip of a pencil
        dark_card(c, '#14161c')
        c.save()
        cam(c, 1100, 520, 1.0 + 0.15 * eio(clamp(st / 3)))
        c.save()
        c.translate(1180, 520)
        c.rotate(-30)
        rrect(c, 0, -26, 620, 26, 6, P('#e8b84a'))
        p = skia.Path()
        p.addPoly([(0, -26), (0, 26), (-90, 0)], True)
        c.drawPath(p, P('#e9d3a8'))
        p2 = skia.Path()
        p2.addPoly([(-62, -8), (-62, 8), (-90, 0)], True)
        c.drawPath(p2, P('#2a2a2a'))
        c.restore()
        c.drawCircle(1102, 566, 7, P('#f2f2f2'))
        c.restore()
        text(c, '2 MG', 600, 520, 200, 'anton', RED, eout(st / 0.4), shadow=0.5)
        text(c, 'CAN KILL', 600, 640, 70, 'anton', '#ffffff', eout((st - 0.3) / 0.4))
        src(c, 'DEA: about 2 milligrams of fentanyl is a potentially deadly dose', clamp(st / 0.6))
        vig(c, t)

    def G(c, t, st):   # they know what they're buying / they don't
        street(c, t, light_x=900)
        c.save()
        cam(c, 960, 640, 1.02 + 0.03 * st)
        you(c, 980, 820, 380, pose=POSE_PHONE_LOOK)
        c.restore()
        a = clamp(st / 0.4)
        big_label(c, 'THEY KNOW WHAT', 960, 170, 80, a)
        big_label(c, "THEY'RE BUYING", 960, 270, 80, a)
        if t > C.L(8):
            k = clamp((t - C.L(8)) / 0.3)
            c.drawLine(560, 200, 1360, 240, P(RED, k, stroke=14))
            big_label(c, "NEITHER DO YOU", 960, 390, 90, k, RED)
        vig(c, t)

    def Hh(c, t, st):   # Eli asks; you say work
        apt(c, t, 0.6)
        c.save()
        cam(c, 700, 620, 1.04 + 0.03 * st)
        eli(c, 900, 800, 270, flip=True)
        you(c, 360, 800, 400, pose=dict(rarm=20))
        c.restore()
        speech(c, 'WHERE DO YOU GO AT NIGHT?', 1000, 420, st, 0.2, 40)
        speech(c, 'WORK.', 360, 300, st, 1.6, 50)
        vig(c, t)

    def I(c, t, st):   # 2 AM, phone lights up
        bedroom(c, t, 0.5)
        fill(c, '#000000', 0.35)
        lit = 0.0 if st < 0.8 else (0.6 + 0.4 * math.sin(st * 6))
        phone_obj(c, 1660, 600, 0.9, rot=90, lit=lit)
        you(c, 900, 600, 380, rot=-90, pose=POSE_LIE)
        clock_card(c, '2:04 AM', 1660, 400, 80, pop(st, 0.8))
        vig(c, t, 0.7)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Cc), (C.cut(3), D), (C.cut(4), E), (C.cut(6), F), (C.cut(7), G),
             (C.cut(9), Hh), (C.cut(10), I)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C4: 2 AM =======================
def scene_c4(C):
    def A(c, t, st):   # 2 AM, a new text
        dark_card(c, '#141a26')
        phone_chat(c, st, 'JORDAN', [('in', 'hey its jordan', 0.3), ('in', 'you up? my back is killing me', 0.9)], s=1.35, clock='2:04 AM')
        clock_card(c, '2:04 AM', 1500, 480, 90, pop(st, 0.1))
        vig(c, t)

    def B(c, t, st):   # Jordan, school, hurt his back at work
        dark_card(c, '#1a1712')
        sepia_begin(c)
        c.save()
        cam(c, 960, 520, 1.0 + 0.04 * st)
        rrect(c, 560, 270, 1360, 830, 10, P('#d9c7a0'))
        rrect(c, 590, 300, 1330, 770, 6, P('#7a8a96'))
        you(c, 820, 740, 380)
        jordan(c, 1100, 740, 390, pose=dict(larm=-60, larm2=-80))
        c.restore()
        c.restore()
        big_label(c, 'JORDAN', 960, 190, 80, clamp(st / 0.4))
        if st > 1.6:
            clock_card(c, 'HURT HIS BACK AT WORK', 960, 900 - 70, 46, pop(st, 1.6))
        vig(c, t)

    def Cc(c, t, st):  # prescription stopped
        dark_card(c, '#14161c')
        c.save()
        cam(c, 960, 480, 1.0 + 0.04 * st)
        doc(c, 960, 480, 640, 560, 'PRESCRIPTION', [('PATIENT', '#'), ('REFILLS', '!0'), ('', '')])
        c.restore()
        stamp_on(c, 'STOPPED', 980, 560, st, 0.6, 110)
        vig(c, t)

    def D(c, t, st):   # you're tired
        bedroom(c, t, 0.4)
        fill(c, '#000000', 0.3)
        c.save()
        cam(c, 1000, 600, 1.05 + 0.04 * st)
        you(c, 1000, 640, 380, pose=POSE_SLUMP)
        phone_obj(c, 1150, 520, 0.6, lit=1.0)
        c.restore()
        big_label(c, 'ALMOST NO.', 960, 220, 100, clamp(st / 0.4))
        vig(c, t, 0.7)

    def E(c, t, st):   # two minutes, lifesaver
        street(c, t, light_x=820)
        c.save()
        cam(c, 960, 700, 0.9 + 0.04 * st)
        you(c, 900, 820, 300, flip=False)
        jordan(c, 1080, 820, 310, flip=True, pose=dict(rarm=40, rarm2=60))
        c.restore()
        clock_card(c, '2 MINUTES', 1500, 300, 70, pop(st, 0.2))
        speech(c, "YOU'RE A LIFESAVER", 1080, 440, st, 1.8, 40)
        vig(c, t)

    def F(c, t, st):   # you sleep fine
        bedroom(c, t, 1.0)
        fill(c, '#000000', 0.25)
        you(c, 950, 560, 360, rot=-90, pose=POSE_LIE)
        for i in range(3):
            k = ((st * 0.6 + i / 3) % 1.0)
            text(c, 'z', 900 + k * 120, 420 - k * 160, 40 + 30 * k, 'anton', '#ffffff', 0.6 * (1 - k))
        vig(c, t, 0.7)

    def G(c, t, st):   # Jordan doesn't wake up: one dark window at dawn
        street(c, t, light_x=300, dawn=clamp(st / 4))
        c.save()
        cam(c, 1300, 500, 1.0 + 0.12 * eio(clamp(st / 3)))
        c.drawRect(skia.Rect(1100, 300, 1500, 820), P('#14171d'))
        p = skia.Path()
        p.addPoly([(1080, 310), (1300, 180), (1520, 310)], True)
        c.drawPath(p, P('#101318'))
        for i, (wx, wy) in enumerate(((1180, 400), (1360, 400), (1180, 580))):
            rrect(c, wx, wy, wx + 90, wy + 110, 4, P('#ffd98a', 0.35))
        rrect(c, 1360, 580, 1450, 690, 4, P('#05060a'))
        c.restore()
        vig(c, t, 0.65)

    def Hh(c, t, st):   # 911 at 7 AM, too late
        street(c, t, light_x=300, dawn=1.0)
        fl = 0.5 + 0.5 * math.sin(st * 10)
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1300, 700, 900, [(RED if fl > 0.5 else BLUE, 0.22), ('#000000', 0)])))
        c.save()
        c.translate(0, 0)
        phone_chat(c, st, 'CALLING', [], x=560, y=470, s=1.0, clock='7:02 AM')
        text(c, '911', 560, 470, 110, 'anton', '#ffffff', shadow=0.4)
        for i in range(3):
            c.drawCircle(500 + i * 60, 560, 10, P('#ffffff', 0.9 if int(st * 3) % 3 >= i else 0.25))
        c.restore()
        big_label(c, 'TOO LATE', 1300, 300, 110, clamp((st - 2.0) / 0.4))
        vig(c, t)

    def I(c, t, st):   # about 70,000 overdose deaths in 2025
        dark_card(c, '#22141a')
        counter(c, st, 0, 70000, 960, 500, 260, dur=1.4)
        headline(c, 'OVERDOSE DEATHS IN AMERICA, 2025', 960, 640, 56, '#ffffff', clamp((st - 0.3) / 0.4), 'black')
        src(c, 'CDC, provisional estimate: 69,973 (2025)', clamp(st / 0.6))
        vig(c, t)

    def J(c, t, st):   # every one had a last text
        dark_card(c, '#121622')
        for i in range(40):
            k = clamp((st - i * 0.04) / 0.3)
            x = 330 + (i % 10) * 140
            y = 300 + (i // 10) * 150
            phone_obj(c, x, y, 0.55, lit=0.6 * k, a=k)
        big_label(c, 'EVERY ONE HAD A LAST TEXT', 960, 900 - 60, 70, clamp((st - 0.8) / 0.4))
        vig(c, t)

    def K(c, t, st):   # the other end was you
        dark_card(c, '#22141a')
        phone_chat(c, st, 'JORDAN', [('in', 'you up? my back is killing me', -1), ('out', 'omw. 2 min', -1), ('in', 'thanks', -1)],
                   x=700, s=1.3, clock='2:04 AM')
        k = clamp((st - 0.6) / 0.4)
        big_label(c, 'THE OTHER END', 1400, 420, 90, k)
        big_label(c, 'WAS YOU', 1400, 560, 130, clamp((st - 1.0) / 0.4), RED)
        vig(c, t)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Cc), (C.cut(3), D), (C.cut(4), E), (C.cut(5), F), (C.cut(6), G),
             (C.cut(7), Hh), (C.cut(8), I), (C.cut(9), J), (C.cut(10), K)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C5: THE FUNERAL =======================
def scene_c5(C):
    def A(c, t, st):   # Cole calls, calm
        dark_card(c, '#161a24')
        c.save()
        phone_screen(c, 960, 470, 1.3)
        c.drawRect(skia.Rect(-138, -288, 138, 288), P('#10141e'))
        text(c, 'COLE', 0, -120, 50, 'anton', '#ffffff')
        text(c, 'INCOMING CALL', 0, -70, 22, 'bold', DIM)
        r = 50 + 20 * ((st * 1.2) % 1.0)
        c.drawCircle(0, 160, r, P(GREEN, 0.4 * (1 - (st * 1.2) % 1.0), stroke=6))
        c.drawCircle(0, 160, 44, P(GREEN))
        c.restore()
        vig(c, t)

    def B(c, t, st):   # nobody knows, keep working
        street(c, t, light_x=1300)
        c.save()
        cam(c, 1300, 640, 1.05 + 0.03 * st)
        cole(c, 1300, 820, 400, pose=dict(rarm=35, rarm2=170))
        c.restore()
        speech(c, 'NOBODY KNOWS. KEEP WORKING.', 1100, 330, st, 0.2, 44)
        vig(c, t)

    def Cc(c, t, st):  # funeral Saturday, Eli asks
        apt(c, t, 0.2)
        c.save()
        cam(c, 800, 600, 1.04 + 0.03 * st)
        eli(c, 900, 800, 270, flip=True, pose=dict(rarm=70, rarm2=90))
        doc(c, 1010, 520, 160, 200, 'SAT', [('', '')], rot=6)
        you(c, 400, 800, 400)
        c.restore()
        speech(c, 'ARE YOU GOING?', 920, 380, st, 0.6, 42)
        vig(c, t)

    def D(c, t, st):   # outside the church, can't go in
        church(c, t)
        c.save()
        cam(c, 900, 640, 1.0 + 0.04 * st)
        you(c, 560, 830, 360)
        for i in range(3):
            k = clamp(st / 4 - i * 0.15)
            other(c, 1240 + i * 70, 820, 300, body='#202228', alpha=max(0.0, 1 - k))
        c.restore()
        if t > C.L(4):
            big_label(c, "YOU CAN'T GO IN", 700, 260, 90, clamp((t - C.L(4)) / 0.3))
        vig(c, t, 0.5)

    def E(c, t, st):   # stop answering Cole
        dark_card(c, '#161a24')
        c.save()
        phone_screen(c, 960, 470, 1.3)
        c.drawRect(skia.Rect(-138, -288, 138, 288), P('#10141e'))
        text(c, 'COLE', 0, -200, 40, 'anton', '#ffffff')
        n = min(12, int(st * 3) + 1)
        text(c, '%d MISSED CALLS' % n, 0, -150, 26, 'black', RED)
        for i in range(min(n, 7)):
            rrect(c, -120, -110 + i * 52, 120, -70 + i * 52, 10, P('#1f2533'))
            text(c, 'Cole', -100, -82 + i * 52, 22, 'bold', '#ffffff', align='left')
        c.restore()
        vig(c, t)

    def F(c, t, st):   # the hardest part is still coming
        dark_card(c, '#22141a')
        big_label(c, 'THE HARDEST PART', 960, 420, 120, eout(st / 0.4))
        big_label(c, 'IS STILL COMING', 960, 580, 120, eout((st - 0.3) / 0.4), RED)
        rr = int(st * 2) % 2
        c.drawCircle(960, 760, 16, P('#ffffff', 0.9 if rr else 0.2))
        vig(c, t)

    def G(c, t, st):   # 31 states + DC
        dark_card(c, '#14161c')
        state_tiles(c, st)
        text(c, '31 STATES + DC', 960, 220, 100, 'anton', '#ffffff', clamp((st - 0.6) / 0.4), shadow=0.5)
        text(c, 'A DRUG SALE THAT ENDS IN A DEATH = ITS OWN HOMICIDE CRIME', 960, 820, 34, 'black', DIM, clamp((st - 1.2) / 0.4))
        src(c, 'Center for Public Health Law Research, drug-induced homicide laws (2024)', clamp(st / 0.6), y=880)
        vig(c, t)

    def Hh(c, t, st):   # investigators: the phone
        dark_card(c, '#14161c')
        c.save()
        cam(c, 960, 500, 1.0 + 0.12 * eio(clamp(st / 4)))
        rrect(c, 640, 250, 1280, 760, 30, P('#d8dde6', 0.25))
        rrect(c, 640, 250, 1280, 760, 30, P('#d8dde6', 0.5, stroke=4))
        rrect(c, 640, 250, 1280, 300, 20, P(RED, 0.8))
        text(c, 'EVIDENCE', 960, 290, 36, 'anton', '#ffffff')
        phone_obj(c, 960, 520, 1.6, lit=0.3)
        c.restore()
        if t > C.L(9):
            big_label(c, "JORDAN'S PHONE", 960, 880 - 50, 80, clamp((t - C.L(9)) / 0.3))
        vig(c, t)

    def I(c, t, st):   # your number is the last one
        dark_card(c, '#22141a')
        c.save()
        phone_screen(c, 960, 470, 1.3)
        c.drawRect(skia.Rect(-138, -288, 138, 288), P('#10141e'))
        text(c, 'RECENT', -110, -230, 30, 'anton', '#ffffff', align='left')
        rows = [('YOU', '2:04 AM'), ('Mom', 'Yesterday'), ('Work', 'Mon'), ('Mike', 'Sun')]
        for i, (n, tm) in enumerate(rows):
            yy = -180 + i * 90
            hi = i == 0
            rrect(c, -124, yy, 124, yy + 72, 12, P(RED if hi else '#1f2533', 1.0 if not hi else 0.6 + 0.4 * math.sin(st * 6)))
            text(c, n, -104, yy + 46, 30, 'black', '#ffffff', align='left')
            text(c, tm, 104, yy + 46, 20, 'bold', '#ffffff', align='right')
        c.restore()
        vig(c, t)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Cc), (C.cut(3), D), (C.cut(5), E), (C.cut(6), F), (C.cut(7), G),
             (C.cut(8), Hh), (C.cut(10), I)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C6: THE ARREST =======================
def scene_c6(C):
    def A(c, t, st):   # 6 AM, pounding on the door
        sx = math.sin(st * 60) * 6 if (st % 0.8) < 0.3 else 0
        c.save()
        cam(c, 270, 520, 1.25 + 0.05 * st, sx, 0)
        apt(c, t, 0.0, dawn=0.6)
        c.restore()
        if (st % 0.8) < 0.3:
            big_label(c, 'BANG', 700, 400, 120, 1.0)
        clock_card(c, '6:00 AM', 1500, 350, 80, pop(st, 0.1))
        vig(c, t, 0.65)

    def B(c, t, st):   # agents, hands behind your back
        apt(c, t, 0.0, dawn=0.8)
        c.save()
        cam(c, 960, 620, 1.0 + 0.04 * st)
        k = eout(clamp(st / 1.5))
        agent(c, lerp(-100, 600, k), 800, 400, pose=pose_walk(st))
        agent(c, lerp(-300, 380, k), 800, 400, pose=pose_walk(st + 0.3))
        you(c, 960, 800, 400, pose=POSE_HANDS_BACK if st > 1.6 else None, flip=True)
        c.restore()
        vig(c, t, 0.6)

    def Cc(c, t, st):  # Eli in the hallway, socks; he just watches
        apt(c, t, 0.0, dawn=0.8)
        c.save()
        cam(c, 1400, 660, 1.3 + 0.08 * eio(clamp(st / 5)))
        eli(c, 1420, 800, 280)
        c.restore()
        if t > C.L(3):
            big_label(c, 'HE JUST WATCHES', 900, 300, 90, clamp((t - C.L(3)) / 0.3))
        vig(c, t, 0.6)

    def D(c, t, st):   # in the car: Jordan
        street(c, t, light_x=1700, dawn=1.0)
        c.save()
        cam(c, 960, 640, 1.0 + 0.03 * st)
        car_side(c, 960 - 60 * st, 720, 1.4, t, color='#1d2638', people=((-90, GRAY), (60, AGENT)))
        c.restore()
        speech(c, 'JORDAN.', 1100, 330, st, 0.8, 60)
        vig(c, t)

    def E(c, t, st):   # the detective's room again
        interrog(c, t)
        c.save()
        cam(c, 960, 700, 1.1 + 0.05 * st)
        other(c, 520, 980, 560, body=AGENT, pose=dict(rarm=70, rarm2=80))
        you(c, 1420, 980, 560, flip=True, pose=POSE_SLUMP)
        interrog_table(c)
        phone_obj(c, 1000, 770, 0.9, rot=80, lit=0.8)
        c.restore()
        vig(c, t, 0.6)

    def F(c, t, st):   # the text and the reply
        dark_card(c, '#141a26')
        phone_chat(c, st, 'JORDAN', [('in', 'you up? my back is killing me', -1), ('out', 'omw. 2 min', -1), ('in', 'thanks', 0.8)],
                   s=1.35, clock='2:04 AM')
        vig(c, t)

    def G(c, t, st):   # federal law: 20 years minimum
        dark_card(c, '#22141a')
        c.save()
        cam(c, 960, 460, 1.0 + 0.04 * st)
        doc(c, 960, 460, 820, 560, 'FEDERAL DRUG LAW', [('IF DEATH RESULTS:', ''), ('', '!20 YEARS'), ('', '')], k_rows=clamp(st / 1.0))
        c.restore()
        stamp_on(c, 'MINIMUM', 1060, 600, st, 1.4, 100)
        src(c, 'U.S. Dept. of Justice, federal drug statutes (21 U.S.C. 841)', clamp(st / 0.6))
        vig(c, t)

    def Hh(c, t, st):   # lawyer: minimum
        interrog(c, t, 0.7)
        c.save()
        cam(c, 960, 640, 1.04 + 0.04 * st)
        lawyer(c, 600, 980, 540, flip=False, pose=dict(rarm=60, rarm2=90))
        you(c, 1360, 980, 540, flip=True, pose=POSE_SLUMP)
        interrog_table(c)
        c.restore()
        big_label(c, 'MINIMUM', 960, 260, 150, clamp((st - 0.6) / 0.4), RED)
        vig(c, t)

    def I(c, t, st):   # you'd be 39, Eli 32
        dark_card(c, '#161a24')
        k = eout(clamp((st - 0.2) / 1.4))
        you(c, 620, 700, lerp(360, 400, k))
        text(c, 'YOU', 620, 230, 50, 'anton', DIM)
        counter(c, st - 0.2, 19, 39, 620, 840, 110, dur=1.0)
        if t > C.L(10):
            s2 = t - C.L(10)
            kk = eout(clamp(s2 / 1.2))
            eli(c, 1300, 700, lerp(250, 410, kk), grown=kk > 0.5)
            text(c, 'ELI', 1300, 230, 50, 'anton', DIM)
            counter(c, s2, 12, 32, 1300, 840, 110, dur=0.8, color=RED)
        vig(c, t)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Cc), (C.cut(4), D), (C.cut(5), E), (C.cut(6), F), (C.cut(7), G),
             (C.cut(8), Hh), (C.cut(9), I)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C7: THE DEAL =======================
def scene_c7(C):
    def A(c, t, st):   # a deal on the table
        dark_card(c, '#1a1712')
        c.save()
        cam(c, 960, 480, 1.0 + 0.05 * st)
        doc(c, 960, 480, 700, 600, 'PLEA AGREEMENT', [('PLEAD', 'GUILTY'), ('COOPERATE', '#'), ('SIGNATURE', '')], k_rows=clamp(st / 1.2))
        pen(c, 1240, 700, rot=-35)
        c.restore()
        vig(c, t)

    def B(c, t, st):   # every name you know
        dark_card(c, '#161a24')
        pyramid(c, st)
        big_label(c, 'EVERY NAME YOU KNOW', 960, 170, 70, clamp((st - 0.8) / 0.4), RED)
        vig(c, t)

    def Cc(c, t, st):  # below the 20 years, or 20 or more
        dark_card(c, '#14161c')
        text(c, 'YEARS', 300, 330, 44, 'black', DIM, align='left')
        for i in range(0, 26, 5):
            x = 300 + i * 52
            c.drawLine(x, 560, x, 590, P('#5a606e', stroke=4))
            text(c, str(i), x, 640, 34, 'black', DIM)
        k = eout(clamp(st / 1.0))
        bar_h(c, 300, 460, 1040, 80, k, RED)
        text(c, '20', 300 + 1040 * k + 30, 520, 70, 'anton', '#ffffff', k, align='left')
        if t < C.L(4):
            kk = eout(clamp((st - 1.2) / 0.8))
            if kk > 0:
                c.drawLine(1300, 400, 1300 - 500 * kk, 400, P(GREEN, stroke=10))
                p = skia.Path()
                x0 = 1300 - 500 * kk
                p.addPoly([(x0 - 30, 400), (x0 + 10, 370), (x0 + 10, 430)], True)
                c.drawPath(p, P(GREEN))
                text(c, 'IF YOU HELP', 1050, 340, 50, 'anton', GREEN, kk)
        else:
            kk = eout(clamp((t - C.L(4)) / 0.8))
            bar_h(c, 300, 460, 1040 + 300 * kk, 80, 1.0, RED)
            text(c, 'OR MORE', 1500, 360, 70, 'anton', RED, kk)
        vig(c, t)

    def D(c, t, st):   # Cole was your friend
        dark_card(c, '#1a1712')
        sepia_begin(c)
        c.save()
        cam(c, 960, 520, 1.0 + 0.05 * st)
        rrect(c, 560, 270, 1360, 830, 10, P('#d9c7a0'))
        rrect(c, 590, 300, 1330, 770, 6, P('#8a9aa6'))
        you(c, 840, 740, 360, pose=dict(rarm=120, rarm2=150))
        cole(c, 1080, 740, 370, pose=dict(larm=-120, larm2=-150))
        c.restore()
        c.restore()
        big_label(c, 'YOUR FRIEND', 960, 190, 80, clamp(st / 0.4))
        vig(c, t)

    def E(c, t, st):   # the choice
        dark_card(c, '#1a1418')
        big_label(c, 'WHAT DO YOU DO?', 960, 200, 90, clamp(st / 0.4))
        choice_cards(c, st, ['PROTECT COLE', 'GET HOME TO ELI'], ['stay quiet, serve 20 years or more', 'tell them everything, maybe less'],
                     active=-1 if st < 3.0 else -1)
        vig(c, t)

    def F(c, t, st):   # you sign
        dark_card(c, '#1a1712')
        c.save()
        cam(c, 960, 600, 1.15 + 0.03 * st)
        doc(c, 960, 480, 700, 600, 'PLEA AGREEMENT', [('PLEAD', 'GUILTY'), ('COOPERATE', '#'), ('SIGNATURE', '')])
        k = clamp((st - 0.6) / 1.2)
        scribble(c, 960 - 350 + 230, 480 - 300 + 190 + 2 * ((600 - 230) / 3), 300, k, seed=3)
        shake_ = math.sin(st * 40) * 3
        pen(c, 960 - 350 + 230 + 300 * k + shake_, 480 - 300 + 190 + 2 * ((600 - 230) / 3) - 10, rot=-35)
        c.restore()
        vig(c, t)

    def G(c, t, st):   # shorter than 20
        dark_card(c, '#14161c')
        big_label(c, 'SHORTER THAN 20', 960, 380, 110, eout(st / 0.4))
        big_label(c, 'LONGER THAN YOU CAN PICTURE', 960, 540, 80, eout((st - 0.6) / 0.4), RED)
        vig(c, t)

    def Hh(c, t, st):   # overdose cases average about 12 years
        dark_card(c, '#22141a')
        text(c, '12 YEARS', 960, 500, 240, 'anton', RED, eout(st / 0.4), shadow=0.5)
        headline(c, 'AVERAGE SENTENCE IN FEDERAL OVERDOSE CASES', 960, 640, 50, '#ffffff', clamp((st - 0.3) / 0.4), 'black')
        src(c, 'U.S. Sentencing Commission, 2025 report on drug overdose cases: 149 months', clamp(st / 0.6))
        vig(c, t)

    def I(c, t, st):   # 11 years, no parole
        court(c, t)
        stamp_on(c, '11 YEARS', 960, 330, st, 0.8, 140)
        if st > 2.0:
            clock_card(c, 'NO PAROLE', 960, 880 - 40, 60, pop(st, 2.0))
        vig(c, t)

    shots = [(0, A), (C.cut(1), B), (C.cut(3), Cc), (C.cut(5), D), (C.cut(6), E), (C.cut(7), F), (C.cut(8), G),
             (C.cut(9), Hh), (C.cut(10), I)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C8: INSIDE =======================
def scene_c8(C):
    def A(c, t, st):   # year 3, count at 4 PM
        cell(c, t)
        c.save()
        cam(c, 660, 560, 1.0 + 0.04 * st)
        you(c, 660, 630, 300, pose=POSE_SLUMP)
        c.restore()
        clock_card(c, 'COUNT: 4:00 PM', 1450, 400, 70, pop(st, 0.3))
        vig(c, t, 0.6)

    def B(c, t, st):   # cellmate snores, same western
        cell(c, t, 0.0)
        c.save()
        cam(c, 650, 360, 1.25 + 0.04 * st)
        other(c, 650, 350, 300, body='#6a6f5a', rot=-90, pose=POSE_LIE)
        rrect(c, 720, 220, 800, 300, 6, P('#a8743a'))
        text(c, 'WEST', 760, 270, 18, 'black', '#2a1a0a')
        for i in range(3):
            k = ((st * 0.6 + i / 3) % 1.0)
            text(c, 'z', 560 + k * 80, 220 - k * 120, 30 + 30 * k, 'anton', '#ffffff', 0.6 * (1 - k))
        c.restore()
        vig(c, t, 0.6)

    def Cc(c, t, st):  # letters every month, then every few months; stop asking
        dark_card(c, '#1a1712')
        months = 24
        got = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 16, 20, 23]
        for m in range(months):
            x = 280 + (m % 12) * 115
            y = 380 + (m // 12) * 230
            k = clamp((st * 6 - m) / 1.0)
            rrect(c, x - 46, y - 60, x + 46, y + 60, 8, P('#22252c', k))
            if m in got and k > 0:
                rrect(c, x - 36, y - 24, x + 36, y + 24, 4, P(PAPER, k))
                p = skia.Path()
                p.moveTo(x - 36, y - 24)
                p.lineTo(x, y + 4)
                p.lineTo(x + 36, y - 24)
                c.drawPath(p, P('#9a917e', k, stroke=3))
        text(c, 'LETTERS FROM ELI', 960, 250, 70, 'anton', '#ffffff', clamp(st / 0.4))
        if t > C.L(3):
            big_label(c, '"WHEN ARE YOU COMING HOME?"', 960, 900 - 70, 60, clamp((t - C.L(3)) / 0.3), DIM)
            c.drawLine(560, 900 - 90, 1360, 900 - 90, P(RED, clamp((t - C.L(3) - 0.8) / 0.3), stroke=8))
        vig(c, t)

    def D(c, t, st):   # Cole, three states away
        dark_card(c, '#14161c')
        k = eout(clamp((st - 0.3) / 1.2))
        c.drawCircle(500, 520, 24, P(RED))
        text(c, 'YOU', 500, 610, 44, 'anton', '#ffffff')
        x1 = lerp(500, 1420, k)
        c.drawLine(500, 520, x1, 520, P('#5a606e', stroke=6))
        if k > 0.95:
            c.drawCircle(1420, 520, 24, P(COLE))
            text(c, 'COLE', 1420, 610, 44, 'anton', '#ffffff')
        text(c, '3 STATES AWAY', 960, 420, 60, 'anton', DIM, k)
        vig(c, t)

    def E(c, t, st):   # the top: never learned their name
        dark_card(c, '#161a24')
        c.save()
        cam(c, 960, 340, 1.0 + 0.15 * eio(clamp(st / 3)))
        pyramid(c, st + 2)
        c.restore()
        big_label(c, 'NAME UNKNOWN', 960, 140, 80, clamp((st - 1.0) / 0.4), RED)
        vig(c, t)

    def F(c, t, st):   # average federal drug trafficking sentence: 87 months
        dark_card(c, '#22141a')
        counter(c, st, 0, 87, 960, 480, 260, dur=1.2)
        headline(c, 'MONTHS: AVERAGE FEDERAL DRUG TRAFFICKING SENTENCE', 960, 620, 46, '#ffffff', clamp((st - 0.3) / 0.4), 'black')
        if t > C.L(7):
            k = clamp((t - C.L(7)) / 0.4)
            text(c, 'SENT TO PRISON', 420, 740, 34, 'black', DIM, k, align='left')
            bar_h(c, 760, 712, 740, 40, 0.97 * eout(k), RED, k)
            text(c, '97%', 1530, 746, 44, 'anton', '#ffffff', k, align='left')
        src(c, 'U.S. Sentencing Commission, Quick Facts: Drug Trafficking, FY2025', clamp(st / 0.6))
        vig(c, t)

    def G(c, t, st):   # diesel engines, first job you've liked
        shop(c, t)
        c.save()
        cam(c, 1000, 560, 1.0 + 0.04 * st)
        a1 = 70 + 15 * math.sin(st * 5)
        you(c, 820, 780, 380, pose=dict(rarm=a1, rarm2=100, larm=50, larm2=80))
        c.restore()
        if t > C.L(9):
            big_label(c, 'THE FIRST JOB YOU LIKE', 700, 260, 80, clamp((t - C.L(9)) / 0.3))
        else:
            clock_card(c, 'DIESEL ENGINES', 700, 260, 64, pop(st, 0.3))
        vig(c, t, 0.5)

    def Hh(c, t, st):   # a letter from Eli: a graduation photo
        dark_card(c, '#1a1712')
        c.save()
        cam(c, 960, 500, 1.0 + 0.06 * st)
        k = eout(clamp((st - 0.3) / 1.0))
        rrect(c, 620, 220 + 200 * (1 - k), 1300, 800, 10, P('#f0ebe0', k))
        rrect(c, 650, 250 + 200 * (1 - k), 1270, 700, 6, P('#7a8aa6', k))
        eli(c, 960, 690 + 200 * (1 - k), 400, grown=True, alpha=k)
        c.drawRect(skia.Rect(900, 345 + 200 * (1 - k), 1020, 362 + 200 * (1 - k)), P('#111111', k))
        p = skia.Path()
        p.addPoly([(870, 348 + 200 * (1 - k)), (960, 318 + 200 * (1 - k)), (1050, 348 + 200 * (1 - k))], True)
        c.drawPath(p, P('#111111', k))
        c.restore()
        big_label(c, 'ELI GRADUATED', 960, 160, 80, clamp((st - 1.2) / 0.4))
        vig(c, t)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Cc), (C.cut(4), D), (C.cut(5), E), (C.cut(6), F), (C.cut(8), G),
             (C.cut(10), Hh)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C9: THE GATE =======================
def scene_c9(C):
    def A(c, t, st):   # the gate opens at 8 AM
        gate_scene(c, t, open_=clamp((st - 0.5) / 2.5), sun=0.6 + 0.4 * clamp(st / 3))
        clock_card(c, '8:00 AM', 1500, 260, 70, pop(st, 0.2))
        vig(c, t, 0.45)

    def B(c, t, st):   # you're 30
        gate_scene(c, t, open_=1.0, sun=1.0)
        c.save()
        cam(c, 960, 700, 1.05 + 0.03 * st)
        you(c, 960, 800 + 40, lerp(300, 340, clamp(st / 3)), pose=pose_walk(st, 0.8, 0.6))
        c.restore()
        clock_card(c, 'AGE 30', 560, 300, 70, pop(st, 0.3))
        vig(c, t, 0.45)

    def Cc(c, t, st):  # Eli waiting, taller than you
        gate_scene(c, t, open_=1.0, sun=1.0)
        c.save()
        cam(c, 960, 700, 1.0 + 0.03 * st)
        car_side(c, 1350, 800, 1.2, t, color='#6a6f7a', moving=False)
        eli(c, 1080, 840, 430, grown=True)
        you(c, 760, 840, 390, flip=False)
        c.restore()
        clock_card(c, 'ELI, 22', 1080, 300, 70, pop(st, 0.5))
        vig(c, t, 0.45)

    def D(c, t, st):   # paid for college, washing cars
        carwash(c, t)
        c.save()
        cam(c, 700, 620, 1.0 + 0.03 * st)
        eli(c, 560, 820, 380, grown=True, pose=dict(rarm=60 + 20 * math.sin(st * 4), rarm2=90))
        c.restore()
        stamp_on(c, 'COLLEGE: PAID', 1400, 320, st, 0.6, 70, GREEN, rot=-6)
        vig(c, t, 0.45)

    def E(c, t, st):   # guess
        guess_card(c, st, 'HOW MANY ARE ARRESTED AGAIN', 'WITHIN 5 YEARS OF RELEASE?')

    def F(c, t, st):   # 77%
        dark_card(c, '#22141a')
        counter(c, st, 0, 77, 960, 500, 300, dur=1.0, fmt='{}%')
        headline(c, 'OF RELEASED DRUG OFFENDERS, ARRESTED AGAIN IN 5 YEARS', 960, 640, 46, '#ffffff', clamp((st - 0.3) / 0.4), 'black')
        src(c, 'Bureau of Justice Statistics, prisoners released in 30 states in 2005', clamp(st / 0.6))
        vig(c, t)

    def G(c, t, st):   # a record shuts doors
        dark_card(c, '#14161c')
        labs = ['JOBS', 'HOUSING', 'LOANS']
        for i, lab in enumerate(labs):
            x = 420 + i * 360
            k = clamp((st - 0.2 - i * 0.3) / 0.3)
            rrect(c, x - 120, 300, x + 120, 720, 8, P('#2e2a26'))
            sh = eout(k)
            rrect(c, x - 120, 300, x - 120 + 240 * sh, 720, 8, P('#4a423a'))
            text(c, lab, x, 260, 44, 'anton', '#ffffff', 1.0)
            if k >= 1:
                text(c, 'CLOSED', x, 530, 44, 'anton', RED)
        k = clamp((st - 1.5) / 0.4)
        x = 1520
        rrect(c, x - 120, 300, x + 120, 720, 8, P('#050608'))
        phone_obj(c, x, 520, 0.8, lit=k * (0.5 + 0.5 * math.sin(st * 8)), a=k)
        text(c, 'OLD NUMBERS', x, 260, 44, 'anton', RED, k)
        vig(c, t)

    def Hh(c, t, st):   # the real price: Jordan's mom, Eli
        street(c, t, light_x=300, dawn=0.8)
        c.save()
        cam(c, 960, 640, 1.0 + 0.04 * st)
        c.drawRect(skia.Rect(1100, 380, 1500, 820), P('#14171d'))
        rrect(c, 1200, 600, 1280, 820, 4, P('#2a2420'))
        c.drawCircle(1300, 580, 12, P('#ffd98a'))
        mom(c, 1350, 820, 360)
        eli(c, 640, 820, 270, alpha=0.6)
        c.restore()
        big_label(c, 'THE REAL PRICE', 960, 220, 100, clamp(st / 0.4), RED)
        vig(c, t)

    def I(c, t, st):   # what now? fix engines, come home every night
        gate_scene(c, t, open_=1.0, sun=1.0)
        c.save()
        cam(c, 960, 700, 1.0)
        car_side(c, 900 + 120 * st, 800, 1.2, t, color='#6a6f7a', people=((-80, ELI), (60, GRAY)))
        c.restore()
        if t > C.L(9):
            speech(c, 'FIX ENGINES. COME HOME EVERY NIGHT.', 960, 380, t - C.L(9), 0.1, 44)
        else:
            speech(c, 'WHAT NOW?', 1000, 380, st, 0.2, 50)
        vig(c, t, 0.45)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Cc), (C.cut(3), D), (C.cut(4), E), (C.cut(5), F), (C.cut(6), G),
             (C.cut(7), Hh), (C.cut(8), I)]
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
            s1 = t - C.L(1)
            k = back(s1 / 0.35)
            text(c, 'WOULD YOU HAVE TAKEN THE DEAL?', 960, 530, 58, 'black', '#ffffff', clamp(s1 / 0.3))
            for x, lab in ((660, 'COLE'), (1260, 'ELI')):
                if k <= 0:
                    continue
                c.save()
                c.translate(x, 650)
                c.scale(k, k)
                rrect(c, -230, -70, 230, 70, 24, P('#15171d'))
                rrect(c, -230, -70, 230, 70, 24, P(RED, stroke=5))
                text(c, lab, 0, 34, fit(lab, 100, 420), 'anton', '#ffffff')
                c.restore()
            k2 = back((s1 - 0.8) / 0.35)
            if k2 > 0:
                c.save()
                c.translate(960, 810)
                c.scale(k2, k2)
                rrect(c, -330, -60, 330, 50, 30, P('#ffffff'))
                text(c, 'COMMENT BELOW', 0, 14, 52, 'black', '#14161c')
                c.restore()

    def B(c, t, st):
        vgrad(c, ['#070a11', '#111827', '#1a2333'], [0, 0.6, 1])
        p = skia.Path()
        p.moveTo(900, H)
        for x, y in ((1000, 700), (1250, 380), (1420, 230), (1600, 380), (1800, 560), (1960, 680)):
            p.lineTo(x, y)
        p.lineTo(1960, H)
        p.close()
        c.drawPath(p, P(shader=lin(0, 230, 0, H, ['#e9eef5', '#7e8a9c'])))
        particles(c, t, 120, 4, (0, 0, W, H), '#e8eef7', 0.45, 1.2, 3.2, -25, 80)
        text(c, 'NEXT TIME', 640, 260, 56, 'black', RED, eout(st / 0.4))
        text(c, 'WHAT IF YOU WERE', 640, 380, 80, 'anton', '#ffffff', eout(st / 0.5), shadow=0.5)
        text(c, 'BURIED IN AN AVALANCHE?', 640, 520, fit('BURIED IN AN AVALANCHE?', 120, 1100), 'anton', '#ffffff', eout((st - 0.15) / 0.5), shadow=0.5)
        text(c, 'YOU HAVE ABOUT 15 MINUTES', 640, 610, 36, 'black', DIM, clamp((st - 0.8) / 0.4))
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
BUILDERS = {sid: globals()['scene_' + sid] for sid in IDS}
