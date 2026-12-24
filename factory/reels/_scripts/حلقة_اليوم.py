# -*- coding: utf-8 -*-
"""حلقة اليوم — «أرقام من القرآن» بالأنيميشن كل يوم، أوتوماتيك على جهاز رامي من غير Claude (16/12/2026).
(كانت حلقة_الأسبوع.py — بقت يومي بطلب رامي.)

بتشتغل من مهمة ويندوز «Iqra - daily numbers reel» (1 الضهر، وتعيد كل ساعتين لحد 7):
  1) تاخد أول حلقة «جاية» من طابور_الحلقات.json
  2) تعدّ الجذر بنفس طريقة عدّ_القرآن (ونفس FALSE_POSITIVES) وتطابقه مع QUL — لو مطابقش متنشرش
  3) تتأكد إن الآية فيها كلمة من الجذر، وتضيف الموضوع (اضافة_موضوع.py: نسخ احتياطية + تلاوة)
  4) ترندر العربي بقالب الأنيميشن
  5) تكتب الكابشن جنب الفيديو (الصياغة المسموحة بس) + social\\YYYY-MM-DD-numbers.json
     ← مهمة «Iqra - publish numbers» بتنزّلها الساعة 9 بالليل (publish-reel.py --numbers).
الحلقات القديمة (ready: true) متعدّة ومترندرة قبل كده: بتتاخد زي ما هي من غير عدّ ولا رندر.
الاستخدام:  python حلقة_اليوم.py            (العادي)
            python حلقة_اليوم.py --check    (يوريك حلقة النهارده ويعدّها من غير رندر ولا نشر)
ولا نص ديني مكتوب هنا: الآيات من _data\\quran_uthmani_qurancom.json بس.
"""
import datetime as dt, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
R = Path(__file__).resolve().parent.parent                 # store\reels
SOCIAL = R.parent / "social"
QUEUE = R / "_data" / "طابور_الحلقات.json"
LOG = R / "_data" / "حلقة_اليوم.log"
LEDGER = SOCIAL / "published-ledger.json"
HF_BIN = R / "_hf" / "node_modules" / "hyperframes" / "bin" / "hyperframes.mjs"
LINK = "https://iqra-beta.vercel.app/get?s=numbers"


def log(msg):
    line = f"{dt.datetime.now():%Y-%m-%d %H:%M} {msg}"
    print(line)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def next_tuesday(today):
    days = (1 - today.weekday()) % 7 or 7                 # الثلاثاء = 1
    if today.weekday() == 1 and dt.datetime.now().hour < 14:
        days = 0                                         # لو النهارده التلات الصبح ولسه مانزلش
    return today + dt.timedelta(days=days)


def count(item):
    """نفس منطق عدّ_القرآن_دفعة2.py لموضوع واحد، وبيكتب <الموضوع>\\numbers.json."""
    cm = load(R / "_scripts" / "عدّ_القرآن_دفعة2.py")
    fp = dict(cm.FALSE_POSITIVES)
    fp.update(item.get("false_positives", {}))
    verses = json.loads(cm.DATA.read_text(encoding="utf-8"))["verses"]
    assert len(verses) == 6236, "نص القرآن ناقص"
    qul = {x["r"]: x for x in json.loads(cm.QUL.read_text(encoding="utf-8"))["roots"]}
    names = cm.surah_names()
    pat = cm.pattern(item["root"])
    hits, per_verse, skipped = 0, {}, []
    for v in verses:
        for w in v["text_uthmani"].split():
            k = cm.norm(w)
            if not pat.match(k):
                continue
            if k in fp:
                skipped.append({"verse": v["verse_key"], "word": w, "reason": fp[k]})
                continue
            hits += 1
            per_verse.setdefault(v["verse_key"], []).append(w)
    q = qul.get(item["root"], {})
    ok = hits == q.get("c") and len(per_verse) == q.get("nk")
    by_key = {v["verse_key"]: v for v in verses}
    vlist = [{"key": k, "surah": names.get(int(k.split(":")[0])), "ayah": int(k.split(":")[1]),
              "text_uthmani": by_key[k]["text_uthmani"], "matched_words": ws} for k, ws in per_verse.items()]
    out = {"topic": item["name"], "root": item["root"],
           "counts": {"words": hits, "verses": len(per_verse), "surahs": len({k.split(":")[0] for k in per_verse})},
           "tie_out_with_QUL": {"qul_words": q.get("c"), "qul_verses": q.get("nk"), "match": ok},
           "excluded_false_positives": skipped, "verses": vlist,
           "source": {"text": "Quran.com", "roots": "QUL roots.json (للمقارنة)", "generated": dt.date.today().isoformat()},
           "claims_policy": "أرقام ومواضع فقط. ممنوع إعجاز عددي أو شيفرة."}
    (R / item["name"]).mkdir(exist_ok=True)
    (R / item["name"] / "numbers.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out, ok


def captions(item, nums):
    ver = next(v for v in nums["verses"] if v["key"] == item["key"])
    if item["slug"] == "letters":
        a, b = nums["verses"][0], nums["verses"][1]
        body = (f"آية واحدة فيها الـ 28 حرف كلهم؟ 🤍\nفي القرآن كله آيتين بس: «{a['surah']} {a['ayah']}» و«{b['surah']} {b['ayah']}».\n"
                f"اسمع آية {ver['surah']} {ver['ayah']} بصوت الشيخ مشاري العفاسي، والحروف بتنوّر واحد واحد 👆")
    else:
        c = nums["counts"]
        body = (f"القرآن ذكر كلمات من جذر «{item['root'].replace(' ', '')}» {c['words']} مرة في {c['verses']} آية، في {c['surahs']} سورة 🤍\n"
                f"اسمع واحدة منها:\n\n﴿{ver['text_uthmani']}﴾ [{ver['surah']}: {ver['ayah']}]")
    tail = "\n\nمجاني بالكامل، من غير اشتراك ولا إعلانات 🤍\n📤 ابعتها لحد محتاج يسمعها\n"
    tags = "\n\nالمصدر: Quran.com · تلاوة مشاري العفاسي\n#اقرأ #القرآن_الكريم #أرقام_من_القرآن #تطبيق_اقرأ"
    fb = body + tail + f"📲 حمّل «اقرأ» مجانًا وتابعنا: {LINK}" + tags
    ig = body + tail + "الرابط في البايو 📲" + tags
    return (f"\n===== 1) كابشن فيسبوك (ريل) =====\n{fb}\n\n===== 2) كابشن إنستجرام (ريل) =====\n{ig}\n\n"
            f"===== 3) تيك توك / يوتيوب شورتس =====\nتيك توك: {body.splitlines()[0]}\nيوتيوب: أرقام من القرآن: {item['name']} | اقرأ\n\n"
            f"===== 7) التلاوة جوّه الريل =====\nمشاري العفاسي — {ver['surah']} {ver['ayah']}\n")


def published_before(video):
    if not LEDGER.exists():
        return False
    rows = json.loads(LEDGER.read_text(encoding="utf-8"))
    return any(str(r.get("file", "")).replace("/", "\\").endswith(video.name) for r in rows)


def save(queue):
    QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    check = "--check" in sys.argv
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    day = dt.date.today()
    n2 = "--n" in sys.argv and sys.argv[sys.argv.index("--n") + 1] == "2"   # الحلقة التانية يوم الاتنين
    mark = SOCIAL / f"{day}-numbers{'-2' if n2 else ''}.json"
    if n2 and not (SOCIAL / f"{day}-numbers.json").exists() and not check:
        log(f"الحلقة التانية {day}: مستنية الأولى تخلص الأول — هتتعاد بعد ساعتين")
        return
    if mark.exists() and not check:
        log(f"حلقة {day} جاهزة قبل كده ({json.loads(mark.read_text(encoding='utf-8'))['name']}) — مفيش حاجة")
        return
    for item in queue["episodes"]:
        if item.get("status") != "جاية":
            continue
        out = R / item["name"] / f"{item['name']}-أنيميشن-ar.mp4"
        log(f"الحلقة: {item['name']} ({item['key']}) ← خانة 9 بالليل {day}")
        if published_before(out):
            item["status"] = "اتنشرت قبل كده"; save(queue)
            log("   ↩ الفيديو ده اتنشر قبل كده — اللي بعدها"); continue
        # 1) العدّ والمطابقة (القديمة والحروف: numbers.json موجود ومراجَع)
        if item.get("ready") or item["slug"] == "letters":
            nums = json.loads((R / item["name"] / "numbers.json").read_text(encoding="utf-8"))
        else:
            nums, ok = count(item)
            c, t = nums["counts"], nums["tie_out_with_QUL"]
            log(f"   العدّ: {c['words']} كلمة / {c['verses']} آية / {c['surahs']} سورة | QUL {t['qul_words']}/{t['qul_verses']}")
            if not ok:
                item["status"] = "محتاج مراجعة"
                item["note"] = f"العدّ {c['words']}/{c['verses']} مش مطابق QUL {t['qul_words']}/{t['qul_verses']}"
                save(queue); log("   ❌ مش مطابق QUL — اتعلّمت «محتاج مراجعة» وهجرّب اللي بعدها"); continue
        if not any(v["key"] == item["key"] for v in nums["verses"]):
            item["status"] = "محتاج مراجعة"; item["note"] = "الآية المختارة مفيهاش الجذر"
            save(queue); log("   ❌ الآية المختارة مفيهاش الجذر"); continue
        if check:
            log("   فحص بس — مفيش رندر ولا نشر"); return
        ts = dt.datetime.now().strftime("%Y%m%d-%H%M")
        if not out.exists() or out.stat().st_size < 100000:
            # 2) إضافة الموضوع (نسخ احتياطية + تلاوة)
            for src in ("_scripts/بناء_الريل.py", "_data/translations.json", "_data/audio/durations.json"):
                p = R / src
                shutil.copy(p, p.with_name(f"{p.stem}.backup-{ts}{p.suffix}"))
            args = [sys.executable, str(R / "_scripts" / "اضافة_موضوع.py"), item["slug"], item["name"], item["key"]]
            if item["slug"] != "letters":
                args.append(item["root"].replace(" ", ""))
            r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
            log("   " + (r.stdout.strip().splitlines() or ["?"])[-1])
            if r.returncode:
                log("   ❌ الإضافة فشلت: " + r.stderr[-400:]); return
            # 3) الرندر (عربي بس)
            subprocess.run([sys.executable, str(R / "_scripts" / "بناء_ريل_أنيميشن.py"), item["slug"], "ar"],
                           cwd=R / "_hf", check=True, capture_output=True)
            with open(R / "_hf" / f"{item['slug']}-anim-ar.log", "w", encoding="utf-8") as lf:
                subprocess.run(["node", str(HF_BIN), "render", "-o", str(out)], cwd=R / "_hf" / f"{item['slug']}-anim-ar",
                               stdout=lf, stderr=subprocess.STDOUT,
                               env=dict(os.environ, HYPERFRAMES_RENDER_DETACHED="1"))   # ٢٤ ديسمبر: من غيره بيلغي نفسه (render_cancelled_parent_exited)
            if not out.exists() or out.stat().st_size < 100000:
                log(f"   ❌ الرندر فشل — شوف _hf\\{item['slug']}-anim-ar.log"); return
            # 3ب) ٢١ ديسمبر (رامي): أصوات حركة هادية لحد ما التلاوة تبدأ (أصوات_الحركة.py) — الأصلي في _قبل-الأصوات
            bk = out.parent / "_قبل-الأصوات"; bk.mkdir(exist_ok=True)
            shutil.copy2(out, bk / out.name)
            r = subprocess.run([sys.executable, str(R / "_scripts" / "أصوات_الحركة.py"), str(bk / out.name),
                                str(R / item["name"] / "numbers.json"), str(out),
                                "letters" if item["slug"] == "letters" else "words", str(R / "_data" / "sfx" / "whoosh.wav")],
                               capture_output=True, text=True, encoding="utf-8")
            log("   🔊 أصوات الحركة: " + ("✅" if r.returncode == 0 else "❌ " + r.stderr[-300:] + " (الفيديو من غير أصوات)"))
            if r.returncode:
                shutil.copy2(bk / out.name, out)
        else:
            log("   الفيديو مترندر قبل كده ✅")
        # 4) الكابشن جنب الفيديو + مؤشر النهارده لمهمة النشر
        out.with_name(out.stem + "-captions.txt").write_text(captions(item, nums), encoding="utf-8")
        mark.write_text(json.dumps({"name": item["name"], "key": item["key"], "made": ts,
                                    "file": str(out.relative_to(R.parent))}, ensure_ascii=False), encoding="utf-8")
        item["status"] = "اتعملت"; item["day"] = str(day)
        save(queue)
        left = sum(1 for x in queue["episodes"] if x.get("status") == "جاية")
        log(f"   ✅ جاهزة: {out.name} — هتتنشر 9 بالليل | فاضل في الطابور {left} حلقة")
        if left < 5:
            log("   ⚠️ الطابور قرّب يخلص — قول لـ Claude «زوّد طابور الحلقات»")
        # ٢٤ ديسمبر (4.32): باقي الشيوخ للتطبيق — بعد ما الحلقة نفسها تتسجّل، فلو وقعت النشر مايتأثرش
        r = subprocess.run([sys.executable, str(R / "_scripts" / "أرقام_بالشيوخ.py"), item["slug"], "2", "9", "6"],
                           cwd=R / "_hf", capture_output=True, text=True, encoding="utf-8")
        log("   🎙️ باقي الشيوخ: " + ("✅" if r.returncode == 0 else "❌ " + (r.stdout or r.stderr)[-300:]))
        return
    log("⚠️ الطابور فاضي — قول لـ Claude «زوّد طابور الحلقات»")


if __name__ == "__main__":
    main()
