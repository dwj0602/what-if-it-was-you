# FILE: scenes.py
import math
import skia
from engine import *
from scenekit import *

def scene_intro(C):
    """Frame 0 opens IMMEDIATELY on extreme action: Bus flicked into orbit."""
    def shot_payoff(c, t, st):
        zoom = 1.0 + 0.12 * eout(min(1.0, st / 1.5))
        sx, sy = shake(t, 5.0 * (1.0 - clamp(st / 1.0)), seed=2)
        c.save()
        cam(c, 960, 540, zoom, sx, sy)
        sky_backdrop(c, t, theme='gold', ground_y=810, burst=True)
        radial_burst(c, 960, 480, t, col1='#FFFFFF', col2=SUN_GOLD, rays=20, radius=1300, a=0.25)
        stickman(c, 740, 810, h=420, pose='lift', t=t, expression='hero', accessory='cape', aura=SUN_GOLD)
        prop_car(c, 1260, 420 + 20 * math.sin(t * 6.0), s=1.45, color=CORAL, rot=-15 + 8 * math.sin(t * 5.0))
        escalation_badge(c, 'DAY 30', '2^30X', x=1380, y=54, color=CORAL, t=t)
        c.restore()

    def shot_rewind(c, t, st):
        p = clamp(st / 1.2)
        c.save()
        cam(c, 960, 540, 1.08 - 0.08 * eout(p))
        sky_backdrop(c, t, theme='day', ground_y=820, burst=False)
        stickman(c, 860 - 80 * p, 820, h=360, pose='run', t=t, expression='shocked', accessory='headband', aura=CYAN)
        prop_clock(c, 1340, 420, r=110, t=-t * 6.0, frozen=False)
        c.restore()

    shots = [(0.0, shot_payoff), (C.cut(1), shot_rewind)]
    return lambda c, t: run_shots(c, t, shots, xf=0.22)

def scene_c1(C):
    """Hour 1: The Pizza Accident - exponential doubling starts."""
    poses = ['idle', 'flex', 'lift', 'run', 'celebrate', 'panic', 'idle', 'flex', 'lift', 'run', 'celebrate', 'panic', 'idle', 'flex', 'lift']
    exprs = ['normal', 'determined', 'hero', 'shocked', 'smug', 'panic', 'normal', 'determined', 'hero', 'shocked', 'smug', 'panic', 'normal', 'determined', 'hero']
    themes = ['day', 'comic', 'city', 'gold', 'sunset', 'mint', 'day', 'comic', 'city', 'gold', 'sunset', 'mint', 'day', 'comic', 'city']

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
        ox = 30 * math.sin(li * 1.4 + t * 0.7)
        c.save()
        cam(c, 960, 540, zoom, ox, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=(li % 2 == 1))

        hx = 680 + 150 * eio(p_line) * (1 if li % 2 == 0 else -1)
        stickman(c, hx, 820, h=380, pose=pose, t=t, expression=expr,
                 accessory='cape' if li >= 2 else 'headband',
                 aura=SUN_GOLD if li % 2 == 1 else CYAN)

        ps = 1.15 + 0.25 * eout(p_line)
        if li % 3 == 0:
            prop_weight(c, 1320, 740 - 30 * math.sin(t * 4.0), label=f'2^{li+1}X', s=ps)
        elif li % 3 == 1:
            prop_car(c, 1320, 620 + 14 * math.sin(t * 5.0), s=ps, color=CORAL, rot=-8 * eout(p_line))
        else:
            prop_clock(c, 1320, 440, r=95 * ps, t=t, frozen=(li % 2 == 0))

        frac = clamp((li + p_line) / max(1, len(C.ls)))
        prop_meter(c, 1460, 56, w=400, label='HOUR 1 SCALING', val_text=f'Level {li+1}', frac=frac, color=CORAL)
        c.restore()

    return draw

def scene_c2(C):
    """Hour 3: The Oven Mitt Defense."""
    poses = ['idle', 'defend', 'panic', 'flex', 'run', 'idle', 'defend', 'panic', 'flex', 'run', 'idle', 'defend', 'panic', 'flex', 'run']
    exprs = ['determined', 'shocked', 'hero', 'normal', 'panic', 'determined', 'shocked', 'hero', 'normal', 'panic', 'determined', 'shocked', 'hero', 'normal', 'panic']
    themes = ['lab', 'comic', 'mint', 'sunset', 'day', 'lab', 'comic', 'mint', 'sunset', 'day', 'lab', 'comic', 'mint', 'sunset', 'day']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        zoom = 1.0 + 0.06 * eout(p_line)
        c.save()
        cam(c, 960, 540, zoom, 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=(li % 2 == 0))

        stickman(c, 720, 820, h=380, pose=pose, t=t, expression=expr, accessory='glove', aura=CYAN)
        prop_meter(c, 1460, 56, w=400, label='HOUR 3 DEFENSE', val_text=f'Mitigated {li+1}', frac=clamp((li+1)/15), color=CYAN)
        c.restore()

    return draw

def scene_c3(C):
    """Day 2: The Collector Market Crash."""
    poses = ['celebrate', 'smug', 'idle', 'run', 'lift', 'celebrate', 'smug', 'idle', 'run', 'lift', 'celebrate', 'smug', 'idle', 'run', 'lift']
    exprs = ['hero', 'smug', 'normal', 'shocked', 'determined', 'hero', 'smug', 'normal', 'shocked', 'determined', 'hero', 'smug', 'normal', 'shocked', 'determined']
    themes = ['gold', 'city', 'comic', 'day', 'sunset', 'gold', 'city', 'comic', 'day', 'sunset', 'gold', 'city', 'comic', 'day', 'sunset']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        c.save()
        cam(c, 960, 540, 1.0 + 0.05 * eout(p_line), 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=True)
        stickman(c, 760, 820, h=380, pose=pose, t=t, expression=expr, accessory='cape', aura=SUN_GOLD)
        prop_money_stack(c, 1300, 600, count=8 + (li % 5), s=1.3)
        prop_meter(c, 1460, 56, w=400, label='DAY 2 MARKET', val_text=f'Cards x{2**min(li, 10)}', frac=clamp((li+1)/15), color=SUN_GOLD)
        c.restore()

    return draw

def scene_c4(C):
    """Day 5: The Living Room Disaster."""
    poses = ['panic', 'run', 'idle', 'lift', 'defend', 'panic', 'run', 'idle', 'lift', 'defend', 'panic', 'run', 'idle', 'lift', 'defend']
    exprs = ['shocked', 'panic', 'normal', 'hero', 'determined', 'shocked', 'panic', 'normal', 'hero', 'determined', 'shocked', 'panic', 'normal', 'hero', 'determined']
    themes = ['city', 'sunset', 'mint', 'lab', 'comic', 'city', 'sunset', 'mint', 'lab', 'comic', 'city', 'sunset', 'mint', 'lab', 'comic']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        c.save()
        cam(c, 960, 540, 1.02, 20 * math.sin(t*8), 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=False)
        stickman(c, 700 + 40*math.sin(t*10), 820, h=380, pose=pose, t=t, expression=expr, accessory='headband', aura=CORAL)
        prop_car(c, 1300, 640, s=1.2, color=CORAL, rot=45*math.sin(t*4))
        prop_meter(c, 1460, 56, w=400, label='DAY 5 CHAOS', val_text=f'Crash {li+1}', frac=clamp((li+1)/15), color=CORAL)
        c.restore()

    return draw

def scene_c5(C):
    """Day 8: The Industrial Duplication Rig."""
    poses = ['idle', 'flex', 'celebrate', 'lift', 'run', 'idle', 'flex', 'celebrate', 'lift', 'run', 'idle', 'flex', 'celebrate', 'lift', 'run']
    exprs = ['determined', 'hero', 'smug', 'normal', 'shocked', 'determined', 'hero', 'smug', 'normal', 'shocked', 'determined', 'hero', 'smug', 'normal', 'shocked']
    themes = ['lab', 'mint', 'gold', 'day', 'city', 'lab', 'mint', 'gold', 'day', 'city', 'lab', 'mint', 'gold', 'day', 'city']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        c.save()
        cam(c, 960, 540, 1.05, 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=True)
        stickman(c, 740, 820, h=380, pose=pose, t=t, expression=expr, accessory='glove', aura=MINT)
        prop_weight(c, 1300, 680, label=f'RIG {li+1}', s=1.4)
        prop_meter(c, 1460, 56, w=400, label='DAY 8 RIG', val_text=f'Output {li*100}k', frac=clamp((li+1)/15), color=MINT)
        c.restore()

    return draw

def scene_c6(C):
    """Day 10: The Ground Contact Panic."""
    poses = ['panic', 'run', 'defend', 'shocked', 'idle', 'panic', 'run', 'defend', 'shocked', 'idle', 'panic', 'run', 'defend', 'shocked', 'idle']
    exprs = ['panic', 'shocked', 'determined', 'hero', 'normal', 'panic', 'shocked', 'determined', 'hero', 'normal', 'panic', 'shocked', 'determined', 'hero', 'normal']
    themes = ['sunset', 'city', 'comic', 'lab', 'day', 'sunset', 'city', 'comic', 'lab', 'day', 'sunset', 'city', 'comic', 'lab', 'day']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        c.save()
        cam(c, 960, 540, 1.0 + 0.1 * math.sin(t*3), 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=True)
        stickman(c, 760, 820, h=380, pose=pose, t=t, expression=expr, accessory='headband', aura=CORAL)
        prop_clock(c, 1300, 440, r=100, t=t*3)
        prop_meter(c, 1460, 56, w=400, label='DAY 10 DANGER', val_text='PLANET DUP', frac=clamp((li+1)/15), color=CORAL)
        c.restore()

    return draw

def scene_c7(C):
    """Day 14: The Superhero Protocol."""
    poses = ['flex', 'hero', 'celebrate', 'idle', 'run', 'flex', 'hero', 'celebrate', 'idle', 'run', 'flex', 'hero', 'celebrate', 'idle', 'run']
    exprs = ['hero', 'smug', 'determined', 'normal', 'shocked', 'hero', 'smug', 'determined', 'normal', 'shocked', 'hero', 'smug', 'determined', 'normal', 'shocked']
    themes = ['gold', 'day', 'mint', 'comic', 'sunset', 'gold', 'day', 'mint', 'comic', 'sunset', 'gold', 'day', 'mint', 'comic', 'sunset']

    def draw(c, t):
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        c.save()
        cam(c, 960, 540, 1.03, 0, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=True)
        stickman(c, 740, 820, h=380, pose=pose, t=t, expression=expr, accessory='cape', aura=SUN_GOLD)
        prop_car(c, 1300, 600, s=1.3, color=CYAN, rot=10 * math.sin(t*2))
        prop_meter(c, 1460, 56, w=400, label='DAY 14 PROTOCOL', val_text='ORBITAL', frac=clamp((li+1)/15), color=SUN_GOLD)
        c.restore()

    return draw

def scene_c8(C):
    """Day 30: The Final Choice (Door beat)."""
    def draw(c, t):
        sky_backdrop(c, t, theme='comic', ground_y=840, burst=True)
        pulse = 1.0 + 0.04 * math.sin(t * 6.0)
        
        # Left Door A
        rrect(c, 220, 220, 640, 820, 28, P('#1E3A8A', 0.96))
        rrect(c, 220, 220, 640, 820, 28, P(CYAN, 1.0, stroke=8))
        text(c, 'DOOR A', 430, 340, 72, 'anton', SUN_GOLD, stroke=8, stroke_col=INK)
        c.drawCircle(580, 540, 18, P(SUN_GOLD))
        
        # Right Door B
        rrect(c, 1280, 220, 1700, 820, 28, P('#7F1D1D', 0.96))
        rrect(c, 1280, 220, 1700, 820, 28, P(CORAL, 1.0, stroke=8))
        text(c, 'DOOR B', 1490, 340, 72, 'anton', SUN_GOLD, stroke=8, stroke_col=INK)
        c.drawCircle(1340, 540, 18, P(SUN_GOLD))
        
        # Protagonist + countdown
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
    """Abrupt 5-8s visual next-episode bridge."""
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
    'c8': scene_c8,
    'outro': scene_outro
}
