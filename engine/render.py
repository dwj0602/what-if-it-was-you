"""Render the episode's scenes to build/scenes_out/NN_<id>.mp4 (one file per scene, 1920x1080, 30 fps).

Usage:
  python engine/render.py EP                       # all scenes, 2 processes
  python engine/render.py EP --scenes dreamer,mars # only some scenes
  python engine/render.py EP --still dreamer:4.5,mars:10   # JPEG stills -> build/stills/
  python engine/render.py EP --still dreamer:4.5 --clean   # stills without captions/HUD (thumbnails)
  python engine/render.py EP --sheet               # 3 stills per scene + contact sheets -> build/sheets/

EP's scenes.py must define BUILDERS = {scene_id: builder}; builder(C) returns draw(c, t).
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
ap.add_argument('--scenes', default='all')
ap.add_argument('--still', default=None, help='sid:time,sid:time')
ap.add_argument('--clean', action='store_true', help='stills without captions, HUD and fact cards')
ap.add_argument('--sheet', action='store_true', help='contact sheets of 3 stills per scene')
ap.add_argument('--jobs', type=int, default=2)
A = ap.parse_args()

EP, BUILD, S = episode(A.ep)
T = timeline(BUILD)
import engine  # noqa: E402
from engine import *  # noqa: E402,F401
from scenekit import Ctx  # noqa: E402
import scenes  # noqa: E402  (the episode's scenes.py)

engine.HIGHLIGHT.update(S.get('highlight', []))
from common import CHANNEL  # noqa: E402
engine.YEL = CHANNEL.get('accent', engine.YEL)
TOTAL = len([s for s in T['scenes'] if s['level'] >= 1 and not s.get('close')])
SCENES = {s['id']: s for s in T['scenes']}
ORDER = [s['id'] for s in T['scenes']]
FACT_AT = {s['id']: s.get('fact_at') for s in S['scenes']}
FACT_AT.update({k: v for k, v in getattr(scenes, 'FACT_AT', {}).items() if FACT_AT.get(k) is None})
missing = [s for s in ORDER if s not in scenes.BUILDERS]
if missing:
    sys.exit('scenes.py has no builder for: %s' % ', '.join(missing))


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
    if clean:
        return
    lvl = sc['level']
    if lvl >= 1 and not sc.get('close'):
        a = ss(1.15, 1.55, t) * (1 - ss(C.dur - 0.6, C.dur - 0.25, t))
        hud(c, lvl, sc['name'], a=a, t=t, label=sc.get('tag'), total=TOTAL)
        fi = FACT_AT.get(sc['id'])
        if fi is not None and sc.get('fact'):
            t0 = C.ls[fi] + 0.25
            end = C.ls[fi + 1] - 0.45 if fi + 1 < len(C.ls) else C.dur - 0.6
            fact_card(c, t - t0, max(3.0, end - t0), sc['fact'])
        level_slam(c, t, lvl, sc['name'], label=sc.get('tag'))
    for (s0, e0, words) in spans:
        if s0 <= t < e0:
            draw_caption(c, words, t - s0)
            break
    fin = 1 - clamp(t / 0.2) if sc['id'] != ORDER[0] else 1 - clamp(t / 0.5)
    fout = ss(C.dur - 0.2, C.dur, t)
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
    t = min(max(0.0, t), C.dur - 0.05)
    frame(c, sc, C, draw, spans, t, clean)
    outdir = outdir or os.path.join(BUILD, 'stills')
    os.makedirs(outdir, exist_ok=True)
    fn = os.path.join(outdir, '%s_%06.2f%s.jpg' % (sid, t, '_clean' if clean else ''))
    I.fromarray(arr[:, :, :3].copy()).save(fn, quality=88)
    return fn


def render_scene(sid):
    sc, C, draw, spans = build(sid)
    arr, surf, c = surface()
    outdir = os.path.join(BUILD, 'scenes_out')
    os.makedirs(outdir, exist_ok=True)
    n = int(round(C.dur * FPS))
    idx = ORDER.index(sid)
    tmp = os.path.join(outdir, '%02d_%s.tmp.mp4' % (idx, sid))
    out = os.path.join(outdir, '%02d_%s.mp4' % (idx, sid))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H),
           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p',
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
    """3 stills per scene (early / middle / late, captions on), 6 stills per sheet."""
    import PIL.Image as I
    import PIL.ImageDraw as D
    outdir = os.path.join(BUILD, 'sheets')
    os.makedirs(outdir, exist_ok=True)
    files = []
    for sid in ORDER:
        C = Ctx(SCENES[sid])
        ts = [C.ls[min(1, len(C.ls) - 1)] + 0.6, C.dur * 0.55, C.ls[-1] + C.ld[-1] * 0.6]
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
    print('\n'.join(out))


if __name__ == '__main__':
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
