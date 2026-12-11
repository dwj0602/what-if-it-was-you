"""Hand the finished episode to Make: force-push episode.mp4 + thumbnail.jpg + episode.json to the `media` branch,
then record the episode on `main`.

Usage: python engine/publish.py EP [--dry-run]

The Make scenario "Ten Levels Up - Weekly YouTube Upload" reads
  https://raw.githubusercontent.com/dwj0602/ten-levels-up/media/episode.json
once a day. When the episode number is new, it downloads episode.mp4 and uploads it to YouTube as a
scheduled video that goes public at publish_at (the next free channel.json publish slot, unless meta.json sets publish_at).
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
from zoneinfo import ZoneInfo

from common import CHANNEL, ENGINE, RAW, REMOTE, REPO, episode, fmt_ts, run, timeline

ap = argparse.ArgumentParser()
ap.add_argument('ep')
ap.add_argument('--dry-run', action='store_true')
A = ap.parse_args()
EP, BUILD, S = episode(A.ep)
T = timeline(BUILD)
M = json.load(open(os.path.join(EP, 'meta.json')))
NY = ZoneInfo('America/New_York')

# 1. validation must pass
if subprocess.run([sys.executable, os.path.join(ENGINE, 'validate.py'), EP]).returncode != 0:
    sys.exit('Not publishing: validation failed.')


def next_slot(now=None):
    """Next free publish slot: a publish weekday at publish_hour, at least 3 h from now and after the last
    episode already queued in episodes.json (2 videos a week since Dec 11, 2026: channel.json publish_weekdays)."""
    now = now or dt.datetime.now(NY)
    days = CHANNEL.get('publish_weekdays') or [CHANNEL['publish_weekday']]
    after = now + dt.timedelta(hours=3)
    epj = os.path.join(REPO, 'episodes.json')
    log = [e for e in (json.load(open(epj)) if os.path.exists(epj) else []) if e.get('episode') != S.get('episode')]
    if log:
        last = dt.datetime.fromisoformat(log[-1]['publish_at'].replace('Z', '+00:00'))
        after = max(after, last + dt.timedelta(hours=12))
    d = now.date()
    for i in range(0, 15):
        day = d + dt.timedelta(days=i)
        cand = dt.datetime(day.year, day.month, day.day, CHANNEL['publish_hour'], 0, tzinfo=NY)
        if day.weekday() in days and cand > after:
            return cand
    return now + dt.timedelta(days=7)


publish_at = dt.datetime.fromisoformat(M['publish_at']) if M.get('publish_at') else next_slot()
publish_utc = publish_at.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

# 2. description with chapters built from the real timings
chap = []
for s in T['scenes']:
    if s['level'] == 0:
        name = 'Cold open'
    elif not s.get('close'):
        name = '%s: %s' % ((s.get('tag') or 'Part %d' % s['level']).title(), s['name'])
    else:
        name = CHANNEL['close_chapter']
    chap.append('%s %s' % (fmt_ts(0 if not chap else s['start']), name))
desc = M['description'].strip() + '\n\n' + CHANNEL['comment_prompt'] + '\n\nCHAPTERS\n' + '\n'.join(chap)
if M.get('sources'):
    desc += '\n\nSOURCES\n' + '\n'.join(M['sources'])
if M.get('hashtags'):
    desc += '\n\n' + ' '.join(M['hashtags'])
desc += '\n\nNarrated with a computer-generated voice.'
desc = desc.replace('<', '').replace('>', '')
if len(desc) > 4900:
    desc = desc[:4900].rsplit('\n', 1)[0]
title = M['title'].replace('<', '').replace('>', '')[:100]

# Shorts: channel.json short_slots, (days after the video, hour) in New York time (never in the past)
shorts = []
sj = os.path.join(BUILD, 'shorts.json')
if os.path.exists(sj):
    slots = [tuple(x) for x in CHANNEL['short_slots']]
    floor = dt.datetime.now(NY) + dt.timedelta(hours=3)
    for sh, (days, hour) in zip(json.load(open(sj)), slots):
        d = (publish_at + dt.timedelta(days=days)).date()
        when = dt.datetime(d.year, d.month, d.day, hour, 0, tzinfo=NY)
        while when < floor:
            when += dt.timedelta(days=1)
        sh['publish_at'] = when.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        sh['publish_at_local'] = when.strftime('%a %b %d %I:%M %p ET')
        sh['description'] = sh['description'].replace('<', '').replace('>', '')
        sh['title'] = sh['title'].replace('<', '').replace('>', '')[:100]
        shorts.append(sh)

info = {
    'episode': int(S['episode']),
    'slug': S['slug'],
    'title': title,
    'description': desc,
    'tags': M.get('tags', [])[:30],
    'publish_at': publish_utc,
    'publish_at_local': publish_at.strftime('%a %b %d %Y %I:%M %p ET'),
    'duration_s': round(T['total'], 1),
    'created_at': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    'shorts': shorts,
}
json.dump(info, open(os.path.join(BUILD, 'episode.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in info.items() if k not in ('description', 'shorts')}, indent=1))
for sh in shorts:
    print('Short:', sh['publish_at_local'], '|', sh['title'])
print('--- description ---\n' + desc)
if A.dry_run:
    sys.exit('Dry run: nothing pushed.')

# 3. media branch: one commit, force-pushed, so the repo never grows
tmp = tempfile.mkdtemp(prefix='tlu-media-')
shutil.copy(os.path.join(BUILD, 'final.mp4'), os.path.join(tmp, 'episode.mp4'))
shutil.copy(os.path.join(BUILD, 'thumbnail.jpg'), os.path.join(tmp, 'thumbnail.jpg'))
shutil.copy(os.path.join(BUILD, 'episode.json'), os.path.join(tmp, 'episode.json'))
tr_path = os.path.join(EP, 'translations.json')
if os.path.exists(tr_path):
    import localize
    loc = localize.build(info, json.load(open(tr_path)))
    if loc:
        json.dump(loc, open(os.path.join(tmp, 'localizations.json'), 'w'), ensure_ascii=False)
import captions
if captions.write_srt(T, os.path.join(tmp, 'captions.srt')):
    print('captions.srt added (upload in Studio > Subtitles)')
for sh in shorts:
    shutil.copy(os.path.join(BUILD, sh['file']), os.path.join(tmp, sh['file']))
    # vertical cover frame for Pinterest video Pins (1.2 s in: title card and Short overlay are on screen)
    run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '1.2', '-i', os.path.join(BUILD, sh['file']), '-frames:v', '1',
         '-q:v', '3', os.path.join(tmp, sh['file'].replace('.mp4', '_cover.jpg'))])
import social  # noqa: E402
queue = social.build(info, shorts, RAW, CHANNEL['handle'], M.get('hashtags', []), tmp)
json.dump(queue, open(os.path.join(tmp, 'social.json'), 'w'), indent=1, ensure_ascii=False)
print('social.json: %d Shorts queued for Instagram/Facebook/TikTok' % len(queue))
g = ['git', '-C', tmp]
run(g + ['init', '-q'])
run(g + ['checkout', '-q', '--orphan', 'media'])
run(g + ['-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'add', '-A'])
run(g + ['-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-qm',
         'Episode %d: %s' % (info['episode'], title)])
for attempt in range(3):
    if subprocess.run(g + ['push', '-f', REMOTE, 'media:media']).returncode == 0:
        break
    time.sleep(20)
else:
    sys.exit('Push to media branch failed 3 times.')

# 4. confirm the public links serve the new files (raw.githubusercontent caches for up to ~5 min)
ok = False
for i in range(30):
    try:
        req = urllib.request.Request(RAW + '/episode.json?nocache=%d' % time.time(), headers={'Cache-Control': 'no-cache'})
        live = json.loads(urllib.request.urlopen(req, timeout=30).read())
        if live.get('created_at') == info['created_at']:
            h = urllib.request.urlopen(urllib.request.Request(RAW + '/episode.mp4', method='HEAD'), timeout=60)
            ok = int(h.headers.get('Content-Length', 0)) == os.path.getsize(os.path.join(BUILD, 'final.mp4'))
            if ok:
                break
    except Exception as e:  # noqa: BLE001
        print('waiting for raw link:', e)
    time.sleep(20)
print('Public link check:', 'OK' if ok else 'NOT CONFIRMED (may still be cache - check %s/episode.json)' % RAW)

# 5. record on main
epj = os.path.join(REPO, 'episodes.json')
log = json.load(open(epj)) if os.path.exists(epj) else []
log = [e for e in log if e.get('episode') != info['episode']]
log.append({k: info[k] for k in ('episode', 'slug', 'title', 'publish_at', 'publish_at_local', 'duration_s', 'created_at')})
log.sort(key=lambda e: e['episode'])
json.dump(log, open(epj, 'w'), indent=1, ensure_ascii=False)
tpj = os.path.join(REPO, 'topics.json')
topics = json.load(open(tpj))
for tpc in topics:
    if tpc['slug'] == S['slug']:
        tpc['status'] = 'done'
        tpc['episode'] = info['episode']
json.dump(topics, open(tpj, 'w'), indent=1, ensure_ascii=False)
r = ['git', '-C', REPO]
run(r + ['add', os.path.relpath(EP, REPO), 'episodes.json', 'topics.json'])
run(r + ['-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', 'commit', '-qm',
         'Episode %d: %s\n\nCo-Authored-By: Claude <noreply@anthropic.com>' % (info['episode'], title)])
if subprocess.run(r + ['-c', 'push.negotiate=true', 'push', 'origin', 'HEAD:main']).returncode != 0:
    run(r + ['fetch', '--depth=50', 'origin', 'main'])
    run(r + ['rebase', 'origin/main'])
    run(r + ['-c', 'push.negotiate=true', 'push', 'origin', 'HEAD:main'])
print('\nPUBLISHED: episode %d "%s" goes public %s, plus %d Shorts' % (info['episode'], title, info['publish_at_local'], len(shorts)))
