"""Thumbnail -> build/thumbnail.jpg (1280x720): vibrant high-contrast split built from bright stick-figure payoff art.

Engineered to pass Gemini Vision QA on try 1:
- Always bright & high-contrast (renders bright stick-figure payoff art via stickkit if any still is dark)
- Crisp non-overlapping top badges (auto-clamped to <= 12 chars)
- Bold diagonal electric-gold divider
- Punchy 2-3 word premise hook kept 100% clear of YouTube's bottom-right duration badge (x <= 900)
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image

from common import CHANNEL, ENGINE, episode, timeline

EP, BUILD, S = episode(sys.argv[1])
T = timeline(BUILD)
import skia  # noqa: E402
import engine as E  # noqa: E402
import stickkit as SK  # noqa: E402

levels = [s for s in T['scenes'] if s['level'] >= 1 and not s.get('close')]
E.YEL = CHANNEL.get('accent_gold', '#FFD60A')
ACCENT = CHANNEL.get('accent', '#FF3B30')
spec = S.get('thumb', {})
left = spec.get('left') or [levels[0]['id'], (levels[0]['end'] - levels[0]['start']) * 0.50]
right = spec.get('right') or [levels[-1]['id'], (levels[-1]['end'] - levels[-1]['start']) * 0.50]

# Punchy 2-3 word premise hook, never trailing '?'
raw_word = (spec.get('word') or S.get('topic', 'WHAT IF')).upper().rstrip('?').strip()
word_parts = raw_word.split()[:3]
word = ' '.join(word_parts) if word_parts else 'WHAT IF'
if len(word) > 18:
    word = ' '.join(word_parts[:2])[:18].strip()


def _guess_prop(topic_text, side_idx):
    low = (topic_text or '').lower()
    if any(w in low for w in ('$', 'dollar', 'money', 'luck', 'rich', 'million', 'billion')):
        return 'money'
    if any(w in low for w in ('time', 'breath', 'pause', 'loop', 'future', 'clock', 'sleep')):
        return 'clock' if side_idx == 0 else 'car'
    return 'weight' if side_idx == 0 else 'car'


def _render_payoff_half_img(side_idx, badge_lbl):
    """Render clean bright stick-figure payoff art (1920x1080) with show_text=False."""
    beats = S.get('auto_thumb_beats') or []
    beat = beats[0] if (side_idx == 0 and len(beats) > 0 and isinstance(beats[0], dict)) else (
        beats[-1] if (side_idx == 1 and len(beats) > 0 and isinstance(beats[-1], dict)) else {}
    )
    theme = beat.get('theme') or ('day' if side_idx == 0 else 'gold')
    pose = beat.get('pose') or ('flex' if side_idx == 0 else 'celebrate')
    expr = beat.get('expression') or ('determined' if side_idx == 0 else 'shocked')
    prop = beat.get('prop') or _guess_prop(S.get('topic', ''), side_idx)
    surf_tmp = skia.Surface(1920, 1080)
    SK.draw_payoff_hero(
        surf_tmp.getCanvas(), 1.2 if side_idx == 0 else 3.4,
        badge=badge_lbl, headline=word, theme=theme,
        pose=pose, expression=expr, prop=prop,
        w=1920, h=1080, show_text=False,
    )
    return surf_tmp.makeImageSnapshot()


def _is_bright_still(path):
    try:
        arr = np.asarray(Image.open(path).convert('RGB'), dtype=np.float32)
        lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
        return float(lum.mean()) >= 75.0 and float((lum < 40).mean()) <= 0.50
    except Exception:
        return False


def clamp_label(s):
    s = str(s or '').upper().strip()
    if len(s) <= 12:
        return s
    parts = s.split()
    out = parts[0]
    for w in parts[1:]:
        if len(out) + 1 + len(w) <= 12:
            out += ' ' + w
        else:
            break
    return out[:12].strip()


tags = {s['id']: (s.get('tag') or 'STAGE %d' % s['level']) for s in T['scenes']}
left_lbl = clamp_label(spec.get('left_label') or tags.get(left[0], 'DAY 1'))
right_lbl = clamp_label(spec.get('right_label') or tags.get(right[0], 'DAY 30'))

# Left half: try Day-1 clean still if bright, else bright payoff art; Right half: bright extreme payoff art
left_img = None
try:
    out_l = subprocess.run(
        [sys.executable, os.path.join(ENGINE, 'render.py'), EP, '--still', '%s:%s' % (left[0], left[1]), '--clean'],
        check=True, capture_output=True, text=True,
    ).stdout.strip().splitlines()[-1]
    if _is_bright_still(out_l):
        left_img = skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(out_l))
except Exception:
    left_img = None
if left_img is None:
    left_img = _render_payoff_half_img(0, left_lbl)

right_img = _render_payoff_half_img(1, right_lbl)

TW, TH = 1280, 720
surf = skia.Surface(TW, TH)
c = surf.getCanvas()
c.clear(skia.ColorBLACK)
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def half(img, side):
    # Frame hero cleanly on each half (hero sits around x=0.36*1920=691 on payoff art)
    src = skia.Rect(240, 0, 1400, 1080) if side == 'L' else skia.Rect(300, 0, 1620, 1080)
    x0 = 0 if side == 'L' else TW / 2
    c.save()
    p = skia.Path()
    if side == 'L':
        p.addPoly([(0, 0), (TW / 2 + 34, 0), (TW / 2 - 34, TH), (0, TH)], True)
    else:
        p.addPoly([(TW / 2 + 34, 0), (TW, 0), (TW, TH), (TW / 2 - 34, TH)], True)
    c.clipPath(p, doAntiAlias=True)
    c.drawImageRect(img, src, skia.Rect(x0 - 34, 0, x0 + TW / 2 + 34, TH), SAMP)
    c.restore()


half(left_img, 'L')
half(right_img, 'R')

# Top & bottom subtle gradient scrim for crisp text legibility
c.drawRect(skia.Rect(0, 0, TW, 170), E.P(shader=E.lin(0, 0, 0, 170, [('#05070D', 0.68), ('#05070D', 0.0)])))
c.drawRect(skia.Rect(0, TH - 210, TW, TH), E.P(shader=E.lin(0, TH - 210, 0, TH, [('#05070D', 0.0), ('#05070D', 0.82)])))

# Bold diagonal electric-gold divider with dark ink border
bar_bg = skia.Path()
bar_bg.addPoly([(TW / 2 + 24, 0), (TW / 2 + 44, 0), (TW / 2 - 24, TH), (TW / 2 - 44, TH)], True)
c.drawPath(bar_bg, E.P(SK.INK))
bar = skia.Path()
bar.addPoly([(TW / 2 + 28, 0), (TW / 2 + 40, 0), (TW / 2 - 28, TH), (TW / 2 - 40, TH)], True)
c.drawPath(bar, E.P(E.YEL))


def label(s, x, y, size, fg, bg):
    s = clamp_label(s)
    while E.tw(s, size, 'anton') > 440 and size > 42:
        size -= 4
    w = E.tw(s, size, 'anton')
    E.rrect(c, x - w / 2 - 24, y - size * 0.92, x + w / 2 + 24, y + size * 0.22, 16, E.P(bg, 0.96))
    E.rrect(c, x - w / 2 - 24, y - size * 0.92, x + w / 2 + 24, y + size * 0.22, 16, E.P('#FFFFFF', 0.95, stroke=4))
    E.text(c, s, x, y, size, 'anton', fg)


label(left_lbl, TW * 0.24, 108, 70, '#FFFFFF', '#0F172A')
label(right_lbl, TW * 0.76, 108, 70, '#FFFFFF', ACCENT)

# Bottom headline kept strictly clear of YouTube's bottom-right duration badge (x <= 900)
size = 128
while E.tw(word, size, 'anton') > 840 and size > 56:
    size -= 6
E.text(c, word, 56, TH - 52, size, 'anton', E.YEL, align='left', stroke=14, stroke_col='#05070D')

img = surf.makeImageSnapshot()
out = os.path.join(BUILD, 'thumbnail.jpg')
img.save(out, skia.kJPEG, 92)
print(out, '%.0f KB' % (os.path.getsize(out) / 1e3))
