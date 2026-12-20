"""Video bank: build finished, QA-passed episodes ahead of time, then publish them one at a time on the normal schedule.

Why: Gemini builds are free, so a channel can get many videos ahead. But the media branch holds one video, Make uploads
one per check, and the channel posts every other day, so the bank keeps the posting schedule exactly as it is. Only the
building happens early.

Where things live:
- bank.json (on main): the queue, oldest first: [{"episode", "slug", "title", "ep_dir", "asset", "asset_id", "created_at"}]
- a DRAFT GitHub release tagged "video-bank": one .tar.gz per banked episode (final video, Shorts, thumbnail, the JSON
  publish.py needs). A draft is visible only to people with push access, and release files are kept out of git
  history, so the repo does not grow.
- the episode folder (script.json, meta.json, scenes.py ...) is committed to main when it is banked, like a normal build.

Used by engine/build_episode.py and dogs/build_episode.py:
  --bank          build + full visual QA, then deposit() instead of publishing
  (scheduled run) when bank.json has an episode, publish the oldest one instead of building a new one

Needs GITHUB_TOKEN (Actions) and GITHUB_REPOSITORY. Stdlib only.
"""
import datetime as dt
import fnmatch
import glob
import json
import os
import subprocess
import tarfile
import time
import urllib.error
import urllib.request

ENGINE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ENGINE)
BANK_JSON = os.path.join(REPO, 'bank.json')
TAG = 'video-bank'
API = 'https://api.github.com'
UPLOADS = 'https://uploads.github.com'
KEEP = ('final.mp4', 'thumbnail*.jpg', '*.json', 'short*.mp4', 'short*_cover.jpg', 'captions.srt')
KEEP_DIRS = ('check',)


def load():
    return json.load(open(BANK_JSON)) if os.path.exists(BANK_JSON) else []


def save(entries):
    json.dump(entries, open(BANK_JSON, 'w'), indent=1, ensure_ascii=False)


def next_episode(published):
    """Next episode number after everything published (episodes.json) and everything already banked."""
    nums = [int(e['episode']) for e in published] + [int(e['episode']) for e in load()]
    return (max(nums) + 1) if nums else 1


# ---------- GitHub API (draft release that holds the files) ----------

def _repo():
    r = os.environ.get('GITHUB_REPOSITORY', '').strip()
    if not r:
        raise SystemExit('GITHUB_REPOSITORY is not set (bank.py runs inside GitHub Actions).')
    return r


def _req(method, url, data=None, headers=None, raw=False, timeout=600):
    tok = os.environ.get('GITHUB_TOKEN', '').strip()
    h = {'Authorization': 'Bearer %s' % tok, 'Accept': 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28'}
    h.update(headers or {})
    body = data if (data is None or isinstance(data, bytes)) else json.dumps(data).encode()
    if body is not None and 'Content-Type' not in h:
        h['Content-Type'] = 'application/json'
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h, method=method), timeout=timeout) as r:
                out = r.read()
                return out if raw else (json.loads(out) if out else {})
        except urllib.error.HTTPError as e:
            if e.code in (500, 502, 503, 504) and attempt < 3:
                time.sleep(5 * (attempt + 1))
                continue
            raise SystemExit('GitHub API %s %s -> HTTP %d: %s' % (method, url.split('?')[0], e.code, e.read()[:300]))


def release():
    """The draft release that holds the bank (created on first use)."""
    for rel in _req('GET', '%s/repos/%s/releases?per_page=100' % (API, _repo())):
        if rel.get('tag_name') == TAG:
            return rel
    return _req('POST', '%s/repos/%s/releases' % (API, _repo()), {
        'tag_name': TAG, 'name': 'Video bank (draft, not public)', 'draft': True,
        'body': 'Finished episodes waiting for their posting slot. Managed by engine/bank.py; do not publish this release.'})


# ---------- pack / unpack ----------

def pack(ep_dir, out_path):
    build = os.path.join(ep_dir, 'build')
    with tarfile.open(out_path, 'w:gz', compresslevel=1) as tar:
        for name in sorted(os.listdir(build)):
            p = os.path.join(build, name)
            if os.path.isfile(p) and any(fnmatch.fnmatch(name, k) for k in KEEP):
                tar.add(p, arcname='build/' + name)
            elif os.path.isdir(p) and name in KEEP_DIRS:
                tar.add(p, arcname='build/' + name)
    return out_path


def _git(*args, check=True):
    print('+ git', ' '.join(args), flush=True)
    return subprocess.run(['git', '-C', REPO] + list(args), check=check)


def _commit_and_push(paths, message):
    _git('-c', 'user.name=github-actions[bot]', '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com',
         'add', '--', *paths)
    if subprocess.run(['git', '-C', REPO, 'diff', '--cached', '--quiet']).returncode == 0:
        return
    _git('-c', 'user.name=github-actions[bot]', '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com',
         'commit', '-qm', message)
    for attempt in range(4):
        if _git('push', 'origin', 'HEAD:main', check=False).returncode == 0:
            return
        _git('pull', '--rebase', '--depth=50', 'origin', 'main', check=False)
        time.sleep(5)
    raise SystemExit('Could not push %s to main.' % message)


def deposit(ep_dir, episode, slug, title, extra_paths=()):
    """Upload a finished episode to the bank and record it on main (its folder, bank.json and extra_paths)."""
    asset = 'ep%02d-%s.tar.gz' % (int(episode), slug)
    tmp = os.path.join('/tmp', asset)
    pack(ep_dir, tmp)
    mb = os.path.getsize(tmp) / 1e6
    print('Bank: packed %s (%.1f MB)' % (asset, mb), flush=True)
    rel = release()
    for a in rel.get('assets', []):   # a re-run of the same episode replaces its file
        if a['name'] == asset:
            _req('DELETE', '%s/repos/%s/releases/assets/%d' % (API, _repo(), a['id']))
    up = _req('POST', '%s/repos/%s/releases/%d/assets?name=%s' % (UPLOADS, _repo(), rel['id'], asset),
              open(tmp, 'rb').read(), headers={'Content-Type': 'application/gzip'}, timeout=1800)
    branch = os.environ.get('GITHUB_REF_NAME', 'main')
    if branch != 'main':
        # Test run from a branch: prove the round trip (upload, download, same bytes), then clean up. Nothing is
        # recorded on main, because pushing this branch's HEAD to main would merge the branch.
        back = _download_asset(int(up['id']))
        same = len(back) == os.path.getsize(tmp)
        _req('DELETE', '%s/repos/%s/releases/assets/%d' % (API, _repo(), int(up['id'])))
        print('BANK TEST on %s: upload + download %s (%d bytes); test file deleted, nothing recorded on main.'
              % (branch, 'OK' if same else 'MISMATCH', len(back)), flush=True)
        if not same:
            raise SystemExit('Bank round trip failed.')
        return
    entries = [e for e in load() if int(e['episode']) != int(episode)]
    entries.append({'episode': int(episode), 'slug': slug, 'title': title,
                    'ep_dir': os.path.relpath(ep_dir, REPO), 'asset': asset, 'asset_id': up['id'],
                    'size_mb': round(mb, 1),
                    'created_at': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')})
    entries.sort(key=lambda e: int(e['episode']))
    save(entries)
    files = [p for p in glob.glob(os.path.join(ep_dir, '*')) if os.path.isfile(p)]
    _commit_and_push([os.path.relpath(p, REPO) for p in files] + ['bank.json'] + list(extra_paths),
                     'Bank episode %d: %s (Gemini Actions)' % (int(episode), title))
    print('BANKED: episode %d "%s" (%d in the bank)' % (int(episode), title, len(entries)), flush=True)


def oldest():
    entries = load()
    return min(entries, key=lambda e: int(e['episode'])) if entries else None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _download_asset(asset_id):
    """Asset bytes. GitHub answers with a redirect to a signed storage URL, which must be fetched WITHOUT the token
    (the storage refuses a request that carries two kinds of authorization)."""
    tok = os.environ.get('GITHUB_TOKEN', '').strip()
    req = urllib.request.Request('%s/repos/%s/releases/assets/%d' % (API, _repo(), asset_id),
                                 headers={'Authorization': 'Bearer %s' % tok, 'Accept': 'application/octet-stream'})
    opener = urllib.request.build_opener(_NoRedirect)
    for attempt in range(4):
        try:
            with opener.open(req, timeout=600) as r:   # no redirect: the file came straight back
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 307, 308) and e.headers.get('Location'):
                with urllib.request.urlopen(e.headers['Location'], timeout=1800) as r:
                    return r.read()
            if e.code in (500, 502, 503, 504) and attempt < 3:
                time.sleep(5 * (attempt + 1))
                continue
            raise SystemExit('Could not download bank file %d: HTTP %d' % (asset_id, e.code))

def withdraw(entry):
    """Download and unpack a banked episode into its folder; return the episode folder."""
    ep_dir = os.path.join(REPO, entry['ep_dir'])
    tmp = os.path.join('/tmp', entry['asset'])
    open(tmp, 'wb').write(_download_asset(int(entry['asset_id'])))
    with tarfile.open(tmp, 'r:gz') as tar:
        for m in tar.getmembers():   # only plain files and folders under build/
            if not m.name.startswith('build/') or '..' in m.name or not (m.isfile() or m.isdir()):
                raise SystemExit('Unexpected entry in bank file: %s' % m.name)
        tar.extractall(ep_dir)
    print('Bank: unpacked %s into %s' % (entry['asset'], ep_dir), flush=True)
    return ep_dir


def remove(entry, extra_paths=()):
    """After a banked episode is published: drop it from bank.json and delete its file."""
    save([e for e in load() if int(e['episode']) != int(entry['episode'])])
    try:
        _req('DELETE', '%s/repos/%s/releases/assets/%d' % (API, _repo(), int(entry['asset_id'])))
    except SystemExit as e:
        print('Bank: could not delete the published file (%s); it can be removed by hand.' % e, flush=True)
    _commit_and_push(['bank.json'] + list(extra_paths), 'Bank: episode %d published, removed from bank' % int(entry['episode']))


TARGET = 30   # Daniel: get 30 videos ahead per channel (bank + scheduled on YouTube)


def scheduled_ahead(now=None):
    """Episodes already handed to Make with a publish time still in the future."""
    import schedule
    now = now or dt.datetime.now(dt.timezone.utc)
    p = os.path.join(REPO, 'episodes.json')
    eps = json.load(open(p)) if os.path.exists(p) else []
    return sum(1 for e in eps if e.get('publish_at') and schedule.parse_utc(e['publish_at']) > now)


def ready_to_post(raw, make_check, min_gap_hours):
    """(ok, message). A banked episode goes to the media branch as soon as Make has had its chance at the one there,
    so videos are uploaded and scheduled ahead instead of one per slot. min_gap_hours keeps an unverified YouTube
    channel under its daily upload limit and gives Make two daily tries at each video before it is replaced."""
    import schedule
    now = dt.datetime.now(dt.timezone.utc)
    ahead = scheduled_ahead(now)
    if ahead >= TARGET:
        return False, 'BANK WAIT: %d videos are already scheduled ahead (target %d).' % (ahead, TARGET)
    try:
        req = urllib.request.Request(raw + '/episode.json?nocache=%d' % time.time(), headers={'Cache-Control': 'no-cache'})
        live = json.loads(urllib.request.urlopen(req, timeout=30).read())
    except Exception as e:  # noqa: BLE001  (no media branch yet)
        print('media branch: %s' % e, flush=True)
        live = None
    if live and live.get('created_at'):
        pushed = schedule.parse_utc(live['created_at'])
        seen = schedule.next_check(pushed, make_check)
        if seen > now:
            return False, ('BANK WAIT: episode %s on the media branch has not reached Make yet (Make checks %s).'
                           % (live.get('episode'), seen.strftime('%a %b %d %I:%M %p ET')))
        hours = (now - pushed).total_seconds() / 3600
        if hours < min_gap_hours:
            return False, ('BANK WAIT: the last video went to Make %.0f h ago; this channel sends one at most every %d h.'
                           % (hours, min_gap_hours))
    return True, 'BANK READY: %d scheduled ahead, %d in the bank.' % (ahead, len(load()))


if __name__ == '__main__':
    for e in load():
        print('%3d  %-40s %6.1f MB  banked %s' % (e['episode'], e['title'][:40], e.get('size_mb', 0), e['created_at']))
