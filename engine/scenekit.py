"""Scene-building helpers shared by every episode.

Ctx(sc)              -> line timings for one scene: C.L(i) start, C.E(i) end, C.p(i,t) progress 0..1, C.cut(i)
run_shots(c,t,shots) -> crossfades between shots [(start_time, fn(c, t, shot_t)), ...]
cam / shake / pill / pop -> camera zoom, camera shake, label pills, pop-in easing
Re-exports all stickkit helpers (sky_backdrop, stickman, radial_burst, prop_*, escalation_badge, draw_payoff_hero).
"""
from engine import *
from stickkit import (
    INK, PAPER, SUN_GOLD, CORAL, CYAN, MINT, VIOLET, ORANGE, THEMES,
    radial_burst, sky_backdrop, stick_pose, stickman,
    prop_car, prop_money_stack, prop_clock, prop_weight, prop_meter,
    prop_speech_bubble, escalation_badge, draw_payoff_hero,
)


class Ctx:
    def __init__(self, sc):
        self.sc = sc
        self.start = sc['start']
        self.dur = sc['end'] - sc['start']
        self.ls = [l['start'] - sc['start'] for l in sc['lines']]
        self.ld = [l['dur'] for l in sc['lines']]

    def _i(self, i):
        """Forgiving line index: floats round down, out-of-range clamps to first/last line."""
        try:
            i = int(i)
        except (TypeError, ValueError):
            i = 0
        n = len(self.ls)
        return max(-n, min(n - 1, i)) if n else 0

    def L(self, i):
        return self.ls[self._i(i)] if self.ls else 0.0

    def E(self, i):
        return self.ls[self._i(i)] + self.ld[self._i(i)] if self.ls else self.dur

    def p(self, i, t):
        if not self.ls:
            return clamp(t / max(0.01, self.dur))
        return clamp((t - self.L(i)) / max(0.01, self.ld[self._i(i)]))

    def cut(self, i):
        return max(0.0, self.L(i) - 0.12)


def run_shots(c, t, shots, xf=0.25):
    idx = 0
    for i, (s0, _) in enumerate(shots):
        if t >= s0:
            idx = i
    s0, f = shots[idx]
    if idx > 0 and t - s0 < xf:
        ps0, pf = shots[idx - 1]
        pf(c, t, t - ps0)
        c.saveLayerAlpha(None, int(255 * eio((t - s0) / xf)))
        f(c, t, t - s0)
        c.restore()
    else:
        f(c, t, t - s0)


def cam(c, fx, fy, z, ox=0.0, oy=0.0):
    c.translate(fx + ox, fy + oy)
    c.scale(z, z)
    c.translate(-fx, -fy)


def shake(t, amp, seed=1):
    return noise1(t * 18, seed) * amp, noise1(t * 18 + 50, seed + 7) * amp


def pill(c, s, x, y, size=34, bg='#0f172a', fg='#ffffff', a=1.0, align='center', accent=None):
    w = tw(s, size, 'black')
    x0 = (x - w / 2 - 24) if align == 'center' else x
    rrect(c, x0, y - size * 1.05, x0 + w + 48, y + size * 0.4, size * 0.7, P(bg, 0.90 * a))
    if accent:
        rrect(c, x0, y - size * 1.05, x0 + w + 48, y + size * 0.4, size * 0.7, P(accent, a, stroke=4))
    text(c, s, x0 + 24, y, size, 'black', fg, a, align='left')


def pop(st, t0, d=0.32):
    return back((st - t0) / d) if st >= t0 else 0.0
