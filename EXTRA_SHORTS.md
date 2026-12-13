# Extra (standalone) Shorts

A timely Short that is not cut from the weekly video, e.g. "What If You Got Drafted?" the week automatic draft
registration started. Made by the weekly trending-Short scheduled task. The channel's content rules in RUNBOOK.md
apply in full.

## 1. Pick the topic (timely, on-format)
Search the news (5-8 searches). Pick ONE topic that is in the news this week, fits this channel's format and
content rules, and can be explained with real, sourced facts in under 55 seconds. Skip the week (and say why) if
nothing fits; a weak or off-format Short is worse than none. Prefer a topic that is also in topics.json, so the
Short can promise "full video soon".

## 2. Build it with the normal engine
- Make `episodes/xNN-<slug>/` (xNN = next free number; these folders are never published by publish.py).
- Copy `reference/standalone-short/script.json` and `scenes.py` and rewrite them. Structure: `open` (1 line),
  `c1` (the Short: 9-12 lines, 40-52 s total, told as a micro-story per RUNBOOK.md "Story rules": hook in line 1, a problem by line 3, a turn, a last line that pays off), `close` (1 line). Keep `"shorts": ["c1"]`,
  `"shorts_count": 1`, set `short_kicker`, `short_cta` ("FULL VIDEO SOON - SUBSCRIBE" or "FULL VIDEO ON THE CHANNEL"),
  `extra_title` (under 70 characters, a question or a sharp claim), `extra_description`, `hashtags`, `sources`.
- Draw `c1` in this channel's own look (see this repo's episodes/ and reference/); the reference scenes.py is in What
  If's dark style. Large text only: in the Short the 16:9 frame is shown 1080 px wide.
- `make_vo.py` (c1 must be 16-55 s) -> `render.py --still` checks on 10+ moments (Read them) -> `render.py` -> `mix.py`
  -> `assemble.py` -> `shorts.py` -> Read build/check/short1.jpg and 5 frames of build/short1.mp4.

## 3. Publish
```bash
python3 engine/extra_short.py episodes/xNN-slug --post <UTC time, today 23:00Z unless that is past>
```
Then upload it to YouTube with a one-off Make scenario (team 2335878, YouTube connection 12685468), fill in the
values from build/extra.json, activate, run with responsive=true, confirm status 1 and 2 operations, then DELETE the
scenario:
```json
{
 "name": "One-off: upload extra Short",
 "metadata": {
  "version": 1
 },
 "flow": [
  {
   "id": 1,
   "module": "http:DownloadFile",
   "version": 4,
   "parameters": {
    "authenticationType": "noAuth"
   },
   "mapper": {
    "url": "<file_url from build/extra.json>",
    "shareCookies": false,
    "stopOnHttpError": true
   }
  },
  {
   "id": 2,
   "module": "youtube:uploadVideo",
   "version": 4,
   "parameters": {
    "__IMTCONN__": 12685468
   },
   "mapper": {
    "data": "{{1.data}}",
    "fileName": "extra_short.mp4",
    "title": "<title>",
    "description": "<description>",
    "tags": [
     "<tag>",
     "..."
    ],
    "categoryId": "27",
    "license": "youtube",
    "privacyStatus": "private",
    "publishAt": "<publish_at>",
    "embeddable": true,
    "notifySubscribers": true,
    "containsSyntheticMedia": true,
    "selfDeclaredMadeForKids": false
   }
  }
 ]
}
```
Check the Short appears in YouTube Studio's scheduled list if you can (executions_search-io-data on the run).
Pinterest picks it up automatically from social.json after its post time.
Do not commit build/ files. Commit the xNN folder (script.json, scenes.py, sfx.py) to main with a short message.
