"""Energetic, beat-driven score generator (replaces the slow ambient pad, Dec 13, 2026).

Daniel: "not background music that would make me want to sleep. Needs to be engaging."

Used by mix.py:  music = score.render(STYLE, N, SR, boundaries, title_t, breaks, stops, quiet, drive, rng)
Everything is synthesized here (no samples, no licences). Each channel picks a style in channel.json "music":
  tech      Inside Out: 112 BPM, driving 16th arpeggio, punchy kick, cinematic minor progression
  hype      Ten Levels Up: 124 BPM, four-on-the-floor, offbeat bass, chord stabs, bright and upbeat
  thriller  What If It Was You: 96 BPM, heartbeat kick, ticking hats, pulsing low ostinato, dark
  uplift    What Happens When You Quit: 110 BPM, warm pop beat, bright pluck arpeggio, hopeful major
Structure: every segment (cold open, title line, each chapter, close) starts on bar 1 at its boundary, so the
chapter boom lands on a downbeat. The cold open builds (no snare), the title line drops the full beat, and the last
bar before every chapter breaks down to pad + riser so the "pull" line lands before the next drop. Short punch
lines (3 words or fewer) get a stop: drums and bass drop out under them.
"""
import numpy as np
from scipy.signal import butter, sosfilt

NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8,
        'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}


def hz(n, octv):
    return 440.0 * 2 ** ((NOTE[n] + 12 * (octv + 1) - 69) / 12)


def chord(root, minor, octv=3):
    r = NOTE[root] + 12 * (octv + 1)
    iv = [0, 3, 7] if minor else [0, 4, 7]
    return [440.0 * 2 ** ((r + i - 69) / 12) for i in iv]


STYLES = {
    'tech': dict(bpm=112, prog=[('A', 1), ('F', 0), ('C', 0), ('G', 0)], kick='drive', snare='backbeat',
                 hats='16', bass='8oct', top='arp16', pad=0.6, bright=2600),
    'hype': dict(bpm=124, prog=[('C', 0), ('G', 0), ('A', 1), ('F', 0)], kick='four', snare='clap',
                 hats='offopen', bass='offbeat', top='stab', pad=0.5, bright=3400),
    'thriller': dict(bpm=96, prog=[('D', 1), ('D', 1), ('Bb', 0), ('A', 0)], kick='heart', snare='half',
                     hats='tick', bass='16pulse', top='ostinato', pad=0.8, bright=1800),
    'uplift': dict(bpm=110, prog=[('F', 0), ('C', 0), ('A', 1), ('G', 0)], kick='pop', snare='clap',
                   hats='8', bass='8oct', top='arp8', pad=0.7, bright=3000),
}
ALIASES = {'hopeful': 'uplift', 'default': 'tech', None: 'tech'}


class Synth:
    def __init__(self, SR, rng):
        self.SR = SR
        self.rng = rng

    def tt(self, d):
        return np.arange(max(1, int(d * self.SR))) / self.SR

    def lp(self, x, f, o=2):
        return sosfilt(butter(o, min(f, self.SR / 2 - 100), btype='low', fs=self.SR, output='sos'), x)

    def hp(self, x, f, o=2):
        return sosfilt(butter(o, f, btype='high', fs=self.SR, output='sos'), x)

    def bp(self, x, lo, hi, o=2):
        return sosfilt(butter(o, [lo, hi], btype='band', fs=self.SR, output='sos'), x)

    def saw(self, f, t, ph=0.0):
        return 2.0 * ((f * t + ph) % 1.0) - 1.0

    def kick(self, punch=1.0):
        t = self.tt(0.42)
        f = 48 + 110 * np.exp(-t / 0.035)
        x = np.sin(2 * np.pi * np.cumsum(f) / self.SR) * np.exp(-t / 0.16)
        x += self.hp(self.rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.004) * 0.35 * punch
        return np.tanh(1.6 * x) * 0.9

    def snare(self):
        t = self.tt(0.3)
        n = self.bp(self.rng.standard_normal(len(t)), 1200, 8000) * np.exp(-t / 0.09)
        tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05)
        return (n * 0.8 + tone * 0.5) * 0.8

    def clap(self):
        t = self.tt(0.32)
        n = self.bp(self.rng.standard_normal(len(t)), 900, 6000)
        e = np.zeros(len(t))
        for k, d in enumerate((0.0, 0.011, 0.022)):
            i = int(d * self.SR)
            e[i:] += np.exp(-(t[i:] - d) / (0.008 if k < 2 else 0.11)) * (0.7 if k < 2 else 1.0)
        return n * e * 0.75

    def hat(self, open_=False):
        d = 0.22 if open_ else 0.05
        t = self.tt(d)
        x = self.hp(self.rng.standard_normal(len(t)), 7500) * np.exp(-t / (0.07 if open_ else 0.012))
        return x * (0.45 if open_ else 0.4)

    def tick(self):
        t = self.tt(0.03)
        return self.bp(self.rng.standard_normal(len(t)), 3000, 9000) * np.exp(-t / 0.006) * 0.5

    def bass(self, f, d, cut=700):
        t = self.tt(d)
        x = self.saw(f, t) * 0.6 + np.sin(2 * np.pi * f * t) * 0.7
        x = self.lp(x, cut, 2)
        e = np.minimum(1, t / 0.004) * np.exp(-t / max(0.08, d * 0.9)) * np.minimum(1, (d - t) / 0.01)
        return np.tanh(1.8 * x * e) * 0.55

    def stab(self, fs, d, cut=3000):
        t = self.tt(d)
        x = np.zeros(len(t))
        for f in fs:
            for det in (-0.006, 0.0, 0.006):
                x += self.saw(f * (1 + det), t, self.rng.random())
        x = self.lp(x / (3 * len(fs)), cut, 2)
        e = np.minimum(1, t / 0.003) * np.exp(-t / (d * 0.45)) * np.minimum(1, (d - t) / 0.01)
        return x * e * 0.9

    def pluck(self, f, d=0.35, cut=4000):
        t = self.tt(d)
        x = self.saw(f, t) * 0.5 + np.sin(2 * np.pi * f * t)
        x = self.lp(x, cut, 2)
        return x * np.exp(-t / (d * 0.35)) * np.minimum(1, t / 0.002) * 0.45

    def pad(self, fs, d, cut=1800):
        t = self.tt(d)
        x = np.zeros(len(t))
        for f in fs:
            for det in (-0.004, 0.004):
                x += self.saw(f * 2 * (1 + det), t, self.rng.random())
        x = self.lp(x / (2 * len(fs)), cut, 2)
        fade = min(int(0.25 * self.SR), len(t) // 3)
        w = np.ones(len(t))
        if fade > 1:
            r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fade))
            w[:fade] = r
            w[-fade:] = r[::-1]
        return x * w * 0.35

    def riser(self, d):
        t = self.tt(d)
        u = t / d
        n = self.rng.standard_normal(len(t))
        lo = self.bp(n, 400, 2000)
        hi = self.bp(n, 2500, 9000)
        x = lo * (1 - u) + hi * u
        f = 200 + 900 * u ** 2
        x += 0.25 * np.sin(2 * np.pi * np.cumsum(f) / self.SR)
        return x * u ** 2.2 * 0.5


def render(style, N, SR, boundaries, title_t, breaks=True, stops=(), quiet=(), drive=(), rng=None, end_t=None):
    """Return dict of stems (each float32 array of length N): drums, bass, top, pad, fx.

    boundaries: sorted segment start times (0, title line, chapter starts, close start).
    title_t: time of the title line; before it the cold open "builds" (no snare, kick on 1 only).
    stops: [(a, b)] spans where drums and bass drop out (punch lines).
    quiet: [(a, b)] spans where the top line (arp/stab) is out.
    drive: [(a, b)] spans with extra double-time hats (big moments).
    """
    st = STYLES[ALIASES.get(style, style) if style not in STYLES else style]
    rng = rng if rng is not None else np.random.default_rng(11)
    S = Synth(SR, rng)
    beat = 60.0 / st['bpm']
    bar = 4 * beat
    stems = {k: np.zeros(N, np.float32) for k in ('drums', 'bass', 'top', 'pad', 'fx')}
    end_t = end_t if end_t is not None else N / SR

    def put(k, x, t, g=1.0):
        i = int(t * SR)
        if i >= N or i + len(x) <= 0:
            return
        if i < 0:
            x = x[-i:]
            i = 0
        j = min(N, i + len(x))
        stems[k][i:j] += (g * x[:j - i]).astype(np.float32)

    K = S.kick()
    SN = S.snare()
    CL = S.clap()
    HC = S.hat(False)
    HO = S.hat(True)
    TK = S.tick()

    def in_spans(t, spans):
        return any(a <= t < b for a, b in spans)

    bnds = sorted(set([0.0] + [b for b in boundaries if 0 < b < end_t]))
    segs = list(zip(bnds, bnds[1:] + [end_t]))
    duck_k = np.zeros(N, np.float32)  # kick sidechain trigger
    for si, (a, b) in enumerate(segs):
        build_mode = a < title_t - 0.01
        nbars = int(np.ceil((b - a) / bar))
        can_break = breaks and si + 1 < len(segs) and b - a > 2.6 * bar
        riser_done = False
        for bi in range(nbars):
            t0 = a + bi * bar
            if t0 >= b:
                break
            root, minor = st['prog'][bi % len(st['prog'])]
            ch = chord(root, minor, 3)
            rootf = hz(root, 1)
            in_break = can_break and (b - t0) <= 1.5 * bar + 1e-6  # last 0.5-1.5 bars before the next drop
            section_b = (bi // 4) % 2 == 1  # every other 4-bar phrase gets extra hats
            # pad (always, quiet)
            put('pad', S.pad(ch, min(bar + 0.3, b - t0 + 0.3), st['bright'] * 0.6), t0, st['pad'])
            if in_break:
                if not riser_done:
                    put('fx', S.riser(b - t0), t0, 0.8)
                    riser_done = True
                continue
            for k in range(16):  # 16th grid
                t = t0 + k * beat / 4
                if t >= b - 0.02:
                    break
                stopped = in_spans(t, stops)
                q = k % 4 == 0
                bt = k // 4
                # ---- drums
                if not stopped:
                    kp = st['kick']
                    hit = False
                    if build_mode:
                        hit = k == 0
                    elif kp == 'four':
                        hit = q
                    elif kp == 'drive':
                        hit = k in (0, 6, 8, 11) if not section_b else k in (0, 6, 8, 10, 14)
                    elif kp == 'heart':
                        hit = k in (0, 2, 8, 10)
                    elif kp == 'pop':
                        hit = k in (0, 7, 8, 10)
                    if hit:
                        put('drums', K, t, 0.9 if k in (0, 8) else 0.7)
                        put_i = int(t * SR)
                        if put_i < N:
                            duck_k[put_i] = 1.0
                    if not build_mode:
                        sp = st['snare']
                        if sp == 'backbeat' and k in (4, 12):
                            put('drums', SN, t, 0.75)
                        elif sp == 'clap' and k in (4, 12):
                            put('drums', CL, t, 0.8)
                        elif sp == 'half' and k == 8:
                            put('drums', SN, t, 0.8)
                        if sp == 'backbeat' and section_b and k == 15:
                            put('drums', SN, t, 0.3)
                    hp_ = st['hats']
                    dbl = in_spans(t, drive)
                    if hp_ == '16':
                        put('drums', HC, t, 0.55 if k % 2 == 0 else 0.3)
                    elif hp_ == '8':
                        if k % 2 == 0:
                            put('drums', HC, t, 0.5 if k % 4 else 0.3)
                        elif section_b or dbl:
                            put('drums', HC, t, 0.25)
                    elif hp_ == 'offopen':
                        if k % 4 == 2:
                            put('drums', HO, t, 0.55)
                        elif k % 2 == 1 and (section_b or dbl):
                            put('drums', HC, t, 0.3)
                    elif hp_ == 'tick':
                        put('drums', TK, t, 0.5 if k % 4 == 0 else 0.25)
                    if dbl and hp_ != '16' and k % 2 == 1:
                        put('drums', HC, t, 0.25)
                # ---- bass
                if not stopped:
                    bp_ = st['bass']
                    if bp_ == '8oct' and k % 2 == 0:
                        f = rootf * (2 if (k // 2) % 2 else 1)
                        put('bass', S.bass(f, beat / 2 * 0.9, 800), t)
                    elif bp_ == 'offbeat' and k % 4 == 2:
                        put('bass', S.bass(rootf * 2, beat / 2 * 0.95, 900), t)
                    elif bp_ == '16pulse':
                        f = rootf * (2 if k in (6, 14) else 1)
                        put('bass', S.bass(f, beat / 4 * 0.85, 450), t, 0.85)
                # ---- top line
                if not in_spans(t, quiet) and not (build_mode and st['top'] == 'stab'):
                    tp = st['top']
                    arp_notes = [ch[0] * 2, ch[1] * 2, ch[2] * 2, ch[1] * 4]
                    if tp == 'arp16':
                        seq = [0, 1, 2, 1, 3, 2, 1, 2]
                        put('top', S.pluck(arp_notes[seq[k % 8]], 0.22, st['bright']), t, 0.55)
                    elif tp == 'arp8' and k % 2 == 0:
                        seq = [0, 1, 2, 3, 2, 1, 2, 1]
                        put('top', S.pluck(arp_notes[seq[(k // 2) % 8]], 0.4, st['bright']), t, 0.6)
                    elif tp == 'stab' and k in (0, 3, 6, 10, 12):
                        put('top', S.stab([f * 2 for f in ch], beat * 0.45, st['bright']), t, 0.55)
                    elif tp == 'ostinato' and k % 2 == 0:
                        seq = [0, 0, 1, 0, 2, 0, 1, 0]
                        put('top', S.pluck(arp_notes[seq[(k // 2) % 8]], 0.3, st['bright']), t, 0.45)
    # hard mute (30 ms fades) of drums and bass under stops, so ringing tails don't leak into the silence
    if stops:
        m = np.ones(N, np.float32)
        f = int(0.03 * SR)
        for a, b in stops:
            i, j = max(0, int(a * SR)), min(N, int(b * SR))
            if j <= i:
                continue
            m[i:j] = 0.0
            lo = max(0, i - f)
            m[lo:i] = np.minimum(m[lo:i], np.linspace(1, 0, i - lo))
            hi = min(N, j + f)
            m[j:hi] = np.minimum(m[j:hi], np.linspace(0, 1, hi - j))
        stems['drums'] *= m
        stems['bass'] *= m
    # sidechain pump from kicks
    if duck_k.any():
        idx = np.nonzero(duck_k)[0]
        env = np.ones(N, np.float32)
        L = int(0.22 * SR)
        shape = (1 - 0.6 * np.exp(-np.arange(L) / (0.07 * SR))).astype(np.float32)
        for i in idx:
            j = min(N, i + L)
            env[i:j] = np.minimum(env[i:j], shape[:j - i])
        for k in ('bass', 'pad', 'top'):
            stems[k] *= env
    return stems, st
