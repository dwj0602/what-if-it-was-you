"""Automated episode builder powered by Google Gemini (text + vision QA) for the shared engine/ pipeline.

Follows RUNBOOK.md step-by-step so GitHub Actions can build, visually inspect, and publish episodes
automatically while keeping everything clean and maintainable for Claude long-term.

Usage:
  python3 engine/build_episode.py --check-only
  python3 engine/build_episode.py --dry-run [--force] [--slug ...] [--jobs 4]
  python3 engine/build_episode.py [--force] [--slug ...] [--jobs 4]
"""
import argparse
import datetime as dt
import glob
import json
import os
import py_compile
import re
import shutil
import subprocess
import sys


ENGINE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ENGINE)
sys.path.insert(0, ENGINE)

import bank  # noqa: E402
import gemini_client  # noqa: E402
from common import CHANNEL  # noqa: E402

IS_QUIT = 'quit' in CHANNEL.get('channel', '').lower()
IS_INSIDE_OUT = 'inside out' in CHANNEL.get('channel', '').lower()
IS_WHAT_IF = 'what if' in CHANNEL.get('channel', '').lower()

# Exact brand & diet/body-shape rules mirrored from what-happens-when-you-quit/engine/validate.py
QUIT_BRANDS = [
    'Marlboro', 'Camel', 'Newport', 'Juul', 'JUUL', 'Vuse', 'NJOY', 'Elf Bar', 'Elfbar', 'Geek Bar', 'Zyn', 'ZYN',
    'IQOS', 'Nicorette', 'Chantix', 'Champix', 'Zyban', 'Red Bull', 'Monster Energy', 'Starbucks', 'Dunkin',
    'Coca-Cola', 'Pepsi', 'Instagram', 'TikTok', 'Facebook', 'Snapchat', 'Twitter', 'Reddit', 'Netflix',
    'Fortnite', 'Roblox', 'Call of Duty', 'DraftKings', 'FanDuel', 'Budweiser', 'Heineken', 'Smirnoff',
    'Bacardi', 'Jack Daniel', 'iPhone', 'Samsung', 'Fitbit', 'Apple Watch',
]
QUIT_BODY_RE = re.compile(
    r'\b(weight|calorie|calories|belly|slim|slimmer|skinny|diet|dieting|pounds|lbs|kilos|body fat|burn fat|waist|six-pack|glow[- ]up)\b',
    re.I,
)
WHAT_IF_UNSAFE_RE = re.compile(
    r'\b(cartel|fentanyl|cocaine|heroin|meth|methamphetamine|overdose|selling drugs|drug dealer|gang|king von|hazing|frat|suicide|self-harm|murder|homicide)\b',
    re.I,
)
LANGS = ('es', 'pt', 'hi', 'fr', 'de')


def run(cmd, cwd=REPO, capture=False):
    print('+', ' '.join(cmd), flush=True)
    if capture:
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return subprocess.run(cmd, cwd=cwd, check=True)


def check_queue_status():
    """Exact Step 0 guard from CLAUDE.md. Returns (status_code, message)."""
    ep_path = os.path.join(REPO, 'episodes.json')
    episodes = json.load(open(ep_path)) if os.path.exists(ep_path) else []
    with_pub = [e for e in episodes if e.get('publish_at')]
    latest = max(with_pub, key=lambda x: x['publish_at']) if with_pub else None
    if latest:
        pub_dt = dt.datetime.fromisoformat(latest['publish_at'].replace('Z', '+00:00'))
        if pub_dt > dt.datetime.now(dt.timezone.utc):
            return 'QUEUED', 'QUEUED: Video %d goes public %s' % (latest['episode'], latest.get('publish_at_local', latest['publish_at']))
    return 'BUILD', 'BUILD'


def channel_rules_text():
    if IS_QUIT:
        return (
            'CHANNEL: What Happens When You Quit (day-by-day timeline of what changes in your body and life when you quit a habit).\n'
            'STRICT HEALTH CONTENT RULES (mandatory - validate.py will block violations):\n'
            '- Accurate science ONLY from health agencies (CDC, NIH, NCI, NIDA, NIAAA, FDA, WHO, NHS) or peer-reviewed studies. List >= 3 real URLs in meta.sources.\n'
            '- NOT medical advice: the script MUST say once in plain words to talk to a doctor or pharmacist about the best way to quit.\n'
            '- ALCOHOL / DANGEROUS WITHDRAWAL: if topic involves alcohol/drinking/beer/wine/liquor/sober, the first 90 seconds MUST say: '
            '"If you drink heavily every day, stopping suddenly can be dangerous. Talk to a doctor before you stop." AND put that exact sentence in meta.safety.\n'
            '- HELP LINES: for smoking/vaping/nicotine/alcohol/cannabis/gambling, include meta.help with free confidential help (e.g. 1-800-QUIT-NOW / smokefree.gov or SAMHSA 1-800-662-4357).\n'
            '- NO diet or body-shape content: NEVER use words like weight, calories, belly, slim, skinny, diet, pounds, body fat, burn fat, waist, six-pack, glow-up.\n'
            '- NO brand names: NEVER name any cigarette, vape, drink, app, drug, or phone brand.\n'
            '- NOTHING graphic: no diseased organs, tumors, surgery, blood, needles, vomiting, hospital beds, or death. Stylised quitkit visuals only.\n'
        )
    if IS_INSIDE_OUT:
        return (
            'CHANNEL: Inside Out ("How a ___ Actually Works", blueprint-style cutaways of remarkable machines).\n'
            'CONTENT RULES:\n'
            '- Real, sourced engineering facts only (list >= 3 authoritative sources/URLs in meta.sources). Never invent specs or claim classified secrets.\n'
            '- Blueprint cutaway style: crisp light-blue line art (#cfe8ff) on deep blueprint navy, glowing accent (#FF8A1F) on the active subsystem.\n'
            '- Line 1 of EVERY chapter names the machine/subject in plain words so each Short stands alone.\n'
        )
    return (
        'CHANNEL: What If It Was You (2026 Stick-Figure "What If You..." Escalating Stories, modeled on @ConChaser, @DOOMPERK, @onesmallif).\n'
        'CONTENT RULES (MANDATORY):\n'
        '- 100% AD-SAFE: ZERO drugs, cartels, crime, gangs, hazing, violence, gore, self-harm, or real tragedies.\n'
        '- <=10s COLD-OPEN HOOK (Frame 0 Action): Scene 0 ("intro") MUST be strictly 2-3 punchy lines (<= 26 words total, <= 8-10 seconds) opening IMMEDIATELY on the extreme end-state action ("By Day 30, you accidentally flick a city bus into orbit. Rewind to Day 1."), so Chapter 1 starts by 0:10!\n'
        '- ESCALATING LADDER (8-10 chapters): Each chapter escalates by an order of magnitude (Day 1 -> Day 3 -> Day 7 -> Day 14 -> Day 21 -> Day 30, or Hour 1 -> Hour 30, or 10x -> 1,000,000x) with concrete physics, math, and relatable everyday comedy/chaos. ZERO textbook exposition or filler — every line advances the action or comedy, and EVERY chapter ends on an open-loop tease.\n'
        '- TARGET DURATION: 9:00 to 13:30 (540-810 seconds; strictly >8 min for mid-rolls and <14:50 unverified cap). Write 8-10 tight chapters with 13-17 punchy spoken lines per chapter (~1,550-1,900 words total).\n'
        '- TITLE PACKAGING: NEVER put a trailing "?" on meta.title, script.title, or title_tests! Use a declarative transformation/stakes title (~40-70 chars) pairing "What If You..." with a concrete stake or number (e.g. "What If You Got 10x Stronger Every Day for 30 Days").\n'
        '- ABRUPT BINGE OUTRO (5-8s): Scene "outro" MUST be strictly 2 short lines (<= 22 words total): punchy payoff + immediate next-episode visual bridge. NEVER say "subscribe", "like and subscribe", or "would you survive".\n'
        '- Real, sourced physics/math/science/psychology facts (list >= 3 real authoritative sources/URLs in meta.sources).\n'
        '- Line 1 of EVERY chapter names the scenario and current level in plain words so each native 9:16 Short stands alone.\n'
    )



def engagement_rules_text():
    """High-retention formats Daniel approved on Dec 20, 2026 (on top of the channel's content rules)."""
    common = (
        'ENGAGEMENT RULES (Dec 20, 2026):\n'
        '- Every chapter listed in "shorts" ends on an open loop: its last line teases the next reveal in the story\'s own words '
        '(for example "But the river was about to fight back."), so a Short viewer has to watch the full video to close it. '
        'NEVER write a line about the video itself ("in the full video", "watch the full video", "link below"): the same lines '
        'play in the long video. Every open-loop line must be different.\n'
        '- BRAIN TRICK, ONLY WHEN RELEVANT: if it fits this topic naturally, add ONE short "try it right now" brain trick or '
        'psychology experiment (a quick illusion, memory or attention test, or a "your brain is lying to you right now" moment) '
        'that the viewer does in real time, with a short pause line ("Try it. Three seconds.") and then the reveal of why it works. '
        'It must be a real, well-documented effect named in meta.sources, safe to try anywhere, and make no medical claims. '
        'Mark that chapter with "beat": "brain_trick". Skip it entirely when it would feel forced; never more than one per video.\n'
    )
    if IS_QUIT:
        return common + (
            '- LEVEL UNLOCKED LADDER: frame every day or milestone as a visible level the viewer unlocks ("DAY 3 UNLOCKED"). '
            'Put the milestone in each chapter\'s "tag", escalate so the biggest change comes last, and tease that final level '
            'in the intro. Mark each chapter "beat": "level_unlocked". All health rules above still apply.\n'
        )
    if IS_INSIDE_OUT:
        return common + (
            '- CURIOSITY GAP / X-RAY REVEAL: open each chapter with a question most viewers cannot answer about the machine, '
            'hold it for a line or two, then reveal the hidden mechanism with an X-ray cutaway ("wait, THAT\'s how it works?"). '
            'Mark these chapters "beat": "xray_reveal". Favour the most extreme, surprising mechanisms in the machine.\n'
        )
    return common + (
        '- ESCALATING MULTIPLIER LADDER: Every chapter MUST show a clear numeric/scale jump in its "tag" (e.g. "DAY 1", "DAY 4", "DAY 10", "DAY 30" or "HOUR 1", "HOUR 12", "HOUR 30") and escalate both the comedy and the real-world physics/math stakes.\n'
        '- DISTINCT PAYOFF ENDING: Never reuse a generic ending. The final chapter resolves the premise with a surprising physics/paradox twist and asks viewers how far they would make it.\n'
        '- AUTO-THUMBNAIL PAYOFF BEATS: Include top-level "auto_thumb_beats" with 3 objects (for 25%, 50%, 75% of the video), each having {"badge": "DAY 7", "headline": "1,000X STRONGER", "theme": "day|gold|comic|sunset|city|lab", "pose": "flex|lift|celebrate|run|fly", "expression": "hero|determined|shocked|smug", "prop": "car|weight|money|clock"}.\n'
        '- SHORT HOOK HEADERS: For every chapter listed in "shorts", include a punchy 4-7 word uppercase "short_hook" (e.g. "10X STRONGER EVERY SINGLE DAY") for the native 9:16 vertical Short header.\n'
        + DOOR_RULES
    )

DOOR_RULES = (
    '- DOOR ENDING (choose your path): the LAST chapter before the outro is the final choice. Mark it "beat": "door". '
    'It sets up Door A and Door B in one line each, says "You have 10 seconds", counts down, and stops WITHOUT revealing '
    'either outcome. Its last line says both endings are in the Shorts on this channel, Door A and Door B. '
    'Write both endings in top-level "doors": {"A": {...}, "B": {...}}, each with "label" (the choice, under 28 chars), '
    '"title" (the ending Short title, under 60 chars, a curiosity hook, no "Door A" in it) and "lines" (6-9 spoken lines, '
    '30-45 seconds, same format as chapter lines) that open by naming the choice ("You picked Door A: ..."), play the '
    'outcome out with real consequences, and end on a twist. Both endings '
    'must be satisfying and different; neither is a cheap fake-out.\n'
)


def topic_lean_text():
    if IS_QUIT:
        return 'Favour habits with a clear day-by-day ladder of changes the viewer can feel. '
    if IS_INSIDE_OUT:
        return ('Favour extreme or secretive machines and everyday mechanisms with a "wait, THAT\'s how it works?" reveal '
                '(nuclear subs, stealth jets, bank vaults, casino tricks, lock mechanisms). ')
    return 'Favour scenarios with real survival decisions the viewer can make ("would you survive", "door A or door B"). '


def replenish_topics_if_needed(topics_path):
    """If fewer than 5 todo topics remain, ask Gemini to append 10 fresh channel-fit topics."""
    topics = json.load(open(topics_path))
    todo = [t for t in topics if t.get('status') == 'todo']
    if len(todo) >= 5:
        return topics
    existing_slugs = [t['slug'] for t in topics]
    print('Only %d todo topics left; asking Gemini for 10 fresh topics...' % len(todo), flush=True)
    prompt = (
        f'{channel_rules_text()}\n'
        f'Generate 10 new, high-search-interest YouTube video topics for {CHANNEL["channel"]}. '
        f'{topic_lean_text()}'
        f'Do NOT reuse any of these slugs: {json.dumps(existing_slugs)}.\n'
        'Return JSON: {"topics": [{"slug": "kebab-case", "topic": "Short Topic Name", "angle": "compelling arc", "status": "todo"}]}'
    )
    res = gemini_client.generate_json(prompt, temperature=0.8)
    added = 0
    for item in res.get('topics', []):
        slug = re.sub(r'[^a-z0-9-]+', '-', str(item.get('slug', '')).lower()).strip('-')
        topic = str(item.get('topic', '')).strip()
        angle = str(item.get('angle', '')).strip()
        if slug and topic and slug not in existing_slugs:
            topics.append({'slug': slug, 'topic': topic, 'angle': angle, 'status': 'todo'})
            existing_slugs.append(slug)
            added += 1
    if added:
        json.dump(topics, open(topics_path, 'w'), indent=1, ensure_ascii=False)
        print('Added %d new topics to topics.json' % added, flush=True)
    return topics


def pick_topic(topics, requested_slug=None):
    todo = [t for t in topics if t.get('status') == 'todo']
    if requested_slug:
        for t in topics:
            if t['slug'] == requested_slug:
                nxt = next((x for x in todo if x['slug'] != requested_slug), None)
                return t, nxt
        raise SystemExit('Slug %r not found in topics.json' % requested_slug)
    if not todo:
        raise SystemExit('No todo topics left in topics.json')
    return todo[0], (todo[1] if len(todo) > 1 else None)


DOORS_JSON = """
    "doors": {{"A": {{"label": "Take the stairs", "title": "Ending title", "lines": [["You picked Door A: ..."], ["..."]]}},
              "B": {{"label": "Wait for rescue", "title": "Ending title", "lines": [["You picked Door B: ..."], ["..."]]}}}},"""
DOORS_JSON = DOORS_JSON.replace('{{', '{').replace('}}', '}')


def door_errors(script):
    """What If door ending: the last chapter is the choice, and both endings are written out."""
    errs = []
    doors = script.get('doors')
    if not isinstance(doors, dict) or set(doors) != {'A', 'B'}:
        return ['top-level "doors" must have exactly "A" and "B"']
    for k, d in doors.items():
        if not isinstance(d, dict) or not d.get('label') or not d.get('title'):
            errs.append('doors.%s needs "label" and "title"' % k)
            continue
        lines = d.get('lines')
        if not isinstance(lines, list) or not 5 <= len(lines) <= 10 or not all(isinstance(x, list) and x and isinstance(x[0], str) for x in lines):
            errs.append('doors.%s.lines must be 5-10 lines like [["Spoken line."], ...]' % k)
        if len(str(d['title'])) > 70:   # trim at a word instead of throwing a good script away
            d['title'] = str(d['title'])[:68].rsplit(' ', 1)[0].rstrip(',.:;-')
    ch = (script.get('scenes') or [])[1:-1]
    if ch and ch[-1].get('beat') != 'door':
        said = ' '.join(str(x[0]) for x in ch[-1].get('lines', []) if isinstance(x, list) and x).lower()
        if 'door a' in said and 'door b' in said and not any(c.get('beat') == 'door' for c in ch[:-1]):
            ch[-1]['beat'] = 'door'   # the choice is there, only the marker was forgotten
    if ch and ch[-1].get('beat') != 'door':
        errs.append('the last chapter before the outro must have "beat": "door" (the Door A / Door B choice)')
    return errs


def validate_script_and_meta(script, meta, translations, episode_num, topic_obj):
    """Validate script.json, meta.json, and translations.json before voiceover/render."""
    errors = []
    if not isinstance(script, dict) or not isinstance(meta, dict) or not isinstance(translations, dict):
        return ['script, meta, and translations must all be JSON objects']

    scenes = script.get('scenes')
    min_ch = int(CHANNEL.get('min_chapters', 6))
    max_ch = int(CHANNEL.get('max_chapters', 10))
    if not isinstance(scenes, list) or len(scenes) < min_ch + 2 or len(scenes) > max_ch + 2:
        errors.append('scenes must have intro + %d..%d chapters + outro (got %s)' % (min_ch, max_ch, len(scenes) if isinstance(scenes, list) else 0))
        return errors

    chapters = scenes[1:-1]
    n_ch = len(chapters)
    for i, sc in enumerate(chapters, 1):
        sc['level'] = i
        if not sc.get('tag'):
            errors.append('chapter %d (%s) missing "tag"' % (i, sc.get('id')))
    scenes[0]['level'] = 0
    scenes[-1]['level'] = n_ch + 1

    seen_ids = set()
    for sc in scenes:
        sid = re.sub(r'[^a-z0-9_]+', '_', str(sc.get('id', '')).lower()).strip('_')
        if not sid or sid in seen_ids:
            errors.append('duplicate or empty scene id %r' % sc.get('id'))
        sc['id'] = sid
        seen_ids.add(sid)
        lines = sc.get('lines')
        min_lines = 2 if (sc is scenes[0] or sc is scenes[-1]) else 3
        if not isinstance(lines, list) or len(lines) < min_lines:
            errors.append('scene %s must have at least %d lines' % (sid, min_lines))
            continue
        norm_lines = []
        for ln in lines:
            if isinstance(ln, str) and ln.strip():
                norm_lines.append([ln.strip()])
            elif isinstance(ln, list) and ln and isinstance(ln[0], str) and ln[0].strip():
                norm_lines.append([ln[0].strip()] + ([str(ln[1]).strip()] if len(ln) > 1 and ln[1] else []))
            else:
                errors.append('scene %s has invalid line entry %r' % (sid, ln))
        sc['lines'] = norm_lines

    script['episode'] = int(episode_num)
    script['slug'] = topic_obj['slug']
    script['topic'] = topic_obj['topic']
    script['title'] = str(meta.get('title', '')).strip()
    if not script.get('short_kicker'):
        script['short_kicker'] = script['title'].upper()[:48]
    shorts_ids = script.get('shorts')
    ch_ids = [s['id'] for s in chapters]
    shorts_n = int(CHANNEL.get('shorts_count', 5))
    if not isinstance(shorts_ids, list) or not all(x in ch_ids for x in shorts_ids) or len(shorts_ids) < min(3, len(ch_ids)):
        script['shorts'] = ch_ids[:min(shorts_n, len(ch_ids))]
    if not isinstance(script.get('thumb'), dict) or script['thumb'].get('left', [''])[0] not in seen_ids or script['thumb'].get('right', [''])[0] not in seen_ids:
        script['thumb'] = {'left': [ch_ids[0], 6.0], 'right': [ch_ids[-1], 6.0], 'word': topic_obj['topic'].upper()[:18]}

    if IS_WHAT_IF:
        spoken_all = ' '.join(ln[0] for sc in scenes for ln in sc['lines'])
        meta_all = ' '.join([str(meta.get('title', '')), str(meta.get('description', '')), str(topic_obj.get('topic', ''))])
        unsafe_hits = sorted({m.group(0).lower() for m in WHAT_IF_UNSAFE_RE.finditer(spoken_all + ' ' + meta_all)})
        if unsafe_hits:
            errors.append('AD-SAFE RULE: forbidden crime/drug/unsafe terms found: %s' % unsafe_hits)
        # 4 standalone native 9:16 vertical Shorts per episode
        script['shorts'] = [x for x in script.get('shorts', []) if x in ch_ids][:4]
        if len(script['shorts']) < min(4, len(ch_ids)):
            script['shorts'] = ch_ids[:min(4, len(ch_ids))]
        script['shorts_count'] = len(script['shorts'])

    title = str(meta.get('title', '')).strip()
    if not (10 <= len(title) <= 100) or '<' in title or '>' in title:
        errors.append('meta.title must be 10..100 chars with no < or >')
    if title.rstrip().endswith('?'):
        errors.append('meta.title must NOT end with "?" — use a declarative transformation/stakes title (~40-70 chars)')
    if str(script.get('title', '')).strip().rstrip().endswith('?'):
        script['title'] = str(script['title']).strip().rstrip('?').strip()
    if isinstance(meta.get('title_tests'), list):
        meta['title_tests'] = [str(t).strip().rstrip('?').strip() for t in meta['title_tests'] if str(t).strip()]

    if IS_WHAT_IF:
        errors.extend(door_errors(script))
        intro_words = sum(len(ln[0].split()) for ln in scenes[0].get('lines', []))
        if intro_words > 28:
            errors.append('intro has %d words (max 28 words so cold open stays <= 10 seconds)' % intro_words)
        outro_lines = scenes[-1].get('lines', [])
        outro_text = ' '.join(ln[0] for ln in outro_lines)
        outro_words = len(outro_text.split())
        if len(outro_lines) > 3 or outro_words > 32:
            errors.append('outro has %d lines / %d words (must be abrupt 5-8s bridge: <= 3 lines, <= 32 words)' % (len(outro_lines), outro_words))
        if 'subscribe' in outro_text.lower():
            errors.append('outro must NOT contain "subscribe" — end abruptly on payoff + next-episode bridge')
        total_words = sum(len(ln[0].split()) for sc in scenes for ln in sc.get('lines', []))
        if total_words < 1350:
            errors.append('script has only %d spoken words (need >= 1,350 words for 9:30-13:00 runtime, safely >8 min mid-roll threshold)' % total_words)
        elif total_words > 2150:
            errors.append('script has %d spoken words (max 2,150 words to stay safely under 14:50 unverified cap)' % total_words)
    desc = str(meta.get('description', '')).strip()
    if not (40 <= len(desc) <= 1500) or '<' in desc or '>' in desc:
        errors.append('meta.description must be 40..1500 chars with no < or >')
    tags = meta.get('tags') or []
    if not isinstance(tags, list) or sum(len(str(t)) for t in tags) >= 450:
        meta['tags'] = [str(t) for t in tags[:12]]
        while sum(len(t) for t in meta['tags']) >= 440 and meta['tags']:
            meta['tags'].pop()
    sources = meta.get('sources') or []
    if not isinstance(sources, list) or len(sources) < 3:
        errors.append('meta.sources must list at least 3 authoritative sources with URLs')

    if IS_QUIT:
        spoken = [ln[0] for sc in scenes for ln in sc['lines']]
        shown = [(ln[1] if len(ln) > 1 and ln[1] else ln[0]) for sc in scenes for ln in sc['lines']]
        shown += [sc.get('name') or '' for sc in scenes] + [sc.get('fact') or '' for sc in scenes]
        shown += [script.get('title', ''), script.get('short_kicker', ''), script.get('next_topic', ''), (script.get('thumb') or {}).get('word', '')]
        meta_text = ' '.join([title, desc, str(meta.get('safety', ''))] + [str(t) for t in meta.get('tags', [])] + [str(t) for t in meta.get('title_tests', [])])
        everything = '\n'.join(spoken + shown) + '\n' + meta_text
        brand_hits = sorted({b for b in QUIT_BRANDS if re.search(r'(?<![A-Za-z])%s(?![A-Za-z])' % re.escape(b), everything)})
        if brand_hits:
            errors.append('QUIT RULE: brand names forbidden: %s' % brand_hits)
        body_hits = sorted({m.group(0).lower() for m in QUIT_BODY_RE.finditer(everything)})
        if body_hits:
            errors.append('QUIT RULE: diet/body-shape words forbidden: %s' % body_hits)
        spoken_all = ' '.join(spoken).lower()
        if 'doctor' not in spoken_all and 'pharmacist' not in spoken_all:
            errors.append('QUIT RULE: script must say once to talk to a doctor or pharmacist')
        topic_text = ' '.join([topic_obj.get('topic', ''), title]).lower()
        if re.search(r'alcohol|drink|beer|wine|liquor|booze|sober', topic_text):
            early_spoken = ' '.join(ln[0] for sc in scenes[:2] for ln in sc['lines']).lower()
            if 'doctor' not in early_spoken:
                errors.append('QUIT RULE: alcohol topic must include the doctor safety note in the first 90 seconds (intro or chapter 1)')
            if 'doctor' not in str(meta.get('safety', '')).lower():
                errors.append('QUIT RULE: alcohol topic must include safety note in meta.safety')
        if re.search(r'smok|vap|nicotine|tobacco|cigar|alcohol|drink|sober|gambl|betting|cannabis|weed|marijuana', topic_text):
            if not meta.get('help'):
                errors.append('QUIT RULE: substance/habit topic requires meta.help with free helpline info')

    expected_ch_count = n_ch + 2
    for lang in LANGS:
        tr = translations.get(lang)
        if not isinstance(tr, dict) or not tr.get('title') or not tr.get('intro') or not isinstance(tr.get('chapters'), list):
            errors.append('translations.%s missing title, intro, or chapters list' % lang)
        elif len(tr['chapters']) != expected_ch_count:
            errors.append('translations.%s.chapters has %d items, expected %d (intro + %d chapters + outro)' % (lang, len(tr['chapters']), expected_ch_count, n_ch))

    return errors


def translate_chapters(script, meta):
    """Translate title, intro and the exact chapter names (intro + chapters + outro) into the 5 languages."""
    names = [str(sc.get('name') or sc.get('tag') or sc['id']) for sc in script['scenes']]
    intro = ' '.join(ln[0] for ln in script['scenes'][0]['lines'][:2])
    prompt = (
        'Translate this YouTube video title, intro and list of chapter names into Spanish (es), Portuguese (pt), '
        'Hindi (hi), French (fr) and German (de). Keep each chapter name short. Return EXACTLY %d chapter names per '
        'language, in the same order, one for each English name.\n\n'
        'Title: %s\nIntro: %s\nChapter names (%d): %s\n\n'
        'Return JSON: {"es": {"title": "...", "intro": "...", "chapters": [...]}, "pt": {...}, "hi": {...}, "fr": {...}, "de": {...}}'
    ) % (len(names), meta.get('title', ''), intro, len(names), json.dumps(names, ensure_ascii=False))
    out = {}
    for attempt in range(1, 4):
        try:
            out = gemini_client.generate_json(prompt, temperature=0.2, max_output_tokens=8192)
        except gemini_client.GeminiError as e:
            print('Translation attempt %d failed: %s' % (attempt, e), flush=True)
            continue
        if all(isinstance(out.get(l), dict) and len(out[l].get('chapters') or []) == len(names) for l in LANGS):
            print('Chapter names re-translated to match the script (%d chapters).' % len(names), flush=True)
            return out
        print('Translation attempt %d returned the wrong number of chapters; retrying.' % attempt, flush=True)
    return out

def generate_script_bundle(ep_dir, episode_num, topic_obj, next_topic_obj):
    """Ask Gemini for script.json, meta.json, and translations.json; validate & retry up to 3 times."""
    min_ch = int(CHANNEL.get('min_chapters', 6))
    max_ch = int(CHANNEL.get('max_chapters', 10))
    target_ch = min(max_ch, max(min_ch, 8))
    next_name = next_topic_obj['topic'] if next_topic_obj else 'our next topic'
    system = (
        f'You are the lead scriptwriter for the YouTube channel "{CHANNEL["channel"]}". '
        'Write crisp, vivid, deeply researched narration in short punchy lines (10-18 words per line) '
        'for a 9:00-13:30 YouTube video (>8 min for mid-rolls, <14:50 unverified cap) whose chapters also work as standalone vertical Shorts. '
        'ZERO textbook exposition or filler. Return strictly valid JSON.'
    )
    base_prompt = f"""Write Episode {episode_num} for topic "{topic_obj['topic']}" (slug: "{topic_obj['slug']}").
Angle: {topic_obj.get('angle', topic_obj['topic'])}
Next episode to tease in outro: "{next_name}"

{channel_rules_text()}
{engagement_rules_text()}
HOOK & PACING RULES (strict):
- Cold-open intro ("intro"): STRICTLY 2-3 punchy spoken lines (<= 26 words total, <= 8-10 seconds) opening IMMEDIATELY on the extreme payoff action so Chapter 1 begins by 0:10!
- Pacing & Runtime: structure each of the {target_ch} chapters with 13-17 crisp spoken lines (~60-85 seconds per chapter) so total video runtime is 9:30-13:00 (~1,550-1,900 spoken words total; strictly >=1,350 words for >8 min mid-rolls and <14:50 cap). Cut ALL textbook exposition and filler.
- Include a mid-video re-hook around chapter {target_ch // 2} teasing why the craziest escalation is still ahead.
- Line 1 of EVERY chapter MUST name the scenario and stage naturally so viewers arriving on a Short immediately know what it is about. Vary how each line 1 starts.
- EVERY chapter MUST end on an open-loop tease in the story's own words so viewers cannot click away.
- Title packaging: NO trailing "?" on meta.title, script.title, or meta.title_tests! Use a declarative transformation/stakes title (~40-70 chars) with a concrete number or stake.
- Abrupt outro ("outro"): STRICTLY 2 short lines (<= 22 words total, 5-8 seconds): crisp payoff + next-episode bridge to "{next_name}". ZERO "subscribe" or "would you survive" filler!
- Include {target_ch} chapters (between {min_ch} and {max_ch}), plus 1 intro scene (id "intro", level 0) and 1 outro scene (id "outro", level {target_ch + 1}).
- Select the 5 strongest, most visual chapter IDs for "shorts".
- Provide "translations" for all 5 languages ("es", "pt", "hi", "fr", "de"), each with "title", "intro", and "chapters" (EXACTLY {target_ch + 2} translated chapter names matching intro + {target_ch} chapters + outro in order).

Return JSON with top-level keys "script", "meta", "translations":
{{
  "script": {{
    "episode": {episode_num},
    "slug": "{topic_obj['slug']}",
    "topic": "{topic_obj['topic']}",
    "title": "...",
    "short_kicker": "UPPERCASE SHORT KICKER",
    "next_topic": "{next_name}",
    "shorts": ["c1", "c2", "c3", "c4", "c5"],
    "thumb": {{"left": ["c1", 6.0], "right": ["c{target_ch}", 6.0], "word": "SHORT WORD"}},{DOORS_JSON if IS_WHAT_IF else ''}
    "scenes": [
      {{"id": "intro", "level": 0, "tag": "INTRO", "name": "Hook", "lines": [["Extreme payoff action hook in 10 words."], ["Rewind to Day 1."]]}},
      {{"id": "c1", "level": 1, "tag": "DAY 1", "name": "Chapter Name", "short_hook": "4-7 WORD UPPERCASE HOOK", "fact": "Short fact under 60 chars", "fact_at": 3, "lines": [["Line 1 naming the scenario naturally."], ["... (13-17 punchy lines ending on an open loop)"]]}},
      {{"id": "outro", "level": {target_ch + 1}, "tag": "NEXT", "name": "Next scenario", "lines": [["That is how far reality bends before it breaks."], ["Next up: {next_name}."]]}}
    ]
  }},
  "meta": {{
    "title": "...",
    "title_tests": ["...", "...", "..."],
    "description": "2-3 gripping sentences with a concrete fact.",
    "tags": ["..."],
    "hashtags": ["#..."],
    "sources": ["Source label: https://...", "Source 2: https://...", "Source 3: https://..."]
  }},
  "translations": {{
    "es": {{"title": "...", "intro": "...", "chapters": ["..."]}},
    "pt": {{"title": "...", "intro": "...", "chapters": ["..."]}},
    "hi": {{"title": "...", "intro": "...", "chapters": ["..."]}},
    "fr": {{"title": "...", "intro": "...", "chapters": ["..."]}},
    "de": {{"title": "...", "intro": "...", "chapters": ["..."]}}
  }}
}}"""

    feedback = []
    for attempt in range(1, 4):
        prompt = base_prompt + ('\n\nFIX THESE ERRORS FROM PREVIOUS ATTEMPT:\n- ' + '\n- '.join(feedback) if feedback else '')
        print('Generating script.json, meta.json, translations.json with Gemini (attempt %d/3)...' % attempt, flush=True)
        try:
            out = gemini_client.generate_json(prompt, system=system, temperature=0.7, max_output_tokens=32768, timeout=240)
        except gemini_client.GeminiError as e:
            feedback = ['Your previous answer was not valid, complete JSON (%s). Return ONLY the JSON object, complete.' % str(e)[:160]]
            print('Gemini error on attempt %d: %s' % (attempt, e), flush=True)
            continue
        script = out.get('script')
        meta = out.get('meta')
        translations = out.get('translations')
        errs = validate_script_and_meta(script, meta, translations, episode_num, topic_obj)
        if errs and any(e.startswith('translations') for e in errs):
            # The script itself is fine; only the translated chapter list is off by one or two.
            # Re-translate from the exact chapter names instead of throwing the script away.
            translations = translate_chapters(script, meta)
            errs = validate_script_and_meta(script, meta, translations, episode_num, topic_obj)
        if not errs:
            os.makedirs(ep_dir, exist_ok=True)
            json.dump(script, open(os.path.join(ep_dir, 'script.json'), 'w'), indent=1, ensure_ascii=False)
            json.dump(meta, open(os.path.join(ep_dir, 'meta.json'), 'w'), indent=1, ensure_ascii=False)
            json.dump(translations, open(os.path.join(ep_dir, 'translations.json'), 'w'), indent=1, ensure_ascii=False)
            print('Script, meta & 5-language translations validated: "%s"' % meta['title'], flush=True)
            return script, meta, translations
        print('Validation errors on attempt %d: %s' % (attempt, errs), flush=True)
        feedback = errs
    raise SystemExit('Failed to generate valid script/meta/translations after 3 attempts: %s' % feedback)


STICKKIT_REFERENCE_SCENES = r'''# Bright, animated stickkit reference scenes.py (1920x1080, 30 fps)
import math
import skia
from engine import *
from scenekit import *


def scene_intro(C):
    """Frame 0 opens IMMEDIATELY on high-contrast action (NO static title card >2s, <=10s total)."""
    def shot_payoff(c, t, st):
        zoom = 1.0 + 0.14 * eout(min(1.0, st / 1.8))
        sx, sy = shake(t, 6.0 * (1.0 - clamp(st / 1.2)), seed=3)
        c.save()
        cam(c, 960, 540, zoom, sx, sy)
        sky_backdrop(c, t, theme='gold', ground_y=810, burst=True)
        radial_burst(c, 960, 480, t, col1='#FFFFFF', col2=SUN_GOLD, rays=20, radius=1300, a=0.25)
        stickman(c, 740, 810, h=420, pose='lift', t=t, expression='hero', accessory='cape', aura=SUN_GOLD)
        prop_car(c, 1260, 520 + 18 * math.sin(t * 6.0), s=1.45, color=CORAL, rot=-12 + 6 * math.sin(t * 5.0))
        escalation_badge(c, 'DAY 30', '1,000X', x=1380, y=54, color=CORAL, t=t)
        c.restore()

    def shot_rewind(c, t, st):
        p = clamp(st / 1.2)
        c.save()
        cam(c, 960, 540, 1.08 - 0.08 * eout(p))
        sky_backdrop(c, t, theme='day', ground_y=820, burst=False)
        stickman(c, 860 - 80 * p, 820, h=360, pose='run', t=t, expression='shocked', accessory='headband', aura=CYAN)
        prop_clock(c, 1340, 420, r=110, t=-t * 6.0, frozen=False)
        c.restore()

    shots = [(0.0, shot_payoff), (C.cut(1), shot_rewind)]
    return lambda c, t: run_shots(c, t, shots, xf=0.22)


def scene_c1(C):
    """Escalating chapter with visual movement on EVERY narration line (3-6s beats)."""
    poses = ['idle', 'flex', 'lift', 'run', 'celebrate', 'panic']
    exprs = ['normal', 'determined', 'hero', 'shocked', 'smug', 'panic']
    themes = ['day', 'comic', 'city', 'gold', 'sunset', 'mint']

    def draw(c, t):
        # Determine active narration line index so pose/prop/camera shifts on EVERY line!
        li = 0
        for i in range(len(C.ls)):
            if t >= C.L(i):
                li = i
        p_line = C.p(li, t)
        theme = themes[li % len(themes)]
        pose = poses[li % len(poses)]
        expr = exprs[li % len(exprs)]

        # Smooth camera push + subtle horizontal drift per line
        zoom = 1.0 + 0.08 * eout(p_line)
        ox = 36 * math.sin(li * 1.4 + t * 0.7)
        c.save()
        cam(c, 960, 540, zoom, ox, 0)
        sky_backdrop(c, t, theme=theme, ground_y=820, burst=(li % 2 == 1))

        # Protagonist moves and scales dynamically with the story beat
        hx = 680 + 180 * eio(p_line) * (1 if li % 2 == 0 else -1)
        stickman(c, hx, 820, h=380, pose=pose, t=t, expression=expr,
                 accessory='cape' if li >= 2 else 'headband',
                 aura=SUN_GOLD if li % 2 == 1 else CYAN)

        # Prop reacts and scales dynamically every line
        ps = 1.15 + 0.25 * eout(p_line)
        if li % 3 == 0:
            prop_weight(c, 1320, 740 - 30 * math.sin(t * 4.0), label='%dX' % (10 * (li + 1)), s=ps)
        elif li % 3 == 1:
            prop_car(c, 1320, 620 + 14 * math.sin(t * 5.0), s=ps, color=CORAL, rot=-8 * eout(p_line))
        else:
            prop_clock(c, 1320, 440, r=95 * ps, t=t, frozen=(li % 2 == 0))

        # Escalation meter in top-right (clear of top-left HUD and bottom caption zone)
        frac = clamp((li + p_line) / max(1, len(C.ls)))
        prop_meter(c, 1460, 56, w=400, label='ESCALATION', val_text='%d%%' % int(frac * 100), frac=frac, color=CORAL)
        c.restore()

    return draw


def scene_door(C):
    """Door A / Door B interactive choice chapter with 10-to-0 countdown ring."""
    def draw(c, t):
        sky_backdrop(c, t, theme='comic', ground_y=840, burst=True)
        pulse = 1.0 + 0.04 * math.sin(t * 6.0)
        # Left Door A
        rrect(c, 220, 220, 640, 820, 28, P('#1E3A8A', 0.96))
        rrect(c, 220, 220, 640, 820, 28, P(CYAN, 1.0, stroke=8))
        text(c, 'DOOR A', 430, 340, 72, 'anton', SUN_GOLD, stroke=8, stroke_col=INK)
        c.drawCircle(580, 540, 18, P(SUN_GOLD))
        # Right Door B
        rrect(c, 1280, 220, 1700, 820, 28, P('#7F1D1D', 0.96))
        rrect(c, 1280, 220, 1700, 820, 28, P(CORAL, 1.0, stroke=8))
        text(c, 'DOOR B', 1490, 340, 72, 'anton', SUN_GOLD, stroke=8, stroke_col=INK)
        c.drawCircle(1340, 540, 18, P(SUN_GOLD))
        # Protagonist + 10-to-0 countdown ring in center
        stickman(c, 960, 840, h=340, pose='panic', t=t, expression='shocked', aura=SUN_GOLD)
        rem = max(0, int(math.ceil(10.0 * (1.0 - clamp(t / max(1.0, C.dur - 1.5))))))
        c.save()
        c.translate(960, 310)
        c.scale(pulse, pulse)
        c.drawCircle(0, 0, 92, P('#0F172A', 0.92))
        c.drawCircle(0, 0, 92, P(SUN_GOLD, 1.0, stroke=10))
        text(c, str(rem), 0, 34, 96, 'anton', '#FFFFFF')
        c.restore()
    return draw


def scene_outro(C):
    """Abrupt 5-8s visual next-episode bridge (NO subscribe card!)."""
    def draw(c, t):
        p = clamp(t / max(1.0, C.dur))
        c.save()
        cam(c, 960, 540, 1.0 + 0.08 * eout(p))
        sky_backdrop(c, t, theme='sunset', ground_y=820, burst=True)
        stickman(c, 680 + 180 * eout(p), 820, h=390, pose='celebrate', t=t, expression='hero', accessory='cape', aura=SUN_GOLD)
        rrect(c, 1020, 340, 1780, 620, 28, P('#0F172A', 0.92))
        rrect(c, 1020, 340, 1780, 620, 28, P(SUN_GOLD, 1.0, stroke=6))
        text(c, 'NEXT SCENARIO', 1400, 440, 56, 'anton', SUN_GOLD)
        text(c, 'WATCH NEXT ->', 1400, 545, 52, 'anton', '#FFFFFF')
        c.restore()
    return draw


BUILDERS = {'intro': scene_intro, 'c1': scene_c1, 'c_door': scene_door, 'outro': scene_outro}
'''


def sample_reference_scenes():
    """Return a clean, bright, animated stickkit reference scenes.py (never an old dark legacy file) + sfx.py."""
    sfx_ref = ''
    sfx = sorted((os.path.getsize(x), x) for x in glob.glob(os.path.join(REPO, 'episodes', 'ep*', 'sfx.py')))
    if sfx:
        sfx_ref = open(sfx[-1][1]).read()[:5000]
    return STICKKIT_REFERENCE_SCENES, sfx_ref


ENGINE_ONLY = {'hud', 'fact_card', 'caption_chunks', 'draw_caption'}


def engine_api_reference():
    """Exact signatures of every public helper in engine.py, scenekit.py (and quitkit.py), read with ast.

    Gemini kept calling helpers with arguments they do not take (pill(color=...)); this list stops the guessing."""
    import ast
    out = []
    for name in ('engine.py', 'scenekit.py', 'stickkit.py') + (('quitkit.py',) if IS_QUIT else ()):
        path = os.path.join(ENGINE, name)
        if not os.path.exists(path):
            continue
        tree = ast.parse(open(path).read())
        out.append('# %s' % name)
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name in ENGINE_ONLY:
                continue   # render.py draws captions, the HUD and fact cards itself
            if isinstance(node, ast.FunctionDef) and not node.name.startswith('_'):
                doc = (ast.get_docstring(node) or '').strip().splitlines()
                out.append('%s(%s)%s' % (node.name, ast.unparse(node.args), ('  # ' + doc[0][:90]) if doc else ''))
            elif isinstance(node, ast.ClassDef) and not node.name.startswith('_'):
                # e.g. Ctx, the C passed to every builder: list exactly what it has, so Gemini stops guessing
                attrs = sorted({t.attr for f in node.body if isinstance(f, ast.FunctionDef) and f.name == '__init__'
                                for st in ast.walk(f) if isinstance(st, ast.Assign) for t in st.targets
                                if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == 'self'})
                meths = ['%s(%s)' % (f.name, ast.unparse(f.args)) for f in node.body
                         if isinstance(f, ast.FunctionDef) and not f.name.startswith('_')]
                out.append('class %s: attributes %s; methods %s  (nothing else exists on it)' % (node.name, ', '.join(attrs), ', '.join(meths)))
            elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
                n = node.targets[0].id
                if n.isupper() and len(ast.unparse(node.value)) < 40:
                    out.append('%s = %s' % (n, ast.unparse(node.value)))
    return '\n'.join(out)

def _code_block(text, name):
    """Pull the fenced code block whose first line is the marker '# FILE: <name>' (or the n-th python block)."""
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)(?:```|\Z)", text, re.S)   # \Z: tolerate a missing closing fence
    for b in blocks:
        if b.lstrip().startswith('# FILE: %s' % name):
            return b
    marker = '# FILE: %s' % name
    if marker in text:   # no fences at all: take everything from the marker to the next marker
        rest = text.split(marker, 1)[1]
        return marker + rest.split('# FILE: ', 1)[0].split('```', 1)[0]
    idx = {'scenes.py': 0, 'sfx.py': 1}[name]
    return blocks[idx] if len(blocks) > idx else ''


SCENE_ATTEMPTS = 5


def generate_scenes_and_sfx(ep_dir, script, timeline, qa_feedback=''):
    """Ask Gemini to write scenes.py and sfx.py as plain code, then compile + smoke-render one still of EVERY scene.

    Retries with the exact error. Uses GEMINI_CODE_MODEL if set, else GEMINI_MODEL, falling back to flash-lite-latest."""
    scenes_ref, sfx_ref = sample_reference_scenes()
    kit_import = 'from quitkit import *\n' if IS_QUIT else ''
    scene_summary = [
        {'id': s['id'], 'level': s.get('level'), 'tag': s.get('tag'), 'name': s.get('name'),
         'fact': s.get('fact', ''), 'dur': round(ts['end'] - ts['start'], 1),
         'n_lines': len(s['lines']), 'first_line': s['lines'][0][0],
         'beat': s.get('beat', ''), 'choices': s.get('choices', [])}
        for s, ts in zip(script['scenes'], timeline['scenes'])
    ]
    ids = [s['id'] for s in script['scenes']]
    # Default: the same free flash-lite model (it wrote working scenes in the Dec 20 dry runs once given the real
    # engine contract); gemini-flash-latest's free quota ran out after a few calls. Override with GEMINI_CODE_MODEL.
    code_model = os.environ.get('GEMINI_CODE_MODEL') or None

    system = (
        'You are a senior Python + skia-python motion-graphics engineer working inside an existing video engine. '
        'You write complete, runnable files that only use helpers that really exist in the reference file or that you '
        'define yourself. 1920x1080, 30 fps.'
    )
    base_prompt = f"""Write scenes.py and sfx.py for Episode {script['episode']}: "{script['title']}".
Channel accent: {CHANNEL.get('accent', '#FF8A1F')}
{channel_rules_text()}

THE ENGINE CONTRACT (follow exactly, the reference file below shows it working):
- scenes.py starts with:
import math
import skia
from engine import *
from scenekit import *
{kit_import}- It must define BUILDERS, a dict mapping EVERY scene id {ids} to a builder function.
- A builder takes ONE argument, C, and RETURNS a function draw(c, t), where c is a skia.Canvas and t is seconds since
  the scene started. Example:
    def scene_c1(C):
        def draw(c, t):
            ...
        return draw
  Copy how the reference file splits a scene into timed shots and which helpers it calls (with the same arguments).
- Draw things that belong to THIS topic. Space helpers (draw_earth, draw_moon, rocket_*, person(suit=True or
  helmet=True)) are from an older astronaut episode: use them only if this topic is about space.
- Never draw captions, the HUD or fact cards, and never call hud, fact_card, caption_chunks or draw_caption:
  render.py adds them on top of your drawing. Spoken words are not available inside scenes.py; put the scene's
  text straight into your code as string literals.
- STICK-FIGURE VISUAL STYLE (MANDATORY):
  * ZERO empty black/dark backgrounds! Every single shot MUST begin with sky_backdrop(c, t, theme=...) (themes: 'day', 'sunset', 'city', 'lab', 'gold', 'comic', 'space', 'mint') and vibrant stylized props.
  * Draw our expressive rigged stick-figure protagonist in EVERY shot using stickman(c, x, y, h=320, pose=..., t=t, expression=..., accessory=..., aura=...) from stickkit (already imported via scenekit).
  * Use dynamic props (prop_car, prop_money_stack, prop_clock, prop_weight, prop_meter, prop_speech_bubble, radial_burst, escalation_badge) with camera pan/zoom (cam(c, fx, fy, z, ox, oy)) so visuals escalate dramatically!
  * FORBIDDEN: NEVER call legacy person(...) — it is rejected by our code gate! Always use stickman(...).
  * FRAME 0 ACTION: Scene "intro" MUST open on vivid action at t=0.0 (NO static title card or logo card >2s).
  * LINE-BY-LINE VISUAL BEATS: Change pose, expression, prop position/scale, or camera pan/zoom on EVERY narration line (every 3-6s) using C.L(i) / C.p(i, t) — our automated frame-diff motion check REJECTS static/frozen chapters and dark (>75% dark) frames!
  * ABRUPT OUTRO: Scene "outro" is a 5-8s visual next-episode bridge — NEVER draw "WOULD YOU SURVIVE?" or "SUBSCRIBE FOR MORE"!
  * Keep the captions zone (bottom center, y > 900) and top-left HUD zone (x < 640 and y < 130) clear. Never crash for any t >= 0. Plain ASCII only in the code.
- Draw each scene's "beat" when it has one: "decision" = the two choices as big cards with a 10-to-0 countdown ring;
  "level_unlocked" = a bold LEVEL UNLOCKED / DAY badge pop with a progress bar; "xray_reveal" = an X-ray sweep that
  uncovers the hidden mechanism; "brain_trick" = the illusion or test itself, full frame, with a short on-screen timer;
  "door" = two big doors side by side, labelled A and B with their choices, a 10-to-0 countdown ring between them
  that hits 0 on the last line, then both doors glow with "BOTH ENDINGS ARE SHORTS ON THE CHANNEL";
  "door_outcome" = the chosen door swings open and the ending plays out in 2-3 shots (vertical-friendly: keep the
  action in the middle third of the frame).
- sfx.py defines def cues(m): and calls m.put(effect, time) with effects m.whoosh(), m.boom(), m.ding(), m.beep(),
  m.rumble(d), m.clunk(), m.splash(), m.buzz(), m.popfx(), m.crackle(d) and times from m.L(scene_id, line_index).
  Use 15-22 cues, and put a hit (m.boom() or m.ding()) on the line of every reveal: each decision outcome, each
  LEVEL UNLOCKED, each X-ray reveal and the brain-trick answer. It returns nothing.

ONLY these engine helpers exist. Call them with exactly these parameters (no other keyword arguments);
anything else you need, define yourself in scenes.py:
{engine_api_reference()}

Scenes to implement:
{json.dumps(scene_summary, indent=1)}

Reference scenes.py from this repo (complete and working):
```python
{scenes_ref}
```

Reference sfx.py from this repo:
```python
{sfx_ref}
```

Answer with exactly two fenced python code blocks and nothing else. The first starts with the line "# FILE: scenes.py",
the second with "# FILE: sfx.py"."""

    err_feedback = ''
    if qa_feedback:
        base_prompt += ('\n\nA VISUAL CHECK OF YOUR LAST VERSION FOUND THESE PROBLEMS. Fix every one (check the spelling of '
                        'all drawn text) and return both complete files again:\n' + qa_feedback)
    sp = os.path.join(ep_dir, 'scenes.py')
    xp = os.path.join(ep_dir, 'sfx.py')
    for attempt in range(1, SCENE_ATTEMPTS + 1):
        prompt = base_prompt + ('\n\nYOUR PREVIOUS FILES FAILED WITH THIS ERROR. Fix it and return both complete files again:\n' + err_feedback if err_feedback else '')
        print('Generating scenes.py & sfx.py with Gemini (attempt %d/%d)...' % (attempt, SCENE_ATTEMPTS), flush=True)
        try:
            text = gemini_client.generate_text(prompt, system=system, temperature=0.3, max_output_tokens=65536, model=code_model, timeout=300)
        except gemini_client.GeminiError as e:
            err_feedback = 'No usable answer (%s). Return the two code blocks.' % str(e)[:200]
            print(err_feedback, flush=True)
            continue
        scenes_code = _code_block(text, 'scenes.py')
        sfx_code = _code_block(text, 'sfx.py')
        if 'BUILDERS' not in scenes_code:
            err_feedback = 'scenes.py was missing or had no BUILDERS dict.'
            print(err_feedback, flush=True)
            continue
        # Programmatic code gates: ban legacy person(), require stickman() & sky_backdrop(), require doors when beat=="door"
        gate_errs = []
        if re.search(r'\bperson\s*\(', scenes_code):
            gate_errs.append('FORBIDDEN legacy person(...) call detected! Replace EVERY person(...) with stickman(...) from stickkit.')
        if 'stickman(' not in scenes_code:
            gate_errs.append('scenes.py MUST call stickman(...) from stickkit in every scene.')
        if 'sky_backdrop(' not in scenes_code:
            gate_errs.append('scenes.py MUST call sky_backdrop(...) from stickkit in every scene (no dark/black backgrounds).')
        if any(x.get('beat') == 'door' for x in scene_summary):
            if 'DOOR A' not in scenes_code.upper() or 'DOOR B' not in scenes_code.upper():
                gate_errs.append('A scene has beat=="door" so scenes.py MUST draw both "DOOR A" and "DOOR B" with a countdown ring.')
        if gate_errs:
            err_feedback = 'Code gate rejected scenes.py:\n- ' + '\n- '.join(gate_errs)
            print(err_feedback, flush=True)
            continue

        open(sp, 'w').write(scenes_code)
        open(xp, 'w').write(sfx_code or 'def cues(m):\n    pass\n')
        try:
            py_compile.compile(sp, doraise=True)
            py_compile.compile(xp, doraise=True)
        except Exception as e:  # noqa: BLE001
            err_feedback = 'Syntax error: %s' % e
            print(err_feedback, flush=True)
            continue

        # Smoke-render 6 stills spread across EVERY scene in one call + verify brightness & frame-to-frame motion!
        probes = []
        for x in scene_summary:
            d = max(1.0, float(x['dur']))
            probes += ['%s:%.1f' % (x['id'], d * (k + 0.5) / 6) for k in range(6)]
        r = run([sys.executable, 'engine/render.py', ep_dir, '--still', ','.join(probes), '--clean'], capture=True)
        bad = ''
        if r.returncode != 0:
            bad = 'render.py --still (6 times in every scene) failed (rc=%d):\n%s\n%s' % (r.returncode, r.stdout[-600:], r.stderr[-1500:])
        else:
            import numpy as np
            from PIL import Image
            out_paths = [ln.strip() for ln in r.stdout.splitlines() if ln.strip().endswith('.jpg') and os.path.exists(ln.strip())]
            if len(out_paths) == len(probes):
                vis_errs = []
                for si, x in enumerate(scene_summary):
                    sid = x['id']
                    grp = out_paths[si * 6:(si + 1) * 6]
                    arrs = [np.asarray(Image.open(p).convert('RGB').resize((320, 180)), dtype=np.float32) for p in grp]
                    dark_fracs = []
                    lums = []
                    for a in arrs:
                        lum = 0.299 * a[:, :, 0] + 0.587 * a[:, :, 1] + 0.114 * a[:, :, 2]
                        dark_fracs.append(float((lum < 40).mean()))
                        lums.append(float(lum.mean()))
                    if max(dark_fracs) > 0.75 or (sum(lums) / len(lums)) < 55.0:
                        vis_errs.append(
                            'Scene "%s" is too dark (max dark pixels %.0f%%, mean lum %.1f). Use bright sky_backdrop(theme="day"|"gold"|"comic"|"sunset"|"city"|"mint")!'
                            % (sid, max(dark_fracs) * 100, sum(lums) / len(lums))
                        )
                    diffs = [float(np.abs(arrs[k + 1] - arrs[k]).mean()) for k in range(5)]
                    static_pairs = sum(1 for d in diffs if d < 0.8)
                    min_diff = 1.0 if float(x['dur']) < 4.5 else 2.0
                    if (sum(diffs) / len(diffs)) < min_diff or static_pairs >= 3:
                        vis_errs.append(
                            'Scene "%s" is static/frozen (mean frame diff %.2f, static pairs %d/5). Animate stickman pose/x, props, and cam() on EVERY narration line!'
                            % (sid, sum(diffs) / len(diffs), static_pairs)
                        )
                if vis_errs:
                    bad = 'Automated brightness/motion check failed:\n- ' + '\n- '.join(vis_errs)
        if not bad:
            print('scenes.py & sfx.py compiled, passed brightness & motion checks across 6 stills of every scene!', flush=True)
            return
        err_feedback = bad
        print(err_feedback, flush=True)
    raise SystemExit('Failed to generate working scenes.py/sfx.py after %d attempts:\n%s' % (SCENE_ATTEMPTS, err_feedback))


def build_door_shorts(ep_dir, script, jobs):
    """What If: each door's ending becomes its own vertical Short (build/short_door_a.mp4, short_door_b.mp4), made
    by the normal engine in a mini episode under build/doors/. They go first in shorts.json; publish.py schedules them
    at the same minute as the long video, so both endings are live when the countdown sends viewers to them."""
    doors = script.get('doors') or {}
    if not doors:
        return
    build_dir = os.path.join(ep_dir, 'build')
    sj = os.path.join(build_dir, 'shorts.json')
    shorts = [s for s in (json.load(open(sj)) if os.path.exists(sj) else []) if not s.get('door')]
    entries = []
    for key in ('A', 'B'):
        d = doors[key]
        sid = 'door_' + key.lower()
        sub = os.path.join(build_dir, 'doors', 'ep%02d-%s' % (int(script['episode']), sid))   # ep number: same music
        os.makedirs(os.path.join(sub, 'build'), exist_ok=True)
        sub_script = {k: script[k] for k in ('episode', 'slug', 'topic', 'title', 'next_topic', 'highlight', 'voice', 'speed', 'tts')
                      if k in script}
        choice_hook = 'You picked Door %s: %s.' % (key, str(d['label']).strip().rstrip('.!?'))
        sub_script.update({   # same shape as reference/standalone-short: open, one chapter, close
            'short_kicker': 'DOOR %s' % key, 'short_card': 'DOOR %s: %s' % (key, d['label']),
            'short_cta': 'OTHER DOOR + FULL VIDEO ON THE CHANNEL', 'shorts': [sid], 'shorts_count': 1,
            'scenes': [
                {'id': 'open', 'level': 0, 'name': 'Cold open', 'fact': None, 'fact_at': None, 'lines': [[choice_hook]]},
                {'id': sid, 'level': 1, 'tag': 'DOOR %s' % key, 'name': d['label'],
                 'short_hook': ('DOOR %s: %s' % (key, d['label'])).upper(), 'beat': 'door_outcome', 'lines': d['lines']},
                {'id': 'close', 'level': 99, 'name': 'Close', 'fact': None, 'fact_at': None,
                 'lines': [['The other door and the full video are on the channel.']]},
            ],
        })
        json.dump(sub_script, open(os.path.join(sub, 'script.json'), 'w'), indent=1, ensure_ascii=False)
        print('Door %s ending Short: "%s"' % (key, d['title']), flush=True)
        run([sys.executable, 'engine/make_vo.py', sub])
        tl = json.load(open(os.path.join(sub, 'build', 'timeline.json')))
        generate_scenes_and_sfx(sub, sub_script, tl)
        run([sys.executable, 'engine/render.py', sub, '--jobs', str(jobs)])
        run([sys.executable, 'engine/mix.py', sub])
        run([sys.executable, 'engine/assemble.py', sub])
        run([sys.executable, 'engine/shorts.py', sub])
        name = 'short_door_%s.mp4' % key.lower()
        shutil.copy(os.path.join(sub, 'build', 'short1.mp4'), os.path.join(build_dir, name))
        os.makedirs(os.path.join(build_dir, 'check'), exist_ok=True)
        prev = os.path.join(sub, 'build', 'check', 'short1.jpg')
        if os.path.exists(prev):
            shutil.copy(prev, os.path.join(build_dir, 'check', name.replace('.mp4', '.jpg')))
        sub_sh = json.load(open(os.path.join(sub, 'build', 'shorts.json')))[0]
        entries.append({
            'file': name, 'scene': sid, 'door': key, 'level': 0, 'duration_s': sub_sh.get('duration_s'),
            'title': ('Door %s: %s #shorts' % (key, d['title']))[:100],
            'description': 'Door %s of "%s": you picked "%s". The other door is the other ending Short.' % (key, script.get('title', ''), d['label']),
        })
    json.dump(entries + shorts, open(sj, 'w'), indent=1, ensure_ascii=False)


def make_contact_sheet(image_paths, out_path, cols=4, thumb_w=420):
    # Imported here, not at the top, so Step 0 (--check-only) runs before setup.sh installs Pillow.
    from PIL import Image, ImageDraw

    imgs = []
    for p in image_paths:
        if not os.path.exists(p):
            continue
        im = Image.open(p).convert('RGB')
        h = int(im.height * (thumb_w / im.width))
        imgs.append((os.path.basename(p), im.resize((thumb_w, h), Image.Resampling.LANCZOS)))
    if not imgs:
        return None
    cell_w = thumb_w + 16
    cell_h = max(im.height for _, im in imgs) + 32
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cell_w, rows * cell_h), (16, 18, 28))
    draw = ImageDraw.Draw(sheet)
    for idx, (label, im) in enumerate(imgs):
        r, c = divmod(idx, cols)
        x = c * cell_w + 8
        y = r * cell_h + 24
        draw.text((x, r * cell_h + 6), label[:40], fill=(255, 210, 31))
        sheet.paste(im, (x, y))
    sheet.save(out_path, quality=85)
    return out_path


# Downscaled inspection copies (1024px JPEG q75) land here; the workflow uploads them as an artifact.
QA_DIR = None


QA_RULES = (
    '\nHow to judge: these are small preview copies, so tiny text can look soft; that alone is not a defect. '
    'Captions at the bottom and the HUD at the top left are drawn by the engine and are known good, so do not judge '
    'caption wording or spacing. Next-episode teasers in the outro are intended. '
    'A BLOCKER is: a black, blank or corrupt frame; ANY faceless grey silhouette/figure (the legacy person() drawing: a solid grey blob with no face, no outline and no colour; the approved stickman() characters are black-outlined, expressive stick figures with faces and coloured clothes/auras and are NOT blockers), ANY overwhelmingly dark/black background (>75% dark), or ANY static/frozen scene across frames in the same chapter; drawn text that is garbled, misspelled, cut off by the frame '
    'edge, or covering the caption zone or the HUD; a broken or missing drawing where a scene should show one; anything '
    'graphic, a brand name, or a break of the channel content rules; imagery that clearly belongs to a different topic '
    '(for example an astronaut in a video about avalanches). Everything else is MINOR (style, taste, clutter).\n'
    'Return JSON: {"blockers": ["..."], "minor": ["..."], "summary": "one sentence"}'
)


def short_label(text, max_chars=12):
    """First 1-2 words of a tag, at most max_chars, upper case (for the thumbnail's corner labels)."""
    up = str(text).upper()
    m = re.search(r'\b(DAY|WEEK|MONTH|YEAR|HOUR)S?\s+\d+', up)
    if m:
        return m.group(0)[:max_chars]
    stop = {'THE', 'A', 'AN', 'OF', 'TO', 'AND', 'IN', 'ON', 'FOR', 'WITH', 'YOUR'}
    words = [w for w in re.sub(r'[^A-Z0-9\- ]+', ' ', up).split() if w not in stop]
    out = ''
    for w in words[:2]:
        cand = (out + ' ' + w).strip()
        if len(cand) > max_chars:
            break
        out = cand
    return out or (words[0][:max_chars] if words else '')

def run_vision_qa(label, prompt, image_paths):
    """Gemini Vision check. Only blockers fail the build; minor notes are kept in qa_report.json for review.

    The first dry runs failed on noise (soft caption text in the small previews, the outro's next-episode teaser,
    "cluttered" layouts), so the verdict now comes from a fixed list of real defects."""
    valid = [p for p in image_paths if p and os.path.exists(p)]
    if not valid:
        return {'label': label, 'pass': False, 'issues': ['No images found to inspect'], 'summary': 'Missing QA images', 'images': []}
    print('[QA] Inspecting %s (%d image(s)) with Gemini Vision...' % (label, len(valid)), flush=True)
    res = gemini_client.inspect_images_json(prompt + QA_RULES, valid, temperature=0.1, save_dir=QA_DIR)
    if isinstance(res, list):   # Gemini sometimes wraps the object in a list
        res = next((x for x in res if isinstance(x, dict)), {})
    if not isinstance(res, dict):
        res = {}
    if 'blockers' in res:
        blockers = [str(b) for b in (res.get('blockers') or []) if str(b).strip()]
        passed = not blockers
    else:   # older answer shape
        blockers = res.get('issues') or []
        passed = bool(res.get('pass'))
    minor = [str(m) for m in (res.get('minor') or []) if str(m).strip()]
    print('[QA] %s -> %s | %s' % (label, 'PASS' if passed else 'FAIL', res.get('summary', '')), flush=True)
    for iss in blockers:
        print('     - BLOCKER: %s' % iss, flush=True)
    for iss in minor:
        print('     - minor: %s' % iss, flush=True)
    return {'label': label, 'pass': passed, 'issues': blockers, 'minor': minor, 'summary': res.get('summary', ''),
            'images': [os.path.basename(p) for p in valid]}

def publish_from_bank(dry_run=False, force=False):
    """Send the oldest banked episode to Make as soon as Make has uploaded the previous one; it takes the next free slot."""
    ok, why = bank.ready_to_post(CHANNEL['raw'], CHANNEL['make_check'], int(CHANNEL.get('bank_min_gap_hours', 44)))
    print(why, flush=True)
    if not ok and not dry_run and not force:
        print('Nothing posted this run; %d banked episode(s) wait for the next run.' % len(bank.load()), flush=True)
        return
    entry = bank.oldest()
    print('Publishing banked episode %d "%s" instead of building a new one.' % (entry['episode'], entry['title']), flush=True)
    ep_dir = bank.withdraw(entry)
    if dry_run:
        r = subprocess.run([sys.executable, 'engine/publish.py', ep_dir] + ['--dry-run'], cwd=REPO, capture_output=True, text=True)
        sys.stdout.write(r.stdout)
        sys.stderr.write(r.stderr)
        both = r.stdout + r.stderr
        if 'Dry run: nothing pushed.' not in both and 'Make has not checked since' not in both and 'on the media branch' not in both:
            raise SystemExit('Dry run of banked episode %d failed (rc=%d).' % (entry['episode'], r.returncode))
        print('DRY RUN COMPLETE: banked episode %d "%s" unpacked and passed publish checks (nothing pushed, still banked).'
              % (entry['episode'], entry['title']), flush=True)
        return
    run([sys.executable, 'engine/publish.py', ep_dir])   # validates, picks the slot, pushes media, records on main
    bank.remove(entry)
    print('DONE: banked episode %d "%s" published (%d left in the bank).' % (entry['episode'], entry['title'], len(bank.load())), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check-only', action='store_true', help='Run Step 0 QUEUED check and exit')
    ap.add_argument('--dry-run', action='store_true', help='Build + full visual QA + dry-run publish (no push)')
    ap.add_argument('--force', action='store_true', help='Bypass Step 0 QUEUED check')
    ap.add_argument('--bank', action='store_true', help='Build + full QA, then store the episode in the video bank (engine/bank.py) instead of publishing')
    ap.add_argument('--slug', default='', help='Build a specific topic slug from topics.json')
    ap.add_argument('--jobs', type=int, default=4, help='Parallel render workers for engine/render.py')
    args = ap.parse_args()

    # Step 0: QUEUED guard
    status, msg = check_queue_status()
    print(msg, flush=True)
    if args.check_only:
        sys.exit(0)
    if not args.bank and not args.slug and bank.load():
        # banked videos go out one per Make check (bank.ready_to_post), so the channel gets scheduled ahead
        publish_from_bank(dry_run=args.dry_run, force=args.force)
        return
    if status != 'BUILD' and not args.force and not args.bank:
        print('Nothing to do.', flush=True)
        sys.exit(0)

    # Step 1: Pick topic & next episode number
    topics_path = os.path.join(REPO, 'topics.json')
    topics = replenish_topics_if_needed(topics_path)
    topic_obj, next_topic_obj = pick_topic(topics, args.slug or None)
    ep_log_path = os.path.join(REPO, 'episodes.json')
    ep_log = json.load(open(ep_log_path)) if os.path.exists(ep_log_path) else []
    next_ep = bank.next_episode(ep_log)   # counts banked episodes too
    ep_dir = os.path.join(REPO, 'episodes', 'ep%02d-%s' % (next_ep, topic_obj['slug']))
    build_dir = os.path.join(ep_dir, 'build')
    global QA_DIR
    QA_DIR = os.path.join(build_dir, 'qa')
    os.makedirs(build_dir, exist_ok=True)
    print('Building %s Episode %d (%s) -> %s' % (CHANNEL['channel'], next_ep, topic_obj['slug'], ep_dir), flush=True)

    # Step 2: Generate script.json, meta.json, translations.json
    script, meta, _ = generate_script_bundle(ep_dir, next_ep, topic_obj, next_topic_obj)

    # Step 3: Voiceover
    run([sys.executable, 'engine/make_vo.py', ep_dir])
    timeline = json.load(open(os.path.join(build_dir, 'timeline.json')))

    # Step 4: Generate scenes.py & sfx.py, then pre-render visual QA. A failed check goes back to Gemini once
    # with the exact issues, up to 3 rounds (the RUNBOOK asks for at least two rounds of looking), before giving up.
    qa_feedback = ''
    QA_ROUNDS = 3
    for qa_round in range(1, QA_ROUNDS + 1):
        for d in ('stills', 'sheets'):
            for f in glob.glob(os.path.join(build_dir, d, '*.jpg')):
                os.remove(f)
        generate_scenes_and_sfx(ep_dir, script, timeline, qa_feedback)

        qa_results = []

        # Visual QA Gate #1A: Drawing example still
        # Mid-scene stills from the first two chapters (the intro's first second is often an empty background).
        ch_first = [sc['id'] for sc in script['scenes'][1:3]]
        still_imgs = []
        for sid in ch_first:
            shots = sorted(glob.glob(os.path.join(build_dir, 'stills', '%s_*.jpg' % sid)))
            if shots:
                still_imgs.append(shots[len(shots) // 2])
        still_imgs = still_imgs or sorted(glob.glob(os.path.join(build_dir, 'stills', '*.jpg')))
        qa_results.append(run_vision_qa(
            'drawing_example',
            f'Inspect this clean drawing example frame for {CHANNEL["channel"]}: "{meta["title"]}". '
            'Check: crisp vector graphics, readable labels (no garbled text or boxes), high contrast, '
            'no blank/black blowout, and full compliance with channel visual rules'
            + (' (nothing graphic, no brands, no body-shape visuals).' if IS_QUIT else '.'),
            still_imgs[:2],
        ))

        # Visual QA Gate #1B: Contact sheets for ALL scenes (engine/render.py --sheet)
        run([sys.executable, 'engine/render.py', ep_dir, '--sheet'])
        sheets = sorted(glob.glob(os.path.join(build_dir, 'sheets', 'sheet_*.jpg')))
        for idx in range(0, len(sheets), 3):
            batch = sheets[idx:idx + 3]
            qa_results.append(run_vision_qa(
                'contact_sheets_%d' % (idx // 3 + 1),
                f'Inspect these contact sheets (3 frames per scene) for {CHANNEL["channel"]}: "{meta["title"]}". '
                f'The outro naming the next episode ("Next time: {script.get("next_topic", "")}") is expected, not an error. '
                'Judge visual defects and content-rule breaks; the spoken script was already checked, but check the spelling of all drawn text. '
                'Check every scene for: clear readable captions (bottom center), HUD top-left clear of drawn text, '
                'no broken drawings/black frames/overlapping text, and compliance with channel visual rules'
                + (' (nothing graphic, no brands, no body-shape visuals).' if IS_QUIT else '.'),
                batch,
            ))

        if all(r['pass'] for r in qa_results):
            break
        qa_feedback = '\n'.join('- %s: %s' % (r['label'], i) for r in qa_results if not r['pass'] for i in (r['issues'] or [r['summary']]))
        if qa_round < QA_ROUNDS:
            print('Pre-render QA round %d failed; regenerating scenes with the issues.' % qa_round, flush=True)

    if not all(r['pass'] for r in qa_results):
        report_path = os.path.join(build_dir, 'qa_report.json')
        json.dump({'episode': next_ep, 'slug': topic_obj['slug'], 'all_passed': False, 'checks': qa_results}, open(report_path, 'w'), indent=2)
        raise SystemExit('Pre-render Visual QA FAILED. Refusing to waste render time or publish.')

    # Step 5: Full Render + Mix + Assemble (with 95MB guard) + Thumb + Shorts + Validate
    run([sys.executable, 'engine/render.py', ep_dir, '--jobs', str(args.jobs)])
    run([sys.executable, 'engine/mix.py', ep_dir])
    run([sys.executable, 'engine/assemble.py', ep_dir])
    # thumb.py writes each half's chapter tag at 84 px; a long tag ran into the other half and read as garbled
    # text in the Inside Out dry run, so keep the labels to 2 words / 12 characters.
    tags = {sc['id']: str(sc.get('tag') or '') for sc in script['scenes']}
    for side in ('left', 'right'):
        sid = (script.get('thumb') or {}).get(side, [''])[0]
        if sid in tags and not script['thumb'].get(side + '_label'):
            script['thumb'][side + '_label'] = short_label(tags[sid])
    json.dump(script, open(os.path.join(ep_dir, 'script.json'), 'w'), indent=1, ensure_ascii=False)
    run([sys.executable, 'engine/thumb.py', ep_dir])
    run([sys.executable, 'engine/shorts.py', ep_dir])
    build_door_shorts(ep_dir, script, args.jobs)   # What If: Door A / Door B endings (no-op elsewhere)
    run([sys.executable, 'engine/validate.py', ep_dir])

    # Visual QA Gate #2A: Final 8 frames from validate.py (build/check/f*.jpg)
    final_8 = sorted(glob.glob(os.path.join(build_dir, 'check', 'f*.jpg')))
    final_sheet = make_contact_sheet(final_8, os.path.join(build_dir, 'check', 'qa_final_8_sheet.jpg'), cols=4, thumb_w=440)
    qa_results.append(run_vision_qa(
        'final_8_frames',
        f'Inspect these 8 frames sampled across the final 1920x1080 video for "{meta["title"]}". '
        'Verify no black/frozen/corrupt frames, crisp readable captions, clean HUD, and strong visual progression.',
        [final_sheet] if final_sheet else final_8,
    ))

    # Visual QA Gate #2B: Every Short preview (build/check/short*.jpg or extracted frame)
    short_previews = sorted(glob.glob(os.path.join(build_dir, 'check', 'short*.jpg')))
    if not short_previews:
        for sp in sorted(glob.glob(os.path.join(build_dir, 'short*.mp4'))):
            out_p = os.path.join(build_dir, 'check', os.path.basename(sp).replace('.mp4', '.jpg'))
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '4', '-i', sp, '-frames:v', '1', '-vf', 'scale=540:-2', out_p], check=True)
            short_previews.append(out_p)
    short_sheet = make_contact_sheet(short_previews, os.path.join(build_dir, 'check', 'qa_shorts_sheet.jpg'), cols=3, thumb_w=360)
    qa_results.append(run_vision_qa(
        'every_short_preview',
        f'Inspect every vertical YouTube Short preview for "{meta["title"]}". '
        'Check: full-bleed native 9:16 vertical stick-figure animation (NOT a letterboxed 16:9 crop), bold legible top hook header, vibrant stick-figure protagonist & props, big readable word-highlight captions above the bottom safe zone, '
        'no clipped/overlapping text, and no blank/corrupt frames.',
        [short_sheet] if short_sheet else short_previews,
    ))

    # Visual QA Gate #2C: Thumbnail. On a fail, Gemini Vision picks two cleaner frames from the clean stills
    # rendered during the scene check (the first dry runs failed on frames full of on-screen text) and a shorter word.
    thumb_path = os.path.join(build_dir, 'thumbnail.jpg')
    thumb_qa = None
    ch_ids = [sc['id'] for sc in script['scenes'][1:-1]]
    for t_try in range(1, 4):
        thumb_qa = run_vision_qa(
            'thumbnail_try_%d' % t_try,
            f'Inspect this 1280x720 YouTube thumbnail for "{meta["title"]}". '
            'Check: bright vibrant stick-figure split composition, high visual contrast, bold legible text clear of YouTube bottom-right duration badge, '
            'no overlapping/garbled text, and compelling split composition. For a thumbnail, text in the bottom-right '
            'corner (under YouTube\'s duration badge) or text too small to read on a phone is also a BLOCKER. '
            f'TOPIC MATCH: the artwork must show THIS topic, "{topic_obj["topic"]}". If either half shows imagery that '
            'clearly belongs to a different topic (for example an astronaut or space scene on a thumbnail about '
            'avalanches), that is a BLOCKER; name what is off-topic in blockers.',
            [thumb_path],
        )
        if thumb_qa['pass'] or t_try == 3:
            break
        cands = [p for p in sorted(glob.glob(os.path.join(build_dir, 'stills', '*_clean.jpg')))
                 if os.path.basename(p).rsplit('_', 2)[0] in ch_ids]
        if len(cands) > 24:
            cands = [cands[int(i * len(cands) / 24)] for i in range(24)]
        os.makedirs(os.path.join(build_dir, 'qa'), exist_ok=True)
        # 4 x 240 px columns = 1024 px wide, so the inspection copy keeps the labels readable
        sheet = make_contact_sheet(cands, os.path.join(build_dir, 'qa', 'thumb_candidates.jpg'), cols=4, thumb_w=240) if cands else None
        pick = {}
        try:
            if sheet:
                pick = gemini_client.inspect_images_json(
                    f'These are labelled frames from the video "{meta["title"]}". The thumbnail failed QA: '
                    f'{json.dumps(thumb_qa["issues"])}. Pick the two frames with ONE big, clear subject and the least '
                    'on-screen text: "left" should show the start of the story, "right" the most dramatic moment. '
                    'Also give a shorter uppercase thumbnail word (2-4 words, max 18 chars) and a 1-2 word label for each '
                    'half (max 12 chars). '
                    'Return JSON: {"left": "<label>", "right": "<label>", "word": "...", "left_label": "...", "right_label": "..."}',
                    [sheet], temperature=0.2, save_dir=QA_DIR)
            else:
                pick = gemini_client.generate_json(
                    f'The thumbnail for "{meta["title"]}" had these QA issues: {json.dumps(thumb_qa["issues"])}. '
                    'Return a cleaner, shorter uppercase thumbnail word (1-2 words, max 14 chars) as JSON: {"word": "..."}',
                    temperature=0.3)
        except gemini_client.GeminiError as e:
            print('Thumbnail repair call failed: %s' % e, flush=True)
        for side in ('left', 'right'):
            lab = str(pick.get(side, ''))
            m = re.match(r'(.+)_(\d+(?:\.\d+)?)_clean(?:\.jpg)?$', lab)
            if m and m.group(1) in ch_ids:
                script['thumb'][side] = [m.group(1), float(m.group(2))]
            if pick.get(side + '_label'):
                script['thumb'][side + '_label'] = short_label(pick[side + '_label'])
            elif script['thumb'].get(side):
                script['thumb'][side + '_label'] = short_label(tags.get(script['thumb'][side][0], ''))
        if pick.get('word'):
            script['thumb']['word'] = str(pick['word']).strip().upper()[:18]
        json.dump(script, open(os.path.join(ep_dir, 'script.json'), 'w'), indent=1, ensure_ascii=False)
        print('Thumbnail retry with %s' % json.dumps(script['thumb']), flush=True)
        run([sys.executable, 'engine/thumb.py', ep_dir])
    qa_results.append(thumb_qa)

    report = {
        'channel': CHANNEL['channel'],
        'episode': next_ep,
        'slug': topic_obj['slug'],
        'title': meta['title'],
        'all_passed': all(r['pass'] for r in qa_results),
        'checks': qa_results,
    }
    report_path = os.path.join(build_dir, 'qa_report.json')
    json.dump(report, open(report_path, 'w'), indent=2, ensure_ascii=False)
    print('Saved visual QA report to %s (all_passed=%s)' % (report_path, report['all_passed']), flush=True)

    if not report['all_passed']:
        failed = [r['label'] for r in qa_results if not r['pass']]
        raise SystemExit('Visual QA FAILED on: %s. Refusing to publish.' % ', '.join(failed))

    # Step 6 (bank mode): store the finished episode; a scheduled run publishes it in its normal slot
    if args.bank:
        for t in topics:
            if t['slug'] == topic_obj['slug']:
                t['status'] = 'banked'
                t['episode'] = next_ep
        json.dump(topics, open(topics_path, 'w'), indent=1, ensure_ascii=False)
        bank.deposit(ep_dir, next_ep, topic_obj['slug'], meta['title'], extra_paths=['topics.json'])
        return

    # Step 6: Publish (or dry-run)
    pub_cmd = [sys.executable, 'engine/publish.py', ep_dir]
    if args.dry_run:
        pub_cmd.append('--dry-run')
        # publish.py ends a dry run with sys.exit('Dry run: nothing pushed.'), which exits with code 1,
        # so check its message instead of the exit code.
        print('+', ' '.join(pub_cmd), flush=True)
        r = subprocess.run(pub_cmd, cwd=REPO, capture_output=True, text=True)
        sys.stdout.write(r.stdout)
        sys.stderr.write(r.stderr)
        both = r.stdout + r.stderr
        if 'Make has not checked since' in both:
            # The media branch still holds the queued video; a real run only builds after it went public, so this
            # guard is expected in a dry run made while a video is queued. Everything before publish passed.
            print('Dry run: publish.py would wait for Make to pick up the queued video first (expected).', flush=True)
        elif 'Dry run: nothing pushed.' not in both:
            raise SystemExit('Dry-run publish failed (rc=%d).' % r.returncode)
        print('DRY RUN COMPLETE: %s Episode %d "%s" passed all QA & validation (nothing pushed).' % (CHANNEL['channel'], next_ep, meta['title']), flush=True)
        return

    for t in topics:
        if t['slug'] == topic_obj['slug']:
            t['status'] = 'done'
            t['episode'] = next_ep
            break
    json.dump(topics, open(topics_path, 'w'), indent=1, ensure_ascii=False)
    run(pub_cmd)
    print('DONE: %s Episode %d "%s" published.' % (CHANNEL['channel'], next_ep, meta['title']), flush=True)


if __name__ == '__main__':
    main()
