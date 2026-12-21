"""stickkit.py: 2026 vibrant rigged stick-figure visual kit for What If It Was You.

Provides:
- Bright, high-contrast stylized backgrounds (ZERO empty dark voids!)
- Expressive rigged stick-figure protagonist with dynamic faces, poses, accessories, and power auras
- Dynamic props (cars, buildings, money stacks, clocks, giant weights, progress meters, speech bubbles)
- High-contrast escalation badges and full-frame 25%/50%/75% Auto-Thumbnail payoff hero scenes
"""
import math
import skia
import engine as E

# Vibrant 2026 high-contrast palette
INK = '#111827'
PAPER = '#FFFDF7'
SKY_TOP = '#2563EB'
SKY_BOT = '#93C5FD'
SUN_GOLD = '#FFD60A'
CORAL = '#FF3B30'
CYAN = '#00D4FF'
MINT = '#10B981'
VIOLET = '#7C3AED'
ORANGE = '#FF6B00'

THEMES = {
    'day':    (['#1D4ED8', '#60A5FA', '#DBEAFE'], '#22C55E', '#15803D', INK),
    'sunset': (['#7C2D12', '#F97316', '#FDE047'], '#334155', '#1E293B', INK),
    'city':   (['#0F172A', '#1E3A8A', '#38BDF8'], '#475569', '#1E293B', '#FFFFFF'),
    'lab':    (['#0E7490', '#06B6D4', '#CFFAFE'], '#E2E8F0', '#94A3B8', INK),
    'gold':   (['#B45309', '#F59E0B', '#FEF08A'], '#78350F', '#451A03', INK),
    'comic':  (['#DC2626', '#F97316', '#FACC15'], '#1E293B', '#0F172A', '#FFFFFF'),
    'space':  (['#0F172A', '#312E81', '#6D28D9'], '#1E1B4B', '#312E81', '#FFFFFF'),
    'mint':   (['#047857', '#10B981', '#A7F3D0'], '#065F46', '#064E3B', INK),
}


def radial_burst(c, cx, cy, t=0.0, col1='#FFD60A', col2='#FF6B00', rays=16, radius=1500, a=0.35):
    """Animated comic-book radial speed/power rays."""
    c.save()
    c.translate(cx, cy)
    c.rotate((t * 14.0) % 360.0)
    step = 360.0 / max(4, rays)
    for i in range(rays):
        ang1 = math.radians(i * step)
        ang2 = math.radians(i * step + step * 0.45)
        p = skia.Path()
        p.moveTo(0, 0)
        p.lineTo(math.cos(ang1) * radius, math.sin(ang1) * radius)
        p.lineTo(math.cos(ang2) * radius, math.sin(ang2) * radius)
        p.close()
        c.drawPath(p, E.P(col1 if i % 2 == 0 else col2, a))
    c.restore()


def sky_backdrop(c, t=0.0, theme='day', ground_y=820, w=E.W, h=E.H, burst=False):
    """Vibrant, animated, high-contrast background — guarantees zero empty dark voids."""
    stops, g_top, g_bot, _ = THEMES.get(theme, THEMES['day'])
    c.drawRect(skia.Rect(0, 0, w, h), E.P(shader=E.lin(0, 0, 0, h, stops)))

    if burst:
        radial_burst(c, w * 0.5, h * 0.45, t, col1='#FFFFFF', col2=SUN_GOLD, rays=18, radius=max(w, h), a=0.16)

    # Animated atmospheric elements per theme
    if theme in ('day', 'sunset', 'mint'):
        # Sun glow
        sx, sy = w * 0.82, h * 0.18
        c.drawCircle(sx, sy, 130, E.P(shader=E.rad(sx, sy, 130, [(SUN_GOLD, 0.55), (SUN_GOLD, 0.0)])))
        c.drawCircle(sx, sy, 52, E.P('#FFFBEB', 0.95))
        # Drifting stylized clouds
        for i in range(5):
            cx = ((i * 440 + t * (18 + i * 5)) % (w + 320)) - 160
            cy = h * (0.12 + (i % 3) * 0.11)
            E.cloud(c, cx, cy, 0.85 + (i % 2) * 0.35, a=0.78, color='#FFFFFF')
    elif theme == 'city':
        # Vibrant skyline silhouettes with glowing windows
        bw = 110
        for i in range(int(w / bw) + 2):
            bh = 180 + ((i * 97) % 280)
            bx = i * bw - 20
            by = ground_y - bh
            c.drawRect(skia.Rect(bx, by, bx + bw - 10, ground_y), E.P('#1E293B', 0.92))
            for wy in range(int(by + 24), int(ground_y - 24), 34):
                for wx in range(int(bx + 16), int(bx + bw - 28), 26):
                    lit = ((i * 13 + wy + wx) % 5) != 0
                    if lit:
                        c.drawRect(skia.Rect(wx, wy, wx + 14, wy + 18), E.P(SUN_GOLD if (wx + wy) % 3 == 0 else '#7DD3FC', 0.82))
    elif theme == 'lab':
        # Clean blueprint/science grid
        grid_p = E.P('#FFFFFF', 0.18, stroke=2)
        step = 72
        off = (t * 16) % step
        for gx in range(-step, int(w) + step, step):
            c.drawLine(gx + off, 0, gx + off, ground_y, grid_p)
        for gy in range(0, int(ground_y), step):
            c.drawLine(0, gy, w, gy, grid_p)
    elif theme == 'space':
        E.twinkles(c, t, n=36, seed=11, a=0.95, region=(0, 0, w, ground_y))
        # Big glowing horizon planet
        c.drawCircle(w * 0.78, h * 0.24, 110, E.P(shader=E.rad(w * 0.75, h * 0.21, 130, ['#38BDF8', '#1D4ED8', '#0F172A'])))
    else:
        radial_burst(c, w * 0.5, h * 0.45, t, col1='#FFFFFF', col2='#FEF08A', rays=16, radius=max(w, h), a=0.18)

    # Stylized ground plane with crisp horizon line
    if ground_y < h:
        c.drawRect(skia.Rect(0, ground_y, w, h), E.P(shader=E.lin(0, ground_y, 0, h, [g_top, g_bot])))
        c.drawLine(0, ground_y, w, ground_y, E.P(INK, 0.85, stroke=6))
        # Subtle speed/perspective stripes on ground
        stripe_p = E.P('#FFFFFF', 0.16, stroke=4)
        for i in range(6):
            gx = ((i * 360 - t * 40) % (w + 200)) - 100
            c.drawLine(gx, ground_y + 28, gx + 120, ground_y + 28, stripe_p)


def stick_pose(name='idle', t=0.0):
    """Returns joint angles (degrees) for expressive rigged stick-figure poses."""
    b = math.sin(t * 4.5)
    fast = math.sin(t * 11.0)
    if name == 'run':
        return dict(larm=-55 * fast, larm2=-55 * fast - 40, rarm=55 * fast, rarm2=55 * fast - 40,
                    lleg=48 * fast, lleg2=48 * fast + 35, rleg=-48 * fast, rleg2=-48 * fast + 35, lean=14)
    if name == 'walk':
        s = math.sin(t * 5.2)
        return dict(larm=-26 * s, larm2=-26 * s - 12, rarm=26 * s, rarm2=26 * s - 12,
                    lleg=28 * s, lleg2=28 * s + 10, rleg=-28 * s, rleg2=-28 * s + 10, lean=4)
    if name == 'flex':
        p = 6 * math.sin(t * 6.0)
        return dict(larm=-105 - p, larm2=-25 - p, rarm=105 + p, rarm2=25 + p,
                    lleg=-16, lleg2=-10, rleg=16, rleg2=10, lean=0)
    if name == 'lift':
        p = 5 * math.sin(t * 5.0)
        return dict(larm=-125 - p, larm2=-168, rarm=125 + p, rarm2=168,
                    lleg=-22, lleg2=-8, rleg=22, rleg2=8, lean=0)
    if name == 'panic':
        w = 14 * math.sin(t * 16.0)
        return dict(larm=-145 + w, larm2=-165 - w, rarm=145 - w, rarm2=165 + w,
                    lleg=-20 + w * 0.4, lleg2=-12, rleg=20 - w * 0.4, rleg2=12, lean=-6)
    if name == 'celebrate':
        w = 10 * math.sin(t * 9.0)
        return dict(larm=-150 + w, larm2=-165 + w, rarm=150 - w, rarm2=165 - w,
                    lleg=-18, lleg2=-12, rleg=18, rleg2=12, lean=0)
    if name == 'fly':
        return dict(larm=-140 + 6 * b, larm2=-155, rarm=145 - 6 * b, rarm2=160,
                    lleg=-18 + 5 * b, lleg2=-28, rleg=10 - 5 * b, rleg2=-10, lean=32)
    if name == 'point':
        return dict(larm=-18 + 4 * b, larm2=-10, rarm=95 + 5 * b, rarm2=92,
                    lleg=-10, lleg2=-6, rleg=14, rleg2=10, lean=6)
    if name == 'think':
        return dict(larm=-22, larm2=-15, rarm=40, rarm2=-135,
                    lleg=-10, lleg2=-8, rleg=10, rleg2=8, lean=-2)
    if name == 'fall':
        w = 18 * math.sin(t * 14.0)
        return dict(larm=-120 + w, larm2=-90, rarm=120 - w, rarm2=90,
                    lleg=-40, lleg2=-15, rleg=45, rleg2=20, lean=-25)
    # idle
    return dict(larm=-18 + 5 * b, larm2=-10 + 4 * b, rarm=18 - 5 * b, rarm2=10 - 4 * b,
                lleg=-10, lleg2=-8, rleg=10, rleg2=8, lean=2 * b)


def _seg(c, x0, y0, ang1, l1, ang2, l2, w, col, outline=None):
    a1 = math.radians(ang1)
    x1, y1 = x0 + math.sin(a1) * l1, y0 + math.cos(a1) * l1
    a2 = math.radians(ang2)
    x2, y2 = x1 + math.sin(a2) * l2, y1 + math.cos(a2) * l2
    if outline:
        op = E.P(outline, stroke=w + 8, cap='round')
        c.drawLine(x0, y0, x1, y1, op)
        c.drawLine(x1, y1, x2, y2, op)
    p = E.P(col, stroke=w, cap='round')
    c.drawLine(x0, y0, x1, y1, p)
    c.drawLine(x1, y1, x2, y2, p)
    return (x2, y2)


def stickman(c, x, y, h=320, pose='idle', t=0.0, expression='normal', color=INK,
             head_fill='#FFFFFF', outline=None, accessory=None, aura=None, flip=False):
    """Draw an expressive rigged stick-figure protagonist with feet planted at (x, y).

    pose: string name ('idle','run','walk','flex','lift','panic','celebrate','fly','point','think','fall') or dict
    expression: 'normal','shocked','smug','panic','determined','rich','hero','dizzy'
    accessory: None | 'cape' | 'crown' | 'headband' | 'sunglasses'
    aura: None | color hex string (e.g. '#FFD60A' or '#00D4FF')
    """
    p = stick_pose(pose, t) if isinstance(pose, str) else dict(pose)
    lean = p.get('lean', 0)
    sc = h / 320.0
    lw = max(8.0, 14.0 * sc)

    c.save()
    c.translate(x, y)
    if flip:
        c.scale(-1, 1)

    # Ground shadow
    c.drawOval(skia.Rect(-52 * sc, -10 * sc, 52 * sc, 12 * sc), E.P('#000000', 0.22))

    # Optional animated power aura behind character
    if aura:
        pulse = 1.0 + 0.08 * math.sin(t * 9.0)
        c.drawCircle(0, -165 * sc, 145 * sc * pulse, E.P(shader=E.rad(0, -165 * sc, 145 * sc * pulse, [(aura, 0.52), (aura, 0.0)])))
        for k in range(3):
            r = (95 + k * 24 + (t * 45) % 24) * sc
            c.drawCircle(0, -165 * sc, r, E.P(aura, max(0.0, 0.45 - k * 0.14), stroke=4 * sc))

    # Optional waving hero cape behind torso
    hip_y = -118 * sc
    sh_x = math.sin(math.radians(lean)) * 96 * sc
    sh_y = hip_y - math.cos(math.radians(lean)) * 96 * sc
    if accessory == 'cape':
        wave = 18 * sc * math.sin(t * 8.0)
        cp = skia.Path()
        cp.moveTo(sh_x, sh_y)
        cp.lineTo(sh_x - 95 * sc, hip_y + 40 * sc + wave)
        cp.lineTo(sh_x - 40 * sc, hip_y + 68 * sc - wave * 0.5)
        cp.lineTo(sh_x + 12 * sc, sh_y + 18 * sc)
        cp.close()
        c.drawPath(cp, E.P(CORAL, 0.95))
        c.drawPath(cp, E.P(INK, 0.9, stroke=4 * sc))

    # Legs
    _seg(c, -6 * sc, hip_y, p['lleg'], 60 * sc, p['lleg2'], 58 * sc, lw, color, outline)
    _seg(c, 6 * sc, hip_y, p['rleg'], 60 * sc, p['rleg2'], 58 * sc, lw, color, outline)

    # Torso
    if outline:
        c.drawLine(0, hip_y, sh_x, sh_y, E.P(outline, stroke=lw + 10, cap='round'))
    c.drawLine(0, hip_y, sh_x, sh_y, E.P(color, stroke=lw + 2, cap='round'))

    # Arms
    lhand = _seg(c, sh_x, sh_y + 6 * sc, p['larm'], 52 * sc, p['larm2'], 50 * sc, lw * 0.92, color, outline)
    rhand = _seg(c, sh_x, sh_y + 6 * sc, p['rarm'], 52 * sc, p['rarm2'], 50 * sc, lw * 0.92, color, outline)

    # Head
    hr = 46 * sc
    hx, hy = sh_x + math.sin(math.radians(lean)) * (hr + 12 * sc), sh_y - hr - 8 * sc
    c.drawCircle(hx, hy, hr, E.P(head_fill))
    c.drawCircle(hx, hy, hr, E.P(color, stroke=max(6.0, 9.0 * sc)))

    # Expressive face!
    ex1, ex2, ey = hx - 13 * sc, hx + 15 * sc, hy - 5 * sc
    if expression == 'shocked' or expression == 'panic':
        c.drawCircle(ex1, ey, 9 * sc, E.P('#FFFFFF'))
        c.drawCircle(ex2, ey, 9 * sc, E.P('#FFFFFF'))
        c.drawCircle(ex1, ey, 9 * sc, E.P(INK, stroke=3 * sc))
        c.drawCircle(ex2, ey, 9 * sc, E.P(INK, stroke=3 * sc))
        c.drawCircle(ex1, ey, 3.5 * sc, E.P(INK))
        c.drawCircle(ex2, ey, 3.5 * sc, E.P(INK))
        c.drawOval(skia.Rect(hx - 11 * sc, hy + 8 * sc, hx + 13 * sc, hy + 28 * sc), E.P(INK))
        if expression == 'panic':
            # Sweat drop
            sd = skia.Path()
            sd.moveTo(hx + hr + 8 * sc, hy - 22 * sc)
            sd.lineTo(hx + hr + 16 * sc, hy - 4 * sc)
            sd.lineTo(hx + hr + 2 * sc, hy - 4 * sc)
            sd.close()
            c.drawPath(sd, E.P(CYAN))
    elif expression == 'hero' or expression == 'determined':
        eye_col = CYAN if expression == 'hero' else INK
        c.drawCircle(ex1, ey, 5.5 * sc, E.P(eye_col))
        c.drawCircle(ex2, ey, 5.5 * sc, E.P(eye_col))
        # Determined angled brows
        c.drawLine(ex1 - 10 * sc, ey - 12 * sc, ex1 + 8 * sc, ey - 6 * sc, E.P(INK, stroke=4.5 * sc, cap='round'))
        c.drawLine(ex2 + 10 * sc, ey - 12 * sc, ex2 - 8 * sc, ey - 6 * sc, E.P(INK, stroke=4.5 * sc, cap='round'))
        # Confident grin
        mp = skia.Path()
        mp.moveTo(hx - 14 * sc, hy + 12 * sc)
        mp.quadTo(hx + 2 * sc, hy + 26 * sc, hx + 18 * sc, hy + 10 * sc)
        c.drawPath(mp, E.P(INK, stroke=4.5 * sc, cap='round'))
    elif expression == 'smug':
        c.drawCircle(ex1, ey, 4.5 * sc, E.P(INK))
        c.drawCircle(ex2, ey, 4.5 * sc, E.P(INK))
        c.drawLine(ex1 - 9 * sc, ey - 10 * sc, ex1 + 8 * sc, ey - 10 * sc, E.P(INK, stroke=3.5 * sc))
        c.drawLine(ex2 - 8 * sc, ey - 13 * sc, ex2 + 9 * sc, ey - 9 * sc, E.P(INK, stroke=3.5 * sc))
        mp = skia.Path()
        mp.moveTo(hx - 10 * sc, hy + 14 * sc)
        mp.quadTo(hx + 6 * sc, hy + 20 * sc, hx + 18 * sc, hy + 8 * sc)
        c.drawPath(mp, E.P(INK, stroke=4 * sc, cap='round'))
    elif expression == 'rich':
        E.text(c, '$', ex1, ey + 9 * sc, 24 * sc, 'anton', '#16A34A')
        E.text(c, '$', ex2, ey + 9 * sc, 24 * sc, 'anton', '#16A34A')
        mp = skia.Path()
        mp.moveTo(hx - 15 * sc, hy + 10 * sc)
        mp.quadTo(hx + 1 * sc, hy + 28 * sc, hx + 17 * sc, hy + 10 * sc)
        c.drawPath(mp, E.P(INK, stroke=4.5 * sc, cap='round'))
    else:
        c.drawCircle(ex1, ey, 5 * sc, E.P(INK))
        c.drawCircle(ex2, ey, 5 * sc, E.P(INK))
        mp = skia.Path()
        mp.moveTo(hx - 12 * sc, hy + 12 * sc)
        mp.quadTo(hx + 1 * sc, hy + 22 * sc, hx + 14 * sc, hy + 12 * sc)
        c.drawPath(mp, E.P(INK, stroke=4 * sc, cap='round'))

    # Accessories
    if accessory == 'crown':
        cp = skia.Path()
        cy0 = hy - hr + 2 * sc
        cp.moveTo(hx - 26 * sc, cy0)
        cp.lineTo(hx - 30 * sc, cy0 - 30 * sc)
        cp.lineTo(hx - 10 * sc, cy0 - 14 * sc)
        cp.lineTo(hx, cy0 - 36 * sc)
        cp.lineTo(hx + 10 * sc, cy0 - 14 * sc)
        cp.lineTo(hx + 30 * sc, cy0 - 30 * sc)
        cp.lineTo(hx + 26 * sc, cy0)
        cp.close()
        c.drawPath(cp, E.P(SUN_GOLD))
        c.drawPath(cp, E.P(INK, stroke=4 * sc))
    elif accessory == 'headband':
        c.drawRect(skia.Rect(hx - hr + 2 * sc, hy - 22 * sc, hx + hr - 2 * sc, hy - 10 * sc), E.P(CORAL))
        wave = 10 * sc * math.sin(t * 10.0)
        c.drawLine(hx - hr, hy - 16 * sc, hx - hr - 34 * sc, hy - 8 * sc + wave, E.P(CORAL, stroke=7 * sc, cap='round'))
    elif accessory == 'sunglasses':
        E.rrect(c, ex1 - 15 * sc, ey - 10 * sc, ex1 + 12 * sc, ey + 10 * sc, 5 * sc, E.P(INK))
        E.rrect(c, ex2 - 12 * sc, ey - 10 * sc, ex2 + 15 * sc, ey + 10 * sc, 5 * sc, E.P(INK))
        c.drawLine(ex1 + 10 * sc, ey - 2 * sc, ex2 - 10 * sc, ey - 2 * sc, E.P(INK, stroke=4 * sc))

    c.restore()
    return (x + lhand[0], y + lhand[1]), (x + rhand[0], y + rhand[1])


# ---------- Dynamic Stylized Props ----------

def prop_car(c, x, y, s=1.0, color=CORAL, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    # Body
    E.rrect(c, -135, -52, 135, 16, 18, E.P(color))
    E.rrect(c, -135, -52, 135, 16, 18, E.P(INK, stroke=6))
    # Roof
    rp = skia.Path()
    rp.moveTo(-82, -52); rp.lineTo(-52, -104); rp.lineTo(54, -104); rp.lineTo(86, -52); rp.close()
    c.drawPath(rp, E.P(color))
    c.drawPath(rp, E.P(INK, stroke=6))
    # Windows
    wp = skia.Path()
    wp.moveTo(-66, -56); wp.lineTo(-44, -92); wp.lineTo(44, -92); wp.lineTo(68, -56); wp.close()
    c.drawPath(wp, E.P('#BAE6FD'))
    c.drawPath(wp, E.P(INK, stroke=4))
    # Wheels
    for wx in (-78, 78):
        c.drawCircle(wx, 18, 28, E.P('#1F2937'))
        c.drawCircle(wx, 18, 28, E.P(INK, stroke=5))
        c.drawCircle(wx, 18, 12, E.P('#E5E7EB'))
    # Headlight
    E.rrect(c, 118, -36, 136, -16, 6, E.P(SUN_GOLD))
    c.restore()


def prop_money_stack(c, x, y, count=5, s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for i in range(count):
        yy = -i * 22
        E.rrect(c, -70, yy - 24, 70, yy + 10, 8, E.P('#22C55E'))
        E.rrect(c, -70, yy - 24, 70, yy + 10, 8, E.P(INK, stroke=4))
        c.drawRect(skia.Rect(-14, yy - 24, 14, yy + 10), E.P(SUN_GOLD))
        E.text(c, '$', 0, yy + 2, 24, 'anton', INK)
    c.restore()


def prop_clock(c, x, y, r=90, t=0.0, frozen=False):
    c.save()
    c.translate(x, y)
    c.drawCircle(0, 0, r + 8, E.P(CYAN if frozen else INK))
    c.drawCircle(0, 0, r, E.P('#E0F2FE' if frozen else '#FFFFFF'))
    c.drawCircle(0, 0, r, E.P(INK, stroke=6))
    for i in range(12):
        ang = math.radians(i * 30)
        c.drawLine(math.sin(ang) * r * 0.78, -math.cos(ang) * r * 0.78,
                   math.sin(ang) * r * 0.9, -math.cos(ang) * r * 0.9, E.P(INK, stroke=4))
    a_min = 0.8 if frozen else t * 2.4
    a_hr = -0.5 if frozen else t * 0.25
    c.drawLine(0, 0, math.sin(a_min) * r * 0.68, -math.cos(a_min) * r * 0.68, E.P(CORAL, stroke=7, cap='round'))
    c.drawLine(0, 0, math.sin(a_hr) * r * 0.45, -math.cos(a_hr) * r * 0.45, E.P(INK, stroke=9, cap='round'))
    c.drawCircle(0, 0, 8, E.P(INK))
    c.restore()


def _safe_weight_label(headline, badge=''):
    """Pick a short, never-clipped-mid-word label for prop_weight (e.g. '100X', '10 TON', 'DAY 7')."""
    import re
    for src in (headline, badge):
        txt = str(src or '').upper().strip()
        m = re.search(r'\b\d[\d,\.]*\s*(?:X|TONS?|TON|KG|LB|LBS|MPH|M|K|B)\b', txt)
        if m and len(m.group(0)) <= 9:
            return m.group(0).strip()
    b = str(badge or '').upper().strip()
    if b and len(b) <= 8:
        return b
    words = [w.strip('.,!?:;-') for w in str(headline or '').upper().split() if w.strip('.,!?:;-')]
    if words:
        if len(words) >= 2 and len(words[0] + ' ' + words[1]) <= 8:
            return words[0] + ' ' + words[1]
        for w in words:
            if len(w) <= 8:
                return w
    return '100X'


def _short_headline(headline, max_words=4):
    """Keep payoff headline to 2-4 bold uppercase words, never cutting a word in half."""
    words = [w for w in str(headline or 'WHAT IF').upper().split() if w]
    if not words:
        return 'WHAT IF'
    return ' '.join(words[:max_words])


def prop_weight(c, x, y, label='100 TON', s=1.0):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    # Handle
    c.drawArc(skia.Rect(-38, -116, 38, -50), 180, 180, False, E.P('#374151', stroke=14, cap='round'))
    # Trapezoid body
    p = skia.Path()
    p.moveTo(-64, -76); p.lineTo(64, -76); p.lineTo(94, 30); p.lineTo(-94, 30); p.close()
    c.drawPath(p, E.P('#1F2937'))
    c.drawPath(p, E.P(INK, stroke=6))
    txt = str(label or '100X').upper().strip()
    sz = 36
    while E.tw(txt, sz, 'anton') > 122 and sz > 18:
        sz -= 2
    E.text(c, txt, 0, -6, sz, 'anton', SUN_GOLD, stroke=4, stroke_col=INK)
    c.restore()


def prop_meter(c, x, y, w=360, label='POWER LEVEL', val_text='1,000X', frac=0.8, color=CORAL):
    h = 74
    E.rrect(c, x, y, x + w, y + h, 18, E.P('#0F172A', 0.92))
    E.rrect(c, x, y, x + w, y + h, 18, E.P('#FFFFFF', 0.9, stroke=4))
    E.text(c, label, x + 20, y + 28, 22, 'black', '#CBD5E1', align='left')
    E.text(c, val_text, x + w - 20, y + 32, 30, 'anton', SUN_GOLD, align='right')
    # Progress bar
    bx0, by0, bx1, by1 = x + 18, y + 42, x + w - 18, y + 60
    E.rrect(c, bx0, by0, bx1, by1, 8, E.P('#334155'))
    fw = max(14, (bx1 - bx0) * E.clamp(frac))
    E.rrect(c, bx0, by0, bx0 + fw, by1, 8, E.P(color))


def prop_speech_bubble(c, x, y, msg, max_w=360):
    lines = E.wrap(msg, 30, max_w - 40, 'black')
    bw = min(max_w, max(E.tw(ln, 30, 'black') for ln in lines) + 48)
    bh = len(lines) * 38 + 30
    E.rrect(c, x, y, x + bw, y + bh, 20, E.P('#FFFFFF'))
    E.rrect(c, x, y, x + bw, y + bh, 20, E.P(INK, stroke=5))
    for i, ln in enumerate(lines):
        E.text(c, ln, x + bw / 2, y + 42 + i * 38, 30, 'black', INK)


def escalation_badge(c, tag, value, x=56, y=54, color=CORAL, t=0.0):
    """Bold, crisp level/day/multiplier badge in top-left."""
    pulse = 1.0 + 0.03 * math.sin(t * 5.0)
    c.save()
    c.translate(x, y)
    c.scale(pulse, pulse)
    w1 = E.tw(tag, 34, 'anton') + 36
    w2 = E.tw(value, 38, 'anton') + 40
    E.rrect(c, 0, 0, w1 + w2, 66, 16, E.P('#0F172A', 0.94))
    E.rrect(c, 0, 0, w1, 66, 16, E.P(color))
    E.rrect(c, 0, 0, w1 + w2, 66, 16, E.P('#FFFFFF', 0.95, stroke=4))
    E.text(c, tag, w1 / 2, 46, 34, 'anton', '#FFFFFF')
    E.text(c, value, w1 + w2 / 2, 47, 38, 'anton', SUN_GOLD)
    c.restore()


def draw_payoff_hero(c, t, badge='DAY 30', headline='1,000X STRONGER', theme='gold',
                     pose='lift', expression='hero', prop='car', w=E.W, h=E.H, show_text=True):
    """Engineered high-contrast full-frame visual payoff scene.

    Used at 25%/50%/75% of the long-form video so YouTube's auto-thumbnail picker ALWAYS grabs
    a bright, bold, clickable stick-figure hero frame (never a blank dark title card).
    Hero is >= 45% frame height, props never cover the hero's face, and headline stays 2-4 words
    strictly clear of YouTube's bottom-right timestamp corner.
    """
    sky_backdrop(c, t, theme=theme, ground_y=int(h * 0.80), w=w, h=h, burst=True)
    radial_burst(c, w * 0.42, h * 0.46, t, col1='#FFFFFF', col2=SUN_GOLD, rays=20, radius=max(w, h), a=0.22)

    gy = h * 0.80
    bob = 8 * math.sin(t * 5.0)
    sc_w = w / 1920.0

    # Place hero left-of-center when paired with a big side prop so the prop NEVER covers the face!
    hero_x = w * 0.50 if prop == 'money' else w * 0.36
    hero_h = int(h * 0.47)  # >= 45% frame height for crisp mobile thumbnail readability

    stickman(c, hero_x, gy, h=hero_h, pose=pose, t=t, expression=expression,
             color=INK, head_fill='#FFFFFF', accessory='cape', aura=SUN_GOLD)

    # Dramatic prop positioned cleanly BESIDE hero (never overlapping head/face)
    if prop == 'car':
        prop_car(c, w * 0.70, gy - h * 0.25 + bob, s=1.55 * sc_w, color=CORAL, rot=-8 + 3 * math.sin(t * 4))
    elif prop == 'weight':
        w_lbl = _safe_weight_label(headline, badge)
        prop_weight(c, w * 0.70, gy - h * 0.14 + bob * 0.6, label=w_lbl, s=1.75 * sc_w)
    elif prop == 'money':
        prop_money_stack(c, w * 0.22, gy, count=7, s=1.40 * sc_w)
        prop_money_stack(c, w * 0.78, gy, count=7, s=1.40 * sc_w)
    elif prop == 'clock':
        prop_clock(c, w * 0.70, gy - h * 0.30 + bob, r=120 * sc_w, t=t, frozen=True)

    if not show_text:
        return

    # Bold high-contrast top-left badge
    bsz = int(56 * sc_w)
    btxt = str(badge or 'DAY 30').upper().strip()
    bw = E.tw(btxt, bsz, 'anton') + 60
    bx = w * 0.045
    by = h * 0.055
    E.rrect(c, bx, by, bx + bw, by + bsz * 1.42, 18, E.P(CORAL))
    E.rrect(c, bx, by, bx + bw, by + bsz * 1.42, 18, E.P('#FFFFFF', stroke=5))
    E.text(c, btxt, bx + bw / 2, by + bsz * 1.10, bsz, 'anton', '#FFFFFF')

    # 2-4 bold uppercase words, left-aligned and strictly clear of bottom-right timestamp corner (x <= 0.73*w)
    short_hl = _short_headline(headline, max_words=4)
    hsz = int(116 * sc_w)
    max_hl_w = w * 0.68
    while E.tw(short_hl, hsz, 'anton') > max_hl_w and hsz > 48:
        hsz -= 6
    E.text(c, short_hl, w * 0.045, h * 0.935, hsz, 'anton', SUN_GOLD, align='left', stroke=14, stroke_col=INK)
