# -*- coding: utf-8 -*-
"""يرفع حلقات «أرقام من القرآن» لـ iqra-media علشان تظهر في التطبيق (قسم «أرقام من القرآن») من غير تحديث.

لكل موضوع في C:\\iqra\\store\\reels\\<الموضوع> فيه فيديو عربي + كابشن:
    C:\\iqra-media\\numbers\\<id>.mp4   (الأنيميشن لو موجود، وإلا العادي)
    C:\\iqra-media\\numbers\\<id>.jpg   (صورة من الثانية ٣ — بـ ffmpeg)
    C:\\iqra-media\\numbers\\index.json (الأحدث الأول: العنوان، وسطر العدّ، وسطر الآية — من ملف الكابشن نفسه، مش من الذاكرة)
٢٤ ديسمبر (4.32): كل حلقة بالشيوخ الأربعة (videos: {"7","2","9","6"}) — 720 عرض علشان الموبايل والريبو،
واسم الملف فيه بصمة الفيديو (<id>-r2-<بصمة>.mp4) علشان النسخة الجديدة توصل على طول ومايفضلش القديم في كاش jsDelivr.
بيتشغّل من cloud-outbox.cmd. مبيرفعش فيديو اتغيّرش.
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REELS = Path(__file__).resolve().parent.parent / "reels"
OUT = Path(__file__).resolve().parent.parent.parent / "numbers"
FFMPEG_DIRS = [Path(r"C:\Users\kalawy\AppData\Local\Microsoft\WinGet\Packages")]
HDR = re.compile(r"^\s*=+\s*1\)[^\n]*=+\s*$")
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    for d in FFMPEG_DIRS:
        for f in d.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"):
            return str(f)
    return None


def fb_section(text):
    lines, on = [], False
    for line in text.splitlines():
        if re.match(r"^\s*=+\s*\d+\)", line):
            if on:
                break
            on = bool(HDR.match(line))
            continue
        if on:
            lines.append(line)
    return "\n".join(lines).strip()


def ref_of(verse_line):
    """«﴿ ... ﴾ [المدثر ٧]» ← (اسم السورة، رقم الآية)"""
    m = re.search(r"\[([^\]\d٠-٩:]+):?\s*([\d٠-٩]+)\]", verse_line or "")   # «[المدثر ٧]» أو «[التوبة: 119]»
    return (m.group(1).strip(), int(m.group(2).translate(AR_DIGITS))) if m else (None, None)


def surah_numbers():
    """أرقام السور من قايمة التطبيق نفسها (src/data/surahList.js) — مش من الذاكرة."""
    src = (Path(__file__).resolve().parent / "surahList.js").read_text(encoding="utf-8")
    return {name.strip(): int(i) for i, name in re.findall(r'id:\s*(\d+),\s*name:\s*t\("([^"]+)"\)', src)}


RECITERS = {"7": "", "2": "-r2", "9": "-r9", "6": "-r6"}


def put(ff, src, stem):
    """نسخة التطبيق من الفيديو. بيرجّع اسم الملف، وبيشيل النسخ الأقدم لنفس الحلقة والشيخ."""
    ver = hashlib.sha1(src.read_bytes()).hexdigest()[:6]
    dst = OUT / f"{stem}-{ver}.mp4"
    if not dst.exists():
        tmp = OUT / "_tmp.mp4"
        ok = ff and subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(src), "-vf", "scale=720:-2", "-c:v", "libx264",
                                    "-crf", "23", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy",
                                    "-movflags", "+faststart", str(tmp)], check=False).returncode == 0
        if not ok:
            shutil.copy2(src, tmp)
        tmp.replace(dst)
        print(f"➕ {src.stem}")
    for old in list(OUT.glob(f"{stem}-??????.mp4")) + [OUT / f"{stem}.mp4"]:
        if old != dst and old.exists():
            old.unlink()
    return dst.name


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    ff = ffmpeg()
    nums = surah_numbers()
    items = []
    for d in sorted(p for p in REELS.iterdir() if p.is_dir() and not p.name.startswith("_")):
        name = d.name
        video = next((v for v in (d / f"{name}-أنيميشن-ar.mp4", d / f"{name}-ar.mp4") if v.exists()), None)
        caps = next((c for c in (d / f"{name}-أنيميشن-ar-captions.txt", d / f"{name}-ar-captions.txt") if c.exists()), None)
        if not video or not caps:
            continue
        fb = fb_section(caps.read_text(encoding="utf-8"))
        rows = [l.strip() for l in fb.splitlines() if l.strip()]
        if len(rows) < 2:
            continue
        summary, verse = rows[0], next((r for r in rows[1:] if r.startswith("﴿")), "")
        sname, ayah = ref_of(verse)
        iid = hashlib.sha1(name.encode("utf-8")).hexdigest()[:10]
        jpg = OUT / f"{iid}.jpg"
        videos = {"7": put(ff, video, iid)}
        for r, suf in RECITERS.items():
            v = d / f"{name}-أنيميشن-ar{suf}.mp4"
            if suf and v.exists():
                videos[r] = put(ff, v, iid + suf)
        if ff and not jpg.exists():
            subprocess.run([ff, "-y", "-loglevel", "error", "-ss", "3", "-i", str(video), "-frames:v", "1",
                            "-vf", "scale=480:-2", str(jpg)], check=False)
        items.append({"id": iid, "title": name, "summary": summary, "verse": verse, "surahName": sname,
                      "surah": nums.get(sname), "ayah": ayah,
                      "video": videos["7"], "videos": videos, "thumb": jpg.name if jpg.exists() else None,
                      "date": int(caps.stat().st_mtime)})
    items.sort(key=lambda x: -x["date"])
    (OUT / "index.json").write_text(json.dumps({"items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"🔢 أرقام من القرآن: {len(items)} حلقة في التطبيق")


if __name__ == "__main__":
    main()
