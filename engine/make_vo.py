"""Voiceover: one TTS clip per script line (Gemini 3.8 Flash TTS with Kokoro fallback), then build/timeline.json.

Usage: python engine/make_vo.py episodes/epNN-slug
"""
import json
import os
import sys

import numpy as np
import soundfile as sf

from common import CHANNEL, MODELS, episode

ep, build, S = episode(sys.argv[1])
import tts  # noqa: E402

SR = 24000
MAX_DUR = float(CHANNEL.get('max_duration_sec', 890))
os.makedirs(os.path.join(build, 'vo'), exist_ok=True)
groups = [[ln[0] for ln in sc['lines']] for sc in S['scenes']]
engine, clips = tts.synth_all([t for g in groups for t in g], S, MODELS, groups=groups)
print('VOICE ENGINE:', engine, flush=True)
clips = iter(clips)

# Safe against empty chapters (fixes Dec 20 crash on standalone/door Shorts)
chapters = [sc for sc in S['scenes'] if sc.get('level', 0) >= 1 and sc['id'] != S['scenes'][-1]['id']]
last_level = max((sc['level'] for sc in chapters), default=1)


def trim(x, thr=0.004):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(0.025 * SR))
    b = min(len(x), idx[-1] + int(0.05 * SR))
    return x[a:b]


def cap_of(ln):
    return ln[1] if len(ln) > 1 and ln[1] else ln[0]


def dramatic(ln):
    c = cap_of(ln)
    return len(c.split()) <= 3 or (len(ln) > 2 and ln[2] == 'beat')


tl = {'sr': SR, 'title': S.get('title', ''), 'voice_engine': engine, 'scenes': []}
t = 0.0
for si, sc in enumerate(S['scenes']):
    # 0.25s lead on cold open so the hook hits immediately (0-3s retention rule)
    if sc['id'] == S['scenes'][0]['id']:
        lead = 0.20
    elif sc['id'] == S['scenes'][-1]['id']:
        lead = 0.30
    else:
        lead = 0.55
    start = t
    cur = t + lead
    lines = []
    for li, ln in enumerate(sc['lines']):
        cap = cap_of(ln)
        s = trim(next(clips))
        fn = os.path.join(build, 'vo', '%02d_%02d.wav' % (si, li))
        sf.write(fn, s, SR)
        d = len(s) / SR
        lines.append({'file': fn, 'start': round(cur, 3), 'dur': round(d, 3), 'cap': cap})
        nxt = sc['lines'][li + 1] if li + 1 < len(sc['lines']) else None
        gap = 0.42 if (dramatic(ln) or (nxt is not None and dramatic(nxt))) else 0.18
        cur += d + gap
        print(si, li, round(d, 2), cap[:60], flush=True)
    default_tail = 0.45 if (si == 0 or si == len(S['scenes']) - 1) else (0.80 if sc.get('level') == last_level else 0.55)
    end = cur - 0.18 + float(sc.get('tail', default_tail))
    tl['scenes'].append({
        'id': sc['id'], 'level': sc.get('level', 0), 'name': sc.get('name', ''),
        'tag': sc.get('tag'), 'close': sc['id'] == S['scenes'][-1]['id'],
        'fact': sc.get('fact'), 'fact_at': sc.get('fact_at'),
        'start': round(start, 3), 'end': round(end, 3), 'lines': lines,
    })
    t = end
tl['total'] = round(t, 3)
json.dump(tl, open(os.path.join(build, 'timeline.json'), 'w'), indent=1)
print('TOTAL %.1f s (max cap %.0f s)' % (t, MAX_DUR))
if t > MAX_DUR:
    print('!! WARNING: timeline %.1fs exceeds max_duration_sec %.0fs' % (t, MAX_DUR), flush=True)
