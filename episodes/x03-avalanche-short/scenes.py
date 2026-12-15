"""Extra Short x03 - What If You Were Buried in an Avalanche? (avalanche season, Dec 2026).

Documentary and non-graphic: the slide, the burial, the 15-minute survival window, a companion rescue.
Facts: Utah DEM (slab avalanches 60-80 mph within 5 s), National Geographic (debris settles like concrete; push a
hand up as it slows), CMAJ 2011 on the Swiss survival curve (90%+ in the first 15-20 min, about 35% by 35 min),
NWS (transceiver, probe, shovel). The friend is fictional.
Line map for c1:
 0 crack like a gunshot        1 slope breaks loose          2 5 s, freeway speed (fact card)
 3 punch one hand up           4 stops, sets like concrete   5 dark, silent, can't move
 6 how long? guess             7 about 15 minutes            8 dug out fast: over 90%
 9 by 35 min, most don't      10 friend's beacon, beeps     11 she sees the glove; light, air
"""
import math
import random

from engine import *
from scenekit import *

RED = '#E0332F'
DIM = '#9aa0ad'
BG0 = '#05070b'
SNOW = '#d3dae4'
SNOW_D = '#6f7b8d'
GREEN = '#39d27a'
FRIEND = '#5f84b3'


def grain(c, t, a=0.05):
    rnd = random.Random(int(t * 30))
    for _ in range(90):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        c.drawRect(skia.Rect(x, y, x + 2, y + 2), P('#ffffff', a))


def night(c, glow=(1000, 160), tint='#26324a'):
    vgrad(c, ['#070a11', '#111827', '#1a2333'], [0, 0.6, 1])
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(glow[0], glow[1], 900, [(tint, 0.7), ('#070a11', 0)])))


def snowfall(c, t, a=0.45, n=120, seed=4, vx=-25, vy=80, region=(0, 0, W, H), rmax=3.2):
    particles(c, t, n, seed, region, '#e8eef7', a, 1.2, rmax, vx, vy)


# ---------------- the mountain face (front view) ----------------
FACE = [(-120, 780), (170, 590), (420, 480), (640, 310), (830, 200), (1000, 112), (1170, 220), (1390, 300),
        (1620, 470), (1830, 580), (2040, 720)]


def face_path(dy=0.0):
    p = skia.Path()
    p.moveTo(-120, H + 40 + dy)
    for x, y in FACE:
        p.lineTo(x, y + dy)
    p.lineTo(2040, H + 40 + dy)
    p.close()
    return p


def ridge_back(c):
    p = skia.Path()
    p.moveTo(-50, 620)
    for x, y in ((150, 420), (330, 520), (560, 330), (760, 430), (1280, 380), (1500, 250), (1700, 400), (1980, 300)):
        p.lineTo(x, y)
    p.lineTo(1980, H)
    p.lineTo(-50, H)
    p.close()
    c.drawPath(p, P(shader=lin(0, 250, 0, 800, ['#3a465a', '#1a2230'])))


def mountain(c):
    ridge_back(c)
    c.drawPath(face_path(), P(shader=lin(0, 110, 0, 1080, ['#e9eef5', '#aab6c6', '#5e6a7c'], [0, 0.45, 1])))
    # shadow side of the face and a soft ridge line
    sh = skia.Path()
    sh.moveTo(1000, 112)
    sh.lineTo(1170, 220)
    sh.lineTo(1390, 300)
    sh.lineTo(1620, 470)
    sh.lineTo(1830, 580)
    sh.lineTo(2040, 720)
    sh.lineTo(2040, H + 40)
    sh.lineTo(1250, H + 40)
    sh.close()
    c.drawPath(sh, P('#28324a', 0.28))
    rg = skia.Path()
    rg.moveTo(1000, 112)
    rg.quadTo(1080, 520, 1250, H + 40)
    c.drawPath(rg, P('#ffffff', 0.10, stroke=10, blur=4))
    c.drawPath(face_path(), P(shader=lin(0, 0, W, 0, [('#000000', 0.0), ('#000000', 0.25)])))


rnd_c = random.Random(21)
CRACK = []
x = 470.0
while x < 1560:
    CRACK.append((x, 440 + rnd_c.uniform(-14, 14) + (x - 1000) * 0.03))
    x += rnd_c.uniform(28, 52)


def crack_line(c, k, a=1.0, w=7):
    """the fracture line, growing out from x=1000 (k 0..1)."""
    half = 560 * k
    pts = [p for p in CRACK if abs(p[0] - 1000) <= half]
    if len(pts) < 2:
        return
    path = skia.Path()
    path.moveTo(*pts[0])
    for p in pts[1:]:
        path.lineTo(*p)
    c.drawPath(path, P('#ffffff', 0.5 * a, stroke=w * 3, blur=6))
    c.drawPath(path, P('#121a28', a, stroke=w))


def skier(c, x, y, h, t, rot=0.0, moving=True, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    s = h / 300.0
    c.drawLine(-70 * s, 4 * s, 80 * s, -6 * s, P('#20252e', alpha, stroke=9 * s))
    person(c, 0, 0, h, pose=pose_walk(t, 0.9, 0.5) if moving else None, alpha=alpha)
    c.restore()


def glove(c, x, y, s=1.0, a=1.0):
    rrect(c, x - 16 * s, y - 4 * s, x + 16 * s, y + 40 * s, 8 * s, P(RED, a))
    c.drawCircle(x, y - 8 * s, 22 * s, P('#2c313b', a))
    c.drawCircle(x - 7 * s, y - 16 * s, 7 * s, P('#4a515e', a))


def buried(c, px, top, s, alpha=1.0, depth=80):
    """you, under the debris, one arm reaching up so the glove sits just above the surface."""
    py = top + depth + 288 * s
    person(c, px, py, 300 * s, pose=dict(DEFAULT_POSE, rarm=180, rarm2=180, larm=25, larm2=10), band=False, alpha=alpha)
    sx, sy = px + 23 * s, py - 212 * s
    hx, hy = sx, sy - 98 * s
    c.drawLine(hx, hy, hx + 2, top + 6, P(mix(GRAY, '#000000', 0.0), alpha, stroke=22 * s))
    glove(c, hx + 2, top - 4, s * 0.8, alpha)
    return py


def debris_layer(c, top, t, a=1.0, settle=1.0, hard=0.0):
    """cross-section of the avalanche debris below the surface line y=top."""
    p = skia.Path()
    p.moveTo(-10, H + 10)
    rnd = random.Random(5)
    xs = list(range(-10, W + 60, 60))
    for xx in xs:
        p.lineTo(xx, top + rnd.uniform(-16, 16))
    p.lineTo(W + 10, H + 10)
    p.close()
    c.drawPath(p, P(shader=lin(0, top, 0, H, [mix('#c3ccd8', '#9aa5b4', hard), mix('#7b8697', '#5c6574', hard)]), a=a))
    c.save()
    c.clipPath(p, doAntiAlias=True)
    rr = random.Random(11)
    for i in range(160):
        bx = rr.uniform(0, W)
        by = rr.uniform(top, H)
        r = rr.uniform(10, 34)
        drift = (1 - settle) * 60
        bx += math.sin(t * 3 + i) * drift
        by += ((t * 120 * (1 - settle)) % 80)
        c.drawCircle(bx, by, r, P('#e6ecf3' if i % 3 else '#55606f', 0.16 * a))
    if hard > 0:
        for i in range(-30, 60):
            x0 = i * 46
            c.drawLine(x0, top, x0 + 600, H + 40, P('#3e4655', 0.20 * hard * a, stroke=3))
    c.restore()
    return p


# ======================= OPEN =======================
def scene_open(C):
    def A(c, t, st):
        night(c)
        c.save()
        cam(c, 960, 500, 1.0 + 0.03 * st)
        mountain(c)
        c.restore()
        fill(c, BG0, 0.45)
        snowfall(c, t, 0.5)
        text(c, 'WHAT IF YOU WERE BURIED', 960, 360, 104, 'anton', '#ffffff', eout(st / 0.4), shadow=0.6)
        text(c, 'IN AN AVALANCHE?', 960, 580, 190, 'anton', RED, eout((st - 0.25) / 0.4), shadow=0.6)
        vignette(c, 0.6)
        grain(c, t)
    return lambda c, t: run_shots(c, t, [(0, A)])


# ======================= THE WINDOW =======================
def scene_c1(C):

    def A(c, t, st):   # line 0: the crack
        night(c)
        ck = clamp((t - C.L(0) - 0.5) / 0.7)
        sx, sy = shake(t, 10 * (1 - clamp((t - C.L(0) - 0.5) / 1.2)) if ck > 0 else 0, 3)
        c.save()
        cam(c, 960, 520, 1.0 + 0.05 * st, sx, sy)
        mountain(c)
        crack_line(c, eout(ck))
        skier(c, 760 + st * 40, 640, 130, t)
        c.restore()
        if 0 < t - C.L(0) - 0.5 < 0.25:
            fill(c, '#ffffff', 0.35 * (1 - (t - C.L(0) - 0.5) / 0.25))
        snowfall(c, t, 0.4)
        if ck > 0.4:
            pill(c, 'CRACK', 1000, 330, 64, bg='#0b1020', accent=RED, a=clamp((ck - 0.4) / 0.3))
        vignette(c, 0.55)
        grain(c, t)

    tiles = []
    rt = random.Random(4)
    for ix in range(10):
        for iy in range(9):
            x0 = 470 + ix * 112
            y0 = 446 + iy * 78
            if face_path().contains(x0 + 50, y0 + 35):
                tiles.append((x0 + rt.uniform(-10, 10), y0, rt.uniform(0.75, 1.3), rt.uniform(-1, 1), rt.uniform(0.7, 1.15)))

    def B(c, t, st):   # line 1: the slope breaks loose and takes you
        night(c)
        k = clamp(st / 2.8)
        c.save()
        cam(c, 960, 560, 1.04 + 0.05 * st)
        ridge_back(c)
        c.drawPath(face_path(), P(shader=lin(0, 110, 0, 1080, ['#e9eef5', '#aab6c6', '#5e6a7c'], [0, 0.45, 1])))
        # exposed bed surface below the crack
        bed = skia.Path()
        bed.moveTo(CRACK[0][0], CRACK[0][1])
        for p in CRACK[1:]:
            bed.lineTo(*p)
        bed.lineTo(2040, H + 40)
        bed.lineTo(-120, H + 40)
        bed.close()
        c.save()
        c.clipPath(face_path(), doAntiAlias=True)
        c.drawPath(bed, P(shader=lin(0, 440, 0, 1080, ['#7d8aa0', '#3e4859'])))
        c.restore()
        crack_line(c, 1.0)
        # slab blocks sliding down
        for x0, y0, v, r, z in tiles:
            d = 900 * ein(k) * v
            c.save()
            c.translate(x0 + 50 + r * 60 * k, y0 + 35 + d)
            c.rotate(r * 25 * k)
            c.rotate(r * 6)
            rrect(c, -52 * z, -34 * z, 52 * z, 34 * z, 6, P(shader=lin(0, -36, 0, 36, [SNOW, '#9aa6b8'])))
            c.restore()
        # powder cloud at the front
        rp = random.Random(6)
        for i in range(110):
            px = rp.uniform(300, 1700)
            base_y = 560 + 700 * ein(k) * rp.uniform(0.7, 1.1)
            py = base_y - rp.uniform(0, 260) * k
            r = rp.uniform(60, 150) * (0.4 + k)
            c.drawCircle(px, py, r, P('#e3e9f1', 0.10 + 0.10 * k, blur=18))
        sk = clamp((st - 0.6) / 2.4)
        skier(c, 800 + 120 * sk, 640 + 380 * ein(sk), 130, t, rot=sk * 300, moving=False)
        c.restore()
        snowfall(c, t, 0.4, vy=200)
        vignette(c, 0.55)
        grain(c, t)

    def Bs(c, t, st):  # line 2: 5 seconds, freeway speed (fact card top-right)
        fill(c, '#0b111b')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(700, 520, 900, [('#24324a', 0.9), ('#0b111b', 0)])))
        k = clamp((st - 0.2) / 3.2)
        sp = 300 + 2600 * k
        rr = random.Random(8)
        for i in range(90):
            y = rr.uniform(40, 1040)
            x = (rr.uniform(0, W + 400) - st * sp * rr.uniform(0.6, 1.4)) % (W + 400) - 200
            ln = 40 + 260 * k * rr.uniform(0.5, 1.2)
            c.drawLine(x, y, x + ln, y - ln * 0.35, P('#e8eef7', 0.25 + 0.3 * rr.random(), stroke=rr.uniform(2, 5)))
        cx, cy, R = 700, 560, 300
        c.drawArc(skia.Rect(cx - R, cy - R, cx + R, cy + R), 150, 240, False, P('#2a3446', stroke=34, cap='butt'))
        c.drawArc(skia.Rect(cx - R, cy - R, cx + R, cy + R), 150, 240 * eio(k), False, P(RED, stroke=34, cap='butt'))
        for i in range(9):
            ang = math.radians(150 + i * 30)
            c.drawLine(cx + math.cos(ang) * (R - 50), cy + math.sin(ang) * (R - 50),
                       cx + math.cos(ang) * (R - 22), cy + math.sin(ang) * (R - 22), P('#ffffff', 0.6, stroke=5))
        mph = int(round(80 * eio(k)))
        text(c, '%d' % mph, cx, cy + 60, 230, 'anton', '#ffffff', shadow=0.5)
        text(c, 'MPH', cx, cy + 150, 64, 'black', DIM)
        secs = 5.0 * k
        pill(c, '%.1f SECONDS' % secs, cx, cy + 300, 58, bg='#0b1020', accent=RED)
        # car for scale
        a2 = clamp((st - 1.6) / 0.4)
        if a2 > 0:
            bx, by = 1480, 640
            c.save()
            c.translate(bx + math.sin(st * 20) * 2, by)
            rrect(c, -200, -40, 200, 40, 20, P('#c7ced8', a2))
            rrect(c, -110, -100, 90, -30, 30, P('#c7ced8', a2))
            rrect(c, -90, -88, 70, -40, 16, P('#1a2232', a2))
            for wx in (-120, 120):
                c.drawCircle(wx, 42, 40, P('#151a22', a2))
                c.drawCircle(wx, 42, 16, P('#8a93a3', a2))
            c.restore()
            text(c, 'FREEWAY SPEED', bx, by + 190, 76, 'anton', '#ffffff', a2)
        vignette(c, 0.5)

    blobs = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(0, H), random.Random(i + 7).uniform(40, 130))
             for i in range(60)]

    def Cc(c, t, st):  # line 3: as it slows, punch one hand up
        fill(c, '#0d141f')
        slow = 1 - clamp(st / 3.0)
        for i, (bx, by, r) in enumerate(blobs):
            ph = st * (900 * slow + 120) * (0.6 + (i % 5) * 0.15)
            x = (bx - ph * 0.6) % (W + 300) - 150
            y = (by + ph) % (H + 300) - 150
            c.drawCircle(x, y, r, P('#c9d3df' if i % 2 else '#56637a', 0.18, blur=10))
        k = eout(clamp((st - 0.5) / 1.2))
        pose = {kk: lerp(POSE_FLOAT[kk], v, k) for kk, v in dict(DEFAULT_POSE, rarm=178, rarm2=180).items()}
        c.save()
        cam(c, 960, 560, 1.0 + 0.06 * st)
        person(c, 960, 860, 460, pose=pose, rot=lerp(70, 8, eout(clamp(st / 1.6))))
        c.restore()
        a = clamp((st - 1.0) / 0.4)
        if a > 0:
            c.drawLine(1200, 640, 1200, 300, P(RED, a, stroke=12))
            p = skia.Path()
            p.moveTo(1160, 330)
            p.lineTo(1200, 260)
            p.lineTo(1240, 330)
            c.drawPath(p, P(RED, a, stroke=12))
            text(c, 'ONE HAND UP', 1450, 480, 88, 'anton', '#ffffff', a, shadow=0.5)
        vignette(c, 0.6)
        grain(c, t)

    TOP = 560

    def D(c, t, st):   # lines 4-5: it stops, sets like concrete; dark, silent, can't move
        s5 = t - C.L(5)
        night(c, glow=(960, 100))
        c.save()
        cam(c, 980, 640, 1.0 + 0.10 * eio(clamp(st / 6.0)))
        snowfall(c, t, 0.35, region=(0, 0, W, TOP))
        settle = clamp(st / 1.0)
        hard = clamp((st - 1.2) / 0.8)
        debris_layer(c, TOP, t, settle=settle, hard=hard)
        s = 1.3
        px = 960
        py = buried(c, px, TOP, s)
        if s5 > 0:
            for k, (ax, ay, ang) in enumerate(((px - 230, py - 330, 0), (px + 230, py - 330, 180),
                                                (px - 230, py - 150, 0), (px + 230, py - 150, 180))):
                kk = clamp((s5 - 0.6 - k * 0.15) / 0.4)
                if kk <= 0:
                    continue
                c.save()
                c.translate(ax, ay)
                c.rotate(ang)
                c.drawLine(-70, 0, -10, 0, P('#e9edf3', kk, stroke=10))
                p = skia.Path()
                p.moveTo(-34, -24)
                p.lineTo(-6, 0)
                p.lineTo(-34, 24)
                c.drawPath(p, P('#e9edf3', kk, stroke=10))
                c.restore()
        c.restore()
        if hard > 0 and s5 < 0.3:
            text(c, 'SETS LIKE CONCRETE', 960, 230, 104, 'anton', '#ffffff', hard * (1 - clamp(s5 / 0.3)), shadow=0.6)
        if s5 > 0:
            fill(c, BG0, 0.55 * clamp(s5 / 1.0))
            text(c, 'DARK. SILENT.', 960, 230, 104, 'anton', '#ffffff', clamp((s5 - 0.2) / 0.4), shadow=0.6)
        vignette(c, 0.65)
        grain(c, t)

    def dial(c, cx, cy, R, frac, color, hand=None, a=1.0):
        c.drawCircle(cx, cy, R + 26, P('#161c27', a))
        c.drawCircle(cx, cy, R + 26, P('#3a4252', a, stroke=8))
        rrect(c, cx - 40, cy - R - 80, cx + 40, cy - R - 26, 10, P('#3a4252', a))
        for i in range(60):
            ang = math.radians(-90 + i * 6)
            r0 = R - (34 if i % 5 == 0 else 18)
            c.drawLine(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0, cx + math.cos(ang) * R, cy + math.sin(ang) * R,
                       P('#ffffff', a * (0.8 if i % 5 == 0 else 0.35), stroke=6 if i % 5 == 0 else 3))
        if frac > 0:
            c.drawArc(skia.Rect(cx - R + 50, cy - R + 50, cx + R - 50, cy + R - 50), -90, 360 * frac, True, P(color, 0.85 * a))
        ang = math.radians(-90 + 360 * (frac if hand is None else hand))
        c.drawLine(cx, cy, cx + math.cos(ang) * (R - 40), cy + math.sin(ang) * (R - 40), P('#ffffff', a, stroke=12))
        c.drawCircle(cx, cy, 18, P('#ffffff', a))

    def E(c, t, st):   # lines 6-7: how long? guess. about 15 minutes
        fill(c, '#07090e')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 800, [('#1c2433', 0.9), ('#07090e', 0)])))
        s7 = t - C.L(7)
        c.save()
        cam(c, 960, 520, 1.0 + 0.04 * st)
        if s7 < 0:
            dial(c, 760, 540, 300, 0, RED, hand=(st * 0.9) % 1.0)
            q = 0.85 + 0.15 * math.sin(st * 6)
            text(c, '?', 760, 620, 240 * q, 'anton', RED, shadow=0.5)
            text(c, 'HOW LONG?', 1420, 470, 130, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
            if t > C.L(6) + C.ld[6] - 0.8:
                pill(c, 'GUESS', 1420, 650, 80, bg=RED, a=clamp((t - C.L(6) - C.ld[6] + 0.8) / 0.25))
        else:
            k = eout(clamp(s7 / 0.9))
            dial(c, 760, 540, 300, 0.25 * k, RED)
            text(c, '15', 1420, 560, 300, 'anton', RED, eout(s7 / 0.3), shadow=0.5)
            text(c, 'MINUTES', 1420, 700, 110, 'anton', '#ffffff', eout((s7 - 0.15) / 0.3), shadow=0.5)
        c.restore()
        vignette(c, 0.55)
        grain(c, t)

    def F(c, t, st):   # lines 8-9: over 90% if dug out fast; by 35 minutes, most don't
        fill(c, '#07090e')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 480, 900, [('#1a2130', 0.9), ('#07090e', 0)])))
        text(c, 'ALIVE WHEN DUG OUT BY', 960, 230, 92, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        rows = [(C.L(8), '15 MIN', 0.92, '90%+', GREEN, 430), (C.L(9), '35 MIN', 0.35, '35%', RED, 660)]
        for t0, lab, v, vl, colr, y in rows:
            s = t - t0
            if s < -0.1:
                continue
            a = clamp((s + 0.1) / 0.3)
            text(c, lab, 360, y + 34, 96, 'anton', '#ffffff', a, align='right')
            rrect(c, 420, y - 50, 1620, y + 50, 26, P('#1e2533', a))
            k = eout(clamp((s - 0.1) / 0.9))
            if k > 0:
                rrect(c, 420, y - 50, 420 + 1200 * v * k, y + 50, 26, P(colr, a))
            text(c, vl, 420 + 1200 * v * k + 30, y + 36, 100, 'anton', colr, a * clamp((s - 0.6) / 0.3), align='left')
        text(c, 'FULLY BURIED, SWISS DATA (CMAJ 2011)', 960, 850, 40, 'bold', DIM, eout(st / 0.6))
        vignette(c, 0.5)
        grain(c, t)

    TOPG = 640

    def G(c, t, st):   # line 10: your friend's beacon, beeps getting faster
        vgrad(c, ['#141d2c', '#2b3a55', '#46577a'], [0, 0.7, 1], y1=TOPG)
        c.drawRect(skia.Rect(0, 0, W, TOPG), P(shader=rad(1700, TOPG, 900, [('#7a6a86', 0.35), ('#141d2c', 0)])))
        snowfall(c, t, 0.3, region=(0, 0, W, TOPG))
        debris_layer(c, TOPG, t, settle=1.0, hard=1.0)
        gx = 1300
        buried(c, gx, TOPG, 1.0, alpha=0.7)
        # beeps: rings from the buried transceiver, getting faster
        period = lerp(0.9, 0.28, clamp(st / 4.0))
        ph = (st / period) % 1.0
        for j in range(2):
            rph = (ph + j * 0.5) % 1.0
            c.drawCircle(gx, TOPG + 200, 40 + rph * 380, P(GREEN, 0.45 * (1 - rph), stroke=5))
        k = eio(clamp(st / 4.2))
        fx = lerp(260, 1080, k)
        person(c, fx, TOPG + 4, 320, pose=dict(pose_walk(t, 1.0, 0.7), rarm=80, rarm2=95), body=FRIEND, band=False)
        rrect(c, fx + 112, TOPG - 254, fx + 162, TOPG - 182, 8, P('#ffd21f'))
        rrect(c, fx + 120, TOPG - 246, fx + 154, TOPG - 212, 4, P('#10151d'))
        # beacon display
        bx, by = 1560, 250
        a = clamp(st / 0.4)
        rrect(c, bx - 260, by - 140, bx + 260, by + 140, 30, P('#ffd21f', a))
        rrect(c, bx - 230, by - 112, bx + 230, by + 112, 20, P('#10151d', a))
        text(c, 'SEARCH', bx - 200, by - 40, 60, 'anton', GREEN, a, align='left')
        ang = math.radians(lerp(-40, 10, k) + math.sin(st * 3) * 6)
        c.save()
        c.translate(bx + 120, by + 20)
        c.rotate(math.degrees(ang))
        p = skia.Path()
        p.moveTo(-70, 18)
        p.lineTo(30, 18)
        p.lineTo(30, 44)
        p.lineTo(80, 0)
        p.lineTo(30, -44)
        p.lineTo(30, -18)
        p.lineTo(-70, -18)
        p.close()
        c.drawPath(p, P(GREEN, a))
        c.restore()
        for i in range(5):
            on = k * 5 > i
            rrect(c, bx - 200 + i * 44, by + 80 - i * 14, bx - 168 + i * 44, by + 90, 4, P(GREEN if on else '#2a3240', a))
        if ph < 0.18:
            text(c, 'BEEP', gx, TOPG - 120, 80, 'anton', '#ffffff', 1 - ph / 0.18, shadow=0.5)
        vignette(c, 0.45)
        grain(c, t)

    def Hh(c, t, st):  # line 11: she sees your glove; then light, air; inside the window
        vgrad(c, ['#1d2840', '#4a5878', '#8a7c92'], [0, 0.7, 1], y1=TOPG)
        light = clamp((st - 1.3) / 0.9)
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1100, 380, 1100, [('#ffd9a0', 0.55 * light), ('#ffd9a0', 0)])))
        c.save()
        cam(c, 1100, 560, 1.15 + 0.06 * st)
        debris_layer(c, TOPG, t, settle=1.0, hard=1.0)
        gx = 1300
        # the hole she digs
        hole = eout(clamp((st - 0.3) / 1.2))
        if hole > 0:
            pit = skia.Path()
            pit.moveTo(gx - 190 * hole, TOPG - 4)
            pit.lineTo(gx + 190 * hole, TOPG - 4)
            pit.lineTo(gx + 110 * hole, TOPG + 260 * hole)
            pit.lineTo(gx - 110 * hole, TOPG + 260 * hole)
            pit.close()
            c.drawPath(pit, P('#3a4556', 0.6))
        buried(c, gx, TOPG, 1.0, alpha=0.7 + 0.3 * hole)
        dig = math.sin(st * 9) if st < 1.6 else 0.0
        fs = 320 / 300.0
        fx, fy = 900, TOPG + 6
        a1, a2 = 55 + dig * 18, 75 + dig * 22
        person(c, fx, fy, 320, pose=dict(DEFAULT_POSE, rarm=a1, rarm2=a2, larm=a1 + 8, larm2=a2 + 6, lleg=-12, rleg=14),
               body=FRIEND, band=False)
        hx = fx + (23 + math.sin(math.radians(a1)) * 50 + math.sin(math.radians(a2)) * 48) * fs
        hy = fy + (-212 + math.cos(math.radians(a1)) * 50 + math.cos(math.radians(a2)) * 48) * fs
        c.drawLine(hx, hy, hx + 100, hy + 110 + dig * 20, P('#2b2f37', stroke=10))
        rrect(c, hx + 80, hy + 100 + dig * 20, hx + 140, hy + 170 + dig * 20, 8, P('#ffd21f'))
        rp = random.Random(int(st * 9))
        for i in range(10 if st < 1.6 else 0):
            age = (st * 3 + i * 0.1) % 1.0
            c.drawCircle(gx - 60 - age * 300, TOPG - 40 - math.sin(age * 3.1) * 180, rp.uniform(8, 16), P('#e3e9f1', 0.8 * (1 - age)))
        c.restore()
        if light > 0:
            fill(c, '#fff4dc', 0.25 * light * (1 - light))
            ta = clamp((st - 2.1) / 0.4)
            text(c, 'INSIDE THE WINDOW', 960, 200, 110, 'anton', '#ffffff', ta, shadow=0.7)
            bw = eout(clamp((st - 2.3) / 0.5)) * 520
            rrect(c, 960 - bw, 226, 960 + bw, 242, 8, P(GREEN, light))
        vignette(c, 0.45)
        grain(c, t)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Bs), (C.cut(3), Cc), (C.cut(4), D), (C.cut(6), E),
             (C.cut(8), F), (C.cut(10), G), (C.cut(11), Hh)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= CLOSE =======================
def scene_close(C):
    def A(c, t, st):
        night(c)
        mountain(c)
        fill(c, BG0, 0.6)
        snowfall(c, t, 0.4)
        text(c, 'WOULD YOU GO BACK UP?', 960, 400, 150, 'anton', '#ffffff', eout(st / 0.4), shadow=0.6)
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
