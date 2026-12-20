# GitHub Actions + Gemini Pipeline (What If It Was You — Maintenance Guide for Claude)

This repo can build, visually inspect, validate, and publish What If It Was You episodes automatically on GitHub Actions using the free Google Gemini API — zero Claude tokens spent on routine renders.

## How it works
1. **Trigger & Step 0 guard (`.github/workflows/build-video.yml`)**
   - Daily at 09:28 UTC (4:28 AM EST / 5:28 AM EDT), staggered 15 min after Quit so free-tier Gemini RPM never contends.
   - Runs `python3 engine/build_episode.py --check-only` **before** installing Python/ffmpeg/Kokoro. On days when `episodes.json` is `QUEUED`, the job exits in ~5 seconds with zero Gemini calls.
2. **Gemini Client (`engine/gemini_client.py`)**
   - Zero extra pip dependencies (stdlib `urllib.request`).
   - Uses `GEMINI_API_KEY` from Actions Repository Secrets (`${{ secrets.GEMINI_API_KEY }}`). Never prints or logs the key.
   - Default model: `gemini-3.5-flash-lite` (overridable via `GEMINI_MODEL`), with automatic fallback to `gemini-flash-lite-latest` and retry backoff on 429/5xx.
3. **Automated Builder (`engine/build_episode.py`)**
   - Picks the next `"status": "todo"` topic in `topics.json` (auto-replenishes 10 fresh topics if fewer than 5 remain).
   - Generates `script.json`, `meta.json`, and 5-language `translations.json` (`es`, `pt`, `hi`, `fr`, `de`), validates schema and channel rules in Python (up to 3 automatic retries).
- Vivid second-person survival/scenario format with real sourced facts, line 1 of every chapter names the scenario in plain words.
   - Generates `scenes.py` and `sfx.py`, compiles and smoke-renders a clean drawing example still (up to 3 automatic repair retries).
   - **All Visual QA Gates intact (Gemini Vision — never skipped):**
     1. Drawing example still (`build/stills/*.jpg`)
     2. Contact sheets for all scenes (`build/sheets/sheet_*.jpg`)
     3. Final 8 frames of `final.mp4` (`build/check/f*.jpg` from `engine/validate.py`)
     4. Every Short preview (`build/check/short*.jpg`)
     5. `build/thumbnail.jpg` (with up to 1 automatic `thumb.word` retry if QA flags text/layout)
   - Saves `build/qa_report.json` and uploads all QA frames as a 14-day GitHub Actions artifact (`visual-qa-<run_id>`). Refuses to publish if any QA or `engine/validate.py` check fails.
4. **Publish & Make.com compatibility (`engine/publish.py`, `engine/assemble.py`, `engine/validate.py`)**
   - Includes the 95 MB 2-pass re-encode guard (`engine/assemble.py`) and 99 MB GitHub file-limit checks (`engine/validate.py`).
   - Force-pushes the exact orphan `media` branch layout Make.com expects (`episode.mp4`, `thumbnail.jpg`, `episode.json`, `short1..N.mp4`, `short<k>_cover.jpg`, `social.json`, `localizations.json`, `captions.srt`).
   - In `--dry-run` mode, skips pushing to `media` and skips committing to `main`.

## Notes for Claude (long-term maintenance)
- **Avoid double-builds:** Once this PR is merged on `main`, pause the old Claude scheduled task (`What If It Was You video`) so only GitHub Actions builds routine episodes. Step 0's `QUEUED` guard also prevents double-publishing.
- **Manual dry-run test:** Go to **Actions -> Build & Publish What If It Was You Video (Gemini) -> Run workflow** with `dry_run: true` and `force: true`, then inspect the uploaded `visual-qa-*` artifact.
