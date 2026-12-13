# What If It Was You

This repo makes videos for the What If It Was You YouTube channel ("What If You Were ___?").

- Making the next video (one every other day): follow `RUNBOOK.md` step by step, including its content rules. Do not skip the visual checks.
- `engine/` is the shared pipeline; `channel.json` holds the schedule, accent colour and labels.
- `reference/ep01-astronaut/` is a code reference from the sister channel Ten Levels Up, not a video for this channel.
- Generated files go in `episodes/*/build/` (git-ignored). Never commit video, audio or model files to `main`.
- The `media` branch holds only the latest video and is force-pushed by `engine/publish.py`. Make.com reads it.
- Never put passwords, API keys or tokens in this public repo.
