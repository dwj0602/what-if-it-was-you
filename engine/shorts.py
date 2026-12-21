"""Native 9:16 Vertical Shorts Renderer (1080x1920, 30 fps, 18-38s) -> build/short1.mp4 .. shortN.mp4

Replaces the old letterboxed 16:9 chapter crop with true native vertical stick-figure storytelling:
- 0.00s immediate visual hook (no black fade-in, no static blocking title card)
- Bold 4-7 word muted hook header in top safe zone
- Full-frame 1080x1920 vibrant stick-figure animation with beat changes every 2-3s & live escalation meter
- Big word-by-word highlight captions in the lower-middle safe zone (above YouTube Shorts UI)
- Clean loop ending + build/shorts.json (100% compatible with publish.py & Make.com)

Usage: python engine/shorts.py EP [--max-shorts N]
"""
import argparse
import json
import math
import os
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
import stickkit as SK  # noqa: E402

VW, VH = 1080, 1920
FPS = 30
MIN_S, MAX_S = 18.0, 38.0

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
    # Prefer high-energy middle/late escalating chapters
    ordered = sorted(chapters, key=lambda s: abs(s['level'] - max(1, len(chapters) * 0.65)))
    pick = [s['id'] for s in ordered if (s['end'] - s['start']) >= 16.0]
if not pick:
    pick = [s['id'] for s in T['scenes'][:N]]

topic = S.get('topic', 'What If?')
os.makedirs(os.path.join(BUILD, 'check'), exist_ok=True)


def _short_header(sc):
    """Build a punchy 4-7 word uppercase muted hook header (never cuts off mid-phrase)."""
    src = script_by_id.get(sc['id'], {})
    custom = src.get('short_hook') or src.get('short_card') or sc.get('short_hook') or sc.get('short_card')
    if custom:
        return ' '.join(str(custom).upper().split()[:8])
    raw = ('WHAT IF %s' % topic).upper()
    words = raw.split()
    if len(words) > 7:
        raw2 = topic.upper().removeprefix('YOU ').strip()
        words = raw2.split()[:7]
    return ' '.join(words)


def _word_chunks(lines, seg_start, seg_end):
    """Build (chunk_start, chunk_end, [(word, w_start, w_end), ...]) relative to seg_start."""
    chunks = []
    for ln in lines:
        ls = float(ln['start'])
        ld = float(ln['dur'])
        if ls + ld <= seg_start or ls >= seg_end:
            continue
        words = str(ln.get('cap', '')).upper().split()
        if not words:
            continue
        # Split into punchy 3-4 word vertical chunks
        groups, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) >= 3 or (len(' '.join(cur)) >= 16 and len(cur) >= 2):
                groups.append(cur)
                cur = []
        if cur:
            if groups and len(cur) == 1 and len(' '.join(groups[-1] + cur)) <= 19:
                groups[-1] += cur
            else:
                groups.append(cur)
        total_chars = sum(max(2, len(w)) for g in groups for w in g)
        t_cur = ls - seg_start
        for g in groups:
            g_start = t_cur
            w_spans = []
            for w in g:
                wd = ld * (max(2, len(w)) / max(1, total_chars))
                w_spans.append((w, t_cur, t_cur + wd))
                t_cur += wd
            chunks.append((g_start, t_cur + 0.10, w_spans))
    return chunks


def _guess_prop(text, idx):
    low = (text or '').lower()
    if any(w in low for w in ('$', 'dollar', 'money', 'rich', 'luck', 'million', 'billion')):
        return ['money', 'car', 'money', 'weight'][idx % 4]
    if any(w in low for w in ('time', 'breath', 'pause', 'clock', 'loop', 'future', 'sleep')):
        return ['clock', 'car', 'clock', 'weight'][idx % 4]
    return ['weight', 'car', 'money', 'clock'][idx % 4]


THEMES_SEQ = ['comic', 'day', 'gold', 'sunset', 'city', 'mint']
POSES_SEQ = ['lift', 'flex', 'run', 'panic', 'celebrate', 'fly']
EXPRS_SEQ = ['hero', 'determined', 'shocked', 'panic', 'smug', 'hero']


def draw_word_captions(c, chunks, t):
    """Draw chunky, high-contrast vertical captions with live word-by-word yellow pop highlight."""
    active = None
    for (s0, e0, w_spans) in chunks:
        if s0 <= t <= e0:
            active = (s0, w_spans)
            break
    if not active:
        return
    s0, w_spans = active
    t_rel = t - s0
    size = 76
    space = E.tw(' ', size, 'anton') + 10
    # Scale down if line is too wide for 1080px with safe margins
    while sum(E.tw(w, size, 'anton') for w, _, _ in w_spans) + space * max(0, len(w_spans) - 1) > VW - 110 and size > 48:
        size -= 4
        space = E.tw(' ', size, 'anton') + 8

    widths = [E.tw(w, size, 'anton') for w, _, _ in w_spans]
    total_w = sum(widths) + space * max(0, len(w_spans) - 1)
    pop = E.lerp(0.90, 1.0, E.eout(t_rel / 0.08))

    c.save()
    c.translate(VW / 2, 1495)
    c.scale(pop, pop)
    # Subtle dark pill backing for 100% readability over any vibrant background
    E.rrect(c, -total_w / 2 - 36, -size - 16, total_w / 2 + 36, 30, 24, E.P('#0F172A', 0.78))
    x = -total_w / 2
    for (w, ws, we), wd in zip(w_spans, widths):
        is_now = (ws <= t <= we + 0.05)
        col = SK.SUN_GOLD if is_now else '#FFFFFF'
        c.save()
        if is_now:
            c.translate(x + wd / 2, -size * 0.3)
            c.scale(1.12, 1.12)
            c.translate(-(x + wd / 2), size * 0.3)
        E.text(c, w, x, 0, size, 'anton', col, align='left', stroke=14, stroke_col='#05070D')
        c.restore()
        x += wd + space
    c.restore()


def draw_short_frame(c, t, dur, sc, header, chunks, short_idx):
    """Render one native 1080x1920 vertical frame at time t."""
    # Beat changes every 2.5 seconds so visuals never feel static
    beat = int(t / 2.5)
    # Clean loop: last 1.2s returns to beat 0's hero hook visual!
    if dur - t <= 1.2:
        beat = 0

    theme = THEMES_SEQ[(short_idx + beat) % len(THEMES_SEQ)]
    pose = POSES_SEQ[(short_idx + beat) % len(POSES_SEQ)]
    expr = EXPRS_SEQ[(short_idx + beat) % len(EXPRS_SEQ)]
    prop = _guess_prop(topic + ' ' + sc.get('name', ''), short_idx + beat)

    # Dynamic vertical camera micro-zoom on each beat
    beat_t = t % 2.5
    zoom = 1.0 + 0.045 * E.eout(min(1.0, beat_t / 0.4)) + 0.015 * math.sin(t * 2.2)

    c.save()
    c.translate(VW / 2, VH * 0.52)
    c.scale(zoom, zoom)
    c.translate(-VW / 2, -VH * 0.52)

    # Full-bleed vibrant vertical backdrop (NO 16:9 letterbox!)
    gy = 1320
    SK.sky_backdrop(c, t, theme=theme, ground_y=gy, w=VW, h=VH, burst=(beat % 2 == 0))
    if beat == 0:
        SK.radial_burst(c, VW / 2, 860, t, col1='#FFFFFF', col2=SK.SUN_GOLD, rays=18, radius=1300, a=0.22)

    # Expressive oversized stick-figure protagonist centered on vertical stage
    bob = 10 * math.sin(t * 5.5)
    SK.stickman(
        c, VW / 2, gy, h=460, pose=pose, t=t, expression=expr,
        color=SK.INK, head_fill='#FFFFFF',
        accessory='cape' if beat % 2 == 0 else 'headband',
        aura=SK.SUN_GOLD if beat % 2 == 0 else SK.CYAN,
    )

    # Dramatic prop interacting with protagonist
    if prop == 'car':
        SK.prop_car(c, VW / 2, gy - 500 + bob, s=1.35, color=SK.CORAL, rot=-7 + 4 * math.sin(t * 4))
    elif prop == 'weight':
        SK.prop_weight(c, VW / 2, gy - 490 + bob, label=(sc.get('tag') or '100X')[:8], s=1.45)
    elif prop == 'money':
        SK.prop_money_stack(c, 220, gy, count=6, s=1.15)
        SK.prop_money_stack(c, 860, gy, count=6, s=1.15)
    elif prop == 'clock':
        SK.prop_clock(c, VW / 2 + 250, gy - 340 + bob, r=105, t=t, frozen=(beat % 2 == 0))

    c.restore()

    # Live escalating power/progress meter
    frac = E.clamp(0.18 + 0.80 * (t / max(1.0, dur)))
    tag = (sc.get('tag') or ('STAGE %d' % max(1, sc.get('level', 1)))).upper()
    SK.prop_meter(c, 110, 385, w=860, label=tag + ' • ' + sc.get('name', '').upper()[:22],
                  val_text='%d%%' % int(frac * 100), frac=frac, color=SK.CORAL)

    # Bold 4-7 word muted hook header in top safe zone (y = 140..330)
    E.rrect(c, 58, 128, VW - 58, 332, 28, E.P('#0F172A', 0.90))
    E.rrect(c, 58, 128, VW - 58, 332, 28, E.P(SK.SUN_GOLD, 0.98, stroke=6))
    words = header.split()
    mid = max(1, (len(words) + 1) // 2)
    l1 = ' '.join(words[:mid])
    l2 = ' '.join(words[mid:])
    sz = 68
    while max(E.tw(l1, sz, 'anton'), E.tw(l2, sz, 'anton') if l2 else 0) > VW - 170 and sz > 40:
        sz -= 3
    if l2:
        E.text(c, l1, VW / 2, 218, sz, 'anton', '#FFFFFF', stroke=10, stroke_col='#05070D')
        E.text(c, l2, VW / 2, 298, sz, 'anton', SK.SUN_GOLD, stroke=10, stroke_col='#05070D')
    else:
        E.text(c, l1, VW / 2, 256, sz + 8, 'anton', SK.SUN_GOLD, stroke=10, stroke_col='#05070D')

    # Word-by-word highlight captions (safe above Shorts bottom UI)
    draw_word_captions(c, chunks, t)

    # Subtle channel handle watermark above Shorts bottom bar
    E.text(c, CHANNEL.get('handle', '@WhatIfItWasYouChannel'), VW / 2, 1635, 36, 'black', '#FFFFFF',
           a=0.85, stroke=7, stroke_col='#05070D')


def render_one_short(k, sid):
    sc = by_id[sid]
    start = float(sc['start'])
    end = float(sc['end']) - 0.15
    # Trim cleanly to 18-38s window on a line boundary
    if end - start > MAX_S:
        cand_ends = [float(l['start']) + float(l['dur']) + 0.35 for l in sc['lines']
                     if MIN_S <= (float(l['start']) + float(l['dur']) + 0.35 - start) <= MAX_S]
        end = cand_ends[-1] if cand_ends else (start + MAX_S)
    dur = round(max(15.0, min(MAX_S, end - start)), 2)

    header = _short_header(sc)
    chunks = _word_chunks(sc['lines'], start, start + dur)

    # Extract matching audio segment with clean loop-friendly fade & -14 LUFS loudness
    aud_tmp = os.path.join(BUILD, 'short%d_aud.m4a' % k)
    run([
        'ffmpeg', '-y', '-loglevel', 'error',
        '-ss', '%.3f' % start, '-t', '%.3f' % dur, '-i', final_audio_src,
        '-vn', '-af', 'afade=t=in:st=0:d=0.08,afade=t=out:st=%.2f:d=0.22,loudnorm=I=-14:TP=-1.5:LRA=9' % max(0.2, dur - 0.22),
        '-c:a', 'aac', '-b:a', '128k', '-ar', '48000', aud_tmp,
    ])

    out = os.path.join(BUILD, 'short%d.mp4' % k)
    arr = np.zeros((VH, VW, 4), np.uint8)
    surf = skia.Surface(arr, colorType=skia.kRGBA_8888_ColorType)
    c = surf.getCanvas()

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
        draw_short_frame(c, f / FPS, dur, sc, header, chunks, k)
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
    title = '%s — %s: %s #shorts' % (S.get('title', '').rstrip('?') + '?', tag_title, sc['name'])
    if len(title) > 100:
        title = '%s: %s #shorts' % (tag_title, sc['name'])
    print(out, '%.1fs (native 1080x1920)' % dur, flush=True)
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
print('Rendered %d native 9:16 Shorts -> build/check/short1.jpg .. short%d.jpg' % (len(shorts), len(shorts)))
