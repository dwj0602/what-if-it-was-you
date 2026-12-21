# FILE: scenes.py
import math
import skia
from engine import *
from scenekit import *

def scene_intro(C):
    def shot_payoff(c, t, st):
        zoom = 1.0 + 0.12 * eout(min(1.0, st / 1.5))
        sx, sy = shake(t, 5.0 * (1.0 - clamp(st / 1.0)), seed=2)
        c.save()
        cam(c, 960, 540, zoom, sx, sy)
        sky_backdrop(c, t, theme='gold', ground_y=810, burst=True)
        radial_burst(c, 960, 480, t, col1='#FFFFFF', col2=SUN_GOLD, rays=16, radius=1200, a=0.3)
        stickman(c, 740, 810, h=420, pose='lift', t=t, expression='hero', accessory='headband', aura=SUN_GOLD)
        prop_car(c, 1260, 520 + 15 * math.sin(t * 6.0), s=1.4, color=CORAL, rot=-10 + 5 * math.sin(t * 5.0))
        escalation_badge(c, 'DAY 30', 'FROZEN', x=1380, y=54, color=CORAL, t=t)
        c.restore()

    def shot_rewind(c, t, st):
        p = clamp(st / 1.0)
        c.save()
        cam(c, 960, 540, 1.05 - 0.05 * eout(p))
        sky_backdrop(c, t, theme='day', ground_y=820, burst=False)
        stickman(c, 860 - 60 * p, 820, h=360, pose='run', t=t, expression='shocked', accessory='headband', aura=CYAN)
        prop_clock(c, 1340, 420, r=100, t=-t * 5.0, frozen=False)
        c.restore()

    shots = [(0.0, shot_payoff), (C.cut(1), shot_rewind)]
    return lambda c, t: run_shots(c, t, shots, xf=0.2)

def scene_c1(C):
    poses = ['idle', 'flex', 'lift', 'run', 'celebrate', 'panic']
    exprs = ['normal', 'determined', 'hero', 'shocked', 'smug', 'panic']
    themes = ['day', 'comic', 'city', 'gold', 'sunset', 'mint']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        zoom = 1.0 + 0.08 * eout(p_line)
        ox = 30 * math.sin(li * 1.5 + t * 0.6)
        c.save()
        cam(c, 960, 540, zoom, ox, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=(li % 2 == 1))

        hx = 680 + 160 * eio(p_line) * (1 if li % 2 == 0 else -1)
        stickman(c, hx, 820, h=380, pose=pose, t=t, expression=expr,
                 accessory='headband' if li >= 2 else None,
                 aura=SUN_GOLD if li % 2 == 1 else CYAN)

        ps = 1.1 + 0.2 * eout(p_line)
        if li % 3 == 0:
            prop_weight(c, 1320, 740 - 25 * math.sin(t * 4.0), label='LUNG %d%%' % (10 * (li + 1)), s=ps)
        elif li % 3 == 1:
            prop_clock(c, 1320, 440, r=90 * ps, t=t, frozen=(li % 2 == 0))
        else:
            prop_car(c, 1320, 620 + 12 * math.sin(t * 5.0), s=ps, color=CORAL, rot=-6 * eout(p_line))

        frac = clamp((li + p_line) / max(1, len(C.ls)))
        prop_meter(c, 1460, 56, w=380, label='MINUTE 1', val_text='%d%%' % int(frac * 100), frac=frac, color=CORAL)
        c.restore()

    return draw

def scene_c2(C):
    poses = ['run', 'lift', 'flex', 'idle', 'celebrate', 'panic']
    exprs = ['determined', 'hero', 'smug', 'normal', 'hero', 'shocked']
    themes = ['sunset', 'mint', 'comic', 'day', 'gold', 'city']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        zoom = 1.0 + 0.07 * eout(p_line)
        c.save()
        cam(c, 960, 540, zoom, 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=(li % 2 == 0))

        hx = 700 + 140 * math.sin(li + t * 0.5)
        stickman(c, hx, 820, h=380, pose=pose, t=t, expression=expr,
                 accessory='headband', aura=CYAN if li % 2 == 0 else SUN_GOLD)

        prop_clock(c, 1320, 480, r=100, t=t * 1.5, frozen=False)
        frac = clamp((li + p_line) / max(1, len(C.ls)))
        prop_meter(c, 1460, 56, w=380, label='DAY 3', val_text='%d%%' % int(frac * 100), frac=frac, color=CYAN)
        c.restore()

    return draw

def scene_c3(C):
    poses = ['flex', 'celebrate', 'run', 'idle', 'hero', 'lift']
    exprs = ['hero', 'smug', 'determined', 'normal', 'hero', 'determined']
    themes = ['gold', 'day', 'sunset', 'comic', 'mint', 'city']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        zoom = 1.0 + 0.08 * eout(p_line)
        c.save()
        cam(c, 960, 540, zoom, 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=True)

        hx = 650 + 200 * eio(p_line)
        stickman(c, hx, 820, h=390, pose=pose, t=t, expression=expr,
                 accessory='cape', aura=SUN_GOLD)

        prop_weight(c, 1320, 680, label='WEEK 2', s=1.2)
        frac = clamp((li + p_line) / max(1, len(C.ls)))
        prop_meter(c, 1460, 56, w=380, label='SPEED', val_text='Mach 1', frac=frac, color=SUN_GOLD)
        c.restore()

    return draw

def scene_c4(C):
    poses = ['panic', 'idle', 'shocked', 'run', 'flex', 'lift']
    exprs = ['shocked', 'normal', 'panic', 'determined', 'smug', 'hero']
    themes = ['city', 'comic', 'sunset', 'day', 'mint', 'gold']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        zoom = 1.0 + 0.09 * eout(p_line)
        c.save()
        cam(c, 960, 540, zoom, 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=False)

        stickman(c, 720, 820, h=380, pose=pose, t=t, expression=expr,
                 accessory='headband', aura=CORAL)

        prop_car(c, 1300, 550, s=1.3, color=CORAL, rot=10 * math.sin(t * 3.0))
        frac = clamp((li + p_line) / max(1, len(C.ls)))
        prop_meter(c, 1460, 56, w=380, label='MONTH 1', val_text='VACUUM', frac=frac, color=CORAL)
        c.restore()

    return draw

def scene_c5(C):
    poses = ['run', 'lift', 'celebrate', 'hero', 'flex', 'idle']
    exprs = ['hero', 'determined', 'smug', 'hero', 'determined', 'normal']
    themes = ['mint', 'gold', 'day', 'sunset', 'comic', 'city']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        zoom = 1.0 + 0.08 * eout(p_line)
        c.save()
        cam(c, 960, 540, zoom, 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=True)

        stickman(c, 680, 820, h=400, pose=pose, t=t, expression=expr,
                 accessory='cape', aura=SUN_GOLD)

        prop_car(c, 1300, 600, s=1.4, color=CYAN, rot=0.0)
        frac = clamp((li + p_line) / max(1, len(C.ls)))
        prop_meter(c, 1460, 56, w=380, label='MONTH 6', val_text='RESCUE', frac=frac, color=MINT)
        c.restore()

    return draw

def scene_c6(C):
    poses = ['idle', 'panic', 'shocked', 'run', 'flex', 'lift']
    exprs = ['normal', 'shocked', 'panic', 'determined', 'smug', 'hero']
    themes = ['sunset', 'city', 'comic', 'day', 'mint', 'gold']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        zoom = 1.0 + 0.08 * eout(p_line)
        c.save()
        cam(c, 960, 540, zoom, 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=False)

        stickman(c, 700, 820, h=380, pose=pose, t=t, expression=expr,
                 accessory='headband', aura=CYAN)

        prop_clock(c, 1320, 450, r=105, t=-t * 8.0, frozen=False)
        frac = clamp((li + p_line) / max(1, len(C.ls)))
        prop_meter(c, 1460, 56, w=380, label='YEAR 1', val_text='PARADOX', frac=frac, color=CYAN)
        c.restore()

    return draw

def scene_c7(C):
    poses = ['hero', 'lift', 'flex', 'celebrate', 'run', 'panic']
    exprs = ['hero', 'determined', 'smug', 'hero', 'determined', 'shocked']
    themes = ['gold', 'sunset', 'mint', 'comic', 'day', 'city']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        zoom = 1.0 + 0.1 * eout(p_line)
        c.save()
        cam(c, 960, 540, zoom, 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=True)

        radial_burst(c, 960, 540, t, col1='#FFFFFF', col2=SUN_GOLD, rays=16, radius=1200, a=0.25)
        stickman(c, 680, 820, h=410, pose=pose, t=t, expression=expr,
                 accessory='cape', aura=SUN_GOLD)

        prop_weight(c, 1320, 680, label='FINAL BREATH', s=1.3)
        frac = clamp((li + p_line) / max(1, len(C.ls)))
        prop_meter(c, 1460, 56, w=380, label='STAKES', val_text='MAX', frac=frac, color=CORAL)
        c.restore()

    return draw

def scene_door(C):
    def draw(c, t):
        sky_backdrop(c, t, theme='comic', ground_y=840, burst=True)
        pulse = 1.0 + 0.04 * math.sin(t * 6.0)
        rrect(c, 220, 220, 640, 820, 28, P('#1E3A8A', 0.96))
        rrect(c, 220, 220, 640, 820, 28, P(CYAN, 1.0, stroke=8))
        text(c, 'DOOR A', 430, 340, 72, 'anton', SUN_GOLD, stroke=8, stroke_col=INK)
        c.drawCircle(580, 540, 18, P(SUN_GOLD))

        rrect(c, 1280, 220, 1700, 820, 28, P('#7F1D1D', 0.96))
        rrect(c, 1280, 220, 1700, 820, 28, P(CORAL, 1.0, stroke=8))
        text(c, 'DOOR B', 1490, 340, 72, 'anton', SUN_GOLD, stroke=8, stroke_col=INK)
        c.drawCircle(1340, 540, 18, P(SUN_GOLD))

        stickman(c, 960, 840, h=340, pose='panic', t=t, expression='shocked', aura=SUN_GOLD)
        rem = max(0, int(math.ceil(10.0 * (1.0 - clamp(t / max(1.0, C.dur - 1.5))))))
        c.save()
        c.translate(960, 310)
        c.scale(pulse, pulse)
        c.drawCircle(0, 0, 92, P('#0F172A', 0.92))
        c.drawCircle(0, 0, 92, P(SUN_GOLD, 1.0, stroke=10))
        text(c, str(rem), 0, 34, 96, 'anton', '#FFFFFF')
        c.restore()
    return draw

def scene_outro(C):
    def draw(c, t):
        p = clamp(t / max(1.0, C.dur))
        c.save()
        cam(c, 960, 540, 1.0 + 0.08 * eout(p))
        sky_backdrop(c, t, theme='sunset', ground_y=820, burst=True)
        stickman(c, 680 + 180 * eout(p), 820, h=390, pose='celebrate', t=t, expression='hero', accessory='cape', aura=SUN_GOLD)
        rrect(c, 1020, 340, 1780, 620, 28, P('#0F172A', 0.92))
        rrect(c, 1020, 340, 1780, 620, 28, P(SUN_GOLD, 1.0, stroke=6))
        text(c, 'NEXT SCENARIO', 1400, 440, 56, 'anton', SUN_GOLD)
        text(c, 'WATCH NEXT ->', 1400, 545, 52, 'anton', '#FFFFFF')
        c.restore()
    return draw

BUILDERS = {
    'intro': scene_intro,
    'c1': scene_c1,
    'c2': scene_c2,
    'c3': scene_c3,
    'c4': scene_c4,
    'c5': scene_c5,
    'c6': scene_c6,
    'c7': scene_c7,
    'c8': scene_door,
    'outro': scene_outro
}
