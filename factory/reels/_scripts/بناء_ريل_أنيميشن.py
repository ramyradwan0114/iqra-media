# -*- coding: utf-8 -*-
"""قالب «أنيميشن» لريلز «أرقام من القرآن» — اقرأ (16/12/2026، فكرة فيديو مثقال).
مشهد ليل: نجوم + هلال + فوانيس بتتمرجح + قباب ومآذن بتطلع من تحت. مفيش رسم لأي شخص.
  1) السؤال: «كام مرة ذكر القرآن «فرح»؟» كلمة كلمة
  2) العدّاد بيعدّ لحد الرقم + كروت ورق قد عدد الآيات بتتقلب واحد واحد
  3) الآية على ورقة بتتفرد، والكلمات بتنوّر بالتوالي على طول التلاوة
  4) الختام: لوجو اقرأ
الاستخدام (من فولدر _hf):  python ..\\_scripts\\بناء_ريل_أنيميشن.py <slug> [lang ...]
كل البيانات من نفس مصادر القالب العادي (numbers.json + translations.json + التلاوة). مفيش نص ديني مكتوب هنا.
"""
import html, importlib.util, json, os, random, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("base", HERE / "بناء_الريل.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)          # TOPICS, ROOT_AR, UI, FONTS, ICON, REELS, HF

# ٢٢ ديسمبر (رامي): نسخ بشيوخ تانيين للتطبيق — IQRA_RECITER=2/9/6 (أرقام Quran.com زي الرسومات)
# التلاوة من _data/audio/r<رقم>/ (بيجيبها أرقام_بالشيوخ.py)، والمشروع _hf/<slug>-anim-ar-r<رقم>
RECITER = os.environ.get("IQRA_RECITER", "").strip()
RSUF = f"-r{RECITER}" if RECITER else ""
RNAME = {"2": "عبد الباسط عبد الصمد (Quran.com)", "9": "محمد صديق المنشاوي (Quran.com)",
         "6": "محمود خليل الحصري (EveryAyah)"}
if RECITER:
    base.UI["ar"]["src"] = "المصدر: Quran.com · تلاوة " + RNAME[RECITER]


def AUDIO(mp3):
    return base.REELS / "_data" / "audio" / (f"r{RECITER}" if RECITER else "") / mp3


def DUR(mp3):
    return json.loads(AUDIO("durations.json").read_text(encoding="utf-8"))[mp3]

# جمل الواجهة الجديدة بس (مش آيات). {root} = الجذر
Q = {
    "ar": "كام مرة ذكر القرآن كلمات من جذر",
    "en": "How many times does the Quran use the root",
    "id": "Berapa kali Al-Qur'an menyebut akar",
    "ur": "قرآن میں اس مادّے کے الفاظ کتنی بار آئے؟",
    "tr": "Kur'an bu kökü kaç kez kullanır?",
    "fr": "Combien de fois le Coran emploie la racine",
}
CTA = {"ar": "اقرأ الآيات كلها في تطبيق اقرأ", "en": "Read all the verses in the Iqra app",
       "id": "Baca semua ayatnya di aplikasi Iqra", "ur": "تمام آیات اقرأ ایپ میں پڑھیں",
       "tr": "Tüm ayetleri Iqra uygulamasında oku", "fr": "Lis tous les versets dans l'application Iqra"}


MAPT = {"ar": "في {s} سورة من 114", "en": "in {s} of the 114 surahs", "id": "dalam {s} dari 114 surah",
        "ur": "114 میں سے {s} سورتوں میں", "tr": "114 surenin {s} tanesinde", "fr": "dans {s} des 114 sourates"}

AR_LETTERS = "ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي".split()
_FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ئ": "ي", "ؤ": "و", "ة": "ه"})


def letters_of(word):
    """حروف الكلمة الأساسية من غير تشكيل (همزات على كرسي → حرف الكرسي، ة → ه)."""
    import re
    w = re.sub(r"[^ء-غف-ي]", "", word.replace("ٱ", "ا")).translate(_FOLD)
    return [c for c in AR_LETTERS if c in w]


def stars_html(n=70, seed=7):
    r = random.Random(seed)
    out = []
    for i in range(n):
        x, y, s = r.uniform(40, 1040), r.uniform(60, 1100), r.choice([3, 4, 5, 6])
        out.append(f'<i class="st" style="left:{x:.0f}px;top:{y:.0f}px;width:{s}px;height:{s}px"></i>')
    return "".join(out)


SKYLINE = """<svg class="sky" viewBox="0 0 1080 520" preserveAspectRatio="none">
<defs><linearGradient id="gd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d3b2c"/><stop offset="1" stop-color="#03140e"/></linearGradient></defs>
<g fill="url(#gd)" stroke="rgba(230,191,108,.55)" stroke-width="3">
<rect x="70" y="120" width="44" height="400"/><path d="M70 120 L92 60 L114 120Z"/><circle cx="92" cy="52" r="7" fill="#e6bf6c" stroke="none"/>
<rect x="966" y="120" width="44" height="400"/><path d="M966 120 L988 60 L1010 120Z"/><circle cx="988" cy="52" r="7" fill="#e6bf6c" stroke="none"/>
<path d="M300 520 L300 300 Q300 170 540 130 Q780 170 780 300 L780 520Z"/>
<path d="M150 520 L150 380 Q150 300 230 280 Q310 300 310 380 L310 520Z"/>
<path d="M770 520 L770 380 Q770 300 850 280 Q930 300 930 380 L930 520Z"/>
<rect x="0" y="470" width="1080" height="50"/>
</g>
<g fill="rgba(247,226,166,.75)">
<path d="M500 520 L500 420 Q540 370 580 420 L580 520Z"/><path d="M380 520 L380 440 Q410 405 440 440 L440 520Z"/><path d="M640 520 L640 440 Q670 405 700 440 L700 520Z"/>
</g>
<path d="M540 92 L540 130" stroke="#e6bf6c" stroke-width="4"/><circle cx="540" cy="84" r="10" fill="#e6bf6c"/>
</svg>"""

LANTERN = """<div class="lan" style="left:{x}px"><div class="rope" style="height:{h}px"></div>
<svg viewBox="0 0 80 130" width="80" height="130"><path d="M25 10 L55 10 L62 28 L18 28Z" fill="#c9a34f"/>
<path d="M18 28 Q8 70 22 104 L58 104 Q72 70 62 28Z" fill="rgba(247,226,166,.85)" stroke="#c9a34f" stroke-width="4"/>
<path d="M40 30 L40 104 M22 66 L58 66" stroke="#c9a34f" stroke-width="3"/><path d="M22 104 L58 104 L48 120 L32 120Z" fill="#c9a34f"/></svg></div>"""



def build_shell(slug, lang, mp3):
    proj = base.HF / f"{slug}-anim-{lang}{RSUF}"
    shutil.copytree(base.HF / "khasara", proj, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("index.html", "node_modules", "renders", "snapshots", ".hyperframes"))
    (proj / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    for f in ["amiri-quran-arabic-400-normal.woff2", "cairo-arabic-700-normal.woff2", "cairo-latin-700-normal.woff2",
              "cairo-latin-ext-700-normal.woff2", "cairo-arabic-400-normal.woff2", "cairo-latin-400-normal.woff2",
              "cairo-latin-ext-400-normal.woff2"]:
        shutil.copy(base.FONTS / f, proj / "assets" / "fonts" / f)
    shutil.copy(base.ICON, proj / "assets" / "icon.png")
    shutil.copy(AUDIO(mp3), proj / "assets" / "recitation.mp3")
    return proj, None


def page_head(ui, vsize, cols=7, lang="ar", cw=74, ch=92, cf=44):
    return f"""<!doctype html>
<html lang="{lang}" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:'AmiriQ';src:url(assets/fonts/amiri-quran-arabic-400-normal.woff2) format('woff2')}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-arabic-700-normal.woff2) format('woff2');font-weight:700;unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-700-normal.woff2) format('woff2');font-weight:700;unicode-range:U+0000-00FF,U+2000-206F}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-ext-700-normal.woff2) format('woff2');font-weight:700;unicode-range:U+0100-02BA,U+1E00-1EFF}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-arabic-400-normal.woff2) format('woff2');font-weight:400;unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-400-normal.woff2) format('woff2');font-weight:400;unicode-range:U+0000-00FF,U+2000-206F}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-ext-400-normal.woff2) format('woff2');font-weight:400;unicode-range:U+0100-02BA,U+1E00-1EFF}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#020c09}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:'CairoX',sans-serif;color:#f6efd9;
  background:linear-gradient(180deg,#04140f 0%,#0b3426 45%,#082a1f 70%,#020c09 100%)}}
.st{{position:absolute;border-radius:50%;background:#fff6d8;box-shadow:0 0 10px #fff2c0}}
.moon{{position:absolute;left:760px;top:250px;width:170px;height:170px;border-radius:50%;box-shadow:-34px 16px 0 0 #f3d98d;filter:drop-shadow(0 0 30px rgba(243,217,141,.6))}}
.sky{{position:absolute;left:0;bottom:0;width:1080px;height:520px}}
.lan{{position:absolute;top:0;transform-origin:40px 0}}
.rope{{width:3px;margin-left:38px;background:#c9a34f}}
.lan svg{{display:block;filter:drop-shadow(0 0 26px rgba(247,226,166,.7))}}
.badge{{position:absolute;top:330px;left:0;width:1080px;display:flex;justify-content:center;align-items:center;gap:18px;direction:ltr}}
.badge img{{width:80px;height:80px;border-radius:20px}}
.badge b{{font-size:42px;color:#e6bf6c}}
.stage{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.center{{position:absolute;left:140px;width:800px;top:0;height:1920px;padding:420px 0 560px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.q{{font-size:76px;font-weight:700;line-height:1.35;direction:{ui['dir']}}}
.qw{{display:inline-block}}
.root{{margin-top:24px;font-size:150px;font-weight:700;color:#f7e2a6;text-shadow:0 0 50px rgba(247,226,166,.55);direction:rtl}}
.num{{font-size:{300 if cw >= 50 else 210}px;font-weight:700;line-height:1;background:linear-gradient(180deg,#fff3c4,#e0aa44);-webkit-background-clip:text;background-clip:text;color:transparent;direction:ltr}}
.times{{font-size:70px;font-weight:700;color:#e6bf6c;margin-top:-10px}}
.grid{{margin-top:36px;display:grid;grid-template-columns:repeat({cols},{cw}px);gap:{max(6, cw // 5)}px;justify-content:center;perspective:800px;direction:rtl}}
.cd{{width:{cw}px;height:{ch}px}}
.cin{{position:relative;width:100%;height:100%;transform-style:preserve-3d}}
.cin b{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;border-radius:{max(6, cw // 6)}px;backface-visibility:hidden;font-size:{cf}px}}
.cin .f{{background:#efe2bf;color:#7a5b1f;box-shadow:0 6px 18px rgba(0,0,0,.4)}}
.cin .k{{background:linear-gradient(180deg,#f7e2a6,#c9a34f);color:#0b3426;transform:rotateY(180deg)}}
.inv{{margin-top:22px;font-size:56px;color:#f6efd9;direction:{ui['dir']}}}
.map{{display:grid;grid-template-columns:repeat(12,52px);gap:10px;direction:rtl}}
.sc{{width:52px;height:52px;border-radius:10px;background:rgba(239,226,191,.12);border:2px solid rgba(230,191,108,.25)}}
.sc.on{{background:rgba(239,226,191,.12)}}
.paper{{position:relative;width:860px;padding:70px 56px 60px;border-radius:30px;background:linear-gradient(180deg,#f5ead0,#e7d5a8);color:#3b2a0c;
  box-shadow:0 30px 80px rgba(0,0,0,.55),inset 0 0 0 6px rgba(201,163,79,.55);transform-origin:50% 0}}
.verse{{font-family:'AmiriQ',serif;font-size:{vsize}px;line-height:1.9;direction:rtl;text-align:center}}
.w{{display:inline-block;opacity:.18}}
.w.hit{{color:#9a6a00}}
.where{{margin-top:18px;font-size:46px;font-weight:700;color:#8a6420;direction:rtl}}
.trans{{margin-top:26px;font-size:40px;line-height:1.5;color:#4a3815;direction:{ui['dir']}}}
.src{{margin-top:22px;font-size:26px;color:#6b5527;direction:{ui['dir']}}}
.outro{{position:absolute;left:0;top:0;width:1080px;height:1920px;padding-bottom:420px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px}}
.outro img{{width:250px;height:250px;border-radius:58px;box-shadow:0 20px 90px rgba(230,191,108,.45)}}
.outro b{{font-size:82px;color:#f7e2a6}}
.outro s{{text-decoration:none;font-size:46px;color:#f6efd9;direction:{ui['dir']}}}
</style>
"""


def background_html(D):
    lantern = "".join(LANTERN.format(x=x, h=h) for x, h in ((150, 120), (470, 60), (800, 150)))
    return f"""  <div id="bg" class="clip stage" data-start="0" data-duration="{D}" data-track-index="0">
    {stars_html()}
    <div class="moon" id="moon"></div>
    {lantern}
    {SKYLINE}
  </div>
"""


def background_js(D):
    return f"""// خلفية: القباب بتطلع، الهلال، النجوم بتلمع، الفوانيس بتتمرجح
tl.fromTo(".sky", {{ y: 260 }}, {{ y: 0, duration: 1.4, ease: "power3.out" }}, 0);
tl.fromTo("#moon", {{ opacity: 0, scale: .6 }}, {{ opacity: 1, scale: 1, duration: 1.2, ease: "power2.out" }}, .3);
tl.fromTo(".lan", {{ y: -220 }}, {{ y: 0, duration: 1.1, ease: "back.out(1.4)", stagger: .15 }}, .1);
document.querySelectorAll(".lan").forEach((el, i) => {{
  tl.fromTo(el, {{ rotation: -5 + i * 2 }}, {{ rotation: 5 - i * 2, duration: 1.6, ease: "sine.inOut", yoyo: true, repeat: Math.floor({D} / 1.6) }}, 1.2);
}});
document.querySelectorAll(".st").forEach((el, i) => {{
  tl.fromTo(el, {{ opacity: .2 }}, {{ opacity: 1, duration: .9 + (i % 5) * .2, yoyo: true, repeat: Math.floor({D} / 1.2), ease: "sine.inOut" }}, (i % 9) * .15);
}});
"""


def build(slug, lang):
    topic, key, mp3 = base.TOPICS[slug]
    nums = json.loads((base.REELS / topic / "numbers.json").read_text(encoding="utf-8"))
    ver = next(v for v in nums["verses"] if v["key"] == key)
    ui = base.UI[lang]
    trans = ""
    if lang != "ar":
        trans = json.loads((base.REELS / "_data" / "translations.json").read_text(encoding="utf-8"))["verses"][key][lang]
    proj = base.HF / f"{slug}-anim-{lang}{RSUF}"
    shutil.copytree(base.HF / "khasara", proj, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("index.html", "node_modules", "renders", "snapshots", ".hyperframes"))
    (proj / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    for f in ["amiri-quran-arabic-400-normal.woff2", "cairo-arabic-700-normal.woff2", "cairo-latin-700-normal.woff2",
              "cairo-latin-ext-700-normal.woff2", "cairo-arabic-400-normal.woff2", "cairo-latin-400-normal.woff2",
              "cairo-latin-ext-400-normal.woff2"]:
        shutil.copy(base.FONTS / f, proj / "assets" / "fonts" / f)
    shutil.copy(base.ICON, proj / "assets" / "icon.png")
    shutil.copy(AUDIO(mp3), proj / "assets" / "recitation.mp3")
    dur = DUR(mp3)

    n, v = nums["counts"]["words"], nums["counts"]["verses"]
    root = base.ROOT_AR[topic]
    words = ver["text_uthmani"].split()
    hits = set(ver["matched_words"])
    vsize = 104 if len(words) <= 5 else 88 if len(words) <= 8 else 74 if len(words) <= 13 else 62
    verse_html = " ".join(
        f'<span class="w{" hit" if w in hits else ""}" id="w{i}">{html.escape(w)}</span>' for i, w in enumerate(words))
    qwords = Q[lang].split()
    q_html = " ".join(f'<span class="qw">{html.escape(w)}</span>' for w in qwords)
    # ٢٤ ديسمبر (رامي): المربعات = الرقم المكتوب بالظبط (مربع لكل مرة، مش لكل آية)، والعدّاد بيزيد مع كل مربع بينوّر
    if n <= 28:
        cw, gap, cols = 74, 14, 4 if n <= 12 else 7
    elif n <= 72:
        cw, gap, cols = 50, 10, 12
    elif n <= 160:
        cw, gap, cols = 38, 7, 16
    else:                                      # أرقام كبيرة: أكبر مربع يدخل في 800 × 470
        for cw in range(34, 7, -1):
            gap = max(3, cw // 5)
            cols = (800 + gap) // (cw + gap)
            if -(-n // cols) * (int(cw * 1.24) + gap) <= 470:
                break
    ch, cf = int(cw * 1.24), int(cw * .6)
    f_, k_ = ("?", "✦") if cw >= 24 else ("", "")
    cards = f'<div class="cd"><div class="cin"><b class="f">{f_}</b><b class="k">{k_}</b></div></div>' * n
    SPAN = 2.3                                 # المربعات كلها بتتقلب في المدة دي

    surahs = sorted({int(x["key"].split(":")[0]) for x in nums["verses"]})
    cells = "".join(f'<i class="sc{" on" if i in surahs else ""}" data-s="{i}"></i>' for i in range(1, 115))

    # التوقيت (ثواني)
    T_COUNT, T_MAP = 4.6, 9.4
    T_VERSE = T_MAP + 3.6
    T_AUDIO = T_VERSE + 0.9
    T_OUT = T_AUDIO + dur + 1.0
    D = round(T_OUT + 3.0, 2)
    per = dur / max(len(words), 1)

    lantern = "".join(LANTERN.format(x=x, h=h) for x, h in ((150, 120), (470, 60), (800, 150)))

    page = f"""<!doctype html>
<html lang="{lang}" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
@font-face{{font-family:'AmiriQ';src:url(assets/fonts/amiri-quran-arabic-400-normal.woff2) format('woff2')}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-arabic-700-normal.woff2) format('woff2');font-weight:700;unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-700-normal.woff2) format('woff2');font-weight:700;unicode-range:U+0000-00FF,U+2000-206F}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-ext-700-normal.woff2) format('woff2');font-weight:700;unicode-range:U+0100-02BA,U+1E00-1EFF}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-arabic-400-normal.woff2) format('woff2');font-weight:400;unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-400-normal.woff2) format('woff2');font-weight:400;unicode-range:U+0000-00FF,U+2000-206F}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-ext-400-normal.woff2) format('woff2');font-weight:400;unicode-range:U+0100-02BA,U+1E00-1EFF}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#020c09}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:'CairoX',sans-serif;color:#f6efd9;
  background:linear-gradient(180deg,#04140f 0%,#0b3426 45%,#082a1f 70%,#020c09 100%)}}
.st{{position:absolute;border-radius:50%;background:#fff6d8;box-shadow:0 0 10px #fff2c0}}
.moon{{position:absolute;left:760px;top:250px;width:170px;height:170px;border-radius:50%;box-shadow:-34px 16px 0 0 #f3d98d;filter:drop-shadow(0 0 30px rgba(243,217,141,.6))}}
.sky{{position:absolute;left:0;bottom:0;width:1080px;height:520px}}
.lan{{position:absolute;top:0;transform-origin:40px 0}}
.rope{{width:3px;margin-left:38px;background:#c9a34f}}
.lan svg{{display:block;filter:drop-shadow(0 0 26px rgba(247,226,166,.7))}}
.badge{{position:absolute;top:330px;left:0;width:1080px;display:flex;justify-content:center;align-items:center;gap:18px;direction:ltr}}
.badge img{{width:80px;height:80px;border-radius:20px}}
.badge b{{font-size:42px;color:#e6bf6c}}
.stage{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.center{{position:absolute;left:140px;width:800px;top:0;height:1920px;padding:420px 0 560px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.q{{font-size:76px;font-weight:700;line-height:1.35;direction:{ui['dir']}}}
.qw{{display:inline-block}}
.root{{margin-top:24px;font-size:150px;font-weight:700;color:#f7e2a6;text-shadow:0 0 50px rgba(247,226,166,.55);direction:rtl}}
.num{{font-size:{300 if n <= 72 else 210}px;font-weight:700;line-height:1;background:linear-gradient(180deg,#fff3c4,#e0aa44);-webkit-background-clip:text;background-clip:text;color:transparent;direction:ltr}}
.times{{font-size:70px;font-weight:700;color:#e6bf6c;margin-top:-10px}}
.grid{{margin-top:36px;display:grid;grid-template-columns:repeat({cols},{cw}px);gap:{gap}px;justify-content:center;perspective:800px;direction:rtl}}
.cd{{width:{cw}px;height:{ch}px}}
.cin{{position:relative;width:100%;height:100%;transform-style:preserve-3d}}
.cin b{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;border-radius:{max(6, cw // 6)}px;backface-visibility:hidden;font-size:{cf}px}}
.cin .f{{background:#efe2bf;color:#7a5b1f;box-shadow:0 6px 18px rgba(0,0,0,.4)}}
.cin .k{{background:linear-gradient(180deg,#f7e2a6,#c9a34f);color:#0b3426;transform:rotateY(180deg)}}
.inv{{margin-top:22px;font-size:56px;color:#f6efd9;direction:{ui['dir']}}}
.inv b{{color:#f7e2a6}}
.map{{display:grid;grid-template-columns:repeat(12,52px);gap:10px;direction:rtl}}
.sc{{width:52px;height:52px;border-radius:10px;background:rgba(239,226,191,.12);border:2px solid rgba(230,191,108,.25)}}
.sc.on{{background:rgba(239,226,191,.12)}}
.paper{{position:relative;width:860px;padding:70px 56px 60px;border-radius:30px;background:linear-gradient(180deg,#f5ead0,#e7d5a8);color:#3b2a0c;
  box-shadow:0 30px 80px rgba(0,0,0,.55),inset 0 0 0 6px rgba(201,163,79,.55);transform-origin:50% 0}}
.verse{{font-family:'AmiriQ',serif;font-size:{vsize}px;line-height:1.9;direction:rtl;text-align:center}}
.w{{display:inline-block;opacity:.18}}
.w.hit{{color:#9a6a00}}
.where{{margin-top:18px;font-size:46px;font-weight:700;color:#8a6420;direction:rtl}}
.trans{{margin-top:26px;font-size:40px;line-height:1.5;color:#4a3815;direction:{ui['dir']}}}
.src{{margin-top:22px;font-size:26px;color:#6b5527;direction:{ui['dir']}}}
.outro{{position:absolute;left:0;top:0;width:1080px;height:1920px;padding-bottom:420px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px}}
.outro img{{width:250px;height:250px;border-radius:58px;box-shadow:0 20px 90px rgba(230,191,108,.45)}}
.outro b{{font-size:82px;color:#f7e2a6}}
.outro s{{text-decoration:none;font-size:46px;color:#f6efd9;direction:{ui['dir']}}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  <div id="bg" class="clip stage" data-start="0" data-duration="{D}" data-track-index="0">
    {stars_html()}
    <div class="moon" id="moon"></div>
    {lantern}
    {SKYLINE}
  </div>
  <div id="badge" class="clip stage" data-start="0" data-duration="{T_OUT}" data-track-index="1">
    <div class="badge"><img src="assets/icon.png" alt=""/><b>{html.escape(ui['app'])}</b></div>
  </div>
  <div id="s1" class="clip stage" data-start="0" data-duration="{T_COUNT}" data-track-index="2">
    <div class="center"><div class="q">{q_html}</div><div class="root" id="root1">«{root}»</div></div>
  </div>
  <div id="s2" class="clip stage" data-start="{T_COUNT - 0.1}" data-duration="{round(T_MAP - T_COUNT + 0.2, 2)}" data-track-index="2">
    <div class="center"><div class="num" id="num">0</div><div class="times">{html.escape(ui['times'])}</div>
      <div class="grid">{cards}</div><div class="inv">{html.escape(ui['inv'].format(v=v))}</div></div>
  </div>
  <div id="s2b" class="clip stage" data-start="{T_MAP - 0.1}" data-duration="{round(T_VERSE - T_MAP + 0.2, 2)}" data-track-index="2">
    <div class="center"><div class="map">{cells}</div><div class="inv" id="mapt">{html.escape(MAPT[lang]).format(s=f'<b id="mapn">{len(surahs)}</b>')}</div></div>
  </div>
  <div id="s3" class="clip stage" data-start="{T_VERSE}" data-duration="{round(T_OUT - T_VERSE, 2)}" data-track-index="2">
    <div class="center"><div class="paper" id="paper">
      <div class="verse">{verse_html}</div>
      <div class="where">﴿ {html.escape(ver['surah'])} : {ver['ayah']} ﴾</div>
      {'<div class="trans" id="trans">' + html.escape(trans) + '</div>' if trans else ''}
      <div class="src">{html.escape(ui['src'])}</div>
    </div></div>
  </div>
  <div id="s4" class="clip stage" data-start="{T_OUT}" data-duration="{round(D - T_OUT, 2)}" data-track-index="2">
    <div class="outro" id="ot"><img src="assets/icon.png" alt=""/><b>{html.escape(ui['app'])}</b><s>{html.escape(CTA[lang])}</s></div>
  </div>
  <audio id="recit" src="assets/recitation.mp3" data-start="{T_AUDIO}" data-duration="{dur}" data-track-index="3"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
// خلفية: القباب بتطلع، الهلال، النجوم بتلمع، الفوانيس بتتمرجح
tl.fromTo(".sky", {{ y: 260 }}, {{ y: 0, duration: 1.4, ease: "power3.out" }}, 0);
tl.fromTo("#moon", {{ opacity: 0, scale: .6 }}, {{ opacity: 1, scale: 1, duration: 1.2, ease: "power2.out" }}, .3);
tl.fromTo(".lan", {{ y: -220 }}, {{ y: 0, duration: 1.1, ease: "back.out(1.4)", stagger: .15 }}, .1);
document.querySelectorAll(".lan").forEach((el, i) => {{
  tl.fromTo(el, {{ rotation: -5 + i * 2 }}, {{ rotation: 5 - i * 2, duration: 1.6, ease: "sine.inOut", yoyo: true, repeat: Math.floor({D} / 1.6) }}, 1.2);
}});
document.querySelectorAll(".st").forEach((el, i) => {{
  tl.fromTo(el, {{ opacity: .2 }}, {{ opacity: 1, duration: .9 + (i % 5) * .2, yoyo: true, repeat: Math.floor({D} / 1.2), ease: "sine.inOut" }}, (i % 9) * .15);
}});
// 1) السؤال كلمة كلمة
tl.fromTo(".qw", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: .35, stagger: .16, ease: "back.out(1.6)" }}, .6);
tl.fromTo("#root1", {{ opacity: 0, scale: .5 }}, {{ opacity: 1, scale: 1, duration: .6, ease: "back.out(1.8)" }}, 1.9);
tl.to("#s1 .center", {{ opacity: 0, y: -60, duration: .4 }}, {T_COUNT - 0.45});
// 2) العدّاد + الكروت
// العدّاد: textContent بيتحسب مع كل seek (من غير onUpdate، عشان الرندر فريم فريم)
tl.fromTo("#num", {{ textContent: 0 }}, {{ textContent: {n}, snap: {{ textContent: 1 }}, duration: {SPAN}, ease: "none" }}, {round(T_COUNT + 0.8, 2)});
tl.fromTo("#s2 .center", {{ opacity: 0, y: 50 }}, {{ opacity: 1, y: 0, duration: .5 }}, {T_COUNT});
tl.fromTo(".cin", {{ rotationY: 0 }}, {{ rotationY: 180, duration: .45, stagger: {round(SPAN / max(n, 1), 5)}, ease: "power2.inOut" }}, {T_COUNT + 0.6});
tl.fromTo("#s2 .inv", {{ opacity: 0 }}, {{ opacity: 1, duration: .5 }}, {round(T_COUNT + 3.0, 2)});
tl.to("#s2 .center", {{ opacity: 0, scale: .92, duration: .4 }}, {T_MAP - 0.4});
// خريطة المصحف: 114 مربع، والسور اللي فيها الجذر بتنوّر بالترتيب
tl.fromTo("#s2b .center", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: .45 }}, {T_MAP});
tl.to(".sc.on", {{ backgroundColor: "#f0cf7a", borderColor: "#fff1c2", boxShadow: "0 0 18px rgba(247,226,166,.9)", duration: .25, stagger: {round(2.0 / max(len(surahs), 1), 3)} }}, {T_MAP + 0.5});
tl.fromTo("#mapt", {{ opacity: 0 }}, {{ opacity: 1, duration: .4 }}, {T_MAP + 0.2});
tl.fromTo("#mapn", {{ textContent: 0 }}, {{ textContent: {len(surahs)}, snap: {{ textContent: 1 }}, duration: 2.0, ease: "none" }}, {round(T_MAP + 0.6, 2)});
tl.to("#s2b .center", {{ opacity: 0, duration: .35 }}, {T_VERSE - 0.35});
// 3) الورقة بتتفرد والكلمات بتنوّر مع التلاوة
tl.fromTo("#paper", {{ scaleY: 0, opacity: 0 }}, {{ scaleY: 1, opacity: 1, duration: .8, ease: "power3.out" }}, {T_VERSE});
tl.to(".w", {{ opacity: 1, duration: .25, stagger: {round(per, 3)} }}, {T_AUDIO});
{'tl.fromTo("#trans", { opacity: 0 }, { opacity: 1, duration: .6 }, ' + str(round(T_AUDIO + dur * 0.4, 2)) + ');' if trans else ''}
tl.to("#s3 .center", {{ opacity: 0, duration: .4 }}, {T_OUT - 0.4});
// 4) الختام
tl.fromTo("#ot", {{ opacity: 0, scale: .85 }}, {{ opacity: 1, scale: 1, duration: .7, ease: "back.out(1.5)" }}, {T_OUT + 0.1});
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""
    (proj / "index.html").write_text(page, encoding="utf-8")
    return proj, D


def build_letters(slug="letters", lang="ar"):
    """حلقة «آية فيها كل الحروف»: دايرة الـ 28 حرف بتنوّر مع كلمات الآية (عربي بس)."""
    topic, key, mp3 = base.TOPICS[slug]
    nums = json.loads((base.REELS / topic / "numbers.json").read_text(encoding="utf-8"))
    ver = next(v for v in nums["verses"] if v["key"] == key)
    others = [v for v in nums["verses"] if v["key"] != key]
    ui = base.UI["ar"]
    proj, _ = build_shell(slug, lang, mp3)
    dur = DUR(mp3)
    words = ver["text_uthmani"].split()
    # أول كلمة بيظهر فيها كل حرف
    first = {}
    for i, w in enumerate(words):
        for c in letters_of(w):
            first.setdefault(c, i)
    assert len(first) == 28, f"الآية مش فيها الـ 28 حرف ({len(first)})"
    T_HOOK, T_TWO, T_CIRCLE = 0.0, 4.4, 8.6
    T_AUDIO = T_CIRCLE + 1.2
    T_OUT = T_AUDIO + dur + 1.2
    D = round(T_OUT + 3.0, 2)
    per = dur / len(words)
    import math
    R = 290
    circle = ""
    for k, c in enumerate(AR_LETTERS):
        a = -math.pi / 2 + 2 * math.pi * k / 28
        x, y = 540 + R * math.cos(a) - 36, 320 + R * math.sin(a) - 36
        circle += f'<b class="lt" id="L{k}" style="left:{x:.0f}px;top:{y:.0f}px">{c}</b>'
    light_js = "".join(
        f'tl.to("#L{AR_LETTERS.index(c)}", {{ backgroundColor: "#f0cf7a", color: "#0b3426", boxShadow: "0 0 26px rgba(247,226,166,.95)", scale: 1.12, duration: .3 }}, {round(T_AUDIO + i * per, 2)});\n'
        for c, i in first.items())
    order = sorted(first.items(), key=lambda kv: kv[1])
    cnt_js = "".join(f'tl.set("#lc", {{ textContent: "{n + 1}" }}, {round(T_AUDIO + i * per, 2)});\n' for n, (c, i) in enumerate(order))
    vw = " ".join(f'<span class="w">{html.escape(w)}</span>' for w in words)
    head, bg = page_head(ui, 52), background_html(D)
    page = head + f"""
<style>
.q{{font-size:78px}} .two{{display:flex;gap:30px;justify-content:center;margin-top:40px;direction:rtl}}
.ref{{padding:26px 34px;border-radius:24px;background:linear-gradient(180deg,#f5ead0,#e7d5a8);color:#3b2a0c;font-size:50px;font-weight:700;box-shadow:0 20px 60px rgba(0,0,0,.5)}}
.ring{{position:absolute;left:0;top:440px;width:1080px;height:660px}}
.lt{{position:absolute;width:72px;height:72px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:700;
  color:#f7e2a6;background:rgba(239,226,191,.08);border:2px solid rgba(230,191,108,.45)}}
.lc{{position:absolute;left:0;top:665px;width:1080px;text-align:center;direction:ltr}}
.lc b{{font-size:150px;font-weight:700;background:linear-gradient(180deg,#fff3c4,#e0aa44);-webkit-background-clip:text;background-clip:text;color:transparent}}
.lc s{{text-decoration:none;font-size:60px;color:#e6bf6c}}
.vstrip{{position:absolute;left:60px;width:960px;top:1110px;padding:26px 30px 90px;border-radius:28px;background:rgba(2,12,9,.78);border:2px solid rgba(230,191,108,.35);font-family:'AmiriQ',serif;font-size:35px;line-height:1.75;direction:rtl;text-align:center;color:#f1dba0}}
.vstrip .w{{opacity:.15}}
.where2{{position:absolute;left:0;width:1080px;top:1660px;text-align:center;font-size:44px;font-weight:700;color:#e6bf6c;direction:rtl}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  {bg}
  <div id="badge" class="clip stage" data-start="0" data-duration="{T_OUT}" data-track-index="1">
    <div class="badge"><img src="assets/icon.png" alt=""/><b>{html.escape(ui['app'])}</b></div></div>
  <div id="s1" class="clip stage" data-start="0" data-duration="{T_TWO}" data-track-index="2">
    <div class="center"><div class="q">{" ".join(f'<span class="qw">{w}</span>' for w in "آية واحدة فيها الـ 28 حرف كلهم؟".split())}</div></div></div>
  <div id="s2" class="clip stage" data-start="{T_TWO - 0.1}" data-duration="{round(T_CIRCLE - T_TWO + 0.2, 2)}" data-track-index="2">
    <div class="center"><div class="q">في القرآن كله آيتين بس</div>
      <div class="two"><div class="ref">﴿ {html.escape(others[0]['surah'])} : {others[0]['ayah']} ﴾</div><div class="ref">﴿ {html.escape(ver['surah'])} : {ver['ayah']} ﴾</div></div>
      <div class="inv" style="margin-top:40px">اسمع واحدة منهم</div></div></div>
  <div id="s3" class="clip stage" data-start="{T_CIRCLE}" data-duration="{round(T_OUT - T_CIRCLE, 2)}" data-track-index="2">
    <div class="ring">{circle}</div>
    <div class="lc"><b id="lc">0</b><s> / 28</s></div>
    <div class="vstrip">{vw}</div>
    <div class="where2">﴿ {html.escape(ver['surah'])} : {ver['ayah']} ﴾</div>
    <div class="src" style="position:absolute;left:0;width:1080px;top:1735px;text-align:center;color:#d9c79a">{html.escape(ui['src'])}</div>
  </div>
  <div id="s4" class="clip stage" data-start="{T_OUT}" data-duration="{round(D - T_OUT, 2)}" data-track-index="2">
    <div class="outro" id="ot"><img src="assets/icon.png" alt=""/><b>{html.escape(ui['app'])}</b><s>{html.escape(CTA['ar'])}</s></div></div>
  <audio id="recit" src="assets/recitation.mp3" data-start="{T_AUDIO}" data-duration="{dur}" data-track-index="3"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{background_js(D)}
tl.fromTo(".qw", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: .35, stagger: .18, ease: "back.out(1.6)" }}, .6);
tl.to("#s1 .center", {{ opacity: 0, y: -60, duration: .4 }}, {T_TWO - 0.45});
tl.fromTo("#s2 .center", {{ opacity: 0, y: 50 }}, {{ opacity: 1, y: 0, duration: .5 }}, {T_TWO});
tl.fromTo(".ref", {{ rotationY: 90 }}, {{ rotationY: 0, duration: .6, stagger: .5, ease: "back.out(1.4)" }}, {T_TWO + 0.6});
tl.to("#s2 .center", {{ opacity: 0, duration: .4 }}, {T_CIRCLE - 0.4});
tl.fromTo(".lt", {{ opacity: 0, scale: .3 }}, {{ opacity: 1, scale: 1, duration: .3, stagger: .03 }}, {T_CIRCLE});
tl.to(".vstrip .w", {{ opacity: 1, duration: .2, stagger: {round(per, 3)} }}, {T_AUDIO});
{light_js}{cnt_js}
tl.fromTo("#ot", {{ opacity: 0, scale: .85 }}, {{ opacity: 1, scale: 1, duration: .7, ease: "back.out(1.5)" }}, {T_OUT + 0.1});
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>
"""
    (proj / "index.html").write_text(page, encoding="utf-8")
    return proj, D


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    slug = sys.argv[1]
    for lang in (sys.argv[2:] or (["ar"] if slug == "letters" else list(base.UI))):
        p, d = build_letters(slug, lang) if slug == "letters" else build(slug, lang)
        print(p, d)
