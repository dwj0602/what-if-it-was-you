"""Standalone Short - What If You Got Drafted? (neutral, how the US draft process would work)."""
import math
import random

from engine import *
from scenekit import *

RED = '#E0332F'
DIM = '#8d93a0'
BG0, BG1 = '#06070a', '#151922'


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


def capsule_ball(c, x, y, r, label=None, a=1.0, hi=False):
    c.drawCircle(x, y, r, P(RED if hi else '#2d6fd6', a))
    c.drawCircle(x - r * 0.3, y - r * 0.35, r * 0.28, P('#ffffff', a * 0.35))
    if label:
        text(c, label, x, y + r * 0.22, r * 0.62, 'black', '#ffffff', a)


# ======================= OPEN =======================
def scene_open(C):
    def A(c, t, st):
        base(c)
        text(c, 'WHAT IF YOU', 960, 330, 90, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        text(c, 'GOT DRAFTED?', 960, 520, 200, 'anton', RED, eout((st - 0.2) / 0.4), shadow=0.5)
        vignette(c, 0.6)
        grain(c, t)
    return lambda c, t: run_shots(c, t, [(0, A)])


# ======================= THE LOTTERY =======================
def scene_c1(C):
    rnd = random.Random(3)
    grid = [(220 + (i % 16) * 98, 250 + (i // 16) * 120) for i in range(16 * 5)]
    jitter = [rnd.uniform(0, 1) for _ in grid]

    def A(c, t, st):   # line 0: registered automatically
        base(c)
        text(c, 'AGES 18-25', 960, 150, 60, 'black', DIM, eout(st / 0.4))
        scan = 160 + (st - 1.4) * 520
        for (x, y), j in zip(grid, jitter):
            done = scan > x + j * 60
            icon(c, x, y, 3.2, '#e9edf3' if done else '#3a3f4b')
            if done:
                check(c, x + 26, y - 50, 22, '#39d27a', k=clamp((scan - x - j * 60) / 120))
        if 0 < scan < W:
            c.drawRect(skia.Rect(scan - 3, 170, scan + 3, 860), P(RED, 0.9))
            c.drawRect(skia.Rect(scan - 60, 170, scan, 860), P(shader=lin(scan - 60, 0, scan, 0, [(RED, 0), (RED, 0.25)])))
        n = int(clamp((scan - 160) / 1600) * 80)
        pill(c, 'REGISTERED AUTOMATICALLY', 960, 875 - 40, 40, bg='#0b1020', a=ss(2.0, 2.6, st))
        vignette(c, 0.55)

    def B(c, t, st):   # lines 1-2: 1973, Congress + President
        base(c)
        yr = int(lerp(1973, 2026, eio(clamp((t - C.L(1) - 0.8) / 1.8))))
        a1 = 1 - ss(C.L(2) - 0.3, C.L(2) + 0.2, t)
        if a1 > 0:
            text(c, 'LAST DRAFT', 960, 250, 64, 'black', DIM, a1 * eout(st / 0.4))
            text(c, '1973', 960, 520, 260, 'anton', '#ffffff', a1 * eout(st / 0.4), shadow=0.5)
            if yr > 1973:
                text(c, 'NOW: %d' % yr, 960, 700, 80, 'black', RED, a1)
        if t > C.L(2) - 0.2:
            s2 = t - C.L(2)
            text(c, 'A DRAFT NEEDS', 960, 230, 70, 'black', '#ffffff', eout(s2 / 0.4))
            for i, lab in enumerate(['CONGRESS', 'THE PRESIDENT']):
                k = back(clamp((s2 - 0.3 - i * 0.5) / 0.4))
                if k <= 0:
                    continue
                x = 560 + i * 800
                c.save()
                c.translate(x, 500)
                c.scale(k, k)
                rrect(c, -330, -150, 330, 150, 26, P('#141820'))
                rrect(c, -330, -150, 330, 150, 26, P('#3a3e48', stroke=3))
                text(c, lab, 0, -10, 70 if i == 0 else 62, 'anton', '#ffffff')
                text(c, 'TO APPROVE IT', 0, 80, 34, 'black', DIM)
                c.restore()
            text(c, '+', 960, 530, 120, 'anton', RED, eout((s2 - 0.6) / 0.3))
        vignette(c, 0.55)

    dates = ['SEP 14', 'APR 24', 'DEC 30', 'FEB 14', 'OCT 18', 'SEP 6', 'OCT 26', 'SEP 7']

    def C3(c, t, st):  # lines 3-5: televised lottery drum, birthdays drawn, age 20 first
        base(c, (700, 420))
        # TV frame
        a_tv = 1 - ss(C.L(5) - 0.3, C.L(5) + 0.2, t)
        if a_tv > 0:
            rrect(c, 230, 120, 1170, 820, 30, P('#0e1118', a_tv))
            rrect(c, 230, 120, 1170, 820, 30, P('#3a3e48', a_tv, stroke=6))
            pill(c, 'LIVE', 330, 175, 34, bg=RED, a=a_tv * (0.6 + 0.4 * math.sin(st * 6)))
            # rotating drum
            cx, cy, R = 700, 500, 250
            c.drawCircle(cx, cy, R, P('#9fc4ff', a_tv * 0.10))
            c.drawCircle(cx, cy, R, P('#c9dcff', a_tv * 0.6, stroke=6))
            for i in range(26):
                ang = st * (1.4 + (i % 5) * 0.3) + i * 2.399
                rr = R * (0.25 + 0.65 * ((i * 37) % 26) / 26)
                capsule_ball(c, cx + rr * math.cos(ang), cy + rr * 0.9 * math.sin(ang), 26, a=a_tv)
            # drawn birthdays stacking on the right
            if t > C.L(4) - 0.2:
                s4 = t - C.L(4)
                for k, d in enumerate(dates):
                    kk = clamp((s4 - k * 0.38) / 0.35)
                    if kk <= 0:
                        continue
                    y = 190 + k * 80
                    x = lerp(cx, 1460, eout(kk))
                    yy = lerp(cy, y, eout(kk))
                    rrect(c, x - 170, yy - 32, x + 170, yy + 32, 32, P('#141820', a_tv))
                    text(c, '#%d' % (k + 1), x - 110, yy + 14, 38, 'anton', RED, a_tv)
                    text(c, d, x + 40, yy + 14, 40, 'black', '#ffffff', a_tv)
            elif t > C.L(3) + 0.6:
                text(c, 'EVERY BIRTHDAY', 1520, 420, 60, 'anton', '#ffffff', eout((t - C.L(3) - 0.6) / 0.4))
                text(c, 'GETS A NUMBER', 1520, 500, 60, 'anton', RED, eout((t - C.L(3) - 0.8) / 0.4))
        if t > C.L(5) - 0.2:
            s5 = t - C.L(5)
            ages = [20, 21, 22, 23, 24, 25]
            text(c, 'CALLED FIRST', 960, 210, 70, 'black', '#ffffff', eout(s5 / 0.4))
            for i, ag in enumerate(ages):
                x = 360 + i * 240
                k = back(clamp((s5 - 0.15 - i * 0.12) / 0.35))
                if k <= 0:
                    continue
                c.save()
                c.translate(x, 600)
                c.scale(k, k)
                hi = i == 0
                person(c, 0, 120, 300 if hi else 250, pose=pose_walk(0.0), band=hi, alpha=1.0 if hi else 0.45)
                text(c, 'AGE %d' % ag, 0, -230, 54 if hi else 42, 'anton', RED if hi else DIM)
                c.restore()
        vignette(c, 0.55)

    def D(c, t, st):   # lines 6-7: letter arrives, the exam
        base(c)
        if t < C.L(7) - 0.1:
            k = eout(clamp(st / 0.8))
            x = lerp(-300, 960, k)
            c.save()
            c.translate(x, 480)
            c.rotate(lerp(-25, -4, k))
            rrect(c, -360, -220, 360, 220, 18, P('#e9e2d0'))
            p = skia.Path()
            p.moveTo(-360, -220)
            p.lineTo(0, 30)
            p.lineTo(360, -220)
            c.drawPath(p, P('#b9b09a', stroke=6))
            text(c, 'ORDER TO REPORT', 0, 150, 56, 'black', '#2a2a2a')
            text(c, 'YOUR NUMBER CAME UP', 0, 200, 30, 'bold', RED, ss(1.0, 1.4, st))
            c.restore()
        else:
            s7 = t - C.L(7)
            person(c, 420, 840, 520, pose=pose_walk(0.0), band=True)
            for i, lab in enumerate(['PHYSICAL', 'MENTAL', 'MORAL']):
                y = 300 + i * 190
                k = clamp((s7 - 0.3 - i * 0.7) / 0.6)
                rrect(c, 780, y - 60, 1700, y + 60, 20, P('#141820', eout(clamp(s7 / 0.3))))
                text(c, lab, 820, y + 20, 62, 'anton', '#ffffff', eout(clamp(s7 / 0.3)), align='left')
                rrect(c, 1200, y - 14, 1200 + 380 * k, y + 14, 14, P('#39d27a', 0.9))
                if k >= 1:
                    check(c, 1640, y, 50, k=clamp((s7 - 0.9 - i * 0.7) / 0.3))
        vignette(c, 0.55)

    def E(c, t, st):   # lines 8-9: claims, 193 days
        base(c)
        if t < C.L(9) - 0.1:
            text(c, 'YOU CAN FILE A CLAIM', 960, 200, 70, 'black', '#ffffff', eout(st / 0.4))
            labs = ['HARDSHIP', 'MINISTRY', 'CONSCIENTIOUS\nOBJECTOR']
            for i, lab in enumerate(labs):
                k = back(clamp((st - 0.9 - i * 0.9) / 0.35))
                if k <= 0:
                    continue
                x = 420 + i * 540
                c.save()
                c.translate(x, 530)
                c.rotate(-3 + i * 3)
                c.scale(k, k)
                rrect(c, -230, -170, 230, 170, 16, P('#e9e2d0'))
                for j in range(4):
                    c.drawRect(skia.Rect(-170, 60 + j * 22 - 10, 170 - j * 30, 60 + j * 22), P('#bdb5a0'))
                parts = lab.split('\n')
                for j, pt in enumerate(parts):
                    size = 50
                    while tw(pt, size, 'anton') > 400:
                        size -= 2
                    text(c, pt, 0, -40 + j * 56 - (len(parts) - 1) * 28, size, 'anton', '#222222')
                c.restore()
        else:
            s9 = t - C.L(9)
            n = int(lerp(0, 193, eio(clamp((s9 - 0.4) / 2.2))))
            text(c, 'FIRST DRAFTEES DUE WITHIN', 960, 230, 60, 'black', DIM, eout(s9 / 0.4))
            text(c, '%d' % n, 960, 560, 300, 'anton', RED if n >= 193 else '#ffffff', eout(s9 / 0.4), shadow=0.5)
            text(c, 'DAYS', 960, 700, 90, 'anton', '#ffffff', eout(s9 / 0.4))
        vignette(c, 0.55)

    def F(c, t, st):   # line 10: your birthday drawn first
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
            c.translate(1420, 330)
            c.scale(k, k)
            capsule_ball(c, 0, 0, 120, hi=True)
            text(c, '#1', 0, 28, 110, 'anton', '#ffffff')
            text(c, 'YOUR BIRTHDAY', 0, 190, 44, 'black', '#ffffff')
            c.restore()
        c.restore()
        vignette(c, 0.65)
        grain(c, t)

    shots = [(0, A), (C.cut(1), B), (C.cut(3), C3), (C.cut(6), D), (C.cut(8), E), (C.cut(10), F)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= CLOSE =======================
def scene_close(C):
    def A(c, t, st):
        base(c)
        text(c, 'WOULD YOU GO?', 960, 380, 160, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        k = back(clamp((st - 0.5) / 0.35))
        if k > 0:
            c.save()
            c.translate(960, 620)
            c.scale(k, k)
            rrect(c, -330, -60, 330, 50, 30, P('#ffffff'))
            text(c, 'COMMENT BELOW', 0, 14, 52, 'black', '#14161c')
            c.restore()
        fill(c, '#000000', ss(C.dur - 0.6, C.dur, t))
    return lambda c, t: run_shots(c, t, [(0, A)])


BUILDERS = dict(open=scene_open, c1=scene_c1, close=scene_close)
