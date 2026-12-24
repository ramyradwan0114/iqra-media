# -*- coding: utf-8 -*-
"""يضيف موضوع جديد لريلز «أرقام من القرآن» (مكان اضافة_الفرح.py — لأي موضوع).
الاستخدام (من حلقة_جديدة.ps1 بعد النسخ الاحتياطية):
    python اضافة_موضوع.py <slug> <اسم الموضوع> <سورة:آية> [الجذر بالحروف المتصلة]
    مثال:  python اضافة_موضوع.py sidq الصدق 9:119 صدق
    مثال:  python اضافة_موضوع.py letters "كل الحروف" 48:29
محتاج قبلها: <اسم الموضوع>\\numbers.json (من عدّ_القرآن)، و _data\\ترجمات\\<سورة>_<آية>.json لو هنرندر لغات غير العربي.
آمن لو اتشغّل أكتر من مرة."""
import json, subprocess, sys, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parent.parent          # store\reels
slug, name, key = sys.argv[1], sys.argv[2], sys.argv[3]
root = sys.argv[4] if len(sys.argv) > 4 else None
s_, a_ = map(int, key.split(":"))
mp3 = f"{s_:03d}{a_:03d}.mp3"

assert (R / name / "numbers.json").exists(), f"مفيش {name}\\numbers.json — اعمل العدّ الأول"

# 1) سكريبت البناء
p = R / "_scripts" / "بناء_الريل.py"
t = p.read_text(encoding="utf-8")
if f'"{slug}":' not in t:
    anchor = "}\nROOT_AR = {"
    assert anchor in t, "شكل TOPICS في بناء_الريل.py اتغيّر — وقفت من غير ما أعدّل"
    t = t.replace(anchor, f'    "{slug}": ("{name}", "{key}", "{mp3}"),\n' + anchor, 1)
if root and f'"{name}": "{root}"' not in t:
    i = t.index("ROOT_AR = {"); j = t.index("}", i)
    t = t[:j] + f', "{name}": "{root}"' + t[j:]
p.write_text(t, encoding="utf-8")
print(f"1/3 بناء_الريل.py: {slug} موجود")

# 2) الترجمات (لو موجودة)
tf = R / "_data" / "ترجمات" / f"{s_}_{a_}.json"
if tf.exists():
    j = R / "_data" / "translations.json"
    d = json.loads(j.read_text(encoding="utf-8"))
    d["verses"][key] = json.loads(tf.read_text(encoding="utf-8"))
    j.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"2/3 الترجمات: {key} اتضافت")
else:
    print(f"2/3 مفيش ترجمات لـ {key} — العربي بس")

# 3) التلاوة (مشاري العفاسي — EveryAyah) + مدتها
a = R / "_data" / "audio" / mp3
if not a.exists() or a.stat().st_size < 10000:
    urllib.request.urlretrieve(f"https://everyayah.com/data/Alafasy_128kbps/{mp3}", a)
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                     "-of", "csv=p=0", str(a)]).decode().strip())
j = R / "_data" / "audio" / "durations.json"
dd = json.loads(j.read_text(encoding="utf-8"))
dd[mp3] = round(dur, 2)
j.write_text(json.dumps(dd, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"3/3 التلاوة: {dur:.2f} ثانية — جاهز للرندر")
