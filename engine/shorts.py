"""Story-Matched Native 9:16 Vertical Shorts Renderer (1080x1920, 30 fps, 25-40s) -> build/short1.mp4 .. shortN.mp4

Upgraded 2026 retention architecture:
- Renders the ACTUAL chapter's scenes.BUILDERS[sid] scene vertically (zero unrelated prop cycling, zero dark letterbox)
- Seamless full-bleed matching sky/ground vertical extension + subtle dynamic camera pan
- Natural phrase-grouped kinetic captions strictly inside Google's vertical safe box (x: 48..888, y: 288..1248)
- Compact muted hook header inside safe zone, zero progress-bar clutter, zero bottom-UI watermark overlap
- 25-40s target duration with smooth visual loop crossfade back to Frame 0
- Clean build/shorts.json (100% compatible with publish.py & Make.com)

Usage: python engine/shorts.py EP [--max-shorts N]
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

import numpy as np

from common import CHANNEL, episode, run, timeline

ap = argparse.ArgumentParser()
ap.add_argument('ep')
ap.add_argument('--max-shorts', type=int, default=0, help='override number of shorts (0 = script/default)')
A = ap.parse_args()

EP, BUILD, S = episode(A.ep)
T = timeline(BUILD)
import skia  # noqa: E402
import engine as E  # noqa: E402
from scenekit import Ctx  # noqa: E402
import stickkit as SK  # noqa: E402
import scenes  # noqa: E402

VW, VH = 1080, 1920
FPS = 30
MIN_S, MAX_S = 25.0, 40.0

# Google YouTube Shorts vertical safe box on 1080x1920
SAFE_X0, SAFE_X1 = 48, 888
SAFE_Y0, SAFE_Y1 = 288, 1248
SAFE_CX = (SAFE_X0 + SAFE_X1) / 2.0  # 468
SAFE_W = SAFE_X1 - SAFE_X0           # 840

final_audio_src = os.path.join(BUILD, 'final.mp4')
if not os.path.exists(final_audio_src):
    mix_wav = os.path.join(BUILD, 'mix.wav')
    if os.path.exists(mix_wav):
        final_audio_src = mix_wav
    else:
        sys.exit('Missing build/final.mp4 (and build/mix.wav). Run engine/assemble.py first.')

by_id = {s['id']: s for s in T['scenes']}
script_by_id = {s['id']: s for s in S['scenes']}
chapters = [s for s in T['scenes'] if s['level'] >= 1 and not s.get('close')]
N = A.max_shorts or int(S.get('shorts_count') or 4)
pick = [sid for sid in (S.get('shorts') or []) if sid in by_id]
if not pick:
    ordered = sorted(chapters, key=lambda s: abs(s['level'] - max(1, len(chapters) * 0.65)))
    pick = [s['id'] for s in ordered if (s['end'] - s['start']) >= 16.0]
if not pick:
    pick = [s['id'] for s in T['scenes'][:N]]

topic = S.get('topic', 'What If')
os.makedirs(os.path.join(BUILD, 'check'), exist_ok=True)
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

CLAUSE_BREAK_WORDS = {'AND', 'BUT', 'SO', 'BECAUSE', 'WHEN', 'WHILE', 'THEN', 'UNTIL', 'BEFORE', 'AFTER', 'WHICH', 'THAT'}


def _short_header(sc):
    """Build a punchy 4-7 word uppercase muted hook header (no trailing '?')."""
    src = script_by_id.get(sc['id'], {})
    custom = src.get('short_hook') or src.get('short_card') or sc.get('short_hook') or sc.get('short_card')
    if custom:
        return ' '.join(str(custom).upper().rstrip('?').split()[:7])
    raw = ('WHAT IF %s' % topic).upper().rstrip('?')
    words = raw.split()
    if len(words) > 7:
        raw2 = topic.upper().rstrip('?').removeprefix('YOU ').strip()
        words = raw2.split()[:7]
    return ' '.join(words)


def _split_natural_phrases(text):
    """Group caption text by natural spoken phrases (punctuation & clause boundaries, 2-5 words, <= 24 chars)."""
    raw = str(text or '').upper().strip()
    if not raw:
        return []
    # Split first on major punctuation while keeping the punctuation attached to its word
    tokens = raw.split()
    phrases, cur = [], []
    for i, tok in enumerate(tokens):
        # Break before a clause word if we already have >= 2 words
        clean_tok = tok.strip('.,!?;:-—')
        if cur and len(cur) >= 2 and clean_tok in CLAUSE_BREAK_WORDS and len(' '.join(cur)) >= 10:
            phrases.append(cur)
            cur = [tok]
            continue
        cur.append(tok)
        joined = ' '.join(cur)
        ends_punct = bool(re.search(r'[.,!?;:—]$', tok))
        if ends_punct and len(cur) >= 2:
            phrases.append(cur)
            cur = []
        elif len(joined) >= 22 and len(cur) >= 2:
            phrases.append(cur)
            cur = []
        elif len(cur) >= 5:
            phrases.append(cur)
            cur = []
    if cur:
        if phrases and len(cur) == 1 and len(' '.join(phrases[-1] + cur)) <= 24:
            phrases[-1] += cur
        else:
            phrases.append(cur)
    return phrases


def _word_chunks(lines, seg_start, seg_end):
    """Build (chunk_start, chunk_end, [(word, w_start, w_end), ...]) relative to seg_start."""
    chunks = []
    for ln in lines:
        ls = float(ln['start'])
        ld = float(ln['dur'])
        if ls + ld <= seg_start or ls >= seg_end:
            continue
        groups = _split_natural_phrases(ln.get('cap', ''))
        if not groups:
            continue
        total_chars = sum(max(2, len(w)) for g in groups for w in g)
        t_cur = ls - seg_start
        for g in groups:
            g_start = t_cur
            w_spans = []
            for w in g:
                wd = ld * (max(2, len(w)) / max(1, total_chars))
                w_spans.append((w, t_cur, t_cur + wd))
                t_cur += wd
            chunks.append((g_start, t_cur + 0.12, w_spans))
    return chunks


def _wrap_spans(w_spans, size, max_w):
    """Wrap word spans into 1-2 balanced lines that fit strictly inside max_w."""
    space = E.tw(' ', size, 'anton') + 10
    total = sum(E.tw(w, size, 'anton') for w, _, _ in w_spans) + space * max(0, len(w_spans) - 1)
    if total <= max_w or len(w_spans) <= 1:
        return [w_spans]
    mid = max(1, (len(w_spans) + 1) // 2)
    return [w_spans[:mid], w_spans[mid:]]


def draw_word_captions(c, chunks, t):
    """Draw chunky kinetic phrase captions strictly inside Google's safe box (x: 48..888, y: 288..1248)."""
    active = None
    for (s0, e0, w_spans) in chunks:
        if s0 <= t <= e0:
            active = (s0, w_spans)
            break
    if not active:
        return
    s0, w_spans = active
    t_rel = t - s0
    max_text_w = SAFE_W - 84  # leaves 42px pill padding on each side, strictly within [48, 888]
    size = 66
    lines = _wrap_spans(w_spans, size, max_text_w)
    while size > 42:
        space = E.tw(' ', size, 'anton') + 8
        widest = max(sum(E.tw(w, size, 'anton') for w, _, _ in ln) + space * max(0, len(ln) - 1) for ln in lines)
        if widest <= max_text_w:
            break
        size -= 4
        lines = _wrap_spans(w_spans, size, max_text_w)

    space = E.tw(' ', size, 'anton') + 8
    line_ws = [sum(E.tw(w, size, 'anton') for w, _, _ in ln) + space * max(0, len(ln) - 1) for ln in lines]
    pill_w = min(SAFE_W - 12, max(line_ws) + 64)
    line_h = int(size * 1.18)
    pill_h = len(lines) * line_h + 34

    # Anchor bottom of pill at y = 1236 (strictly <= SAFE_Y1 = 1248, top >= 1020)
    pill_bottom = SAFE_Y1 - 12
    pill_top = pill_bottom - pill_h
    pop = E.lerp(0.92, 1.0, E.eout(t_rel / 0.08))

    c.save()
    c.translate(SAFE_CX, (pill_top + pill_bottom) / 2.0)
    c.scale(pop, pop)
    E.rrect(c, -pill_w / 2, -pill_h / 2, pill_w / 2, pill_h / 2, 22, E.P('#0F172A', 0.84))
    for li, (ln, lw) in enumerate(zip(lines, line_ws)):
        y_base = -pill_h / 2 + 18 + (li + 1) * line_h - int(size * 0.20)
        x = -lw / 2
        for (w, ws, we) in ln:
            wd = E.tw(w, size, 'anton')
            is_now = (ws <= t <= we + 0.05)
            col = SK.SUN_GOLD if is_now else '#FFFFFF'
            c.save()
            if is_now:
                c.translate(x + wd / 2, y_base - size * 0.30)
                c.scale(1.10, 1.10)
                c.translate(-(x + wd / 2), -(y_base - size * 0.30))
            E.text(c, w, x, y_base, size, 'anton', col, align='left', stroke=12, stroke_col='#05070D')
            c.restore()
            x += wd + space
    c.restore()


def _hex_rgb(rgb):
    return '#%02x%02x%02x' % (int(rgb[0]), int(rgb[1]), int(rgb[2]))


def draw_story_vertical_frame(c, scene_arr, scene_surf, draw_fn, t, dur, header, chunks):
    """Render actual chapter scene vertically with seamless full-bleed sky/ground bleed + safe-zone HUD."""
    # Render actual chapter scene at time t into 1920x1080 offscreen canvas
    sc_c = scene_surf.getCanvas()
    sc_c.clear(skia.ColorBLACK)
    draw_fn(sc_c, t)

    # Smooth visual loop back to Frame 0 during the final 0.8s
    if dur - t < 0.8 and t > 1.0:
        loop_a = E.clamp((0.8 - (dur - t)) / 0.8)
        sc_c.saveLayerAlpha(None, int(255 * loop_a))
        draw_fn(sc_c, 0.0)
        sc_c.restore()

    # Sample top-edge and bottom-edge colors of the rendered chapter scene for seamless vertical bleed
    top_col = _hex_rgb(scene_arr[12, 480:1440, :3].mean(axis=0))
    mid_col = _hex_rgb(scene_arr[260, 480:1440, :3].mean(axis=0))
    bot_col = _hex_rgb(scene_arr[1060, 480:1440, :3].mean(axis=0))

    # Full-bleed vertical gradient matching the scene's own sky & ground (NO black letterbox!)
    c.drawRect(skia.Rect(0, 0, VW, VH), E.P(shader=E.lin(
        0, 0, 0, VH, [(top_col, 1.0), (mid_col, 1.0), (bot_col, 1.0)],
    )))

    # Composite the 1180x1080 action center of the chapter scene with subtle organic camera pan
    img = scene_surf.makeImageSnapshot()
    pan = 55.0 * math.sin(t * 0.75)
    src_w = 1180.0
    src_x0 = E.clamp((1920.0 - src_w) / 2.0 + pan, 80.0, 1920.0 - src_w - 80.0)
    src = skia.Rect(src_x0, 0, src_x0 + src_w, 1080)

    # Destination band: full width 1080px, height 1080*(1080/1180)=988px -> y = 390..1378 (centered on stage)
    dst_y0, dst_y1 = 385.0, 1415.0
    c.drawImageRect(img, src, skia.Rect(0, dst_y0, VW, dst_y1), SAMP)

    # Soft feathered top/bottom edge blends so the scene melts seamlessly into the vertical sky & ground
    c.drawRect(skia.Rect(0, dst_y0 - 2, VW, dst_y0 + 95),
               E.P(shader=E.lin(0, dst_y0 - 2, 0, dst_y0 + 95, [(top_col, 0.95), (top_col, 0.0)])))
    c.drawRect(skia.Rect(0, dst_y1 - 95, VW, dst_y1 + 4),
               E.P(shader=E.lin(0, dst_y1 - 95, 0, dst_y1 + 4, [(bot_col, 0.0), (bot_col, 0.95)])))

    # Compact bold 4-7 word muted hook header strictly inside safe box (x: 48..888, y: 294..434)
    hy0, hy1 = SAFE_Y0 + 6, SAFE_Y0 + 146
    E.rrect(c, SAFE_X0, hy0, SAFE_X1, hy1, 22, E.P('#0F172A', 0.90))
    E.rrect(c, SAFE_X0, hy0, SAFE_X1, hy1, 22, E.P(SK.SUN_GOLD, 0.98, stroke=5))
    words = header.split()
    mid = max(1, (len(words) + 1) // 2)
    l1 = ' '.join(words[:mid])
    l2 = ' '.join(words[mid:])
    sz = 54
    while max(E.tw(l1, sz, 'anton'), E.tw(l2, sz, 'anton') if l2 else 0) > SAFE_W - 64 and sz > 32:
        sz -= 3
    if l2:
        E.text(c, l1, SAFE_CX, hy0 + 60, sz, 'anton', '#FFFFFF', stroke=9, stroke_col='#05070D')
        E.text(c, l2, SAFE_CX, hy0 + 122, sz, 'anton', SK.SUN_GOLD, stroke=9, stroke_col='#05070D')
    else:
        E.text(c, l1, SAFE_CX, hy0 + 92, sz + 6, 'anton', SK.SUN_GOLD, stroke=9, stroke_col='#05070D')

    # Natural phrase kinetic captions inside safe box (y <= 1248, x: 48..888)
    draw_word_captions(c, chunks, t)


def render_one_short(k, sid):
    sc = by_id[sid]
    start = float(sc['start'])
    end = float(sc['end']) - 0.15
    # Trim cleanly to 25-40s window on a line boundary (keeps shorter Door Shorts intact >= 15s)
    if end - start > MAX_S:
        cand_ends = [float(l['start']) + float(l['dur']) + 0.35 for l in sc['lines']
                     if MIN_S <= (float(l['start']) + float(l['dur']) + 0.35 - start) <= MAX_S]
        end = cand_ends[-1] if cand_ends else (start + MAX_S)
    dur = round(max(15.0, min(MAX_S, end - start)), 2)

    header = _short_header(sc)
    chunks = _word_chunks(sc['lines'], start, start + dur)

    # Build the actual chapter scene builder from scenes.BUILDERS
    C = Ctx(sc)
    if sid in scenes.BUILDERS:
        draw_fn = scenes.BUILDERS[sid](C)
    else:
        # Fallback to bright stickkit scene if somehow missing
        def draw_fn(cc, tt):
            SK.draw_payoff_hero(cc, tt, badge=sc.get('tag', 'STAGE'), headline=sc.get('name', topic), show_text=False)

    # Extract matching audio segment with clean loop-friendly fade & -14 LUFS loudness
    aud_tmp = os.path.join(BUILD, 'short%d_aud.m4a' % k)
    run([
        'ffmpeg', '-y', '-loglevel', 'error',
        '-ss', '%.3f' % start, '-t', '%.3f' % dur, '-i', final_audio_src,
        '-vn', '-af', 'afade=t=in:st=0:d=0.06,afade=t=out:st=%.2f:d=0.20,loudnorm=I=-14:TP=-1.5:LRA=9' % max(0.2, dur - 0.20),
        '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', aud_tmp,
    ])

    out = os.path.join(BUILD, 'short%d.mp4' % k)
    arr = np.zeros((VH, VW, 4), np.uint8)
    surf = skia.Surface(arr, colorType=skia.kRGBA_8888_ColorType)
    c = surf.getCanvas()

    scene_arr = np.zeros((1080, 1920, 4), np.uint8)
    scene_surf = skia.Surface(scene_arr, colorType=skia.kRGBA_8888_ColorType)

    n_frames = max(1, int(round(dur * FPS)))
    cmd = [
        'ffmpeg', '-y', '-loglevel', 'error',
        '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (VW, VH), '-r', str(FPS), '-i', '-',
        '-i', aud_tmp,
        '-map', '0:v:0', '-map', '1:a:0',
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', str(FPS),
        '-c:a', 'copy', '-shortest', '-movflags', '+faststart', out,
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    import PIL.Image as I
    preview_f = min(n_frames - 1, int(FPS * min(dur * 0.35, 3.2)))
    for f in range(n_frames):
        draw_story_vertical_frame(c, scene_arr, scene_surf, draw_fn, f / FPS, dur, header, chunks)
        p.stdin.write(arr.tobytes())
        if f == preview_f:
            im = I.fromarray(arr[:, :, :3].copy())
            im.resize((540, 960)).save(os.path.join(BUILD, 'check', 'short%d.jpg' % k), quality=88)
            if k == 1:
                im.save(os.path.join(BUILD, 'check', 'short1_full.png'))
    p.stdin.close()
    rc = p.wait()
    if os.path.exists(aud_tmp):
        os.remove(aud_tmp)
    if rc != 0:
        raise RuntimeError('ffmpeg failed rendering %s (rc=%d)' % (out, rc))

    tag_title = (sc.get('tag') or 'Stage %d' % max(1, sc.get('level', 1))).title()
    base_title = S.get('title', '').rstrip('?').strip()
    title = '%s — %s: %s #shorts' % (base_title, tag_title, sc['name'])
    if len(title) > 100:
        title = '%s: %s #shorts' % (tag_title, sc['name'])
    print(out, '%.1fs (native 1080x1920 story-matched)' % dur, flush=True)
    return {
        'file': 'short%d.mp4' % k,
        'scene': sid,
        'level': sc.get('level', k),
        'duration_s': dur,
        'title': title[:100],
        'description': '%s: %s. Watch the full escalating story on %s!' % (tag_title, sc['name'], CHANNEL.get('channel', 'What If It Was You')),
        'tags': ['shorts', 'what if', 'stick figure', topic.lower()],
    }


shorts = [render_one_short(k, sid) for k, sid in enumerate(pick[:N], 1)]
json.dump(shorts, open(os.path.join(BUILD, 'shorts.json'), 'w'), indent=1, ensure_ascii=False)
print('Rendered %d native 9:16 story-matched Shorts -> build/check/short1.jpg .. short%d.jpg' % (len(shorts), len(shorts)))
