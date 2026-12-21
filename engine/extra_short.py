"""Publish a standalone (extra) Short: one timely vertical clip that is not cut from the weekly video.

Usage: python engine/extra_short.py episodes/xNN-slug --post 2026-12-11T23:00:00Z

Needs <episode>/build/short1.mp4 (made with the normal engine: make_vo -> render -> mix -> assemble -> shorts,
using "shorts": ["c1"], "shorts_count": 1 in script.json; see reference/standalone-short/ and EXTRA_SHORTS.md).
script.json must also have "extra_title", "extra_description", "hashtags" (and optionally "tags").

What it does:
  1. adds extra_<slug>.mp4 and extra_<slug>_cover.jpg to the media branch (a normal commit, not a force-push,
     so the weekly video's files stay) and appends an entry to social.json, so the Pinterest (and later
     Instagram/Facebook) scenarios post it once --post has passed;
  2. checks the public raw link serves the file;
  3. writes build/extra.json with everything the one-off Make YouTube upload needs (see EXTRA_SHORTS.md).
It does not touch main, episodes.json or topics.json.
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

from common import RAW, REMOTE, episode, run

try:
    from common import CHANNEL
    HANDLE = CHANNEL['handle']
except ImportError:  # Ten Levels Up has no channel.json
    HANDLE = '@TenLevelsUp'

ap = argparse.ArgumentParser()
ap.add_argument('ep')
ap.add_argument('--post', required=True, help='UTC time to go public, e.g. 2026-12-11T23:00:00Z')
A = ap.parse_args()
EP, BUILD, S = episode(A.ep)
short = os.path.join(BUILD, 'short1.mp4')
if not os.path.exists(short):
    sys.exit('Missing build/short1.mp4. Run engine/shorts.py first.')
post = dt.datetime.fromisoformat(A.post.replace('Z', '+00:00'))
if post < dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=30):
    sys.exit('--post must be at least 30 minutes in the future (YouTube needs time to process).')
slug = S['slug']
title = S['extra_title'].replace('<', '').replace('>', '')
if '#shorts' not in title:
    title = (title + ' #shorts')
title = title[:100]
tags = [h if h.startswith('#') else '#' + h for h in S.get('hashtags', [])][:4]
desc = (S['extra_description'].strip() + '\n\n'
        + ('SOURCES\n' + '\n'.join(S['sources']) + '\n\n' if S.get('sources') else '')
        + ' '.join(['#shorts'] + tags) + '\n\nNarrated with a computer-generated voice.')
desc = desc.replace('<', '').replace('>', '')[:4900]
name = 'extra_%s.mp4' % slug
cover = 'extra_%s_cover.jpg' % slug
plain = title.replace(' #shorts', '')

tmp = tempfile.mkdtemp(prefix='extra-')
run(['git', 'clone', '-q', '--depth', '1', '-b', 'media', REMOTE, tmp])
shutil.copy(short, os.path.join(tmp, name))
run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1.2', '-i', short, '-frames:v', '1', '-q:v', '3',
     os.path.join(tmp, cover)])
sj = os.path.join(tmp, 'social.json')
queue = json.load(open(sj)) if os.path.exists(sj) else []
queue = [e for e in queue if e.get('key') != 'extra-' + slug]
cap = '%s\n\nFull videos on YouTube: %s\n\n%s' % (plain, HANDLE, ' '.join(tags + ['#reels']))
import social  # noqa: E402  (2026 Instagram caption: hook + SEO body + DM share CTA + <=5 niche hashtags)
ig_cap = social.instagram_caption(plain)
queue.append({'episode': 0, 'k': 1, 'file': name, 'post_at': A.post, 'title': plain,
              'caption_instagram': ig_cap, 'caption_facebook': cap,
              'caption_tiktok': ('%s %s' % (plain, ' '.join(tags[:3])))[:150],
              'cover': cover, 'key': 'extra-' + slug, **social.reel_metadata()})
queue.sort(key=lambda e: e['post_at'])
json.dump(queue, open(sj, 'w'), indent=1, ensure_ascii=False)
g = ['git', '-C', tmp, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com']
run(g + ['add', '-A'])
run(g + ['commit', '-qm', 'Extra Short: %s' % plain])
for attempt in range(3):
    if subprocess.run(g + ['push', '-q', 'origin', 'media']).returncode == 0:
        break
    run(g + ['pull', '-q', '--rebase', 'origin', 'media'])
else:
    sys.exit('Push to media branch failed 3 times.')

url = RAW + '/' + name
ok = False
for i in range(20):
    try:
        h = urllib.request.urlopen(urllib.request.Request(url + '?nocache=%d' % time.time(), method='HEAD'), timeout=60)
        ok = int(h.headers.get('Content-Length', 0)) == os.path.getsize(short)
        if ok:
            break
    except Exception as e:  # noqa: BLE001
        print('waiting for raw link:', e)
    time.sleep(15)
info = {'file_url': url, 'title': title, 'description': desc, 'publish_at': A.post,
        'tags': (S.get('tags') or [t.lstrip('#') for t in tags] + ['shorts'])[:30]}
json.dump(info, open(os.path.join(BUILD, 'extra.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(info, indent=1, ensure_ascii=False))
print('Raw link check:', 'OK' if ok else 'NOT CONFIRMED - check ' + url)
