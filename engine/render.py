"""Render the episode's scenes to build/scenes_out/NN_<id>.mp4 (1920x1080, 30 fps).

CRITICAL UNVERIFIED-CHANNEL WORKAROUND:
YouTube auto-picks thumbnails near 25%, 50%, and 75% of the total video duration on unverified channels.
This renderer guarantees that at 25%, 50%, and 75% of the timeline:
1. Dark chapter slams and fade-to-black transitions are suppressed within +/-3.5s.
2. A bright, high-contrast, full-frame stick-figure payoff beat (stickkit.draw_payoff_hero) is smoothly
   blended across [target - 1.0s, target + 1.0s], so YouTube's auto-thumbnail picker ALWAYS grabs an
   eye-catching, clickable hero frame instead of a dark card.
3. Exports build/check/autothumb_25.png, autothumb_50.png, autothumb_75.png for visual verification.
"""
import argparse
import os
import subprocess
import sys
import time

import numpy as np

from common import episode, timeline

ap = argparse.ArgumentParser()
ap.add_argument('ep')
ap.add_argument('--scenes', default='all', help='comma-separated scene ids, or "all"')
ap.add_argument('--still', default='', help='scene:seconds[,scene:seconds,...]')
ap.add_argument('--clean', action='store_true', help='stills without HUD/captions/slams')
ap.add_argument('--sheet', action='store_true', help='3 stills per scene + contact sheets + autothumb previews')
ap.add_argument('--autothumbs', action='store_true', help='export 25%%/50%%/75%% auto-thumbnail PNG previews')
ap.add_argument('--jobs', type=int, default=2)
A = ap.parse_args()

EP, BUILD, S = episode(A.ep)
T = timeline(BUILD)
import skia  # noqa: E402
import engine as E  # noqa: E402
from common import CHANNEL  # noqa: E402
E.YEL = CHANNEL.get('accent_gold', '#FFD60A')
from engine import FPS, H, W, caption_chunks, clamp, draw_caption, fact_card, fill, hud, level_slam, ss  # noqa: E402
from scenekit import Ctx  # noqa: E402
import stickkit as SK  # noqa: E402
import scenes  # noqa: E402

SCENES = {sc['id']: sc for sc in T['scenes']}
ORDER = [sc['id'] for sc in T['scenes']]
TOTAL = sum(1 for sc in T['scenes'] if sc['level'] >= 1 and not sc.get('close'))
TOTAL_DUR = float(T.get('total') or 1.0)
FACT_AT = {sc['id']: sc.get('fact_at') for sc in S['scenes']}
if S.get('highlight'):
    E.HIGHLIGHT.update(S['highlight'])

# 25%, 50%, 75% auto-thumbnail anchor times (global video seconds)
AUTO_MARKS = [TOTAL_DUR * 0.25, TOTAL_DUR * 0.50, TOTAL_DUR * 0.75]
AUTO_THEMES = ['day', 'gold', 'comic']
AUTO_POSES = ['flex', 'lift', 'celebrate']
AUTO_EXPRS = ['determined', 'hero', 'shocked']


def _guess_prop(topic_text, idx):
    low = (topic_text or '').lower()
    if any(w in low for w in ('$', 'dollar', 'money', 'luck', 'rich', 'million', 'billion')):
        return ['money', 'money', 'car'][idx % 3]
    if any(w in low for w in ('time', 'breath', 'pause', 'loop', 'future', 'clock', 'sleep')):
        return ['clock', 'car', 'clock'][idx % 3]
    if any(w in low for w in ('strong', 'lift', 'gravity', 'tall', 'jump', 'fast')):
        return ['weight', 'car', 'car'][idx % 3]
    return ['weight', 'car', 'money'][idx % 3]


def _autothumb_spec(global_t, sc):
    """If global_t is inside a 25%/50%/75% payoff window, return (alpha, idx, spec)."""
    for idx, mark in enumerate(AUTO_MARKS):
        dist = abs(global_t - mark)
        if dist <= 1.00:
            # Smooth fade in/out over 0.25s at edges, 100% solid for +-0.75s around the exact mark
            alpha = 1.0 if dist <= 0.75 else clamp((1.00 - dist) / 0.25)
            custom = (S.get('auto_thumb_beats') or [])
            beat = custom[idx] if idx < len(custom) and isinstance(custom[idx], dict) else {}
            badge = (beat.get('badge') or sc.get('tag') or ('STAGE %d' % max(1, sc.get('level', idx + 1)))).upper()
            headline = (beat.get('headline') or sc.get('name') or S.get('topic', 'WHAT IF?')).upper()
            theme = beat.get('theme') or AUTO_THEMES[idx % 3]
            pose = beat.get('pose') or AUTO_POSES[idx % 3]
            expr = beat.get('expression') or AUTO_EXPRS[idx % 3]
            prop = beat.get('prop') or _guess_prop(S.get('topic', ''), idx)
            return alpha, idx, (badge, headline, theme, pose, expr, prop)
    return 0.0, -1, None


def _near_auto_mark(global_t, margin=3.5):
    return any(abs(global_t - m) <= margin for m in AUTO_MARKS)


def build(sid):
    sc = SCENES[sid]
    C = Ctx(sc)
    draw = scenes.BUILDERS[sid](C)
    chunks = []
    for ln in sc['lines']:
        chunks += caption_chunks(ln)
    spans = []
    for i, (s0, e0, words) in enumerate(chunks):
        nxt = chunks[i + 1][0] if i + 1 < len(chunks) else e0 + 0.25
        end = nxt if nxt - e0 < 0.3 else e0 + 0.25
        spans.append((s0 - sc['start'], end - sc['start'], words))
    return sc, C, draw, spans


def frame(c, sc, C, draw, spans, t, clean=False):
    c.clear(skia.ColorBLACK)
    draw(c, t)
    global_t = sc['start'] + t

    # Engineered 25%/50%/75% high-contrast visual payoff beat
    at_alpha, _, at_spec = _autothumb_spec(global_t, sc)
    if at_alpha > 0.0 and at_spec is not None:
        badge, headline, theme, pose, expr, prop = at_spec
        if at_alpha < 0.99:
            c.saveLayerAlpha(None, int(255 * at_alpha))
            SK.draw_payoff_hero(c, global_t, badge=badge, headline=headline, theme=theme,
                                pose=pose, expression=expr, prop=prop)
            c.restore()
        else:
            SK.draw_payoff_hero(c, global_t, badge=badge, headline=headline, theme=theme,
                                pose=pose, expression=expr, prop=prop)
        return  # Keep auto-thumbnail payoff frame 100% crisp, full-frame, caption-free & slam-free

    if clean:
        return
    lvl = sc['level']
    near_mark = _near_auto_mark(global_t, margin=3.5)
    if lvl >= 1 and not sc.get('close'):
        a = ss(0.7, 1.05, t) * (1 - ss(C.dur - 0.5, C.dur - 0.2, t))
        hud(c, lvl, sc['name'], a=a, t=t, label=sc.get('tag'), total=max(1, TOTAL))
        fi = FACT_AT.get(sc['id'])
        if fi is not None and sc.get('fact') and fi < len(C.ls):
            t0 = C.ls[fi] + 0.25
            end = C.ls[fi + 1] - 0.45 if fi + 1 < len(C.ls) else C.dur - 0.6
            fact_card(c, t - t0, max(3.0, end - t0), sc['fact'])
        if not near_mark:
            level_slam(c, t, lvl, sc['name'], label=sc.get('tag'))
    for (s0, e0, words) in spans:
        if s0 <= t < e0:
            draw_caption(c, words, t - s0)
            break
    if not near_mark:
        # 0.00s visual hook on the very first scene (no black fade-in!)
        fin = 0.0 if sc['id'] == ORDER[0] else (1 - clamp(t / 0.18))
        fout = ss(C.dur - 0.18, C.dur, t)
        k = max(fin, fout)
        if k > 0:
            fill(c, '#000000', k)


def surface():
    arr = np.zeros((H, W, 4), np.uint8)
    surf = skia.Surface(arr, colorType=skia.kRGBA_8888_ColorType)
    return arr, surf, surf.getCanvas()


def still(sid, t, clean=False, outdir=None):
    import PIL.Image as I
    sc, C, draw, spans = build(sid)
    arr, surf, c = surface()
    t = min(max(0.0, t), max(0.0, C.dur - 0.05))
    frame(c, sc, C, draw, spans, t, clean)
    outdir = outdir or os.path.join(BUILD, 'stills')
    os.makedirs(outdir, exist_ok=True)
    fn = os.path.join(outdir, '%s_%06.2f%s.jpg' % (sid, t, '_clean' if clean else ''))
    I.fromarray(arr[:, :, :3].copy()).save(fn, quality=88)
    return fn


def export_autothumbs():
    """Render and save the exact 25%, 50%, and 75% auto-thumbnail frames as PNGs in build/check/."""
    import PIL.Image as I
    outdir = os.path.join(BUILD, 'check')
    os.makedirs(outdir, exist_ok=True)
    saved = []
    for pct, mark in zip((25, 50, 75), AUTO_MARKS):
        target_sc = T['scenes'][-1]
        for sc in T['scenes']:
            if sc['start'] <= mark <= sc['end']:
                target_sc = sc
                break
        sc, C, draw, spans = build(target_sc['id'])
        arr, surf, c = surface()
        local_t = min(max(0.0, mark - sc['start']), max(0.0, C.dur - 0.05))
        frame(c, sc, C, draw, spans, local_t, clean=False)
        fn = os.path.join(outdir, 'autothumb_%d.png' % pct)
        I.fromarray(arr[:, :, :3].copy()).save(fn)
        saved.append(fn)
    return saved


def render_scene(sid):
    sc, C, draw, spans = build(sid)
    arr, surf, c = surface()
    outdir = os.path.join(BUILD, 'scenes_out')
    os.makedirs(outdir, exist_ok=True)
    n = max(1, int(round(C.dur * FPS)))
    idx = ORDER.index(sid)
    tmp = os.path.join(outdir, '%02d_%s.tmp.mp4' % (idx, sid))
    out = os.path.join(outdir, '%02d_%s.mp4' % (idx, sid))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H),
           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
           '-r', str(FPS), '-threads', '1', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(n):
        frame(c, sc, C, draw, spans, f / FPS)
        p.stdin.write(arr.tobytes())
    p.stdin.close()
    rc = p.wait()
    if rc == 0:
        os.replace(tmp, out)
    print('%s: %d frames in %.0fs rc=%d' % (sid, n, time.time() - t0, rc), flush=True)
    return rc


def sheets():
    """3 stills per scene + contact sheets + 25%/50%/75% auto-thumbnail previews."""
    import PIL.Image as I
    import PIL.ImageDraw as D
    outdir = os.path.join(BUILD, 'sheets')
    os.makedirs(outdir, exist_ok=True)
    files = []
    for sid in ORDER:
        C = Ctx(SCENES[sid])
        ts = [C.ls[min(1, len(C.ls) - 1)] + 0.6 if C.ls else 0.6,
              C.dur * 0.55,
              (C.ls[-1] + C.ld[-1] * 0.6) if C.ls else max(0.2, C.dur - 0.5)]
        for t in ts:
            files.append(still(sid, t, outdir=os.path.join(BUILD, 'stills')))
    out = []
    for k in range(0, len(files), 6):
        group = files[k:k + 6]
        w, h = 960, 540
        sheet = I.new('RGB', (2 * w, 3 * h), 'black')
        d = D.Draw(sheet)
        for i, f in enumerate(group):
            im = I.open(f).resize((w, h))
            sheet.paste(im, ((i % 2) * w, (i // 2) * h))
            d.rectangle([(i % 2) * w, (i // 2) * h, (i % 2) * w + 420, (i // 2) * h + 30], fill='black')
            d.text(((i % 2) * w + 8, (i // 2) * h + 8), os.path.basename(f), fill='yellow')
        fn = os.path.join(outdir, 'sheet_%02d.jpg' % (k // 6 + 1))
        sheet.save(fn, quality=82)
        out.append(fn)
    export_autothumbs()
    print('\n'.join(out))


if __name__ == '__main__':
    if A.autothumbs:
        print('\n'.join(export_autothumbs()))
        sys.exit(0)
    if A.still:
        for item in A.still.split(','):
            sid, tt = item.split(':')
            print(still(sid, float(tt), A.clean))
        sys.exit(0)
    if A.sheet:
        sheets()
        sys.exit(0)
    sids = ORDER if A.scenes == 'all' else A.scenes.split(',')
    from multiprocessing import Pool
    with Pool(A.jobs) as pool:
        rcs = pool.map(render_scene, sids, chunksize=1)
    if any(rcs):
        sys.exit('Some scenes failed: %s' % [s for s, r in zip(sids, rcs) if r])
    export_autothumbs()
