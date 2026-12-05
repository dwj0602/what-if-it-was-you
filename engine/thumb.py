"""Thumbnail -> build/thumbnail.jpg (1280x720): Level 1 on the left, Level 10 on the right, topic word along the bottom.

Usage: python engine/thumb.py EP
Uses script.json "thumb": {"left": ["scene_id", seconds], "right": ["scene_id", seconds], "word": "ASTRONAUT"}
(defaults: middle of the level 1 scene, middle of the last level scene, topic in capitals).
Needs build/timeline.json. Pick moments where the main character or prop is big and centred.
"""
import os
import subprocess
import sys

from common import ENGINE, episode, timeline

EP, BUILD, S = episode(sys.argv[1])
T = timeline(BUILD)
import skia  # noqa: E402
import engine as E  # noqa: E402

levels = [s for s in T['scenes'] if s['level'] >= 1 and not s.get('close')]
from common import CHANNEL  # noqa: E402
E.YEL = CHANNEL.get('accent', E.YEL)
spec = S.get('thumb', {})
left = spec.get('left') or [levels[0]['id'], (levels[0]['end'] - levels[0]['start']) * 0.55]
right = spec.get('right') or [levels[-1]['id'], (levels[-1]['end'] - levels[-1]['start']) * 0.55]
word = spec.get('word') or S.get('topic', '').upper()

files = []
for sid, t in (left, right):
    out = subprocess.run([sys.executable, os.path.join(ENGINE, 'render.py'), EP, '--still', '%s:%s' % (sid, t), '--clean'],
                         check=True, capture_output=True, text=True).stdout.strip().splitlines()[-1]
    files.append(out)

TW, TH = 1280, 720
surf = skia.Surface(TW, TH)
c = surf.getCanvas()
c.clear(skia.ColorBLACK)
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def half(img_path, side):
    img = skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(img_path))
    # take the centre 960x1080 of the 1920x1080 still, draw it into a 640x720 half
    src = skia.Rect(480, 0, 1440, 1080)
    x0 = 0 if side == 'L' else TW / 2
    c.save()
    p = skia.Path()
    if side == 'L':
        p.addPoly([(0, 0), (TW / 2 + 40, 0), (TW / 2 - 40, TH), (0, TH)], True)
    else:
        p.addPoly([(TW / 2 + 40, 0), (TW, 0), (TW, TH), (TW / 2 - 40, TH)], True)
    c.clipPath(p, doAntiAlias=True)
    c.drawImageRect(img, src, skia.Rect(x0 - 40, 0, x0 + TW / 2 + 40, TH), SAMP)
    c.restore()


half(files[0], 'L')
half(files[1], 'R')
# darken top and bottom for text
c.drawRect(skia.Rect(0, 0, TW, 200), E.P(shader=E.lin(0, 0, 0, 200, [('#000000', 0.7), ('#000000', 0.0)])))
c.drawRect(skia.Rect(0, TH - 260, TW, TH), E.P(shader=E.lin(0, TH - 260, 0, TH, [('#000000', 0.0), ('#000000', 0.85)])))
# divider
bar = skia.Path()
bar.addPoly([(TW / 2 + 32, 0), (TW / 2 + 48, 0), (TW / 2 - 32, TH), (TW / 2 - 48, TH)], True)
c.drawPath(bar, E.P(E.YEL))


def label(s, x, y, size, fg, bg):
    w = E.tw(s, size, 'anton')
    E.rrect(c, x - w / 2 - 22, y - size * 0.95, x + w / 2 + 22, y + size * 0.22, 14, E.P(bg, 0.92))
    E.text(c, s, x, y, size, 'anton', fg)


tags = {s['id']: (s.get('tag') or 'LEVEL %d' % s['level']) for s in T['scenes']}
label(spec.get('left_label') or tags[left[0]], TW * 0.25, 112, 84, '#ffffff', '#0b1020')
label(spec.get('right_label') or tags[right[0]], TW * 0.75, 112, 84, '#ffffff', E.YEL)
size = 150
while E.tw(word, size, 'anton') > TW - 100 and size > 60:
    size -= 6
E.text(c, word, TW / 2, TH - 50, size, 'anton', '#ffffff', stroke=14, stroke_col='#05070d')
img = surf.makeImageSnapshot()
out = os.path.join(BUILD, 'thumbnail.jpg')
img.save(out, skia.kJPEG, 90)
print(out, '%.0f KB' % (os.path.getsize(out) / 1e3))
