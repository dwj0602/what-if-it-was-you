"""Voice synthesis: Gemini 3.8 Flash TTS (free tier, expressive) with automatic graceful fallback to Kokoro TTS.

Also preserves optional Qwen TTS support if explicitly configured in channel.json / script.json.
Never logs or prints any API key.
"""
import base64
import io
import json
import os
import re
import time
import urllib.error
import urllib.request

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from common import CHANNEL

SR = 24000
GEMINI_INTERACTIONS_URL = 'https://generativelanguage.googleapis.com/v1beta/interactions'
DEFAULT_GEMINI_TTS_MODEL = 'gemini-3.8-flash-lite-tts'
FALLBACK_GEMINI_TTS_MODEL = 'gemini-3.8-flash-tts'
QWEN_URL = 'https://dashscope-intl.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation'


def settings(S):
    """Merge channel.json defaults with script.json overrides."""
    cfg = {
        'engine': CHANNEL.get('voice_engine', 'gemini'),
        'gemini_model': CHANNEL.get('gemini_tts_model', DEFAULT_GEMINI_TTS_MODEL),
        'gemini_fallback_model': CHANNEL.get('gemini_tts_fallback_model', FALLBACK_GEMINI_TTS_MODEL),
        'gemini_voice': CHANNEL.get('gemini_tts_voice', 'Puck'),
        'gemini_style': CHANNEL.get('gemini_tts_style', 'energetic, punchy, expressive storyteller with fast crisp pacing'),
    }
    if isinstance(CHANNEL.get('tts'), dict):
        cfg.update(CHANNEL['tts'])
    if isinstance(S.get('tts'), dict):
        cfg.update(S['tts'])
    return cfg


def _resample(x, sr):
    x = np.asarray(x, dtype=np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr == SR:
        return x
    return resample_poly(x, SR, sr).astype(np.float32)


def _decode_audio_bytes(raw_bytes):
    """Decode WAV (RIFF) or headerless 24kHz 16-bit signed LE PCM into float32 mono at 24 kHz."""
    if not raw_bytes:
        raise RuntimeError('empty audio payload')
    if raw_bytes[:4] == b'RIFF':
        x, sr = sf.read(io.BytesIO(raw_bytes), dtype='float32')
        return _resample(x, sr)
    n = len(raw_bytes) // 2 * 2
    x = np.frombuffer(raw_bytes[:n], dtype='<i2').astype(np.float32) / 32768.0
    return x


def _extract_interaction_audio_b64(data):
    """Extract base64 audio from Gemini v1beta/interactions JSON response."""
    # Check steps[].content[].data (documented REST structure)
    for step in data.get('steps') or []:
        for item in step.get('content') or []:
            if isinstance(item, dict) and item.get('data') and (
                item.get('type') == 'audio' or str(item.get('mime_type', '')).startswith('audio/')
            ):
                return item['data']
    # Check outputs[] (alternate Interactions API structure)
    for item in data.get('outputs') or []:
        if isinstance(item, dict):
            if item.get('data') and (item.get('type') == 'audio' or str(item.get('mime_type', '')).startswith('audio/')):
                return item['data']
            for sub in item.get('content') or []:
                if isinstance(sub, dict) and sub.get('data'):
                    return sub['data']
    # Check candidates[] if generateContent-shaped
    for cand in data.get('candidates') or []:
        for part in (cand.get('content') or {}).get('parts') or []:
            inline = part.get('inlineData') or part.get('inline_data') or {}
            if inline.get('data'):
                return inline['data']
    return None


def _gemini_tts_one(text, model, voice, style, api_key):
    """Synthesize one line with Gemini 3.8 Flash TTS via v1beta/interactions."""
    url = '%s?key=%s' % (GEMINI_INTERACTIONS_URL, api_key)
    content_item = {'type': 'text', 'text': text}
    if style:
        content_item['annotations'] = [{'type': 'speech_metadata', 'style': style}]
    body = {
        'model': model,
        'input': [{'type': 'user_input', 'content': [content_item]}],
        'response_format': {'type': 'audio'},
        'generation_config': {'speech_config': [{'voice': voice}]},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode('utf-8'),
        headers={'Content-Type': 'application/json'},
        method='POST',
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        err_txt = ''
        try:
            err_txt = e.read().decode('utf-8', 'ignore')[:300]
        except Exception:  # noqa: BLE001
            pass
        raise RuntimeError('HTTP %d from %s: %s' % (e.code, model, err_txt)) from None

    b64 = _extract_interaction_audio_b64(data)
    if not b64:
        raise RuntimeError('no audio payload in response from %s' % model)
    return _decode_audio_bytes(base64.b64decode(b64))


def gemini_all(texts, cfg, api_key):
    """Synthesize all lines via Gemini Flash TTS with model fallback & 429 retry."""
    models = [cfg.get('gemini_model') or DEFAULT_GEMINI_TTS_MODEL]
    fb = cfg.get('gemini_fallback_model') or FALLBACK_GEMINI_TTS_MODEL
    if fb and fb not in models:
        models.append(fb)
    voice = cfg.get('gemini_voice') or 'Puck'
    style = cfg.get('gemini_style') or ''

    active_model = models[0]
    out = []
    for i, t in enumerate(texts):
        ok = False
        last_err = None
        for m in ([active_model] + [x for x in models if x != active_model]):
            for attempt in range(3):
                try:
                    x = _gemini_tts_one(t, m, voice, style, api_key)
                    if len(x) < SR * 0.08:
                        raise RuntimeError('audio too short')
                    active_model = m
                    out.append(x)
                    ok = True
                    break
                except Exception as e:  # noqa: BLE001
                    last_err = e
                    msg = str(e)
                    if 'HTTP 404' in msg or 'HTTP 400' in msg or 'PerDay' in msg:
                        break  # try next model immediately
                    if 'HTTP 429' in msg and attempt < 2:
                        m_delay = re.search(r'retryDelay.*?(\d+)', msg)
                        wait = min(30, int(m_delay.group(1)) + 2) if m_delay else (4 * (attempt + 1))
                        time.sleep(wait)
                        continue
                    if attempt < 2:
                        time.sleep(1.5 * (attempt + 1))
            if ok:
                break
        if not ok:
            raise RuntimeError('line %d failed (%s)' % (i, last_err))
    return out


def kokoro_all(texts, S, models_dir):
    from kokoro_onnx import Kokoro
    kokoro = Kokoro(
        os.path.join(models_dir, 'kokoro-v1.0.onnx'),
        os.path.join(models_dir, 'voices-v1.0.bin'),
    )
    voice = S.get('voice', 'am_michael')
    speed = float(S.get('speed', 1.04))
    out = []
    for t in texts:
        samples, sr = kokoro.create(t, voice=voice, speed=speed, lang='en-us')
        out.append(_resample(samples, sr))
    return out


def _qwen_one(text, cfg, key):
    inp = {'text': text, 'voice': cfg['voice']}
    if cfg.get('language_type'):
        inp['language_type'] = cfg['language_type']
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
        return _decode_audio_bytes(b''.join(chunks))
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
    eng = (os.environ.get('VOICE_ENGINE') or cfg.get('engine') or 'gemini').strip().lower()

    if eng == 'gemini':
        gkey = os.environ.get('GEMINI_API_KEY', '').strip()
        if not gkey:
            print('!! VOICE: Gemini TTS selected but GEMINI_API_KEY is not set; falling back to Kokoro', flush=True)
        else:
            try:
                return 'gemini', gemini_all(texts, cfg, gkey)
            except Exception as e:  # noqa: BLE001
                print('!! VOICE: Gemini TTS failed (%s); falling back to Kokoro for whole episode' % e, flush=True)

    if eng == 'qwen':
        qkey = os.environ.get('DASHSCOPE_API_KEY', '').strip()
        if qkey and cfg.get('voice'):
            try:
                return 'qwen', qwen_all(texts, cfg, qkey)
            except Exception as e:  # noqa: BLE001
                print('!! VOICE: Qwen TTS failed (%s); falling back to Kokoro' % e, flush=True)

    return 'kokoro', kokoro_all(texts, S, models)
