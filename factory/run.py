# -*- coding: utf-8 -*-
"""مصنع محتوى «اقرأ» (٢٤ ديسمبر ٢٠٢٦، رامي: «اللاب مايكنش ليه دور») — بيشتغل من .github/workflows/factory.yml.

كل أسبوع (من الاتنين): حلقتين «أرقام من القرآن» — واحدة الأربع وواحدة الأحد — من reels/_data/طابور_الحلقات.json:
  1) عدّ الجذر من نص Quran.com ومطابقته ببيانات QUL — لو مش مطابق الحلقة بتقف «محتاج مراجعة» ومابتتنشرش
  2) تلاوة + رندر بالشيوخ الأربعة + أصوات الحركة (نفس سكربتات اللاب بالظبط)
  3) شيخ بالدور (الحصري/المنشاوي/عبد الباسط) ← صندوق النشر (outbox/queue_cloud.json + outbox/files)، والأربعة ← التطبيق (numbers/index.json)
مفيش نص ديني مكتوب هنا: الآيات من _data/quran_uthmani_qurancom.json بس.
  python run.py --due    خروج 0 لو فيه شغل، 1 لو مفيش
  python run.py          يعمل الشغل
FORCE_NUMBERS=1 يعمل حلقة زيادة دلوقتي (زرار Run workflow).
"""
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

F = Path(__file__).resolve().parent
ROOT = F.parent
R = F / "reels"
BOX = ROOT / "outbox"
CQ, SENT, STATE = BOX / "queue_cloud.json", BOX / "sent.json", F / "state.json"
QUEUE = R / "_data" / "طابور_الحلقات.json"
NOW = dt.datetime.now(ZoneInfo("Africa/Cairo"))
TODAY = NOW.date().isoformat()
WEEK = "{0}-W{1:02d}".format(*NOW.isocalendar())       # الأسبوع بيبدأ الاتنين
START_WEEK = "2026-W53"                                # أول أسبوع للمصنع: الاتنين 28/12/2026
PER_WEEK = 2
NUMBERS_DAYS = {2: 1, 6: 2}                            # الأربع: لحد أول حلقة في الأسبوع، الأحد: التانية
PLATFORMS = ("facebook", "instagram", "youtube", "drive")


def load(p, d):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else d


def save(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def log(m):
    print(m, flush=True)
    with open(F / "log.txt", "a", encoding="utf-8") as f:
        f.write(f"{dt.datetime.now(ZoneInfo('Africa/Cairo')):%Y-%m-%d %H:%M} {m}\n")


def mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def due():
    force = os.environ.get("FORCE_NUMBERS", "").strip()
    if force.isdigit() and int(force):
        return min(int(force), 3)
    if WEEK < START_WEEK:
        return 0
    # رامي ٣١/١٢/٢٠٢٦: حلقة واحدة الأربع وواحدة الأحد (مش اتنين مع بعض)
    if NOW.weekday() not in NUMBERS_DAYS:
        return 0
    done = len(load(STATE, {}).get(WEEK, []))
    return min(1, max(0, NUMBERS_DAYS[NOW.weekday()] - done))


def fetch(url, dst, least=8000):
    for n in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if len(data) < least:
                raise RuntimeError(f"ملف ناقص ({len(data)} بايت)")
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
            return
        except Exception as e:
            log(f"   ⏳ تحميل {url} (محاولة {n + 1} من 4): {e}")
            if n == 3:
                raise
            time.sleep(15)


def sh(args, **k):
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", **k)
    if r.returncode:
        raise RuntimeError(((r.stdout or "") + (r.stderr or ""))[-900:])
    return r.stdout


def section(caps, n):
    m = re.search(rf"^=+ {n}\)[^\n]*=+\n(.*?)(?=^=+ \d\)|\Z)", caps, re.S | re.M)
    return m.group(1).strip() if m else ""


def episode(item, ep, nm):
    name, slug, key = item["name"], item["slug"], item["key"]
    folder = R / name
    if item.get("ready"):                                      # متعدّة ومتراجعة قبل كده
        nums = load(folder / "numbers.json", None)
    else:
        nums, ok = ep.count(item)
        c, t = nums["counts"], nums["tie_out_with_QUL"]
        log(f"   العدّ: {c['words']} كلمة / {c['verses']} آية / {c['surahs']} سورة | QUL {t['qul_words']}/{t['qul_verses']}")
        if not ok:
            item.update(status="محتاج مراجعة", note=f"العدّ {c['words']}/{c['verses']} مش مطابق QUL {t['qul_words']}/{t['qul_verses']}")
            return False
    if not any(v["key"] == key for v in nums["verses"]):
        item.update(status="محتاج مراجعة", note="الآية المختارة مفيهاش الجذر")
        return False
    s, a = map(int, key.split(":"))
    mp3 = f"{s:03d}{a:03d}.mp3"
    if not (R / "_data" / "audio" / mp3).exists():
        fetch(f"https://everyayah.com/data/Alafasy_128kbps/{mp3}", R / "_data" / "audio" / mp3)
    args = [sys.executable, str(R / "_scripts" / "اضافة_موضوع.py"), slug, name, key]
    if slug != "letters":
        args.append(item["root"].replace(" ", ""))
    sh(args)
    iid = hashlib.sha1(name.encode("utf-8")).hexdigest()[:10]
    index = load(ROOT / "numbers" / "index.json", {"items": []})
    old = next((x for x in index["items"] if x["id"] == iid), None)
    in_app = bool(old and len(old.get("videos", {})) >= 4)
    out = folder / f"{name}-أنيميشن-ar.mp4"
    base = [sys.executable, str(R / "_scripts" / "أرقام_بالشيوخ.py"), slug]
    # اللي بينزل على الصفحات بالدور: الحصري، المنشاوي، عبد الباسط (رامي ٢٤/١٢: مش كله شيخ واحد). العفاسي في التطبيق
    turn = sum(1 for x in load(QUEUE, {"episodes": []})["episodes"] if x.get("status") == "اتعملت") % 3
    soc, sheikh = [("6", "محمود خليل الحصري"), ("9", "محمد صديق المنشاوي"), ("2", "عبد الباسط عبد الصمد")][turn]
    post = folder / f"{name}-أنيميشن-ar-r{soc}.mp4"
    sh(base + ([soc] if in_app else ["7", soc]), cwd=R / "_hf")
    if not post.exists() or post.stat().st_size < 100000:
        raise RuntimeError("الرندر ماطلعش فيديو")
    caps = ep.captions(item, nums).replace("المصدر: Quran.com · تلاوة مشاري العفاسي", f"🎙️ بصوت الشيخ {sheikh} · المصدر: Quran Foundation (Quran.com)")
    caps = caps.replace("الشيخ مشاري العفاسي", f"الشيخ {sheikh}").replace("مشاري العفاسي", sheikh)
    out.with_name(out.stem + "-captions.txt").write_text(caps, encoding="utf-8")
    fb, ig = section(caps, 1), section(caps, 2)
    assert fb and ig, "الكابشن ناقص"

    # 1) صندوق النشر — نفس رقم الـ id بتاع اللاب، علشان لو نزلت من هناك ماتتكررش
    rel = f"reels\\{name}\\{out.name}"
    qid = hashlib.sha1(rel.lower().encode("utf-8")).hexdigest()[:12]
    first = next(l for l in fb.splitlines() if l.strip())
    title = f"أرقام من القرآن: {name}"
    if qid not in load(SENT, {}):
        (BOX / "files").mkdir(parents=True, exist_ok=True)
        shutil.copy2(post, BOX / "files" / f"{qid}.mp4")
        q = [x for x in load(CQ, []) if x["id"] != qid]
        q.append({"id": qid, "kind": "numbers", "day": TODAY, "src": rel, "topic": title, "fb": fb, "ig": ig,
                  "yt_title": f"{title} | اقرأ #Shorts", "safe": title.replace(":", " -"),
                  "tt_note": f"📱 كابشن تيك توك (انسخه):\n{ig}\n\n────────\n💬 نص قناة الواتساب (انسخه):\n{fb}\n\n────────\nالملف الأصلي: {rel}\n"})
        save(CQ, q)
    log(f"   📦 في صندوق النشر: {first[:70]}")

    # 2) التطبيق بالشيوخ الأربعة (لو شيخ وقع، الحلقة بتنزل باللي نجح)
    if not in_app:
        try:
            sh(base + ["2", "9", "6"], cwd=R / "_hf")
        except RuntimeError as e:
            log(f"   ⚠️ شيخ من الباقي فشل: {str(e)[-250:]}")
        ff = nm.ffmpeg()
        videos = {}
        for r, suf in nm.RECITERS.items():
            v = folder / f"{name}-أنيميشن-ar{suf}.mp4"
            if v.exists() and v.stat().st_size > 100000:
                videos[r] = nm.put(ff, v, iid + suf)
        jpg = nm.OUT / f"{iid}.jpg"
        sh([ff, "-y", "-loglevel", "error", "-ss", "3", "-i", str(out), "-frames:v", "1", "-vf", "scale=480:-2", str(jpg)])
        rows = [l.strip() for l in fb.splitlines() if l.strip()]
        verse = next((x for x in rows[1:] if x.startswith("﴿")), "")
        sname, ayah = nm.ref_of(verse) if verse else (None, None)
        entry = {"id": iid, "title": name, "summary": rows[0], "verse": verse, "surahName": sname or None,
                 "surah": s, "ayah": ayah or a, "video": videos["7"], "videos": videos, "thumb": jpg.name,
                 "date": int(time.time())}
        save(ROOT / "numbers" / "index.json", {"items": [entry] + [x for x in index["items"] if x["id"] != iid]})
        log(f"   📱 في التطبيق: {len(videos)} شيوخ")
    item.update(status="اتعملت", day=TODAY)
    return True


def jobs():
    """شغلانات الريل اليومي اللي لسه ماتعملتش: factory/jobs/YYYY-MM-DD.json (من Claude) — النهارده وبعده، أو تجربة (preview)."""
    done, out = load(F / "jobs_done.json", {}), []
    for p in sorted((F / "jobs").glob("20??-??-??.json")):
        h = hashlib.sha1(p.read_bytes()).hexdigest()[:12]
        d = done.get(p.stem, {})
        if d.get("sha") == h and (d.get("ok") or d.get("reject") or d.get("tries", 0) >= 3):
            continue
        try:
            preview = load(p, {}).get("preview")
        except ValueError:                                     # JSON مكسور: يتسجل كرفض جوه daily()
            preview = False
        if p.stem < TODAY and not preview:
            continue
        out.append((p.stem, h))
    return out


def daily():
    bad, todo = 0, jobs()
    dm = mod("daily", F / "daily.py") if todo else None
    for day, h in todo:
        done = load(F / "jobs_done.json", {})
        old = done.get(day, {})
        rec = {"sha": h, "tries": (old.get("tries", 0) if old.get("sha") == h else 0) + 1, "at": NOW.isoformat(timespec="minutes")}
        log(f"🎞️ الريل اليومي {day}")
        try:
            dm.make(day, log)
            rec["ok"] = True
        except (dm.Reject, ValueError, KeyError) as e:         # غلط في الملف: يقف لحد ما يتصلّح
            bad, rec["reject"] = bad + 1, f"{type(e).__name__}: {e}"[:1500]
            log(f"   🔴 المراجع وقّف الريل: {rec['reject']}")
        except Exception as e:                                 # عطل مؤقت: يتجرب تاني
            bad, rec["error"] = bad + 1, str(e)[-600:]
            log(f"   ❌ {str(e)[-500:]}")
        done[day] = rec
        save(F / "jobs_done.json", dict(sorted(done.items())[-60:]))
    return bad


def arts():
    """رسومات جديدة أو متعدّلة في factory/art/*.py"""
    done, out = load(F / "art_done.json", {}), []
    for p in sorted((F / "art").glob("*.py")):
        h = hashlib.sha1(p.read_bytes()).hexdigest()[:12]
        d = done.get(p.stem, {})
        if d.get("sha") == h and (d.get("ok") or d.get("reject") or d.get("tries", 0) >= 3):
            continue
        out.append((p.stem, h))
    return out


def drawings():
    bad = 0
    for name, h in arts():
        done = load(F / "art_done.json", {})
        old = done.get(name, {})
        rec = {"sha": h, "tries": (old.get("tries", 0) if old.get("sha") == h else 0) + 1, "at": NOW.isoformat(timespec="minutes")}
        log(f"🎨 رسمة {name}")
        # كل رسمة في عملية لوحدها (multiprocessing + حالة make_art)
        r = subprocess.run([sys.executable, "-c", "import sys,json;sys.path.insert(0,sys.argv[1]);import art;m=[];"
                            "\ntry:\n art.make(sys.argv[2],m.append);k='ok'\nexcept Exception as e:\n k='reject' if type(e).__name__ in('Reject','KeyError','SyntaxError','NameError','TypeError','AttributeError') else 'error';m.append(f'{type(e).__name__}: {e}'[:900])"
                            "\nprint('@@'+json.dumps([k,m],ensure_ascii=False))", str(F), name], capture_output=True, text=True, encoding="utf-8")
        line = next((l for l in reversed(r.stdout.splitlines()) if l.startswith("@@")), None)
        kind, msgs = json.loads(line[2:]) if line else ("error", [r.stderr[-600:]])
        for m in msgs:
            log(m if m.startswith(" ") else f"   ❌ {m}")
        rec[kind] = True if kind == "ok" else msgs[-1]
        bad += kind != "ok"
        done[name] = rec
        save(F / "art_done.json", done)
    return bad


def characters_due():
    return subprocess.run([sys.executable, str(F / "characters.py"), "--due"]).returncode == 0


def characters():
    """«شخصيات من القرآن» (رامي ٣١/١٢/٢٠٢٦): الشغل كله في characters.py"""
    if not characters_due():
        return 0
    return int(subprocess.run([sys.executable, str(F / "characters.py")]).returncode != 0)


def main():
    n = due()
    if "--numbers-due" in sys.argv:
        sys.exit(0 if n else 1)
    if "--due" in sys.argv:
        j = jobs()
        g = arts()
        print(f"{WEEK}: فاضل {n} حلقة أرقام، و{len(j)} ريل يومي، و{len(g)} رسمة")
        sys.exit(0 if n or j or g else 1)
    failed = daily() + drawings()   # شخصيات من القرآن ليها workflow لوحدها (characters.yml) علشان التصوير الطويل مايأخّرش الباقي
    if not n:
        sys.exit(1 if failed else 0)
    mod("dl", F / "daily.py").quran_file()
    ep = mod("ep", R / "_scripts" / "حلقة_اليوم.py")
    nm = mod("nm", F / "data" / "numbers-media.py")
    sent = load(SENT, {})
    cq = [q for q in load(CQ, []) if not all(sent.get(q["id"], {}).get(p) for p in PLATFORMS)]
    if CQ.exists():
        save(CQ, cq)                                           # اللي نزل على كله يتشال
    queue, state, made, bad = load(QUEUE, {"episodes": []}), load(STATE, {}), 0, 0
    for item in queue["episodes"]:
        if made >= n or bad >= 2:
            break
        if item.get("status") != "جاية":
            continue
        log(f"🎬 {item['name']} ({item['key']})")
        try:
            if episode(item, ep, nm):
                made += 1
                state.setdefault(WEEK, []).append(item["name"])
                log(f"   ✅ {item['name']} خلصت")
            else:
                log(f"   ❌ {item['note']} — اللي بعدها")
        except Exception as e:                                 # عطل مؤقت (نت/رندر): تتجرب تاني التشغيلة الجاية
            bad += 1
            log(f"   ❌ {item['name']}: {str(e)[-500:]}")
        save(QUEUE, queue)
        save(STATE, state)
    left = sum(1 for x in queue["episodes"] if x.get("status") == "جاية")
    log(f"خلصت {made} من {n} | فاضل في الطابور {left} حلقة")
    if left < 6:
        print("::warning::طابور حلقات الأرقام قرّب يخلص — قول لـ Claude «زوّد طابور الحلقات»")
    if made < n or failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
