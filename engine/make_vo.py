"""Voiceover: one Kokoro TTS clip per script line, then build/timeline.json with exact timings.

Usage: python engine/make_vo.py episodes/epNN-slug

Line format in script.json: ["text the voice says", "caption text (optional)"].
Spell numbers out in the first string ("three hundred and seventy"), use digits in the caption ("370").
Short lines (3 words or fewer, like "Ever." or "Right now.") get a longer dramatic pause around them.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

from common import MODELS, episode

ep, build, S = episode(sys.argv[1])
from kokoro_onnx import Kokoro  # noqa: E402

SR = 24000
k = Kokoro(os.path.join(MODELS, 'kokoro-v1.0.onnx'), os.path.join(MODELS, 'voices-v1.0.bin'))
voice = S.get('voice', 'af_heart')
speed = float(S.get('speed', 0.94))
os.makedirs(os.path.join(build, 'vo'), exist_ok=True)
chapters = [sc for sc in S['scenes'] if sc['level'] >= 1 and sc['id'] != S['scenes'][-1]['id']]
last_level = max(sc['level'] for sc in chapters)


def trim(x, thr=0.004):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(0.03 * SR))
    b = min(len(x), idx[-1] + int(0.06 * SR))
    return x[a:b]


def cap_of(ln):
    return ln[1] if len(ln) > 1 and ln[1] else ln[0]


def dramatic(ln):
    c = cap_of(ln)
    return len(c.split()) <= 3 or (len(ln) > 2 and ln[2] == 'beat')


tl = {'sr': SR, 'title': S.get('title', ''), 'scenes': []}
t = 0.0
for si, sc in enumerate(S['scenes']):
    lead = 0.6 if sc['id'] == S['scenes'][0]['id'] else (1.0 if sc['id'] == S['scenes'][-1]['id'] else 1.2)  # was 1.5: voice starts sooner after the chapter slam (Dec 13, 2026)
    start = t
    cur = t + lead
    lines = []
    for li, ln in enumerate(sc['lines']):
        say = ln[0]
        cap = cap_of(ln)
        s, sr = k.create(say, voice=voice, speed=speed, lang='en-us')
        s = trim(np.asarray(s, dtype=np.float32))
        fn = os.path.join(build, 'vo', '%02d_%02d.wav' % (si, li))
        sf.write(fn, s, SR)
        d = len(s) / SR
        lines.append({'file': fn, 'start': round(cur, 3), 'dur': round(d, 3), 'cap': cap})
        nxt = sc['lines'][li + 1] if li + 1 < len(sc['lines']) else None
        gap = 0.6 if (dramatic(ln) or (nxt is not None and dramatic(nxt))) else 0.26  # tighter pacing, Dec 13, 2026 (was 0.7 / 0.38)
        cur += d + gap
        print(si, li, round(d, 2), cap[:60], flush=True)
    default_tail = 1.6 if (si == 0 or sc['level'] == last_level) else 0.9
    end = cur - 0.3 + float(sc.get('tail', default_tail))
    tl['scenes'].append({'id': sc['id'], 'level': sc['level'], 'name': sc['name'], 'tag': sc.get('tag'), 'close': sc['id'] == S['scenes'][-1]['id'], 'fact': sc.get('fact'),
                         'fact_at': sc.get('fact_at'), 'start': round(start, 3), 'end': round(end, 3), 'lines': lines})
    t = end
tl['total'] = round(t, 3)
json.dump(tl, open(os.path.join(build, 'timeline.json'), 'w'), indent=1)
print('TOTAL %.1f s' % t)
