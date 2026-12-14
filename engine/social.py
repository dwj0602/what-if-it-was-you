"""social.json: the queue of Shorts for Instagram, Facebook, Pinterest and TikTok.

YouTube gets every Short at once (scheduled). The other platforms can't schedule through their APIs, so a Make
scenario reads social.json from the media branch every hour and posts each entry once its post_at has passed.
The media branch is replaced every week, so build() carries over the previous video's Shorts that are not
posted yet (their files are copied in as ep<N>_short<k>.mp4). Each Short has a vertical cover frame
<file>_cover.jpg (Pinterest needs a cover image for video Pins).
"""
import datetime as dt
import json
import os
import time
import urllib.request


def _caption(title, handle, hashtags, platform):
    t = title.replace(' #shorts', '').replace('#shorts', '').strip()
    tags = [h if h.startswith('#') else '#' + h for h in hashtags][:4]
    if platform == 'tiktok':
        return ('%s %s' % (t, ' '.join(tags[:3]))).strip()[:150]
    return '%s\n\nFull video on YouTube: %s\n\n%s' % (t, handle, ' '.join(tags + ['#reels']))


def entry(episode, k, file, sh, handle, hashtags):
    return {'episode': episode, 'k': k, 'file': file, 'post_at': sh['publish_at'],
            'title': sh['title'].replace(' #shorts', ''),
            'caption_instagram': _caption(sh['title'], handle, hashtags, 'instagram'),
            'caption_facebook': _caption(sh['title'], handle, hashtags, 'facebook'),
            'caption_tiktok': _caption(sh['title'], handle, hashtags, 'tiktok'),
            'cover': file.replace('.mp4', '_cover.jpg'),
            'key': 'ep%d-short%d' % (episode, k)}


def build(info, shorts, raw, handle, hashtags, tmpdir):
    out = [entry(info['episode'], k, sh['file'], sh, handle, hashtags) for k, sh in enumerate(shorts, 1)]
    try:
        prev = json.loads(urllib.request.urlopen(raw + '/social.json?nocache=%d' % time.time(), timeout=30).read())
    except Exception:  # noqa: BLE001  (first run, or no queue yet)
        prev = []
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=26)  # Pinterest checks every 12 h since Dec 14, 2026 (Make operations); keep a margin
    for e in prev:
        if e.get('episode') == info['episode']:
            continue
        if dt.datetime.fromisoformat(e['post_at'].replace('Z', '+00:00')) < cutoff:
            continue
        name = e['file'] if str(e.get('key', '')).startswith('extra-') else 'ep%d_short%d.mp4' % (e['episode'], e['k'])
        try:
            urllib.request.urlretrieve(raw + '/' + e['file'], os.path.join(tmpdir, name))
        except Exception as ex:  # noqa: BLE001
            print('could not carry over', e['file'], ex)
            continue
        cover = name.replace('.mp4', '_cover.jpg')
        try:
            urllib.request.urlretrieve(raw + '/' + e['cover'], os.path.join(tmpdir, cover))
        except Exception:  # noqa: BLE001  (older queues have no cover; Make falls back to thumbnail.jpg)
            cover = ''
        out.append(dict(e, file=name, cover=cover))
    out.sort(key=lambda e: e['post_at'])
    return out
