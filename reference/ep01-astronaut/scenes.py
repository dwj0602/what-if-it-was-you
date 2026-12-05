"""Episode 1 - every level of being an astronaut. Reference example for new episodes."""
from engine import *
from scenekit import *

# ======================= shared backgrounds =======================
def ridge_y(x, seed, base, amp):
    return base - amp * (0.55 * math.sin(x * 0.0021 + seed) + 0.3 * math.sin(x * 0.0057 + seed * 2.1) + 0.15 * math.sin(x * 0.013 + seed * 3.3))


def ridge_path(seed, base, amp, x0=-600, x1=2600):
    p = skia.Path()
    p.moveTo(x0, 2000)
    x = x0
    while x <= x1:
        p.lineTo(x, ridge_y(x, seed, base, amp))
        x += 24
    p.lineTo(x1, 2000)
    p.close()
    return p


RIDGES = [ridge_path(1.3, 760, 70), ridge_path(4.1, 830, 60), ridge_path(2.2, 900, 50)]
EARTH_STAR = (560, 280)


def mars_dusk(c, t, sun_y=820, star_a=1.0, earth_ring=-1.0, fig=True, fig_x=1180):
    vgrad(c, ['#050915', '#0d1a36', '#1d3a63', '#3f6d93'], [0, 0.42, 0.75, 1.0])
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1500, 840, 900, [('#d8eef8', 0.85), ('#79b2d3', 0.45), ('#2f5b85', 0.0)], [0, 0.3, 1])))
    draw_img(c, starfield(seed=21, n=380), 0, 0, 1.0, alpha=star_a * 0.9)
    vgrad(c, [('#1d3a63', 0), ('#1d3a63', 0), ('#3f6d93', 0.9)], [0, 0.5, 1])
    twinkles(c, t, n=18, seed=9, a=star_a, region=(0, 0, W, 520))
    c.drawCircle(1500, sun_y, 26, P('#f2fbff', 0.95))
    c.drawCircle(1500, sun_y, 70, P('#cbe7f6', 0.5, blur=30))
    glow_dot(c, EARTH_STAR[0], EARTH_STAR[1], 4.8, '#a9d2ff', a=clamp(star_a * 1.2))
    if earth_ring >= 0:
        e = eout(earth_ring / 0.5)
        r = lerp(140, 44, e)
        dashed_circle(c, EARTH_STAR[0], EARTH_STAR[1], r, YEL, a=e, width=3, rot=earth_ring * 40)
        text(c, 'EARTH', EARTH_STAR[0] + 64, EARTH_STAR[1] + 12, 34, 'black', YEL, e, align='left', shadow=0.4)
    c.drawPath(RIDGES[0], P('#3a2a3a'))
    c.drawPath(RIDGES[1], P('#24171f'))
    c.drawPath(RIDGES[2], P('#140b0f'))
    particles(c, t, 40, 4, (0, 760, W, 1080), '#c99a86', a=0.25, rmin=1, rmax=2.4, vx=14, vy=-2)
    if fig:
        fy = ridge_y(fig_x, 2.2, 900, 50) + 4
        person(c, fig_x, fy, 230, suit=True, helmet=True, back=True, pose=dict(larm=6, rarm=-4))


_roof = {}


def rooftop_bg():
    if 'img' in _roof:
        return _roof['img']
    rnd = random.Random(42)

    def f(c):
        vgrad(c, ['#060a1b', '#0f1736', '#212d57'], [0, 0.55, 1])
        draw_img(c, starfield(seed=3, n=420), 0, 0)
        vgrad(c, [('#212d57', 0), ('#212d57', 0), ('#2a3768', 0.95)], [0, 0.45, 1])
        c.drawRect(skia.Rect(0, 600, W, 900), P(shader=lin(0, 600, 0, 900, [('#f0a25a', 0), ('#f0a25a', 0.16)])))
        x = -40
        while x < W + 40:
            hw, hh = rnd.uniform(170, 300), rnd.uniform(120, 250)
            base = 900
            p = skia.Path()
            p.moveTo(x, base)
            p.lineTo(x, base - hh)
            p.lineTo(x + hw / 2, base - hh - hw * 0.35)
            p.lineTo(x + hw, base - hh)
            p.lineTo(x + hw, base)
            p.close()
            c.drawPath(p, P('#0b0f1f'))
            for wy in range(int(base - hh + 30), base - 30, 60):
                for wx in range(int(x + 25), int(x + hw - 40), 60):
                    if rnd.random() < 0.38:
                        rrect(c, wx, wy, wx + 26, wy + 32, 3, P('#ffc76e', rnd.uniform(0.55, 0.95)))
                        c.drawRect(skia.Rect(wx - 10, wy - 10, wx + 36, wy + 42), P('#ffb85a', 0.12, blur=10))
            if rnd.random() < 0.5:
                tx = x + hw + 10
                c.drawCircle(tx, base - 70, 60, P('#080b17'))
                c.drawCircle(tx + 30, base - 110, 50, P('#080b17'))
            x += hw + rnd.uniform(10, 80)
        c.drawRect(skia.Rect(0, 885, W, H), P(shader=lin(0, 885, 0, H, ['#1a2036', '#0c1020'])))
        c.drawLine(0, 886, W, 886, P('#38405e', stroke=4))
        for y in range(915, H, 34):
            c.drawLine(0, y, W, y, P('#141a2e', stroke=2))

    img = layer(W, H, f)
    _roof['img'] = img
    return img


def rooftop(c, t, dot=None, dot_col='#ffffff', kid_pose=None, label=None):
    draw_img(c, rooftop_bg(), 0, 0)
    twinkles(c, t, n=20, seed=12, region=(0, 0, W, 560))
    if dot:
        glow_dot(c, dot[0], dot[1], 3.4, dot_col, flare=True)
    telescope(c, 960, 886, 1.15, ang=-36)
    person(c, 820, 888, 205, kid=True, pose=kid_pose or dict(rarm=62, rarm2=78, larm=12, larm2=6), shadow=True)


def iss_dot(t, dur):
    u = clamp(t / max(1, dur))
    return (260 + 1380 * u, 360 - 150 * math.sin(math.pi * u))


# ======================= OPEN =======================
def scene_open(C):
    def A(c, t, st):
        z = 1.0 + 0.07 * (t / C.L(4)) if t < C.L(4) else 1.07
        fx, fy = 960, 600
        if t >= C.L(4):
            e = eio((t - C.L(4)) / 3.2)
            z = lerp(1.07, 2.3, e)
            fx, fy = lerp(960, EARTH_STAR[0], e), lerp(600, EARTH_STAR[1], e)
        c.save()
        cam(c, fx, fy, z)
        sun_y = lerp(800, 905, ss(0.5, C.E(1), t))
        star_a = lerp(0.25, 1.0, ss(C.L(1), C.E(2), t))
        ring = (t - C.L(3)) if t >= C.L(3) else -1
        mars_dusk(c, t, sun_y=sun_y, star_a=star_a, earth_ring=ring)
        c.restore()
        vignette(c, 0.5)

    def B(c, t, st):
        c.save()
        z = 1.0 + 0.05 * st
        cam(c, 900, 600, z)
        rooftop(c, t, dot=(1240, 250), kid_pose=dict(rarm=62, rarm2=78))
        c.restore()
        vignette(c, 0.6)

    def Ttl(c, t, st):
        fill(c, '#03050c')
        c.save()
        cam(c, 960, 540, 1.0 + 0.02 * st)
        draw_img(c, starfield(seed=31, n=500), -st * 12, 0)
        draw_img(c, starfield(seed=31, n=500), W - st * 12, 0)
        c.restore()
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 560, 900, [('#1c2f66', 0.55), ('#03050c', 0)])))
        a1 = eout(st / 0.5)
        text(c, 'YOU LIVE EVERY LEVEL OF', 960, 420 + (1 - a1) * 30, 68, 'black', '#ffffff', a1, shadow=0.4)
        sc = lerp(1.25, 1.0, eout((st - 0.25) / 0.45))
        a2 = clamp((st - 0.25) / 0.25)
        c.save()
        c.translate(960, 610)
        c.scale(sc, sc)
        text(c, 'BEING AN ASTRONAUT', 0, 0, 178, 'anton', YEL, a2, shadow=0.5)
        c.restore()
        for i in range(10):
            on = st > 0.9 + i * 0.16
            x0 = 960 - 5 * 74 + i * 74
            rrect(c, x0, 690, x0 + 62, 708, 4, P(YEL if on else '#ffffff', 1.0 if on else 0.2))
        text(c, 'LEVEL 1', 960 - 5 * 74, 750, 28, 'bold', '#9aa6bd', clamp(st - 0.8), align='left')
        text(c, 'LEVEL 10', 960 + 5 * 74 - 12, 750, 28, 'bold', '#9aa6bd', clamp(st - 0.8), align='right')

    shots = [(0, A), (C.cut(5), B), (C.cut(6), Ttl)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= LEVEL 1: DREAMER =======================
def person_icon(c, x, y, s, color, a=1.0):
    c.drawCircle(x, y - 13 * s, 6 * s, P(color, a))
    rrect(c, x - 8 * s, y - 5 * s, x + 8 * s, y + 13 * s, 6 * s, P(color, a))


def scene_dreamer(C):
    def A(c, t, st):
        c.save()
        cam(c, 900, 700, 1.0 + 0.012 * st)
        rooftop(c, t, dot=iss_dot(t, C.dur), kid_pose=dict(rarm=62, rarm2=78))
        if t > C.L(2):
            x, y = iss_dot(t, C.dur)
            for k in range(1, 14):
                px, py = iss_dot(t - k * 0.09, C.dur)
                c.drawCircle(px, py, 2.2, P('#ffffff', 0.35 * (1 - k / 14)))
        c.restore()
        vignette(c, 0.55)

    def B(c, t, st):
        fill(c, '#000000')
        R = 470
        c.save()
        pth = skia.Path()
        pth.addCircle(960, 540, R)
        c.clipPath(pth, doAntiAlias=True)
        vgrad(c, ['#050817', '#0c1430'])
        draw_img(c, starfield(seed=44, n=360), -((st * 40) % W), 0)
        draw_img(c, starfield(seed=44, n=360), W - ((st * 40) % W), 0)
        iss(c, 960 + 30 * math.sin(st * 0.7), 540 + 14 * math.sin(st * 0.5), 0.75, rot=-8 + 2 * math.sin(st * 0.4))
        c.drawCircle(960, 540, R, P(shader=rad(960, 540, R, [('#000000', 0), ('#000000', 0), ('#000000', 0.85)], [0, 0.72, 1])))
        c.restore()
        c.drawCircle(960, 540, R + 8, P('#1d2233', stroke=18))
        for k in range(4):
            a0 = k * 90 + 45
            c.drawLine(960 + math.cos(math.radians(a0)) * (R - 30), 540 + math.sin(math.radians(a0)) * (R - 30),
                       960 + math.cos(math.radians(a0)) * (R - 70), 540 + math.sin(math.radians(a0)) * (R - 70), P('#ffffff', 0.35, stroke=2))
        e = eout(st / 0.5)
        text(c, 'INTERNATIONAL SPACE STATION', 960, 1000 - (1 - e) * 20, 38, 'black', YEL, e, shadow=0.5)
        if t > C.L(4):
            pu = clamp((t - C.L(4)) / 0.4)
            pill(c, 'PEOPLE ON BOARD — RIGHT NOW', 960, 100, 32, accent=YEL, a=pu)

    def Bk(c, t, st):
        c.save()
        cam(c, 840, 760, lerp(1.0, 1.55, eout(st / 1.2)))
        rooftop(c, t, dot=iss_dot(t, C.dur), kid_pose=dict(rarm=160, rarm2=175, larm=12))
        c.restore()
        vignette(c, 0.6)

    rnd = random.Random(370)
    order = list(range(370))
    rnd.shuffle(order)
    rank = {k: i for i, k in enumerate(order)}

    def D(c, t, st):
        vgrad(c, ['#070b1b', '#111a3a'])
        n_show = int(370 * clamp(st / 2.2))
        cnt = int(370 * eout(st / 2.2))
        flash = clamp(1 - abs((t - C.L(7) - 0.2) / 0.35)) if t > C.L(7) else 0
        text(c, '%d' % cnt, 960, 260, 170, 'anton', YEL, 1.0, shadow=0.5)
        text(c, 'PEOPLE EVER SELECTED AS NASA ASTRONAUTS', 960, 320, 34, 'black', '#ffffff', clamp(st / 0.6))
        cols, sp = 37, 44
        x0 = 960 - (cols - 1) * sp / 2
        for k in range(370):
            r_, c_ = divmod(k, cols)
            on = rank[k] < n_show
            colr = mix('#9fb0d4', YEL, flash) if on else '#ffffff'
            person_icon(c, x0 + c_ * sp, 410 + r_ * 50, 1.15, colr, 1.0 if on else 0.08)
        if t > C.L(7):
            sc = lerp(1.6, 1.0, eout((t - C.L(7)) / 0.2))
            c.save()
            c.translate(1500, 290)
            c.scale(sc, sc)
            text(c, 'EVER.', 0, 0, 120, 'anton', '#ffffff', clamp((t - C.L(7)) / 0.12), shadow=0.6)
            c.restore()

    def card(c, x, y, s, a, title, kind, glow=0.0):
        c.save()
        c.translate(x, y)
        c.scale(s, s)
        c.rotate({'math': -4, 'sci': 3, 'swim': -2}[kind])
        if glow > 0:
            rrect(c, -230, -190, 230, 190, 30, P(YEL, 0.5 * glow, blur=26))
        rrect(c, -215, -175, 215, 175, 26, P('#f7f3e8', a))
        rrect(c, -215, -175, 215, 175, 26, P(YEL, a * glow, stroke=8))
        if kind == 'math':
            text(c, 'π  x²  √', 0, 10, 96, 'black', '#1a2a55', a)
        elif kind == 'sci':
            p = skia.Path()
            p.moveTo(-40, -90)
            p.lineTo(-40, -20)
            p.lineTo(-95, 60)
            p.quadTo(-100, 75, -80, 75)
            p.lineTo(80, 75)
            p.quadTo(100, 75, 95, 60)
            p.lineTo(40, -20)
            p.lineTo(40, -90)
            c.drawPath(p, P('#1a2a55', a, stroke=10))
            lq = skia.Path()
            lq.moveTo(-70, 30)
            lq.lineTo(70, 30)
            lq.lineTo(90, 66)
            lq.lineTo(-90, 66)
            lq.close()
            c.drawPath(lq, P('#2bb3a3', a))
        else:
            for k in range(3):
                p = skia.Path()
                yy = -50 + k * 42
                p.moveTo(-120, yy)
                for xx in range(-120, 125, 10):
                    p.lineTo(xx, yy + 14 * math.sin(xx * 0.05 + k))
                c.drawPath(p, P('#2b6fd6', a, stroke=10))
        text(c, title, 0, 140, 44, 'black', '#1a2a55', a)
        c.restore()

    def E(c, t, st):
        vgrad(c, ['#0e1833', '#14224a'])
        for x in range(0, W, 60):
            c.drawLine(x, 0, x, H, P('#1d2c58', stroke=1.5))
        for y in range(0, H, 60):
            c.drawLine(0, y, W, y, P('#1d2c58', stroke=1.5))
        text(c, 'THE BORING STUFF', 960, 190, 92, 'anton', '#ffffff', eout(st / 0.4), shadow=0.4)
        p9 = C.L(9)
        d9 = C.ld[9]
        glow = clamp((t - C.L(10)) / 0.6) if t > C.L(10) else 0
        lift = -30 * eio(glow)
        for i, (kind, title, x) in enumerate((('math', 'MATH', 420), ('sci', 'SCIENCE', 960), ('swim', 'SWIMMING', 1500))):
            t0 = p9 + d9 * (i / 3.0)
            k = back((t - t0) / 0.35) if t >= t0 else 0
            if k > 0:
                card(c, x, 560 + lift, k, clamp(k), title, kind, glow=glow)

    shots = [(0, A), (C.cut(3), B), (C.cut(5), Bk), (C.cut(6), D), (C.cut(8), E)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= LEVEL 2: APPLICANT =======================
def room_bg(c, t, lamp=1.0):
    vgrad(c, ['#0a0e1b', '#151b2e'])
    rrect(c, 160, 150, 560, 520, 8, P('#05070f'))
    c.save()
    pth = skia.Path()
    pth.addRect(skia.Rect(176, 166, 544, 504))
    c.clipPath(pth)
    vgrad(c, ['#070b1f', '#1a2650'], x0=176, y0=166, x1=544, y1=504)
    draw_img(c, starfield(w=400, h=360, n=60, seed=5), 170, 160)
    c.restore()
    c.drawLine(360, 166, 360, 504, P('#05070f', stroke=10))
    c.drawLine(176, 335, 544, 335, P('#05070f', stroke=10))
    c.drawRect(skia.Rect(0, 900, W, H), P('#10141f'))
    c.drawLine(0, 900, W, 900, P('#2b3142', stroke=4))


def laptop_side(c, x, y, lid=110, glow=1.0):
    c.drawRect(skia.Rect(x - 150, y - 14, x + 150, y), P('#9aa3b1'))
    hx, hy = x + 150, y - 14
    phi = math.radians(180 + lid)
    ex, ey = hx + math.cos(phi) * 280, hy + math.sin(phi) * 280
    c.drawLine(hx, hy, ex, ey, P('#c3cad5', stroke=14))
    if glow > 0:
        mx, my = (hx + ex) / 2 - 40, (hy + ey) / 2
        c.drawCircle(mx - 120, my, 420, P(shader=rad(mx - 120, my, 420, [('#8fc0ff', 0.25 * glow), ('#8fc0ff', 0)])))
        c.drawLine(hx - 6, hy - 4, ex - 6, ey - 2, P('#cfe4ff', 0.9 * glow, stroke=6))


def scene_applicant(C):
    def A(c, t, st):
        lid_t = C.L(2) + C.ld[2] * 0.62
        if C.L(2) <= t < lid_t and (t - C.L(2)) < C.ld[2] * 0.55:
            # screen insert
            vgrad(c, ['#0d1430', '#18224a'])
            rrect(c, 260, 120, 1660, 960, 26, P('#0a0d18'))
            rrect(c, 290, 150, 1630, 930, 14, P('#f4f6fa'))
            text(c, 'ASTRONAUT CANDIDATE APPLICATION', 960, 260, 50, 'black', '#132044')
            for i, lab in enumerate(('Degree: M.S. Engineering', 'Experience: 7 years', 'Physical: Ready')):
                rrect(c, 420, 320 + i * 100, 1500, 390 + i * 100, 10, P('#e3e8f0'))
                text(c, lab, 450, 368 + i * 100, 34, 'bold', '#33415f', align='left')
            u = (t - C.L(2)) / (C.ld[2] * 0.55)
            done = u > 0.45
            bc = '#1f9d55' if done else '#2b6fd6'
            sc = 0.94 if 0.38 < u < 0.46 else 1.0
            c.save()
            c.translate(960, 760)
            c.scale(sc, sc)
            rrect(c, -230, -60, 230, 60, 30, P(bc))
            text(c, 'SUBMITTED ✓' if done else 'SUBMIT', 0, 18, 48, 'black', '#ffffff')
            c.restore()
            if not done:
                cx, cy = lerp(1300, 980, eout(u / 0.4)), lerp(900, 780, eout(u / 0.4))
                p = skia.Path()
                p.moveTo(cx, cy)
                p.lineTo(cx, cy + 46)
                p.lineTo(cx + 12, cy + 34)
                p.lineTo(cx + 30, cy + 40)
                p.close()
                c.drawPath(p, P('#111111'))
            return
        c.save()
        cam(c, 900, 600, 1.0 + 0.01 * st)
        room_bg(c, t)
        dip = ss(C.L(1), C.L(1) + 0.6, t)
        rrect(c, 700, 240, 1000, 440, 8, P('#6b5428'))
        rrect(c, 716, 256, 984, 424, 4, P('#efe6cf'))
        text(c, 'MASTER OF SCIENCE', 850, 320, 26, 'black', '#3a2f1a')
        text(c, 'ENGINEERING', 850, 372, 40, 'anton', '#3a2f1a')
        c.drawRect(skia.Rect(690, 230, 1010, 450), P(shader=rad(850, 340, 260, [('#ffd98a', 0.35 * dip), ('#ffd98a', 0)])))
        rrect(c, 880, 700, 1560, 724, 6, P('#3a3226'))
        c.drawRect(skia.Rect(900, 724, 920, 900), P('#2a241b'))
        c.drawRect(skia.Rect(1520, 724, 1540, 900), P('#2a241b'))
        rrect(c, 640, 765, 820, 790, 8, P('#2b3142'))
        c.drawRect(skia.Rect(720, 790, 740, 900), P('#232838'))
        rrect(c, 630, 600, 656, 790, 8, P('#2b3142'))
        typing = 0 if t > C.L(2) else math.sin(t * 22) * 4
        person(c, 760, 900, 330, pose=dict(POSE_SIT, rarm=78 + typing, rarm2=96, larm=74 - typing, larm2=92))
        lid = 112 if t < lid_t else lerp(112, 2, eout((t - lid_t) / 0.35))
        laptop_side(c, 1060, 700, lid=lid, glow=0 if lid < 30 else 1)
        c.drawRect(skia.Rect(1440, 560, 1460, 700), P('#232838'))
        c.drawCircle(1450, 556, 46, P('#3a4157'))
        c.drawCircle(1450, 600, 300, P(shader=rad(1450, 600, 300, [('#ffcf7a', 0.25), ('#ffcf7a', 0)])))
        c.restore()
        vignette(c, 0.6)

    rnd = random.Random(8000)
    chosen = set(rnd.sample(range(8000), 10))

    def B(c, t, st):
        vgrad(c, ['#070b1b', '#0f1734'])
        cols, rows, sp = 160, 50, 10.6
        x0 = 960 - (cols - 1) * sp / 2
        y0 = 345
        sel = t > C.L(4)
        e = ss(C.L(4), C.L(4) + 0.6, t)
        dim = P('#c9d4ee', lerp(0.9, 0.13, e))
        wave = st * 1.4
        pth = skia.Path()
        for k in range(8000):
            r_, c_ = divmod(k, cols)
            if (r_ + c_) / (rows + cols) > wave:
                continue
            if k in chosen and sel:
                continue
            pth.addCircle(x0 + c_ * sp, y0 + r_ * sp, 3.1)
        c.drawPath(pth, dim)
        if sel:
            for k in chosen:
                r_, c_ = divmod(k, cols)
                rr = lerp(3.6, 11, e)
                c.drawCircle(x0 + c_ * sp, y0 + r_ * sp, rr * 2.2, P(YEL, 0.35 * e, blur=8))
                c.drawCircle(x0 + c_ * sp, y0 + r_ * sp, rr, P(YEL))
        if not sel:
            n = int(8000 * eout(st / 1.6))
            text(c, '{:,}+'.format(n), 960, 220, 150, 'anton', '#ffffff', 1, shadow=0.4)
            text(c, 'APPLIED', 960, 290, 40, 'black', '#9fb0d4', clamp(st / 0.6))
        else:
            if t < C.L(5):
                text(c, '10', 960, 220, 150, 'anton', YEL, 1, shadow=0.4)
                text(c, 'GOT IN', 960, 290, 40, 'black', YEL, 1)
            else:
                k = back((t - C.L(5)) / 0.35)
                c.save()
                c.translate(960, 220)
                c.scale(k, k)
                text(c, '1 IN 800', 0, 0, 150, 'anton', YEL, 1, shadow=0.4)
                c.restore()
                text(c, 'ODDS OF GETTING IN', 960, 290, 40, 'black', '#ffffff', 1)

    months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT']

    def Cal(c, t, st):
        vgrad(c, ['#0b1020', '#18203d'])
        u = st / max(0.1, C.ld[6] * 0.6)
        mi = min(len(months) - 1, int(u * 9))
        c.save()
        c.translate(960, 560)
        c.rotate(-3)
        rrect(c, -300, -300, 300, 300, 20, P('#f6f6f2'))
        c.save()
        pth = skia.Path()
        pth.addRRect(skia.RRect.MakeRectXY(skia.Rect(-300, -300, 300, 300), 20, 20))
        c.clipPath(pth, doAntiAlias=True)
        c.drawRect(skia.Rect(-300, -300, 300, -170), P('#e0463d'))
        c.restore()
        text(c, months[mi], 0, -205, 80, 'anton', '#ffffff')
        for r_ in range(5):
            for c_ in range(7):
                c.drawCircle(-230 + c_ * 77, -110 + r_ * 80, 9, P('#c9c9c2'))
        flip = (u * 9) % 1.0
        if u < 1:
            c.save()
            c.scale(1, 1 - flip)
            rrect(c, -300, -300, 300, 0, 20, P('#ececE6'.lower(), 0.9))
            c.restore()
        c.restore()
        stamp(c, 'INTERVIEW', 960, 640, st - C.ld[6] * 0.7, size=130)

    def Med(c, t, st):
        vgrad(c, ['#04141a', '#082a33'])
        for x in range(0, W, 80):
            c.drawLine(x, 0, x, H, P('#0d3a45', stroke=1))
        for y in range(0, H, 80):
            c.drawLine(0, y, W, y, P('#0d3a45', stroke=1))
        p = skia.Path()
        first = True
        for x in range(0, 1300, 4):
            ph = (x * 0.01 - st * 5.0) % 6.0
            y = 540
            if 2.0 < ph < 2.15:
                y = 540 - (ph - 2.0) / 0.15 * 230
            elif 2.15 <= ph < 2.35:
                y = 310 + (ph - 2.15) / 0.2 * 380
            elif 2.35 <= ph < 2.5:
                y = 690 - (ph - 2.35) / 0.15 * 150
            elif 3.2 < ph < 3.6:
                y = 540 - 40 * math.sin((ph - 3.2) / 0.4 * math.pi)
            if first:
                p.moveTo(80 + x, y)
                first = False
            else:
                p.lineTo(80 + x, y)
        c.drawPath(p, P('#3dff9a', 0.35, stroke=12, blur=6))
        c.drawPath(p, P('#3dff9a', stroke=4))
        items = ['VISION', 'HEART', 'BLOOD WORK', 'BALANCE', 'PSYCH EVAL']
        for i, it in enumerate(items):
            a = clamp((st - 0.3 - i * 0.55) / 0.25)
            if a <= 0:
                continue
            y = 250 + i * 120
            rrect(c, 1440, y - 60, 1840, y + 30, 14, P('#0e3640', a))
            text(c, it, 1470, y, 40, 'black', '#ffffff', a, align='left')
            text(c, '✓', 1800, y, 46, 'black', '#3dff9a', a, align='right')

    def Ph(c, t, st):
        fill(c, '#030407')
        ring = t > C.L(9)
        rt = t - C.L(9)
        jit = (math.sin(rt * 70) * 5 if ring and (rt % 1.0) < 0.6 else 0)
        c.save()
        cam(c, 960, 560, 1.0 + 0.02 * (t - C.L(8)))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 560, 900, [('#1a1f2e', 0.9), ('#030407', 0)])))
        if ring:
            c.drawCircle(960 + jit, 540, 520, P(shader=rad(960, 540, 520, [('#7fd1a6', 0.35), ('#7fd1a6', 0)])))
            for k in range(3):
                rr = 230 + ((rt * 160 + k * 80) % 240)
                c.drawCircle(960, 540, rr, P('#7fffc0', 0.35 * (1 - (rr - 230) / 240), stroke=4))
        c.save()
        c.translate(960 + jit, 540)
        c.rotate(-8)
        rrect(c, -150, -300, 150, 300, 36, P('#0d0f15'))
        rrect(c, -138, -288, 138, 288, 28, P('#11141c' if not ring else '#132a22'))
        if ring:
            a = clamp(rt / 0.2)
            text(c, 'INCOMING CALL', 0, -170, 30, 'bold', '#9fe9c4', a)
            text(c, 'Houston, TX', 0, -100, 52, 'black', '#ffffff', a)
            c.drawCircle(-70, 190, 44, P('#e0463d', a))
            c.drawCircle(70, 190, 44, P('#26c06a', a))
        c.restore()
        c.restore()
        particles(c, t, 30, 77, (0, 0, W, H), '#ffffff', a=0.12, rmin=1, rmax=2, vx=5, vy=-4)
        vignette(c, 0.7)

    shots = [(0, A), (C.cut(3), B), (C.cut(6), Cal), (C.cut(7), Med), (C.cut(8), Ph)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= LEVEL 3: CANDIDATE =======================
def scene_candidate(C):
    def A(c, t, st):
        vgrad(c, ['#070b1b', '#13204a'])
        draw_img(c, starfield(seed=61, n=260), 0, 0, alpha=0.7)
        sx = math.cos(clamp(1 - st / 0.8) * math.pi * 2.5)
        c.save()
        c.translate(960, 400)
        c.scale(max(0.05, abs(sx)) * lerp(0.6, 1.0, eout(st / 0.8)), lerp(0.6, 1.0, eout(st / 0.8)))
        c.drawCircle(0, 0, 250, P(YEL))
        c.drawCircle(0, 0, 232, P('#14254f'))
        c.drawCircle(0, 0, 200, P(shader=rad(-60, -80, 300, ['#2a4a95', '#0c1736'])))
        for k in range(7):
            a = k * 51.4
            glow_dot(c, math.cos(math.radians(a)) * 150, math.sin(math.radians(a)) * 150 - 10, 4, '#ffffff', flare=False)
        person(c, 0, 120, 210, suit=True, helmet=True, band=True)
        c.restore()
        ra = eout((st - 0.6) / 0.4)
        rrect(c, 560, 690, 1360, 780, 16, P(YEL, ra))
        text(c, 'ASTRONAUT CANDIDATE', 960, 756, 60, 'anton', '#14254f', ra)
        if t > C.L(1):
            u = clamp((t - C.L(1) - 0.5) / (C.ld[1] - 0.5))
            rrect(c, 560, 830, 1360, 860, 15, P('#ffffff', 0.18))
            rrect(c, 560, 830, 560 + 800 * eio(u), 860, 15, P(YEL))
            text(c, 'YEAR 0', 560, 905, 30, 'bold', '#9fb0d4', 1, align='left')
            text(c, 'YEAR 2', 1360, 905, 30, 'bold', '#9fb0d4', 1, align='right')
            text(c, 'TRAINING', 960, 905, 30, 'black', '#ffffff', 1)

    def Jet(c, t, st):
        vgrad(c, ['#1f5fb5', '#5fa4e6', '#b8dcff'], [0, 0.6, 1])
        for i in range(9):
            x = (i * 300 + st * 900) % (W + 600) - 300
            cloud(c, x, 860 + (i % 3) * 50, 1.6, 0.9)
        for i in range(6):
            x = (i * 420 + st * 420) % (W + 600) - 300
            cloud(c, x, 300 + (i % 2) * 120, 0.9, 0.5)
        for i in range(14):
            y = 150 + (i * 67) % 800
            x = (i * 331 + st * 2200) % (W + 400) - 200
            c.drawLine(x, y, x + 180, y, P('#ffffff', 0.35, stroke=2))
        jet(c, 960 + 20 * math.sin(st * 1.3), 500 + 22 * math.sin(st * 1.9), 1.5, rot=-4 + 3 * math.sin(st * 1.1))
        pill(c, 'T-38 TALON', 960, 760, 34, accent=YEL, a=clamp(st / 0.4))
        for i in range(5):
            x = (i * 520 + st * 1500) % (W + 800) - 400
            cloud(c, x, 1040, 2.2, 0.95)

    def Rus(c, t, st):
        vgrad(c, ['#2a1d14', '#3d2b1d'])
        for k in range(40):
            c.drawLine(0, k * 30, W, k * 30 + 40, P('#4a3424', 0.4, stroke=8))
        u = clamp((st - C.ld[3] * 0.45) / 0.4)
        sx = math.cos(u * math.pi)
        c.save()
        c.translate(960, 540)
        c.rotate(-3)
        c.scale(max(0.02, abs(sx)), 1)
        rrect(c, -440, -260, 440, 260, 24, P('#000000', 0.4, blur=20))
        rrect(c, -430, -250, 430, 250, 24, P('#fbfaf5'))
        if sx > 0:
            text(c, 'ПРИВЕТ', 0, 50, 160, 'black', '#1a2a55')
            text(c, 'РУССКИЙ ЯЗЫК', 0, 180, 34, 'bold', '#e0463d')
        else:
            c.scale(-1, 1)
            text(c, 'HELLO', 0, 50, 160, 'black', '#1a2a55')
            text(c, 'RUSSIAN', 0, 180, 34, 'bold', '#e0463d')
        c.restore()

    rays = [(random.Random(k).uniform(-200, W + 200), random.Random(k + 9).uniform(60, 180)) for k in range(9)]

    def Pool(c, t, st):
        vgrad(c, ['#0a7ab5', '#075088', '#032845'], [0, 0.5, 1])
        for i, (x, w) in enumerate(rays):
            sway = 80 * math.sin(st * 0.5 + i)
            p = skia.Path()
            p.moveTo(x + sway, -10)
            p.lineTo(x + sway + w, -10)
            p.lineTo(x + sway * 2.2 + w * 3.5 - 400, H)
            p.lineTo(x + sway * 2.2 - 400, H)
            p.close()
            c.drawPath(p, P('#bfe9ff', 0.07 + 0.04 * math.sin(st + i)))
        for k in range(16):
            p = skia.Path()
            y0 = 40 + k * 12
            p.moveTo(0, y0)
            for x in range(0, W + 40, 40):
                p.lineTo(x, y0 + 10 * math.sin(x * 0.01 + st * 2 + k))
            c.drawPath(p, P('#d9f4ff', 0.08, stroke=3))
        for x in range(-800, W + 800, 160):
            c.drawLine(960 + (x - 960) * 0.4, 860, x, H, P('#0a3d63', stroke=3))
        c.drawRect(skia.Rect(0, 855, W, 862), P('#0a3d63'))
        mx = 960 + 40 * math.sin(st * 0.2)
        rrect(c, mx - 520, 470, mx + 360, 760, 140, P(shader=lin(0, 470, 0, 760, ['#e6ebf0', '#9fb0bf'])))
        for k in range(6):
            c.drawLine(mx - 420 + k * 130, 480, mx - 420 + k * 130, 750, P('#8292a3', stroke=3))
        c.drawLine(mx - 440, 500, mx + 280, 500, P('#e6b422', stroke=8))
        c.drawCircle(mx + 240, 615, 60, P('#5e6d7d'))
        c.drawCircle(mx + 240, 615, 44, P('#2a3540'))
        fy = 600 + 18 * math.sin(st * 0.9)
        person(c, mx + 330, fy, 300, suit=True, helmet=True, pose=POSE_FLOAT, rot=-28 + 4 * math.sin(st * 0.6))
        for (dx, dy, ph) in ((-760, 330, 0.0), (520, 260, 1.7)):
            bx, by = mx + dx, dy + 14 * math.sin(st * 1.1 + ph)
            person(c, bx, by, 190, body='#0a2236', band=False, pose=dict(POSE_FLOAT, larm=-80, rarm=90), rot=70)
            for b in range(7):
                age = (st * 1.2 + b * 0.37 + ph) % 2.5
                c.drawCircle(bx + 20 + 10 * math.sin(age * 5 + b), by - 160 - age * 160, 4 + b % 3 * 2, P('#e6f7ff', 0.6 * (1 - age / 2.5), stroke=2))
        particles(c, t, 70, 31, (0, 0, W, H), '#e6f7ff', a=0.45, rmin=2, rmax=6, vx=0, vy=-70)
        vignette(c, 0.55)

    trees = [(random.Random(k).uniform(-100, W + 100), random.Random(k + 3).uniform(260, 520), k % 3) for k in range(26)]

    def Snow(c, t, st):
        vgrad(c, ['#050913', '#101b33', '#1c2c4c'], [0, 0.6, 1])
        draw_img(c, starfield(seed=71, n=200), 0, 0, alpha=0.6)
        for (x, h_, layer_) in sorted(trees, key=lambda q: q[2]):
            colr = ['#0f1a2e', '#0a1222', '#060b16'][layer_]
            base = 820 + layer_ * 30
            for k in range(3):
                p = skia.Path()
                w_ = h_ * 0.36 * (1 - k * 0.22)
                ty = base - h_ * (0.35 + k * 0.28)
                p.moveTo(x - w_, ty + h_ * 0.35)
                p.lineTo(x, ty - h_ * 0.2)
                p.lineTo(x + w_, ty + h_ * 0.35)
                p.close()
                c.drawPath(p, P(colr))
        c.drawRect(skia.Rect(0, 860, W, H), P(shader=lin(0, 860, 0, H, ['#9fb1cc', '#5d6f8f'])))
        fx, fy = 1040, 930
        flick = 0.8 + 0.2 * noise1(st * 6, 3)
        c.drawCircle(fx, fy - 40, 420, P(shader=rad(fx, fy - 40, 420, [('#ff9a3c', 0.45 * flick), ('#ff9a3c', 0)])))
        for k in range(-2, 3):
            c.drawLine(fx + k * 26 - 30, fy + 14, fx + k * 20 + 30, fy - 10, P('#3b2414', stroke=14))
        draw_flame(c, fx, fy - 10, 70 * flick, -150 * flick, st, seed=2)
        rrect(c, 760, 900, 960, 940, 18, P('#4a2f1c'))
        person(c, 860, 935, 300, pose=dict(POSE_SIT, rarm=60, rarm2=80, larm=50, larm2=70), body='#6b7a5a')
        particles(c, t, 120, 13, (0, 0, W, H), '#ffffff', a=0.75, rmin=1.5, rmax=4, vx=-20, vy=60)
        vignette(c, 0.6)

    def Grad(c, t, st):
        vgrad(c, ['#0c1226', '#1a2448'])
        if t < C.L(7) - 0.1:
            for k in range(80):
                rnd = random.Random(k)
                x0, vx, vy = rnd.uniform(600, 1320), rnd.uniform(-350, 350), rnd.uniform(-700, -350)
                age = st
                x, y = x0 + vx * age, 700 + vy * age + 600 * age * age
                c.save()
                c.translate(x, y)
                c.rotate(age * rnd.uniform(-400, 400))
                c.drawRect(skia.Rect(-7, -12, 7, 12), P(rnd.choice([YEL, '#4fc3f7', '#ff6b6b', '#ffffff'])))
                c.restore()
            person(c, 960, 900, 420, pose=dict(rarm=165, rarm2=170, larm=-20), body='#3b63b8')
            text(c, 'GRADUATED', 960, 260, 120, 'anton', YEL, eout(st / 0.3), shadow=0.5)
            return
        rrect(c, 640, 830, 1280, 860, 8, P('#5b4630'))
        for lx in (680, 1240):
            c.drawRect(skia.Rect(lx - 8, 860, lx + 8, 960), P('#3b2f22'))
        bounce = 10 * abs(math.sin(st * 6))
        person(c, 900, 960, 380, pose=dict(POSE_SIT, lleg2=6 + bounce * 0.8, rarm=30, rarm2=60, larm=25, larm2=55), body=GRAY)
        cx, cy = 1450, 360
        c.drawCircle(cx, cy, 170, P('#f4f6fa'))
        c.drawCircle(cx, cy, 170, P('#2b3142', stroke=12))
        for k in range(12):
            a = math.radians(k * 30)
            c.drawLine(cx + math.cos(a) * 140, cy + math.sin(a) * 140, cx + math.cos(a) * 158, cy + math.sin(a) * 158, P('#2b3142', stroke=6))
        ah = st * 360 * 0.6
        am = st * 360 * 6
        c.drawLine(cx, cy, cx + math.sin(math.radians(ah)) * 80, cy - math.cos(math.radians(ah)) * 80, P('#2b3142', stroke=12))
        c.drawLine(cx, cy, cx + math.sin(math.radians(am)) * 125, cy - math.cos(math.radians(am)) * 125, P('#e0463d', stroke=6))
        dots = '.' * (1 + int(st * 2) % 3)
        text(c, 'WAITING FOR A SEAT' + dots, 300, 320, 64, 'anton', '#ffffff', clamp(st / 0.4), align='left')

    shots = [(0, A), (C.cut(2), Jet), (C.cut(3), Rus), (C.cut(4), Pool), (C.cut(5), Snow), (C.cut(6), Grad)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= LEVEL 4: LAUNCH =======================
def tower(c, x, top, bottom, w=90):
    c.drawRect(skia.Rect(x, top, x + w, bottom), P('#151a26'))
    y = top
    while y < bottom:
        c.drawLine(x, y, x + w, y + w, P('#2a3142', stroke=4))
        c.drawLine(x + w, y, x, y + w, P('#2a3142', stroke=4))
        y += w
    c.drawRect(skia.Rect(x, top, x + w, bottom), P('#2a3142', stroke=5))


def pad_scene(c, t, st, rocket_y=0.0, flame=0.0, elev=None, walker=None, vapor=True, glow=0.0):
    vgrad(c, ['#04071a', '#111c42', '#334675'], [0, 0.6, 1])
    draw_img(c, starfield(seed=81, n=260), 0, 0, alpha=0.55)
    for k, (bx, ang) in enumerate(((-100, -58), (W + 100, -122), (300, -75))):
        sway = 4 * math.sin(st * 0.4 + k)
        p = skia.Path()
        a1, a2 = math.radians(ang + sway - 4), math.radians(ang + sway + 4)
        p.moveTo(bx, 960)
        p.lineTo(bx + math.cos(a1) * 2400, 960 + math.sin(a1) * 2400)
        p.lineTo(bx + math.cos(a2) * 2400, 960 + math.sin(a2) * 2400)
        p.close()
        c.drawPath(p, P('#cfe3ff', 0.08))
    c.drawRect(skia.Rect(0, 900, W, H), P('#0a0d16'))
    c.drawRect(skia.Rect(700, 880, 1300, 905), P('#1d2333'))
    tower(c, 1060, 150, 900)
    c.drawRect(skia.Rect(1000, 236, 1060, 252), P('#2a3142'))
    if elev is not None:
        ey = lerp(860, 250, elev)
        rrect(c, 1068, ey - 36, 1142, ey, 4, P('#ffd98a'))
        c.drawCircle(1105, ey - 18, 90, P('#ffd98a', 0.25, blur=30))
    if vapor:
        smoke(c, 960, 905, st, -3.0, n=8, spread=1.2, seed=4, scale=0.28, col_='#c7d3e6', a=0.14)
    rocket_f9(c, 960, 900 + rocket_y, 760, flame=flame, t=st)
    if walker is not None:
        person(c, walker, 900, 90, suit=True, helmet=True, pose=pose_walk(st, 1.4), shadow=True)
    if glow > 0:
        fill(c, '#ff9a3c', 0.25 * glow)


def scene_launch(C):
    def A(c, t, st):
        u2 = ss(C.L(2), C.E(2), t)
        z = lerp(1.0, 2.3, eio(clamp((t - C.L(2) - C.ld[2] * 0.35) / (C.ld[2] * 0.65))))
        c.save()
        cam(c, 1010, 250, z)
        walker = lerp(560, 1040, clamp((t - C.L(2)) / (C.ld[2] * 0.4))) if t > C.L(2) and t < C.L(2) + C.ld[2] * 0.4 else None
        elev = clamp((t - C.L(2) - C.ld[2] * 0.4) / (C.ld[2] * 0.55)) if t > C.L(2) + C.ld[2] * 0.4 else None
        pad_scene(c, t, st, elev=elev, walker=walker)
        c.restore()
        if t < C.L(2):
            clock_text(c, '4:00 AM', 1640, 200, 96, a=clamp(st / 0.3))
        if C.L(1) <= t < C.L(2) + 0.3:
            pill(c, 'QUARANTINE: 14 DAYS  ✓', 420, 210, 40, accent=YEL, a=clamp((t - C.L(1)) / 0.3))
        vignette(c, 0.5)

    def Hatch(c, t, st):
        vgrad(c, ['#2c313d', '#1b1f28'])
        for x in range(0, W, 120):
            c.drawLine(x, 0, x, H, P('#232833', stroke=4))
        c.drawCircle(960, 540, 330, P('#14171f'))
        c.drawCircle(960, 540, 300, P(shader=rad(960, 540, 300, ['#cfe3ff', '#5a7bb0'])))
        u = eout(st / 0.9)
        c.save()
        c.translate(660, 540)
        c.scale(max(0.04, u), 1)
        c.drawCircle(300, 0, 300, P(shader=lin(0, -300, 600, 300, ['#d5dbe4', '#8b94a3'])))
        c.drawCircle(300, 0, 80, P('#5b6372', stroke=14))
        for k in range(4):
            a = math.radians(k * 90 + 45)
            c.drawLine(300, 0, 300 + math.cos(a) * 80, math.sin(a) * 80, P('#5b6372', stroke=10))
        c.restore()
        c.drawCircle(960, 540, 330, P('#3a404e', stroke=30))

    def Count(c, t, st):
        pad_scene(c, t, st)
        fill(c, '#000000', 0.35)
        u = st / max(0.3, C.ld[4])
        n = 3 - min(2, int(u * 3))
        ph = (u * 3) % 1.0
        sc = lerp(1.5, 1.0, eout(ph / 0.25))
        a = 1 - ss(0.86, 1.0, ph)
        c.save()
        c.translate(960, 640)
        c.scale(sc, sc)
        c.drawCircle(0, -130, 260, P(YEL, 0.8 * a, stroke=10))
        text(c, str(n), 0, 0, 380, 'anton', '#ffffff', a, shadow=0.5)
        c.restore()

    def Lift(c, t, st):
        u = st / max(0.5, C.ld[5])
        if u < 0.5:
            ry = -900 * ein(u / 0.5) ** 0.8
            dx, dy = shake(st, 14)
            c.save()
            c.translate(dx, dy)
            pad_scene(c, t, st, rocket_y=ry, flame=lerp(0.9, 1.3, clamp(u * 4)), vapor=False, glow=0.8)
            smoke(c, 960, 900, st, 0.0, n=70, spread=1.4, seed=6, scale=1.0, a=0.95)
            c.restore()
            c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 900, 1100, [('#ffb34d', 0.35), ('#ffb34d', 0)])))
            return
        dx, dy = shake(st, 22, 3)
        c.save()
        c.translate(dx, dy)
        vgrad(c, ['#2a2f3a', '#161a22'])
        c.drawCircle(1400, 430, 170, P('#0e1118'))
        sky = mix('#7fb2ff', '#05070f', clamp((u - 0.5) / 0.5))
        c.drawCircle(1400, 430, 150, P(sky))
        c.drawRect(skia.Rect(500, 700, 1150, 760), P('#3a404e'))
        person(c, 860, 720, 300, suit=True, helmet=True, pose=dict(POSE_SIT, rarm=40, rarm2=60, larm=35, larm2=55))
        c.restore()
        for k in range(10):
            y = 120 + k * 90
            x = (k * 377 + st * 3000) % (W + 400) - 200
            c.drawLine(x, y, x + 260, y, P('#ffffff', 0.12, stroke=3))
        text(c, 'G-FORCE', 300, 200, 60, 'anton', YEL, 0.85)

    def Float(c, t, st):
        vgrad(c, ['#2a2f3a', '#161a22'])
        c.drawCircle(1400, 430, 170, P('#0e1118'))
        c.save()
        pth = skia.Path()
        pth.addCircle(1400, 430, 150)
        c.clipPath(pth, doAntiAlias=True)
        fill(c, '#02030a')
        draw_earth(c, 1400, 430 + 1300, 1180, t=st)
        c.restore()
        c.drawRect(skia.Rect(500, 700, 1150, 760), P('#3a404e'))
        person(c, 860, 720, 300, suit=True, helmet=True, pose=dict(POSE_SIT, rarm=40, rarm2=60, larm=35, larm2=55))
        ft = max(0.0, t - C.L(6) - 0.4)
        c.save()
        c.translate(980 + ft * 25, 600 - ft * 45)
        c.rotate(ft * 40)
        rrect(c, -60, -4, 60, 4, 4, P('#ffd21f'))
        c.restore()
        if t > C.L(7):
            k = t - C.L(7)
            c.save()
            c.translate(1000 + k * 40, 640 - k * 70)
            c.rotate(-10 + k * 18)
            rrect(c, -90, -120, 90, 120, 6, P('#f4f1e6'))
            for i in range(7):
                c.drawLine(-60, -80 + i * 28, 60, -80 + i * 28, P('#9aa3b1', stroke=4))
            text(c, 'CHECKLIST', 0, -92, 22, 'black', '#e0463d')
            c.restore()

    def Orbit(c, t, st):
        fill(c, '#02030a')
        draw_img(c, starfield(seed=91, n=380), 0, 0)
        draw_earth(c, 960, 3350, 2700, t=st, light=(0.6, -0.9), night=0.4)
        c.drawCircle(1750, 660, 380, P(shader=rad(1750, 660, 380, [('#fff6dc', 0.9), ('#ffd88a', 0.25), ('#ffd88a', 0)], [0, 0.2, 1])))
        capsule(c, lerp(500, 1300, st / 4), 420 - 40 * math.sin(st * 0.3), 0.9, rot=-12)
        text(c, 'IN ORBIT', 960, 250, 150, 'anton', '#ffffff', eout(st / 0.5), shadow=0.5)

    shots = [(0, A), (C.cut(3), Hatch), (C.cut(4), Count), (C.cut(5), Lift), (C.cut(6), Float), (C.cut(8), Orbit)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= LEVEL 5: STATION =======================
def module_interior(c, t, tone='#d9dce2'):
    vgrad(c, [mix(tone, '#ffffff', 0.15), mix(tone, '#7d8594', 0.5)])
    cx, cy = 960, 500
    rrect(c, cx - 300, cy - 200, cx + 300, cy + 200, 60, P(mix(tone, '#9aa2b0', 0.35)))
    rrect(c, cx - 300, cy - 200, cx + 300, cy + 200, 60, P('#8a92a1', stroke=6))
    for (x0, y0) in ((0, 0), (W, 0), (0, H), (W, H)):
        c.drawLine(x0, y0, cx + (300 if x0 else -300) * 0.95, cy + (200 if y0 else -200) * 0.95, P('#a7aebb', stroke=6))
    for k in range(1, 6):
        f = k / 6
        x0, x1 = lerp(0, cx - 300, f), lerp(W, cx + 300, f)
        y0, y1 = lerp(0, cy - 200, f), lerp(H, cy + 200, f)
        c.drawRect(skia.Rect(x0, y0, x1, y1), P('#b7bdc8', 0.6, stroke=2))
    for k in range(5):
        rrect(c, 80 + k * 70, 300 + k * 18, 120 + k * 70, 330 + k * 18, 4, P(['#2b6fd6', '#e0463d', '#1f9d55', YEL, '#ffffff'][k], 0.9))
    c.drawLine(140, 820, 700, 640, P('#6b7a99', stroke=10))
    c.drawLine(W - 140, 820, W - 700, 640, P('#6b7a99', stroke=10))


def scene_station(C):
    def A(c, t, st):
        fill(c, '#02030a')
        draw_img(c, starfield(seed=101, n=400), 0, 0)
        draw_earth(c, 960, 3100, 2450, t=t, light=(-0.3, -1.0), night=0.35)
        iss(c, 960 + 30 * math.sin(st * 0.3), 430, 1.05, rot=-6 + 2 * math.sin(st * 0.4))
        for k in range(12):
            y = 120 + k * 80
            x = (k * 313 - st * 2600) % (W + 600) - 300
            c.drawLine(x, y, x + 320, y, P('#cfe3ff', 0.18, stroke=2))
        if t > C.L(0) + C.ld[0] * 0.45:
            k = clamp((t - C.L(0) - C.ld[0] * 0.45) / 0.3)
            text(c, '17,500 MPH', 960, 960, 130, 'anton', YEL, k, shadow=0.6)

    def B(c, t, st):
        fill(c, '#02030a')
        draw_img(c, starfield(seed=111, n=300), 0, 0, alpha=0.7)
        c.drawCircle(-200, 520, 500, P(shader=rad(-200, 520, 900, [('#fff2c4', 0.5), ('#fff2c4', 0)])))
        draw_earth(c, 960, 470, 190, t=t, light=(-0.9, 0), night=0.85)
        c.drawOval(skia.Rect(960 - 290, 470 - 290, 960 + 290, 470 + 290), P('#ffffff', 0.25, stroke=3))
        ang = st / 1.6 * 2 * math.pi
        px, py = 960 + math.cos(ang) * 290, 470 + math.sin(ang) * 290
        for k in range(1, 20):
            a2 = ang - k * 0.05
            c.drawCircle(960 + math.cos(a2) * 290, 470 + math.sin(a2) * 290, 4, P(YEL, 0.5 * (1 - k / 20)))
        glow_dot(c, px, py, 6, YEL, flare=False)
        text(c, '1 ORBIT = 90 MIN', 960, 140, 56, 'anton', '#ffffff', clamp(st / 0.4))
        n = min(16, int(st / 0.26))
        for i in range(16):
            x = 960 - 7.5 * 70 + i * 70
            on = i < n
            c.drawCircle(x, 840, 22, P('#ffb02e' if on else '#ffffff', 1.0 if on else 0.15))
            if on:
                for k in range(8):
                    a = math.radians(k * 45)
                    c.drawLine(x + math.cos(a) * 28, 840 + math.sin(a) * 28, x + math.cos(a) * 36, 840 + math.sin(a) * 36, P('#ffb02e', stroke=4))
        text(c, '%d SUNRISES A DAY' % max(1, n), 960, 905, 38, 'black', YEL if n else '#ffffff')

    def Sleep(c, t, st):
        module_interior(c, t)
        bx, by = 1260, 300
        rrect(c, bx, by, bx + 190, by + 460, 70, P(shader=lin(bx, 0, bx + 190, 0, ['#3d78c2', '#244f87'])))
        for yy in (by + 120, by + 300):
            c.drawRect(skia.Rect(bx - 12, yy, bx + 202, yy + 18), P('#22293a'))
        c.drawCircle(bx + 95, by + 10 + 4 * math.sin(st * 1.2), 46, P(shader=rad(bx + 75, by - 10, 80, ['#d2d8e1', GRAY, GRAY_D])))
        for k in range(3):
            age = (st * 0.6 + k * 0.33) % 1.0
            text(c, 'Z', bx + 170 + age * 90, by - 30 - age * 140, 40 + k * 8, 'anton', '#2b3142', 1 - age)

    def Run(c, t, st):
        module_interior(c, t)
        rrect(c, 560, 860, 1160, 900, 10, P('#2b3142'))
        for k in range(12):
            x = 560 + ((k * 50 - st * 400) % 600)
            c.drawLine(x, 862, x, 898, P('#4a5163', stroke=4))
        person(c, 860, 862, 380, pose=pose_run(st, 1.6))
        c.drawLine(820, 700, 640, 862, P('#1f2533', stroke=5))
        c.drawLine(900, 700, 1080, 862, P('#1f2533', stroke=5))
        bx, by = 1500, 380
        c.save()
        c.translate(bx, by)
        c.rotate(-30)
        rrect(c, -120, -22, 120, 22, 20, P('#f4f1e6'))
        for sx in (-1, 1):
            c.drawCircle(sx * 120, -20, 30, P('#f4f1e6'))
            c.drawCircle(sx * 120, 20, 30, P('#f4f1e6'))
        c.restore()
        lvl = 1 - 0.015 * ss(C.L(3), C.E(3), t) * 6
        rrect(c, 1380, 560, 1620, 600, 18, P('#ffffff', 0.25))
        rrect(c, 1380, 560, 1380 + 240 * lvl, 600, 18, P('#ff6b5a'))
        text(c, '−1 TO 1.5% / MONTH', 1500, 660, 40, 'black', '#ffffff', clamp(st / 0.5))
        text(c, 'BONE DENSITY', 1500, 530, 32, 'black', '#ffffff', clamp(st / 0.5))

    def Water(c, t, st):
        module_interior(c, t, tone='#cdd6e0')
        fill(c, '#0b1430', 0.55)
        cx, cy = 960, 520
        dp = skia.Path()
        dp.moveTo(cx, cy - 210)
        dp.cubicTo(cx + 40, cy - 120, cx + 150, cy - 20, cx + 150, cy + 70)
        dp.cubicTo(cx + 150, cy + 170, cx + 70, cy + 230, cx, cy + 230)
        dp.cubicTo(cx - 70, cy + 230, cx - 150, cy + 170, cx - 150, cy + 70)
        dp.cubicTo(cx - 150, cy - 20, cx - 40, cy - 120, cx, cy - 210)
        c.drawPath(dp, P(shader=lin(cx - 150, cy - 210, cx + 150, cy + 230, ['#9fe0ff', '#2b8fd6'])))
        rot = st * 60
        for k in range(3):
            a0 = rot + k * 120
            c.drawArc(skia.Rect(cx - 330, cy - 310, cx + 330, cy + 350), a0, 80, False, P(YEL, stroke=16))
            a1 = math.radians(a0 + 80)
            ex, ey = cx + math.cos(a1) * 330, cy + 20 + math.sin(a1) * 330
            c.drawCircle(ex, ey, 16, P(YEL))
        if t < C.L(5):
            for i, lab in enumerate(('SWEAT', 'URINE')):
                u = clamp((st - 0.3 - i * 0.5) / 1.6)
                x = lerp(250 if i == 0 else 1670, cx, eio(u))
                pill(c, lab, x, 300 + i * 420, 38, a=1 - ss(0.85, 1.0, u), accent=YEL)
        else:
            n = int(98 * eout((t - C.L(5)) / 1.0))
            text(c, '%d%%' % n, cx, cy + 110, 200, 'anton', '#ffffff', 1, shadow=0.5)
            text(c, 'RECYCLED', cx, cy + 170, 40, 'black', YEL, 1)

    def Tall(c, t, st):
        module_interior(c, t)
        rx = 1160
        rrect(c, rx, 330, rx + 70, 900, 6, P('#f4f1e6'))
        for k in range(29):
            y = 900 - k * 20
            c.drawLine(rx, y, rx + (40 if k % 5 == 0 else 22), y, P('#2b3142', stroke=3))
        g = ss(C.L(7) + 1.0, C.L(7) + 3.0, t)
        h_ = lerp(500, 515, g)
        person(c, 980, 900, h_, pose=dict(larm=8, rarm=-6))
        top = 900 - h_ * 0.97
        c.drawLine(900, top, 1150, top, P(YEL, stroke=4))
        text(c, '+3%', 1260, top + 14, 70, 'anton', YEL, g)

    shots = [(0, A), (C.cut(1), B), (C.cut(2), Sleep), (C.cut(3), Run), (C.cut(4), Water), (C.cut(7), Tall)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= LEVEL 6: SPACEWALK =======================
def truss_bg(c, t, st):
    fill(c, '#02030a')
    draw_img(c, starfield(seed=121, n=300), 0, 0, alpha=0.8)
    draw_earth(c, 960, 2600, 2000, t=t, light=(0.5, -1.0), night=0.4)
    c.save()
    c.translate(960, 520)
    c.rotate(-18)
    c.drawRect(skia.Rect(-1400, -70, 1400, 70), P('#a1a9b6'))
    for k in range(-1400, 1400, 70):
        c.drawLine(k, -70, k + 70, 70, P('#6d7582', stroke=6))
        c.drawLine(k + 70, -70, k, 70, P('#6d7582', stroke=6))
    c.drawRect(skia.Rect(-1400, -70, 1400, 70), P('#6d7582', stroke=8))
    c.drawLine(-1400, -96, 1400, -96, P(YEL, stroke=10))
    c.restore()


def thermometer(c, x, y, frac, color, label):
    rrect(c, x - 34, y - 380, x + 34, y + 20, 34, P('#ffffff', 0.9))
    c.drawCircle(x, y + 40, 62, P('#ffffff', 0.9))
    c.drawCircle(x, y + 40, 48, P(color))
    rrect(c, x - 18, y - 360 + 360 * (1 - frac), x + 18, y + 30, 18, P(color))
    text(c, label, x, y + 170, 72, 'anton', '#ffffff', 1, shadow=0.6)


def scene_spacewalk(C):
    def A(c, t, st):
        vgrad(c, ['#3a404c', '#1f232c'])
        c.drawCircle(1500, 520, 300, P('#2a2f3a'))
        c.drawCircle(1500, 520, 300, P('#5b6372', stroke=26))
        c.drawCircle(1500, 520, 70, P('#5b6372', stroke=16))
        person(c, 760, 960, 520, suit=True, helmet=True, pose=dict(larm=12, rarm=-10))
        if t > C.L(1):
            u = clamp((t - C.L(1)) / C.ld[1])
            gx, gy = 1130, 300
            c.drawCircle(gx, gy, 120, P('#0d1018'))
            c.drawCircle(gx, gy, 120, P('#d5dbe4', stroke=10))
            a = math.radians(-220 + 260 * eout(u))
            c.drawLine(gx, gy, gx + math.cos(a) * 92, gy + math.sin(a) * 92, P('#ff6b5a', stroke=8))
            text(c, 'O₂ %d%%' % int(100 * eout(u)), gx, gy + 190, 50, 'anton', '#ffffff')
            for k in range(8):
                age = (st * 0.7 + k * 0.125) % 1.0
                x = 700 + k * 40 + 60 * math.sin(age * 6 + k)
                y = 500 - age * 420
                c.drawCircle(x, y, 26, P('#9fd4ff', 0.6 * (1 - age), stroke=3))
                text(c, 'N₂', x, y + 10, 26, 'black', '#9fd4ff', 0.8 * (1 - age))
        else:
            text(c, 'EVA DAY', 1500, 540, 110, 'anton', YEL, eout(st / 0.4), shadow=0.6)

    def B(c, t, st):
        fill(c, '#02030a')
        draw_img(c, starfield(seed=131, n=300), 0, 0)
        draw_earth(c, 960, 2250, 1600, t=t, light=(0.3, -1.0), night=0.3)
        u = st / max(0.5, C.ld[2])
        fy = lerp(1300, 520, eout(u / 0.7))
        person(c, 960, fy, 360, suit=True, helmet=True, back=True, pose=POSE_FLOAT, rot=-6)
        if u > 0.55:
            k = clamp((u - 0.55) / 0.2)
            dashed_line_y0, dashed_line_y1 = fy + 30, 650 + 0
            for yy in range(int(fy + 40), 900, 26):
                c.drawLine(1110, yy, 1110, yy + 12, P(YEL, k, stroke=4))
            text(c, '250 MI', 1150, 800, 70, 'anton', YEL, k, align='left', shadow=0.6)
        R = lerp(60, 1500, eout(u / 0.45))
        hole = skia.Path()
        hole.addRect(skia.Rect(0, 0, W, H))
        hole.addCircle(960, 540, R)
        hole.setFillType(skia.PathFillType.kEvenOdd)
        c.drawPath(hole, P('#22262f'))
        c.drawCircle(960, 540, R, P('#5b6372', stroke=30))

    def Temp(c, t, st):
        truss_bg(c, t, st)
        person(c, 1060, 560, 330, suit=True, helmet=True, pose=dict(rarm=150, rarm2=150, larm=120, larm2=120, lleg=-30, rleg=20), rot=-18)
        if t < C.L(4):
            hot = 1.0
        elif t < C.L(5):
            hot = 0.0
        else:
            hot = 1.0 if int((t - C.L(5)) / 0.45) % 2 == 0 else 0.0
        if hot:
            c.drawCircle(1850, 80, 520, P(shader=rad(1850, 80, 520, [('#fff3cf', 0.95), ('#ffd27a', 0.3), ('#ffd27a', 0)], [0, 0.25, 1])))
            fill(c, '#ff8a3d', 0.22)
            thermometer(c, 260, 520, 0.95, '#ff5a3d', '+250°F')
        else:
            fill(c, '#0a1a6b', 0.48)
            thermometer(c, 260, 520, 0.08, '#4fa8ff', '−250°F')
        if t >= C.L(5):
            pill(c, 'FLIPS EVERY 45 MIN', 1450, 860, 44, accent=YEL)

    def Glove(c, t, st):
        fill(c, '#02030a')
        draw_earth(c, 960, 2300, 1800, t=t, light=(0.3, -1.0), night=0.3)
        c.drawLine(0, 160, 820, 380, P('#9aa3b1', stroke=8))
        c.save()
        c.translate(860, 400)
        c.rotate(20)
        rrect(c, -60, -24, 60, 24, 24, P('#9aa3b1', stroke=14))
        c.restore()
        sq = 0.5 + 0.5 * math.sin(st * 3.2)
        bx, by = 1060, 650
        c.save()
        c.translate(bx, by)
        c.scale(1 + 0.08 * sq, 1 - 0.14 * sq)
        c.drawCircle(0, 0, 120, P(shader=rad(-40, -40, 180, ['#e9ff6b', '#b6d52c', '#86a11b'])))
        p = skia.Path()
        p.moveTo(-110, -40)
        p.cubicTo(-30, -10, 30, -10, 110, -40)
        c.drawPath(p, P('#ffffff', 0.9, stroke=8))
        c.restore()
        g = lerp(0, 40, sq)
        rrect(c, 700, 560, 980, 800, 110, P(shader=lin(700, 560, 980, 800, ['#ffffff', '#c6ccd6'])))
        for k in range(4):
            rrect(c, 900 + g * 0.5, 520 + k * 62, 1150 - g, 580 + k * 62, 30, P(shader=lin(900, 0, 1150, 0, ['#f4f6fa', '#c6ccd6'])))
        rrect(c, 520, 600, 720, 780, 30, P('#e3e7ee'))
        rrect(c, 520, 620, 560, 760, 6, P(YEL))
        text(c, 'FOR HOURS', 1500, 300, 100, 'anton', '#ffffff', eout(st / 0.4), shadow=0.6)

    def Pull(c, t, st):
        fill(c, '#02030a')
        draw_img(c, starfield(seed=141, n=420), 0, 0)
        u = clamp(st / max(1.0, C.dur - (C.L(7) - 0.12)))
        z = lerp(6.0, 0.7, eio(u))
        ez = z ** 0.12
        c.save()
        cam(c, 960, 540, ez)
        draw_earth(c, 960, 2500, 1950, t=t, light=(0.6, -0.9), night=0.35)
        if t > C.L(8):
            k = clamp((t - C.L(8)) / 1.5)
            c.drawCircle(1700, 560, 600, P(shader=rad(1700, 560, 600, [('#fff2c4', 0.7 * k), ('#fff2c4', 0)])))
        c.restore()
        fx, fy = 1180, 470
        c.save()
        cam(c, fx, fy, z)
        iss(c, 960, 500, 1.4, rot=-4)
        person(c, fx, fy, 36, suit=True, helmet=True, pose=POSE_FLOAT, rot=-20)
        c.restore()

    shots = [(0, A), (C.cut(2), B), (C.cut(3), Temp), (C.cut(6), Glove), (C.cut(7), Pull)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= LEVEL 7: YEAR =======================
def scene_year(C):
    def day_at(t):
        keys = [(0, 1), (C.E(0), 90), (C.L(1) + C.ld[1] * 0.45, 100), (C.E(1), 200), (C.E(2), 280),
                (C.L(3) + C.ld[3] * 0.45, 300), (C.E(3), 355), (C.E(4) - 0.3, 371)]
        for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
            if t < t1:
                return int(lerp(v0, v1, eio(clamp((t - t0) / max(0.01, t1 - t0)))))
        return 371

    def A(c, t, st):
        vgrad(c, ['#070b1b', '#111a3a'])
        c.drawCircle(420, 540, 300, P('#0d1018'))
        c.save()
        pth = skia.Path()
        pth.addCircle(420, 540, 280)
        c.clipPath(pth, doAntiAlias=True)
        fill(c, '#02030a')
        draw_earth(c, 420, 540 + 900, 860, t=t * 4)
        c.restore()
        c.drawCircle(420, 540, 300, P('#3a404e', stroke=26))
        d = day_at(t)
        text(c, 'DAY', 1260, 300, 70, 'black', '#9fb0d4')
        rec = d >= 371
        text(c, str(d), 1260, 640, 330, 'anton', YEL if rec else '#ffffff', 1, shadow=0.5)
        if t < C.L(1) + 0.3:
            ka = 1 - ss(C.L(1), C.L(1) + 0.3, t)
            c.saveLayerAlpha(None, int(255 * ka))
            stamp(c, 'EXTENDED', 1260, 790, t - C.L(0) - C.ld[0] * 0.2, size=90)
            stamp(c, 'AGAIN', 1560, 860, t - C.L(0) - C.ld[0] * 0.65, size=70, rot=6)
            c.restore()
        if C.L(2) - 0.1 < t < C.L(3):
            k = back((t - C.L(2) + 0.1) / 0.4)
            c.save()
            c.translate(560, 560)
            c.scale(k, k)
            rrect(c, -330, -220, 330, 200, 18, P('#0b0f1a'))
            rrect(c, -310, -200, 310, 180, 10, P('#24325c'))
            person(c, -120, 170, 260, pose=dict(rarm=150, rarm2=165))
            person(c, 130, 170, 230, body='#c98a5a', band=False, pose=dict(larm=-150, larm2=-165))
            rrect(c, -60, 90, 60, 150, 10, P('#f4f1e6'))
            for k2 in range(3):
                c.drawLine(-30 + k2 * 30, 90, -30 + k2 * 30, 60, P('#ff6b9a', stroke=6))
                draw_flame(c, -30 + k2 * 30, 56, 10, -20, st, seed=k2)
            rrect(c, -360, 200, 360, 226, 6, P('#3a404e'))
            c.restore()
        if t > C.L(4):
            k = clamp((t - C.L(4)) / 0.4)
            rrect(c, 900, 750, 1620, 784, 17, P('#ffffff', 0.2 * k))
            frac = clamp((d - 300) / 71.0)
            rrect(c, 900, 750, 900 + 720 * frac, 784, 17, P(YEL, k))
            text(c, 'US RECORD: 371', 1620, 840, 40, 'black', YEL, k, align='right')

    def Chute(c, t, st):
        vgrad(c, ['#3d6fa8', '#9cc3e6', '#d8e9f5'], [0, 0.6, 1])
        u = st / max(0.5, C.ld[5])
        land = 0.6
        cy = lerp(-200, 790, clamp(u / land))
        for k, dx in enumerate((-190, -65, 65, 190)):
            px, py = 960 + dx * 1.3, cy - 470 - abs(dx) * 0.3
            c.drawLine(960, cy - 40, px - 90, py + 40, P('#ffffff', 0.7, stroke=2))
            c.drawLine(960, cy - 40, px + 90, py + 40, P('#ffffff', 0.7, stroke=2))
            pth = skia.Path()
            pth.addArc(skia.Rect(px - 120, py - 90, px + 120, py + 90), 180, 180)
            pth.close()
            c.save()
            c.clipPath(pth, doAntiAlias=True)
            for s in range(6):
                c.drawRect(skia.Rect(px - 120 + s * 40, py - 100, px - 80 + s * 40, py + 50), P('#ff7a1a' if s % 2 == 0 else '#ffffff'))
            c.restore()
        c.drawRect(skia.Rect(0, 800, W, H), P(shader=lin(0, 800, 0, H, ['#1f5f9a', '#0a2d52'])))
        capsule(c, 960, cy, 1.4, heat=True)
        if u > land:
            k = (u - land) / (1 - land)
            for i in range(40):
                rnd = random.Random(i)
                vx, vy = rnd.uniform(-500, 500), rnd.uniform(-900, -400)
                tt = k * 1.4
                c.drawCircle(960 + vx * tt, 820 + vy * tt + 900 * tt * tt, rnd.uniform(5, 14), P('#e6f7ff', 0.9 * (1 - k)))
            for r_ in range(3):
                rr = (k * 600 + r_ * 160)
                c.drawOval(skia.Rect(960 - rr, 840 - rr * 0.12, 960 + rr, 840 + rr * 0.12), P('#e6f7ff', 0.6 * (1 - k), stroke=4))
            if k < 0.25:
                fill(c, '#ffffff', 0.6 * (1 - k / 0.25))

    def Wob(c, t, st):
        rot = 7 * math.sin(st * 2.2)
        c.save()
        c.translate(960, 540)
        c.rotate(rot)
        c.translate(-960, -540)
        vgrad(c, ['#8a93a2', '#596171'], x0=-300, x1=W + 300, y0=-300, y1=H + 300)
        c.drawRect(skia.Rect(-400, 860, W + 400, H + 400), P('#3d4452'))
        wob = 14 * math.sin(st * 5)
        person(c, 700, 880, 400, body='#4a5160', band=False, pose=dict(rarm=50, rarm2=70))
        person(c, 1220, 880, 400, body='#4a5160', band=False, flip=True, pose=dict(rarm=50, rarm2=70))
        pz = pose_walk(st, 0.7, 0.6) if t > C.L(7) else {}
        pz.update(dict(larm=-60, larm2=-70, rarm=60, rarm2=70))
        person(c, 960 + wob, 880, 420, pose=pz, rot=wob * 0.4)
        c.restore()
        for k in range(3):
            a = st * 300 + k * 120
            c.drawArc(skia.Rect(900, 240, 1020, 330), a, 200, False, P(YEL, 0.8, stroke=6))

    def Rec(c, t, st):
        vgrad(c, ['#070b1b', '#111a3a'])
        text(c, 'LONGEST SINGLE SPACEFLIGHT', 960, 220, 64, 'anton', '#ffffff', eout(st / 0.4))
        for i, (lab, who, v, colr) in enumerate((('US RECORD', 'Frank Rubio · 2023', 371, '#4fa8ff'), ('WORLD RECORD', 'Valeri Polyakov · 1995', 437, YEL))):
            y = 430 + i * 260
            u = eout((st - 0.3 - i * 0.5) / 1.2)
            w_ = 1200 * v / 437 * u
            text(c, lab, 260, y - 40, 40, 'black', colr, clamp(u * 3), align='left')
            text(c, who, 1660, y - 40, 34, 'bold', '#c9d3ea', clamp(u * 3), align='right')
            rrect(c, 260, y, 260 + w_, y + 90, 14, P(colr))
            text(c, '%d DAYS' % int(v * u), 260 + w_ + 20, y + 68, 56, 'anton', '#ffffff', clamp(u * 3), align='left')

    shots = [(0, A), (C.cut(5), Chute), (C.cut(6), Wob), (C.cut(8), Rec)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= LEVEL 8: MOONFARER =======================
def orion(c, x, y, s=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    for a in (45, 135, 225, 315):
        c.save()
        c.rotate(a)
        rrect(c, 40, -16, 240, 16, 3, P(shader=lin(40, 0, 240, 0, ['#2a3f8f', '#1a2766'])))
        c.restore()
    rrect(c, -60, -50, 60, 50, 8, P(shader=lin(-60, 0, 60, 0, ['#e8ebf0', '#9aa3b1'])))
    p = skia.Path()
    p.moveTo(60, -55)
    p.lineTo(140, -28)
    p.lineTo(140, 28)
    p.lineTo(60, 55)
    p.close()
    c.drawPath(p, P(shader=lin(60, 0, 140, 0, ['#ffffff', '#b9c0cc'])))
    c.restore()


def scene_moonfarer(C):
    def A(c, t, st):
        lift = t > C.L(1)
        lt = t - C.L(1)
        dx, dy = shake(st, 12) if lift else (0, 0)
        c.save()
        c.translate(dx, dy)
        vgrad(c, ['#02040c', '#0b1430', '#20305c'], [0, 0.65, 1])
        draw_img(c, starfield(seed=151, n=260), 0, 0, alpha=0.6)
        c.drawRect(skia.Rect(0, 920, W, H), P('#07090f'))
        tower(c, 1110, 120, 920, w=80)
        ry = -700 * ein(clamp(lt / 4.0)) ** 0.7 if lift else 0
        rocket_sls(c, 960, 920 + ry, 840, flame=(lerp(0.5, 1.0, clamp(lt * 2)) if lift else 0), t=st)
        if lift:
            smoke(c, 960, 920, t, C.L(1), n=70, spread=1.5, seed=9, scale=1.1, a=0.95)
            c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 920, 1200, [('#ffb34d', 0.4), ('#ffb34d', 0)])))
        c.restore()
        if not lift:
            pill(c, 'DEEP-SPACE CREW', 960, 160, 44, accent=YEL, a=clamp(st / 0.4))
        else:
            k = eout((lt - 0.4) / 0.4)
            text(c, '8.8 MILLION LBS', 960, 180, 120, 'anton', YEL, k, shadow=0.6)
            text(c, 'OF THRUST', 960, 250, 54, 'black', '#ffffff', k, shadow=0.6)

    def Dist(c, t, st):
        fill(c, '#02030a')
        draw_img(c, starfield(seed=161, n=300), 0, 0, alpha=0.7)
        if t < C.L(3):
            k = 0.5
        else:
            u = eio(clamp((t - C.L(3)) / (C.ld[3] + 0.6)))
            k = math.exp(lerp(math.log(0.5), math.log(1450 / 252000), u))
        edge = 330
        re = 3959 * k
        draw_earth(c, edge - re, 540, re, t=t, light=(0.4, -0.6), night=0.5, glow_a=0.6)
        ix = edge + 250 * k
        c.drawLine(edge, 540, ix, 540, P(YEL, stroke=5))
        glow_dot(c, ix, 540, 5, YEL, flare=False)
        a_iss = 1 - ss(0.0, 0.25, (k < 0.4) * 1.0)
        text(c, '250 MI', ix + 20, 520, 54, 'anton', YEL, clamp(1 - (0.5 - k) * 6), align='left')
        mx = edge + 252000 * k
        if mx < W + 200:
            draw_moon(c, mx, 540, max(40, 1079 * k), light=(-0.8, 0))
            for xx in range(int(edge + 30), int(mx - 50), 30):
                c.drawLine(xx, 540, xx + 14, 540, P('#ffffff', 0.5, stroke=3))
            if t > C.L(3) + 0.6:
                text(c, '×1,000 FARTHER', (edge + mx) / 2, 470, 80, 'anton', '#ffffff', clamp((t - C.L(3) - 0.6) / 0.4), shadow=0.5)

    def Thumb(c, t, st):
        fill(c, '#02030a')
        draw_img(c, starfield(seed=171, n=400), 0, 0)
        draw_earth(c, 1000, 430, 30, t=t)
        u = eio(clamp(st / 1.8))
        tx, ty = lerp(1650, 1000, u), lerp(1250, 430, u)
        c.save()
        c.translate(tx, ty)
        c.rotate(-24)
        sh = lin(-70, 0, 70, 0, ['#ffffff', '#d6dbe3', '#a9b1bd'], [0, 0.55, 1])
        rrect(c, 30, 220, 560, 760, 160, P(shader=lin(30, 0, 560, 0, ['#f4f6fa', '#b3bbc7'])))
        for k in range(4):
            rrect(c, 40, 300 + k * 92, 250, 384 + k * 92, 44, P(shader=lin(40, 0, 250, 0, ['#ffffff', '#c3cad5'])))
            rrect(c, 40, 300 + k * 92, 250, 384 + k * 92, 44, P('#8f97a5', stroke=4))
        rrect(c, -62, -40, 62, 420, 62, P(shader=sh))
        rrect(c, -62, -40, 62, 420, 62, P('#8f97a5', stroke=5))
        c.drawOval(skia.Rect(-38, -20, 38, 60), P('#e9edf3'))
        c.drawLine(-50, 170, 50, 175, P('#8f97a5', stroke=4))
        rrect(c, 80, 720, 540, 800, 20, P('#cfd5de'))
        rrect(c, 100, 735, 520, 765, 6, P(YEL))
        c.restore()

    def Far(c, t, st):
        fill(c, '#02030a')
        draw_img(c, starfield(seed=181, n=420), 0, 0)
        u = st / max(1.0, C.ld[5] + C.ld[6] + 0.6)
        ey = lerp(1300, 860, eout(clamp((u - 0.45) / 0.5)))
        draw_earth(c, 1450, ey, 110, t=t, light=(-0.8, -0.4))
        draw_moon(c, 960, 2050, 1500, light=(-0.6, -0.8), night=0.55)
        orion(c, lerp(300, 1550, eio(clamp(u))), 420 + 60 * math.sin(u * 3), 0.9, rot=8)
        blink = int(st * 2) % 2 == 0
        if t < C.L(6):
            ox = W - 530
            rrect(c, ox + 70, 70, ox + 470, 160, 14, P('#000000', 0.55))
            for k in range(4):
                c.drawRect(skia.Rect(ox + 100 + k * 24, 140 - k * 16, ox + 116 + k * 24, 140), P('#ffffff', 0.25))
            c.drawLine(ox + 96, 76, ox + 200, 150, P('#ff4d4d', stroke=6))
            text(c, 'SIGNAL LOST', ox + 220, 130, 40, 'black', '#ff4d4d', 1.0 if blink else 0.45, align='left')
        else:
            pill(c, 'NOT SCI-FI', 960, 200, 56, accent=YEL, a=clamp((t - C.L(6)) / 0.3))

    def Rec(c, t, st):
        fill(c, '#03050d')
        draw_img(c, starfield(seed=191, n=300), 0, 0, alpha=0.7)
        draw_earth(c, 260, 820, 90, t=t)
        draw_moon(c, 1680, 820, 60)
        pth = skia.Path()
        pth.moveTo(340, 800)
        pth.cubicTo(800, 520, 1500, 560, 1720, 720)
        pth.cubicTo(1800, 820, 1740, 900, 1660, 900)
        pth.cubicTo(1400, 880, 800, 1000, 340, 840)
        meas = skia.PathMeasure(pth, False)
        L_ = meas.getLength()
        u = clamp(st / 2.5)
        seg = skia.Path()
        meas.getSegment(0, L_ * u, seg, True)
        c.drawPath(seg, P(YEL, stroke=5))
        n = int(252756 * eout(st / 2.2))
        text(c, 'ARTEMIS II · APRIL 2026', 960, 230, 40, 'black', '#9fb0d4', clamp(st / 0.4))
        text(c, '{:,}'.format(n), 960, 470, 230, 'anton', '#ffffff', 1, shadow=0.5)
        text(c, 'MILES FROM EARTH', 960, 550, 54, 'black', YEL, clamp(st / 0.6))
        if t > C.L(8):
            k = back((t - C.L(8)) / 0.4)
            c.save()
            c.translate(960, 700)
            c.scale(k, k)
            rrect(c, -420, -60, 420, 40, 12, P(YEL))
            text(c, 'FARTHEST HUMANS HAVE EVER GONE', 0, 8, 44, 'black', '#14254f')
            c.restore()

    shots = [(0, A), (C.cut(2), Dist), (C.cut(4), Thumb), (C.cut(5), Far), (C.cut(7), Rec)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= LEVEL 9: MOONWALKER =======================
def lunar_ground(c, t, ox=0.0):
    fill(c, '#000000')
    draw_img(c, starfield(seed=201, n=120), 0, 0, alpha=0.5)
    draw_earth(c, 300 - ox * 0.1, 640, 46, t=t, light=(0.8, -0.2))
    p = skia.Path()
    p.moveTo(-200, H)
    for x in range(-200, W + 400, 40):
        p.lineTo(x, 650 + 18 * math.sin((x + ox) * 0.004) + 8 * math.sin((x + ox) * 0.013))
    p.lineTo(W + 400, H)
    p.close()
    c.drawPath(p, P(shader=lin(0, 640, 0, H, ['#a9a9a9', '#7d7d7d', '#4f4f4f'], [0, 0.4, 1])))
    rnd = random.Random(5)
    for _ in range(18):
        x = (rnd.uniform(-200, 3800) - ox) % 3800 - 400
        y = rnd.uniform(690, 1040)
        r = rnd.uniform(20, 90) * (y - 600) / 400
        c.drawOval(skia.Rect(x - r * 2.6, y - r * 0.4, x + r * 0.6, y + r * 0.3), P('#000000', 0.35))
        c.drawOval(skia.Rect(x - r, y - r * 0.3, x + r, y + r * 0.3), P('#5a5a5a'))
        c.drawOval(skia.Rect(x - r * 0.9, y - r * 0.26, x + r * 0.7, y + r * 0.2), P('#3c3c3c'))


def scene_moonwalker(C):
    def A(c, t, st):
        lunar_ground(c, t)
        rrect(c, 120, 80, 560, 880, 30, P(shader=lin(120, 0, 560, 0, ['#f4f6fa', '#aeb6c2'])))
        c.drawLine(300, 880, 160, 1000, P('#8a92a1', stroke=18))
        c.drawLine(420, 880, 560, 1000, P('#8a92a1', stroke=18))
        lx = 600
        c.drawLine(lx, 420, lx, 900, P('#8a92a1', stroke=8))
        c.drawLine(lx + 90, 420, lx + 90, 900, P('#8a92a1', stroke=8))
        for k in range(10):
            c.drawLine(lx, 440 + k * 48, lx + 90, 440 + k * 48, P('#8a92a1', stroke=6))
        u = clamp(st / max(0.5, C.ld[0]))
        py = lerp(620, 905, eio(u))
        px = lerp(650, 760, ss(0.75, 1.0, u))
        person(c, px, py, 300, suit=True, helmet=True, pose=dict(rarm=170, rarm2=175, larm=-150, larm2=-160) if u < 0.75 else dict(larm=-20, rarm=30))
        if u > 0.95:
            for i in range(14):
                rnd = random.Random(i)
                k = (st - C.ld[0] * 0.95)
                vx, vy = rnd.uniform(-160, 160), rnd.uniform(-260, -90)
                c.drawCircle(px + vx * k, py + vy * k + 162 * k * k, 3, P('#cfcfcf', clamp(1 - k / 1.6)))

    def Crater(c, t, st):
        c.save()
        cam(c, 960, 700, 1.0 + 0.03 * st)
        lunar_ground(c, t, ox=600)
        cx, cy = 980, 820
        c.drawOval(skia.Rect(cx - 520, cy - 150, cx + 520, cy + 150), P('#9a9a9a'))
        c.drawOval(skia.Rect(cx - 470, cy - 125, cx + 470, cy + 135), P('#050505'))
        rnd = random.Random(9)
        for i in range(30):
            x, y = cx + rnd.uniform(-380, 380), cy + rnd.uniform(-60, 90)
            b = 0.5 + 0.5 * math.sin(st * rnd.uniform(2, 5) + i)
            glow_dot(c, x, y, 2.2, '#8fe9ff', a=b, flare=b > 0.8)
        c.restore()
        dashed_circle(c, cx, cy - 40, 260, YEL, a=clamp(st / 0.4), width=4, rot=st * 20)
        pill(c, 'WATER ICE?', cx, 520, 46, accent=YEL, a=clamp(st / 0.4))

    def Dust(c, t, st):
        lunar_ground(c, t, ox=st * 120)
        if t < C.L(3):
            u = st
            person(c, 900, 905, 330, suit=True, helmet=True, pose=pose_walk(st, 0.6, 0.8), shadow=True)
            for i in range(60):
                rnd = random.Random(i)
                ph = (u * 0.9 + rnd.random()) % 1.6
                vx, vy = rnd.uniform(-60, 320), rnd.uniform(-420, -160)
                c.drawCircle(930 + vx * ph, 905 + vy * ph + 162 * 1.2 * ph * ph, rnd.uniform(2, 4), P('#d6d6d6', clamp(1 - ph / 1.6)))
            pill(c, 'SHARP AS GLASS', 1420, 380, 40, accent=YEL, a=clamp(st / 0.4))
        else:
            lt = t - C.L(3)
            hop = (lt * 0.75) % 1.0
            x = lerp(260, 1660, clamp(lt / max(1.0, C.ld[3] + 0.4)))
            y = 905 - 300 * 4 * hop * (1 - hop)
            c.drawOval(skia.Rect(x - 60, 905, x + 60, 920), P('#000000', 0.35 * (1 - (905 - y) / 400)))
            person(c, x, y, 330, suit=True, helmet=True, pose=dict(lleg=-25, rleg=30, rleg2=-10, larm=-40, rarm=50))
            text(c, '1/6 GRAVITY', 960, 220, 110, 'anton', YEL, clamp(lt / 0.3), shadow=0.6)

    def Dates(c, t, st):
        fill(c, '#02030a')
        draw_img(c, starfield(seed=211, n=300), 0, 0, alpha=0.7)
        draw_moon(c, 960, 1700, 1050, light=(-0.4, -1.0), night=0.4)
        if t < C.L(5):
            text(c, 'LAST MOONWALK', 960, 330, 50, 'black', '#9fb0d4', clamp(st / 0.4))
            text(c, 'DEC 1972', 960, 600, 260, 'anton', '#ffffff', 1, shadow=0.5)
        else:
            k = eout((t - C.L(5)) / 0.5)
            text(c, 'DEC 1972', 960, 600 - 400 * k, 260, 'anton', '#ffffff', 1 - k, shadow=0.5)
            text(c, 'NEXT LANDING TARGET', 960, 330 + 300 * (1 - k), 50, 'black', YEL, k)
            text(c, '2028', 960, 600 + 400 * (1 - k), 300, 'anton', YEL, k, shadow=0.5)

    def Lock(c, t, st):
        fill(c, '#03050d')
        draw_img(c, starfield(seed=221, n=360), 0, 0)
        op = ss(C.L(7) + 0.2, C.L(7) + 0.8, t)
        if op > 0:
            for k in range(16):
                a = math.radians(k * 22.5 + st * 8)
                p = skia.Path()
                p.moveTo(960, 560)
                p.lineTo(960 + math.cos(a - 0.05) * 1400, 560 + math.sin(a - 0.05) * 1400)
                p.lineTo(960 + math.cos(a + 0.05) * 1400, 560 + math.sin(a + 0.05) * 1400)
                p.close()
                c.drawPath(p, P(YEL, 0.12 * op))
        sh_y = -lerp(0, 120, eout(op))
        c.save()
        c.translate(960, 500)
        c.drawArc(skia.Rect(-130, -330 + sh_y, 130, -70 + sh_y), 180, 180, False, P('#c9ced8', stroke=46, cap='butt'))
        c.drawLine(-130, -200 + sh_y, -130, -60 + sh_y, P('#c9ced8', stroke=46, cap='butt'))
        c.drawLine(130, -200 + sh_y * (0 if op > 0 else 1), 130, -60, P('#c9ced8', stroke=46, cap='butt'))
        rrect(c, -230, -90, 230, 260, 40, P(shader=lin(0, -90, 0, 260, ['#ffe066', '#e6a800'])))
        c.drawCircle(0, 60, 36, P('#3a2a00'))
        c.drawRect(skia.Rect(-12, 60, 12, 150), P('#3a2a00'))
        c.restore()
        lab = 'LEVEL 9: UNLOCKED?' if op > 0.5 else 'LEVEL 9: LOCKED'
        text(c, lab, 960, 860, 80, 'anton', '#ffffff', 1, shadow=0.5)

    shots = [(0, A), (C.cut(1), Crater), (C.cut(2), Dust), (C.cut(4), Dates), (C.cut(6), Lock)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= LEVEL 10: MARS =======================
def ship(c, x, y, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for k in range(4):
        rrect(c, -300 + k * 150, -40, -170 + k * 150, 40, 18, P(shader=lin(0, -40, 0, 40, ['#ffffff', '#aeb6c2'])))
    c.drawRect(skia.Rect(-320, -10, 320, 10), P('#8a92a1'))
    for sx in (-1, 1):
        rrect(c, -60, sx * 60, 120, sx * 240, 4, P(shader=lin(0, 0, 0, sx * 240, ['#2a3f8f', '#1a2766'])))
    c.drawCircle(320, 0, 50, P('#d5dbe4'))
    draw_flame(c, -330, 0, 26, -0.01, 0) if False else None
    c.restore()


def scene_mars(C):
    def A(c, t, st):
        fill(c, '#02030a')
        draw_img(c, starfield(seed=231, n=420), -((st * 30) % W), 0)
        draw_img(c, starfield(seed=231, n=420), W - ((st * 30) % W), 0)
        u = clamp(t / max(1, C.E(1) + 0.4))
        r = lerp(50, 260, eio(u))
        draw_moon(c, 1600, 380, r, tex=mars_tex(), light=(-0.7, -0.2), night=0.7)
        ship(c, lerp(500, 820, u), 620 + 20 * math.sin(st * 0.5), 1.1)
        m = min(7, 1 + int(u * 7))
        if t > C.L(1):
            text(c, 'MONTH %d' % m, 360, 860, 110, 'anton', '#ffffff', clamp((t - C.L(1)) / 0.3), align='left', shadow=0.5)
            text(c, 'OF 7', 360 + tw('MONTH %d' % m, 110, 'anton') + 24, 860, 54, 'black', YEL, clamp((t - C.L(1)) / 0.3), align='left')

    def Msg(c, t, st):
        vgrad(c, ['#0a0f20', '#141c38'])
        draw_earth(c, 300, 560, 120, t=t)
        draw_moon(c, 1620, 560, 90, tex=mars_tex(), light=(-0.7, -0.2), night=0.6)
        for xx in range(470, 1500, 34):
            c.drawLine(xx, 560, xx + 16, 560, P('#ffffff', 0.35, stroke=3))
        u = (st / 2.6) % 1.0
        glow_dot(c, lerp(1500, 470, u), 560, 6, YEL, flare=False)
        k = back(st / 0.4)
        c.save()
        c.translate(1250, 300)
        c.scale(k, k)
        rrect(c, -300, -90, 300, 70, 40, P('#2b6fd6'))
        text(c, 'Hi Mom. Still alive. Miss you.', 0, 4, 36, 'bold', '#ffffff')
        c.restore()
        left = max(0, 1200 - int(st * 400))
        text(c, 'DELIVERING…  %02d:%02d' % (left // 60, left % 60), 1250, 430, 40, 'black', '#9fb0d4')
        text(c, 'UP TO 20 MIN ONE WAY', 960, 900, 90, 'anton', YEL, clamp(st / 0.5), shadow=0.5)

    def Surf(c, t, st):
        vgrad(c, ['#c98b57', '#e0b183', '#d39a6a'], [0, 0.6, 1])
        c.drawCircle(1500, 200, 60, P('#fff3e0', 0.9))
        p = skia.Path()
        p.moveTo(-100, H)
        for x in range(-100, W + 200, 40):
            p.lineTo(x, 700 + 25 * math.sin(x * 0.003 + 1) + 10 * math.sin(x * 0.011))
        p.lineTo(W + 200, H)
        p.close()
        c.drawPath(p, P(shader=lin(0, 680, 0, H, ['#b65d36', '#8a3f22', '#5e2814'], [0, 0.5, 1])))
        rnd = random.Random(3)
        for _ in range(20):
            x, y, r = rnd.uniform(0, W), rnd.uniform(760, 1060), rnd.uniform(8, 34)
            c.drawOval(skia.Rect(x - r, y - r * 0.6, x + r, y + r * 0.4), P('#5e2814'))
        c.drawArc(skia.Rect(1050, 520, 1550, 900), 180, 180, True, P(shader=lin(1050, 0, 1550, 0, ['#ffffff', '#b9c0cc'])))
        for k in range(1, 5):
            c.drawArc(skia.Rect(1050 + k * 50, 520 + k * 20, 1550 - k * 50, 900 - k * 20), 180, 180, False, P('#9aa3b1', 0.6, stroke=3))
        for k in range(4):
            x0 = 300 + k * 140
            c.save()
            c.translate(x0, 740)
            c.skew(-0.3, 0)
            c.drawRect(skia.Rect(0, 0, 120, 60), P('#1a2766'))
            c.restore()
            c.drawLine(x0 + 50, 800, x0 + 50, 830, P('#555555', stroke=6))
        person(c, lerp(760, 980, clamp(st / 4)), 900, 300, suit=True, helmet=True, pose=pose_walk(st, 0.9, 0.7), shadow=True)
        particles(c, t, 50, 8, (0, 0, W, H), '#e7b28a', a=0.25, rmin=1, rmax=3, vx=40, vy=4)
        pill(c, 'AIR: MOSTLY CO₂', 960, 200, 46, accent=YEL, a=clamp(st / 0.4))

    def Grow(c, t, st):
        vgrad(c, ['#3a1440', '#1d0a22'])
        c.drawRect(skia.Rect(0, 0, W, 260), P(shader=lin(0, 0, 0, 260, [('#ff5fd2', 0.45), ('#ff5fd2', 0)])))
        for k in range(6):
            rrect(c, 120 + k * 300, 40, 300 + k * 300, 70, 10, P('#ffb3ef'))
        rrect(c, 80, 820, 1840, 880, 10, P('#4a2a1a'))
        for i in range(14):
            x = 160 + i * 125
            g = clamp((st - 0.2 - i * 0.05) / 1.6)
            hgt = 260 * eout(g)
            c.drawLine(x, 820, x, 820 - hgt, P('#4fbf5a', stroke=8))
            for k in range(3):
                ly = 820 - hgt * (0.35 + k * 0.25)
                if hgt > 40:
                    c.drawOval(skia.Rect(x, ly - 14, x + 60 * g, ly + 8), P('#6bd96f'))
                    c.drawOval(skia.Rect(x - 60 * g, ly - 4, x, ly + 18), P('#58c75d'))
        d = C.ld[4]
        for i, lab in enumerate(('BUILD', 'GROW', 'FIX ×2')):
            k = pop(t - C.L(4), d * i / 3.0)
            if k > 0:
                c.save()
                c.translate(420 + i * 540, 470)
                c.rotate([-5, 3, -2][i])
                c.scale(k, k)
                rrect(c, -220, -90, 220, 70, 20, P(YEL))
                text(c, lab, 0, 22, 100, 'anton', '#1a0a20')
                c.restore()

    def Dusk(c, t, st):
        lt = t - C.L(5)
        ring = (t - C.L(6)) if t >= C.L(6) else -1
        z = lerp(1.0, 1.25, eio(clamp(lt / 6)))
        c.save()
        cam(c, EARTH_STAR[0] + 200, EARTH_STAR[1] + 250, z)
        mars_dusk(c, t, sun_y=lerp(820, 900, clamp(lt / 3)), star_a=lerp(0.4, 1.0, clamp(lt / 2)), earth_ring=ring)
        c.restore()
        vignette(c, 0.5)

    def Kid(c, t, st):
        c.save()
        cam(c, 1000, 600, 1.0 + 0.03 * st)
        rooftop(c, t, dot=(1310, 260), dot_col='#ff7a5a')
        c.restore()
        vignette(c, 0.6)
        fade = ss(C.dur - 1.2, C.dur - 0.1, t)
        fill(c, '#000000', fade)

    shots = [(0, A), (C.cut(2), Msg), (C.cut(3), Surf), (C.cut(4), Grow), (C.cut(5), Dusk), (C.cut(7), Kid)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= CLOSE =======================
NAMES = ['The Dreamer', 'The Applicant', 'The Candidate', 'Launch Day', 'Station Resident', 'Spacewalker',
         'A Year in Space', 'Moonfarer', 'Moonwalker', 'First on Mars']


def scene_close(C):
    def A(c, t, st):
        vgrad(c, ['#060a18', '#111a3a'])
        draw_img(c, starfield(seed=241, n=300), 0, 0, alpha=0.6)
        text(c, 'WHICH LEVEL WOULD YOU STOP AT?', 960, 170, 84, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        hi = int(st * 3) % 10
        for i, nm in enumerate(NAMES):
            r_, c_ = divmod(i, 5)
            x, y = 240 + c_ * 360, 290 + r_ * 250
            k = pop(st, 0.2 + i * 0.07, 0.35)
            if k <= 0:
                continue
            c.save()
            c.translate(x, y + 100)
            c.scale(k, k)
            on = i == hi
            rrect(c, -160, -110, 160, 110, 20, P(YEL if on else '#16213f'))
            text(c, str(i + 1), 0, 10, 110, 'anton', '#14254f' if on else YEL)
            text(c, nm.upper(), 0, 80, 26, 'black', '#14254f' if on else '#ffffff')
            c.restore()
        if t > C.L(1):
            k = back((t - C.L(1)) / 0.35)
            c.save()
            c.translate(960, 860)
            c.scale(k, k)
            rrect(c, -330, -60, 330, 50, 30, P('#ffffff'))
            p = skia.Path()
            p.moveTo(-200, 40)
            p.lineTo(-240, 90)
            p.lineTo(-150, 45)
            c.drawPath(p, P('#ffffff'))
            text(c, 'COMMENT YOUR LEVEL', 0, 14, 48, 'black', '#14254f')
            c.restore()

    def B(c, t, st):
        vgrad(c, ['#0a5f96', '#053a66', '#021a33'], [0, 0.5, 1])
        for i in range(7):
            sway = 60 * math.sin(st * 0.5 + i)
            x = 150 + i * 280
            p = skia.Path()
            p.moveTo(x + sway, -10)
            p.lineTo(x + sway + 120, -10)
            p.lineTo(x + sway * 2 + 300, H)
            p.lineTo(x + sway * 2 - 100, H)
            p.close()
            c.drawPath(p, P('#bfe9ff', 0.07))
        person(c, 1400, 760 + 15 * math.sin(st), 300, suit=True, helmet=True, body='#e0a43a', pose=POSE_FLOAT, rot=60)
        particles(c, t, 70, 41, (0, 0, W, H), '#e6f7ff', a=0.5, rmin=2, rmax=7, vx=0, vy=-80)
        text(c, 'NEXT TIME', 640, 400, 60, 'black', YEL, eout(st / 0.4))
        text(c, 'EVERY LEVEL OF A', 640, 500, 80, 'anton', '#ffffff', eout(st / 0.5), shadow=0.5)
        text(c, 'DEEP-SEA DIVER', 640, 650, 170, 'anton', '#ffffff', eout((st - 0.15) / 0.5), shadow=0.5)
        k = back((st - 0.8) / 0.4)
        if k > 0:
            c.save()
            c.translate(640, 820)
            c.scale(k, k)
            rrect(c, -190, -50, 190, 50, 14, P('#e0463d'))
            text(c, 'SUBSCRIBE', 0, 18, 52, 'black', '#ffffff')
            c.restore()
        fade = ss(C.dur - 0.9, C.dur, t)
        fill(c, '#000000', fade)

    shots = [(0, A), (C.cut(2), B)]
    return lambda c, t: run_shots(c, t, shots)


BUILDERS = dict(open=scene_open, dreamer=scene_dreamer, applicant=scene_applicant, candidate=scene_candidate,
                launch=scene_launch, station=scene_station, spacewalk=scene_spacewalk, year=scene_year,
                moonfarer=scene_moonfarer, moonwalker=scene_moonwalker, mars=scene_mars, close=scene_close)

# line index at which the fact card appears (None = shot already shows the number)
FACT_AT = dict(dreamer=6, applicant=None, candidate=4, launch=6, station=1, spacewalk=None, year=None,
               moonfarer=None, moonwalker=None, mars=None)
