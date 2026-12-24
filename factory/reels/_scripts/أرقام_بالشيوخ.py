# -*- coding: utf-8 -*-
"""حلقات «أرقام من القرآن» بشيوخ تانيين للتطبيق — اقرأ (٢٢ ديسمبر ٢٠٢٦، طلب رامي).
نفس قالب الأنيميشن وأصوات الحركة، والتلاوة بس هي اللي بتتغير (نفس مصادر «رسومات من القرآن»):
  2 = عبد الباسط  (verses.quran.com/AbdulBaset/Murattal)
  9 = المنشاوي    (verses.quran.com/Minshawi/Murattal)
  6 = الحصري      (mirrors.quranicaudio.com/everyayah/Husary_64kbps)
الكلمات بتنوّر بالتوالي على طول تلاوة كل شيخ، يعني الفيديو بياخد طول تلاوته هو (مفيش تسريع ولا تبطيء).
الناتج: store\\reels\\<الموضوع>\\<الموضوع>-أنيميشن-ar-r<رقم>.mp4  (الأصلي من غير أصوات في _قبل-الأصوات)
الاستخدام:
  python أرقام_بالشيوخ.py sabr 2        حلقة واحدة بشيخ واحد (تجربة)
  python أرقام_بالشيوخ.py all           كل الحلقات بالـ 4 شيوخ (العفاسي كمان). اللي اترندر بعد آخر تعديل في القالب بيتساب،
                                        والقديم بيتنسخ في <الموضوع>\\_قبل-<تاريخ>
"""
import importlib.util, json, os, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parent                                            # store\reels
HF_BIN = R / "_hf" / "node_modules" / "hyperframes" / "bin" / "hyperframes.mjs"
spec = importlib.util.spec_from_file_location("base", HERE / "بناء_الريل.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

URL = {"2": "https://verses.quran.com/AbdulBaset/Murattal/mp3/{}",
       "9": "https://verses.quran.com/Minshawi/Murattal/mp3/{}",
       "6": "https://mirrors.quranicaudio.com/everyayah/Husary_64kbps/{}"}
TEMPLATE = HERE / "بناء_ريل_أنيميشن.py"
NAME = {"7": "العفاسي", "2": "عبد الباسط", "9": "المنشاوي", "6": "الحصري"}


def log(m):
    print(time.strftime("%H:%M:%S"), m, flush=True)
    with open(R / "_hf" / "أرقام_بالشيوخ.log", "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + m + "\n")


def ffprobe():
    p = shutil.which("ffprobe")
    if p:
        return p
    d = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for f in d.glob("Gyan.FFmpeg*/**/bin/ffprobe.exe"):
        return str(f)
    raise SystemExit("❌ ffprobe مش موجود")


def audio(r, mp3):
    """تلاوة الآية بصوت الشيخ + مدتها في _data/audio/r<رقم>/durations.json"""
    d = R / "_data" / "audio" / f"r{r}"
    d.mkdir(parents=True, exist_ok=True)
    a = d / mp3
    if not a.exists() or a.stat().st_size < 5000:
        # ٢٤ ديسمبر: الموقع ساعات بيقطع في الملفات الكبيرة — 4 محاولات، والملف مايتكتبش غير لما يوصل كامل
        for n in range(4):
            try:
                req = urllib.request.Request(URL[r].format(mp3), headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=180) as resp:
                    data = resp.read()
                a.write_bytes(data)
                break
            except Exception as e:
                log(f"   ⏳ تحميل التلاوة قطع (محاولة {n + 1} من 4): {e}")
                if n == 3:
                    raise
                time.sleep(15)
    dur = float(subprocess.check_output([ffprobe(), "-v", "error", "-show_entries", "format=duration",
                                         "-of", "default=nw=1:nk=1", str(a)], text=True).strip())
    j = d / "durations.json"
    dd = json.loads(j.read_text(encoding="utf-8")) if j.exists() else {}
    dd[mp3] = round(dur, 2)
    j.write_text(json.dumps(dd, ensure_ascii=False, indent=1), encoding="utf-8")
    return dur


def one(slug, r):
    topic, key, mp3 = base.TOPICS[slug]
    folder = R / topic
    suf = "" if r == "7" else f"-r{r}"
    out = folder / f"{topic}-أنيميشن-ar{suf}.mp4"
    fresh = max(TEMPLATE.stat().st_mtime, (HERE / "أصوات_الحركة.py").stat().st_mtime)
    if out.exists() and out.stat().st_size > 100000 and out.stat().st_mtime > fresh:
        log(f"⏭️ {topic} — {NAME[r]}: موجودة قبل كده")
        return True
    if not (folder / "numbers.json").exists():
        log(f"⏭️ {topic}: مفيش numbers.json")
        return True
    if r == "7":
        dur = json.loads((R / "_data" / "audio" / "durations.json").read_text(encoding="utf-8"))[mp3]
    else:
        dur = audio(r, mp3)
    log(f"🎙️ {topic} — {NAME[r]}: التلاوة {dur:.2f} ثانية")
    env = dict(os.environ, IQRA_RECITER="" if r == "7" else r, PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, str(HERE / "بناء_ريل_أنيميشن.py"), slug, "ar"], cwd=R / "_hf",
                       env=env, capture_output=True, text=True, encoding="utf-8")
    if p.returncode:
        log(f"❌ {topic} — {NAME[r]}: البناء فشل {p.stderr[-300:]}")
        return False
    bk = folder / "_قبل-الأصوات"
    bk.mkdir(exist_ok=True)
    raw = bk / out.name
    if out.exists():                                        # القديم يتحفظ قبل ما يتكتب فوقه
        old = folder / ("_قبل-" + time.strftime("%Y%m%d"))
        old.mkdir(exist_ok=True)
        if not (old / out.name).exists():
            shutil.copy2(out, old / out.name)
    if raw.exists():
        raw.replace(raw.with_suffix(".old.mp4"))            # علشان رندر فاشل مايتحسبش ناجح بالملف القديم
    proj = R / "_hf" / f"{slug}-anim-ar{suf}"
    with open(R / "_hf" / f"{slug}-anim-ar{suf}.log", "w", encoding="utf-8") as lf:
        subprocess.run(["node", str(HF_BIN), "render", "-o", str(raw)], cwd=proj, stdout=lf, stderr=subprocess.STDOUT,
                       env=dict(os.environ, HYPERFRAMES_RENDER_DETACHED="1"))   # ٢٤ ديسمبر: من غيره بيلغي نفسه (render_cancelled_parent_exited)
    if not raw.exists() or raw.stat().st_size < 100000:
        log(f"❌ {topic} — {NAME[r]}: الرندر فشل — شوف _hf\\{proj.name}.log")
        return False
    s = subprocess.run([sys.executable, str(HERE / "أصوات_الحركة.py"), str(raw), str(folder / "numbers.json"), str(out),
                        "letters" if slug == "letters" else "words", str(R / "_data" / "sfx" / "whoosh.wav")],
                       capture_output=True, text=True, encoding="utf-8")
    if s.returncode:
        shutil.copy2(raw, out)
        log(f"⚠️ {topic} — {NAME[r]}: أصوات الحركة فشلت، اتحفظ من غيرها")
    log(f"✅ {topic} — {NAME[r]}: {out.name}")
    return True


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    which = args[0] if args else "all"
    rs = [a for a in args[1:] if a in NAME] or list(NAME)
    slugs = list(base.TOPICS) if which == "all" else [which]
    bad = 0
    for slug in slugs:
        for r in rs:
            try:
                bad += not one(slug, r)
            except Exception as e:
                bad += 1
                log(f"❌ {slug} — {NAME[r]}: {e}")
    log("خلصت" + (f" — فيه {bad} فشلت" if bad else " ✅"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
