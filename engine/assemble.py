"""Join the rendered scenes and the mix into build/final.mp4 (H.264 + AAC, loudness -14 LUFS).

Usage: python engine/assemble.py EP
"""
import json
import os
import subprocess
import sys

from common import episode, run, timeline

EP, BUILD, S = episode(sys.argv[1])
T = timeline(BUILD)
outdir = os.path.join(BUILD, 'scenes_out')
files = [os.path.join(outdir, '%02d_%s.mp4' % (i, s['id'])) for i, s in enumerate(T['scenes'])]
missing = [f for f in files if not os.path.exists(f)]
if missing:
    sys.exit('Missing rendered scenes: %s' % ', '.join(os.path.basename(f) for f in missing))
mix = os.path.join(BUILD, 'mix.wav')
if not os.path.exists(mix):
    sys.exit('Missing build/mix.wav. Run engine/mix.py first.')

lst = os.path.join(BUILD, 'concat.txt')
with open(lst, 'w') as f:
    for p in files:
        f.write("file '%s'\n" % p)
video = os.path.join(BUILD, 'video_only.mp4')
run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', video])

# two-pass loudnorm to -14 LUFS / -1.5 dBTP
p1 = subprocess.run(['ffmpeg', '-hide_banner', '-i', mix, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
                     '-f', 'null', '-'], capture_output=True, text=True)
js = p1.stderr[p1.stderr.rindex('{'):p1.stderr.rindex('}') + 1]
m = json.loads(js)
af = ('loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:'
      'offset=%s:linear=true' % (m['input_i'], m['input_tp'], m['input_lra'], m['input_thresh'], m['target_offset']))
audio = os.path.join(BUILD, 'mix.m4a')
run(['ffmpeg', '-y', '-loglevel', 'error', '-i', mix, '-af', af, '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', audio])

tmp = os.path.join(BUILD, 'final.tmp.mp4')
out = os.path.join(BUILD, 'final.mp4')
run(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-i', audio, '-map', '0:v', '-map', '1:a', '-c', 'copy',
     '-shortest', '-movflags', '+faststart', tmp])
os.replace(tmp, out)
print(out, '%.1f MB' % (os.path.getsize(out) / 1e6))
