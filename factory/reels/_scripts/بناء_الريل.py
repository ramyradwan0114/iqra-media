# -*- coding: utf-8 -*-
"""(16/12/2026: الكلام اتوسّط أفقي ورأسي — كان مزاح 60px شمال ومتثبت من فوق)
يبني مشاريع HyperFrames (9:16) لريلز «أرقام من القرآن» — اقرأ.
الاستخدام:  python بناء_الريل.py <slug> [lang ...]      مثال: python بناء_الريل.py khasara ar en
كل الأرقام والآيات بتتسحب من <الموضوع>\\numbers.json (من عدّ_القرآن.py) والترجمات من _data\\translations.json
(Quran.com). ولا نص ديني بيتكتب هنا بإيدي. جمل الواجهة (تحت) هي الوحيدة المكتوبة يدويًا — تتراجع قبل النشر.
"""
import json, shutil, sys, html
from pathlib import Path

REELS = Path(__file__).resolve().parent.parent
HF = REELS / "_hf"
FONTS = REELS.parent / "fonts"
ICON = REELS.parent / "icon-512.png"

# slug -> (اسم الموضوع، الآية المختارة، ملف الصوت)
TOPICS = {
    "rizq":    ("الرزق",    "51:22",  "051022.mp3"),
    "sabr":    ("الصبر",    "74:7",   "074007.mp3"),
    "khasara": ("الخسارة",  "103:2",  "103002.mp3"),
    "rahma":   ("الرحمة",   "1:3",    "001003.mp3"),
    "shukr":   ("الشكر",    "2:152",  "002152.mp3"),
    # دفعة 2 (14/12/2026)
    "maghfira": ("المغفرة", "14:41",  "014041.mp3"),
    "dhikr":    ("الذكر",   "33:41",  "033041.mp3"),
    # دفعة 3 (15/12/2026)
    "farah":    ("الفرح",   "10:58",  "010058.mp3"),
    "sidq": ("الصدق", "9:119", "009119.mp3"),
    "letters": ("كل الحروف", "48:29", "048029.mp3"),
    "qalb": ("القلب", "26:89", "026089.mp3"),
}
ROOT_AR = {"الرزق": "رزق", "الصبر": "صبر", "الخسارة": "خسر", "الرحمة": "رحم", "الشكر": "شكر", "المغفرة": "غفر", "الذكر": "ذكر", "الفرح": "فرح", "الصدق": "صدق", "القلب": "قلب"}

# جمل الواجهة (مش آيات). {n}=عدد الكلمات {v}=عدد الآيات
UI = {
    "ar": dict(dir="rtl", l1="ذكر القرآن كلمات من جذر", times="مرة", inv="في {v} آية", listen="اسمع واحدة منها",
               src="المصدر: Quran.com · تلاوة مشاري العفاسي (EveryAyah)", tr="", app="تطبيق اقرأ"),
    "en": dict(dir="ltr", l1="The Quran uses words from the root", times="times", inv="in {v} verses", listen="Listen to one of them",
               src="Source: Quran.com · Recitation: Mishary Alafasy (EveryAyah)", tr="Translation: Saheeh International", app="Iqra app"),
    "id": dict(dir="ltr", l1="Al-Qur'an menyebut kata dari akar", times="kali", inv="dalam {v} ayat", listen="Dengarkan salah satunya",
               src="Sumber: Quran.com · Bacaan: Mishary Alafasy (EveryAyah)", tr="Terjemahan: Kementerian Agama RI", app="Aplikasi Iqra"),
    "ur": dict(dir="rtl", l1="قرآن میں اس مادّے کے الفاظ", times="بار", inv="{v} آیات میں", listen="ان میں سے ایک سنیے",
               src="ماخذ: Quran.com · تلاوت: مشاری العفاسی (EveryAyah)", tr="ترجمہ: فتح محمد جالندھری", app="اقرأ ایپ"),
    "tr": dict(dir="ltr", l1="Kur'an'da şu kökten kelimeler geçer", times="kez", inv="{v} ayette", listen="Birini dinle",
               src="Kaynak: Quran.com · Tilavet: Mişari Alafasy (EveryAyah)", tr="Meal: Diyanet İşleri", app="Iqra uygulaması"),
    "fr": dict(dir="ltr", l1="Le Coran emploie des mots de la racine", times="fois", inv="dans {v} versets", listen="Écoute l'un d'eux",
               src="Source : Quran.com · Récitation : Mishary Alafasy (EveryAyah)", tr="Traduction : Muhammad Hamidullah", app="Application Iqra"),
}
SCRIPT_RTL_NUM = {"ar": True, "ur": True}


def arabic_digits(n):
    return "".join("٠١٢٣٤٥٦٧٨٩"[int(c)] for c in str(n))


def build(slug, lang):
    topic, key, mp3 = TOPICS[slug]
    nums = json.loads((REELS / topic / "numbers.json").read_text(encoding="utf-8"))
    ver = next(v for v in nums["verses"] if v["key"] == key)
    ui = UI[lang]
    trans = ""
    if lang != "ar":
        trans = json.loads((REELS / "_data" / "translations.json").read_text(encoding="utf-8"))["verses"][key][lang]

    proj = HF / f"{slug}-{lang}"
    shutil.copytree(HF / "khasara", proj, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("index.html", "node_modules", "renders", "snapshots", ".hyperframes"))
    (proj / "assets" / "fonts").mkdir(parents=True, exist_ok=True)
    for f in ["amiri-quran-arabic-400-normal.woff2", "cairo-arabic-700-normal.woff2", "cairo-latin-700-normal.woff2",
              "cairo-latin-ext-700-normal.woff2", "cairo-arabic-400-normal.woff2", "cairo-latin-400-normal.woff2",
              "cairo-latin-ext-400-normal.woff2"]:
        shutil.copy(FONTS / f, proj / "assets" / "fonts" / f)
    shutil.copy(ICON, proj / "assets" / "icon.png")
    shutil.copy(REELS / "_data" / "audio" / mp3, proj / "assets" / "recitation.mp3")

    # مدة الصوت من ffprobe (اتقاسَت قبل كده) — نقراها من ملف صغير
    dur = json.loads((REELS / "_data" / "audio" / "durations.json").read_text(encoding="utf-8"))[mp3]

    # الآية: نلوّن الكلمة المطابقة
    text = html.escape(ver["text_uthmani"])
    for w in sorted(set(ver["matched_words"]), key=len, reverse=True):
        text = text.replace(html.escape(w), f'<span class="hit">{html.escape(w)}</span>')
    nw = len(ver["text_uthmani"].split())
    vsize = 112 if nw <= 3 else 104 if nw <= 5 else 88 if nw <= 8 else 74

    t_listen, t_verse, t_audio = 4.3, 5.7, 6.0
    t_verse_end = t_audio + dur + 1.1
    D = round(t_verse_end + 2.7, 2)
    n = nums["counts"]["words"]; v = nums["counts"]["verses"]
    num_txt = arabic_digits(n) if SCRIPT_RTL_NUM.get(lang) and False else str(n)
    root = ROOT_AR[topic]
    surah_line = f'{ver["surah"]} : {ver["ayah"]}'

    page = f"""<!doctype html>
<html lang="{lang}" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face{{font-family:'AmiriQ';src:url(assets/fonts/amiri-quran-arabic-400-normal.woff2) format('woff2');font-weight:400}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-arabic-700-normal.woff2) format('woff2');font-weight:700;unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC,U+200C-200E}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-700-normal.woff2) format('woff2');font-weight:700;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+2000-206F,U+20AC}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-ext-700-normal.woff2) format('woff2');font-weight:700;unicode-range:U+0100-02BA,U+1E00-1E9F,U+1EF2-1EFF}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-arabic-400-normal.woff2) format('woff2');font-weight:400;unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFC,U+200C-200E}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-400-normal.woff2) format('woff2');font-weight:400;unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+2000-206F,U+20AC}}
@font-face{{font-family:'CairoX';src:url(assets/fonts/cairo-latin-ext-400-normal.woff2) format('woff2');font-weight:400;unicode-range:U+0100-02BA,U+1E00-1E9F,U+1EF2-1EFF}}
:root{{--gold:#e6bf6c;--gold2:#f7e2a6;--ink:#f6efd9;--g1:#14513c;--g2:#0a2a1f;--g3:#04150f}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:var(--g3)}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:'CairoX',sans-serif;color:var(--ink);
  background:radial-gradient(ellipse 90% 55% at 50% 38%,var(--g1) 0%,var(--g2) 55%,var(--g3) 100%)}}
.frame{{position:absolute;inset:26px;border:2px solid rgba(230,191,108,.35);border-radius:34px}}
.frame::after{{content:"";position:absolute;inset:12px;border:1px solid rgba(230,191,108,.18);border-radius:24px}}
.glow{{position:absolute;left:50%;top:880px;width:900px;height:900px;margin-left:-450px;border-radius:50%;
  background:radial-gradient(circle,rgba(230,191,108,.16),rgba(230,191,108,0) 65%)}}
.stage{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
.col{{position:absolute;left:180px;width:720px;top:0;height:1920px;padding:380px 0 300px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;direction:{ui['dir']}}}
.badge{{position:absolute;top:300px;left:0;width:1080px;display:flex;justify-content:center;align-items:center;gap:18px;direction:ltr}}
.badge img{{width:84px;height:84px;border-radius:20px;box-shadow:0 6px 30px rgba(0,0,0,.45)}}
.badge b{{font-size:44px;color:var(--gold);letter-spacing:.02em}}
.l1{{font-size:50px;font-weight:400;color:var(--ink);opacity:.92;line-height:1.35}}
.root{{margin-top:14px;font-size:125px;font-weight:700;color:var(--gold2);text-shadow:0 0 44px rgba(247,226,166,.45);line-height:1.15;direction:rtl}}
.num{{margin-top:6px;font-size:270px;font-weight:700;line-height:1;background:linear-gradient(180deg,#fff3c4,#e0aa44);-webkit-background-clip:text;background-clip:text;color:transparent;direction:ltr}}
.times{{font-size:78px;font-weight:700;color:var(--gold);line-height:1.1}}
.inv{{margin-top:18px;font-size:54px;font-weight:400;color:var(--ink);opacity:.9}}
.listen{{position:absolute;left:180px;width:720px;top:0;height:1920px;padding:380px 0 300px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:84px;font-weight:700;color:var(--gold2);line-height:1.3;direction:{ui['dir']};text-shadow:0 0 36px rgba(247,226,166,.35)}}
.versebox{{position:absolute;left:180px;width:720px;top:0;height:1920px;padding:380px 0 300px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.orn{{width:26px;height:26px;background:var(--gold);transform:rotate(45deg);margin:0 auto;opacity:.85}}
.verse{{margin:44px 0;font-family:'AmiriQ','CairoX',serif;font-size:{min(vsize,112)}px;line-height:1.85;color:#f1dba0;direction:rtl;text-shadow:0 0 40px rgba(230,191,108,.35)}}
.verse .hit{{color:#fff7d6;text-shadow:0 0 38px rgba(255,236,170,.95),0 0 8px rgba(255,236,170,.8)}}
.where{{font-size:54px;font-weight:700;color:var(--gold);direction:rtl;margin-top:6px}}
.trans{{margin-top:36px;font-size:46px;font-weight:400;line-height:1.5;color:var(--ink);opacity:.95;direction:{ui['dir']};max-width:720px}}
.trname{{margin-top:14px;font-size:32px;font-weight:400;color:var(--gold);opacity:.8;direction:{ui['dir']}}}
.src{{margin-top:40px;width:720px;text-align:center;font-size:30px;font-weight:400;color:var(--ink);opacity:.7;line-height:1.5;direction:{ui['dir']}}}
.outro{{position:absolute;left:0;top:0;height:1920px;justify-content:center;width:1080px;display:flex;flex-direction:column;align-items:center;gap:30px}}
.outro img{{width:260px;height:260px;border-radius:60px;box-shadow:0 20px 80px rgba(230,191,108,.35)}}
.outro b{{font-size:84px;color:var(--gold2);direction:{ui['dir']}}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  <div class="frame"></div><div class="glow"></div>

  <div id="badge" class="clip stage" data-start="0" data-duration="{t_verse_end}" data-track-index="0">
    <div class="badge"><img src="assets/icon.png" alt=""/><b>{html.escape(ui['app'])}</b></div>
  </div>

  <div id="hook" class="clip stage" data-start="0" data-duration="{t_listen}" data-track-index="1">
    <div class="col hk">
      <div class="l1">{html.escape(ui['l1'])}</div>
      <div class="root">«{root}»</div>
      <div class="num" id="num">{num_txt}</div>
      <div class="times">{html.escape(ui['times'])}</div>
      <div class="inv">{html.escape(ui['inv'].format(v=v))}</div>
    </div>
  </div>

  <div id="listen" class="clip stage" data-start="{t_listen - 0.1}" data-duration="{round(t_verse - t_listen + 0.4, 2)}" data-track-index="1">
    <div class="listen ls">{html.escape(ui['listen'])}</div>
  </div>

  <div id="verse" class="clip stage" data-start="{t_verse}" data-duration="{round(t_verse_end - t_verse, 2)}" data-track-index="1">
    <div class="versebox vb">
      <div class="orn"></div>
      <div class="verse" id="vtext">{text}</div>
      <div class="orn"></div>
      <div class="where">﴿ {html.escape(surah_line)} ﴾</div>
      {'<div class="trans" id="trans">' + html.escape(trans) + '</div><div class="trname">' + html.escape(ui['tr']) + '</div>' if trans else ''}
      <div class="src">{html.escape(ui['src'])}</div>
    </div>
  </div>

  <div id="outro" class="clip stage" data-start="{t_verse_end}" data-duration="{round(D - t_verse_end, 2)}" data-track-index="1">
    <div class="outro ot"><img src="assets/icon.png" alt=""/><b>{html.escape(ui['app'])}</b></div>
  </div>

  <audio id="recit" src="assets/recitation.mp3" data-start="{t_audio}" data-duration="{dur}" data-track-index="2"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#hook .hk", {{ y: 50, scale: .97 }}, {{ y: 0, scale: 1, duration: .6, ease: "power3.out" }}, 0);
tl.fromTo("#num", {{ scale: 1.22 }}, {{ scale: 1, duration: .7, ease: "back.out(1.6)" }}, 0);
tl.to("#hook .hk", {{ opacity: 0, y: -40, duration: .4, ease: "power2.in" }}, {t_listen - 0.45});
tl.fromTo("#listen .ls", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: .5, ease: "power3.out" }}, {t_listen});
tl.to("#listen .ls", {{ opacity: 0, duration: .3 }}, {t_verse - 0.1});
tl.fromTo("#verse .vb", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: .7, ease: "power3.out" }}, {t_verse});
{'tl.fromTo("#trans", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: .7, ease: "power2.out" }, ' + str(t_audio + 0.8) + ');' if trans else ''}
tl.fromTo("#verse .vb", {{ scale: 1 }}, {{ scale: 1.045, duration: {round(t_verse_end - t_verse - 0.9, 2)}, ease: "none" }}, {t_verse + 0.8});
tl.fromTo("#verse .src", {{ opacity: 0 }}, {{ opacity: .7, duration: .6 }}, {t_verse + 0.6});
tl.fromTo("#outro .ot", {{ opacity: 0, scale: .9 }}, {{ opacity: 1, scale: 1, duration: .7, ease: "back.out(1.4)" }}, {t_verse_end + 0.1});
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""
    (proj / "index.html").write_text(page, encoding="utf-8")
    return proj, D


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    slug = sys.argv[1]
    langs = sys.argv[2:] or list(UI)
    for l in langs:
        p, d = build(slug, l)
        print("built", p, f"{d}s")
