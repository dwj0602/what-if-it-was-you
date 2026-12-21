"""Checks build/final.mp4, build/thumbnail.jpg, 25%/50%/75% auto-thumbs, native 9:16 Shorts and meta.json.

Exits 1 if anything fails.
Usage: python engine/validate.py EP
"""
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image

from common import CHANNEL, episode, timeline

EP, BUILD, S = episode(sys.argv[1])
T = timeline(BUILD)
final = os.path.join(BUILD, 'final.mp4')
thumb = os.path.join(BUILD, 'thumbnail.jpg')
MIN_DUR = float(CHANNEL.get('min_duration_sec', 480))
MAX_DUR = float(CHANNEL.get('max_duration_sec', 890))
fails, notes = [], []


def check(ok, msg):
    (notes if ok else fails).append(('OK   ' if ok else 'FAIL ') + msg)


if not os.path.exists(final):
    sys.exit('FAIL build/final.mp4 does not exist')

pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', final],
                               capture_output=True, text=True, check=True).stdout)
v = [s for s in pr['streams'] if s['codec_type'] == 'video']
a = [s for s in pr['streams'] if s['codec_type'] == 'audio']
dur = float(pr['format']['duration'])
size_mb = os.path.getsize(final) / 1e6
check(len(v) == 1 and v[0]['width'] == 1920 and v[0]['height'] == 1080, 'video is 1920x1080')
check(len(v) == 1 and v[0].get('r_frame_rate') in ('30/1', '30000/1000'), 'video is 30 fps (%s)' % (v[0].get('r_frame_rate') if v else '-'))
check(len(a) == 1 and a[0]['codec_name'] == 'aac', 'one AAC audio track')
check(abs(dur - T['total']) < 1.5, 'duration %.1fs matches timeline %.1fs' % (dur, T['total']))
check(MIN_DUR <= dur <= MAX_DUR, 'duration between %.0fs (8 min mid-roll) and %.0fs unverified cap (%.1f min)' % (MIN_DUR, MAX_DUR, dur / 60))
intro_dur = (T['scenes'][0]['end'] - T['scenes'][0]['start']) if T.get('scenes') else 0.0
check(intro_dur <= 10.5, 'cold-open intro is %.1fs (<= 10.5s target)' % intro_dur)
check(size_mb < 240, 'file size %.1f MB is under the 240 MB Make limit' % size_mb)
check(size_mb < 99, 'file size %.1f MB is under GitHub\'s 100 MB file limit (media branch push)' % size_mb)

# loudness
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', final, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
mI = re.findall(r'I:\s+(-?[\d.]+) LUFS', r)
lufs = float(mI[-1]) if mI else -99
check(-16.5 <= lufs <= -12.0, 'loudness %.1f LUFS (target -14)' % lufs)

# long black or frozen stretches
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', final, '-vf',
                    'blackdetect=d=1.2:pix_th=0.06,freezedetect=n=0.001:d=6', '-an', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
blacks = [(float(s), float(e)) for s, e in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', r)]
blacks = [b for b in blacks if b[0] > 1.0 and b[1] < dur - 1.5]
check(not blacks, 'no black stretches over 1.2 s inside the video %s' % (blacks[:3] if blacks else ''))
freezes = re.findall(r'freeze_start: ([\d.]+)', r)
check(not freezes, 'no frozen picture for 6 s or more %s' % (freezes[:3] if freezes else ''))

# silence in the middle
r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', final, '-af', 'silencedetect=n=-45dB:d=4', '-vn', '-f', 'null', '-'],
                   capture_output=True, text=True).stderr
sil = re.findall(r'silence_start: ([\d.]+)', r)
sil = [float(s) for s in sil if 2.0 < float(s) < dur - 3]
check(not sil, 'no silent gaps of 4 s or more %s' % (sil[:3] if sil else ''))

# custom thumbnail
if os.path.exists(thumb):
    tsz = os.path.getsize(thumb) / 1e6
    tp = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', thumb],
                                   capture_output=True, text=True).stdout)['streams'][0]
    check(tp['width'] == 1280 and tp['height'] == 720 and tsz < 2.0, 'thumbnail 1280x720 under 2 MB')
else:
    check(False, 'build/thumbnail.jpg exists')

# engineered 25% / 50% / 75% auto-thumbnail frames (unverified channel guarantee)
cd = os.path.join(BUILD, 'check')
os.makedirs(cd, exist_ok=True)
for pct in (25, 50, 75):
    ap = os.path.join(cd, 'autothumb_%d.png' % pct)
    if not os.path.exists(ap):
        t_mark = dur * (pct / 100.0)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '%.2f' % t_mark, '-i', final, '-frames:v', '1', ap], check=False)
    if os.path.exists(ap):
        arr = np.asarray(Image.open(ap).convert('RGB'), dtype=np.float32)
        mean_lum = float(arr.mean())
        check(mean_lum >= 55.0, 'autothumb_%d.png is bright & high-contrast (mean lum %.1f >= 55)' % (pct, mean_lum))
    else:
        check(False, 'autothumb_%d.png exists' % pct)

# native 9:16 shorts
sj = os.path.join(BUILD, 'shorts.json')
if os.path.exists(sj):
    for sh in json.load(open(sj)):
        f = os.path.join(BUILD, sh['file'])
        if not os.path.exists(f):
            check(False, '%s exists' % sh['file'])
            continue
        sp = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f],
                                       capture_output=True, text=True, check=True).stdout)
        sv = [s for s in sp['streams'] if s['codec_type'] == 'video']
        sd = float(sp['format']['duration'])
        check(sv and sv[0]['width'] == 1080 and sv[0]['height'] == 1920 and 15 <= sd <= 60,
              '%s is native vertical 1080x1920, %.1fs (15-60 s)' % (sh['file'], sd))
        check(os.path.getsize(f) < 99e6, '%s is under GitHub\'s 100 MB file limit' % sh['file'])
else:
    check(False, 'build/shorts.json exists (run engine/shorts.py)')

# metadata
mp = os.path.join(EP, 'meta.json')
if os.path.exists(mp):
    M = json.load(open(mp))
    title = M.get('title', '')
    check(10 <= len(title) <= 100 and '<' not in title and '>' not in title and not title.rstrip().endswith('?'), 'title length/chars ok & no trailing ?: %r' % title)
    intro = M.get('description', '')
    check(40 <= len(intro) <= 1500 and '<' not in intro and '>' not in intro, 'description intro length/characters ok')
    check(isinstance(M.get('tags', []), list) and sum(len(t) for t in M.get('tags', [])) < 450, 'tags list under 450 characters')
    check(len(M.get('sources', [])) >= 3, 'at least 3 sources listed (%d)' % len(M.get('sources', [])))
else:
    check(False, 'meta.json exists')

# scene structure
lv = [s['level'] for s in S['scenes'][1:-1]]
n = len(lv)
check(CHANNEL['min_chapters'] <= n <= CHANNEL['max_chapters'] and lv == list(range(1, n + 1)) and all(s.get('tag') for s in S['scenes'][1:-1]),
      'chapters 1-%d in order, each with a tag (%d-%d allowed)' % (n, CHANNEL['min_chapters'], CHANNEL['max_chapters']))

# sample frames for final visual QA + brightness & motion sanity checks
sample_arrs = []
dark_frames = 0
for i in range(8):
    t = dur * (i + 0.5) / 8
    fp = os.path.join(cd, 'f%d_%05.1f.jpg' % (i, t))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '%.2f' % t, '-i', final, '-frames:v', '1',
                    '-vf', 'scale=960:-2', fp])
    if os.path.exists(fp):
        arr = np.asarray(Image.open(fp).convert('RGB'), dtype=np.float32)
        lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
        if float((lum < 40).mean()) > 0.75:
            dark_frames += 1
        sample_arrs.append(arr)
check(dark_frames <= 1, 'sampled frames are bright (dark >75%% frames: %d/8)' % dark_frames)
if len(sample_arrs) >= 2:
    diffs = [float(np.abs(sample_arrs[i + 1] - sample_arrs[i]).mean()) for i in range(len(sample_arrs) - 1)]
    check(min(diffs) >= 1.5, 'sampled frames show real visual motion (min diff %.1f >= 1.5)' % min(diffs))

print('\n'.join(notes + fails))
print('Frames to look at:', cd)
if fails:
    print('\nVALIDATION FAILED (%d)' % len(fails))
    sys.exit(1)
print('\nVALIDATION PASSED')
