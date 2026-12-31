#!/usr/bin/env bash
# مصنع محتوى «اقرأ» على سيرفر GitHub — شغال واللاب مقفول. بينزّل الأدوات بس لو فيه شغل النهارده.
set -euo pipefail
cd "$(dirname "$0")"
python run.py --due || { echo "مفيش شغل دلوقتي"; exit 0; }
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg libfribidi0 libcairo2-dev pkg-config >/dev/null
pip install -q numpy pillow pycairo
if python characters.py --due; then                     # شخصيات من القرآن: رندر 3D بالمتصفح
  pip install -q scipy scikit-image playwright
  python -m playwright install --with-deps chromium >/dev/null
fi
if python run.py --numbers-due; then
  ( cd reels/_hf && npm init -y >/dev/null && npm install --no-audit --no-fund --silent hyperframes@0.10.36 )
fi
python run.py
