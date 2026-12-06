"""English captions (.srt) from build/timeline.json, so a video's captions match its voiceover exactly.

publish.py calls write_srt() and puts captions.srt on the media branch. Upload it in Studio > Subtitles
(Make has no caption-upload module). Never raises: a caption problem must not stop a publish.
"""
import re


def _ts(t):
    t = max(0.0, float(t))
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return '%02d:%02d:%02d,%03d' % (h, m, s, ms)


def _wrap(text, width=42):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if len(t) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > 2:  # keep cues to two lines
        mid = (len(words) + 1) // 2
        lines = [' '.join(words[:mid]), ' '.join(words[mid:])]
    return '\n'.join(lines)


def build_srt(timeline):
    cues = []
    for sc in timeline.get('scenes', []):
        for ln in sc.get('lines', []):
            cap = re.sub(r'\s+', ' ', str(ln.get('cap', ''))).strip()
            if not cap or 'start' not in ln or 'dur' not in ln:
                continue
            a = float(ln['start'])
            b = a + max(0.8, float(ln['dur']) + 0.15)
            cues.append([a, b, cap])
    for i in range(len(cues) - 1):  # no overlaps
        cues[i][1] = min(cues[i][1], cues[i + 1][0] - 0.02)
    out = []
    for i, (a, b, cap) in enumerate(cues, 1):
        out.append('%d\n%s --> %s\n%s\n' % (i, _ts(a), _ts(b), _wrap(cap)))
    return '\n'.join(out)


def write_srt(timeline, path):
    try:
        srt = build_srt(timeline)
        if not srt.strip():
            return False
        open(path, 'w', encoding='utf-8').write(srt)
        return True
    except Exception as e:  # noqa: BLE001
        print('captions: skipped (%s)' % e)
        return False


if __name__ == '__main__':
    import json
    import sys
    print(build_srt(json.load(open(sys.argv[1]))))
