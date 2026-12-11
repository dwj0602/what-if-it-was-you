"""Extra Short x02 - What If You Got Drafted? (automatic draft registration deadline, Dec 2026).

Neutral and documentary: how a US draft would work according to the Selective Service System.
Line map for c1:
 0 law signs you up automatically      1 deadline this month, ages 18-25   2 signed up is not drafted
 3 no draft since 1973                 4 Congress + President              5 lottery, live on TV
 6 every birthday gets a number        7 men turning 20 go first           8 order to report + claims
 9 physical, mental, moral exam       10 193 days                         11 your birthday drawn first
"""
import math
import random

from engine import *
from scenekit import *

RED = '#E0332F'
DIM = '#9aa0ad'
BG0 = '#06070a'
PAPER = '#e9e2d0'


def base(c, glow=(960, 460)):
    fill(c, BG0)
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(glow[0], glow[1], 1000, [('#1c2230', 0.95), (BG0, 0)])))


def check(c, x, y, s, color='#39d27a', a=1.0, k=1.0):
    p = skia.Path()
    p.moveTo(x - 0.5 * s, y)
    mx, my = x - 0.15 * s, y + 0.35 * s
    p.lineTo(lerp(x - 0.5 * s, mx, clamp(k * 2)), lerp(y, my, clamp(k * 2)))
    if k > 0.5:
        p.lineTo(lerp(mx, x + 0.55 * s, clamp(k * 2 - 1)), lerp(my, y - 0.45 * s, clamp(k * 2 - 1)))
    c.drawPath(p, P(color, a, stroke=s * 0.18))


def icon(c, x, y, s, color, a=1.0):
    c.drawCircle(x, y - 13 * s, 6 * s, P(color, a))
    rrect(c, x - 8 * s, y - 5 * s, x + 8 * s, y + 13 * s, 6 * s, P(color, a))


def grain(c, t, a=0.05):
    rnd = random.Random(int(t * 30))
    for _ in range(90):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        c.drawRect(skia.Rect(x, y, x + 2, y + 2), P('#ffffff', a))


def ball(c, x, y, r, label=None, a=1.0, hi=False):
    c.drawCircle(x, y, r, P(RED if hi else '#2d6fd6', a))
    c.drawCircle(x - r * 0.3, y - r * 0.35, r * 0.28, P('#ffffff', a * 0.35))
    if label:
        text(c, label, x, y + r * 0.22, r * 0.62, 'black', '#ffffff', a)


def card(c, x, y, w, h, title, sub, k, title_col='#ffffff', border='#3a3e48', size=80):
    if k <= 0:
        return
    c.save()
    c.translate(x, y)
    c.scale(k, k)
    rrect(c, -w / 2, -h / 2, w / 2, h / 2, 26, P('#141820'))
    rrect(c, -w / 2, -h / 2, w / 2, h / 2, 26, P(border, stroke=4))
    s = size
    while tw(title, s, 'anton') > w - 60:
        s -= 4
    text(c, title, 0, 10 if not sub else -6, s, 'anton', title_col)
    if sub:
        text(c, sub, 0, 80, 44, 'black', DIM)
    c.restore()


# ======================= OPEN =======================
def scene_open(C):
    def A(c, t, st):
        base(c)
        c.save()
        cam(c, 960, 450, 1.0 + 0.03 * st)
        text(c, 'WHAT IF YOU', 960, 330, 100, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        text(c, 'GOT DRAFTED?', 960, 540, 210, 'anton', RED, eout((st - 0.2) / 0.4), shadow=0.5)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)
    return lambda c, t: run_shots(c, t, [(0, A)])


# ======================= THE LOTTERY =======================
def scene_c1(C):
    rnd = random.Random(3)
    cols, rows = 14, 4
    grid = [(250 + (i % cols) * 110, 330 + (i // cols) * 125) for i in range(cols * rows)]
    jitter = [rnd.uniform(0, 1) for _ in grid]

    def A(c, t, st):   # lines 0-1: the law signs you up automatically; deadline this month, 18-25
        base(c)
        c.save()
        cam(c, 960, 520, 1.0 + 0.025 * st)
        text(c, 'MEN AGED 18-25', 960, 200, 72, 'anton', '#ffffff', eout(st / 0.4))
        scan = 180 + (st - 1.2) * 480
        for (x, y), j in zip(grid, jitter):
            done = scan > x + j * 60
            icon(c, x, y, 3.4, '#e9edf3' if done else '#3a3f4b')
            if done:
                check(c, x + 28, y - 54, 24, '#39d27a', k=clamp((scan - x - j * 60) / 120))
        if 0 < scan < W:
            c.drawRect(skia.Rect(scan - 3, 230, scan + 3, 760), P(RED, 0.9))
            c.drawRect(skia.Rect(scan - 60, 230, scan, 760), P(shader=lin(scan - 60, 0, scan, 0, [(RED, 0), (RED, 0.25)])))
        c.restore()
        a1 = ss(1.6, 2.2, st) * (1 - ss(C.L(1) - 0.3, C.L(1), t))
        if a1 > 0:
            pill(c, 'SIGNED UP AUTOMATICALLY', 960, 850, 52, bg='#0b1020', a=a1)
        if t > C.L(1) - 0.3:
            pill(c, 'LEGAL DEADLINE: DECEMBER 2026', 960, 850, 52, bg=RED, a=ss(C.L(1) - 0.3, C.L(1), t))
        vignette(c, 0.55)

    def B0(c, t, st):  # line 2: signed up is not drafted
        base(c)
        card(c, 560, 470, 620, 300, 'SIGNED UP', 'A NAME ON A LIST', back(clamp((st - 0.1) / 0.35)), border='#39d27a')
        card(c, 1360, 470, 620, 300, 'DRAFTED', 'ORDERED TO SERVE', back(clamp((st - 0.6) / 0.35)), border=RED)
        k = eout(clamp((st - 1.0) / 0.3))
        if k > 0:
            rrect(c, 905, 440, 1015, 460, 8, P('#ffffff', k))
            rrect(c, 905, 490, 1015, 510, 8, P('#ffffff', k))
            c.drawLine(925, 560, 995, 390, P(RED, k, stroke=16))
        vignette(c, 0.55)

    def B(c, t, st):   # lines 3-4: 1973, Congress + President
        base(c)
        a1 = 1 - ss(C.L(4) - 0.3, C.L(4) + 0.2, t)
        if a1 > 0:
            c.save()
            cam(c, 960, 480, 1.0 + 0.04 * st)
            yr = int(lerp(1973, 2026, eio(clamp((st - 1.0) / 1.6))))
            text(c, 'LAST AMERICAN DRAFTED', 960, 250, 70, 'black', DIM, a1 * eout(st / 0.4))
            text(c, '1973', 960, 540, 280, 'anton', '#ffffff', a1 * eout(st / 0.4), shadow=0.5)
            if yr > 1973:
                text(c, 'NOW: %d' % yr, 960, 720, 90, 'black', RED, a1)
            c.restore()
        if t > C.L(4) - 0.2:
            s2 = t - C.L(4)
            text(c, 'A DRAFT NEEDS', 960, 230, 76, 'black', '#ffffff', eout(s2 / 0.4))
            card(c, 540, 510, 680, 300, 'CONGRESS', 'TO PASS IT', back(clamp((s2 - 0.3) / 0.4)))
            card(c, 1380, 510, 680, 300, 'THE PRESIDENT', 'TO SIGN IT', back(clamp((s2 - 0.8) / 0.4)), size=74)
            text(c, '+', 960, 545, 130, 'anton', RED, eout((s2 - 0.9) / 0.3))
        vignette(c, 0.55)

    dates = ['SEP 14', 'APR 24', 'DEC 30', 'FEB 14', 'OCT 18', 'SEP 6', 'OCT 26']

    def C3(c, t, st):  # lines 5-7: televised lottery, birthdays drawn, age 20 first
        base(c, (700, 420))
        a_tv = 1 - ss(C.L(7) - 0.3, C.L(7) + 0.2, t)
        if a_tv > 0:
            c.save()
            cam(c, 960, 470, 1.0 + 0.02 * st)
            rrect(c, 200, 160, 1180, 860, 30, P('#0e1118', a_tv))
            rrect(c, 200, 160, 1180, 860, 30, P('#3a3e48', a_tv, stroke=6))
            pill(c, 'LIVE', 320, 240, 48, bg=RED, a=a_tv * (0.6 + 0.4 * math.sin(st * 6)))
            cx, cy, R = 690, 515, 260
            c.drawCircle(cx, cy, R, P('#9fc4ff', a_tv * 0.10))
            c.drawCircle(cx, cy, R, P('#c9dcff', a_tv * 0.6, stroke=6))
            for i in range(26):
                ang = st * (1.4 + (i % 5) * 0.3) + i * 2.399
                rr = R * (0.25 + 0.65 * ((i * 37) % 26) / 26)
                ball(c, cx + rr * math.cos(ang), cy + rr * 0.9 * math.sin(ang), 27, a=a_tv)
            if t > C.L(6) - 0.2:
                s4 = t - C.L(6)
                for k, d in enumerate(dates):
                    kk = clamp((s4 - k * 0.3) / 0.35)
                    if kk <= 0:
                        continue
                    y = 175 + k * 92
                    x = lerp(cx, 1500, eout(kk))
                    yy = lerp(cy, y, eout(kk))
                    rrect(c, x - 200, yy - 38, x + 200, yy + 38, 38, P('#141820', a_tv))
                    text(c, '#%d' % (k + 1), x - 125, yy + 17, 46, 'anton', RED, a_tv)
                    text(c, d, x + 50, yy + 17, 50, 'black', '#ffffff', a_tv)
            elif t > C.L(5) + 1.2:
                text(c, 'THE DRAFT', 1520, 420, 76, 'anton', '#ffffff', eout((t - C.L(5) - 1.2) / 0.4))
                text(c, 'LOTTERY', 1520, 520, 76, 'anton', RED, eout((t - C.L(5) - 1.4) / 0.4))
            c.restore()
        if t > C.L(7) - 0.2:
            s5 = t - C.L(7)
            ages = [20, 21, 22, 23, 24, 25]
            text(c, 'CALLED FIRST', 960, 200, 80, 'anton', '#ffffff', eout(s5 / 0.4))
            for i, ag in enumerate(ages):
                x = 360 + i * 240
                k = back(clamp((s5 - 0.15 - i * 0.12) / 0.35))
                if k <= 0:
                    continue
                c.save()
                c.translate(x, 600)
                c.scale(k, k)
                hi = i == 0
                person(c, 0, 150, 330 if hi else 260, pose=pose_walk(0.0), band=hi, alpha=1.0 if hi else 0.45)
                text(c, 'AGE %d' % ag, 0, -230, 64 if hi else 48, 'anton', RED if hi else DIM)
                c.restore()
        vignette(c, 0.55)

    def D(c, t, st):   # line 8: the order arrives, claims
        base(c)
        s8 = t - C.L(8)
        a_let = 1 - ss(1.6, 2.0, s8)
        if a_let > 0:
            k = eout(clamp(st / 0.8))
            x = lerp(-300, 960, k)
            c.save()
            c.translate(x, 470)
            c.rotate(lerp(-25, -4, k))
            rrect(c, -380, -230, 380, 230, 18, P(PAPER, a_let))
            p = skia.Path()
            p.moveTo(-380, -230)
            p.lineTo(0, 30)
            p.lineTo(380, -230)
            c.drawPath(p, P('#b9b09a', a_let, stroke=6))
            text(c, 'ORDER TO REPORT', 0, 160, 64, 'black', '#2a2a2a', a_let)
            c.restore()
        if s8 > 1.6:
            s = s8 - 1.6
            text(c, 'YOU CAN FILE A CLAIM', 960, 200, 76, 'black', '#ffffff', eout(s / 0.4))
            labs = ['HARDSHIP', 'MINISTRY', 'CONSCIENTIOUS\nOBJECTOR']
            for i, lab in enumerate(labs):
                k = back(clamp((s - 0.4 - i * 0.6) / 0.35))
                if k <= 0:
                    continue
                x = 420 + i * 540
                c.save()
                c.translate(x, 530)
                c.rotate(-3 + i * 3)
                c.scale(k, k)
                rrect(c, -240, -170, 240, 170, 16, P(PAPER))
                for j in range(4):
                    c.drawRect(skia.Rect(-170, 60 + j * 22 - 10, 170 - j * 30, 60 + j * 22), P('#bdb5a0'))
                parts = lab.split('\n')
                for j, pt in enumerate(parts):
                    size = 62
                    while tw(pt, size, 'anton') > 420:
                        size -= 2
                    text(c, pt, 0, -40 + j * 66 - (len(parts) - 1) * 33, size, 'anton', '#222222')
                c.restore()
        vignette(c, 0.55)

    def D2(c, t, st):  # line 9: physical, mental, moral exam
        base(c, (500, 520))
        c.save()
        cam(c, 960, 520, 1.0 + 0.03 * st)
        person(c, 420, 840, 540, pose=pose_walk(0.0), band=True)
        for i, lab in enumerate(['PHYSICAL', 'MENTAL', 'MORAL']):
            y = 300 + i * 190
            k = clamp((st - 0.3 - i * 0.6) / 0.6)
            a = eout(clamp(st / 0.3))
            rrect(c, 780, y - 64, 1720, y + 64, 20, P('#141820', a))
            text(c, lab, 820, y + 26, 76, 'anton', '#ffffff', a, align='left')
            rrect(c, 1220, y - 14, 1220 + 360 * k, y + 14, 14, P('#39d27a', 0.9))
            if k >= 1:
                check(c, 1650, y, 54, k=clamp((st - 0.9 - i * 0.6) / 0.3))
        text(c, 'THE EXAM', 1250, 150, 64, 'black', DIM, eout(st / 0.4))
        c.restore()
        vignette(c, 0.55)

    def E(c, t, st):   # line 10: 193 days
        base(c)
        n = int(lerp(0, 193, eio(clamp((st - 0.4) / 2.2))))
        c.save()
        cam(c, 960, 500, 1.0 + 0.03 * st)
        text(c, 'FIRST DRAFTEES REPORT WITHIN', 960, 230, 66, 'black', DIM, eout(st / 0.4))
        text(c, '%d' % n, 960, 570, 320, 'anton', RED if n >= 193 else '#ffffff', eout(st / 0.4), shadow=0.5)
        text(c, 'DAYS', 960, 730, 100, 'anton', '#ffffff', eout(st / 0.4))
        c.restore()
        vignette(c, 0.55)

    def F(c, t, st):   # line 11: your birthday drawn first
        fill(c, '#030304')
        c.save()
        cam(c, 960, 600, 1.0 + 0.04 * st)
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 300, 700, [('#f3ead2', 0.22), ('#030304', 0)])))
        p = skia.Path()
        p.moveTo(900, 0)
        p.lineTo(1020, 0)
        p.lineTo(1260, 860)
        p.lineTo(660, 860)
        c.drawPath(p, P('#f3ead2', 0.07))
        c.drawOval(skia.Rect(700, 820, 1220, 900), P('#f3ead2', 0.12))
        person(c, 960, 860, 440, pose=pose_walk(0.0), band=True)
        k = back(clamp((st - 0.6) / 0.4))
        if k > 0:
            c.save()
            c.translate(1430, 340)
            c.scale(k, k)
            ball(c, 0, 0, 130, hi=True)
            text(c, '#1', 0, 32, 120, 'anton', '#ffffff')
            text(c, 'YOUR BIRTHDAY', 0, 210, 58, 'anton', '#ffffff')
            c.restore()
        c.restore()
        vignette(c, 0.65)
        grain(c, t)

    shots = [(0, A), (C.cut(2), B0), (C.cut(3), B), (C.cut(5), C3), (C.cut(8), D), (C.cut(9), D2),
             (C.cut(10), E), (C.cut(11), F)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= CLOSE =======================
def scene_close(C):
    def A(c, t, st):
        base(c)
        text(c, 'WOULD YOU GO?', 960, 380, 170, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        k = back(clamp((st - 0.5) / 0.35))
        if k > 0:
            c.save()
            c.translate(960, 620)
            c.scale(k, k)
            rrect(c, -340, -64, 340, 54, 30, P('#ffffff'))
            text(c, 'COMMENT BELOW', 0, 16, 58, 'black', '#14161c')
            c.restore()
        fill(c, '#000000', ss(C.dur - 0.6, C.dur, t))
    return lambda c, t: run_shots(c, t, [(0, A)])


BUILDERS = dict(open=scene_open, c1=scene_c1, close=scene_close)
