# FILE: scenes.py
import math
import skia
from engine import *
from scenekit import *

def scene_intro(C):
    def shot_action(c, t, st):
        zoom = 1.0 + 0.12 * eout(min(1.0, st / 1.5))
        sx, sy = shake(t, 5.0 * (1.0 - clamp(st / 1.0)), seed=1)
        c.save()
        cam(c, 960, 540, zoom, sx, sy)
        sky_backdrop(c, t, theme='comic', ground_y=820, burst=True)
        radial_burst(c, 960, 480, t, col1='#FFFFFF', col2=SUN_GOLD, rays=18, radius=1200, a=0.3)
        stickman(c, 720, 820, h=400, pose='panic', t=t, expression='shocked', accessory='headband', aura=CORAL)
        prop_car(c, 1300, 500 + 20 * math.sin(t * 8.0), s=1.3, color=CYAN, rot=-15)
        escalation_badge(c, 'HOUR 1', '90° SHIFT', x=1360, y=54, color=CORAL, t=t)
        c.restore()

    def shot_rewind(c, t, st):
        p = clamp(st / 1.0)
        c.save()
        cam(c, 960, 540, 1.05 - 0.05 * eout(p))
        sky_backdrop(c, t, theme='day', ground_y=820, burst=False)
        stickman(c, 880 - 60 * p, 820, h=360, pose='idle', t=t, expression='normal', accessory=None, aura=CYAN)
        prop_clock(c, 1340, 420, r=100, t=-t * 4.0, frozen=False)
        c.restore()

    shots = [(0.0, shot_action), (C.cut(1), shot_rewind)]
    return lambda c, t: run_shots(c, t, shots, xf=0.22)

def make_chapter_scene(theme_list, pose_list, expr_list, badge_text):
    def scene_builder(C):
        def draw(c, t):
            li = 0
            for i in range(len(C.ls)):
                if t >= C.L(i):
                    li = i
            p_line = C.p(li, t)
            theme = theme_list[li % len(theme_list)]
            pose = pose_list[li % len(pose_list)]
            expr = expr_list[li % len(expr_list)]

            zoom = 1.0 + 0.06 * eout(p_line)
            ox = 28 * math.sin(li * 1.2 + t * 0.8)
            c.save()
            cam(c, 960, 540, zoom, ox, 0)
            sky_backdrop(c, t, theme=theme, ground_y=820, burst=(li % 2 == 1))

            hx = 640 + 200 * eio(p_line) * (1 if li % 2 == 0 else -1)
            stickman(c, hx, 820, h=380, pose=pose, t=t, expression=expr,
                     accessory='cape' if li >= 3 else None,
                     aura=SUN_GOLD if li % 2 == 1 else CYAN)

            ps = 1.1 + 0.2 * eout(p_line)
            if li % 3 == 0:
                prop_weight(c, 1340, 740 - 20 * math.sin(t * 5.0), label='%dG' % (li + 1), s=ps)
            elif li % 3 == 1:
                prop_car(c, 1340, 600 + 12 * math.sin(t * 6.0), s=ps, color=CORAL, rot=-6 * eout(p_line))
            else:
                prop_clock(c, 1340, 440, r=90 * ps, t=t, frozen=(li % 2 == 0))

            frac = clamp((li + p_line) / max(1, len(C.ls)))
            prop_meter(c, 1460, 56, w=380, label='GRAVITY SHIFT', val_text='%d%%' % int(frac * 100), frac=frac, color=CORAL)
            escalation_badge(c, badge_text, 'LEVEL %d' % (li + 1), x=56, y=54, color=CORAL, t=t)
            c.restore()
        return draw
    return scene_builder

scene_c1 = make_chapter_scene(['day', 'comic', 'city'], ['idle', 'flex', 'run'], ['normal', 'determined', 'shocked'], 'HOUR 1')
scene_c2 = make_chapter_scene(['comic', 'city', 'gold'], ['run', 'lift', 'celebrate'], ['shocked', 'hero', 'smug'], 'HOUR 2')
scene_c3 = make_chapter_scene(['sunset', 'mint', 'day'], ['lift', 'idle', 'panic'], ['hero', 'normal', 'shocked'], 'HOUR 3')
scene_c4 = make_chapter_scene(['city', 'gold', 'comic'], ['flex', 'run', 'celebrate'], ['determined', 'shocked', 'hero'], 'HOUR 6')
scene_c5 = make_chapter_scene(['mint', 'sunset', 'day'], ['panic', 'lift', 'run'], ['shocked', 'hero', 'determined'], 'HOUR 12')
scene_c6 = make_chapter_scene(['gold', 'comic', 'city'], ['run', 'flex', 'celebrate'], ['smug', 'hero', 'shocked'], 'HOUR 18')
scene_c7 = make_chapter_scene(['city', 'day', 'mint'], ['lift', 'celebrate', 'idle'], ['hero', 'smug', 'normal'], 'HOUR 24')

def scene_c8(C):
    def draw(c, t):
        sky_backdrop(c, t, theme='comic', ground_y=840, burst=True)
        pulse = 1.0 + 0.04 * math.sin(t * 6.0)
        
        rrect(c, 180, 220, 680, 820, 28, P('#1E3A8A', 0.96))
        rrect(c, 180, 220, 680, 820, 28, P(CYAN, 1.0, stroke=8))
        text(c, 'DOOR A', 430, 320, 68, 'anton', SUN_GOLD, stroke=8, stroke_col=INK)
        text(c, 'STABILIZE CORE', 430, 420, 36, 'anton', '#FFFFFF')
        c.drawCircle(430, 620, 24, P(SUN_GOLD))
        
        rrect(c, 1240, 220, 1740, 820, 28, P('#7F1D1D', 0.96))
        rrect(c, 1240, 220, 1740, 820, 28, P(CORAL, 1.0, stroke=8))
        text(c, 'DOOR B', 1490, 320, 68, 'anton', SUN_GOLD, stroke=8, stroke_col=INK)
        text(c, 'LET IT FLIP', 1490, 420, 36, 'anton', '#FFFFFF')
        c.drawCircle(1490, 620, 24, P(SUN_GOLD))
        
        stickman(c, 960, 840, h=340, pose='panic', t=t, expression='shocked', aura=SUN_GOLD)
        rem = max(0, int(math.ceil(10.0 * (1.0 - clamp(t / max(1.0, C.dur - 1.5))))))
        c.save()
        c.translate(960, 280)
        c.scale(pulse, pulse)
        c.drawCircle(0, 0, 85, P('#0F172A', 0.92))
        c.drawCircle(0, 0, 85, P(SUN_GOLD, 1.0, stroke=10))
        text(c, str(rem), 0, 30, 88, 'anton', '#FFFFFF')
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
    'c8': scene_c8,
    'outro': scene_outro
}
