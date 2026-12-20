# Video runbook: What If It Was You

You are making the next video for **What If It Was You**, a faceless YouTube channel: "What If You Were ___?"
The viewer ("you") lives through a real worst-case scenario, step by step, built on real facts and real odds.
Nobody reviews the video before it goes public, so the quality bar is yours. If you cannot reach it, **do not
publish**: end with a clear message saying what went wrong.

How it reaches YouTube: `engine/publish.py` force-pushes `episode.mp4`, `thumbnail.jpg`, `short1-N.mp4` and
`episode.json` to the `media` branch. A Make.com scenario polls `media/episode.json` daily; for a new episode number
it uploads the video scheduled for its `publish_at`: one video every other day at **3:00 PM New York time** since
Dec 13, 2026 (Dec 13, 15, 17 ..., shared with Inside Out; the other two channels post on the days in between; `cycle_anchor` in
channel.json, see `engine/schedule.py`), and the best 5 chapters as Shorts, spread evenly from 8 AM to 9 PM over the two days until
the next video, so the channel posts Shorts every day. This task runs every night; step 0 makes it a no-op while the
last video is still queued, so it builds on the evening a video goes public.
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
python3 -c "import json;e=json.load(open('episodes.json'));print(max(e,key=lambda x:x['publish_at']) if e else 'no episodes yet')"
```
If the latest `publish_at` in `episodes.json` is in the future (the next video is already queued), **stop now** and reply
"Video N is already queued for <date>; nothing to do."
Use the latest date, not the last entry: entries can be out of order after a same-day post (Dec 13, 2026), and the
build task runs on consecutive nights, so the last entry alone can trigger a second build while one is still queued.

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

**Pick subjects people already search for (added Dec 18, 2026; Shorts views showed it).** The topic is a real,
named thing, event or habit with search demand this month: check with 2-3 WebSearches that people are talking about it
now. An invented scenario is fine only when it is tied to a real, named subject in the title and in line 1 of each
chapter. The content rules above still win.
For this channel: a real, named place, event or situation in the news (a named prison, a real disaster, a draft or
war in the headlines). The King Von video got 17-150 views per Short, the best on the channel. People stay unnamed
as the content rules say; invented friends can stay inside the story, never as the hook.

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
 "highlight": ["Ever"], "voice": "am_michael", "speed": 1.05,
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

**Engagement rules (added Dec 7, 2026: Daniel asked for more engaging, more entertaining videos).**
Video 1's hook and tension were strong. It lacked pull between chapters and had stretches of stacked statistics.
On this channel "entertaining" means gripping, not jokey. The content rules above still win over every rule here.
- **End every chapter on a pull, never on a statistic.** The last line of each chapter except the final one is a
  cliffhanger, a turn or a question the next chapter answers (Video 1's best: "The car stops. A metal gate rolls shut
  behind you."). If a chapter ends on a number, add one more line.
- **Plant one open loop early and pay it off late.** In the cold open or chapter 1, promise something specific the
  viewer only learns near the end ("By day fourteen, one phone call decides everything."). It must be true, and the
  video must pay it off.
- **Re-hook at the halfway point.** One line around the middle chapter says the worst or most surprising part is
  still coming and why. Only if it is true.
- **Turn 1-2 surprising numbers into a guess.** Ask, pause on a short line, then reveal: "How many are released
  alive? Guess." / "Higher than you think." / the real number. Use it on the most surprising odds, not every number.
- **Never stack numbers.** No two lines in a row that each carry a statistic, and no line with more than one number
  (Video 1's "a country of more than 126 million people, that welcomed 45 million foreign tourists" was too much in
  one breath). Every big number gets a plain-language reaction right after it.
- **Personality through small human details, not jokes.** No humor about the danger, the crime or victims. Instead,
  one specific, human detail per chapter that makes it feel real (Video 1's best: "A radio in the next room plays the
  same station, all day, loud."; "Nobody is in a hurry. That's what scares you most.").
- **One choice moment.** Midway through, put the viewer in an emotional or moral dilemma ("They let you send your
  family one sentence. What do you say?"). Never a tactic for committing, hiding or escaping a crime. The close's
  comment question refers back to it.
- **Vary the rhythm.** Mix 2-4 word punches with longer lines. At most one one-word line per chapter.
- **Cut anything that only explains.** A line that repeats what's on screen, hedges twice, or gives background nobody
  asked for goes. Never pad to reach the runtime; add a better real detail instead.
- **Every chapter must work as a Short** (the best 5 become Shorts, watched by people who never saw the video; write
  every chapter so it could be one). Line 1 of
  each chapter is a vivid, tense image or a surprising number, under 12 words, that makes sense with no context
  ("You're on the floor of a moving car, with a hood over your head." works). The chapter's last line also lands on
  its own, so the Short ends on a punch, not mid-thought.
- **Line 1 of every chapter names the subject in plain words** (added Dec 18, 2026), so a viewer who lands on its Short
  knows what the video is about within 2 seconds. Use the word a person would search for ("drafted", "kidnapped", "avalanche"), not a pronoun
  or a scene detail alone. Example: "Day one hundred sixty after you were drafted. A government envelope is on the table." not "Day one
  hundred sixty. A government envelope is waiting." Before drawing scenes, count the chapters whose line 1 contains the topic
  word; every one must pass.
- **Close:** the comment question names the choice moment ("What would your one sentence be?"), then the
  next-topic tease with one concrete hook detail.
- **Voice speed 1.05** (1.0 until Dec 13, 2026) for a brisker, more energetic read. If the total falls under 6:00, add a real detail, not filler.

**Story rules (added Dec 13, 2026: Daniel asked for videos that tell a story and are entertaining, not just facts).**
These sit on top of the hook and engagement rules; the content rules above still win over every rule here.
- **One story, one main character: you.** Before writing lines, write the story in 3 sentences in your notes: what
  you want, what goes wrong or gets harder, how it ends. If you can't, the video is a list of facts; rethink it.
- **Shape:** the cold open drops the viewer into the most intense moment, then rewinds. Chapters climb: each one
  raises the stakes or adds a new problem. Around two thirds in comes a turn (a setback, a surprise, a hard choice).
  The last chapter is the climax and pays off the cold open.
- **Every chapter is a scene, not a topic.** Open on a specific moment (where you are, what is happening, what you
  want right now), put something at risk (time, money, safety, pride, a choice), let the facts happen to you inside
  that moment, and end on a turn or a punch. "The reactor splits uranium" is a topic; "Your first watch in the
  reactor room. One gauge flickers." is a scene that can then explain the reactor.
- **Every Short is a complete micro-story** (each chapter becomes a Short): hook in the first line, a problem by
  line 3, a turn in the middle, and a last line that pays off or leaves a sharp question. Read each chapter alone and
  ask: would a stranger watch to the end?
- **Recurring people and objects.** Give the story 1-2 recurring, fictional, ordinary characters or objects (a
  sister, a crewmate, a coach, an old controller) that come back and pay off at the end. Never real individuals.
- **Show the feeling, then the fact.** A sensory beat (cold air, shaking hands, a buzzing phone) before the number,
  then a reaction after it. Short quoted lines of dialogue are welcome ("Your coach just says: again.").
- **Narrator energy:** confident, conversational, contractions, present tense. Never "In this chapter", "Let's look
  at", "It's important to note".
- **Music is part of the story** (see step 9): punch lines of 3 words or fewer get the beat cut out under them, so
  save them for the moments that should hit hardest.
- **What If It Was You: one continuous timeline with a ticking clock.** Name the clock in the cold open (days held,
  hours until a decision, years until 18) and keep it running through the chapter tags. Give the viewer one
  fictional person whose fate is tied to theirs (a parent, a friend, a cellmate) who returns at the end. Tension
  comes from waiting, choices and consequences; never graphic detail, never real individuals, never a tactic.

## 5. Voice

```bash
python3 engine/make_vo.py episodes/epNN-slug      # build/vo/*.wav + build/timeline.json, prints TOTAL
```
If the total is under 6:00 or over 10:00, adjust the script and run it again.


**Voice engine (added Dec 13, 2026).** `engine/make_vo.py` gets its audio from `engine/tts.py`. Kokoro (free, local) is the
default. Qwen TTS (paid API) is used only when `channel.json` has a `"tts"` block with `"engine": "qwen"` AND the build
environment has `DASHSCOPE_API_KEY` set. Never add or change the `"tts"` block yourself: Daniel switches it on after
hearing samples. If the make_vo.py output shows a line starting `!! VOICE`, the episode fell back to Kokoro: say so in
your end summary.

## 6. Draw the scenes: `scenes.py`

Code reference: `reference/ep01-astronaut/scenes.py` (from the sister channel; read it to learn the toolbox).
Look and mood for this channel: dark, desaturated backgrounds (night, concrete, desert, interiors), harsh single light
sources, the faceless gray character (`person()`, its wristband takes the channel's red accent), red accent for
danger. Silhouettes and shadows instead of gore. Visualise facts: counters, calendars ticking, maps with routes,
odds bars, money stacks as simple shapes. Every chapter needs at least 3 shots with motion, and something new on
screen every 4-6 seconds: a cut, a slow camera push, a counter, a label. No static hold longer than 6 seconds. Give
the guess beats and the choice moment their own shot (big counter, or the two options on screen).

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
Make small inspection copies first (`python3 engine/qa_copies.py episodes/epNN-slug/build/sheets/sheet_*.jpg`, ~1024px JPEG q75
in `build/qa/`; Dec 20, 2026, to save usage) and open **every** copy with the Read tool. Fix and re-run. At least two rounds; the second must be clean. Also check
every frame against the content rules (nothing graphic, nothing glorifying, no real people).

## 8. Render (background, ~20-45 min)

```bash
cd episodes/epNN-slug && nohup python3 ../../engine/render.py . --jobs 2 > build/render.log 2>&1 &
```
Don't poll on a timer (removed Dec 20, 2026). Wait for the render process itself, which returns the moment it ends:
`timeout 590 tail --pid=$(pgrep -f 'engine/render.py . --jobs' | head -1) -f /dev/null; tail -3 build/render.log`
(repeat only if it timed out, since shell calls stop after 10 minutes). Routine builds now render in GitHub Actions, not here. Every scene must end `rc=0`.

## 9. Sound, assembly, thumbnail, Shorts

```bash
python3 engine/mix.py episodes/epNN-slug        # add 15-25 cues in episodes/epNN-slug/sfx.py (see reference): most cuts, every reveal; never louder than the voice
python3 engine/assemble.py episodes/epNN-slug   # -> build/final.mp4
python3 engine/thumb.py episodes/epNN-slug      # -> build/thumbnail.jpg (Read it)
python3 engine/shorts.py episodes/epNN-slug     # -> build/short1..5.mp4, the best 5 chapters of 16 s or more
```

Music (changed Dec 13, 2026, Daniel found the old ambient pad sleepy): `engine/score.py` generates a beat-driven score in the style set by channel.json `"music"`. It builds in the cold open, drops on the title line and on every chapter, breaks down under each chapter's last line, and stops under punch lines of 3 words or fewer. In sfx.py, `STOPS(L, D)` adds extra silent beats before a big reveal and `DRIVE(L, D)` adds double-time hats for climaxes. Never go back to slow ambient music.

**Music tracks (added Dec 13, 2026, Daniel's choice).** Real tracks now replace the generated score. Before
`engine/mix.py`, attach the private repo `dwj0602/channel-music` (add_repo, read access) and clone it next to this repo,
so it sits at `../channel-music`. mix.py prints `music tracks ...` when it uses them; if it prints
`no tracks found, generated score`, the episode fell back to the generated music: say so in your end summary. Never copy
tracks into this public repo, and never add or remove tracks yourself.

Set `"shorts"` in script.json to the 5 strongest chapters, strongest first (e.g. `["c8", "c5", "c2", "c7", "c4"]`;
Dec 18, 2026, Daniel's choice: fewer, stronger Shorts; `"shorts_count"` changes the number). Pick chapters whose line 1
names the subject and that land alone. They post in that order, spread over the two days until the next video. Each
must be 16-60 s. Read every preview (as an inspection copy: `python3 engine/qa_copies.py` on the preview images, then read `build/qa/`).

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
Must print VALIDATION PASSED. Make inspection copies (`python3 engine/qa_copies.py episodes/epNN-slug/build/check/*.jpg`) and read the 8 frames from `build/qa/`. Fix anything broken.

## 12. Publish

```bash
python3 engine/publish.py episodes/epNN-slug
```
Must end with `PUBLISHED`.

## 13. Final message

Episode number, title, when it goes public, runtime, the next topic, and anything you were not happy with.
If you stopped without publishing, say exactly why.

## Hook & Pacing Upgrades (Dec 2026)
- **First 5-10 seconds:** open immediately on the stakes/payoff (concrete number or vivid moment) and skip any slow setup.
- **Pacing:** add a visual or audio change every 15-20 seconds (new shot, camera move, counter/graphic pop, or SFX cue) to hold retention.
- **Bridge Shorts to the full video:** end every Short on a punchy payoff or cliffhanger pointing viewers to the full episode (Related video).

## Engagement formats (Dec 20, 2026, Daniel's choice)
These stack on the hook and pacing rules above. `engine/build_episode.py` gives Gemini the same rules.

### What If It Was You: decision games
In 2 or 3 chapters, put the viewer in the driver's seat with a real choice and a visible countdown ("You have 10 seconds.
Door A or Door B?": two big choice cards and a 10-to-0 ring), then reveal what actually happens and why, with the real
fact behind it. Ask viewers once to comment their choice. No gore, and never a choice that rewards something dangerous.

Door ending (Dec 20, 2026, Daniel's pick): the last chapter before the outro is "beat": "door". Door A or Door B,
a 10-second countdown, no reveal; both endings are written in script.json "doors" and build_episode.py renders each
as its own Short (build/short_door_a.mp4, short_door_b.mp4) in a mini episode under build/doors/. publish.py puts
them first and schedules them at the same minute as the long video, plus 3 chapter Shorts (6 uploads, as before).
The long video's description names both endings and links the channel's Shorts tab. End screens, a pinned comment
and the Shorts' "related video" link are not in YouTube's upload API, so those stay manual in Studio.
Make (What If upload, Dec 20): after Door B uploads, modules 21-23 store both door Short ids and rewrite the long
video's description from episode.json "description_doors" (DOOR_A_ID / DOOR_B_ID swapped for the ids), so each
door links straight to its Short. If that step fails, the first description (Shorts tab link) stays.

### Brain tricks and psychology experiments, only when relevant
When it fits the topic naturally, add ONE short "try it right now" moment the viewer does in real time: a quick illusion,
memory or attention test, or a "your brain is lying to you right now" reveal, with a short pause line ("Try it. Three
seconds.") and then why it works. It must be a real, well-documented effect listed in meta.json sources, safe to try
anywhere, and make no medical claims. Skip it when it would feel forced; never more than one per video.

### Shorts end on an open loop
The last line of every chapter picked for `"shorts"` teases the next reveal in the story's own words ("But the river was
about to fight back."), so only the full video (linked as the Related video) closes it. Never a line about the video
itself ("watch the full video"), because the same lines play in the long video, and never the same line twice.

## Automated builds (GitHub Actions + Gemini)
Routine builds can run automatically via `.github/workflows/build-video.yml` and `engine/build_episode.py` using Google Gemini (`GEMINI_API_KEY` secret) for scriptwriting, scene code, and all visual QA checks. See `GEMINI_ACTIONS.md` for maintenance details.

Every visual check stays: the drawing example, every contact sheet, the final 8 frames, every Short preview and the
thumbnail. Gemini Vision looks at the same 1024px q75 inspection copies (`build/qa/`, kept as a workflow artifact). If any
check fails, the workflow stops without publishing and opens a GitHub Issue (title starts `[auto-build]`) for Claude or
Daniel to review. Real publishes need the `CHANNEL_MUSIC_TOKEN` secret (read access to `dwj0602/channel-music`).
