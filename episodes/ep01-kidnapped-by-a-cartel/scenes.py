"""Video 1 - What If You Were Kidnapped by a Cartel?

Documentary tone: no weapons, no violence on screen, faceless silhouettes, facts as numbers.
"""
from engine import *
from scenekit import *

RED = '#E0332F'      # channel accent (engine.YEL is swapped to this at render time, the local YEL is not)
SIL = '#0b0c10'      # silhouettes
WARM = '#ffcf8a'
DIM = '#8d93a0'
_bg = {}


def cached(key, fn, w=W, h=H):
    if key not in _bg:
        _bg[key] = layer(w, h, fn)
    return _bg[key]


def tint_begin(c, color, a=1.0):
    p = skia.Paint()
    p.setColorFilter(skia.ColorFilters.Blend(col(color, a), skia.BlendMode.kSrcIn))
    c.saveLayer(None, p)


def shadow_man(c, x, y, h=300, pose=None, color=SIL, a=1.0, flip=False, rot=0.0, rim='#3a3f4c'):
    """faceless dark figure (guards, kidnappers): never armed, never detailed."""
    if rim:
        tint_begin(c, rim, a)
        person(c, x + 3, y - 2, h, pose=pose, band=False, flip=flip, rot=rot)
        c.restore()
    tint_begin(c, color, a)
    person(c, x, y, h, pose=pose, band=False, flip=flip, rot=rot)
    c.restore()


def hood(c, x, y, h=300, rot=0.0, flip=False, a=1.0):
    """cloth hood over the character's head, same transform as person()."""
    c.save()
    c.translate(x, y)
    if rot:
        c.rotate(rot)
    if flip:
        c.scale(-1, 1)
    c.scale(h / 300.0, h / 300.0)
    hy = -254
    c.drawOval(skia.Rect(-43, hy - 46, 43, hy + 40), P('#2b2722', a))
    c.drawOval(skia.Rect(-30, hy - 40, 10, hy + 6), P('#3a352e', a * 0.7))
    c.drawLine(-20, hy - 30, -8, hy + 30, P('#191612', a, stroke=4))
    c.drawLine(18, hy - 36, 10, hy + 28, P('#191612', a, stroke=4))
    rrect(c, -27, hy + 28, 27, hy + 44, 6, P('#191612', a))
    c.restore()


def person_icon(c, x, y, s, color, a=1.0):
    c.drawCircle(x, y - 13 * s, 6 * s, P(color, a))
    rrect(c, x - 8 * s, y - 5 * s, x + 8 * s, y + 13 * s, 6 * s, P(color, a))


def grain(c, t, a=0.05):
    particles(c, t * 3, 70, int(t * 12) % 7, (0, 0, W, H), '#ffffff', a=a, rmin=0.8, rmax=1.6, vx=0, vy=0)


def label_src(c, s, y=868, a=1.0, x=960, align='center'):
    text(c, s, x, y, 24, 'bold', '#7d8494', a, align=align)


def big_count(v, u):
    return int(v * eout(u))


# ---------- landscape ----------
def ridge_y(x, seed, base, amp):
    return base - amp * (0.55 * math.sin(x * 0.0021 + seed) + 0.3 * math.sin(x * 0.0057 + seed * 2.1) + 0.15 * math.sin(x * 0.013 + seed * 3.3))


def ridge_path(seed, base, amp, x0=-600, x1=7000):
    p = skia.Path()
    p.moveTo(x0, 2000)
    x = x0
    while x <= x1:
        p.lineTo(x, ridge_y(x, seed, base, amp))
        x += 24
    p.lineTo(x1, 2000)
    p.close()
    return p


RIDGE_FAR = ridge_path(1.3, 640, 90)
RIDGE_NEAR = ridge_path(4.1, 730, 60)


def dusk_sky(c, k=0.0):
    """k: 0 = dusk with a dim orange horizon, 1 = night."""
    top = mix('#0d121c', '#05070c', k)
    mid = mix('#262833', '#0b0d14', k)
    hor = mix('#6b4a39', '#16151a', k)
    vgrad(c, [top, mid, hor], [0, 0.5, 0.78], y1=820)


def dawn_sky(c, k=0.0):
    """k: 0 = blue predawn, 1 = gray dawn with a weak orange line."""
    top = mix('#080b16', '#3a4150', k)
    mid = mix('#141a2b', '#5b6170', k)
    hor = mix('#232838', '#9a8270', k)
    vgrad(c, [top, mid, hor], [0, 0.55, 0.8], y1=820)


def desert(c, t, scroll=0.0, k=0.0, road=True, dawn=False):
    if dawn:
        dawn_sky(c, k)
    else:
        dusk_sky(c, k)
    c.save()
    c.translate(-scroll * 0.06, 0)
    c.drawPath(RIDGE_FAR, P(mix('#1d1e24', '#0a0b0e', k) if not dawn else mix('#141823', '#3b3f49', k)))
    c.restore()
    c.save()
    c.translate(-scroll * 0.18, 0)
    c.drawPath(RIDGE_NEAR, P(mix('#141418', '#07080a', k) if not dawn else mix('#0e1119', '#2a2d35', k)))
    c.restore()
    c.drawRect(skia.Rect(0, 770, W, H), P(shader=lin(0, 770, 0, H, [mix('#1b1914', '#0a0a09', k) if not dawn else mix('#121418', '#2b2b2a', k), '#060606'])))
    # scrub
    rnd = random.Random(5)
    for i in range(26):
        x = (rnd.uniform(0, 2400) - scroll * 0.55) % 2400 - 240
        y = rnd.uniform(782, 812)
        r = rnd.uniform(8, 22)
        c.drawCircle(x, y, r, P('#0b0b0a', 0.9))
        c.drawCircle(x + r * 0.8, y + 3, r * 0.7, P('#0b0b0a', 0.9))
    if road:
        c.drawRect(skia.Rect(0, 812, W, 900), P('#1c1d21' if not dawn else mix('#1a1c21', '#34363b', k)))
        c.drawLine(0, 814, W, 814, P('#3a3b40', stroke=3))
        c.drawLine(0, 898, W, 898, P('#3a3b40', stroke=3))
        off = scroll % 160
        for i in range(-1, 14):
            x0 = i * 160 - off
            c.drawRect(skia.Rect(x0, 853, x0 + 80, 859), P('#8f8a7d', 0.8))
        # telephone poles
        off2 = (scroll * 1.0) % 900
        for i in range(-1, 4):
            px = i * 900 - off2 + 300
            c.drawRect(skia.Rect(px - 6, 560, px + 6, 812), P('#0c0c0d'))
            c.drawRect(skia.Rect(px - 50, 580, px + 50, 588), P('#0c0c0d'))


# ---------- vehicles (side view, facing right; wheel_rot grows when moving right) ----------
def _wheel(c, x, y, r, rot):
    c.drawCircle(x, y, r, P('#0c0c0e'))
    c.drawCircle(x, y, r * 0.58, P('#5c6170'))
    c.drawCircle(x, y, r * 0.2, P('#23252b'))
    for k in range(5):
        a = rot + k * 2 * math.pi / 5
        c.drawLine(x + math.cos(a) * r * 0.2, y + math.sin(a) * r * 0.2, x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55,
                   P('#2a2d35', stroke=r * 0.12))


def headbeam(c, x, y, length=700, a=1.0, dirn=1):
    p = skia.Path()
    p.moveTo(x, y - 8)
    p.lineTo(x + dirn * length, y - 70)
    p.lineTo(x + dirn * length, y + 60)
    p.lineTo(x, y + 8)
    p.close()
    c.drawPath(p, P(shader=lin(x, y, x + dirn * length, y, [('#fff3d0', 0.32 * a), ('#fff3d0', 0.0)])))
    c.drawCircle(x, y, 14, P('#fff6dc', 0.9 * a))
    c.drawCircle(x, y, 40, P('#fff1c8', 0.35 * a, blur=16))


def sedan(c, x, y, s=1.0, wheel_rot=0.0, color='#596070', lights=1.0, brake=0.0, door=0.0, dome=0.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if lights > 0:
        headbeam(c, 236, -88, 760, lights)
    body = skia.Path()
    body.moveTo(-232, -44)
    body.lineTo(-236, -98)
    body.quadTo(-230, -114, -200, -116)
    body.lineTo(-122, -118)
    body.lineTo(-72, -170)
    body.quadTo(-62, -180, -42, -180)
    body.lineTo(48, -180)
    body.quadTo(70, -180, 84, -170)
    body.lineTo(142, -120)
    body.lineTo(212, -112)
    body.quadTo(238, -106, 240, -84)
    body.lineTo(240, -44)
    body.close()
    c.drawPath(body, P(shader=lin(0, -180, 0, -40, [mix(color, '#ffffff', 0.18), color, mix(color, '#000000', 0.45)], [0, 0.45, 1])))
    win1 = skia.Path()
    win1.addPoly([(-108, -122), (-64, -166), (-14, -166), (-14, -122)], True)
    win2 = skia.Path()
    win2.addPoly([(-2, -122), (-2, -166), (44, -166), (120, -122)], True)
    glass = mix('#1a2230', WARM, 0.55 * dome)
    c.drawPath(win1, P(glass))
    c.drawPath(win2, P(glass))
    c.drawLine(-10, -120, -10, -48, P('#000000', 0.35, stroke=3))
    c.drawLine(120, -120, 120, -52, P('#000000', 0.3, stroke=3))
    for wx in (-140, 142):
        c.drawCircle(wx, -44, 50, P('#08090b'))
    _wheel(c, -140, -44, 42, wheel_rot)
    _wheel(c, 142, -44, 42, wheel_rot)
    rrect(c, -238, -104, -222, -84, 4, P('#ff3b30', 0.55 + 0.45 * brake))
    if brake > 0:
        c.drawCircle(-236, -94, 46, P('#ff3b30', 0.45 * brake, blur=20))
    if door > 0:
        gap = skia.Path()
        gap.addPoly([(-4, -122), (118, -122), (118, -52), (-4, -52)], True)
        c.drawPath(gap, P('#050506'))
        if dome > 0:
            c.drawPath(gap, P(WARM, 0.35 * dome))
        dp = skia.Path()
        dx = 70 * door
        dp.addPoly([(118, -170 + 10), (118 + dx, -150), (118 + dx, -40), (118, -52)], True)
        c.drawPath(dp, P(mix(color, '#000000', 0.2)))
    c.restore()


def pickup(c, x, y, s=1.0, wheel_rot=0.0, color='#24272d', lights=1.0, brake=0.0, facing=1):
    c.save()
    c.translate(x, y)
    c.scale(s * facing, s)
    if lights > 0:
        headbeam(c, 268, -112, 820, lights)
    body = skia.Path()
    body.moveTo(-280, -50)
    body.lineTo(-282, -150)
    body.lineTo(-40, -150)
    body.lineTo(-30, -222)
    body.quadTo(-26, -232, -12, -232)
    body.lineTo(92, -232)
    body.quadTo(108, -232, 116, -222)
    body.lineTo(160, -150)
    body.lineTo(250, -142)
    body.quadTo(272, -138, 274, -112)
    body.lineTo(274, -50)
    body.close()
    c.drawPath(body, P(shader=lin(0, -232, 0, -50, [mix(color, '#ffffff', 0.12), color, mix(color, '#000000', 0.5)], [0, 0.4, 1])))
    win = skia.Path()
    win.addPoly([(-16, -156), (-10, -216), (90, -216), (138, -156)], True)
    c.drawPath(win, P('#0d1118'))
    c.drawLine(-282, -150, -40, -150, P('#000000', 0.5, stroke=4))
    for wx in (-170, 160):
        c.drawCircle(wx, -50, 56, P('#08090b'))
    _wheel(c, -170, -50, 48, wheel_rot)
    _wheel(c, 160, -50, 48, wheel_rot)
    rrect(c, -286, -140, -272, -112, 4, P('#ff3b30', 0.5 + 0.5 * brake))
    if brake > 0:
        c.drawCircle(-284, -126, 54, P('#ff3b30', 0.5 * brake, blur=22))
    c.restore()


def van(c, x, y, s=1.0, wheel_rot=0.0, color='#2b2e35', lights=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    if lights > 0:
        headbeam(c, 262, -96, 700, lights)
    body = skia.Path()
    body.moveTo(-270, -46)
    body.lineTo(-272, -250)
    body.quadTo(-270, -262, -250, -262)
    body.lineTo(130, -262)
    body.quadTo(170, -262, 200, -200)
    body.lineTo(250, -140)
    body.quadTo(266, -124, 266, -100)
    body.lineTo(266, -46)
    body.close()
    c.drawPath(body, P(shader=lin(0, -262, 0, -46, [mix(color, '#ffffff', 0.1), color, mix(color, '#000000', 0.5)], [0, 0.4, 1])))
    win = skia.Path()
    win.addPoly([(120, -246), (168, -246), (226, -150), (120, -150)], True)
    c.drawPath(win, P('#0d1118'))
    for wx in (-170, 160):
        c.drawCircle(wx, -46, 52, P('#08090b'))
    _wheel(c, -170, -46, 44, wheel_rot)
    _wheel(c, 160, -46, 44, wheel_rot)
    rrect(c, -276, -150, -262, -118, 4, P('#ff3b30', 0.6))
    c.restore()


# ---------- interiors ----------
def concrete_tex(seed=3):
    def f(cc):
        rnd = random.Random(seed)
        for _ in range(240):
            x, y, r = rnd.random() * W, rnd.random() * H, rnd.uniform(20, 150)
            cc.drawCircle(x, y, r, P(rnd.choice(['#000000', '#ffffff']), rnd.uniform(0.015, 0.05), blur=r * 0.6))
        for _ in range(22):
            x, y = rnd.random() * W, rnd.random() * 700
            p = skia.Path()
            p.moveTo(x, y)
            for k in range(6):
                x += rnd.uniform(-30, 30)
                y += rnd.uniform(10, 40)
                p.lineTo(x, y)
            cc.drawPath(p, P('#000000', 0.18, stroke=1.4))
    return cached(('conc', seed), f)


def room_base(wall='#25272d', seed=3, window=True, mattress=True):
    def f(c):
        vgrad(c, [mix(wall, '#000000', 0.25), wall, mix(wall, '#000000', 0.45)], [0, 0.55, 1], y1=760)
        draw_img(c, concrete_tex(seed), 0, 0)
        c.drawRect(skia.Rect(0, 760, W, H), P(shader=lin(0, 760, 0, H, ['#16171b', '#08090b'])))
        c.drawLine(0, 760, W, 760, P('#2f3138', stroke=3))
        if window:
            covered_window(c)
        if mattress:
            rrect(c, 380, 700, 980, 790, 18, P('#4a4a46'))
            rrect(c, 380, 700, 980, 726, 14, P('#5c5b55'))
            for x in range(430, 960, 90):
                c.drawCircle(x, 742, 4, P('#3a3a36'))
    return cached(('room', wall, seed, window, mattress), f)


def covered_window(c):
    if True:
        # covered window: blanket taped over it, light leaking at the edges
        rrect(c, 1270, 250, 1590, 520, 4, P('#1a1612'))
        rrect(c, 1284, 262, 1576, 508, 2, P('#3d3128'))
        for k in range(6):
            x = 1300 + k * 48
            c.drawLine(x, 266, x + 8, 504, P('#2b221b', stroke=7))
        for (x0, y0, x1, y1) in ((1270, 250, 1590, 250), (1590, 250, 1590, 520), (1270, 520, 1590, 520)):
            c.drawLine(x0, y0, x1, y1, P('#e8d3a8', 0.5, stroke=3))
            c.drawLine(x0, y0, x1, y1, P('#e8d3a8', 0.25, stroke=14, blur=8))
        for (tx, ty) in ((1278, 258), (1582, 258), (1278, 512), (1582, 512)):
            c.drawRect(skia.Rect(tx - 16, ty - 8, tx + 16, ty + 8), P('#8c8676', 0.85))


def bulb(c, x, y, t=0.0, swing=0.0, a=1.0):
    ang = swing * math.sin(t * 1.3)
    bx = x + math.sin(ang) * (y - 0)
    c.drawLine(x, 0, bx, y - 24, P('#111111', stroke=3))
    rrect(c, bx - 10, y - 32, bx + 10, y - 16, 3, P('#2a2a2a'))
    c.drawCircle(bx, y, 18, P('#fff1c6', a))
    c.drawCircle(bx, y, 60, P('#ffd98a', 0.35 * a, blur=26))
    return bx


def room_light(c, bx, by, a=0.78, r=1150):
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(bx, by + 260, r, [('#000000', 0), ('#000000', 0.18), ('#000000', a)], [0, 0.35, 1])))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(bx, by + 120, 700, [('#ffcf7a', 0.10), ('#ffcf7a', 0)])))


def room(c, t, wall='#25272d', seed=3, sit=True, swing=0.05, bulb_x=760, hooded=False, figure_x=600, lit=1.0):
    draw_img(c, room_base(wall, seed), 0, 0)
    if sit:
        person(c, figure_x, 826, 300, pose=dict(POSE_SIT, larm=40, larm2=88, rarm=46, rarm2=92), shadow=False)
        if hooded:
            hood(c, figure_x, 826, 300)
    bx = bulb(c, bulb_x, 190, t, swing, lit)
    room_light(c, bx, 190, a=lerp(0.92, 0.78, lit))
    return bx


def radio(c, x, y, s=1.0, t=0.0, on=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawLine(40, -60, 90, -150, P('#3a3d44', stroke=4))
    rrect(c, -110, -70, 110, 60, 14, P('#3b3f47'))
    rrect(c, -96, -56, 10, 46, 8, P('#22252b'))
    for yy in range(-46, 40, 12):
        c.drawLine(-90, yy, 4, yy, P('#15171b', stroke=4))
    c.drawCircle(60, -20, 18, P('#22252b'))
    c.drawCircle(60, 26, 10, P('#22252b'))
    c.drawCircle(84, -50, 5, P(RED, 0.4 + 0.6 * on))
    c.restore()
    if on > 0:
        for k in range(3):
            rr = 60 + ((t * 70 + k * 40) % 120)
            c.drawArc(skia.Rect(x - rr, y - rr, x + rr, y + rr), -60, 120, False, P('#ffffff', on * 0.4 * (1 - (rr - 60) / 120), stroke=4))


def door(c, x0, y0, x1, y1, open_=0.0, light=1.0, feet=None):
    """door in a dark wall: light leaks underneath; open_ swings it inward."""
    rrect(c, x0 - 16, y0 - 16, x1 + 16, y1, 4, P('#121317'))
    if open_ > 0:
        c.drawRect(skia.Rect(x0, y0, x1, y1), P('#ffe2a8', 0.85 * light))
        c.drawRect(skia.Rect(x0, y0, x1, y1), P('#ffe2a8', 0.25 * light, blur=30))
        w = (x1 - x0) * (1 - open_ * 0.85)
        c.drawRect(skia.Rect(x0, y0, x0 + w, y1), P('#2b2a29'))
    else:
        c.drawRect(skia.Rect(x0, y0, x1, y1), P('#2b2a29'))
        c.drawCircle(x1 - 30, (y0 + y1) / 2, 7, P('#5a5650'))
        c.drawRect(skia.Rect(x0, y1 - 8, x1, y1), P('#ffe2a8', 0.8 * light))
        c.drawRect(skia.Rect(x0 - 40, y1 - 4, x1 + 40, y1 + 40), P('#ffe2a8', 0.18 * light, blur=18))
        if feet:
            for fx in feet:
                if x0 < fx < x1:
                    c.drawRect(skia.Rect(fx - 26, y1 - 8, fx + 26, y1), P('#000000', 0.9))


def chair(c, x, seat_y, s=1.0, flip=False, color='#2f2a24'):
    """side-view chair; the seat top is at seat_y, the back is behind a figure facing right (left if flip)."""
    c.save()
    c.translate(x, seat_y)
    c.scale(-s if flip else s, s)
    rrect(c, -46, 0, 62, 14, 4, P(color))
    c.drawRect(skia.Rect(-46, -130, -34, 120), P(color))
    c.drawRect(skia.Rect(50, 14, 62, 120), P(color))
    c.drawRect(skia.Rect(-46, -130, -20, -112), P(mix(color, '#ffffff', 0.08)))
    c.restore()


def tally(c, x, y, n, size=60, color='#d9d4c4', a=1.0):
    for i in range(n):
        g, k = divmod(i, 5)
        gx = x + g * size * 1.6
        if k < 4:
            c.drawLine(gx + k * size * 0.28, y, gx + k * size * 0.28 + 4, y + size, P(color, a, stroke=5))
        else:
            c.drawLine(gx - 10, y + size * 0.75, gx + size * 0.28 * 3 + 12, y + size * 0.2, P(color, a, stroke=5))


# ---------- props / icons ----------
def phone_big(c, x, y, s=1.0, rot=0.0, glow=1.0):
    """returns nothing; draws an empty phone, caller draws the screen inside (local coords -135..135, -280..280)."""
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    if glow > 0:
        c.drawRect(skia.Rect(-420, -520, 420, 520), P(shader=rad(0, 0, 520, [('#9fc4ff', 0.18 * glow), ('#9fc4ff', 0)])))
    rrect(c, -150, -300, 150, 300, 36, P('#0b0c10'))
    rrect(c, -138, -288, 138, 288, 28, P('#111520'))


def house_icon(c, x, y, s, color, a=1.0):
    p = skia.Path()
    p.addPoly([(x - 60 * s, y - 20 * s), (x, y - 70 * s), (x + 60 * s, y - 20 * s)], True)
    c.drawPath(p, P(color, a))
    c.drawRect(skia.Rect(x - 45 * s, y - 22 * s, x + 45 * s, y + 40 * s), P(color, a))
    c.drawRect(skia.Rect(x - 12 * s, y + 8 * s, x + 12 * s, y + 40 * s), P('#0b0d12', a))


def heart_icon(c, x, y, s, color, a=1.0):
    p = skia.Path()
    p.moveTo(x, y + 40 * s)
    p.cubicTo(x - 70 * s, y - 10 * s, x - 40 * s, y - 60 * s, x, y - 25 * s)
    p.cubicTo(x + 40 * s, y - 60 * s, x + 70 * s, y - 10 * s, x, y + 40 * s)
    c.drawPath(p, P(color, a))


def wallet_icon(c, x, y, s, color, a=1.0):
    rrect(c, x - 60 * s, y - 40 * s, x + 60 * s, y + 40 * s, 12 * s, P(color, a))
    rrect(c, x + 20 * s, y - 14 * s, x + 64 * s, y + 14 * s, 8 * s, P('#0b0d12', a))
    c.drawCircle(x + 38 * s, y, 5 * s, P(color, a))


def money_stack(c, x, y, n, w=150, a=1.0, h=10):
    for i in range(n):
        yy = y - i * h
        rrect(c, x - w / 2, yy - h + 1, x + w / 2, yy, 2, P('#5f6b55' if i % 2 else '#4e5946', a))
        c.drawLine(x - w / 2 + 12, yy - h / 2, x + w / 2 - 12, yy - h / 2, P('#2f3629', a * 0.6, stroke=1.5))


def dog(c, x, y, s, t, color='#c9a272'):
    wag = math.sin(t * 9) * 18
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    c.drawLine(-70, -70, -110, -110 + wag * 0.3, P(color, stroke=12))
    for lx in (-50, -25, 35, 60):
        c.drawLine(lx, -40, lx + 2, 0, P(mix(color, '#000000', 0.2), stroke=14))
    c.drawOval(skia.Rect(-80, -100, 80, -30), P(color))
    c.drawCircle(80, -105, 38, P(color))
    c.drawOval(skia.Rect(100, -110, 140, -82), P(color))
    c.drawOval(skia.Rect(52, -150, 78, -100), P(mix(color, '#000000', 0.3)))
    c.drawCircle(92, -112, 5, P('#1a1410'))
    c.drawCircle(138, -98, 6, P('#1a1410'))
    c.restore()


def title_tiles(c, t, st, labels, y=360, active=-1, a=1.0):
    n = len(labels)
    sp = 210
    x0 = 960 - (n - 1) * sp / 2
    for i, lab in enumerate(labels):
        k = pop(st, 0.15 + i * 0.07, 0.3)
        if k <= 0:
            continue
        x = x0 + i * sp
        c.save()
        c.translate(x, y)
        c.scale(k, k)
        on = i == active
        rrect(c, -95, -60, 95, 60, 14, P(RED if on else '#15171d', a))
        rrect(c, -95, -60, 95, 60, 14, P('#3a3e48', a, stroke=2))
        text(c, str(i + 1), 0, -8, 44, 'anton', '#ffffff' if on else RED, a)
        size = 26
        while tw(lab, size, 'black') > 176:
            size -= 1
        text(c, lab, 0, 38, size, 'black', '#ffffff', a)
        c.restore()


TAGS = ['MINUTE 1', 'HOUR 1', 'HOUR 8', 'DAY 2', 'DAY 5', 'DAY 12', 'DAY 14', 'YEAR 1']


# ======================= OPEN =======================
def scene_open(C):
    def A(c, t, st):
        c.save()
        cam(c, 700, 560, 1.0 + 0.035 * st)
        bx = room(c, t, sit=True, swing=0.04)
        if t > C.L(1):
            radio_a = ss(C.L(1), C.L(1) + 0.5, t)
            # the radio plays in the next room: sound rings through the wall on the left
            for k in range(3):
                rr = 40 + ((t * 80 + k * 50) % 150)
                c.drawArc(skia.Rect(120 - rr, 380 - rr, 120 + rr, 380 + rr), -70, 140, False,
                          P('#ffe2a8', radio_a * 0.35 * (1 - (rr - 40) / 150), stroke=5))
        if t > C.L(2):
            n = min(4, int((t - C.L(2)) / (C.ld[2] / 4.5)) + 1)
            tally(c, 1060, 330, n, size=90, a=0.85)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def B(c, t, st):
        fill(c, '#040506')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 800, [('#1b2333', 0.9), ('#040506', 0)])))
        ring = st % 1.2 < 0.7
        jit = math.sin(st * 60) * 4 if ring else 0
        c.save()
        c.translate(jit, 0)
        c.save()
        phone_big(c, 960, 500, 1.05, rot=-6)
        a = clamp(st / 0.3)
        text(c, 'CALLING...', 0, -190, 30, 'bold', '#9fb3d1', a)
        c.drawCircle(0, -70, 70, P('#2b3242', a))
        person(c, 0, 20, 120, band=True, alpha=a)
        text(c, 'SISTER', 0, 70, 54, 'black', '#ffffff', a)
        c.drawCircle(0, 200, 44, P(RED, a))
        c.drawLine(-18, 200, 18, 200, P('#ffffff', a, stroke=8))
        c.restore()
        # a gloved hand holds it: dark silhouette at the bottom edge
        p = skia.Path()
        p.moveTo(780, 1080)
        p.cubicTo(800, 860, 860, 760, 960, 740)
        p.cubicTo(1060, 740, 1120, 820, 1150, 1080)
        p.close()
        c.drawPath(p, P(SIL))
        c.restore()
        for k in range(3):
            rr = 330 + ((st * 140 + k * 70) % 210)
            c.drawCircle(960, 500, rr, P('#9fb3d1', 0.18 * (1 - (rr - 330) / 210) * (1 if ring else 0.3), stroke=3))
        vignette(c, 0.7)

    rnd = random.Random(4)

    def Num(c, t, st):
        fill(c, '#050506')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 480, 900, [('#2a1414', 0.7), ('#050506', 0)])))
        you = t >= C.L(5) - 0.05
        u = clamp((t - C.L(5)) / 0.5) if you else 0
        digits = '$' + ''.join(str((int(st * 23) * (i + 3) + i * 7) % 10) for i in range(7))
        s = '%s,%s,%s' % (digits[:2], digits[2:5], digits[5:8])
        a1 = 1 - u
        if a1 > 0:
            text(c, s, 960 + math.sin(st * 40) * 3 * a1, 560, 230, 'anton', '#f2efe8', a1, shadow=0.5)
            text(c, 'THE PRICE', 960, 300, 48, 'black', DIM, a1)
        if you:
            k = back(u / 0.6)
            c.save()
            c.translate(960, 500)
            c.scale(k, k)
            text(c, '= YOU', 0, 90, 260, 'anton', RED, clamp(u * 2), shadow=0.5)
            c.restore()
            person(c, 960, 860, 240, alpha=clamp(u * 2) * 0.0)
        vignette(c, 0.6)

    def Ttl(c, t, st):
        fill(c, '#050507')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 560, 1000, [('#26131a', 0.6), ('#050507', 0)])))
        c.save()
        cam(c, 960, 540, 1.0 + 0.02 * st)
        desert(c, t, scroll=st * 30, k=0.6)
        c.restore()
        fill(c, '#050507', 0.72)
        a1 = eout(st / 0.5)
        text(c, 'WHAT IF YOU WERE', 960, 360 + (1 - a1) * 30, 72, 'black', '#ffffff', a1, shadow=0.4)
        sc = lerp(1.25, 1.0, eout((st - 0.25) / 0.45))
        a2 = clamp((st - 0.25) / 0.25)
        c.save()
        c.translate(960, 540)
        c.scale(sc, sc)
        text(c, 'KIDNAPPED BY A CARTEL?', 0, 0, 150, 'anton', RED, a2, shadow=0.6)
        c.restore()
        for i in range(8):
            on = st > 0.9 + i * 0.16
            x0 = 960 - 4 * 92 + i * 92
            rrect(c, x0, 620, x0 + 76, 640, 4, P(RED if on else '#ffffff', 1.0 if on else 0.2))
        text(c, 'MINUTE 1', 960 - 4 * 92, 690, 28, 'bold', '#9aa1b0', clamp(st - 0.8), align='left')
        text(c, 'YEAR 1', 960 + 4 * 92 - 16, 690, 28, 'bold', '#9aa1b0', clamp(st - 0.8), align='right')

    shots = [(0, A), (C.cut(3), B), (C.cut(4), Num), (C.cut(6), Ttl)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C1: MINUTE 1 - TAKEN =======================
def scene_c1(C):
    V = 520.0  # px per second, apparent road speed

    def A(c, t, st):
        dark = clamp(t / 30.0) * 0.4
        c.save()
        cam(c, 900, 700, 1.0 + 0.01 * st)
        desert(c, t, scroll=t * V, k=dark)
        bob = math.sin(t * 9) * 1.5
        sedan(c, 860, 856 + bob, 1.1, wheel_rot=t * V / 46, lights=0.8)
        c.restore()
        vignette(c, 0.55)
        grain(c, t, 0.04)

    def Pov(c, t, st):
        t2, t3, t4 = C.L(2), C.L(3), C.L(4)
        stop = ss(t3, t3 + 1.6, t)
        spd = lerp(1.0, 0.0, stop)
        dist = st * 1.2 * (1 - 0.5 * stop)
        # sky + horizon
        vgrad(c, ['#0c1018', '#25262e', '#5a4033'], [0, 0.55, 1], y1=430)
        c.drawRect(skia.Rect(0, 430, W, H), P('#0d0d0c'))
        hz = 430
        road = skia.Path()
        road.addPoly([(930, hz), (990, hz), (1960, 1080), (-40, 1080)], True)
        c.drawPath(road, P('#1a1b1f'))
        z0 = (t * 9 * spd + (st if stop >= 1 else 0) * 0) % 1.0
        for k in range(10):
            z = (k + z0) / 10.0
            y = hz + (1080 - hz) * z ** 2.2
            y2 = hz + (1080 - hz) * min(1, (z + 0.04)) ** 2.2
            w1 = 4 + 30 * z ** 2.2
            c.drawRect(skia.Rect(960 - w1 / 2, y, 960 + w1 / 2, y2), P('#8f8a7d', 0.8))
        # pickup ahead (rear view): grows as it slows
        g = lerp(0.35, 1.0, ss(t2, t3 + 1.4, t))
        cx, base = 960, lerp(560, 720, ss(t2, t3 + 1.4, t))
        w_ = 420 * g
        h_ = 300 * g
        rrect(c, cx - w_ / 2, base - h_, cx + w_ / 2, base, 18 * g, P('#1d2025'))
        rrect(c, cx - w_ * 0.36, base - h_ * 1.3, cx + w_ * 0.36, base - h_ * 0.86, 20 * g, P('#22252b'))
        rrect(c, cx - w_ * 0.3, base - h_ * 1.24, cx + w_ * 0.3, base - h_ * 0.94, 10 * g, P('#0c0f15'))
        c.drawRect(skia.Rect(cx - w_ / 2, base - h_ * 0.55, cx + w_ / 2, base - h_ * 0.5), P('#000000', 0.5))
        brk = ss(t2, t2 + 0.4, t)
        for sx in (-1, 1):
            lx = cx + sx * w_ * 0.42
            rrect(c, lx - 18 * g, base - h_ * 0.86, lx + 18 * g, base - h_ * 0.58, 6, P('#ff3b30', 0.5 + 0.5 * brk))
            c.drawCircle(lx, base - h_ * 0.72, 90 * g, P('#ff3b30', 0.35 * brk, blur=40 * g))
        c.drawRect(skia.Rect(cx - w_ * 0.48, base - 6, cx + w_ * 0.48, base + 34 * g), P('#000000', 0.6))
        # our headlights on the road
        c.drawRect(skia.Rect(0, 600, W, H), P(shader=rad(960, 980, 700, [('#fff1c8', 0.16), ('#fff1c8', 0)])))
        # dashboard + wheel
        c.drawRect(skia.Rect(0, 820, W, H), P('#08090b'))
        c.drawRect(skia.Rect(0, 812, W, 826), P('#15171c'))
        grip = ss(t4, t4 + 0.5, t)
        sh = math.sin(t * 40) * 3 * grip
        c.drawArc(skia.Rect(560 + sh, 760, 1360 + sh, 1500), 200, 140, False, P('#111216', stroke=46))
        for sx in (-1, 1):
            hx = 960 + sx * lerp(330, 300, grip) + sh
            c.drawCircle(hx, 838 - 20 * grip, 34, P(GRAY))
            c.drawCircle(hx - sx * 8, 828 - 20 * grip, 26, P('#d2d8e1', 0.35))
        # rear-view mirror with headlights behind us
        mg = ss(t2 + 0.5, t3 + 1.0, t)
        rrect(c, 760, 70, 1160, 180, 26, P('#050608'))
        rrect(c, 772, 82, 1148, 168, 20, P('#0d1016'))
        c.save()
        mp = skia.Path()
        mp.addRRect(skia.RRect.MakeRectXY(skia.Rect(772, 82, 1148, 168), 20, 20))
        c.clipPath(mp, doAntiAlias=True)
        for sx in (-1, 1):
            hx = 960 + sx * lerp(40, 110, mg)
            c.drawCircle(hx, 125, lerp(6, 20, mg), P('#fff6dc', 0.95))
            c.drawCircle(hx, 125, lerp(30, 90, mg), P('#fff1c8', 0.4, blur=24))
        c.restore()
        c.drawLine(960, 0, 960, 70, P('#050608', stroke=12))
        if t > t4:
            fill(c, '#000000', 0.12 * grip)
        vignette(c, 0.6)

    def Stop(c, t, st):
        fill(c, '#000000')
        c.save()
        cam(c, 960, 700, 1.0 + 0.03 * st)
        desert(c, t, scroll=3000, k=0.55)
        pickup(c, 300, 870, 0.95, wheel_rot=0, lights=0.9, brake=0)
        sedan(c, 860, 866, 1.0, wheel_rot=0, lights=0.7, brake=1.0)
        pickup(c, 1560, 870, 0.95, wheel_rot=0, lights=0.0, brake=1.0)
        # three figures walk slowly from the front truck toward the car
        for i, (x0, d) in enumerate(((1330, 0.0), (1420, 0.25), (1260, 0.5))):
            x = x0 - 46 * max(0, st - d)
            shadow_man(c, x, 878 - i * 4, 225, pose=pose_walk(st + i * 0.3, 0.7, 0.7), flip=True, rim='#5a4a3a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(300, 760, 1000, [('#fff1c8', 0.10), ('#fff1c8', 0)])))
        c.restore()
        fade = ss(C.E(5) - 0.8, C.E(5), t)
        vignette(c, 0.65)
        fill(c, '#000000', 0.6 * fade)

    def Empty(c, t, st):
        c.save()
        cam(c, 860, 760, 1.04 + 0.05 * st)
        desert(c, t, scroll=3000, k=0.85)
        go = ss(0.3, 4.0, st)
        px = 1560 + 1600 * go ** 1.6
        pickup(c, px, 870, 0.95, wheel_rot=px / 48, lights=0.0, brake=0.4)
        pickup(c, px + 640, 870, 0.95, wheel_rot=px / 48, lights=0.0, brake=0.4)
        sedan(c, 760, 866, 1.0, lights=0.6, door=1.0, dome=0.8)
        for i in range(10):
            age = (st * 0.7 + i * 0.1) % 1.0
            c.drawCircle(500 - age * 160, 830 - age * 60, 10 + age * 40, P('#9a9a98', 0.22 * (1 - age)))
        c.restore()
        vignette(c, 0.7)
        grain(c, t)

    def Count(c, t, st):
        fill(c, '#07080b')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(800, 520, 900, [('#1d1012', 0.8), ('#07080b', 0)])))
        u = clamp(st / 3.0)
        n = big_count(94679, u)
        text(c, '{:,}'.format(n), 700, 300, 180, 'anton', '#f2efe8', 1, shadow=0.5)
        text(c, 'ESTIMATED KIDNAPPINGS IN MEXICO IN 2024', 700, 370, 36, 'black', RED, clamp(st / 0.5))
        dots = int(947 * eout(u))
        cols, sp = 48, 26
        x0 = 700 - (cols - 1) * sp / 2
        pth = skia.Path()
        for k in range(dots):
            r_, c_ = divmod(k, cols)
            pth.addCircle(x0 + c_ * sp, 436 + r_ * 18, 6.0)
        c.drawPath(pth, P(RED, 0.85))
        text(c, 'EACH DOT = 100 KIDNAPPINGS', 700, 875 - 20, 28, 'bold', DIM, clamp(st - 0.5))
        label_src(c, 'SOURCE: INEGI, ENVIPE 2025 NATIONAL VICTIMIZATION SURVEY', y=880, x=700)

    cols, rows = 60, 15
    pick = (29, 7)

    def Field(c, t, st):
        fill(c, '#07080b')
        z_on = t > C.L(10)
        e = eio(clamp((t - C.L(10)) / 1.8)) if z_on else 0
        sp = 26
        x0 = 960 - (cols - 1) * sp / 2
        y0 = 330
        tx = x0 + pick[0] * sp
        ty = y0 + pick[1] * sp
        c.save()
        cam(c, tx, ty, lerp(1.0, 3.2, e), lerp(0, 960 - tx, e), lerp(0, 500 - ty, e))
        pth = skia.Path()
        reveal = clamp(st / 1.4)
        for r_ in range(rows):
            for c_ in range(cols):
                if (r_ * cols + c_) / (rows * cols) > reveal:
                    continue
                if (c_, r_) == pick:
                    continue
                x, y = x0 + c_ * sp, y0 + r_ * sp
                pth.addCircle(x, y - 7, 4.0)
                pth.addRRect(skia.RRect.MakeRectXY(skia.Rect(x - 5, y - 1, x + 5, y + 9), 4, 4))
        c.drawPath(pth, P('#8a92a3', lerp(0.6, 0.18, e)))
        hl = clamp((t - C.L(10)) / 0.4) if z_on else 0
        if reveal > (pick[1] * cols + pick[0]) / (rows * cols):
            c.drawCircle(tx, ty - 7, 4.0, P(mix('#8a92a3', RED, hl), lerp(0.6, 1.0, hl)))
            rrect(c, tx - 5, ty - 1, tx + 5, ty + 9, 4, P(mix('#8a92a3', RED, hl), lerp(0.6, 1.0, hl)))
        if hl > 0:
            c.drawCircle(tx, ty, 16, P(RED, 0.3 * hl, blur=6))
        c.restore()
        fade = 1 - clamp(e * 4)
        a1 = clamp(st / 0.5) * fade
        text(c, '126,000,000+ PEOPLE', 960, 190, 76, 'anton', '#ffffff', a1)
        if t > C.L(8) + 2.6:
            text(c, '45,000,000 FOREIGN TOURISTS IN 2024', 960, 262, 40, 'black', DIM, clamp((t - C.L(8) - 2.6) / 0.4) * fade)
        if t > C.L(9):
            text(c, 'FOR ALMOST ALL OF THEM, THIS NEVER HAPPENS', 960, 800, 40, 'black', '#cfd4de', clamp((t - C.L(9)) / 0.4) * fade)
        label_src(c, 'SOURCES: INEGI 2020 CENSUS; INEGI INTERNATIONAL TOURISM 2024', y=860, a=a1)
        if hl > 0:
            text(c, 'YOU', 960, 400, 70, 'anton', RED, hl, shadow=0.5)

    shots = [(0, A), (C.cut(2), Pov), (C.cut(5), Stop), (C.cut(6), Empty), (C.cut(7), Count), (C.cut(8), Field)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C2: HOUR 1 - THE PHONE =======================
def scene_c2(C):
    def A(c, t, st):
        fill(c, '#050608')
        c.save()
        sx, sy = shake(t, 3, 2)
        cam(c, 960, 600, 1.06, sx, sy)
        # car interior cutaway: seat backs, floor, door
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=lin(0, 0, 0, H, ['#0b0d11', '#08090b'])))
        rrect(c, 160, 180, 1760, 560, 40, P('#15171c'))   # rear seat
        rrect(c, 180, 200, 1740, 300, 30, P('#1b1e24'))
        c.drawRect(skia.Rect(100, 760, 1820, 900), P('#101114'))  # floor
        rrect(c, 1660, 420, 1820, 900, 20, P('#13151a'))   # front seat back
        rrect(c, 100, 420, 260, 900, 20, P('#13151a'))
        person(c, 420, 800, 300, pose=dict(larm=70, larm2=130, rarm=60, rarm2=120, lleg=70, lleg2=-15, rleg=58, rleg2=-30),
               rot=90, band=True)
        hood(c, 420, 800, 300, rot=90)
        # streetlights passing: bands of light sweep right-to-left
        for k in range(3):
            x = W + 400 - ((t * 700 + k * 900) % (W + 1200))
            p = skia.Path()
            p.addPoly([(x, 0), (x + 220, 0), (x + 60, H), (x - 160, H)], True)
            c.drawPath(p, P('#ffcf7a', 0.10))
        c.restore()
        vignette(c, 0.7)
        grain(c, t)

    def Map(c, t, st):
        fill(c, '#07090d')
        for x in range(0, W, 80):
            c.drawLine(x, 0, x, H, P('#10141c', stroke=1.5))
        for y in range(0, H, 80):
            c.drawLine(0, y, W, y, P('#10141c', stroke=1.5))
        def blocks(cc):
            rnd = random.Random(21)
            for bx in range(120, W - 100, 160):
                for by in range(120, 860, 160):
                    rrect(cc, bx + 14, by + 14, bx + 146, by + 146, 8, P('#0e1219', 0.9))
                    for _ in range(3):
                        x = bx + 24 + rnd.random() * 90
                        y = by + 24 + rnd.random() * 90
                        cc.drawRect(skia.Rect(x, y, x + 18, y + 18), P('#141a24'))
        draw_img(c, cached('mapblocks', blocks), 0, 0)
        pts = [(360, 760), (360, 520), (680, 520), (680, 280), (1000, 280), (1000, 600), (1320, 600), (1320, 440), (1640, 440)]
        u = clamp(st / (C.ld[1] * 0.95)) * (len(pts) - 1)
        p = skia.Path()
        p.moveTo(*pts[0])
        for i in range(1, len(pts)):
            if i <= u:
                p.lineTo(*pts[i])
            else:
                f = u - (i - 1)
                if f > 0:
                    p.lineTo(lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f))
                break
        lost = clamp((u - 3.4) / 1.5)
        c.drawPath(p, P(RED, 0.25 * (1 - lost * 0.6), stroke=22, blur=6))
        c.drawPath(p, P(RED, 1 - lost * 0.7, stroke=8))
        i0 = min(len(pts) - 2, int(u))
        f = u - i0
        hx, hy = lerp(pts[i0][0], pts[i0 + 1][0], f), lerp(pts[i0][1], pts[i0 + 1][1], f)
        glow_dot(c, hx, hy, 7, RED, a=1 - lost * 0.5, flare=False)
        for i, lab in ((1, 'LEFT'), (2, 'LEFT'), (3, 'RIGHT')):
            if u > i - 0.2:
                a = clamp((u - i + 0.2) / 0.3) * (1 - lost)
                pill(c, lab, pts[i][0], pts[i][1] - 30, 30, accent=RED, a=a)
        if lost > 0:
            fogp = P(shader=rad(1250, 480, 700, [('#07090d', 0.0), ('#07090d', 0.92 * lost)], [0, 0.6]))
            c.drawRect(skia.Rect(0, 0, W, H), fogp)
            text(c, '?', 1300, 560, 260, 'anton', '#ffffff', lost * 0.85)
        label_src(c, 'COUNTING TURNS UNDER THE HOOD', y=860, a=clamp(st / 0.6))

    def Ph(c, t, st):
        fill(c, '#040506')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 800, [('#1b2333', 0.9), ('#040506', 0)])))
        c.save()
        phone_big(c, 960, 470, 1.1, rot=-4)
        c.save()
        clip = skia.Path()
        clip.addRRect(skia.RRect.MakeRectXY(skia.Rect(-138, -288, 138, 288), 28, 28))
        c.clipPath(clip, doAntiAlias=True)
        t3 = C.L(3)
        page = 0 if t < t3 else (1 if t < t3 + C.ld[3] * 0.38 else (2 if t < t3 + C.ld[3] * 0.7 else 3))
        if page == 0:
            scr = -((st * 160) % 400)
            text(c, 'PHOTOS', -110, -240, 30, 'black', '#ffffff', align='left')
            for r_ in range(9):
                for c_ in range(3):
                    x = -126 + c_ * 86
                    y = -210 + r_ * 86 + scr * 0.5
                    rnd = random.Random(r_ * 3 + c_)
                    rrect(c, x, y, x + 80, y + 80, 6, P(mix('#4a5a7a', '#c7a27a', rnd.random()), 0.85))
        elif page == 1:
            text(c, 'PHOTOS', -110, -240, 30, 'black', '#ffffff', align='left')
            for r_ in range(6):
                for c_ in range(3):
                    x = -126 + c_ * 86
                    y = -210 + r_ * 86
                    rnd = random.Random(r_ * 3 + c_ + 40)
                    rrect(c, x, y, x + 80, y + 80, 6, P(mix('#4a5a7a', '#c7a27a', rnd.random()), 0.85))
            house_icon(c, -46, -150, 0.45, '#e9e3d6')
        elif page == 2:
            text(c, 'CONTACTS', -110, -240, 30, 'black', '#ffffff', align='left')
            for i, nm in enumerate(['Mom', 'Sister', 'Work', 'Home', 'Dad', 'Bank', 'Neighbor']):
                y = -190 + i * 64
                c.drawCircle(-96, y, 22, P('#3a4560'))
                text(c, nm, -60, y + 11, 32, 'bold', '#ffffff' if nm != 'Sister' else '#ff8a80', align='left')
        else:
            text(c, 'BANK', -110, -240, 30, 'black', '#ffffff', align='left')
            rrect(c, -116, -200, 116, -80, 14, P('#20314f'))
            text(c, 'BALANCE', -96, -160, 22, 'bold', '#9fb3d1', align='left')
            rrect(c, -96, -138, 60, -104, 6, P('#ffffff', 0.85))
            for i in range(5):
                rrect(c, -116, -40 + i * 64, 116, 10 + i * 64, 8, P('#18202f'))
        c.drawRect(skia.Rect(-138, -288, 138, -222), P('#111520'))
        text(c, ['PHOTOS', 'PHOTOS', 'CONTACTS', 'BANK'][page], -110, -240, 30, 'black', '#ffffff', align='left')
        c.restore()
        c.restore()
        p = skia.Path()
        p.moveTo(760, 1080)
        p.cubicTo(780, 900, 860, 800, 980, 790)
        p.cubicTo(1080, 790, 1130, 880, 1160, 1080)
        p.close()
        c.drawPath(p, P(SIL))
        vignette(c, 0.7)

    def Math(c, t, st):
        fill(c, '#08090c')
        for y in range(0, H, 54):
            c.drawLine(0, y, W, y, P('#121520', stroke=1.5))
        c.drawLine(300, 0, 300, H, P('#2a1416', stroke=3))
        items = [(house_icon, 'YOUR HOUSE', C.L(5)), (heart_icon, 'WHO LOVES YOU', C.L(5) + C.ld[5] * 0.35),
                 (wallet_icon, 'WHO CAN PAY', C.L(5) + C.ld[5] * 0.68)]
        for i, (fn, lab, t0) in enumerate(items):
            k = pop(t, t0, 0.35)
            if k <= 0:
                continue
            y = 250 + i * 170
            c.save()
            c.translate(560, y)
            c.scale(k, k)
            fn(c, 0, 0, 1.0, '#e9e3d6')
            c.restore()
            text(c, lab, 700, y + 18, 56, 'black', '#ffffff', clamp(k), align='left')
            text(c, '$ ?', 1500, y + 22, 70, 'anton', RED, clamp(k), align='right')
        if t > C.L(6):
            e = eout((t - C.L(6)) / 0.6)
            c.drawLine(520, 760, 520 + 1000 * e, 760, P('#ffffff', 0.8, stroke=5))
            text(c, 'YOUR PRICE', 700, 840, 56, 'anton', '#ffffff', e, align='left')
            stamp(c, 'IN MINUTES', 1340, 830, t - C.L(6) - 0.5, size=72, color=RED, rot=-6)
        if t < C.L(5):
            text(c, 'NOT SECRETS. MATH.', 960, 540, 110, 'anton', '#ffffff', clamp(st / 0.4), shadow=0.5)

    def Biz(c, t, st):
        fill(c, '#07080b')
        text(c, 'KIDNAPPING FOR RANSOM IS A BUSINESS', 960, 170, 64, 'anton', '#ffffff', clamp(st / 0.4))
        # bar: criminal groups 97% (Americas)
        k1 = eout((t - C.L(8)) / 1.4) if t > C.L(8) else 0
        text(c, 'THE AMERICAS: CASES CARRIED OUT BY CRIMINAL GROUPS', 260, 320, 34, 'black', DIM, clamp(k1 * 3), align='left')
        rrect(c, 260, 350, 1660, 430, 16, P('#ffffff', 0.08))
        rrect(c, 260, 350, 260 + 1400 * 0.97 * k1, 430, 16, P(RED))
        text(c, '%d%%' % int(97 * k1), 270 + 1400 * 0.97 * k1 - 20, 412, 60, 'anton', '#ffffff', clamp(k1 * 3), align='right')
        # victims: locals 93% vs foreigners 7%
        k2 = eout((t - C.L(9)) / 1.4) if t > C.L(9) else 0
        if k2 > 0:
            text(c, 'WORLDWIDE: WHO THE VICTIMS ARE', 260, 560, 34, 'black', DIM, clamp(k2 * 3), align='left')
            n_loc = int(93 * k2)
            for i in range(100):
                r_, c_ = divmod(i, 25)
                x = 290 + c_ * 46
                y = 640 + r_ * 54
                colr = '#e9e3d6' if i < n_loc else ('#5a6070' if i >= 93 else '#2a2d35')
                person_icon(c, x, y, 1.6, colr if i < 93 else RED, 1.0 if (i < n_loc or i >= 93) else 0.4)
            text(c, '93% LOCALS', 1720, 690, 56, 'anton', '#e9e3d6', clamp(k2 * 3), align='right')
            text(c, '7% FOREIGNERS', 1720, 770, 44, 'anton', RED, clamp(k2 * 3), align='right')
        label_src(c, 'SOURCE: CONTROL RISKS, KIDNAPPING TRENDS 2018', y=880)

    def Gate(c, t, st):
        fill(c, '#050506')
        dusk_sky(c, 1.0)
        c.drawRect(skia.Rect(0, 300, W, 860), P('#1d1e22'))
        draw_img(c, concrete_tex(9), 0, 0, alpha=0.6)
        c.drawRect(skia.Rect(0, 860, W, H), P('#0a0a0b'))
        # lamp over the gate
        c.drawLine(960, 300, 960, 250, P('#222222', stroke=6))
        c.drawCircle(960, 262, 14, P('#fff1c6'))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 300, 900, [('#ffd98a', 0.2), ('#ffd98a', 0)])))
        c.drawRect(skia.Rect(640, 380, 1280, 860), P('#08080a'))
        # car taillights inside
        c.drawCircle(860, 760, 16, P('#ff3b30'))
        c.drawCircle(1060, 760, 16, P('#ff3b30'))
        c.drawCircle(860, 760, 50, P('#ff3b30', 0.3, blur=20))
        c.drawCircle(1060, 760, 50, P('#ff3b30', 0.3, blur=20))
        u = eio(clamp((t - C.L(10) - 0.6) / 2.2))
        gx = lerp(1300, 640, u)
        c.drawRect(skia.Rect(gx, 380, gx + 660, 860), P('#2a2c31'))
        for k in range(12):
            c.drawLine(gx + 30 + k * 54, 390, gx + 30 + k * 54, 850, P('#1b1c20', stroke=8))
        c.drawRect(skia.Rect(gx, 380, gx + 660, 400), P('#3a3c42'))
        c.drawRect(skia.Rect(1280, 380, 1360, 860), P('#16171a'))
        c.drawRect(skia.Rect(560, 380, 640, 860), P('#16171a'))
        room_light(c, 960, 260, a=0.7)

    shots = [(0, A), (C.cut(1), Map), (C.cut(2), Ph), (C.cut(4), Math), (C.cut(8), Biz), (C.cut(10), Gate)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C3: HOUR 8 - THE SAFE HOUSE =======================
def scene_c3(C):
    def A(c, t, st):
        c.save()
        cam(c, 760, 600, 1.08 - 0.03 * clamp(st / 6))
        bx = room(c, t, sit=True, swing=0.06)
        # objects: water bottle, bucket
        t1 = C.L(1)
        for i, (x, kind) in enumerate(((1040, 'bottle'), (1180, 'bucket'))):
            k = pop(t, t1 + C.ld[1] * (0.35 + 0.3 * i), 0.3)
            if kind == 'bottle':
                rrect(c, x - 16, 700, x + 16, 770, 8, P('#9fc3d6', 0.55))
                rrect(c, x - 8, 686, x + 8, 702, 3, P('#3a6fa0'))
            else:
                p = skia.Path()
                p.addPoly([(x - 50, 680), (x + 50, 680), (x + 38, 772), (x - 38, 772)], True)
                c.drawPath(p, P('#4f5a52'))
                c.drawArc(skia.Rect(x - 50, 640, x + 50, 720), 180, 180, False, P('#2c322e', stroke=4))
            if k > 0 and t < C.L(2):
                c.drawCircle(x, 720, 90, P('#ffffff', 0.06 * k, stroke=3))
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Rules(c, t, st):
        c.save()
        cam(c, 960, 560, 1.0 + 0.02 * st)
        draw_img(c, room_base('#22242a', 5), 0, 0)
        person(c, 760, 826, 300, pose=dict(POSE_SIT, larm=30, larm2=80, rarm=36, rarm2=84), back=True)
        room_light(c, 900, 190, a=0.85)
        c.restore()
        stamp(c, "DON'T LOOK AT THEIR FACES", 820, 300, t - C.L(2) - C.ld[2] * 0.3, size=72, color=RED, rot=-4)
        stamp(c, "DON'T ASK QUESTIONS", 1180, 470, t - C.L(2) - C.ld[2] * 0.68, size=72, color=RED, rot=3)

    def Door(c, t, st):
        fill(c, '#060607')
        draw_img(c, room_base('#1f2026', 7, window=False, mattress=False), 0, 0)
        feet = []
        if t < C.L(4):
            ph = (st * 0.6) % 2.0
            if ph < 1.0:
                feet = [lerp(640, 1300, ph), lerp(600, 1260, ph)]
        door(c, 720, 260, 1200, 760, light=1.0, feet=feet)
        if t > C.L(4):
            radio(c, 1500, 640, 1.0, t, on=1.0)
            rrect(c, 1420, 700, 1580, 716, 4, P('#2a2b30'))
            c.drawRect(skia.Rect(1440, 716, 1456, 760), P('#2a2b30'))
            c.drawRect(skia.Rect(1544, 716, 1560, 760), P('#2a2b30'))
        # clock: guards change every few hours
        if t < C.L(4):
            cx, cy = 360, 300
            c.drawCircle(cx, cy, 80, P('#0d0e12'))
            c.drawCircle(cx, cy, 80, P('#4a4f5c', stroke=5))
            a = st * 2.2
            c.drawLine(cx, cy, cx + math.sin(a) * 60, cy - math.cos(a) * 60, P('#ffffff', stroke=5))
            c.drawLine(cx, cy, cx + math.sin(a / 12) * 40, cy - math.cos(a / 12) * 40, P(RED, stroke=7))
            text(c, 'SHIFT CHANGE', cx, cy + 130, 30, 'black', DIM, clamp(st / 0.5))
        room_light(c, 960, 200, a=0.8)
        grain(c, t)

    def Stat(c, t, st):
        fill(c, '#07080b')
        text(c, 'CRIMES IN MEXICO IN 2024', 960, 160, 60, 'anton', '#ffffff', clamp(st / 0.4))
        u = eout(clamp((t - C.L(6) + 0.3) / 1.6))
        for i in range(100 if t > C.L(6) - 0.3 else 0):
            r_, c_ = divmod(i, 20)
            x = 520 + c_ * 46
            y = 260 + r_ * 46
            if i < 93:
                on = i < int(93 * u)
                rrect(c, x, y, x + 38, y + 38, 6, P(RED if on else '#2a2d35', 0.9 if on else 0.5))
            else:
                rrect(c, x, y, x + 38, y + 38, 6, P('#e9e3d6', 0.9))
        if t > C.L(6) - 0.3:
            text(c, '%d%%' % int(93 * u), 960, 620, 140, 'anton', RED, clamp(u * 3), shadow=0.4)
            text(c, 'NEVER REPORTED, OR NEVER INVESTIGATED', 960, 690, 40, 'black', '#ffffff', clamp(u * 3))
        if t < C.L(6):
            text(c, 'DID ANYONE CALL THE POLICE?', 960, 540, 80, 'anton', '#ffffff', clamp(st / 0.4), shadow=0.5)
        label_src(c, 'SOURCE: INEGI, ENVIPE 2025', y=860)

    def Gap(c, t, st):
        fill(c, '#07080b')
        text(c, 'KIDNAPPING VICTIMS, MEXICO, 2024', 960, 150, 60, 'anton', '#ffffff', clamp(st / 0.4))
        if t < C.L(8) + 0.4:
            ka = clamp(st / 0.4) * (1 - clamp((t - C.L(8)) / 0.4))
            text(c, 'FOR KIDNAPPING,', 960, 470, 70, 'black', DIM, ka)
            text(c, 'THE GAP IS EVEN BIGGER', 960, 590, 120, 'anton', RED, ka, shadow=0.4)
        k1 = eout(clamp((t - C.L(8)) / 0.6))
        s1 = 40
        rrect(c, 300, 760 - s1, 300 + s1, 760, 4, P('#e9e3d6', k1))
        text(c, '829', 300 + s1 / 2, 690 - s1, 80, 'anton', '#e9e3d6', k1)
        text(c, 'RECORDED BY', 320, 820, 30, 'black', DIM, k1)
        text(c, 'OFFICIALS', 320, 856, 30, 'black', DIM, k1)
        text(c, '(JAN-NOV)', 320, 892 - 6, 24, 'bold', DIM, k1 * 0.8)
        if t > C.L(9):
            k2 = eout(clamp((t - C.L(9)) / 1.8))
            side = lerp(s1, s1 * math.sqrt(92888 / 829.0), k2)
            side = min(side, 560)
            rrect(c, 760, 760 - side, 760 + side * 1.6, 760, 8, P(RED, 0.9))
            text(c, '{:,}'.format(int(lerp(829, 92888, k2))), 760 + side * 0.8, 740 - side - 20, 100, 'anton', RED, 1)
            text(c, 'SURVEY ESTIMATE (FULL YEAR)', 760 + side * 0.8, 820, 30, 'black', DIM, clamp(k2 * 3))
        label_src(c, 'SOURCES: SESNSP VIA EJE CENTRAL; INEGI ENVIPE 2025', y=880, x=1300)

    def File(c, t, st):
        fill(c, '#07080b')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 900, [('#1d1f26', 0.9), ('#07080b', 0)])))
        fade = ss(C.L(10) + 0.6, C.E(10), t)
        c.save()
        c.translate(960, 500)
        c.rotate(-3)
        rrect(c, -420, -300, 420, 300, 12, P('#d8d1bf'))
        rrect(c, -420, -340, -160, -290, 10, P('#c9c0aa'))
        text(c, 'KIDNAPPING CASE FILE', -380, -230, 40, 'black', '#3a3226', align='left')
        rrect(c, -380, -190, -160, 40, 6, P('#bfb6a0'))
        person(c, -270, 30, 190, alpha=1 - fade, band=False, body='#7f8592')
        for i, lab in enumerate(['NAME', 'DATE', 'PLACE', 'STATUS']):
            y = -150 + i * 70
            text(c, lab, -120, y, 30, 'black', '#5a5040', align='left')
            c.drawLine(40, y + 6, 380, y + 6, P('#8a8070', stroke=2))
        c.restore()
        fill(c, '#07080b', 0.6 * fade)
        stamp(c, 'NOT ON RECORD', 960, 560, t - C.L(10) - 0.3, size=110, color=RED, rot=-8)

    shots = [(0, A), (C.cut(2), Rules), (C.cut(3), Door), (C.cut(5), Stat), (C.cut(7), Gap), (C.cut(10), File)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C4: DAY 2 - THE CALL =======================
def kitchen(c, t, lamp=1.0):
    def f(cc):
        vgrad(cc, ['#14161c', '#1d2028'], y1=760)
        cc.drawRect(skia.Rect(0, 760, W, H), P('#0d0e11'))
        # cabinets
        for i in range(5):
            rrect(cc, 1100 + i * 150, 220, 1240 + i * 150, 420, 6, P('#262a33'))
            rrect(cc, 1100 + i * 150, 520, 1240 + i * 150, 760, 6, P('#22252d'))
        cc.drawRect(skia.Rect(1080, 500, W, 524), P('#3a3e48'))
        # window with night
        rrect(cc, 200, 200, 600, 520, 6, P('#0a0d16'))
        draw_img(cc, starfield(w=400, h=320, n=40, seed=8), 200, 200)
        cc.drawLine(400, 200, 400, 520, P('#14161c', stroke=10))
        cc.drawLine(200, 360, 600, 360, P('#14161c', stroke=10))
        # table
        rrect(cc, 560, 640, 1240, 664, 6, P('#3b3228'))
        cc.drawRect(skia.Rect(600, 664, 620, 860), P('#2a241d'))
        cc.drawRect(skia.Rect(1180, 664, 1200, 860), P('#2a241d'))
    draw_img(c, cached('kitchen', f), 0, 0)
    c.drawLine(900, 0, 900, 120, P('#111111', stroke=3))
    c.drawCircle(900, 130, 30, P('#2a2a2a'))
    c.drawCircle(900, 150, 16, P('#fff1c6', lamp))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(900, 400, 1100, [('#ffcf7a', 0.12 * lamp), ('#000000', 0.0), ('#000000', 0.7)], [0, 0.4, 1])))


SISTER = '#a8836a'


def scene_c4(C):
    def A(c, t, st):
        c.save()
        cam(c, 900, 600, 1.0 + 0.03 * st)
        kitchen(c, t)
        ring = st % 1.1 < 0.6
        jit = math.sin(st * 70) * 4 if ring else 0
        person(c, 1380, 880, 330, body=SISTER, band=False, pose=dict(larm=8, rarm=-60, rarm2=-120), flip=True)
        rrect(c, 840 + jit, 600, 940 + jit, 640, 8, P('#0b0c10'))
        rrect(c, 846 + jit, 604, 934 + jit, 636, 6, P('#9fc4ff', 0.9 if ring else 0.6))
        if ring:
            for k in range(3):
                rr = 60 + ((st * 160 + k * 40) % 120)
                c.drawArc(skia.Rect(890 - rr, 620 - rr, 890 + rr, 620 + rr), 200, 140, False, P('#9fc4ff', 0.5 * (1 - (rr - 60) / 120), stroke=4))
        c.restore()
        vignette(c, 0.6)
        if t > C.L(0) + C.ld[0] * 0.55:
            k = back((t - C.L(0) - C.ld[0] * 0.55) / 0.35)
            c.save()
            c.translate(1500, 330)
            c.scale(k, k)
            rrect(c, -220, -120, 220, 120, 26, P('#0e1220', 0.95))
            c.drawCircle(-140, 0, 56, P('#2b3242'))
            person(c, -140, 44, 96)
            text(c, 'INCOMING CALL', -60, -30, 28, 'bold', '#9fb3d1', align='left')
            text(c, 'YOUR NUMBER', -60, 30, 44, 'black', '#ffffff', align='left')
            c.restore()

    def Voice(c, t, st):
        fill(c, '#06070a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 900, [('#1a0d0f', 0.8), ('#06070a', 0)])))
        p = skia.Path()
        for i, x in enumerate(range(160, 1760, 6)):
            amp = (0.5 + 0.5 * noise1(x * 0.01 + st * 6, 3)) * (0.4 + 0.6 * abs(noise1(st * 4 + x * 0.002, 9)))
            y = 470 - amp * 180 * math.sin(x * 0.09 + st * 12)
            if i == 0:
                p.moveTo(x, y)
            else:
                p.lineTo(x, y)
        c.drawPath(p, P(RED, 0.3, stroke=14, blur=6))
        c.drawPath(p, P(RED, stroke=4))
        text(c, 'UNKNOWN VOICE', 960, 210, 54, 'anton', '#ffffff', clamp(st / 0.4))
        if t > C.L(2):
            for i, nm in enumerate(['MOM', 'SISTER', 'WORK', 'HOME', 'DAD']):
                k = pop(t, C.L(2) + 0.6 + i * 0.35, 0.3)
                if k > 0:
                    pill(c, nm, 380 + i * 290, 780, 40, accent='#6a7080', a=clamp(k))

    def Demand(c, t, st):
        fill(c, '#07080b')
        if t < C.L(4):
            u = eout(clamp(st / 2.6))
            n = int(lerp(0, 60, u))
            for i in range(n):
                money_stack(c, 620, 820 - i * 12, 1, w=220)
            c.drawRect(skia.Rect(0, 0, W, 120), P(shader=lin(0, 0, 0, 120, ['#07080b', ('#07080b', 0)])))
            text(c, 'THE DEMAND', 620, 880, 40, 'black', RED, clamp(st / 0.4))
            house_icon(c, 1260, 760, 0.9, '#e9e3d6', clamp(st / 0.6))
            money_stack(c, 1420, 820, 6, w=160)
            text(c, 'EVERYTHING YOU OWN', 1330, 880, 40, 'black', '#e9e3d6', clamp(st / 0.6))
        else:
            tl = max(0.0, 48 * 3600 - (t - C.L(4)) * 9000)
            hh, mm, ss_ = int(tl // 3600), int(tl % 3600 // 60), int(tl % 60)
            clock_text(c, '%02d:%02d:%02d' % (hh, mm, ss_), 960, 600, 220)
            text(c, 'HOURS LEFT', 960, 760, 44, 'black', DIM, 1)

    def Pace(c, t, st):
        c.save()
        cam(c, 900, 620, 1.0)
        kitchen(c, t)
        x = 1100 + 260 * math.sin(st * 0.8)
        dirn = math.cos(st * 0.8)
        person(c, x, 880, 330, body=SISTER, band=False, pose=pose_walk(st, 0.9, 0.8), flip=dirn < 0)
        c.restore()
        vignette(c, 0.6)
        if t > C.L(6):
            fill(c, '#06070a', 0.8 * clamp((t - C.L(6)) / 0.4))
            text(c, "THE FBI'S ADVICE TO FAMILIES", 960, 230, 60, 'anton', '#ffffff', clamp((t - C.L(6)) / 0.4))
            lines = ['SLOW IT DOWN', 'ASK TO SPEAK TO THEM', 'ASK WHAT ONLY THEY WOULD KNOW']
            for i, ln in enumerate(lines):
                k = pop(t, C.L(6) + 0.4 + i * C.ld[6] * 0.28, 0.35)
                if k <= 0:
                    continue
                y = 380 + i * 140
                c.save()
                c.translate(960, y)
                c.scale(k, k)
                rrect(c, -520, -60, 520, 50, 18, P('#121520'))
                rrect(c, -520, -60, -500, 50, 6, P(RED))
                text(c, '%d. %s' % (i + 1, ln), -470, 10, 46, 'black', '#ffffff', align='left')
                c.restore()

    def Neg(c, t, st):
        fill(c, '#07080b')
        text(c, 'THE FIRST NUMBER IS RARELY THE REAL ONE', 700, 180, 46, 'anton', '#ffffff', clamp(st / 0.4))
        vals = [1.0, 1.0, 0.72, 0.55, 0.42, 0.3, 0.2]
        x0, x1, yb, yt = 240, 1140, 800, 300
        c.drawLine(x0, yb, x1 + 40, yb, P('#3a3e48', stroke=3))
        c.drawLine(x0, yb, x0, yt - 30, P('#3a3e48', stroke=3))
        u = clamp(st / (C.E(8) - C.L(7)))
        n = (len(vals) - 1) * u
        p = skia.Path()
        for i, v in enumerate(vals):
            x = x0 + 40 + i * (x1 - x0 - 40) / (len(vals) - 1)
            y = yb - (yb - yt) * v
            if i == 0:
                p.moveTo(x, y)
            elif i <= n:
                p.lineTo(x, y)
            else:
                f = n - (i - 1)
                if f > 0:
                    px_ = x0 + 40 + (i - 1) * (x1 - x0 - 40) / (len(vals) - 1)
                    py_ = yb - (yb - yt) * vals[i - 1]
                    p.lineTo(lerp(px_, x, f), lerp(py_, y, f))
                break
            text(c, 'CALL %d' % (i + 1), x, yb + 44, 24, 'bold', DIM, 1 if i <= n + 0.01 else 0)
        c.drawPath(p, P(RED, 0.3, stroke=16, blur=6))
        c.drawPath(p, P(RED, stroke=6))
        text(c, 'FIRST DEMAND', x0 + 60, yt - 30, 30, 'black', '#ffffff', 1, align='left')
        if n >= len(vals) - 1.05:
            k = clamp((u - 0.97) * 30)
            text(c, 'A SMALL FRACTION', x1, yb - (yb - yt) * vals[-1] - 34, 32, 'black', RED, 1, align='right')
        label_src(c, 'SOURCE: A. SHORTLAND, "KIDNAP: INSIDE THE RANSOM BUSINESS"', y=880, x=700)

    def Hold(c, t, st):
        c.save()
        cam(c, 980, 600, 1.0 + 0.04 * st)
        kitchen(c, t)
        chair(c, 1000, 761, 1.1)
        person(c, 1000, 900, 330, body=SISTER, band=False, pose=dict(POSE_SIT, rarm=-150, rarm2=-170, larm=40, larm2=90))
        rrect(c, 1010, 600, 1030, 650, 4, P('#0b0c10'))
        # wall clock
        cx, cy = 1500, 300
        c.drawCircle(cx, cy, 74, P('#1a1c22'))
        c.drawCircle(cx, cy, 66, P('#e9e3d6'))
        for k in range(12):
            ang = k * math.pi / 6
            c.drawLine(cx + math.sin(ang) * 54, cy - math.cos(ang) * 54, cx + math.sin(ang) * 62, cy - math.cos(ang) * 62, P('#1a1a1a', stroke=4))
        a = st * 0.8
        c.drawLine(cx, cy, cx + math.sin(a) * 52, cy - math.cos(a) * 52, P('#1a1a1a', stroke=4))
        c.drawLine(cx, cy, cx + math.sin(a / 12 + 2) * 34, cy - math.cos(a / 12 + 2) * 34, P('#1a1a1a', stroke=6))
        c.restore()
        vignette(c, 0.6)
        if t > C.L(10):
            k = back((t - C.L(10)) / 0.35)
            c.save()
            c.translate(600, 330)
            c.scale(k, k)
            rrect(c, -360, -90, 360, 90, 30, P('#ffffff', 0.95))
            p = skia.Path()
            p.addPoly([(200, 80), (300, 160), (120, 85)], True)
            c.drawPath(p, P('#ffffff', 0.95))
            text(c, "WE CAN'T PAY THAT.", 0, -10, 52, 'black', '#14161c')
            text(c, 'WE NEED TIME.', 0, 54, 52, 'black', RED)
            c.restore()

    shots = [(0, A), (C.cut(1), Voice), (C.cut(3), Demand), (C.cut(5), Pace), (C.cut(7), Neg), (C.cut(9), Hold)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C5: DAY 5 - PROOF OF LIFE =======================
def scene_c5(C):
    def A(c, t, st):
        c.save()
        cam(c, 960, 560, 1.0 + 0.03 * st)
        draw_img(c, room_base('#24262c', 11, window=False), 0, 0)
        o = ss(0.2, 1.2, st)
        door(c, 1240, 270, 1500, 760, open_=o, light=1.0)
        if o > 0.3:
            k = clamp((o - 0.3) / 0.5)
            shadow_man(c, 1390, 762, 300, pose=dict(larm=8, rarm=-70, rarm2=-110), a=k, rim='#8a7a5a')
            rrect(c, 1290, 520, 1330, 556, 3, P('#e9e3d6', k))
            # light spill on floor
            p = skia.Path()
            p.addPoly([(1240, 760), (1500, 760), (1300, 1080), (700, 1080)], True)
            c.drawPath(p, P('#ffe2a8', 0.12 * k))
        person(c, 600, 826, 300, pose=dict(POSE_SIT, larm=40, larm2=88, rarm=46, rarm2=92))
        room_light(c, 900, 190, a=0.82)
        c.restore()
        grain(c, t)

    def Note(c, t, st):
        fill(c, '#050506')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 470, 700, [('#fff1c8', 0.22), ('#050506', 0)])))
        c.save()
        c.translate(960 + math.sin(st * 0.8) * 6, 470)
        c.rotate(-5 + math.sin(st * 0.5))
        p = skia.Path()
        p.addPoly([(-520, -170), (500, -190), (530, 160), (-500, 180), (-530, 40)], True)
        c.drawPath(p, P('#e8e1cf'))
        c.drawPath(p, P('#000000', 0.15, stroke=3))
        text(c, 'WHAT WAS THE NAME', 0, -40, 76, 'xbold', '#1e2a44')
        text(c, 'OF YOUR FIRST DOG?', 0, 60, 76, 'xbold', '#1e2a44')
        c.restore()
        stamp(c, 'PROOF OF LIFE', 960, 790, t - C.L(2) - 0.3, size=100, color=RED, rot=-6)
        vignette(c, 0.6)

    def Mem(c, t, st):
        if t < C.L(4):
            vgrad(c, ['#3a2e22', '#1c1610'])
            c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 800, [('#ffcf8a', 0.35), ('#000000', 0.0)])))
            c.drawRect(skia.Rect(0, 760, W, H), P('#2a2117'))
            c.save()
            cam(c, 960, 640, 1.0 + 0.04 * st)
            person(c, 760, 780, 200, kid=True, pose=dict(rarm=120, rarm2=140), band=False)
            dog(c, 1040, 780, 1.1, st)
            c.restore()
            fill(c, '#000000', 0.25 + 0.1 * math.sin(st * 2))
            vignette(c, 0.8)
            return
        c.save()
        cam(c, 960, 560, 1.03)
        draw_img(c, room_base('#24262c', 11, window=False), 0, 0)
        o = 1 - ss(C.L(4) + C.ld[4] * 0.5, C.E(4), t)
        door(c, 1240, 270, 1500, 760, open_=o, light=1.0)
        if o > 0.2:
            x = lerp(1390, 1460, 1 - o)
            shadow_man(c, x, 762, 300, pose=pose_walk(st, 0.8, 0.6), a=clamp(o * 2), rim='#8a7a5a')
        person(c, 600, 826, 300, pose=dict(POSE_SIT, larm=60, larm2=120, rarm=66, rarm2=124))
        room_light(c, 900, 190, a=0.85)
        c.restore()

    def Fam(c, t, st):
        fill(c, '#06070a')
        # left: the room; right: the kitchen; a dotted line of calls between two phones
        c.save()
        cl = skia.Path()
        cl.addRect(skia.Rect(0, 0, 940, H))
        c.clipPath(cl)
        c.translate(-380, 60)
        c.scale(1.0, 1.0)
        draw_img(c, room_base('#24262c', 11), 0, 0)
        person(c, 980, 826, 300, pose=dict(POSE_SIT, larm=40, larm2=88, rarm=46, rarm2=92))
        room_light(c, 1100, 190, a=0.85)
        c.restore()
        c.save()
        cl = skia.Path()
        cl.addRect(skia.Rect(980, 0, W, H))
        c.clipPath(cl)
        c.translate(300, 40)
        kitchen(c, t)
        chair(c, 1000, 774, 1.0)
        person(c, 1000, 900, 300, body=SISTER, band=False, pose=dict(POSE_SIT, rarm=-150, rarm2=-170, larm=40, larm2=90))
        c.restore()
        c.drawRect(skia.Rect(940, 0, 980, H), P('#000000'))
        n_calls = int((t - C.L(5)) / 0.9) if t > C.L(5) else 0
        for k in range(min(8, n_calls + 1)):
            ph = clamp(((t - C.L(5)) - k * 0.9) / 0.8)
            if ph <= 0:
                continue
            y = 520 + (k % 4) * 26
            for d in range(22):
                f = d / 21
                if f > ph:
                    break
                x = lerp(620, 1300, f)
                yy = y - 140 * math.sin(math.pi * f)
                c.drawCircle(x, yy, 4, P(RED, 0.8 * (1 - k / 9)))
        if t > C.L(6):
            vals = [1.0, 0.8, 0.62, 0.5, 0.48, 0.48, 0.48]
            u = clamp((t - C.L(6)) / C.ld[6])
            x0, yb = 720, 300
            p = skia.Path()
            for i, v in enumerate(vals):
                if i / (len(vals) - 1) > u + 1e-6:
                    break
                x = x0 + i * 80
                y = 130 + 120 * (1 - v)
                if i == 0:
                    p.moveTo(x, y)
                else:
                    p.lineTo(x, y)
            rrect(c, 680, 70, 1240, 300, 16, P('#07080b', 0.85))
            c.drawPath(p, P(RED, stroke=6))
            text(c, 'DEMAND', 700, 108, 26, 'black', DIM, 1, align='left')
            if u > 0.6:
                text(c, 'STALLED', 1220, 286, 30, 'black', '#ffffff', clamp((u - 0.6) * 4), align='right')

    def Week(c, t, st):
        fill(c, '#07080b')
        text(c, 'HOW LONG KIDNAPPINGS LAST', 140, 170, 60, 'anton', '#ffffff', clamp(st / 0.4), align='left')
        cw = 108
        x0 = 140
        y0 = 420
        k1 = eout(clamp((t - C.L(8)) / 1.2))
        for d in range(14):
            x = x0 + d * (cw + 10)
            in_week = d < 7
            colr = RED if in_week else '#22252d'
            rrect(c, x, y0, x + cw, y0 + 120, 12, P(colr, (0.9 * k1 if in_week else 0.8)))
            text(c, str(d + 1), x + cw / 2, y0 + 80, 52, 'anton', '#ffffff', 0.9)
        text(c, 'DAY', x0, y0 - 24, 28, 'bold', DIM, 1, align='left')
        if k1 > 0:
            text(c, '85% ARE OVER WITHIN A WEEK', x0, y0 + 210, 60, 'anton', RED, clamp(k1 * 2), align='left')
        if t > C.L(9) - 0.2:
            d = lerp(4, 8, eio(clamp((t - C.L(9) + 0.2) / (C.E(10) - C.L(9)))))
            x = x0 + d * (cw + 10) + cw / 2
            c.drawLine(x, y0 - 10, x, y0 + 140, P('#ffffff', stroke=4))
            p = skia.Path()
            p.addPoly([(x - 22, y0 - 52), (x + 22, y0 - 52), (x, y0 - 14)], True)
            c.drawPath(p, P('#ffffff'))
            text(c, 'YOU', x, y0 - 66, 40, 'anton', '#ffffff', 1)
        label_src(c, 'SOURCE: CONTROL RISKS, KIDNAPPING TRENDS 2018 (WORLDWIDE)', y=880, x=140, align='left')

    shots = [(0, A), (C.cut(1), Note), (C.cut(3), Mem), (C.cut(5), Fam), (C.cut(7), Week)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C6: DAY 12 - THE WAIT =======================
def scene_c6(C):
    def A(c, t, st):
        c.save()
        cam(c, 960, 520, 1.12 - 0.04 * clamp(st / 4))
        draw_img(c, room_base('#26282e', 13), 0, 0)
        n = min(12, int(st * 5) + 1)
        tally(c, 360, 300, n, size=110, a=0.9)
        person(c, 560, 826, 300, pose=dict(POSE_SIT, larm=40, larm2=88, rarm=46, rarm2=92))
        if t > C.L(1):
            m = min(24, int((t - C.L(1)) / (C.ld[1] / 24.0)) + 1)
            # one plastic plate per meal, stacked on the floor by the door
            for i in range(m):
                st_, k = divmod(i, 12)
                x = 1120 + st_ * 170
                y = 840 - k * 13
                c.drawOval(skia.Rect(x - 62, y - 10, x + 62, y + 10), P('#c9c4b4', 0.95))
                c.drawOval(skia.Rect(x - 62, y - 10, x + 62, y + 2), P('#dcd7c6', 0.95))
            if m > 0:
                text(c, '%d MEALS' % m, 1205, 640, 44, 'anton', '#d9d4c4', 0.85)
        room_light(c, 900, 190, a=0.75)
        c.restore()
        grain(c, t)

    def Lapse(c, t, st):
        c.save()
        cam(c, 760, 600, 1.0)
        draw_img(c, room_base('#26282e', 13), 0, 0)
        cyc = (st * 0.9) % 1.0
        dayl = 0.5 + 0.5 * math.sin(cyc * 2 * math.pi)
        person(c, 600, 826, 300, pose=dict(POSE_SIT, larm=40 + 10 * math.sin(st), larm2=88, rarm=46, rarm2=92))
        flick = 1.0 if (int(st * 7) % 9) else 0.55
        bx = bulb(c, 760, 190, t, 0.03, flick)
        room_light(c, bx, 190, a=0.8)
        # light leaks of the covered window change with day and night
        c.drawRect(skia.Rect(1260, 240, 1600, 530), P('#e8d3a8', 0.18 * dayl, blur=20))
        cx, cy = 1450, 640
        c.drawCircle(cx, cy, 70, P('#0d0e12'))
        c.drawCircle(cx, cy, 70, P('#4a4f5c', stroke=5))
        c.drawLine(cx, cy, cx + math.sin(st * 6) * 52, cy - math.cos(st * 6) * 52, P('#ffffff', stroke=4))
        c.drawLine(cx, cy, cx + math.sin(st * 0.5) * 34, cy - math.cos(st * 0.5) * 34, P(RED, stroke=6))
        c.restore()
        grain(c, t)

    def Move(c, t, st):
        fill(c, '#040507')
        dusk_sky(c, 1.0)
        draw_img(c, starfield(seed=61, n=160), 0, 0, alpha=0.4)
        c.drawRect(skia.Rect(0, 780, W, H), P('#0a0a0b'))
        # house
        c.drawRect(skia.Rect(200, 420, 820, 790), P('#15161a'))
        p = skia.Path()
        p.addPoly([(170, 430), (510, 300), (850, 430)], True)
        c.drawPath(p, P('#101114'))
        rrect(c, 300, 520, 400, 620, 3, P('#e8c88a', 0.75))
        c.drawRect(skia.Rect(560, 600, 660, 790), P('#ffe2a8', 0.5))
        if t < C.L(4):
            u = clamp(st / 3.4)
            gx = lerp(620, 1120, u)
            if u < 1:
                shadow_man(c, gx - 110, 800, 280, pose=pose_walk(st, 0.8, 0.6), rim='#3a3f4c')
                person(c, gx, 800, 280, pose=pose_walk(st + 0.2, 0.8, 0.4))
                hood(c, gx, 800, 280)
                shadow_man(c, gx + 110, 800, 280, pose=pose_walk(st + 0.4, 0.8, 0.6), rim='#3a3f4c')
            vx = 1380
            van(c, vx, 800, 1.0, lights=0.6)
        else:
            go = eio(clamp((t - C.L(4)) / 2.5))
            vx = 1380 + 1100 * go ** 1.5
            van(c, vx, 800, 1.0, wheel_rot=vx / 44, lights=0.8)
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(610, 700, 700, [('#ffe2a8', 0.06), ('#ffe2a8', 0)])))
        vignette(c, 0.7)
        if t > C.L(4) + 1.5:
            k = clamp((t - C.L(4) - 1.5) / 0.5)
            c.saveLayerAlpha(None, int(255 * k))
            c.save()
            cam(c, 760, 600, 1.02)
            room(c, t, wall='#2a2622', seed=17, sit=True, swing=0.05, bulb_x=820)
            radio(c, 1450, 700, 0.9, t, on=1.0)
            c.restore()
            c.restore()

    def Run(c, t, st):
        c.save()
        cam(c, 1100, 560, lerp(1.0, 1.15, eout(st / 3)))
        draw_img(c, room_base('#2a2622', 17, window=False), 0, 0)
        door(c, 1240, 270, 1500, 760, light=0.9)
        person(c, 700, 826, 300, pose=dict(POSE_SIT, larm=40, larm2=88, rarm=46, rarm2=92))
        room_light(c, 900, 190, a=0.85)
        c.restore()
        if t > C.L(6):
            k = clamp((t - C.L(6)) / 0.4)
            fill(c, '#07080b', 0.82 * k)
            cx, cy = 700, 460
            p = skia.Path()
            p.addPoly([(cx, cy - 170), (cx + 190, cy + 150), (cx - 190, cy + 150)], True)
            c.drawPath(p, P(RED, k))
            c.drawPath(p, P('#ffffff', k, stroke=6))
            text(c, '!', cx, cy + 120, 230, 'anton', '#ffffff', k)
            text(c, 'ESCAPE ATTEMPTS', 1000, 400, 70, 'anton', '#ffffff', k, align='left')
            text(c, 'ONE OF THE MAIN REASONS', 1000, 470, 40, 'black', DIM, k, align='left')
            text(c, 'KIDNAPPINGS GO WRONG', 1000, 520, 40, 'black', DIM, k, align='left')
            label_src(c, 'SOURCE: A. SHORTLAND, KING\'S COLLEGE LONDON', y=880, a=k)

    def Routine(c, t, st):
        if t < C.L(8):
            c.save()
            cam(c, 960, 600, 1.0 + 0.02 * st)
            draw_img(c, room_base('#2a2622', 17), 0, 0)
            s = 0.5 + 0.5 * math.sin(st * 2.4)
            pose = dict(larm=lerp(20, 170, s), larm2=lerp(10, 178, s), rarm=lerp(-20, -170, s), rarm2=lerp(-10, -178, s),
                        lleg=-8, lleg2=-6, rleg=8, rleg2=6)
            person(c, 860, 760, 340, pose=pose)
            room_light(c, 900, 190, a=0.8)
            c.restore()
            grain(c, t)
            return
        fill(c, '#07080b')
        text(c, 'ONLY ABOUT', 960, 200, 50, 'black', DIM, clamp(st / 0.3))
        text(c, '1 IN 20', 960, 350, 160, 'anton', RED, 1, shadow=0.4)
        for i in range(20):
            x = 960 - 9.5 * 80 + i * 80
            k = pop(t, C.L(8) + 0.2 + i * 0.04, 0.3)
            if k > 0:
                person_icon(c, x, 520, 3.0 * k, RED if i == 13 else '#5a6070')
        text(c, 'KIDNAPPINGS LASTS LONGER THAN 4 WEEKS'.replace('LASTS', 'LAST'), 960, 680, 50, 'black', '#ffffff', clamp((t - C.L(8)) / 0.5))
        label_src(c, 'SOURCE: CONTROL RISKS, KIDNAPPING TRENDS 2018 (WORLDWIDE)', y=860)

    def Money(c, t, st):
        if t < C.L(10):
            fill(c, '#050506')
            c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 300, 900, [('#ffd98a', 0.25), ('#050506', 0)])))
            rrect(c, 360, 640, 1560, 680, 8, P('#2a241d'))
            n = int(st * 6)
            for i in range(5):
                money_stack(c, 560 + i * 200, 640, min(14, max(0, n - i * 3)), w=150)
            for k in range(4):
                ph = (st * 2.2 + k * 0.25) % 1.0
                bx = lerp(1460, 600 + (int(st * 2.2 + k * 0.25) % 5) * 200, eio(ph))
                by = 600 - 160 * math.sin(math.pi * ph)
                c.save()
                c.translate(bx, by)
                c.rotate(ph * 200)
                rrect(c, -60, -26, 60, 26, 4, P('#6b7860'))
                c.drawCircle(0, 0, 12, P('#4e5946'))
                c.restore()
            c.drawLine(960, 0, 960, 140, P('#111111', stroke=3))
            c.drawCircle(960, 160, 22, P('#fff1c6'))
            vignette(c, 0.7)
            return
        c.save()
        cam(c, 1450, 650, lerp(1.0, 1.6, eio(clamp((t - C.L(10)) / 2.0))))
        draw_img(c, room_base('#2a2622', 17), 0, 0)
        person(c, 600, 826, 300, pose=dict(POSE_SIT, larm=40, larm2=88, rarm=46, rarm2=92))
        quiet = clamp((t - C.L(10) - 0.6) / 0.6)
        radio(c, 1450, 700, 0.9, t, on=1 - quiet)
        room_light(c, 900, 190, a=0.85)
        c.restore()

    shots = [(0, A), (C.cut(2), Lapse), (C.cut(3), Move), (C.cut(5), Run), (C.cut(7), Routine), (C.cut(9), Money)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C7: DAY 14 - THE RELEASE =======================
def scene_c7(C):
    def A(c, t, st):
        c.save()
        cam(c, 960, 620, 1.0 + 0.03 * st)
        kitchen(c, t)
        chair(c, 1000, 761, 1.1)
        person(c, 1000, 900, 330, body=SISTER, band=False, pose=dict(POSE_SIT, rarm=60, rarm2=100, larm=50, larm2=96))
        for i in range(4):
            rrect(c, 700 + i * 120, 608, 800 + i * 120, 640, 3, P('#e9e3d6', 0.9))
            for k in range(4):
                c.drawLine(712 + i * 120, 616 + k * 6, 788 + i * 120, 616 + k * 6, P('#6a6458', stroke=1.5))
        money_stack(c, 760, 600, 3, w=120)
        c.restore()
        vignette(c, 0.6)
        stamp(c, 'DEAL', 1500, 330, t - C.L(0) - C.ld[0] * 0.5, size=120, color=RED, rot=-8)
        if t > C.L(1):
            for i, lab in enumerate(['SAVINGS', 'LOANS', 'FAMILY', 'FRIENDS']):
                k = pop(t, C.L(1) + 0.3 + i * 0.45, 0.3)
                if k > 0:
                    pill(c, lab + ' ?', 300 + i * 340, 200, 36, accent='#6a7080', a=clamp(k))

    def Drive(c, t, st):
        c.save()
        cam(c, 900, 700, 1.0)
        desert(c, t, scroll=t * 480, k=0.1, dawn=True)
        draw_img(c, starfield(seed=71, n=200, h=600), 0, 0, alpha=0.5 * (1 - clamp(st / 10)))
        sedan(c, 900, 856 + math.sin(t * 9) * 1.5, 1.1, wheel_rot=t * 480 / 46, color='#3b3f48', lights=0.9)
        c.restore()
        vignette(c, 0.6)
        grain(c, t)

    def Count(c, t, st):
        fill(c, '#040405')
        if t < C.L(5):
            u = clamp((t - C.L(4) - C.ld[4] * 0.6) / 2.0)
        else:
            u = clamp((t - C.L(5)) / max(0.5, C.ld[5] + 0.6))
        n = int(100 * u) if u > 0 else 0
        rnd_x = math.sin(st * 3) * 6
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 520, 900, [('#1a1b22', 0.8), ('#040405', 0)])))
        person(c, 960, 860, 300, pose=dict(larm=6, larm2=2, rarm=-6, rarm2=-2))
        hood(c, 960, 860, 300)
        if n > 0:
            text(c, str(n), 960 + rnd_x, 420, 220, 'anton', '#ffffff', 0.9, shadow=0.5)
        if t >= C.L(5):
            pill(c, 'ROUND 2', 1500, 220, 40, accent=RED)
        # car taillights leave
        go = clamp((t - C.L(4) - 0.5) / 3.0)
        tx = 1500 + 600 * go
        for dx in (0, 70):
            c.drawCircle(tx + dx, 700, 8, P('#ff3b30', 1 - go))
            c.drawCircle(tx + dx, 700, 30, P('#ff3b30', 0.3 * (1 - go), blur=12))

    def Dawn(c, t, st):
        k = clamp((t - C.L(6)) / 6.0)
        c.save()
        cam(c, 960, 700, 1.0 + 0.02 * st)
        desert(c, t, scroll=1200, k=0.4 + 0.6 * k, dawn=True)
        if t < C.L(7):
            person(c, 700, 860, 250, pose=dict(larm=8, larm2=4, rarm=-30, rarm2=-50))
            c.drawOval(skia.Rect(740, 846, 800, 866), P('#2b2722'))
        else:
            u = clamp((t - C.L(7)) / (C.ld[7] + 1.0))
            x = lerp(700, 1350, u)
            person(c, x, 860, 250, pose=pose_walk(t, 0.9, 0.8))
            c.drawOval(skia.Rect(740, 846, 800, 866), P('#2b2722'))
        # gas station far away on the right
        c.drawRect(skia.Rect(1560, 700, 1840, 720), P('#e9e3d6', 0.8))
        c.drawRect(skia.Rect(1580, 720, 1600, 812), P('#2a2c31'))
        c.drawRect(skia.Rect(1800, 720, 1820, 812), P('#2a2c31'))
        c.drawRect(skia.Rect(1560, 712, 1840, 760), P('#fff1c6', 0.25, blur=20))
        rrect(c, 1660, 600, 1740, 680, 6, P(RED))
        c.drawRect(skia.Rect(1694, 680, 1706, 812), P('#2a2c31'))
        c.restore()
        vignette(c, 0.55)
        if t > C.L(7):
            text(c, '2 MILES', 1700, 560, 50, 'anton', '#ffffff', clamp((t - C.L(7)) / 0.4))

    def Call(c, t, st):
        fill(c, '#050608')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 800, [('#ffd98a', 0.25), ('#050608', 0)])))
        c.save()
        phone_big(c, 960, 480, 1.15, rot=4, glow=1.0)
        conn = st > C.ld[8] * 0.35
        text(c, 'CONNECTED' if conn else 'CALLING...', 0, -190, 30, 'bold', '#7fe0a8' if conn else '#9fb3d1')
        c.drawCircle(0, -70, 70, P('#2b3242'))
        person(c, 0, 20, 120, body=SISTER, band=False)
        text(c, 'SISTER', 0, 70, 54, 'black', '#ffffff')
        if conn:
            text(c, '00:0%d' % min(9, int(st - C.ld[8] * 0.35)), 0, 130, 36, 'bold', '#7fe0a8')
        c.restore()
        vignette(c, 0.65)

    def Odds(c, t, st):
        fill(c, '#07080b')
        k1 = eout(clamp((t - C.L(9)) / 1.2))
        n = int(97 * k1)
        text(c, '%d%%+' % n, 540, 400, 220, 'anton', '#e9e3d6', clamp(st / 0.3), shadow=0.4)
        text(c, 'COME HOME ALIVE', 540, 480, 52, 'black', '#ffffff', clamp(k1 * 2))
        text(c, 'IN CASES HANDLED BY PROFESSIONAL NEGOTIATORS', 540, 530, 28, 'bold', DIM, clamp(k1 * 2))
        if t > C.L(10):
            k2 = clamp((t - C.L(10)) / 0.5)
            text(c, 'HOSTAGES WHO DIED IN KIDNAPPINGS', 1420, 380, 34, 'black', '#ffffff', k2)
            for i in range(5):
                kk = pop(t, C.L(10) + 0.4 + i * 0.25, 0.3)
                x = 1420 - 2 * 110 + i * 110
                if kk > 0:
                    on = i < 4 and t > C.L(10) + C.ld[10] * 0.45
                    rrect(c, x - 40, 440, x + 40, 560, 12, P(RED if on else '#3a3e48', kk))
            if t > C.L(10) + C.ld[10] * 0.45:
                k3 = clamp((t - C.L(10) - C.ld[10] * 0.45) / 0.4)
                text(c, 'NEARLY 4 IN 5', 1420, 660, 80, 'anton', RED, k3)
                text(c, 'DIED DURING RESCUE ATTEMPTS', 1420, 720, 36, 'black', '#ffffff', k3)
        label_src(c, 'SOURCES: A. SHORTLAND (KING\'S COLLEGE LONDON); RAND STUDY CITED BY B. JENKINS, 2014', y=880)

    shots = [(0, A), (C.cut(2), Drive), (C.cut(4), Count), (C.cut(6), Dawn), (C.cut(8), Call), (C.cut(9), Odds)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= C8: YEAR 1 - AFTER =======================
def bedroom(c, t, lamp=1.0):
    def f(cc):
        vgrad(cc, ['#191a22', '#22232c'], y1=760)
        cc.drawRect(skia.Rect(0, 760, W, H), P('#121216'))
        rrect(cc, 1180, 200, 1640, 560, 6, P('#0a0d16'))
        draw_img(cc, starfield(w=460, h=360, n=40, seed=12), 1180, 200)
        for i in range(9):
            x = 1200 + i * 50
            hh = 60 + (i * 37) % 90
            cc.drawRect(skia.Rect(x, 560 - hh, x + 40, 560), P('#121520'))
            for wy in range(int(560 - hh + 12), 552, 22):
                cc.drawRect(skia.Rect(x + 10, wy, x + 18, wy + 8), P('#e8c88a', 0.5))
        cc.drawLine(1410, 200, 1410, 560, P('#191a22', stroke=10))
        rrect(cc, 260, 700, 1000, 800, 14, P('#3a3f4c'))   # bed
        rrect(cc, 260, 650, 420, 710, 20, P('#cfd3da'))
        rrect(cc, 240, 520, 280, 780, 8, P('#2a2d36'))
        # nightstand + lamp
        rrect(cc, 1040, 640, 1180, 780, 6, P('#2a241d'))
    draw_img(c, cached('bedroom', f), 0, 0)
    c.drawRect(skia.Rect(1100, 560, 1120, 640), P('#3a3226'))
    p = skia.Path()
    p.addPoly([(1060, 560), (1160, 560), (1140, 500), (1080, 500)], True)
    c.drawPath(p, P('#e8d8b8', lamp))
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1110, 560, 1000, [('#ffcf7a', 0.2 * lamp), ('#000000', 0.0), ('#000000', 0.6)], [0, 0.35, 1])))


def scene_c8(C):
    def A(c, t, st):
        c.save()
        jolt = 0.0
        if t > C.L(1):
            tt_ = t - C.L(1) - 0.4
            jolt = math.exp(-max(0, tt_) * 4) * math.sin(max(0, tt_) * 40) * 10 if tt_ > 0 else 0
        cam(c, 800, 620, 1.0 + 0.03 * st, jolt, 0)
        bedroom(c, t)
        person(c, 640, 826, 300, pose=dict(POSE_SIT, larm=40, larm2=88, rarm=46, rarm2=92))
        c.restore()
        # the old room still in the back of the mind
        ghost = 0.14 * (1 - ss(C.L(1), C.L(1) + 1.0, t)) if t < C.L(1) + 1.0 else 0.0
        if ghost > 0:
            c.saveLayerAlpha(None, int(255 * ghost))
            room(c, t, sit=False, swing=0.04)
            c.restore()
        if t > C.L(1) + 0.4 and t < C.L(1) + 1.2:
            fill(c, '#ffffff', 0.18 * (1 - clamp((t - C.L(1) - 0.4) / 0.8)))
        vignette(c, 0.6)

    def Stats(c, t, st):
        fill(c, '#07080b')
        text(c, 'AFTER A KIDNAPPING', 700, 170, 56, 'anton', '#ffffff', clamp(st / 0.4))
        for i, (lab, v, t0) in enumerate((('PTSD', 45.9, C.L(2)), ('MAJOR DEPRESSION', 37.5, C.L(3)))):
            k = eout(clamp((t - t0 - 0.3) / 1.2))
            y = 340 + i * 230
            text(c, lab, 200, y - 20, 44, 'black', DIM, clamp(k * 3), align='left')
            rrect(c, 200, y, 1160, y + 90, 16, P('#ffffff', 0.08))
            rrect(c, 200, y, 200 + 960 * v / 100 * k, y + 90, 16, P(RED if i == 0 else '#c98a5a'))
            text(c, '%.0f%%' % (v * k), 220 + 960 * v / 100 * k, y + 72, 64, 'anton', '#ffffff', clamp(k * 3), align='left')
        label_src(c, 'SOURCE: FAVARO ET AL., PSYCHOLOGICAL MEDICINE 2000 (24 KIDNAP SURVIVORS, LIFETIME RATES)', y=860, x=700)

    def Heal(c, t, st):
        if t < C.L(5):
            vgrad(c, ['#2a2620', '#1a1712'])
            c.drawRect(skia.Rect(0, 760, W, H), P('#16130f'))
            c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 420, 900, [('#ffcf8a', 0.25), ('#000000', 0)])))
            rrect(c, 1280, 280, 1600, 560, 6, P('#3a4a5a'))
            c.save()
            cam(c, 960, 640, 1.0 + 0.02 * st)
            chair(c, 720, 714, 1.0)
            chair(c, 1220, 714, 1.0, flip=True)
            person(c, 720, 840, 300, pose=dict(POSE_SIT, rarm=60 + 15 * math.sin(st * 2), rarm2=100, larm=40, larm2=88))
            person(c, 1220, 840, 300, body='#7a8a7a', band=False, flip=True, pose=dict(POSE_SIT, rarm=40, rarm2=90))
            rrect(c, 920, 690, 1020, 760, 8, P('#4a6a3a'))
            for k in range(5):
                c.drawLine(970, 690, 940 + k * 15, 600 + (k % 2) * 20, P('#5a8a4a', stroke=8))
            c.restore()
            vignette(c, 0.6)
            return
        fill(c, '#0b0c10')
        for i in range(8):
            ph = (st * 0.9 + i * 0.37) % 1.0
            x = 200 + i * 200
            y = 300 + 300 * ph
            c.save()
            c.translate(x, y)
            c.rotate(-20 + 40 * random.Random(i).random() + ph * 60)
            rrect(c, -90, -110, 90, 110, 8, P('#d8d1bf', 0.9 * (1 - ph)))
            c.drawRect(skia.Rect(-90, -110, 90, -60), P('#a83a32', 0.9 * (1 - ph)))
            c.restore()
        text(c, 'LIFE KEPT GOING', 960, 540, 110, 'anton', '#ffffff', clamp(st / 0.4) * (1 - ss(C.E(5) - 0.6, C.E(5), t)), shadow=0.6)

    def Law(c, t, st):
        fill(c, '#07080b')
        if t < C.L(7):
            c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 900, [('#1a1c24', 0.9), ('#07080b', 0)])))
            k = eout(clamp(st / 0.8))
            for i in range(9):
                x = 300 + i * 165
                c.drawRect(skia.Rect(x - 12, 120, x + 12, 820), P('#3a3e48', k))
            c.drawRect(skia.Rect(260, 120, 1660, 150), P('#3a3e48', k))
            c.drawRect(skia.Rect(260, 790, 1660, 820), P('#3a3e48', k))
            rrect(c, 560, 360, 1360, 600, 20, P('#07080b', 0.92))
            text(c, '40-80 YEARS', 960, 500, 150, 'anton', RED, clamp(st / 0.5), shadow=0.4)
            text(c, 'THE SENTENCE FOR KIDNAPPING IN MEXICO', 960, 570, 34, 'black', '#ffffff', clamp(st / 0.5))
            label_src(c, 'SOURCE: GENERAL LAW ON KIDNAPPING, 2014 REFORM (EL FINANCIERO)', y=870)
        else:
            k = back((t - C.L(7)) / 0.4)
            c.save()
            c.translate(960, 460)
            c.scale(k, k)
            text(c, '?', 0, 120, 420, 'anton', RED, 1, shadow=0.5)
            c.restore()
            text(c, "IF THEY'RE EVER CAUGHT", 960, 760, 64, 'anton', '#ffffff', clamp((t - C.L(7)) / 0.4))

    def Odds(c, t, st):
        vgrad(c, ['#0d0f16', '#161924'])
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 480, 1000, [('#3a1416', 0.55), ('#3a1416', 0)])))
        mv = eio(clamp((t - C.L(9) + 0.5) / 0.6))
        ty = lerp(470, 150, mv)
        tsz = lerp(170, 80, mv)
        text(c, 'THE REAL ODDS', 960, ty, tsz, 'anton', '#ffffff', clamp(st / 0.4), shadow=0.5)
        if mv < 1:
            for i in range(3):
                y = lerp(600, 290, mv) + i * 90 * (1 - mv) + i * 170 * mv
                k = clamp((st - 0.2 - i * 0.15) / 0.3) * (1 - mv)
                rrect(c, 260, y - 10, 1660, y + 60, 18, P('#ffffff', 0.18 * k, stroke=3))
                text(c, '?', 300, y + 46, 50, 'anton', [('#e9e3d6'), ('#e9e3d6'), (RED)][i], k * 0.8, align='left')
        rows = [('MOST COME HOME', 'USUALLY AFTER A PAYMENT', '#e9e3d6', C.L(9)),
                ('USUALLY WITHIN A WEEK', '85% END IN UNDER 7 DAYS', '#e9e3d6', C.L(9) + C.ld[9] * 0.4),
                ('ESCAPES AND RESCUES', 'THE MOST DANGEROUS WAYS OUT', RED, C.L(10))]
        for i, (a_, b_, colr, t0) in enumerate(rows):
            k = pop(t, t0, 0.4)
            if k <= 0:
                continue
            y = 290 + i * 170
            c.save()
            c.translate(960, y)
            c.scale(k, k)
            rrect(c, -700, -10, 700, 130, 22, P('#11131a'))
            rrect(c, -700, -10, -680, 130, 8, P(colr))
            text(c, a_, -640, 66, 56, 'anton', colr, align='left')
            text(c, b_, -640, 112, 30, 'bold', DIM, align='left')
            c.restore()
        if t > C.L(10) + C.ld[10] * 0.55:
            k = clamp((t - C.L(10) - C.ld[10] * 0.55) / 0.5)
            text(c, 'ALMOST NOBODY COMES BACK THE SAME', 960, 840, 50, 'anton', '#ffffff', k)

    shots = [(0, A), (C.cut(2), Stats), (C.cut(4), Heal), (C.cut(6), Law), (C.cut(8), Odds)]
    return lambda c, t: run_shots(c, t, shots)


# ======================= CLOSE =======================
def scene_close(C):
    def A(c, t, st):
        fill(c, '#06070a')
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(960, 500, 1000, [('#1d1012', 0.7), ('#06070a', 0)])))
        text(c, 'WOULD YOU MAKE IT OUT?', 960, 190, 110, 'anton', '#ffffff', eout(st / 0.4), shadow=0.5)
        hi = int(st * 3) % 8
        title_tiles(c, t, st, TAGS, y=400, active=hi)
        if t > C.L(1):
            k = back((t - C.L(1)) / 0.35)
            c.save()
            c.translate(960, 700)
            c.scale(k, k)
            rrect(c, -330, -60, 330, 50, 30, P('#ffffff'))
            p = skia.Path()
            p.moveTo(-200, 40)
            p.lineTo(-240, 90)
            p.lineTo(-150, 45)
            c.drawPath(p, P('#ffffff'))
            text(c, 'COMMENT BELOW', 0, 14, 52, 'black', '#14161c')
            c.restore()

    def B(c, t, st):
        fill(c, '#05060a')
        # city block at night: rowhouses, one streetlight
        vgrad(c, ['#05060a', '#101320', '#1b1f2e'], [0, 0.6, 1], y1=760)
        rnd = random.Random(77)
        x = -20
        while x < W:
            w_ = rnd.uniform(160, 260)
            h_ = rnd.uniform(220, 360)
            c.drawRect(skia.Rect(x, 760 - h_, x + w_ - 8, 760), P('#0c0e15'))
            for wy in range(int(760 - h_ + 30), 730, 70):
                for wx in range(int(x + 24), int(x + w_ - 40), 60):
                    if rnd.random() < 0.4:
                        c.drawRect(skia.Rect(wx, wy, wx + 26, wy + 34), P('#e8c88a', rnd.uniform(0.35, 0.8)))
            x += w_
        c.drawRect(skia.Rect(0, 760, W, H), P('#0a0b0e'))
        c.drawLine(1800, 760, 1800, 640, P('#1a1c22', stroke=12))
        c.drawCircle(1800, 640, 16, P('#fff1c6'))
        c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(1800, 700, 600, [('#ffd98a', 0.18), ('#ffd98a', 0)])))
        fill(c, '#05060a', 0.55)
        text(c, 'NEXT TIME', 960, 230, 56, 'black', RED, eout(st / 0.4))
        text(c, 'WHAT IF YOU...', 960, 330, 72, 'anton', '#ffffff', eout(st / 0.5), shadow=0.5)
        text(c, 'GREW UP ON THE MOST', 960, 470, 120, 'anton', '#ffffff', eout((st - 0.15) / 0.5), shadow=0.5)
        text(c, 'DANGEROUS BLOCK IN AMERICA?', 960, 600, 120, 'anton', '#ffffff', eout((st - 0.25) / 0.5), shadow=0.5)
        k = back((st - 0.8) / 0.4)
        if k > 0:
            c.save()
            c.translate(960, 760)
            c.scale(k, k)
            rrect(c, -190, -50, 190, 50, 14, P(RED))
            text(c, 'SUBSCRIBE', 0, 18, 52, 'black', '#ffffff')
            c.restore()
        fill(c, '#000000', ss(C.dur - 0.9, C.dur, t))

    shots = [(0, A), (C.cut(2), B)]
    return lambda c, t: run_shots(c, t, shots)


BUILDERS = dict(open=scene_open, c1=scene_c1, c2=scene_c2, c3=scene_c3, c4=scene_c4, c5=scene_c5, c6=scene_c6,
                c7=scene_c7, c8=scene_c8, close=scene_close)
