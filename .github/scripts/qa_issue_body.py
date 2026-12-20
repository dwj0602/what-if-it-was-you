"""Write the body of the GitHub Issue opened when an automated build fails (called by build-video.yml).

Lists every failed Gemini visual-QA check from qa_report.json, so Claude or Daniel can review it. Nothing was published.
"""
import glob
import json
import os
import sys

run_url = os.environ.get('RUN_URL', '')
lines = ['The automated build stopped before publishing, so nothing went to the media branch or YouTube.', '']
if run_url:
    lines += ['Run log and QA images (artifact `visual-qa-*`): %s' % run_url, '']
reports = sorted(glob.glob('episodes/*/build/qa_report.json') + glob.glob('dogs/episodes/*/build/qa_report.json'),
                 key=os.path.getmtime)
if reports:
    rep = json.load(open(reports[-1]))
    lines.append('**%s**' % (rep.get('title') or rep.get('slug') or os.path.dirname(os.path.dirname(reports[-1]))))
    failed = [c for c in rep.get('checks', []) if c and not c.get('pass')]
    if failed:
        lines += ['', 'Failed visual QA checks:']
        for c in failed:
            lines.append('- `%s`: %s' % (c.get('label'), c.get('summary', '')))
            for iss in c.get('issues', [])[:6]:
                lines.append('  - %s' % iss)
else:
    lines.append('No QA report was written, so the failure came before visual QA (script, voice, scenes, render, '
                 'validate or publish). The run log has the error.')
lines += ['', 'Review the problem, fix it in the repo, then re-run the workflow (try `dry_run: true` first).']
sys.stdout.write('\n'.join(lines) + '\n')
