# Weekly video runbook: What If It Was You

You are making the next video for **What If It Was You**, a faceless YouTube channel: "What If You Were ___?"
The viewer ("you") lives through a real worst-case scenario, step by step, built on real facts and real odds.
Nobody reviews the video before it goes public, so the quality bar is yours. If you cannot reach it, **do not
publish**: end with a clear message saying what went wrong.

How it reaches YouTube: `engine/publish.py` force-pushes `episode.mp4`, `thumbnail.jpg`, `short1-7.mp4` and
`episode.json` to the `media` branch. A Make.com scenario polls `media/episode.json` daily; for a new episode number
it uploads the video scheduled for **Sunday 3:00 PM New York time** and the 7 Shorts one a day: Sunday evening, then Monday through Saturday.
Schedule and labels live in `channel.json`.

Budget: about 2-4 hours. Rendering alone takes 20-45 minutes on 2 CPUs.

## Content rules (the channel's subjects are dark; these keep it on YouTube and monetizable)

- **Documentary, not glorification.** Show what it is really like: fear, boredom, cost, consequences, the odds, how
  people survive, get rescued or get out. Never make crime, gangs or violence look cool or aspirational.
- **Nothing graphic.** Violence is implied, never shown: cut away, darken, show the aftermath as a number or a fact.
  No blood, no wounds, no weapons pointed at the viewer, no torture, no bodies.
- **No real individuals.** Never name or depict real criminals, victims, rappers, gang members, officials or
  families. Real organizations (a named cartel, a prison) only when the fact comes from a reputable source, stated
  neutrally. Real places only through public statistics; describe neighborhoods with respect, including the people
  who live normal lives there and the reasons (poverty, segregation, disinvestment) behind the numbers.
- **No how-to.** Never explain how to commit or hide a crime, make drugs or weapons, smuggle, or evade police.
- **No sexual content** and no topics centered on sexual violence or child abuse.
- Avoid stereotypes about any ethnicity, nationality or religion.
- Every number checkable; every source kept for the description.

## 0. Should this run do anything?

```bash
python3 -c "import json;e=json.load(open('episodes.json'));print(e[-1] if e else 'no episodes yet')"
```
If the last episode's `publish_at` is in the future (one is already queued for this Sunday), **stop now** and reply
"Video N is already queued for <date>; nothing to do."

## 1. Setup

```bash
bash setup.sh          # packages, Kokoro model (~350 MB), fonts. Must end with SETUP OK.
```

## 2. Pick the topic

First entry in `topics.json` with `"status": "todo"`. The next `todo` after it is teased in the outro ("NEXT TIME:
WHAT IF YOU WERE ___"). If fewer than 5 `todo` remain, append 10 new ones in the same format that obey the content
rules. Video number = last in `episodes.json` + 1 (1 if empty). Folder: `episodes/epNN-<slug>/`.

**Timely topics first.** Before taking the first `todo`, spend 3-5 WebSearches on what people are watching and
searching this week (news, viral stories, new films or shows, anniversaries, seasons) that touches any `todo` topic
or a new topic that fits this channel's format and rules. If one is clearly timely, move it to the front (or add it)
and write one line in its `"why"` field saying why now. Otherwise keep the order. Never pick a topic only because it
is trending if it breaks the content rules.

## 3. Research (WebSearch, 10-20 searches)

15-25 real, checkable facts: statistics (how many cases a year, survival or release rates, sentence lengths, ransom
amounts reported by reputable outlets, distances, temperatures), how the situation typically unfolds, what experts,
survivors' published accounts, government agencies and major newspapers say. Prefer primary and reputable sources.
Keep every URL. If a number can't be confirmed, say it without the number. Never invent a statistic or a quote.

## 4. Write `script.json`

```json
{"episode": 1, "slug": "kidnapped-by-a-cartel", "topic": "Kidnapped by a Cartel",
 "title": "What If You Were Kidnapped by a Cartel?", "next_topic": "Grew Up on the Most Dangerous Block in America",
 "short_kicker": "WHAT IF YOU WERE KIDNAPPED BY A CARTEL?",
 "highlight": ["Ever"], "voice": "am_michael", "speed": 0.95,
 "thumb": {"left": ["c1", 5.0], "right": ["c8", 6.0], "word": "KIDNAPPED"},
 "scenes": [
  {"id": "open", "level": 0, "name": "Cold open", "fact": null, "fact_at": null, "lines": [["...", "..."]]},
  {"id": "c1", "level": 1, "tag": "MINUTE 1", "name": "Taken", "fact": "Short fact under 60 characters", "fact_at": 4, "lines": [...]},
  ... chapters 2..N (6-10 chapters, levels 1..N in order, each with a short "tag") ...,
  {"id": "close", "level": 99, "name": "Close", "fact": null, "fact_at": null, "lines": [...]}
 ]}
```
- `tag` is the big chapter label shown in the HUD, the title card and the Shorts: a moment in time ("MINUTE 1",
  "HOUR 6", "DAY 3", "WEEK 2", "YEAR 5", "DAY 160") or a stage ("THE ARREST", "THE TRIAL"). Under 14 characters.
**Hook rules (the first 30 seconds decide whether YouTube shows the video to more people):**
- Line 1 is a concrete, high-stakes image or a surprising real number, spoken within the first 3 seconds. No
  greeting, no channel name, no "in this video".
- By line 3 the viewer knows what they will get by the end (an open question the video answers).
- Keep cold-open lines under 12 words; no line in the first 30 seconds explains background.
- Pay off the opening question in the last chapter, so the hook is honest.

- Second person, present tense, short punchy lines, one idea per line. Calm, serious narrator, not hype.
- Cold open: 6-8 lines that drop the viewer into the most tense moment, then: "This is what it would be like, if it
  was you."
- Each chapter: 8-11 lines (30-45 s) with one surprising real fact, one sensory detail, and a turn. Build tension;
  end with the outcomes and the real odds (how many make it out, and how).
- Close: 3 lines: "Would you make it out?", ask viewers to comment, tease the next topic.
- Line = `["what the voice says", "caption"]`: numbers spelled out in the voice text, digits in the caption.
- `fact` + `fact_at` on 3-5 chapters, under 60 characters. Runtime target 7-9 minutes.
- Voices: `am_michael` (deep, serious; default for this channel) or `af_heart`. Keep one voice across videos.

## 5. Voice

```bash
python3 engine/make_vo.py episodes/epNN-slug      # build/vo/*.wav + build/timeline.json, prints TOTAL
```
If the total is under 6:00 or over 10:00, adjust the script and run it again.

## 6. Draw the scenes: `scenes.py`

Code reference: `reference/ep01-astronaut/scenes.py` (from the sister channel; read it to learn the toolbox).
Look and mood for this channel: dark, desaturated backgrounds (night, concrete, desert, interiors), harsh single light
sources, the faceless gray character (`person()`, its wristband takes the channel's red accent), red accent for
danger. Silhouettes and shadows instead of gore. Visualise facts: counters, calendars ticking, maps with routes,
odds bars, money stacks as simple shapes. Every chapter needs at least 2 shots with motion.

```python
from engine import *
from scenekit import *

def scene_c1(C):                       # C.L(i) line start, C.E(i) end, C.p(i,t) 0..1, C.cut(i), C.dur
    def A(c, t, st):
        vgrad(c, ['#1a1a1f', '#050505'])
        person(c, 960, 820, 320, pose=pose_walk(t))
    def B(c, t, st): ...
    shots = [(0, A), (C.cut(4), B)]
    return lambda c, t: run_shots(c, t, shots)

BUILDERS = dict(open=scene_open, c1=scene_c1, ..., close=scene_close)
```
Close scene: the chapter tags in a row, "WOULD YOU MAKE IT OUT?", "COMMENT BELOW", then "NEXT TIME / WHAT IF YOU WERE"
/ <next topic> and a SUBSCRIBE button.

**Screen zones: never put drawn text or key action here**: captions y > 900 (centre); HUD top-left x < 600, y < 130;
fact card top-right x > 1230, y < 300 (only on `fact_at`); chapter title card centre during the first 1.5 s of each
chapter. Keep everything else inside x 60-1860, y 60-880.
**Mistakes to check for:** text overlapping captions/HUD, labels covering each other, vehicles moving backwards,
impossible scale or perspective, glyphs rendering as boxes, flat white blowouts, empty static shots.

## 7. Look before rendering

```bash
python3 engine/render.py episodes/epNN-slug --sheet      # 3 stills per scene -> build/sheets/sheet_*.jpg
```
Open **every** sheet with the Read tool. Fix and re-run. At least two rounds; the second must be clean. Also check
every frame against the content rules (nothing graphic, nothing glorifying, no real people).

## 8. Render (background, ~20-45 min)

```bash
cd episodes/epNN-slug && nohup python3 ../../engine/render.py . --jobs 2 > build/render.log 2>&1 &
```
Poll with `sleep 300; tail -3 build/render.log` (shell calls time out after 10 minutes). Every scene must end `rc=0`.

## 9. Sound, assembly, thumbnail, Shorts

```bash
python3 engine/mix.py episodes/epNN-slug        # add 8-15 cues in episodes/epNN-slug/sfx.py (see reference)
python3 engine/assemble.py episodes/epNN-slug   # -> build/final.mp4
python3 engine/thumb.py episodes/epNN-slug      # -> build/thumbnail.jpg (Read it)
python3 engine/shorts.py episodes/epNN-slug     # -> build/short1..7.mp4 (default: 7 chapters spread across the video, last first)
```
Set `"shorts": ["c8", "c5", "c2", "c7", "c4", "c6", "c3"]` in script.json to choose the 7 most gripping chapters (strongest
first; they post Sunday evening, then Monday through Saturday). Each must be 16-60 s. Read the 7 previews.

## 10. `meta.json`

**Title rules:** keep the channel's title format so the series is recognizable, choose the most specific and
high-stakes wording people would search for, stay under 60 characters, and never promise something the video
doesn't deliver. Write 3 candidate titles in your notes, pick the strongest and say why in the final message.

**Title + thumbnail checks (added Dec 6, 2026, from YouTube title research):**
- Front-load the searchable phrase. The first 40 characters must make sense on their own, because mobile cuts titles off.
- Thumbnail words add to the title and never repeat it: 1 to 3 words of emotion or stakes (e.g. title "What If You Were Drafted?", thumbnail "YOUR BIRTHDAY").
- Curiosity is fine only when the video pays it off in the first 30 seconds. YouTube's title tests pick winners by watch time share, not clicks, so a title that over-promises loses.
- Write 3 titles into meta.json as "title_tests": [...] (best first). Once the channel has advanced features, Studio's "Test & compare" can use them.


```json
{"title": "What If You Were Kidnapped by a Cartel?",
 "description": "Two or three sentences that hook with a real number and where the story goes.",
 "tags": ["what if", "cartel", "kidnapped", "true story style", "..."],
 "hashtags": ["#whatif", "#cartel", "#survival"],
 "sources": ["Short label: https://...", "..."]}
```
Chapters, the comment question and the AI-voice note are added automatically.

### 10b. `translations.json` (translated title + description, 5 languages)

Write `translations.json` in the episode folder so viewers searching in other languages find the video. Make applies it to the video after upload (the "Apply translations" scenario). Translate accurately and naturally (not word for word), keep every number exactly right, and keep titles under 70 characters.

```json
{"es": {"title": "...", "intro": "the description's opening paragraph(s) + the comment question, translated", "chapters": ["one translated name per chapter, same order and count as the chapter list"]},
 "pt": {...}, "hi": {...}, "fr": {...}, "de": {...}}
```
Chapter times, sources and hashtags are copied automatically. publish.py prints `localize: de, es, fr, hi, pt` when it worked; if it prints `skipped`, fix the count or text it names, then publish.

## 11. Validate and look one last time

```bash
python3 engine/validate.py episodes/epNN-slug
```
Must print VALIDATION PASSED. Read the 8 frames in `build/check/`. Fix anything broken.

## 12. Publish

```bash
python3 engine/publish.py episodes/epNN-slug
```
Must end with `PUBLISHED`.

## 13. Final message

Episode number, title, when it goes public, runtime, the next topic, and anything you were not happy with.
If you stopped without publishing, say exactly why.
