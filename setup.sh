#!/usr/bin/env bash
# One-time setup for a fresh session: Python packages, Kokoro voice model, fonts, ffmpeg check.
# Safe to run again; skips what is already there.
set -euo pipefail
cd "$(dirname "$0")"

echo "== Python packages"
python3 -m pip install -q --break-system-packages \
  "skia-python==144.1" "kokoro-onnx==0.6.1" "soundfile>=0.12" "scipy>=1.11" "numpy>=1.26" "pillow>=10" 2>&1 | tail -2 || true
python3 -c "import skia, kokoro_onnx, soundfile, scipy, numpy, PIL; print('packages ok')"

echo "== Voice model"
MODELS="${TLU_MODELS:-$HOME/.cache/tlu-models}"
mkdir -p "$MODELS"
BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  if [ ! -s "$MODELS/$f" ]; then
    echo "downloading $f"
    curl -fL --retry 3 -o "$MODELS/$f.part" "$BASE/$f" && mv "$MODELS/$f.part" "$MODELS/$f"
  fi
done
ls -la "$MODELS"

echo "== Fonts"
mkdir -p fonts
need() { fc-list | grep -qi "$1" ; }
GF=https://raw.githubusercontent.com/google/fonts/main/ofl
if ! need "Anton"; then [ -s fonts/Anton-Regular.ttf ] || curl -fsL -o fonts/Anton-Regular.ttf "$GF/anton/Anton-Regular.ttf"; fi
for w in Black ExtraBold Bold Regular; do
  if ! fc-list | grep -qi "FiraSans-$w"; then [ -s "fonts/FiraSans-$w.ttf" ] || curl -fsL -o "fonts/FiraSans-$w.ttf" "$GF/firasans/FiraSans-$w.ttf"; fi
done
if ! need "DejaVuSans-Bold"; then [ -s fonts/DejaVuSans-Bold.ttf ] || curl -fsL -o fonts/DejaVuSans-Bold.ttf "https://raw.githubusercontent.com/dejavu-fonts/dejavu-fonts/master/ttf/DejaVuSans-Bold.ttf" || true; fi
python3 -c "import sys; sys.path.insert(0,'engine'); import engine; print('fonts ok')"

echo "== ffmpeg"
ffmpeg -hide_banner -version | head -1
echo "SETUP OK"
