#!/usr/bin/env bash
# مصنع محتوى «اقرأ» على سيرفر GitHub — شغال واللاب مقفول. بينزّل الأدوات بس لو فيه شغل النهارده.
set -euo pipefail
cd "$(dirname "$0")"
python run.py --due || { echo "مفيش شغل دلوقتي"; exit 0; }
command -v ffmpeg >/dev/null || { sudo apt-get update -qq; sudo apt-get install -y -qq ffmpeg >/dev/null; }
pip install -q numpy
( cd reels/_hf && npm init -y >/dev/null && npm install --no-audit --no-fund --silent hyperframes@0.10.36 )
python run.py
