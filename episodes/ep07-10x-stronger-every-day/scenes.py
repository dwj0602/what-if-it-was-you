# FILE: scenes.py
import math
import skia
from engine import *
from scenekit import *

def scene_intro(C):
    """Cold open: strictly 2 punchy lines, opening immediately on extreme action."""
    def shot_payoff(c, t, st):
        zoom = 1.0 + 0.14 * eout(min(1.0, st / 1.8))
        sx, sy = shake(t, 6.0 * (1.0 - clamp(st / 1.2)), seed=3)
        c.save()
        cam(c, 960, 540, zoom, sx, sy)
        sky_backdrop(c, t, theme='gold', ground_y=810, burst=True)
        radial_burst(c, 960, 480, t, col1='#FFFFFF', col2=SUN_GOLD, rays=20, radius=1300, a=0.25)
        stickman(c, 740, 810, h=420, pose='lift', t=t, expression='hero', accessory='cape', aura=SUN_GOLD)
        prop_car(c, 1260, 520 + 18 * math.sin(t * 6.0), s=1.45, color=CORAL, rot=-12 + 6 * math.sin(t * 5.0))
        escalation_badge(c, 'DAY 30', '1,000X', x=1380, y=54, color=CORAL, t=t)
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


def _make_chapter(theme_list, pose_list, expr_list):
    def builder(C):
        def draw(c, t):
            li = 0
            for i in range(len(C.ls)):
                if t >= C.L(i):
                    li = i
            p_line = C.p(li, t)
            theme = theme_list[li % len(theme_list)]
            pose = pose_list[li % len(pose_list)]
            expr = expr_list[li % len(expr_list)]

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
            prop_meter(c, 1460, 56, w=400, label='ESCALATION', val_text='%d%%' % int(frac * 100), frac=frac, color=CORAL)
            c.restore()
        return draw
    return builder


scene_c1 = _make_chapter(['day', 'comic', 'city'], ['idle', 'flex', 'lift'], ['normal', 'determined', 'hero'])
scene_c2 = _make_chapter(['city', 'sunset', 'lab'], ['lift', 'run', 'flex'], ['determined', 'hero', 'smug'])
scene_c3 = _make_chapter(['lab', 'gold', 'comic'], ['run', 'celebrate', 'lift'], ['hero', 'shocked', 'determined'])
scene_c4 = _make_chapter(['gold', 'mint', 'day'], ['celebrate', 'panic', 'flex'], ['shocked', 'smug', 'normal'])
scene_c5 = _make_chapter(['mint', 'city', 'sunset'], ['panic', 'idle', 'run'], ['smug', 'normal', 'hero'])
scene_c6 = _make_chapter(['sunset', 'comic', 'lab'], ['idle', 'flex', 'celebrate'], ['normal', 'hero', 'determined'])
scene_c7 = _make_chapter(['comic', 'gold', 'mint'], ['flex', 'lift', 'run'], ['hero', 'determined', 'shocked'])


def scene_c8(C):
    """Door A / Door B interactive choice chapter with countdown ring."""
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
        # Protagonist + countdown ring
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
