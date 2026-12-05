"""Music + sound effects + voice -> build/mix.wav (48 kHz).

Usage: python engine/mix.py EP

Generated music (Am-F-C-G pad, bass, plucked arpeggio) ducks under the voice. Standard effects are automatic:
whoosh + boom on every level change and on the title line, a ding on every fact card.
Episode-specific effects go in EP/sfx.py (optional), see episodes/ep01-astronaut/sfx.py:
    DRIVE(L, D) -> [(start, end), ...]   kick/hat "drive" spans for big moments (liftoffs, races, chases)
    ARP_QUIET = ('scene_id', line)       arpeggio drops out from this line until the close (default: middle of level 10)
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


def L(sid, i):
    return S[sid]['lines'][i]['start']


def D(sid, i):
    return S[sid]['lines'][i]['dur']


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
CH = [
    [110.0, 220.0, 261.63, 329.63],   # Am
    [87.31, 174.61, 220.0, 261.63],   # F
    [130.81, 196.0, 261.63, 329.63],  # C
    [98.0, 196.0, 246.94, 293.66],    # G
]
CL = 4.0
pad = np.zeros(N, np.float32)
bass = np.zeros(N, np.float32)
nseg = int(TOTAL / CL) + 2
for s_ in range(nseg):
    t0 = s_ * CL - 0.8
    d = CL + 1.6
    t = tt(d)
    win = np.ones_like(t)
    fade = int(1.6 * SR)
    ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fade))
    win[:fade] = ramp
    win[-fade:] = ramp[::-1]
    chord = CH[s_ % 4]
    seg = np.zeros_like(t)
    for f in chord[1:]:
        for det in (-0.0018, 0.0018):
            ff = f * (1 + det)
            ph = rng.random() * 6.28
            for h in range(1, 6):
                seg += (1.0 / h ** 1.7) * np.sin(2 * np.pi * ff * h * t + ph * h)
    seg *= (1 + 0.08 * np.sin(2 * np.pi * 0.25 * t))
    put(pad, (seg * win * 0.05).astype(np.float32), max(0, t0))
    b = np.sin(2 * np.pi * chord[0] * t) + 0.3 * np.sin(2 * np.pi * chord[0] * 2 * t)
    put(bass, (np.tanh(1.5 * b) * win * 0.09).astype(np.float32), max(0, t0))
pad = lp(pad, 2600).astype(np.float32)

# arpeggio plucks
arp = np.zeros(N, np.float32)
step = 0.5
pat = [0, 1, 2, 1, 3, 2, 1, 2]
pl = tt(1.2)
pluck_env = np.exp(-pl / 0.32)
nstep = int(TOTAL / step)
for i in range(nstep):
    t0 = i * step
    chord = CH[int(t0 / CL) % 4]
    f = chord[1 + pat[i % 8] % 3] * 2
    if pat[i % 8] == 3:
        f = chord[1] * 4
    x = (np.sin(2 * np.pi * f * pl) + 0.25 * np.sin(2 * np.pi * 2 * f * pl)) * pluck_env * 0.07
    put(arp, x.astype(np.float32), t0)


def gate(on_spans, fade=1.5):
    g = np.zeros(N, np.float32)
    for a, b in on_spans:
        i, j = int(a * SR), int(b * SR)
        g[i:j] = 1.0
    k = int(fade * SR)
    return movavg(g, k)


first = T['scenes'][0]
ttl = first['lines'][-1]['start'] - 0.1
levels = [s for s in T['scenes'] if s['level'] >= 1 and not s.get('close')]
lastlvl = levels[-1]
closing = [s for s in T['scenes'] if s.get('close')]
quiet_sid, quiet_li = getattr(CUES, 'ARP_QUIET', (lastlvl['id'], len(lastlvl['lines']) // 2))
quiet_t = L(quiet_sid, quiet_li)
arp_on = gate([(ttl, quiet_t)] + ([(closing[0]['start'], TOTAL)] if closing else []))
pad_g = gate([(0, TOTAL - 1.2)], fade=2.5)

# drive layer (kick + hat) for big moments
drive = np.zeros(N, np.float32)
kt = tt(0.35)
kick = np.sin(2 * np.pi * (45 + 80 * np.exp(-kt / 0.04)) * kt) * np.exp(-kt / 0.12)
hat = hp(rng.standard_normal(int(0.05 * SR)), 7000) * np.exp(-tt(0.05) / 0.012)
drive_spans = CUES.DRIVE(L, D) if CUES is not None and hasattr(CUES, 'DRIVE') else []
for (a, b) in drive_spans:
    t0 = a
    while t0 < b:
        put(drive, kick.astype(np.float32) * 0.35, t0)
        put(drive, hat.astype(np.float32) * 0.06, t0 + 0.25)
        t0 += 0.5

music = (pad * pad_g + bass * pad_g + arp * arp_on)
ir_t = tt(2.2)
ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.55)
ir = lp(ir, 5000)
ir /= np.sqrt(np.sum(ir ** 2))
wet = oaconvolve(music, ir.astype(np.float32))[:N] * 0.35
music = (music + wet).astype(np.float32) + drive
music *= duck.astype(np.float32)
act = env_s > 0.3
v_rms = float(np.sqrt(np.mean(voice[act] ** 2)))
m_rms = float(np.sqrt(np.mean(music[act] ** 2)))
music *= (0.2 * v_rms) / (m_rms + 1e-9)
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
