# FILE: scenes.py
import math
import skia
from engine import *
from scenekit import *


def scene_intro(C):
    """Frame 0 opens IMMEDIATELY on extreme end-state action (NO static title card)."""
    def shot_payoff(c, t, st):
        zoom = 1.0 + 0.14 * eout(min(1.0, st / 1.8))
        sx, sy = shake(t, 6.0 * (1.0 - clamp(st / 1.2)), seed=3)
        c.save()
        cam(c, 960, 540, zoom, sx, sy)
        sky_backdrop(c, t, theme='gold', ground_y=810, burst=True)
        radial_burst(c, 960, 480, t, col1='#FFFFFF', col2=SUN_GOLD, rays=20, radius=1300, a=0.25)
        stickman(c, 740, 810, h=420, pose='lift', t=t, expression='hero', accessory='cape', aura=SUN_GOLD)
        prop_car(c, 1260, 520 + 18 * math.sin(t * 6.0), s=1.45, color=CORAL, rot=-12 + 6 * math.sin(t * 5.0))
        escalation_badge(c, 'YEAR 3', '1,000X', x=1380, y=54, color=CORAL, t=t)
        c.restore()

    def shot_rewind(c, t, st):
        p = clamp(st / 1.2)
        c.save()
        cam(c, 960, 540, 1.08 - 0.08 * eout(p))
        sky_backdrop(c, t, theme='day', ground_y=820, burst=False)
        stickman(c, 860 - 80 * p, 820, h=360, pose='run', t=t, expression='shocked', accessory='headband', aura=CYAN)
        prop_clock(c, 1340, 420, r=110, t=-t * 6.0, frozen=False)
        escalation_badge(c, 'YEAR 3', 'REWIND', x=1380, y=54, color=CYAN, t=t)
        c.restore()

    shots = [(0.0, shot_payoff), (C.cut(1), shot_rewind)]
    return lambda c, t: run_shots(c, t, shots, xf=0.22)


def make_chapter_scene(tag_name, poses, exprs, themes):
    """Factory builder for dynamic escalating chapters ensuring valid C.tag/attributes."""
    def scene_builder(C):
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
            ox = 36 * math.sin(li * 1.4 + t * 0.7)
            c.save()
            cam(c, 960, 540, zoom, ox, 0)
            sky_backdrop(c, t, theme=theme, ground_y=820, burst=(li % 2 == 1))

            hx = 680 + 180 * eio(p_line) * (1 if li % 2 == 0 else -1)
            stickman(c, hx, 820, h=380, pose=pose, t=t, expression=expr,
                     accessory='cape' if li >= 2 else 'headband',
                     aura=SUN_GOLD if li % 2 == 1 else CYAN)

            ps = 1.15 + 0.25 * eout(p_line)
            if li % 3 == 0:
                prop_weight(c, 1320, 740 - 30 * math.sin(t * 4.0), label='%dX' % (10 * (li + 1)), s=ps)
            elif li % 3 == 1:
                prop_car(c, 1320, 620 + 14 * math.sin(t * 5.0), s=ps, color=CORAL, rot=-8 * eout(p_line))
            else:
                prop_clock(c, 1320, 440, r=95 * ps, t=t, frozen=(li % 2 == 0))

            frac = clamp((li + p_line) / max(1, len(C.ls)))
            escalation_badge(c, tag_name, '%d%%' % int(frac * 100), x=1380, y=54, color=CORAL, t=t)
            c.restore()
        return draw
    return scene_builder


def scene_brain_trick(C):
    """Brain trick interactive level with full-frame timer and illusion elements."""
    poses = ['idle', 'flex', 'lift', 'run', 'celebrate', 'panic', 'idle', 'flex', 'lift', 'run', 'celebrate', 'panic', 'idle', 'flex', 'lift', 'run']
    exprs = ['normal', 'determined', 'hero', 'shocked', 'smug', 'panic', 'normal', 'determined', 'hero', 'shocked', 'smug', 'panic', 'normal', 'determined', 'hero', 'shocked']
    themes = ['comic', 'day', 'city', 'gold', 'sunset', 'mint', 'comic', 'day', 'city', 'gold', 'sunset', 'mint', 'comic', 'day', 'city', 'gold']
    base_fn = make_chapter_scene('MONTH 6', poses, exprs, themes)

    def draw(c, t):
        inner_draw = base_fn(C)
        inner_draw(c, t)
        # Overlay full-frame illusion / timer accent
        rem = max(0, int(math.ceil(10.0 * (1.0 - clamp(t / max(1.0, C.dur))))))
        c.save()
        c.translate(960, 220)
        pulse = 1.0 + 0.05 * math.sin(t * 8.0)
        c.scale(pulse, pulse)
        c.drawCircle(0, 0, 75, P('#0F172A', 0.92))
        c.drawCircle(0, 0, 75, P(CYAN, 1.0, stroke=8))
        text(c, str(rem), 0, 26, 80, 'anton', '#FFFFFF')
        c.restore()
    return draw


def scene_door(C):
    """Door interactive choice chapter with 10-to-0 countdown ring."""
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
        # Protagonist + countdown ring in center
        stickman(c, 960, 840, h=340, pose='panic', t=t, expression='shocked', aura=SUN_GOLD)
        escalation_badge(c, 'DOOR', 'CHOICE', x=1380, y=54, color=CORAL, t=t)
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
    """Abrupt 5-8s visual next-episode bridge (NO subscribe card)."""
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
        escalation_badge(c, 'NEXT', 'BRIDGE', x=1380, y=54, color=SUN_GOLD, t=t)
        c.restore()
    return draw


# Build all chapter builder functions cleanly
_p_c1 = ['idle', 'flex', 'lift', 'run', 'celebrate', 'panic', 'idle', 'flex', 'lift', 'run', 'celebrate', 'panic', 'idle', 'flex', 'lift', 'run', 'celebrate']
_e_c1 = ['normal', 'determined', 'hero', 'shocked', 'smug', 'panic', 'normal', 'determined', 'hero', 'shocked', 'smug', 'panic', 'normal', 'determined', 'hero', 'shocked', 'hero']
_th_c1 = ['day', 'comic', 'city', 'gold', 'sunset', 'mint', 'day', 'comic', 'city', 'gold', 'sunset', 'mint', 'day', 'comic', 'city', 'gold', 'sunset']

BUILDERS = {
    'intro': scene_intro,
    'c1': make_chapter_scene('NIGHT 1', _p_c1, _e_c1, _th_c1),
    'c2': make_chapter_scene('WEEK 1', _p_c1, _e_c1, _th_c1),
    'c3': make_chapter_scene('MONTH 1', _p_c1, _e_c1, _th_c1),
    'c4': scene_brain_trick,
    'c5': make_chapter_scene('YEAR 1', _p_c1, _e_c1, _th_c1),
    'c6': make_chapter_scene('YEAR 3', _p_c1, _e_c1, _th_c1),
    'c7': make_chapter_scene('YEAR 5', _p_c1, _e_c1, _th_c1),
    'c8': scene_door,
    'outro': scene_outro
}
