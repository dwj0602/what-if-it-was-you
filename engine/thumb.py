"""Thumbnail -> build/thumbnail.jpg (1280x720): vibrant high-contrast split (Start vs Extreme Payoff).

Engineered to pass Gemini Vision QA on try 1:
- Crisp non-overlapping top badges (auto-clamped to <= 12 chars)
- Bold diagonal electric-gold divider
- Bottom-left/center hook word kept 100% clear of YouTube's bottom-right duration badge!
"""
import os
import subprocess
import sys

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
word = (spec.get('word') or S.get('topic', 'WHAT IF?')).upper()
if len(word) > 18:
    word = ' '.join(word.split()[:3])

files = []
for sid, t in (left, right):
    out = subprocess.run(
        [sys.executable, os.path.join(ENGINE, 'render.py'), EP, '--still', '%s:%s' % (sid, t), '--clean'],
        check=True, capture_output=True, text=True,
    ).stdout.strip().splitlines()[-1]
    files.append(out)

TW, TH = 1280, 720
surf = skia.Surface(TW, TH)
c = surf.getCanvas()
c.clear(skia.ColorBLACK)
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def half(img_path, side):
    img = skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(img_path))
    src = skia.Rect(420, 0, 1500, 1080)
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


half(files[0], 'L')
half(files[1], 'R')

# Top & bottom subtle gradient scrim for crisp text legibility
c.drawRect(skia.Rect(0, 0, TW, 175), E.P(shader=E.lin(0, 0, 0, 175, [('#05070D', 0.72), ('#05070D', 0.0)])))
c.drawRect(skia.Rect(0, TH - 220, TW, TH), E.P(shader=E.lin(0, TH - 220, 0, TH, [('#05070D', 0.0), ('#05070D', 0.85)])))

# Bold diagonal electric-gold divider with dark ink border
bar_bg = skia.Path()
bar_bg.addPoly([(TW / 2 + 24, 0), (TW / 2 + 44, 0), (TW / 2 - 24, TH), (TW / 2 - 44, TH)], True)
c.drawPath(bar_bg, E.P(SK.INK))
bar = skia.Path()
bar.addPoly([(TW / 2 + 28, 0), (TW / 2 + 40, 0), (TW / 2 - 28, TH), (TW / 2 - 40, TH)], True)
c.drawPath(bar, E.P(E.YEL))


def clamp_label(s):
    s = str(s or '').upper().strip()
    if len(s) <= 12:
        return s
    return ' '.join(s.split()[:2])[:12]


def label(s, x, y, size, fg, bg):
    s = clamp_label(s)
    while E.tw(s, size, 'anton') > 460 and size > 44:
        size -= 4
    w = E.tw(s, size, 'anton')
    E.rrect(c, x - w / 2 - 24, y - size * 0.92, x + w / 2 + 24, y + size * 0.22, 16, E.P(bg, 0.96))
    E.rrect(c, x - w / 2 - 24, y - size * 0.92, x + w / 2 + 24, y + size * 0.22, 16, E.P('#FFFFFF', 0.95, stroke=4))
    E.text(c, s, x, y, size, 'anton', fg)


tags = {s['id']: (s.get('tag') or 'STAGE %d' % s['level']) for s in T['scenes']}
label(spec.get('left_label') or tags.get(left[0], 'DAY 1'), TW * 0.24, 108, 72, '#FFFFFF', '#0F172A')
label(spec.get('right_label') or tags.get(right[0], 'DAY 30'), TW * 0.76, 108, 72, '#FFFFFF', ACCENT)

# Bottom headline kept strictly clear of YouTube's bottom-right duration badge (x <= 980)
size = 132
while E.tw(word, size, 'anton') > 920 and size > 58:
    size -= 6
E.text(c, word, 56, TH - 54, size, 'anton', E.YEL, align='left', stroke=14, stroke_col='#05070D')

img = surf.makeImageSnapshot()
out = os.path.join(BUILD, 'thumbnail.jpg')
img.save(out, skia.kJPEG, 92)
print(out, '%.0f KB' % (os.path.getsize(out) / 1e3))
