"""Real music tracks for mix.py (added Dec 13, 2026).

Daniel picked free YouTube Audio Library tracks (filter "Attribution not required", instrumental). They live in the
private repo dwj0602/channel-music, one folder per channel named like this repo (inside-out, ten-levels-up,
what-if-it-was-you, what-happens-when-you-quit). Clone that repo next to this one (../channel-music) or point
CHANNEL_MUSIC_DIR at it. Never copy the tracks into this public repo.

Each video starts on a different track (episode number decides) and moves on to the next track, with a crossfade,
when one runs out. If no tracks are found, mix.py falls back to the generated score (engine/score.py).
"""
import glob
import json
import os
import re
import subprocess

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = ('.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac')


def channel_name():
    try:
        remote = json.load(open(os.path.join(ROOT, 'channel.json')))['remote']
        return remote.rstrip('/').split('/')[-1]
    except (OSError, ValueError, KeyError):
        return os.path.basename(ROOT)


def find():
    base = os.environ.get('CHANNEL_MUSIC_DIR') or os.path.join(os.path.dirname(ROOT), 'channel-music')
    d = os.path.join(base, channel_name())
    return sorted(f for f in glob.glob(os.path.join(d, '*')) if f.lower().endswith(EXT))


def decode(path, sr):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype='<f4').astype(np.float32)


def _trim(x, sr, thr=0.003):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x[:0]
    return x[idx[0]:idx[-1] + 1]


def bed(ep_dir, n, sr, xfade=2.0):
    """Return (music array of n samples at sr, list of track names used), or (None, []) if no tracks."""
    files = find()
    if not files:
        return None, []
    m = re.search(r'ep(\d+)', os.path.basename(os.path.normpath(ep_dir)))
    first = (int(m.group(1)) if m else 0) % len(files)
    order = files[first:] + files[:first]
    k = int(xfade * sr)
    fin = np.linspace(0, 1, k, dtype=np.float32)
    out = np.zeros(n, np.float32)
    used, pos, i = [], 0, 0
    while pos < n and i < 4 * len(order):
        f = order[i % len(order)]
        i += 1
        try:
            x = _trim(decode(f, sr), sr)
        except (subprocess.CalledProcessError, OSError):
            continue
        if len(x) < 6 * sr:
            continue
        loud = np.abs(x) > 0.02
        x = x * (0.1 / (float(np.sqrt(np.mean(x[loud] ** 2))) + 1e-9) if loud.any() else 1.0)
        x[-k:] *= fin[::-1]
        if pos > 0:
            x[:k] *= fin
            pos -= k
        seg = x[:n - pos]
        out[pos:pos + len(seg)] += seg
        pos += len(seg)
        used.append(os.path.basename(f))
    if not used:
        return None, []
    return out, used
