"""Minimal, zero-dependency Google Gemini API client (text + vision JSON) for GitHub Actions.

Uses stdlib urllib.request so no extra pip packages are required.
Reads GEMINI_API_KEY from the environment and NEVER logs or prints the key.
Default model: gemini-3.5-flash-lite (verified working on the free tier for both text & vision JSON),
with automatic fallback to gemini-flash-lite-latest and exponential backoff on 429/5xx.
"""
import base64
import json
import mimetypes
import os
import re
import time
import urllib.error
import urllib.request

DEFAULT_MODEL = 'gemini-3.5-flash-lite'
FALLBACK_MODELS = ('gemini-flash-lite-latest', 'gemini-2.5-flash')  # separate free-tier daily quota; used only when the flash-lite models are 429/exhausted
API_BASE = 'https://generativelanguage.googleapis.com/v1beta/models'


class GeminiError(RuntimeError):
    """Raised when a Gemini API call fails after retries."""


def _api_key():
    key = os.environ.get('GEMINI_API_KEY', '').strip()
    if not key:
        raise GeminiError('GEMINI_API_KEY environment variable is not set.')
    return key


def _extract_json(text):
    """Parse JSON from a model response, tolerating markdown code fences if present."""
    raw = text.strip()
    if raw.startswith('```'):
        raw = re.sub(r'^```(?:json)?\s*', '', raw)
        raw = re.sub(r'\s*```$', '', raw).strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Fallback: locate the first top-level JSON object or array
        for open_ch, close_ch in (('{', '}'), ('[', ']')):
            i = raw.find(open_ch)
            j = raw.rfind(close_ch)
            if i != -1 and j > i:
                try:
                    return json.loads(raw[i:j + 1])
                except json.JSONDecodeError:
                    pass
        # Repairs for the slips Gemini makes in long answers: raw newlines/tabs inside strings, trailing commas,
        # and \' escapes. Then report where it still breaks, so a failed run says why.
        fixed = re.sub(r',(\s*[}\]])', r'\1', raw.replace("\\'", "'"))
        try:
            return json.loads(fixed, strict=False)
        except json.JSONDecodeError as e:
            where = ' at char %d of %d: ...%r...' % (e.pos, len(fixed), fixed[max(0, e.pos - 80):e.pos + 40])
            raise GeminiError('Gemini did not return valid JSON (%s%s); starts %r' % (e.msg, where, raw[:120]))


def _post_generate(model, payload, timeout=90, retries=3):
    key = _api_key()
    url = '%s/%s:generateContent?key=%s' % (API_BASE, model, key)
    body = json.dumps(payload).encode('utf-8')
    last_err = None
    for attempt in range(max(retries, 4)):
        req = urllib.request.Request(
            url,
            data=body,
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode('utf-8'))
            cands = data.get('candidates') or []
            if not cands:
                raise GeminiError('Empty candidates from %s: %s' % (model, json.dumps(data)[:300]))
            parts = cands[0].get('content', {}).get('parts', [])
            texts = [p.get('text', '') for p in parts if 'text' in p]
            if not texts:
                raise GeminiError('No text parts in response from %s' % model)
            return ''.join(texts)
        except urllib.error.HTTPError as e:
            err_body = ''
            try:
                err_body = e.read().decode('utf-8', 'ignore')[:3000]
            except Exception:  # noqa: BLE001
                pass
            # Never include the URL (which has the query-param key) in error messages
            last_err = GeminiError('HTTP %d from %s: %s' % (e.code, model, err_body[:300]))
            if e.code == 429 and 'PerDay' in err_body:
                raise last_err from None   # daily free quota is spent: waiting will not help, use the fallback model
            if e.code == 429 and attempt + 1 < max(retries, 4):
                # Free-tier per-minute quota: wait out the window Google asks for (or ~35 s) instead of 2-4 s.
                m = re.search(r'"retryDelay":\s*"(\d+)', err_body)
                wait = min(90, int(m.group(1)) + 3) if m else 35
                print('[gemini] %s rate-limited; waiting %d s' % (model, wait), flush=True)
                time.sleep(wait)
                continue
            if e.code in (500, 502, 503, 504) and attempt + 1 < retries:
                time.sleep(2 ** (attempt + 1))
                continue
            raise last_err from None
        except (urllib.error.URLError, TimeoutError) as e:
            last_err = GeminiError('Network/timeout error calling %s: %s' % (model, type(e).__name__))
            if attempt + 1 < retries:
                time.sleep(2 ** (attempt + 1))
                continue
            raise last_err from None
    raise last_err


def _models_to_try(model=None):
    primary = (model or os.environ.get('GEMINI_MODEL') or DEFAULT_MODEL).strip()
    seen = [primary]
    for fb in FALLBACK_MODELS:
        if fb not in seen:
            seen.append(fb)
    return seen


def generate_json(prompt, system=None, temperature=0.7, max_output_tokens=8192, model=None, timeout=90):
    """Call Gemini with a text prompt and return parsed JSON."""
    payload = {
        'contents': [{'role': 'user', 'parts': [{'text': prompt}]}],
        'generationConfig': {
            'responseMimeType': 'application/json',
            'temperature': temperature,
            'maxOutputTokens': max_output_tokens,
        },
    }
    if system:
        payload['systemInstruction'] = {'parts': [{'text': system}]}
    last_err = None
    for m in _models_to_try(model):
        try:
            txt = _post_generate(m, payload, timeout=timeout)
            return _extract_json(txt)
        except GeminiError as e:
            last_err = e
            print('[gemini] %s failed (%s); trying fallback if available' % (m, e), flush=True)
    raise last_err


def generate_text(prompt, system=None, temperature=0.4, max_output_tokens=32768, model=None, timeout=240):
    """Call Gemini and return its raw text (for code, which breaks easily when escaped inside JSON)."""
    payload = {
        'contents': [{'role': 'user', 'parts': [{'text': prompt}]}],
        'generationConfig': {'temperature': temperature, 'maxOutputTokens': max_output_tokens},
    }
    if system:
        payload['systemInstruction'] = {'parts': [{'text': system}]}
    last_err = None
    for m in _models_to_try(model):
        try:
            return _post_generate(m, payload, timeout=timeout)
        except GeminiError as e:
            last_err = e
            print('[gemini] %s failed (%s); trying fallback if available' % (m, e), flush=True)
    raise last_err

INSPECT_MAX_PX = 1024    # longest side of the copy sent to Gemini Vision
INSPECT_JPEG_QUALITY = 75


def inspection_copy(path, save_dir=None, max_px=INSPECT_MAX_PX, quality=INSPECT_JPEG_QUALITY):
    """Downscaled JPEG copy of an image for visual QA (longest side max_px, quality 75).

    The copy is saved in save_dir (kept as a workflow artifact) or next to the original as *.qa.jpg.
    Returns the original path unchanged if Pillow is missing or the image cannot be read."""
    try:
        from PIL import Image
    except ImportError:
        return path
    try:
        im = Image.open(path).convert('RGB')
        im.thumbnail((max_px, max_px), Image.Resampling.LANCZOS)
        base = os.path.splitext(os.path.basename(path))[0] + '.qa.jpg'
        out_dir = save_dir or os.path.dirname(os.path.abspath(path))
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, base)
        im.save(out, 'JPEG', quality=quality, optimize=True)
        return out
    except Exception as e:  # noqa: BLE001
        print('[gemini] could not make an inspection copy of %s (%s); sending the original' % (os.path.basename(path), e), flush=True)
        return path


def inspect_images_json(prompt, image_paths, system=None, temperature=0.1, max_output_tokens=4096, model=None, timeout=120,
                        save_dir=None):
    """Send one or more local images (JPG/PNG) with a QA prompt to Gemini Vision and return parsed JSON.

    Each image is sent as a downscaled ~1024px JPEG (quality 75) inspection copy, saved in save_dir."""
    parts = [{'text': prompt}]
    for p in image_paths:
        p = inspection_copy(p, save_dir)
        mime, _ = mimetypes.guess_type(p)
        if not mime:
            mime = 'image/jpeg' if p.lower().endswith(('.jpg', '.jpeg')) else 'image/png'
        with open(p, 'rb') as f:
            b64 = base64.b64encode(f.read()).decode('ascii')
        parts.append({'text': 'Image: %s' % os.path.basename(p)})
        parts.append({'inlineData': {'mimeType': mime, 'data': b64}})

    payload = {
        'contents': [{'role': 'user', 'parts': parts}],
        'generationConfig': {
            'responseMimeType': 'application/json',
            'temperature': temperature,
            'maxOutputTokens': max_output_tokens,
        },
    }
    if system:
        payload['systemInstruction'] = {'parts': [{'text': system}]}
    last_err = None
    for m in _models_to_try(model):
        try:
            txt = _post_generate(m, payload, timeout=timeout)
            return _extract_json(txt)
        except GeminiError as e:
            last_err = e
            print('[gemini] vision %s failed (%s); trying fallback if available' % (m, e), flush=True)
    raise last_err
