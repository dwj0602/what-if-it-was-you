"""Make ~1024px JPEG (quality 75) inspection copies of QA images, so reading them costs far fewer tokens.

Usage: python3 engine/qa_copies.py IMAGE [IMAGE ...]
Each copy goes in the episode's build/qa/ folder (next to the image if it is not under a build/ folder) and its path
is printed. Read the printed copies for visual QA instead of the full-size images. Every check still happens.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gemini_client  # noqa: E402  (stdlib only; inspection_copy uses Pillow)


def qa_dir_for(path):
    parts = os.path.abspath(path).split(os.sep)
    if 'build' in parts:
        i = len(parts) - 1 - parts[::-1].index('build')
        return os.sep.join(parts[:i + 1] + ['qa'])
    return None


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        print(gemini_client.inspection_copy(p, qa_dir_for(p)))
