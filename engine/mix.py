"""Music + sound effects + voice -> build/mix.wav (48 kHz).

Usage: python engine/mix.py EP

Music: real tracks from the private channel-music repo (engine/tracks.py) when it is cloned next to this repo;
otherwise generated beat-driven music (engine/score.py; style from channel.json "music"). Music ducks under the voice. Standard effects are automatic:
whoosh + boom on every level change and on the title line, a ding on every fact card.
Episode-specific effects go in EP/sfx.py (optional), see episodes/ep01-astronaut/sfx.py:
    DRIVE(L, D) -> [(start, end), ...]   kick/hat "drive" spans for big moments (liftoffs, races, chases)
    ARP_QUIET = ('scene_id', line)       optional: the top line (arp/stabs) drops out from this line until the close
    STOPS(L, D) -> [(start, end), ...]   optional extra spans where drums and bass stop (punch lines get one automatically)
    MUSIC = 'thriller'                   optional: override the channel's music style for this episode
    def cues(m): ...                     m.put(m.whoosh(), m.L('scene', 3)), m.boom(), m.ding(), m.beep(), m.rumble(d),
                                         m.clunk(), m.splash(), m.buzz(), m.popfx(), m.crackle(d)
"""
import importlib
import json
import os
import sys
import types

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt, oaconvolve

from common import episode, timeline

EP, BUILD, SCRIPT = episode(sys.argv[1])
try:
    CUES = importlib.import_module('sfx')
except ModuleNotFoundError:
    CUES = None
SR = 48000
T = timeline(BUILD)
TOTAL = T['total'] + 0.6
N = int(TOTAL * SR)
rng = np.random.default_rng(7)
S = {s['id']: s for s in T['scenes']}


def _line(sid, i):
    # Gemini-written sfx.py sometimes asks for a line that a scene does not have (e.g. L('open', 1) on a
    # one-line cold open of a Door Short). Clamp to the nearest real line instead of crashing the whole build.
    lines = S[sid]['lines']
    i = int(i)
    if i < 0:
        i = max(0, len(lines) + i)
    return lines[min(i, len(lines) - 1)]


def L(sid, i):
    return _line(sid, i)['start']


def D(sid, i):
    return _line(sid, i)['dur']


def movavg(x, k):
    k = max(1, int(k))
    c = np.cumsum(np.concatenate([np.zeros(1), x.astype(np.float64)]))
    y = (c[k:] - c[:-k]) / k
    pad_l = k // 2
    out = np.empty(len(x), np.float32)
    out[:] = y[-1] if len(y) else 0
    out[pad_l:pad_l + len(y)] = y
    out[:pad_l] = y[0]
    return out


def put(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    if i < 0:
        # Clip starts before t=0 (e.g. title whoosh on a one-line cold open such as a Door Short):
        # drop the part before the start and place the rest at index 0, so numpy never negative-indexes.
        x = x[-i:]
        i = 0
        if len(x) == 0:
            return
    j = min(len(buf), i + len(x))
    buf[i:j] += g * x[:j - i]


def tt(d):
    return np.arange(int(d * SR)) / SR


def bp(x, lo, hi, order=2):
    sos = butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    return sosfilt(sos, x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, btype='low', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, btype='high', fs=SR, output='sos'), x)


# ---------------- voice ----------------
voice = np.zeros(N, np.float32)
for sc in T['scenes']:
    for ln in sc['lines']:
        x, sr = sf.read(ln['file'], dtype='float32')
        x = resample_poly(x, SR, sr).astype(np.float32)
        put(voice, x, ln['start'])
voice *= 0.89 / (np.max(np.abs(voice)) + 1e-9)

# voice envelope for ducking
env = np.abs(voice)
env = lp(env, 6.0, 1)
env = np.clip(env / (np.percentile(env[env > 1e-4], 90) + 1e-9), 0, 1)
# slow release
k = int(0.35 * SR)
env = np.maximum.accumulate(env[::-1].reshape(-1)[::-1]) if False else env
env_s = movavg(env, k)
duck = 1.0 - 0.55 * np.clip(env_s * 1.6, 0, 1)

# ---------------- music ----------------
# Beat-driven score (engine/score.py), Dec 13, 2026: Daniel found the old slow ambient pad sleepy and asked for
# engaging music. Style per channel: channel.json "music" (tech, hype, thriller, uplift).
import score  # noqa: E402

try:
    from common import CHANNEL as _CH
except ImportError:
    _CH = {}
STYLE = getattr(CUES, 'MUSIC', None) or _CH.get('music') or 'thriller'


def _is_close(s):
    return bool(s.get('close'))


first = T['scenes'][0]
ttl = max(0.0, first['lines'][-1]['start'] - 0.1)
levels = [s for s in T['scenes'] if s['level'] >= 1 and not _is_close(s)]
lastlvl = levels[-1] if levels else T['scenes'][-1]
closing = [s for s in T['scenes'] if _is_close(s)]
bounds = [ttl + 0.25] + [s['start'] for s in T['scenes'][1:]]
# punch lines (3 words or fewer, or marked "beat"): the beat stops under them
stops = []
for sc in T['scenes']:
    for ln in sc['lines']:
        if len(ln['cap'].split()) <= 3:
            stops.append((ln['start'] - 0.12, ln['start'] + ln['dur'] + 0.15))
stops += list(getattr(CUES, 'STOPS', lambda L, D: [])(L, D)) if CUES is not None else []
quiet = []
if CUES is not None and hasattr(CUES, 'ARP_QUIET'):
    qs, qi = CUES.ARP_QUIET
    quiet.append((L(qs, qi), closing[0]['start'] if closing else TOTAL))
drive_spans = CUES.DRIVE(L, D) if CUES is not None and hasattr(CUES, 'DRIVE') else []
import tracks  # noqa: E402


def gate(on_spans, fade=1.5):
    g = np.zeros(N, np.float32)
    for a, b in on_spans:
        i, j = int(a * SR), int(b * SR)
        g[i:j] = 1.0
    k = int(fade * SR)
    return movavg(g, k)


end_g = gate([(0, TOTAL - 1.0)], fade=1.2)
BED, USED = tracks.bed(EP, N, SR)
if BED is not None:
    # real tracks (YouTube Audio Library, Dec 13, 2026): dip under punch lines so they land
    print('music tracks', ', '.join(USED))
    dip = np.ones(N, np.float32)
    for a, b in stops:
        dip[max(0, int(a * SR)):max(0, int(b * SR))] = 0.35
    dip = movavg(dip, int(0.08 * SR))
    music = (BED * dip * end_g).astype(np.float32)
    duck = 1.0 - 0.5 * np.clip(env_s * 1.6, 0, 1)
    MUSIC_LEVEL = 0.22
else:
    stems, STY = score.render(STYLE, N, SR, bounds, ttl + 0.25, breaks=True, stops=stops, quiet=quiet,
                              drive=drive_spans, rng=rng, end_t=TOTAL)
    print('music style', STYLE, STY['bpm'], 'bpm (no tracks found, generated score)')
    music = (stems['drums'] * 1.0 + stems['bass'] * 0.9 + stems['top'] * 0.8 + stems['pad'] * 0.55 + stems['fx'] * 0.6)
    ir_t = tt(1.4)
    ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.35)
    ir = lp(ir, 6000)
    ir /= np.sqrt(np.sum(ir ** 2))
    melodic = stems['top'] * 0.8 + stems['pad'] * 0.55
    wet = oaconvolve(melodic, ir.astype(np.float32))[:N] * 0.25
    music = (music + wet).astype(np.float32) * end_g
    # lighter ducking than before so the beat keeps moving under the voice
    duck = 1.0 - 0.42 * np.clip(env_s * 1.6, 0, 1)
    MUSIC_LEVEL = 0.26
music *= duck.astype(np.float32)
act = env_s > 0.3
v_rms = float(np.sqrt(np.mean(voice[act] ** 2)))
m_rms = float(np.sqrt(np.mean(music[act] ** 2)))
music *= (MUSIC_LEVEL * v_rms) / (m_rms + 1e-9)
print('voice active rms', v_rms, 'music active rms before', m_rms)

# ---------------- sfx ----------------
sfx = np.zeros(N, np.float32)


def whoosh(d=0.8, bright=1.0):
    n = rng.standard_normal(int(d * SR))
    t = tt(d)
    u = t / d
    e = np.sin(np.pi * u ** 0.7) ** 2
    lo_ = lp(n, 700)
    hi_ = bp(n, 1500, 6000)
    w = np.clip(np.sin(np.pi * u), 0, 1) * bright
    return ((lo_ * (1 - w) + hi_ * w) * e * 0.5).astype(np.float32)


def boom(d=1.4):
    t = tt(d)
    f = 38 + 30 * np.exp(-t / 0.15)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.45)
    x += lp(rng.standard_normal(len(t)), 300) * np.exp(-t / 0.08) * 0.6
    return (x * 0.7).astype(np.float32)


def ding(f=1568, d=1.6):
    t = tt(d)
    x = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t) + 0.25 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t / 0.35)
    return (x * 0.18).astype(np.float32)


def beep(f=880, d=0.18):
    t = tt(d)
    x = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sin(2 * np.pi * f * t) * 0.5
    x *= np.minimum(1, (d - t) / 0.03) * np.minimum(1, t / 0.005)
    return (lp(x, 3000) * 0.18).astype(np.float32)


def rumble(d):
    t = tt(d)
    n = rng.standard_normal(len(t))
    lo_ = lp(n, 120, 4) * 6
    cr = bp(n, 300, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t + 3 * np.sin(2 * np.pi * 1.3 * t)))
    e = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 1.0)
    return (np.tanh((lo_ + cr * 0.8) * 0.6) * e * 0.55).astype(np.float32)


def clunk():
    t = tt(0.45)
    x = np.sin(2 * np.pi * 85 * t) * np.exp(-t / 0.09) + bp(rng.standard_normal(len(t)), 2000, 5000) * np.exp(-t / 0.02) * 0.5
    return (x * 0.6).astype(np.float32)


def splash():
    t = tt(1.6)
    x = bp(rng.standard_normal(len(t)), 400, 5000) * np.exp(-t / 0.35) * np.minimum(1, t / 0.02)
    return (x * 0.7).astype(np.float32)


def buzz(d=0.45):
    t = tt(d)
    x = np.tanh(3 * np.sin(2 * np.pi * 160 * t)) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.03)
    return (lp(x, 1200) * 0.22).astype(np.float32)


def popfx():
    t = tt(0.12)
    f = 500 + 700 * t / 0.12
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.04)
    return (x * 0.3).astype(np.float32)


def crackle(d):
    t = tt(d)
    x = np.zeros(len(t))
    idx = rng.integers(0, len(t), int(d * 25))
    x[idx] = rng.uniform(-1, 1, len(idx))
    x = bp(x, 800, 6000) * 4
    return (x * 0.12 + lp(rng.standard_normal(len(t)), 400) * 0.03).astype(np.float32)


for sc in T['scenes']:
    if sc['level'] >= 1 and not sc.get('close'):
        put(sfx, whoosh(0.8), sc['start'] - 0.35, 0.8)
        put(sfx, boom(), sc['start'] + 0.04, 0.9)

put(sfx, whoosh(0.9), ttl - 0.3, 0.7)
put(sfx, boom(), ttl + 0.25, 0.8)

for sc in T['scenes']:
    fi = sc.get('fact_at')
    if fi is not None and sc.get('fact'):
        put(sfx, ding(), L(sc['id'], fi) + 0.25, 1.0)

if CUES is not None and hasattr(CUES, 'cues'):
    m = types.SimpleNamespace(put=lambda x, t, g=1.0: put(sfx, x, t, g), L=L, D=D, S=S, T=T, SR=SR, rng=rng,
                              whoosh=whoosh, boom=boom, ding=ding, beep=beep, rumble=rumble, clunk=clunk,
                              splash=splash, buzz=buzz, popfx=popfx, crackle=crackle)
    CUES.cues(m)

mixm = voice + music * 1.0 + sfx * 0.55
mixm = np.tanh(mixm * 0.95) / np.tanh(0.95)
mixm *= 0.92 / (np.max(np.abs(mixm)) + 1e-9)
d = int(0.012 * SR)
right = np.concatenate([np.zeros(d, np.float32), (music * 0.25)[:-d]]) - music * 0.25
st = np.stack([mixm, mixm + right * 0.0], axis=1)
sf.write(os.path.join(BUILD, 'mix.wav'), st.astype(np.float32), SR, subtype='FLOAT')
print('mix.wav', TOTAL, 'peak', float(np.max(np.abs(st))), 'music rms', float(np.sqrt(np.mean(music ** 2))), 'voice rms', float(np.sqrt(np.mean(voice ** 2))))
