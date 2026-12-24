# -*- coding: utf-8 -*-
"""نشر اقرأ من سيرفر GitHub (Actions) — شغال واللاب مقفول.

بيتشغّل كل ساعة من workflow ‎.github/workflows/publish.yml، وبيقرر لوحده النشرة حسب ساعة القاهرة:
    1 الضهر (وإعادة 2)   ← أول حاجة قديمة في الصندوق
    4 العصر (وإعادة 5)   ← حلقة «أرقام» بتاعة النهارده لو موجودة، وإلا قديم
    6 المغرب (وإعادة 7)  ← ريل النهارده الجديد لو موجود، وإلا قديم
الصندوق (اللاب بيملاه بـ cloud-outbox.py):  outbox/queue.json + outbox/files/<id>.mp4
السجل (السيرفر بيكتبه):  outbox/sent.json (كل حاجة نزلت فين) + outbox/slots.json (كل نشرة اختارت إيه) + outbox/log.txt
المفاتيح من GitHub Secrets: META_PAGE_TOKEN, YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, DRIVE_FOLDER_ID

٢٣ ديسمبر (رامي: «كل حاجة تنزل لوحدها»):
    • مواعيد GitHub بتتأخر أو بتقع، فأي تشغيلة من 1 الضهر لـ 11 بالليل بتنزّل كل نشرات النهارده اللي فاتت بالترتيب.
    • اللي بينزل على كله بيتنقل لـ outbox/evergreen، ولو الصندوق فضي بيتعاد منه واحد في اليوم (نشرة 3) على فيسبوك وإنستجرام،
      بشرط يكون عدّى عليه 45 يوم.
    • أي منصة بترفض 3 مرات بنسيبها ونكمّل.
مبينشرش نفس الحاجة على نفس المنصة مرتين، والإعادة بتكمّل المنصة اللي فشلت بس.
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
BOX = ROOT / "outbox"
QUEUE, SENT, SLOTS, LOG = BOX / "queue.json", BOX / "sent.json", BOX / "slots.json", BOX / "log.txt"
REPO = os.environ.get("GITHUB_REPOSITORY", "ramyradwan0114/iqra-media")
SHA = os.environ.get("GITHUB_SHA", "main")
V = "v27.0"
G, R = f"https://graph.facebook.com/{V}", "https://rupload.facebook.com"
PAGE_ID = "1334639936403963"
IG_ID = "17841450568676145"
NOW = dt.datetime.now(ZoneInfo("Africa/Cairo"))
TODAY = NOW.date().isoformat()
START = "2026-12-21"            # قبلها النشر من اللاب (علشان ما يتنشرش مرتين)
SLOT_HOUR = {"1": 13, "2": 16, "3": 18}      # ميعاد كل نشرة بالقاهرة
LAST_HOUR = 22                               # بعد 10:59 بالليل مفيش نشر
MAX_TRIES = 3
GAP = 300                                    # ثواني بين نشرتين متأخرين في نفس التشغيلة
BUDGET = 25 * 60                             # مانبدأش نشرة جديدة بعد كده (الـ job آخره 45 دقيقة)
CQ = BOX / "queue_cloud.json"                 # اللي عمله المصنع على السحابة (factory/run.py) — بيتاخد الأول علشان الجديد مايستناش القديم
EVER, EVER_DIR = BOX / "evergreen.json", BOX / "evergreen"
REST_DAYS = 45
DATED = re.compile("النهارد|النهاردة|بكر[هة]|الجمعة|الأسبوع ده|رمضان|العيد|عيد |عرفة|ذي الحجة")


def log(msg):
    line = f"{NOW:%Y-%m-%d %H:%M} {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def load(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def save(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def call(method, url, params=None, data=None, headers=None, timeout=120, want_headers=False, tries=3):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    for n in range(tries):
        req = urllib.request.Request(url, method=method, data=data, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read().decode("utf-8") or "{}"
                out = json.loads(body) if body.strip()[:1] in "{[" else {}
                return (out, r.headers) if want_headers else out
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"{method} {url.split('?')[0]} → {e.code}: {e.read().decode('utf-8', 'replace')[:500]}") from None
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:   # النت وقع: نستنى ونعيد
            if n == tries - 1:
                raise RuntimeError(f"{method} {url.split('?')[0]}: {e}") from None
            time.sleep(20)


# ───────────────────────── المنصات ─────────────────────────
def facebook(tok, video, caption):
    vid = call("POST", f"{G}/{PAGE_ID}/video_reels", {"upload_phase": "start", "access_token": tok})["video_id"]
    data = video.read_bytes()
    up = call("POST", f"{R}/video-upload/{V}/{vid}", data=data, timeout=600, tries=1,
              headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(len(data))})
    if not up.get("success"):
        raise RuntimeError(f"فيسبوك: الرفع فشل {up}")
    call("POST", f"{G}/{PAGE_ID}/video_reels", {"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
                                                "description": caption, "access_token": tok}, tries=1)
    return vid


def instagram(tok, rel, caption):
    url = f"https://cdn.jsdelivr.net/gh/{REPO}@{SHA}/{rel}"      # إنستجرام بيسحب الفيديو بنفسه من اللينك
    cid = call("POST", f"{G}/{IG_ID}/media", {"media_type": "REELS", "caption": caption, "share_to_feed": "true",
                                              "video_url": url, "access_token": tok}, tries=1)["id"]
    for _ in range(24):
        time.sleep(30)
        info = call("GET", f"{G}/{cid}", {"fields": "status_code,status", "access_token": tok})
        if info.get("status_code") == "FINISHED":
            return call("POST", f"{G}/{IG_ID}/media_publish", {"creation_id": cid, "access_token": tok}, tries=1)["id"]
        if info.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"إنستجرام رفض الفيديو: {info.get('status', '؟')}")
    raise RuntimeError("إنستجرام: التجهيز خد أكتر من 12 دقيقة")


def google_token():
    return call("POST", "https://oauth2.googleapis.com/token", data=urllib.parse.urlencode({
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"], "grant_type": "refresh_token"}).encode(),
        headers={"Content-Type": "application/x-www-form-urlencoded"})["access_token"]


def resumable(at, url, params, meta, data, mime):
    _, h = call("POST", url, params, data=json.dumps(meta, ensure_ascii=False).encode("utf-8"), want_headers=True,
                headers={"Authorization": f"Bearer {at}", "Content-Type": "application/json; charset=UTF-8",
                         "X-Upload-Content-Type": mime, "X-Upload-Content-Length": str(len(data))}, tries=1)
    return call("PUT", h["Location"], data=data, headers={"Content-Type": mime}, timeout=900, tries=1)


def youtube(at, video, title, desc):
    r = resumable(at, "https://www.googleapis.com/upload/youtube/v3/videos", {"uploadType": "resumable", "part": "snippet,status"},
                  {"snippet": {"title": title, "description": (desc + "\n\n#Shorts")[:4900], "categoryId": "27",
                               "defaultLanguage": "ar", "defaultAudioLanguage": "ar"},
                   "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "embeddable": True}},
                  video.read_bytes(), "video/mp4")
    if not r.get("id"):
        raise RuntimeError(f"يوتيوب: الرفع خلص من غير id {str(r)[:200]}")
    return r["id"]


def drive(at, name, data, mime):
    return resumable(at, "https://www.googleapis.com/upload/drive/v3/files", {"uploadType": "resumable", "fields": "id"},
                     {"name": name, "parents": [os.environ["DRIVE_FOLDER_ID"]]}, data, mime).get("id")


# ───────────────────────── الاختيار ─────────────────────────
PLATFORMS = ("facebook", "instagram", "youtube", "drive")


def pick(slot, queue, sent, slots):
    chosen = slots.get(TODAY, {}).get(slot)
    if chosen and chosen != "-":
        return next((q for q in queue if q["id"] == chosen), None)
    taken = {i for d in slots.values() for i in d.values()}
    todo = [q for q in queue if q["id"] not in taken and not all(sent.get(q["id"], {}).get(p) for p in PLATFORMS)
            and (BOX / "files" / f"{q['id']}.mp4").exists()]
    special = {"3": "daily", "2": "numbers"}.get(slot)
    if special:
        hit = next((q for q in todo if q.get("kind") == special and q.get("day") == TODAY), None)
        if hit:
            return hit
    # الجديد بتاع النهارده محجوز لنشرته؛ الباقي بالترتيب (الأقدم الأول)
    return next((q for q in todo if not (q.get("kind") in ("daily", "numbers") and q.get("day") == TODAY)), None)


def pick_evergreen(sent):
    """إعادة: الأقدم نشرًا، وبشرط عدّى عليه REST_DAYS."""
    limit = (NOW.date() - dt.timedelta(days=REST_DAYS)).isoformat()
    pool = [e for e in load(EVER, []) if e["last"] <= limit and (EVER_DIR / f"{e['id']}.mp4").exists()]
    return min(pool, key=lambda e: e["last"]) if pool else None


def keep(item, video):
    """خلص على كل حاجة: يتنقل لمخزن الإعادة (إلا الكلام المرتبط بيوم معين)."""
    if DATED.search(item["fb"] + item["ig"]):
        video.unlink()
        return
    EVER_DIR.mkdir(exist_ok=True)
    video.replace(EVER_DIR / video.name)
    ever = [e for e in load(EVER, []) if e["id"] != item["id"]]
    ever.append({k: item.get(k, "") for k in ("id", "topic", "fb", "ig")} | {"last": TODAY})
    save(EVER, ever)


def pending(done, platforms):
    return [p for p in platforms if not done.get(p) and done.get("tries", {}).get(p, 0) < MAX_TRIES]


def run_slot(slot, meta, google):
    """ينشر نشرة واحدة. بيرجّع (اشتغل؟, المنصات اللي فشلت)."""
    queue, sent, slots = load(CQ, []) + load(QUEUE, []), load(SENT, {}), load(SLOTS, {})
    chosen = slots.get(TODAY, {}).get(slot, "")
    again = None
    if chosen.startswith("again:"):
        again = next((e for e in load(EVER, []) if e["id"] == chosen[6:]), None)
    item = again or (None if chosen.startswith("again:") else pick(slot, queue, sent, slots))
    if not item and not chosen and slot == "3":
        item = again = pick_evergreen(sent)
    if not item:
        if not chosen:
            log(f"نشرة {slot}: الصندوق فاضي — مفيش حاجة جديدة جاهزة")
            slots.setdefault(TODAY, {})[slot] = "-"          # علشان السطر ده مايتكررش كل تشغيلة
            save(SLOTS, slots)
        return False, []
    platforms = ("facebook", "instagram") if again else PLATFORMS
    key = f"{item['id']}@{TODAY}" if again else item["id"]
    done = sent.setdefault(key, {"topic": item.get("topic", ""), "kind": "again" if again else item.get("kind", "")})
    todo = pending(done, platforms)
    if not todo:
        return False, []
    slots.setdefault(TODAY, {})[slot] = f"again:{item['id']}" if again else item["id"]
    save(SLOTS, slots)
    rel = f"outbox/{'evergreen' if again else 'files'}/{item['id']}.mp4"
    video = ROOT / rel
    if not video.exists():
        log(f"نشرة {slot}: ❌ الفيديو مش موجود {rel}")
        return False, []
    log(f"نشرة {slot}: [{done['kind']}] {item.get('topic', '')[:70]}")

    def g():
        t = google()
        if not t:
            raise RuntimeError("مفيش دخول جوجل")
        return t

    def to_drive():
        name = f"{TODAY} ({slot}) - {item['safe']}"
        i = drive(g(), name + ".mp4", video.read_bytes(), "video/mp4")
        drive(g(), name + ".txt", item["tt_note"].encode("utf-8"), "text/plain")
        return i

    steps = {"facebook": lambda: facebook(meta, video, item["fb"]),
             "instagram": lambda: instagram(meta, rel, item["ig"]),
             "youtube": lambda: youtube(g(), video, item["yt_title"], item["fb"]),
             "drive": to_drive}
    failed = []
    for name in todo:
        try:
            done[name] = {"id": steps[name](), "at": NOW.isoformat(timespec="minutes")}
            done.pop(f"{name}_error", None)
            log(f"  ✅ {name}: {done[name]['id']}")
        except Exception as e:
            t = done.setdefault("tries", {})
            t[name] = t.get(name, 0) + 1
            done[f"{name}_error"] = str(e)[:400]
            failed.append(name)
            log(f"  ❌ {name} (محاولة {t[name]} من {MAX_TRIES}): {str(e)[:300]}")
        save(SENT, sent)
    if again:
        if done.get("facebook") or done.get("instagram"):
            ever = load(EVER, [])
            for e in ever:
                if e["id"] == item["id"]:
                    e["last"] = TODAY
            save(EVER, ever)
    elif all(done.get(p) for p in PLATFORMS) and video.exists():
        keep(item, video)
    return True, failed


def main():
    forced = os.environ.get("FORCE_SLOT", "").strip()
    if forced:
        due = [forced] if forced in SLOT_HOUR else []
    elif TODAY < START or NOW.hour > LAST_HOUR:
        due = []
    else:
        due = [s for s, h in SLOT_HOUR.items() if NOW.hour >= h]
    if not due:
        print(f"{NOW:%H:%M} القاهرة — مش ميعاد نشرة.")
        return
    meta, cache, began = os.environ.get("META_PAGE_TOKEN", "").strip(), {}, time.monotonic()

    def google():
        if "t" not in cache:
            try:
                cache["t"] = google_token()
            except Exception as e:
                cache["t"] = None
                log(f"  ❌ جوجل (يوتيوب/درايف): الدخول فشل — {str(e)[:200]}")
        return cache["t"]

    bad, worked = [], False
    for slot in due:
        if time.monotonic() - began > BUDGET:
            break
        if worked:
            time.sleep(GAP)
        worked, failed = run_slot(slot, meta, google)
        bad += [f"{slot}/{p}" for p in failed]
    if bad:
        sys.exit(f"فشل: {', '.join(bad)} — هيتعاد في التشغيلة الجاية")


if __name__ == "__main__":
    main()
