# -*- coding: utf-8 -*-
"""الريل اليومي من السحابة (٢٤ ديسمبر ٢٠٢٦). Claude بيكتب factory/jobs/YYYY-MM-DD.json، والمصنع بيعمل الباقي.

القاعدة الأساسية: **النص الديني مابيجيش من Claude**. المصنع بيجيبه بنفسه من المصدر (Quran.com / حصن المسلم / HadeethEnc)،
وأي كلام مشكول في الهوك أو الكابشن لازم يبقى جزء بالحرف من نص المصدر، وإلا الريل بيقف ومابيتنشرش. الشكل في DAILY.md.
"""
import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

F = Path(__file__).resolve().parent
ROOT, STORE = F.parent, F / "store"
SOCIAL, JOBS, HIST = STORE / "social", F / "jobs", F / "history.json"
BOX = ROOT / "outbox"
RECITER = {7: "مشاري العفاسي", 2: "عبد الباسط عبد الصمد", 9: "محمد صديق المنشاوي", 6: "محمود خليل الحصري",
           4: "أبو بكر الشاطري", 11: "محمد الطبلاوي", 3: "عبد الرحمن السديس"}
BY_DAY = {5: 7, 6: 2, 0: 9, 1: 6, 2: 4, 3: 11, 4: 3}               # السبت العفاسي … الجمعة السديس
LINK = "https://iqra-beta.vercel.app/links"
BANNED = ["تطبيق أطفال", "مصمّم للأطفال", "مصمم للأطفال", "للأطفال", "اكتب اقرأ", "إعجاز", "صدفة؟", "شيفرة"]
HARAKAT = "\u064B-\u0652\u0670\u06E1\u0653-\u0655"
MARKS = re.compile("[\u06D6-\u06DC\u06DE-\u06E0\u06E2-\u06E4\u06E7-\u06ED\u0640\u200c-\u200f]")
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


class Reject(Exception):
    """الشغلانة فيها غلط لازم Claude يصلّحه (مش عطل نت)."""


def get(url, raw=False, least=0):
    for n in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if len(data) < least:
                raise RuntimeError(f"ملف ناقص ({len(data)} بايت)")
            return data if raw else json.loads(data.decode("utf-8-sig"), strict=False)
        except Exception as e:
            if n == 3:
                raise RuntimeError(f"{url}: {e}") from None
            time.sleep(12)


def norm(t):
    """للمقارنة بس: ترتيب التشكيل الموحد (الشدة قبل/بعد الفتحة نفس الحرف) + من غير علامات الوقف والتطويل. مفيش حرف ولا حركة بتتشال."""
    return re.sub(r"\s+", " ", MARKS.sub("", unicodedata.normalize("NFC", t.replace("\u00A0", " ")))).strip()


def exact(text, part):
    """نفس الجزء بالحرف من نص المصدر (كلمات كاملة)، أو None."""
    w, k = text.split(), norm(part).split()
    for i in range(len(w)):
        for j in range(i + 1, len(w) + 1):
            n = norm(" ".join(w[i:j])).split()
            if n == k:
                return " ".join(w[i:j])
            if len(n) > len(k):
                break
    return None


def quran_file():
    """نص المصحف الكامل للعدّ: بينزل من Quran.com وقت التشغيل ومابيتخزنش في الريبو (شروط Quran Foundation تمنع نشره في ريبو مفتوح)."""
    p = F / "reels" / "_data" / "quran_uthmani_qurancom.json"
    if not p.exists():
        vs = get("https://api.quran.com/api/v4/quran/verses/uthmani")["verses"]
        if len(vs) != 6236:
            raise RuntimeError(f"نص القرآن ناقص: {len(vs)} آية")
        p.write_text(json.dumps({"verses": [{"verse_key": v["verse_key"], "text_uthmani": v["text_uthmani"]} for v in vs]}, ensure_ascii=False), encoding="utf-8")
    return p


def surahs():
    src = (F / "data" / "surahList.js").read_text(encoding="utf-8")
    return {int(i): n for i, n in re.findall(r'\{\s*id:\s*(\d+),\s*name:\s*t\("([^"]+)"\)', src)}


def verse_audio(key, rid):
    r = get(f"https://api.quran.com/api/v4/recitations/{rid}/by_ayah/{key}?fields=segments")["audio_files"][0]
    if r["verse_key"] != key:
        raise RuntimeError(f"Quran.com رجّع {r['verse_key']} بدل {key}")
    u = r["url"]
    u = "https:" + u if u.startswith("//") else u if u.startswith("http") else "https://verses.quran.com/" + u
    return u, [[int(s[2]), int(s[3])] for s in r.get("segments") or []]


def save_audio(url, name):
    d = SOCIAL / "audio"
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_bytes(get(url, raw=True, least=3000))
    return name


def source(job, rid):
    """نص المصدر + المرجع + الصوت. بيرجّع dict."""
    s = job["source"]
    kind = s["type"]
    if kind == "quran":
        keys = s["key"] if isinstance(s["key"], list) else [s["key"]]
        names, parts, texts, trans = surahs(), [], [], []
        for k in keys:
            v = get(f"https://api.quran.com/api/v4/verses/by_key/{k}?fields=text_uthmani&translations=20")["verse"]
            if v["verse_key"] != k:
                raise RuntimeError("Quran.com رجّع آية تانية")
            url, seg = verse_audio(k, rid)
            a, b = map(int, k.split(":"))
            parts.append({"text": v["text_uthmani"], "seg": seg, "audio": save_audio(url, f"Q{rid}-{a:03d}{b:03d}.mp3")})
            texts.append(v["text_uthmani"])
            trans.append(re.sub(r"<sup.*?</sup>|<[^>]+>", "", v["translations"][0]["text"]) if v.get("translations") else "")
        su = int(keys[0].split(":")[0])
        ay = [int(k.split(":")[1]) for k in keys]
        num = (str(ay[0]) if len(ay) == 1 else f"{ay[0]}-{ay[-1]}").translate(AR)
        return {"text": " ".join(texts), "ref": f"﴿ {names[su]} : {num} ﴾", "cap_ref": f"[{names[su]} {num}]", "trans": " ".join(trans),
                "parts": parts, "audio": [p["audio"] for p in parts], "id": "quran:" + ",".join(keys), "surah": su, "ayah": ay[0],
                "credit": f"بصوت الشيخ {RECITER[rid]} · النص والتلاوة: Quran Foundation (Quran.com)"}
    if kind == "hisn":
        data = get(f"https://www.hisnmuslim.com/api/ar/{int(s['chapter'])}.json")
        title, items = next(iter(data.items()))
        it = next((x for x in items if int(x["ID"]) == int(s["id"])), None)
        if not it:
            raise Reject(f"الذكر {s['id']} مش في باب {s['chapter']} ({title}). الموجود: {[x['ID'] for x in items]}")
        full = re.sub(r"\(\(|\)\)", "", it["ARABIC_TEXT"]).strip().rstrip(".").strip()
        text = cut(full, s.get("part"))
        return {"text": text, "full": full, "ref": f"«حصن المسلم» — {title.strip()}", "cap_ref": f"[حصن المسلم — {title.strip()}]",
                "audio": [save_audio(it["AUDIO"].replace("http://", "https://"), f"Hisn-{it['ID']}.mp3")], "id": f"hisn:{it['ID']}",
                "credit": f"المصدر: حصن المسلم — {title.strip()}"}
    first = s.get("audio_key") or "96:1"
    url, _ = verse_audio(first, rid)
    aud = [save_audio(url, f"Q{rid}-{first.replace(':', '-')}.mp3")]
    if kind == "hadith":
        h = get(f"https://hadeethenc.com/api/v1/hadeeths/one/?language=ar&id={int(s['id'])}")
        if not re.search("صحيح|حسن", h.get("grade", "")) or "ضعيف" in h.get("grade", ""):
            raise Reject(f"درجة الحديث «{h.get('grade')}» — صحيح أو حسن بس")
        m = re.search(r"«(.+?)»", h["hadeeth"], re.S)
        full = m.group(1).strip() if m else h["hadeeth"].strip()
        return {"text": cut(full, s.get("part")), "full": full, "ref": f"{h['attribution'].strip()} — {h['grade'].strip()}",
                "cap_ref": f"[{h['attribution'].strip()} — {h['grade'].strip()}]", "audio": aud, "id": f"hadith:{h['id']}",
                "credit": f"المصدر: HadeethEnc · تلاوة الشيخ {RECITER[rid]}: Quran Foundation (Quran.com)"}
    if kind == "none":                                            # ميزة في التطبيق أو «احفظ معانا»: مفيش نص ديني
        t = job["spec"].get("text", "").strip()
        if not t or re.search("[﴿﴾]", t) or len(re.findall(f"[{HARAKAT}]", t)) > 4:
            raise Reject("source=none: النص لازم يبقى كلام عادي من غير آية ولا دعاء ولا تشكيل")
        return {"text": t, "ref": job["spec"].get("ref", ""), "cap_ref": "", "audio": aud, "id": f"none:{t[:60]}",
                "credit": f"تلاوة الشيخ {RECITER[rid]}: Quran Foundation (Quran.com)"}
    raise Reject(f"نوع مصدر مش معروف: {kind}")


def cut(full, part):
    if not part:
        if len(full.split()) > 40:
            raise Reject(f"النص {len(full.split())} كلمة — حدد source.part (جزء كامل المعنى ≤ 40 كلمة، بالحرف من المصدر). المصدر: {full}")
        return full
    if norm(part) not in norm(full):
        raise Reject(f"source.part مش جزء بالحرف من المصدر. المصدر: {full}")
    return part.strip()


def check(job, src, caps, day):
    """المراجع: بالكود، مش بالنظر."""
    bad = []
    base = norm(src.get("full", "") + " " + src["text"])
    texts = {"title": job["spec"].get("title", ""), "keyword": job["spec"].get("keyword", ""),
             **{f"hook{i + 1}": h for i, h in enumerate(job["spec"].get("hook") or [])}, **caps}
    if src["id"].startswith("none"):
        texts["ref"] = src["ref"]
    for name, t in texts.items():
        for w in BANNED:
            if w in t:
                bad.append(f"{name}: كلمة ممنوعة «{w}»")
        quotes = re.findall(r"«([^»]+)»|﴿([^﴾]+)﴾", t)
        rest = re.sub(r"«[^»]+»|﴿[^﴾]+﴾", " ", t)
        if name == "keyword" and t:
            quotes, rest = [(t, "")], ""
        for q in (a or b for a, b in quotes):
            if len(re.findall(f"[{HARAKAT}]", q)) >= 3 and norm(q.strip(" .…،")) not in base:
                bad.append(f"{name}: النص المشكول «{q}» مش بالحرف من المصدر")
        for word in rest.split():
            if len(re.findall(f"[{HARAKAT}]", word)) >= 3 and norm(word.strip(".…،:")) not in base:
                bad.append(f"{name}: كلمة مشكولة بره علامات التنصيص «{word}»")
                break
    kw = job["spec"].get("keyword")
    if kw:
        job["spec"]["keyword"] = exact(src["text"], kw)
        if not job["spec"]["keyword"]:
            bad.append("keyword لازم يكون كلمات كاملة بالحرف من نص الآية")
    if job.get("mode") != "quiz" and not job["spec"].get("hook"):
        bad.append("مفيش هوك")
    if LINK not in caps["fb"]:
        bad.append(f"كابشن فيسبوك من غير اللينك {LINK}")
    if "الرابط في البايو" not in caps["ig"] or "http" in caps["ig"]:
        bad.append("كابشن إنستجرام لازم فيه «الرابط في البايو» ومن غير لينكات")
    if len(caps["fb"]) < 80 or len(caps["ig"]) < 80 or len(caps["ig"]) > 2100:
        bad.append("طول الكابشن مش مظبوط")
    if not 5 <= len(caps["youtube"]) <= 90:
        bad.append("عنوان يوتيوب لازم 5–90 حرف")
    if job.get("mode") == "quiz" and any(x in "".join(caps.values()) + " ".join(texts.values()) for x in [f"سورة {surahs()[src['surah']]}"]):
        bad.append("الكابشن فيه إجابة الاختبار")
    hook = " ".join(job["spec"].get("hook") or [])
    for h in json.loads(HIST.read_text(encoding="utf-8")):
        if h.get("date") == day:
            continue
        age = (dt.date.fromisoformat(day) - dt.date.fromisoformat(h["date"])).days
        if src["id"] == h.get("id") and 0 <= age < 90:
            bad.append(f"المصدر ده نزل يوم {h['date']} — اختار غيره")
        if hook and hook == " ".join(h.get("hook") or []):
            bad.append(f"نفس الهوك نزل يوم {h['date']}")
    if bad:
        raise Reject(" | ".join(bad))


def make(day, log):
    job = json.loads((JOBS / f"{day}.json").read_text(encoding="utf-8"))
    if job.get("date") != day:
        raise Reject("date جوه الملف غير اسم الملف")
    rid = int(job.get("reciter") or BY_DAY[dt.date.fromisoformat(day).weekday()])
    mode, preview = job.get("mode", "post"), bool(job.get("preview"))
    if mode not in ("post", "quiz") or rid not in RECITER:
        raise Reject("mode لازم post أو quiz، والشيخ من القايمة")
    src = source(job, rid)
    if mode == "quiz" and not src["id"].startswith("quran"):
        raise Reject("الاختبار لازم آية")
    fill = lambda t: (t or "").replace("{TEXT}", src["text"]).replace("{REF}", src["cap_ref"]).replace("{TRANS}", src.get("trans", "")).replace("{CREDIT}", src["credit"])
    caps = {k: fill(job["captions"].get(k, "")) for k in ("fb", "ig", "youtube", "tiktok", "whatsapp", "groups")}
    check(job, src, caps, day)
    log(f"   ✅ المراجع: النص من المصدر ({src['id']})، والهوك والكابشن مطابقين")

    SOCIAL.mkdir(parents=True, exist_ok=True)
    spec = {"date": day, "theme": "brand", "kind": "quran" if src["id"].startswith("quran") else "text", "reel": True,
            **{k: v for k, v in job["spec"].items() if k in ("title", "hook", "keyword", "theme")},
            "text": src["text"], "ref": src["ref"], "audio": src["audio"]}
    if src.get("trans"):
        spec.update(trans=src["trans"], trans_src="Saheeh International · Quran.com")
    if mode == "quiz":
        spec.update(surah=src["surah"], ayah=src["ayah"])
    if src.get("parts"):
        spec["parts"] = src["parts"]
    sp = SOCIAL / f"{day}-spec.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")

    def run(script):
        r = subprocess.run([sys.executable, str(STORE / script), str(sp)], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            raise RuntimeError(f"{script}: {(r.stdout + r.stderr)[-500:]}")
        return json.loads(r.stdout.strip().splitlines()[-1])

    if mode == "quiz":
        out = run("make_quiz.py")
        silent = not out["reel_audio"]
    else:
        out = run("make_post.py")
        silent = not out["reel_audio"]
        if src.get("parts"):
            try:
                run("make_glow.py")
                log("   ✨ الكلمة بتنوّر مع الشيخ")
            except RuntimeError as e:                              # عدد الكلمات مش مطابق للتوقيت: الريل العادي يكفي
                log(f"   ⚠️ من غير تنوير الكلمات: {str(e)[-160:]}")
    reel = SOCIAL / f"{day}-reel.mp4"
    if silent:
        raise RuntimeError("الريل طلع من غير صوت")
    if not reel.exists() or reel.stat().st_size < 100000:
        raise RuntimeError("الريل ماطلعش")

    if preview:                                                   # تجربة: للمشاهدة بس، مابتتنشرش
        (F / "preview").mkdir(exist_ok=True)
        shutil.copy2(reel, F / "preview" / reel.name)
        shutil.copy2(SOCIAL / f"{day}.jpg", F / "preview" / f"{day}.jpg")
        log(f"   👀 تجربة بس: factory/preview/{reel.name}")
        return
    for f in (reel, SOCIAL / f"{day}.jpg", SOCIAL / f"{day}-story.jpg"):
        shutil.copy2(f, ROOT / "social" / f.name)
    rel = f"social\\{day}-reel.mp4"                               # نفس رقم اللاب، فلو الاتنين اشتغلوا ينزل واحد بس
    qid = hashlib.sha1(rel.lower().encode("utf-8")).hexdigest()[:12]
    cqf = BOX / "queue_cloud.json"
    cq = json.loads(cqf.read_text(encoding="utf-8")) if cqf.exists() else []
    title = caps["youtube"] + (" #Shorts" if "#shorts" not in caps["youtube"].lower() else "")
    shutil.copy2(reel, BOX / "files" / f"{qid}.mp4")
    item = {"id": qid, "kind": "daily", "day": day, "src": rel, "topic": f"ريل يومي {day}", "fb": caps["fb"], "ig": caps["ig"],
            "yt_title": title[:100], "safe": re.sub(r'[\\/:*?"<>|#\n\r]', "", caps["youtube"]).strip()[:60],
            "tt_note": f"📱 كابشن تيك توك (انسخه):\n{caps['tiktok'] or caps['ig']}\n\n────────\n💬 نص قناة الواتساب (انسخه):\n{caps['whatsapp'] or caps['fb']}"
                       f"\n\n────────\n👥 نص الجروبات:\n{caps['groups']}\n"}
    cqf.write_text(json.dumps([q for q in cq if q["id"] != qid] + [item], ensure_ascii=False, indent=1), encoding="utf-8")
    hist = [h for h in json.loads(HIST.read_text(encoding="utf-8")) if h.get("date") != day]
    hist.append({"date": day, "title": spec.get("title") or ("اختبر حفظك" if mode == "quiz" else ""), "hook": spec.get("hook"), "ref": src["ref"], "id": src["id"]})
    HIST.write_text(json.dumps(hist, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"   📦 في صندوق النشر: ينزل نشرة 6 يوم {day}")
