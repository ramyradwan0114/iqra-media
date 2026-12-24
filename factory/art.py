# -*- coding: utf-8 -*-
"""«رسومات من القرآن» من السحابة (٢٤ ديسمبر ٢٠٢٦). القواعد في ART.md.

Claude بيكتب factory/art/<name>.py (META + draw() + fx()). المصنع بيجيب نص الآية
وصوت وتوقيت الشيوخ الأربعة من Quran.com وقت التشغيل. مفيش نص ديني في ملف الرسمة.
  python art.py --local <name> --text "<نص الآية من رد Quran.com>"    مراجعة بالعين قبل الرفع: صورة + لقطات في factory/preview (من غير صوت ولا نت)
  من run.py: كل رسمة جديدة «ready» بتترندر وتدخل التطبيق وصندوق النشر.
"""
import datetime as dt
import hashlib
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

F = Path(__file__).resolve().parent
ROOT, STORE, PIECES_DIR = F.parent, F / "store", F / "art"
INDEX = ROOT / "art" / "index.json"
BOX = ROOT / "outbox"
RECITERS = ("7", "2", "9", "6")
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def mod(name, path, seed=None):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    if seed:
        m.__dict__.update({k: v for k, v in seed.__dict__.items() if not k.startswith("__")})
    spec.loader.exec_module(m)
    return m


SOCIAL_ORDER = ("6", "9", "2")      # اللي بينزل على الصفحات بالدور: الحصري، المنشاوي، عبد الباسط (العفاسي في التطبيق بس)
TEXT = [None]                        # --local: النص من WebFetch


def quran(key, D):
    if TEXT[0]:
        return TEXT[0]
    v = D.get(f"https://api.quran.com/api/v4/verses/by_key/{key}?fields=text_uthmani")["verse"]
    if v["verse_key"] != key:
        raise RuntimeError("Quran.com رجّع آية تانية")
    return v["text_uthmani"]


def index():
    j = json.loads(INDEX.read_text(encoding="utf-8"))
    return j if isinstance(j, list) else j["items"]


def prepare(name, D, Reject):
    sys.path.insert(0, str(STORE))
    import make_art as MA                                     # لازم بالاسم ده علشان multiprocessing
    piece = mod(f"piece_{name}", PIECES_DIR / f"{name}.py", seed=MA)
    M = piece.META
    if not re.fullmatch(r"[a-z][a-z0-9]{2,15}", name):
        raise Reject("اسم الرسمة حروف إنجليزي صغيرة وأرقام بس")
    if not re.fullmatch(r"\d{1,3}:\d{1,3}", M["key"]):
        raise Reject("META.key لازم سورة:آية")
    text = " ".join(quran(M["key"], D).replace("\ufeff", "").split())
    s, a = map(int, M["key"].split(":"))
    if any(x["id"] == name or (x["surah"], x["ayah"]) == (s, a) for x in index() if x["id"] != name or not M.get("redo")):
        raise Reject("الرسمة أو الآية دي موجودة في التطبيق قبل كده")
    words = MA.ayah_words({"text": text})
    if len(words) > 25:
        raise Reject(f"الآية {len(words)} كلمة — الحد 25")
    strokes = piece.draw()
    if len(strokes) < 25 or any("t0" not in x for x in strokes):
        raise Reject(f"الرسمة بسيطة زيادة أو فيها خط من غير توقيت seq/together ({len(strokes)} عنصر)")
    n = len(index()) + 1
    first = " ".join(words[: int(M.get("open_words", 2))]).split("\u00A0")[0]
    P = {"n": n, "key": f"{s:03d}{a:03d}", "text": text, "open": first + "…", "ref": f"﴿ {D.surahs()[s]} : {str(a).translate(AR)} ﴾",
         "seg": [[30 + i * 500, 480 + i * 500] for i in range(len(words))]}
    if M.get("style"):
        P["style"] = M["style"]
    MA.PIECES[name] = P
    MA.BUILD[name] = (piece.draw, piece.fx)
    MA.GLOWK[name] = float(M.get("glow", 0.4 if M.get("style") == "gold3d" else 0.85))
    return MA, M, P, words, s, a


def local(name, text):
    TEXT[0] = text
    D = mod("daily", F / "daily.py")
    MA, M, P, words, *_ = prepare(name, D, D.Reject)
    MA.build(name, test=False, rid=7)
    import subprocess
    (F / "preview").mkdir(exist_ok=True)
    shutil.copy2(Path(MA.OUT) / f"art-{name}.jpg", F / "preview" / f"art-{name}.jpg")
    sheet = F / "preview" / f"art-{name}-frames.jpg"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(Path(MA.OUT) / f"art-{name}-reel.mp4"), "-vf",
                    "select='eq(n\\,60)+eq(n\\,135)+eq(n\\,210)+eq(n\\,300)+eq(n\\,380)',scale=432:-2,tile=5x1", "-frames:v", "1", "-vsync", "0", str(sheet)], check=True)
    print(f"✅ شوف: {F / 'preview' / f'art-{name}.jpg'} و {sheet}")


def make(name, log):
    D = mod("daily", F / "daily.py")
    MA, M, P, words, s, a = prepare(name, D, D.Reject)
    key = M["key"]
    out = Path(MA.OUT)
    (out / "seg").mkdir(parents=True, exist_ok=True)
    videos = {}
    for r in RECITERS:
        url, seg = D.verse_audio(key, int(r))
        if len(seg) != len(words):
            log(f"   ⚠️ الشيخ {r}: توقيت {len(seg)} لـ {len(words)} كلمة — اتساب")
            continue
        D.save_audio(url, f"Alafasy-{P['key']}.mp3" if r == "7" else f"Q{r}-{P['key']}.mp3")
        if r == "7":
            MA.PIECES[name]["seg"] = seg
        else:
            (out / "seg" / f"{P['key']}-{r}.json").write_text(json.dumps({"seg": seg, "url": url}), encoding="utf-8")
        MA.build(name, rid=int(r))
        v = out / (f"art-{name}-reel.mp4" if r == "7" else f"art-{name}-r{r}-reel.mp4")
        if not v.exists() or v.stat().st_size < 100000:
            raise RuntimeError(f"الرندر فشل للشيخ {r}")
        videos[r] = v.name
    if "7" not in videos:
        raise RuntimeError("العفاسي ماطلعش")
    jpg = f"art-{name}.jpg"
    if M.get("preview"):                                       # تجربة: للمشاهدة بس
        (F / "preview").mkdir(exist_ok=True)
        for f in [*videos.values(), jpg]:
            shutil.copy2(out / f, F / "preview" / f)
        log(f"   👀 تجربة بس: {len(videos)} شيوخ في factory/preview")
        return
    for f in [*videos.values(), jpg]:
        shutil.copy2(out / f, ROOT / "art" / f)
    today = dt.datetime.now(ZoneInfo("Africa/Cairo")).date().isoformat()
    it = {"id": name, "title": M["title"], "icon": M["icon"], "surah": s, "ayah": a, "ref": P["ref"], "video": videos["7"],
          "thumb": jpg, "date": today, **({"style": M["style"]} if M.get("style") else {}), "videos": videos}
    INDEX.write_text(json.dumps([it] + [x for x in index() if x["id"] != name], ensure_ascii=False, indent=1), encoding="utf-8")

    sname, num = D.surahs()[s], str(a).translate(AR)
    order = SOCIAL_ORDER[P["n"] % 3:] + SOCIAL_ORDER[:P["n"] % 3] + ("7",)
    soc = next(r for r in order if r in videos)
    head = f"{P['open']} {M['icon']}\n﴿ {P['text']} ﴾ [{sname} {num}]\nرسومات من القرآن ({str(P['n']).translate(AR)})\n🎙️ بصوت الشيخ {D.RECITER[int(soc)]} · Quran Foundation (Quran.com)\n📤 ابعتها لحد محتاج يسمعها\n"
    tags = f"#قرآن #رسومات_من_القرآن #سورة_{sname.replace(' ', '_')} #تلاوة #اقرأ"
    fb = head + "مجاني ومن غير اشتراك ولا إعلانات 🤍\n📖 حمّل «اقرأ» مجانًا: https://iqra-beta.vercel.app/get?s=reel\n🔗 كل صفحاتنا: https://iqra-beta.vercel.app/links\n" + tags
    ig = head + "مجاني ومن غير اشتراك ولا إعلانات 🤍\nالرابط في البايو 📲\n" + tags
    rel = f"social\\art\\{videos['7']}"
    qid = hashlib.sha1(rel.lower().encode("utf-8")).hexdigest()[:12]
    shutil.copy2(out / videos[soc], BOX / "files" / f"{qid}.mp4")
    cqf = BOX / "queue_cloud.json"
    cq = json.loads(cqf.read_text(encoding="utf-8")) if cqf.exists() else []
    title = f"{M['title']} — {sname} {num} | رسومات من القرآن"
    cq = [q for q in cq if q["id"] != qid] + [{
        "id": qid, "kind": "art", "day": today, "src": rel, "topic": f"رسومات من القرآن: {M['title']}", "fb": fb, "ig": ig, "yt_title": f"{title} #Shorts"[:100],
        "safe": f"رسومات من القرآن - {M['title']}", "tt_note": f"📱 كابشن تيك توك (انسخه):\n{ig}\n\n────────\n💬 نص قناة الواتساب (انسخه):\n{fb}\n"}]
    cqf.write_text(json.dumps(cq, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"   📱 في التطبيق بـ {len(videos)} شيوخ، و📦 في صندوق النشر بصوت {D.RECITER[int(soc)]}")


if __name__ == "__main__":
    if "--text" not in sys.argv:
        sys.exit('محتاج نص الآية من رد Quran.com:  python3 art.py --local <name> --text "<text_uthmani>"')
    local(sys.argv[sys.argv.index("--local") + 1], sys.argv[sys.argv.index("--text") + 1])
