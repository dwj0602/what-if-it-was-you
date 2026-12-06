"""Translated titles and descriptions for YouTube (videos.update part=snippet,localizations).

publish.py calls build(info, translations) when the episode folder has translations.json:
  {"es": {"title": "...", "intro": "the first paragraph(s) of the description, translated",
          "chapters": ["one translated name per chapter line, same order"]},
   "pt": {...}, "hi": {...}, "fr": {...}, "de": {...}}
Chapter timestamps, the sources list and the hashtags are copied from the English description, and the labels come
from LABELS. The result goes to the media branch as localizations.json, with the video id left as __VIDEO_ID__ for
the Make "Apply translations" scenario to fill in. If anything doesn't fit, it returns None, so publishing never fails
because of translations.
"""

LABELS = {
    'es': ('CAPÍTULOS', 'FUENTES', 'Narrado con una voz generada por computadora.'),
    'pt': ('CAPÍTULOS', 'FONTES', 'Narrado com uma voz gerada por computador.'),
    'hi': ('चैप्टर', 'स्रोत', 'कंप्यूटर से बनी आवाज़ में सुनाया गया।'),
    'fr': ('CHAPITRES', 'SOURCES', 'Narration par une voix générée par ordinateur.'),
    'de': ('KAPITEL', 'QUELLEN', 'Erzählt mit einer computergenerierten Stimme.'),
}


def _split(desc):
    if 'CHAPTERS\n' not in desc:
        return None
    chap_block = desc.split('CHAPTERS\n', 1)[1].split('\n\n', 1)[0].split('\n')
    stamps = [ln.split(' ', 1)[0] for ln in chap_block if ln.strip()]
    src = ''
    tags = []
    if 'SOURCES\n' in desc:
        rest = desc.split('SOURCES\n', 1)[1]
        src, _, tail = rest.partition('\n\n')
        tags = [w for ln in tail.split('\n') for w in ln.split() if w.startswith('#')]
    else:
        tags = [w for w in desc.split() if w.startswith('#')]
    return stamps, src, tags


def build(info, translations, category='27'):
    try:
        parts = _split(info['description'])
        if not parts:
            print('localize: no CHAPTERS block, skipped')
            return None
        stamps, src, tags = parts
        loc = {}
        for lang, t in translations.items():
            if lang not in LABELS:
                print('localize: unknown language %s, skipped' % lang)
                continue
            names = t.get('chapters', [])
            if len(names) != len(stamps):
                print('localize: %s has %d chapter names, need %d, skipped' % (lang, len(names), len(stamps)))
                continue
            C, S, V = LABELS[lang]
            body = [t['intro'].strip(), C + '\n' + '\n'.join('%s %s' % (a, b) for a, b in zip(stamps, names))]
            if src:
                body.append(S + '\n' + src)
            if tags:
                body.append(' '.join(tags))
            body.append(V)
            d = '\n\n'.join(body).replace('<', '').replace('>', '')
            title = t['title'].replace('<', '').replace('>', '')[:100]
            if len(d) > 5000:
                print('localize: %s description too long, skipped' % lang)
                continue
            loc[lang] = {'title': title, 'description': d}
        if not loc:
            return None
        keep, n = [], 0
        for tg in info.get('tags', []):
            n += len(tg) + (2 if ' ' in tg else 0) + 1
            if n > 480:
                break
            keep.append(tg)
        snippet = {'title': info['title'], 'description': info['description'], 'categoryId': category, 'tags': keep,
                   'defaultLanguage': 'en', 'defaultAudioLanguage': 'en'}
        print('localize: %s' % ', '.join(sorted(loc)))
        return {'id': '__VIDEO_ID__', 'episode': info['episode'], 'snippet': snippet, 'localizations': loc}
    except Exception as e:  # never block publishing
        print('localize: skipped (%s)' % e)
        return None
