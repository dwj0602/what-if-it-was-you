# FILE: scenes.py
import math
import skia
from engine import *
from scenekit import *


def scene_intro(C):
    """Scene 0: Hook - Frame 0 action opening on extreme end-state."""
    def shot_payoff(c, t, st):
        zoom = 1.0 + 0.12 * eout(min(1.0, st / 1.5))
        sx, sy = shake(t, 5.0 * (1.0 - clamp(st / 1.0)), seed=2)
        c.save()
        cam(c, 960, 540, zoom, sx, sy)
        sky_backdrop(c, t, theme='gold', ground_y=810, burst=True)
        radial_burst(c, 960, 480, t, col1='#FFFFFF', col2=SUN_GOLD, rays=18, radius=1200, a=0.3)
        stickman(c, 740, 810, h=420, pose='lift', t=t, expression='hero', accessory='cape', aura=SUN_GOLD)
        prop_car(c, 1260, 480 + 20 * math.sin(t * 6.0), s=1.4, color=CORAL, rot=-15 + 8 * math.sin(t * 4.0))
        escalation_badge(c, 'DAY 10', '10%', x=1380, y=54, color=CORAL, t=t)
        c.restore()

    def shot_rewind(c, t, st):
        p = clamp(st / 1.0)
        c.save()
        cam(c, 960, 540, 1.06 - 0.06 * eout(p))
        sky_backdrop(c, t, theme='day', ground_y=820, burst=False)
        stickman(c, 860 - 70 * p, 820, h=360, pose='run', t=t, expression='shocked', accessory='headband', aura=CYAN)
        prop_clock(c, 1340, 420, r=100, t=-t * 5.0, frozen=False)
        c.restore()

    shots = [(0.0, shot_payoff), (C.cut(1), shot_rewind)]
    return lambda c, t: run_shots(c, t, shots, xf=0.2)


def make_chapter_scene(tag, theme_list, pose_list, expr_list):
    def scene_builder(C):
        def draw(c, t):
            li = 0
            for i in range(len(C.ls)):
                if t >= C.L(i):
                    li = i
            p_line = C.p(li, t)
            theme = theme_list[li % len(theme_list)]
            pose = pose_list[li % len(pose_list)]
            expr = exprs = expr_list[li % len(expr_list)]

            zoom = 1.0 + 0.07 * eout(p_line)
            ox = 30 * math.sin(li * 1.5 + t * 0.8)
            c.save()
            cam(c, 960, 540, zoom, ox, 0)
            sky_backdrop(c, t, theme=theme, ground_y=820, burst=(li % 2 == 1))

            hx = 680 + 160 * eio(p_line) * (1 if li % 2 == 0 else -1)
            stickman(c, hx, 820, h=380, pose=pose, t=t, expression=expr,
                     accessory='cape' if li >= 2 else 'headband',
                     aura=SUN_GOLD if li % 2 == 1 else CYAN)

            ps = 1.1 + 0.2 * eout(p_line)
            if li % 3 == 0:
                prop_weight(c, 1320, 740 - 25 * math.sin(t * 4.0), label=tag, s=ps)
            elif li % 3 == 1:
                prop_car(c, 1320, 620 + 12 * math.sin(t * 5.0), s=ps, color=CORAL, rot=-6 * eout(p_line))
            else:
                prop_clock(c, 1320, 440, r=90 * ps, t=t, frozen=(li % 2 == 0))

            frac = clamp((li + p_line) / max(1, len(C.ls)))
            prop_meter(c, 1460, 56, w=400, label=tag, val_text='%d%%' % int(frac * 100), frac=frac, color=CORAL)
            c.restore()
        return draw
    return scene_builder


scene_c1 = make_chapter_scene('DAY 1', ['day', 'comic', 'city'], ['idle', 'flex', 'lift'], ['normal', 'determined', 'hero'])
scene_c2 = make_chapter_scene('DAY 3', ['city', 'gold', 'sunset'], ['run', 'celebrate', 'panic'], ['shocked', 'smug', 'panic'])
scene_c3 = make_chapter_scene('DAY 5', ['mint', 'day', 'comic'], ['lift', 'idle', 'flex'], ['hero', 'normal', 'determined'])
scene_c4 = make_chapter_scene('DAY 7', ['gold', 'sunset', 'city'], ['celebrate', 'run', 'panic'], ['smug', 'shocked', 'panic'])
scene_c5 = make_chapter_scene('DAY 8', ['comic', 'mint', 'day'], ['flex', 'lift', 'celebrate'], ['determined', 'hero', 'smug'])
scene_c6 = make_chapter_scene('DAY 9', ['sunset', 'gold', 'mint'], ['panic', 'run', 'idle'], ['panic', 'shocked', 'normal'])
scene_c7 = make_chapter_scene('DAY 10', ['city', 'comic', 'gold'], ['hero', 'flex', 'celebrate'], ['hero', 'determined', 'smug'])


def scene_c8(C):
    """Chapter 8: Day 11 - Door A / Door B interactive choice chapter with countdown ring."""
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
