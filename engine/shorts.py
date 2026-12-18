"""Shorts: 7 vertical clips (1080x1920, under 60 s) cut from build/final.mp4 -> build/short1.mp4 .. short7.mp4

Usage: python engine/shorts.py EP
Each Short is one full level scene: the 16:9 video in the middle, a blurred copy behind it, the level title on top
and "FULL VIDEO ON THE CHANNEL" below. Pick the scenes with script.json "shorts": ["scene_id", ...]
(default: levels 10, 7 and 4, in that order; Short 1 posts first).
Also writes build/shorts.json with each clip's title and description, and a preview frame per clip in build/check/.
"""
import json
import os
import subprocess
import sys

from common import episode, run, timeline

EP, BUILD, S = episode(sys.argv[1])
T = timeline(BUILD)
import skia  # noqa: E402
import engine as E  # noqa: E402

final = os.path.join(BUILD, 'final.mp4')
if not os.path.exists(final):
    sys.exit('Missing build/final.mp4. Run engine/assemble.py first.')
by_id = {s['id']: s for s in T['scenes']}
by_level = {s['level']: s for s in T['scenes']}
from common import CHANNEL  # noqa: E402
E.YEL = CHANNEL.get('accent', E.YEL)
chap = [s for s in T['scenes'] if s['level'] >= 1 and not s.get('close')]
N = int(S.get('shorts_count') or 5)  # the best 5 chapters (Dec 18, 2026, Daniel's choice)
long_enough = [s for s in chap if s['end'] - s['start'] >= 16]
n = len(long_enough)
order = [n - 1, n * 2 // 3 - 1, n // 3 - 1, n * 5 // 6 - 1, n // 2 - 1] + list(range(n))
pick = []
for i in order:
    if 0 <= i < n and long_enough[i]['id'] not in pick:
        pick.append(long_enough[i]['id'])
pick = S.get('shorts') or pick
topic = S.get('topic', '')
art = S.get('article') or ('an' if topic[:1].lower() in 'aeiou' else 'a')
os.makedirs(os.path.join(BUILD, 'check'), exist_ok=True)
VW, VH = 1080, 1920


def overlay(path, sc):
    surf = skia.Surface(VW, VH)
    c = surf.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    c.drawRect(skia.Rect(0, 0, VW, 640), E.P(shader=E.lin(0, 0, 0, 640, [('#000000', 0.85), ('#000000', 0.0)])))
    c.drawRect(skia.Rect(0, 1260, VW, VH), E.P(shader=E.lin(0, 1260, 0, VH, [('#000000', 0.0), ('#000000', 0.85)])))
    kick = S.get('short_kicker') or S.get('title', '').upper()
    ks = 44
    while E.tw(kick, ks, 'black') > VW - 80 and ks > 26:
        ks -= 2
    E.text(c, kick, VW / 2, 200, ks, 'black', '#d7dce6')
    lab = (sc.get('tag') or 'LEVEL %d' % sc['level']).upper()
    ls = 190
    while E.tw(lab, ls, 'anton') > VW - 80 and ls > 90:
        ls -= 10
    E.text(c, lab, VW / 2, 420, ls, 'anton', E.YEL, stroke=10, stroke_col='#05070d')
    name = sc['name'].upper()
    size = 74
    while E.tw(name, size, 'black') > VW - 120 and size > 40:
        size -= 4
    E.text(c, name, VW / 2, 530, size, 'black', '#ffffff', stroke=8, stroke_col='#05070d')
    cta = (S.get('short_cta') or 'FULL VIDEO ON THE CHANNEL').upper()
    w = E.tw(cta, 48, 'black')
    E.rrect(c, VW / 2 - w / 2 - 34, 1440, VW / 2 + w / 2 + 34, 1530, 45, E.P('#e0463d'))
    E.text(c, cta, VW / 2, 1503, 48, 'black', '#ffffff')
    E.text(c, CHANNEL['handle'], VW / 2, 1620, 44, 'bold', '#d7dce6')
    surf.makeImageSnapshot().save(path, skia.kPNG)


CARD_S = 2.3  # seconds the title card stays over the middle of the frame


def card(path, sc):
    """Title card over the middle of the frame for the first CARD_S seconds (Dec 18, 2026). A Short starts in the
    middle of the video, and the header above sits where nobody looks, so the first thing a viewer sees in the
    middle of the screen is what the video is about and which part this is."""
    surf = skia.Surface(VW, VH)
    c = surf.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    c.drawRect(skia.Rect(0, 700, VW, 1220), E.P('#05070d', a=0.9))
    subj = (sc.get('short_card') or S.get('short_card') or S.get('short_kicker') or S.get('title', '')).upper()
    ss = 104
    while E.tw(subj, ss, 'anton') > VW - 90 and ss > 56:
        ss -= 4
    if E.tw(subj, ss, 'anton') > VW - 90:  # still too wide: two lines
        words = subj.split()
        half = len(words) // 2
        E.text(c, ' '.join(words[:half]), VW / 2, 880, ss, 'anton', '#ffffff', stroke=8, stroke_col='#05070d')
        E.text(c, ' '.join(words[half:]), VW / 2, 880 + ss, ss, 'anton', '#ffffff', stroke=8, stroke_col='#05070d')
        y = 880 + ss * 2 + 30
    else:
        E.text(c, subj, VW / 2, 930, ss, 'anton', '#ffffff', stroke=8, stroke_col='#05070d')
        y = 1060
    part = ('%s: %s' % (sc.get('tag') or 'LEVEL %d' % sc['level'], sc['name'])).upper()
    ps = 64
    while E.tw(part, ps, 'black') > VW - 110 and ps > 36:
        ps -= 4
    E.text(c, part, VW / 2, y, ps, 'black', E.YEL, stroke=6, stroke_col='#05070d')
    surf.makeImageSnapshot().save(path, skia.kPNG)


shorts = []
for k, sid in enumerate(pick[:N], 1):
    sc = by_id[sid]
    start = sc['start']
    end = sc['end'] - 0.25
    if end - start > 58:  # cut at the last line that ends before 58 s
        ends = [l['start'] + l['dur'] + 0.6 for l in sc['lines'] if l['start'] + l['dur'] + 0.6 - start <= 58]
        end = ends[-1] if ends else start + 58
    dur = round(end - start, 2)
    ov = os.path.join(BUILD, 'short%d_overlay.png' % k)
    overlay(ov, sc)
    cd = os.path.join(BUILD, 'short%d_card.png' % k)
    card(cd, sc)
    out = os.path.join(BUILD, 'short%d.mp4' % k)
    fc = ('[0:v]split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=28:4,eq=brightness=-0.22[bg];'
          '[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2[v1];[v1][1:v]overlay=0:0[v2];'
          '[2:v]format=rgba,fade=t=out:st=%.2f:d=0.35:alpha=1[cd];[v2][cd]overlay=0:0:eof_action=pass,'
          'fade=t=in:st=0:d=0.25,fade=t=out:st=%.2f:d=0.35,format=yuv420p[v]' % (CARD_S - 0.35, dur - 0.35))
    run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '%.3f' % start, '-t', '%.3f' % dur, '-i', final, '-i', ov,
         '-loop', '1', '-t', '%.2f' % CARD_S, '-framerate', '30', '-i', cd,
         '-filter_complex', fc, '-map', '[v]', '-map', '0:a',
         '-af', 'afade=t=in:st=0:d=0.2,afade=t=out:st=%.2f:d=0.35' % (dur - 0.35),
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-r', '30', '-c:a', 'aac', '-b:a', '128k', '-ar', '48000',
         '-movflags', '+faststart', out])
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '%.2f' % min(dur / 2, 6), '-i', out, '-frames:v', '1',
                    '-vf', 'scale=540:-2', os.path.join(BUILD, 'check', 'short%d.jpg' % k)])
    title = '%s %s: %s #shorts' % (S.get('title', '').rstrip('?') + '?', (sc.get('tag') or '').title(), sc['name'])
    if len(title) > 100:
        title = '%s: %s #shorts' % ((sc.get('tag') or '').title(), sc['name'])
    shorts.append({'file': 'short%d.mp4' % k, 'scene': sid, 'level': sc['level'], 'duration_s': dur,
                   'title': title[:100],
                   'description': '%s: %s. One part of "%s".' % ((sc.get('tag') or '').title(), sc['name'], S.get('title', '')),
                   'tags': ['shorts', 'what if', topic.lower()]})
    print(out, '%.1fs' % dur)
json.dump(shorts, open(os.path.join(BUILD, 'shorts.json'), 'w'), indent=1, ensure_ascii=False)
print('Look at build/check/short1.jpg .. short%d.jpg' % len(shorts))
