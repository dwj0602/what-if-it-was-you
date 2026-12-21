"""social.json: the queue of Shorts for Instagram, Facebook, Pinterest and TikTok.

YouTube gets every Short at once (scheduled). The other platforms can't schedule through their APIs, so a Make
scenario reads social.json from the media branch every hour and posts each entry once its post_at has passed.
The media branch is replaced every week, so build() carries over the previous video's Shorts that are not
posted yet (their files are copied in as ep<N>_short<k>.mp4). Each Short has a vertical cover frame
<file>_cover.jpg (Pinterest needs a cover image for video Pins).

Instagram captions follow the 2026 Instagram playbook (Dec 2026):
  1. a curiosity/stakes hook on the first line, kept within the first 125 characters (before "...more");
  2. a 1-2 sentence keyword-rich body for Instagram Search and Google Search indexing;
  3. a DM "send this to..." share CTA (sends per reach) plus a natural discussion prompt;
  4. at most 5 hyper-relevant niche hashtags (Instagram's Dec 2025 cap), never YouTube-specific phrasing.
Every entry also carries AI-audio disclosure flags (Instagram's Dec 2, 2026 realistic AI audio rule) and the
9:16 export spec. Existing keys are unchanged, so Make mappings keep working; new keys are additive.
"""
import datetime as dt
import json
import os
import re
import time
import urllib.request

HOOK_MAX = 125          # characters visible before Instagram's "...more"
MAX_HASHTAGS = 5        # Instagram hard cap since Dec 18, 2025
CAPTION_MAX = 2200      # Instagram caption limit

# Fallback profile if channel.json has no "instagram" block (kept per-channel by channel name).
_DEFAULTS = {
    'what if it was you': {
        'hashtags': ['#whatif', '#stickfigureanimation', '#hypotheticalscenarios', '#survivalscience', '#whatifitwasyou'],
        'body': 'This stick-figure What If story walks through every escalating stage of the scenario, step by step, until the stakes turn deadly. Stick-figure survival and hypothetical "what if you" stories.',
        'share_cta': "Send this to the friend who swears they'd survive to the end.",
        'discussion': 'How far would YOU make it?',
    },
    'inside out': {
        'hashtags': ['#animalfacts', '#howitworks', '#scienceanimation', '#naturemysteries', '#biologyexplained'],
        'body': 'A 2D animated science explainer that opens it up and shows how it actually works, piece by piece. Animated science, engineering and animal mysteries.',
        'share_cta': 'Send this to someone who loves wild science and animal facts.',
        'discussion': 'Which science or animal mystery should we animate next?',
    },
    'your life as': {
        'hashtags': ['#historyexplained', '#medievalhistory', '#ancienthistory', '#secondpersonhistory', '#yourlifeas'],
        'body': 'A second-person history story: step into this life and live the real daily routine, from waking up to the moments that decided everything. Immersive "your life as" history biographies.',
        'share_cta': "Send this to a history nerd who thinks they'd thrive back then.",
        'discussion': 'Which era should you live next?',
    },
}

_YT_PHRASES = re.compile(
    r'(subscribe|youtube|link in bio|link below|watch the (full|link)|full (video|episode)|on the channel|like and share)',
    re.I)
_HASHTAG = re.compile(r'(?<!\w)#[\w]+', re.U)
_OLD_BRAND = re.compile(r'(whathappenswhenyouquit|tenlevelsup|quit)', re.I)


def _channel():
    try:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'channel.json')
        return json.load(open(path, encoding='utf-8'))
    except Exception:  # noqa: BLE001
        return {}


def instagram_profile():
    ch = _channel()
    ig = dict(_DEFAULTS.get(str(ch.get('channel', '')).strip().lower(), _DEFAULTS['what if it was you']))
    ig.update({k: v for k, v in (ch.get('instagram') or {}).items() if v})
    return ig


def count_hashtags(text):
    return len(_HASHTAG.findall(text or ''))


def _clean_title(title):
    t = re.sub(r'#\w+', '', str(title or ''))
    t = t.replace('\u2014', ' | ')
    return re.sub(r'\s+', ' ', t).strip(' :-')


def _shorten(text, limit):
    text = text.strip()
    if len(text) <= limit:
        return text
    cut = text[:limit - 1]
    best = max(cut.rfind(sep) for sep in ('? ', '. ', '! ', ': ', '; ', ', '))
    if best >= 40:
        return cut[:best + 1].strip()
    sp = cut.rfind(' ')
    return (cut[:sp] if sp > 30 else cut).rstrip(' ,;:-') + '\u2026'


def hook_line(title):
    """First line: the title turned into a clean hook, always <= 125 characters."""
    t = _clean_title(title)
    if not t:
        t = 'What would you do?'
    return _shorten(t, HOOK_MAX)


def _topic(title, episode_title=''):
    """Short topic phrase for the SEO body (the long-video title when known, else the Short title)."""
    base = _clean_title(episode_title) or _clean_title(title)
    base = base.rstrip('?.! ')
    return base


def niche_hashtags(extra=None):
    ig = instagram_profile()
    tags = []
    for h in list(ig.get('hashtags') or []) + list(extra or []):
        h = h if str(h).startswith('#') else '#' + str(h)
        h = h.strip()
        if len(h) < 2 or _OLD_BRAND.search(h) or h.lower() in ('#shorts', '#reels', '#viral', '#fyp'):
            continue
        if h.lower() not in [x.lower() for x in tags]:
            tags.append(h)
    return tags[:MAX_HASHTAGS]


def instagram_caption(title, episode_title='', extra_hashtags=None):
    ig = instagram_profile()
    hook = hook_line(title)
    topic = _topic(title, episode_title)
    body = ig['body'].strip()
    # name the episode in the body for search, unless the hook already carries it
    if topic and len(topic) <= 80 and topic.lower() not in hook.lower():
        body = '%s. %s' % (topic.rstrip('.!?'), body)
    elif topic and len(topic) <= 80:
        pass  # topic already in the hook line
    cta = ig['share_cta'].strip()
    disc = ig.get('discussion', '').strip()
    tags = ' '.join(niche_hashtags(extra_hashtags))
    parts = [hook, body, (cta + (' ' + disc if disc else '')).strip(), tags]
    cap = '\n\n'.join(p for p in parts if p)
    # safety: strip any YouTube phrasing and enforce the 5-hashtag cap
    lines = []
    for para in cap.split('\n\n'):
        if _YT_PHRASES.search(para) and not para.startswith('#'):
            continue
        lines.append(para)
    cap = '\n\n'.join(lines)
    found = _HASHTAG.findall(cap)
    for h in found[MAX_HASHTAGS:]:
        cap = cap.replace(h, '', 1)
    cap = re.sub(r'[ \t]+\n', '\n', cap).strip()
    return cap[:CAPTION_MAX]


def _caption(title, handle, hashtags, platform):
    t = title.replace(' #shorts', '').replace('#shorts', '').strip()
    tags = [h if h.startswith('#') else '#' + h for h in hashtags][:4]
    if platform == 'tiktok':
        return ('%s %s' % (t, ' '.join(tags[:3]))).strip()[:150]
    if platform == 'instagram':
        return instagram_caption(title)
    return '%s\n\nFull video on YouTube: %s\n\n%s' % (t, handle, ' '.join(tags + ['#reels']))


def reel_metadata():
    """Additive Instagram Reel metadata: AI-audio disclosure (Dec 2, 2026) and clean 9:16 export spec."""
    return {
        'ai_generated_audio': True,
        'instagram_ai_label_required': True,
        'instagram_ai_label_note': 'Narrated with a realistic AI text-to-speech voice: turn on "Add AI label" when posting the Reel.',
        'reel_width': 1080,
        'reel_height': 1920,
        'reel_aspect_ratio': '9:16',
    }


def entry(episode, k, file, sh, handle, hashtags, episode_title=''):
    e = {'episode': episode, 'k': k, 'file': file, 'post_at': sh['publish_at'],
         'title': sh['title'].replace(' #shorts', ''),
         'caption_instagram': instagram_caption(sh['title'], episode_title),
         'caption_facebook': _caption(sh['title'], handle, hashtags, 'facebook'),
         'caption_tiktok': _caption(sh['title'], handle, hashtags, 'tiktok'),
         'cover': file.replace('.mp4', '_cover.jpg'),
         'key': 'ep%d-short%d' % (episode, k)}
    e.update(reel_metadata())
    return e


def _upgrade_carried(e):
    """Carried-over entries queued before this change still get the 2026 Instagram caption and AI flags."""
    e = dict(e)
    if e.get('title'):
        e['caption_instagram'] = instagram_caption(e['title'])
    for k, v in reel_metadata().items():
        e.setdefault(k, v)
    return e


def build(info, shorts, raw, handle, hashtags, tmpdir):
    ep_title = info.get('title', '')
    out = [entry(info['episode'], k, sh['file'], sh, handle, hashtags, ep_title) for k, sh in enumerate(shorts, 1)]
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
        out.append(_upgrade_carried(dict(e, file=name, cover=cover)))
    out.sort(key=lambda e: e['post_at'])
    return out
