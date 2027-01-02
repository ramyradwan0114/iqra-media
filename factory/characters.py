# -*- coding: utf-8 -*-
"""«شخصيات من القرآن» من السحابة (رامي ٣١/١٢/٢٠٢٦). الشرح في factory/characters/اقرأني.md.

لكل حلقة في factory/characters/<id>/ (جديدة أو متعدّلة):
  نص الآيات من Quran.com ← تلاوة الافتتاح ومقاطع المشاهد بالشيوخ الأربعة ← صوت المعلّق (Azure) ←
  رندر (المشهد الأول لكل شيخ لوحده لأنه متزامن مع التلاوة، والباقي مرة واحدة) ← 4 فيديوهات + صورة ← characters/index.json
مفيش نص ديني مكتوب هنا ولا في ملفات الحلقة: الآيات بتيجي من Quran.com وقت التشغيل.
  python characters.py --due        خروج 0 لو فيه حلقة محتاجة شغل
  python characters.py [id]         يعمل الحلقات (أو حلقة واحدة)
  MOCK_AUDIO=1                      تجربة محلية من غير نت: أصوات صامتة بأطوال تقريبية
"""
import datetime as dt
import gzip
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from multiprocessing import Pool
from pathlib import Path
from zoneinfo import ZoneInfo

if "--due" not in sys.argv:                  # الفحص السريع بيشتغل قبل ما numpy يتركّب
    import numpy as np

F = Path(__file__).resolve().parent
ROOT = F.parent
CH = F / "characters"
KIT = CH / "_kit"
OUT = ROOT / "characters"
DONE = F / "characters_done.json"
NOW = dt.datetime.now(ZoneInfo("Africa/Cairo"))
RECITERS = ["7", "2", "9", "6"]                 # 7 العفاسي (الأساسي)، 2 عبد الباسط، 9 المنشاوي، 6 الحصري
VOICE, RATE = "ar-SA-HamedNeural", "-6%"
A0, SR, PORT = .6, 48000, 8099
FPS = int(os.environ.get("CHAR_FPS", "24"))
DSF = float(os.environ.get("CHAR_DSF", "0.6667"))          # بيترسم 720×1280 بدل 1080×1920: أسرع حوالي 3 مرات
CHUNK = 96                                      # صور في كل جزء تصوير
MAX_MB = 19.0                                   # jsDelivr بيرفض الملفات اللي فوق 20 ميجا
MOCK = os.environ.get("MOCK_AUDIO") == "1"
WAQF = set(chr(c) for c in range(0x06D6, 0x06EE))


class Reject(Exception):
    """غلط في ملفات الحلقة (مش عطل نت): لازم يتصلّح."""


def load(p, d):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return d


def save(p, d):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def log(m):
    print(m, flush=True)
    with open(F / "log.txt", "a", encoding="utf-8") as f:
        f.write(f"{NOW:%Y-%m-%d %H:%M} {m}\n")


def get(url, raw=False, least=0, data=None, headers=None):
    for n in range(4):
        try:
            h = {"User-Agent": "Mozilla/5.0", "Accept": "*/*", **(headers or {})}
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=120) as r:
                b = r.read()
            if len(b) < least:
                raise RuntimeError(f"ملف ناقص ({len(b)} بايت)")
            return b if raw else json.loads(b.decode("utf-8-sig"), strict=False)
        except Exception as e:
            if n == 3:
                raise RuntimeError(f"{url.split('?')[0]}: {type(e).__name__}") from None
            time.sleep(10)


def sh(args, **k):
    r = subprocess.run(args, capture_output=True, text=True, **k)
    if r.returncode:
        raise RuntimeError(f"{args[0]}: {(r.stderr or r.stdout)[-800:]}")
    return r.stdout


# ───────────────────────── النص ─────────────────────────
_Q = {}


def verse(key):
    if not _Q:
        if MOCK:
            p = Path(os.environ["MOCK_QURAN"])
            _Q.update(json.load(gzip.open(p, "rt", encoding="utf-8")))
        else:
            sp = importlib.util.spec_from_file_location("daily", F / "daily.py")
            m = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(m)
            for v in json.loads(m.quran_file().read_text(encoding="utf-8"))["verses"]:
                _Q[v["verse_key"]] = v["text_uthmani"]
    return _Q[key]


def words(key):
    """كلمات Quran.com: علامة الوقف لازقة في اللي قبلها، و«۞» مابتتعدّش."""
    o = []
    for w in verse(key).split():
        if w == "۞":
            continue
        if all(c in WAQF for c in w) and o:
            o[-1] += "\u00a0" + w
        else:
            o.append(w)
    return o


def frag_text(parts):
    out = []
    for k, a, b in parts:
        w = words(k)
        if not (0 <= a <= b < len(w)):
            raise Reject(f"المقطع {k} [{a}..{b}] برّه الآية ({len(w)} كلمة)")
        last = w[b].split("\u00a0")
        seg = w[a:b] + [last[0]]                                # علامة الوقف في آخر المقطع مالهاش لازمة
        out.append(" ".join(seg))
    return " … ".join(out)


# ───────────────────────── الصوت ─────────────────────────
def ffdec(src, dst, ss=None, to=None):
    a = ["ffmpeg", "-y", "-loglevel", "error"]
    if ss is not None:
        a += ["-ss", f"{ss:.3f}"]
    if to is not None:
        a += ["-to", f"{to:.3f}"]
    sh(a + ["-i", str(src), "-ac", "1", "-ar", str(SR), str(dst)])


def pcm(p):
    return np.frombuffer(sh_bytes(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).astype(float)


def sh_bytes(args):
    r = subprocess.run(args, capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode()[-500:])
    return r.stdout


def dur(p):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).strip())


def ayah_audio(key, rid, W):
    """ملف الآية كامل + توقيت كل كلمة (بالملّي ثانية من أول الملف)."""
    f = W / "q" / f"{rid}-{key.replace(':', '_')}.mp3"
    sj = f.with_suffix(".json")
    if f.exists() and sj.exists():
        return f, load(sj, [])
    f.parent.mkdir(parents=True, exist_ok=True)
    n = len(words(key))
    if MOCK:
        seg = [[200 + i * 650, 200 + i * 650 + 600] for i in range(n)]
        sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=frequency=220:duration={seg[-1][1] / 1000 + .4}", "-ac", "1", str(f)])
    else:
        r = get(f"https://api.quran.com/api/v4/recitations/{rid}/by_ayah/{key}?fields=segments")["audio_files"][0]
        if r["verse_key"] != key:
            raise RuntimeError(f"Quran.com رجّع {r['verse_key']} بدل {key}")
        u = r["url"]
        u = "https:" + u if u.startswith("//") else u if u.startswith("http") else "https://verses.quran.com/" + u
        seg = [[int(s[2]), int(s[3])] for s in r.get("segments") or []]
        f.write_bytes(get(u, raw=True, least=3000))
    if len(seg) != n:
        raise RuntimeError(f"توقيت {key} للشيخ {rid}: {len(seg)} كلمة بدل {n}")
    save(sj, seg)
    return f, seg


def cut_parts(parts, rid, W, name):
    """مقطع المشهد بصوت الشيخ: كل جزء من أول كلمته لآخر كلمته، وبينهم سكتة."""
    pieces = []
    for j, (k, a, b) in enumerate(parts):
        f, seg = ayah_audio(k, rid, W)
        o = W / "q" / f"{name}-{j}.wav"
        last = seg[b][1] / 1000 + .30
        ffdec(f, o, max(0, seg[a][0] / 1000 - .08), min(dur(f), last) if b == len(seg) - 1 else last)
        pieces.append(pcm(o))
    gap = np.zeros(int(.35 * SR))
    x = np.concatenate([p if i == 0 else np.concatenate([gap, p]) for i, p in enumerate(pieces)])
    return x / max(1e-6, np.abs(x).max())


def narration(ep_dir, n, text):
    """صوت المعلّق حامد. بيتحفظ في voice/ جوه فولدر الحلقة علشان مايتعملش تاني إلا لو الكلام اتغيّر."""
    h = hashlib.sha1(f"{VOICE}|{RATE}|{text}".encode()).hexdigest()[:8]
    f = ep_dir / "voice" / f"{n}-{h}.mp3"
    if f.exists():
        return f
    f.parent.mkdir(exist_ok=True)
    for old in f.parent.glob(f"{n}-*.mp3"):
        old.unlink()
    if MOCK:
        sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=frequency=440:duration={1.2 + len(text) / 18:.2f}", str(f)])
        return f
    key, region = os.environ.get("AZURE_SPEECH_KEY", "").strip(), (os.environ.get("AZURE_SPEECH_REGION") or "eastus").strip()
    if not key:
        raise RuntimeError("مفتاح Azure مش موجود في أسرار الريبو (AZURE_SPEECH_KEY)")
    ssml = f'<speak version="1.0" xml:lang="ar-SA"><voice name="{VOICE}"><prosody rate="{RATE}">{text}</prosody></voice></speak>'
    b = get(f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1", raw=True, least=2000, data=ssml.encode("utf-8"),
            headers={"Ocp-Apim-Subscription-Key": key, "Content-Type": "application/ssml+xml",
                     "X-Microsoft-OutputFormat": "audio-48khz-96kbitrate-mono-mp3", "User-Agent": "iqra-factory"})
    f.write_bytes(b)
    return f


class Mixer:
    """أصوات الحركة (sfx.py بتاع الحلقة) + الكلام. الحركة بتتكتم تحت التلاوة وبتوطى تحت المعلّق."""

    def __init__(self, D):
        self.ST = np.concatenate([[0], np.cumsum(D)])
        self.N = int(self.ST[-1] * SR)
        self.fx = np.zeros(self.N)
        self.sp = np.zeros(self.N)
        self.duck = np.ones(self.N)
        self.R = np.random.default_rng(7)

    def add(self, x, t, g=1, buf=None):
        b = self.fx if buf is None else buf
        i = int(t * SR)
        n = min(len(x), self.N - i)
        if n > 0 and i >= 0:
            b[i:i + n] += x[:n] * g

    def band(self, n, lo, hi):
        f = np.fft.rfft(self.R.standard_normal(n))
        q = np.fft.rfftfreq(n, 1 / SR)
        f *= (1 / (1 + (q / hi) ** 4)) * (1 - 1 / (1 + (q / lo) ** 4))
        x = np.fft.irfft(f, n)
        return x / np.abs(x).max()

    @staticmethod
    def env(n, a, b):
        e = np.ones(n)
        A, B = int(a * SR), int(b * SR)
        e[:A] = np.linspace(0, 1, A)
        e[-B:] = np.linspace(1, 0, B)
        return e

    def wind(self, d, lo=180, hi=700):
        n = int(d * SR)
        t = np.arange(n) / SR
        return self.band(n, lo, hi) * (.6 + .4 * np.sin(t * 1.3) * np.sin(t * .7 + 1)) * self.env(n, .8, .8)

    def thud(self, t, g):
        n = int(.35 * SR)
        x = np.arange(n) / SR
        self.add(np.sin(2 * np.pi * (70 - 60 * x) * x) * np.exp(-x * 14) + .35 * self.band(n, 300, 2500) * np.exp(-x * 18), t, g)

    def bub(self, t, f, g):
        n = int(.09 * SR)
        x = np.arange(n) / SR
        self.add(np.sin(2 * np.pi * (f * x + f * 4 * x * x)) * np.exp(-x * 38), t, g)

    def speech(self, x, t, g, level):
        """level = قد إيه الحركة تفضل تحت الكلام (0 تحت التلاوة)."""
        self.add(x, t, g, self.sp)
        i, n = int(t * SR), len(x)
        a, b = max(0, i - int(.25 * SR)), min(self.N, i + n + int(.25 * SR))
        self.duck[a:b] = np.minimum(self.duck[a:b], level)

    def run_sfx(self, path):
        g = dict(add=self.add, band=self.band, env=self.env, wind=self.wind, thud=self.thud, bub=self.bub, R=self.R, SR=SR, ST=self.ST, np=np)
        exec(compile(Path(path).read_text(encoding="utf-8"), str(path), "exec"), g)

    def finish(self, o):
        k = int(.12 * SR)
        d = np.convolve(self.duck, np.ones(k) / k, mode="same")       # من غير قطع مفاجئ
        x = np.tanh((self.fx * d + self.sp) * self.env(self.N, .02, .6) * 1.02)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "aac", "-b:a", "128k", "-ac", "2", str(o)],
                       input=x.astype(np.float32).tobytes(), check=True)


# ───────────────────────── الرندر ─────────────────────────
ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]


def _frames(a):
    page, tag, f0, f1, W = a
    from playwright.sync_api import sync_playwright
    tmp = W / f"part-{tag}.tmp.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-vf", "format=yuv420p",
                           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = p.chromium.launch(args=ARGS)
        g = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=DSF)
        g.goto(f"http://localhost:{PORT}/{page}")
        g.evaluate('document.fonts.load("20px AQ").then(()=>document.fonts.load("700 20px C")).then(()=>document.fonts.load("20px C"))')
        g.wait_for_function("!!window.boot")
        g.evaluate("boot()")
        g.evaluate("render(50)")
        g.wait_for_timeout(400)
        for f in range(f0, f1):
            g.evaluate(f"render({f / FPS})")
            ff.stdin.write(g.screenshot(type="jpeg", quality=92))
        b.close()
    ff.stdin.close()
    assert ff.wait() == 0
    os.replace(tmp, W / f"part-{tag}.mp4")
    return tag


def shot(page, t, out, W, notext=True):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(args=ARGS)
        g = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=DSF)
        g.goto(f"http://localhost:{PORT}/{page}")
        g.wait_for_function("!!window.boot")
        g.evaluate("boot()")
        if notext:
            g.evaluate("window.NOTEXT=1")
        g.evaluate(f"render({t})")
        g.screenshot(path=str(out))
        b.close()


def page(W, name, ep, D, B, seg, ayah):
    J = lambda x: json.dumps(x, ensure_ascii=False)
    css = (KIT / "lib" / "style.css").read_text(encoding="utf-8")
    (W / name).write_text(
        f"<!doctype html><meta charset=utf8><style>{css}</style><div id=g></div><div id=sh></div><div id=h></div>"
        f"<script>window.AYAH={J(' '.join(ayah))};window.SEG={J(seg)};window.DUR={J(D)};window.BASE={J(B)};window.REF={J(ep['_ref'])};"
        f"window.FR={J(ep['_fr'])};window.FREF={J(ep['_fref'])}</script><script type=module src=b.js></script>", encoding="utf-8")


def surah_names():
    import re
    src = (F / "data" / "surahList.js").read_text(encoding="utf-8")
    return {int(i): n for i, n in re.findall(r'\{\s*id:\s*(\d+),\s*name:\s*t\("([^"]+)"\)', src)}


AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def prep(cid, log=log):
    """الصوت والمدد والصفحات والنحت. بيكتب كل حاجة في W/state.json علشان التصوير يتقسم على كذا سيرفر."""
    ep_dir = CH / cid
    ep = load(ep_dir / "episode.json", None)
    if not ep or ep.get("id") != cid:
        raise Reject("episode.json ناقص أو الـ id مش زي اسم الفولدر")
    nar = load(ep_dir / "narration.json", {}).get("lines", {})
    B0 = ep["base"]
    nS = len(B0) - 2                                             # مشاهد القصة (من غير الافتتاح والختام)
    if len(ep["frags"]) != nS + 1 or len(ep["titles"]) != nS + 1:
        raise Reject("عدد frags أو titles مش زي عدد المشاهد")
    names = surah_names()
    ref = lambda k: f"{names[int(k.split(':')[0])]} {k.split(':')[1].translate(AR)}"
    s, a = ep["opening"].split(":")
    ep["_ref"] = f"سورة {names[int(s)]} · الآية {a.translate(AR)}"
    ep["_fr"] = [None] + [frag_text(f) for f in ep["frags"][1:]]
    ep["_fref"] = [None]
    for f in ep["frags"][1:]:
        ks = [k for k, _, _ in f]
        ep["_fref"].append(ref(ks[0]) if len(ks) == 1 else f"{names[int(ks[0].split(':')[0])]} " + "–".join(k.split(":")[1].translate(AR) for k in ks)
                           if len({k.split(':')[0] for k in ks}) == 1 else " · ".join(ref(k) for k in ks))
    W = work()
    W.mkdir(parents=True, exist_ok=True)
    for x in ("lib", "f"):
        shutil.rmtree(W / x, ignore_errors=True)
    shutil.copytree(KIT / "lib", W / "lib")
    shutil.copytree(KIT / "fonts", W / "f")
    shutil.copy(KIT / "sdf.py", W)
    for x in ("sculpt.py", "app.js"):
        shutil.copy(ep_dir / x, W)

    # الصوت
    ayah = words(ep["opening"])
    op, rec, voice = {}, {}, {}
    for r in RECITERS:
        f, seg = ayah_audio(ep["opening"], r, W)
        end = seg[-1][1] / 1000 + .45
        o = W / "q" / f"open-{r}.wav"
        ffdec(f, o, 0, min(dur(f), end))
        op[r] = (pcm(o), seg)
        for i in range(1, nS + 1):
            rec[(r, i)] = cut_parts(ep["frags"][i], r, W, f"s{i}-{r}")
    for k, text in nar.items():
        v = pcm(narration(ep_dir, int(k), text))
        voice[int(k)] = v / max(1e-6, np.abs(v).max())
    log(f"   🔊 التلاوات ({len(RECITERS)} شيوخ) وصوت المعلّق ({len(voice)} جملة) جاهزين")

    # المدد: المشهد الأول لكل شيخ لوحده، والباقي مشترك (أطول شيخ)
    nl = lambda i: len(voice[i]) / SR if i in voice else 0
    lead = lambda i: (.45 + nl(i) + .5) if i in voice else .7
    D = list(B0)
    for i in range(1, nS + 1):
        D[i] = round(max(B0[i], max(lead(i) + len(rec[(r, i)]) / SR + 1.3 for r in RECITERS)), 2)
    D[-1] = round(max(B0[-1], .45 + nl(nS + 1) + .9), 2)
    D0 = {r: round(max(B0[0], A0 + op[r][1][-1][1] / 1000 + 2.5), 2) for r in RECITERS}

    # الصفحات والنحت
    sh([sys.executable, "sculpt.py"], cwd=W)
    if not (W / "node_modules" / "three").exists():
        sh(["npm", "init", "-y"], cwd=W)
        sh(["npm", "i", "--silent", "--no-audit", "--no-fund", "three@0.188.0", "esbuild"], cwd=W)
    sh(["npx", "esbuild", "app.js", "--bundle", "--format=esm", "--outfile=b.js", "--minify"], cwd=W)
    for r in RECITERS:
        Dr = [D0[r]] + D[1:]
        Br = [D0[r]] + B0[1:-1] + [D[-1]]
        page(W, f"p{r}.html", ep, Dr, Br, op[r][1], ayah)

    for (r, i), x in rec.items():
        np.save(W / "q" / f"rec-{r}-{i}.npy", x.astype(np.float32))
    for i, x in voice.items():
        np.save(W / "q" / f"voice-{i}.npy", x.astype(np.float32))
    shutil.rmtree(W / "voice", ignore_errors=True)
    if (ep_dir / "voice").exists():
        shutil.copytree(ep_dir / "voice", W / "voice")
    jobs, first = [], RECITERS[0]
    for r in RECITERS:
        ST = np.concatenate([[0], np.cumsum([D0[r]] + D[1:])])
        fr = [round(x * FPS) for x in ST]
        for i in (range(len(fr) - 1) if r == first else [0]):
            a, b = fr[i], fr[i + 1]
            n = max(1, round((b - a) / CHUNK))
            cuts = [a + (b - a) * k // n for k in range(n + 1)]
            jobs += [[f"p{r}.html", f"{r}-{i}-{k:02d}", cuts[k], cuts[k + 1]] for k in range(n)]
    save(W / "state.json", {"cid": cid, "ep": ep, "nar": nar, "D": D, "D0": D0, "nS": nS, "seg": {r: op[r][1] for r in RECITERS},
                            "lead": {i: lead(i) for i in range(1, nS + 2)}, "jobs": jobs, "thumb_t": D0[first] - .7})
    log(f"   🧩 {len(jobs)} جزء تصوير ({sum(j[3] - j[2] for j in jobs)} صورة)")
    return W


def work():
    return Path(os.environ.get("CHAR_WORK", "/tmp")) / "char-work"


def render(k=0, n=1, log=log):
    """سيرفر رقم k من n: بيصوّر نصيبه من الأجزاء (متوزعة بالتساوي بعدد الصور)."""
    W = work()
    st = load(W / "state.json", None)
    load_ = [0] * n
    mine = []
    for j in sorted(st["jobs"], key=lambda j: j[2] - j[3]):
        s_ = min(range(n), key=lambda x: load_[x])
        load_[s_] += j[3] - j[2]
        if s_ == k:
            mine.append(tuple(j) + (W,))
    mine = [j for j in mine if not (W / f"part-{j[1]}.mp4").exists()]
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT)], cwd=W, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1.5)
        t0 = time.time()
        with Pool(int(os.environ.get("CHAR_PROCS", "4"))) as p:
            for _ in p.imap_unordered(_frames, mine):
                pass
        log(f"   🎬 سيرفر {k + 1}/{n}: {len(mine)} جزء في {int(time.time() - t0) // 60} دقيقة")
        if k == 0:
            shot(st["jobs"][0][0], st["thumb_t"], W / "thumb.png", W)
    finally:
        srv.terminate()


def finish(log=log):
    """الصوت والفيديو لكل شيخ من الأجزاء اللي اتصوّرت."""
    W = work()
    st = load(W / "state.json", None)
    cid, ep, nar, D, D0, nS = st["cid"], st["ep"], st["nar"], st["D"], st["D0"], st["nS"]
    ep_dir, first = CH / cid, RECITERS[0]
    miss = [j[1] for j in st["jobs"] if not (W / f"part-{j[1]}.mp4").exists()]
    if miss:
        raise RuntimeError(f"أجزاء تصوير ناقصة: {', '.join(miss[:6])}")
    op = {r: (pcm(W / "q" / f"open-{r}.wav"), st["seg"][r]) for r in RECITERS}
    rec = {(r, i): np.load(W / "q" / f"rec-{r}-{i}.npy").astype(float) for r in RECITERS for i in range(1, nS + 1)}
    voice = {int(p.stem.split("-")[1]): np.load(p).astype(float) for p in (W / "q").glob("voice-*.npy")}
    lead = lambda i: st["lead"][str(i)]
    if (W / "voice").exists():
        shutil.copytree(W / "voice", ep_dir / "voice", dirs_exist_ok=True)
    vids, h = {}, hashlib.sha1(json.dumps([ep, nar, D], ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:6]
    for r in RECITERS:
        Dr = [D0[r]] + D[1:]
        m = Mixer(Dr)
        m.run_sfx(ep_dir / "sfx.py")
        wh = pcm(KIT / "whoosh.wav")
        for i in range(1, len(Dr)):
            m.add(wh / np.abs(wh).max(), m.ST[i] - .25, .26 if i < len(Dr) - 1 else .2)
        m.speech(op[r][0], A0, .86, 0)
        for i in range(1, nS + 2):
            if i in voice:
                m.speech(voice[i], m.ST[i] + .45, .85, .35)
            if i <= nS:
                m.speech(rec[(r, i)], m.ST[i] + lead(i), .86, 0)
        m.finish(W / f"a{r}.m4a")
        parts = sorted(j[1] for j in st["jobs"] if j[1].startswith(f"{r}-0-")) + [j[1] for j in st["jobs"] if j[1].startswith(f"{first}-") and not j[1].startswith(f"{first}-0-")]
        parts = [f"part-{p}.mp4" for p in parts]
        (W / f"list{r}.txt").write_text("".join(f"file '{p}'\n" for p in parts))
        sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", f"list{r}.txt", "-i", f"a{r}.m4a", "-map", "0:v", "-map", "1:a", "-c", "copy", "-shortest", f"raw{r}.mp4"], cwd=W)
        total = sum(Dr)
        kbps = int(min(3200, (MAX_MB * 8 * 1024 * .94) / total - 140))
        name = f"{cid}-{h}.mp4" if r == "7" else f"{cid}-r{r}-{h}.mp4"
        o = W / name
        for _ in range(3):
            sh(["ffmpeg", "-y", "-loglevel", "error", "-i", f"raw{r}.mp4", "-c:v", "libx264", "-preset", "medium", "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.3)}k",
                "-bufsize", f"{kbps * 2}k", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", name], cwd=W)
            mb = o.stat().st_size / 1048576
            if mb < MAX_MB:
                break
            kbps = int(kbps * MAX_MB / mb * .92)
        if abs(dur(o) - total) > .5:
            raise RuntimeError(f"مدة فيديو الشيخ {r} {dur(o):.1f} بدل {total:.1f}")
        vids[r] = (o, mb)
        log(f"   📼 الشيخ {r}: {total:.0f} ثانية، {mb:.1f} ميجا")

    # الصورة 4:5 (الرمز بس)
    from PIL import Image
    im = Image.open(W / "thumb.png").convert("RGB")
    k = im.width / 1080
    cy = int(os.environ.get("THUMB_CY", ep.get("thumb_cy", 1150)))
    im.crop((0, int((cy - 675) * k), im.width, int((cy + 675) * k))).resize((864, 1080)).save(W / f"{cid}-{h}.jpg", quality=88)
    return cid, ep, vids, W / f"{cid}-{h}.jpg"




def publish(cid, ep, vids, thumb, preview, log=log):
    dst = (F / "preview") if preview else OUT
    dst.mkdir(parents=True, exist_ok=True)
    if not preview:
        for old in OUT.glob(f"{cid}-*"):
            old.unlink()
    for o, _ in vids.values():
        shutil.copy(o, dst / o.name)
    shutil.copy(thumb, dst / thumb.name)
    if preview:
        log(f"   👀 تجربة في factory/preview ومادخلتش التطبيق")
        return
    rel = lambda p: f"characters/{p.name}"
    # الاسم لازم: نسخ التطبيق لحد 4.36 كود 79 بتخفي أي حلقة من غير اسم (حصلت مع نوح)
    name_ar = (ep.get("name") or {"nuh": "نوح"}.get(cid, "")).strip()
    if not name_ar:
        raise RuntimeError(f"الحلقة {cid} من غير name في episode.json")
    item = {"id": cid, "name": name_ar, "symbol": ep["symbol"], "opening": ep["opening"], "date": ep["date"],
            "scenes": [{"title": ep["titles"][i], "key": k, "from": a, "to": b} for i in range(1, len(ep["frags"])) for k, a, b in ep["frags"][i]],
            "videos": {r: rel(o) for r, (o, _) in vids.items()}, "thumb": rel(thumb), "tr": ep.get("tr", {})}
    # titles في الترجمة بترتيب scenes: المشهد اللي فيه أكتر من آية بيتكرر عنوانه
    rep = [i for i in range(1, len(ep["frags"])) for _ in ep["frags"][i]]
    for lang, t in item["tr"].items():
        if len(t.get("titles", [])) == len(ep["frags"]) - 1:
            t["titles"] = [t["titles"][i - 1] for i in rep]
    idx = load(OUT / "index.json", {"items": []})
    idx["items"] = sorted([x for x in idx["items"] if x["id"] != cid] + [item], key=lambda x: x["date"], reverse=True)
    save(OUT / "index.json", idx)
    log(f"   📱 دخلت التطبيق: characters/index.json ({len(idx['items'])} شخصية)")


def todo():
    done, out = load(DONE, {}), []
    for d in sorted(p for p in CH.iterdir() if p.is_dir() and not p.name.startswith("_")):
        files = sorted(x for x in d.rglob("*") if x.is_file() and x.parent.name != "voice")
        h = hashlib.sha1(b"".join(x.name.encode() + x.read_bytes() for x in files)).hexdigest()[:12]
        r = done.get(d.name, {})
        if r.get("sha") == h and (r.get("ok") or r.get("reject") or r.get("tries", 0) >= 3):
            continue
        out.append((d.name, h))
    return out


def record(cid, h, fn):
    done = load(DONE, {})
    old = done.get(cid, {})
    rec = {"sha": h, "tries": (old.get("tries", 0) if old.get("sha") == h else 0) + 1, "at": NOW.isoformat(timespec="minutes")}
    bad = 0
    try:
        rec.update(fn() or {})
        rec["ok"] = True
    except (Reject, KeyError, ValueError) as e:
        bad, rec["reject"] = 1, f"{type(e).__name__}: {e}"[:1200]
        log(f"   🔴 وقفت: {rec['reject']}")
    except Exception as e:
        bad, rec["error"] = 1, str(e)[-600:]
        log(f"   ❌ {str(e)[-500:]}")
    done[cid] = rec
    save(DONE, done)
    return bad


def main():
    """--due | --prep | --render K N | --finish | [من غير حاجة: الكل على جهاز واحد]"""
    a = sys.argv[1:]
    if "--due" in a:
        sys.exit(0 if todo() else 1)
    if "--render" in a:
        i = a.index("--render")
        render(int(a[i + 1]), int(a[i + 2]))
        return
    if "--finish" in a:
        st = load(work() / "state.json", None)
        if not st:
            sys.exit(1)                                  # التجهيز فشل واتسجّل قبل كده
        h = dict(todo()).get(st["cid"], "")

        def fn():
            cid, ep, vids, thumb = finish()
            publish(cid, ep, vids, thumb, bool(ep.get("preview")))
            return {"preview": bool(ep.get("preview"))}
        sys.exit(record(st["cid"], h, fn))
    t = todo()
    if not t:
        return
    cid, h = t[0]                                        # حلقة واحدة في كل تشغيلة
    log(f"📖 شخصيات من القرآن: {cid}")
    if "--prep" in a:
        shutil.rmtree(work(), ignore_errors=True)
        try:
            prep(cid)
        except Exception:
            record(cid, h, lambda: (_ for _ in ()).throw(sys.exc_info()[1]))
            shutil.rmtree(work(), ignore_errors=True)
            sys.exit(1)
        return

    def full():
        shutil.rmtree(work(), ignore_errors=True)
        prep(cid)
        render(0, 1)
        c, ep, vids, thumb = finish()
        publish(c, ep, vids, thumb, bool(ep.get("preview")))
        return {"preview": bool(ep.get("preview"))}
    sys.exit(record(cid, h, full))


if __name__ == "__main__":
    main()
