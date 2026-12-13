"""Voice engines for make_vo.py.

Kokoro (free, runs locally) is the default and needs nothing.

Qwen TTS (paid API, ranked near the top of blind listening tests) is used only when BOTH are true:
  1. the channel's voice settings say so: channel.json (or the episode's script.json) has
       "tts": {"engine": "qwen", "model": "qwen-audio-3.1-tts-plus", "voice": "<voice id>",
               "instruction": "<how to speak, optional>"}
  2. the DASHSCOPE_API_KEY environment variable is set in the build environment.
     Never put the key in the repo, a file or a message.

If any Qwen call still fails after retries, the WHOLE episode falls back to Kokoro, so one video never
mixes two different voices. The fallback is printed loudly in the make_vo.py output.

Optional: QWEN_TTS_URL overrides the endpoint (default: QwenCloud Singapore).
"""
import base64
import io
import json
import os
import time
import urllib.error
import urllib.request

import numpy as np
import soundfile as sf

SR = 24000
QWEN_URL = os.environ.get(
    'QWEN_TTS_URL', 'https://ap-southeast-1.maas.qwencloudapi.com/api/v1/services/audio/tts/SpeechSynthesizer')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _resample(x, sr):
    x = np.asarray(x, dtype=np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr == SR or len(x) == 0:
        return x
    n = int(round(len(x) * SR / sr))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def settings(S):
    """Voice settings: script.json "tts" wins over channel.json "tts"."""
    cfg = {}
    p = os.path.join(ROOT, 'channel.json')
    if os.path.exists(p):
        try:
            cfg.update(json.load(open(p)).get('tts') or {})
        except (ValueError, OSError):
            pass
    cfg.update(S.get('tts') or {})
    return cfg


def kokoro_all(texts, S, models):
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(models, 'kokoro-v1.0.onnx'), os.path.join(models, 'voices-v1.0.bin'))
    voice = S.get('voice', 'af_heart')
    speed = float(S.get('speed', 0.94))
    out = []
    for t in texts:
        s, sr = k.create(t, voice=voice, speed=speed, lang='en-us')
        out.append(_resample(s, sr))
    return out


def _qwen_one(text, cfg, key):
    inp = {'text': text, 'voice': cfg['voice'], 'format': 'pcm', 'sample_rate': SR}
    if cfg.get('instruction'):
        inp['instruction'] = cfg['instruction']
    body = {'model': cfg.get('model', 'qwen-audio-3.1-tts-plus'), 'input': inp}
    req = urllib.request.Request(
        cfg.get('url', QWEN_URL), data=json.dumps(body).encode(),
        headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json',
                 'X-DashScope-SSE': 'enable'})
    chunks, url, err = [], None, None
    try:
        r = urllib.request.urlopen(req, timeout=120)
    except urllib.error.HTTPError as e:
        raise RuntimeError('HTTP %s %s' % (e.code, e.read()[:300].decode('utf-8', 'replace'))) from None
    with r:
        for raw in r:
            line = raw.decode('utf-8', 'replace').strip()
            if not line.startswith('data:'):
                continue
            try:
                ev = json.loads(line[5:].strip())
            except ValueError:
                continue
            if ev.get('code'):
                err = '%s: %s' % (ev.get('code'), ev.get('message'))
            audio = ((ev.get('output') or {}).get('audio') or {})
            if audio.get('data'):
                chunks.append(base64.b64decode(audio['data']))
            if audio.get('url'):
                url = audio['url']
    if chunks:
        pcm = b''.join(chunks)
        if pcm[:4] == b'RIFF':  # service sent a wav file instead of raw pcm
            x, sr = sf.read(io.BytesIO(pcm), dtype='float32')
            return _resample(x, sr)
        x = np.frombuffer(pcm[:len(pcm) // 2 * 2], dtype='<i2').astype(np.float32) / 32768.0
        return x
    if url:
        with urllib.request.urlopen(url, timeout=120) as r:
            x, sr = sf.read(io.BytesIO(r.read()), dtype='float32')
        return _resample(x, sr)
    raise RuntimeError(err or 'no audio in response')


def qwen_all(texts, cfg, key):
    out = []
    for i, t in enumerate(texts):
        for attempt in range(4):
            try:
                x = _qwen_one(t, cfg, key)
                if len(x) < SR * 0.1:
                    raise RuntimeError('audio too short')
                out.append(x)
                break
            except Exception as e:  # noqa: BLE001
                if attempt == 3:
                    raise RuntimeError('line %d failed: %s' % (i, e)) from e
                time.sleep(2 * (attempt + 1))
    return out


def synth_all(texts, S, models):
    """Return (engine name, list of float32 mono arrays at 24 kHz), one per text."""
    cfg = settings(S)
    key = os.environ.get('DASHSCOPE_API_KEY', '').strip()
    if cfg.get('engine') == 'qwen':
        if not key:
            print('!! VOICE: channel is set to Qwen TTS but DASHSCOPE_API_KEY is not set; using Kokoro', flush=True)
        elif not cfg.get('voice'):
            print('!! VOICE: Qwen TTS has no "voice" in its settings; using Kokoro', flush=True)
        else:
            try:
                return 'qwen', qwen_all(texts, cfg, key)
            except Exception as e:  # noqa: BLE001
                print('!! VOICE: Qwen TTS failed (%s); the whole episode uses Kokoro instead' % e, flush=True)
    return 'kokoro', kokoro_all(texts, S, models)
