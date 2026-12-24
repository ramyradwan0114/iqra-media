# -*- coding: utf-8 -*-
"""عدّ جذور القرآن لريلز «أرقام من القرآن» — اقرأ.
المصدر الوحيد للنص: Quran.com (نفس نص المصحف جوه التطبيق)، محفوظ في _data\\quran_uthmani_qurancom.json.
ولا كلمة دينية مكتوبة من الذاكرة: كل الآيات بتتسحب من الملف.
الاستخدام:  python عدّ_القرآن.py            (بيكتب numbers.json لكل موضوع + طريقة_العد.md + مراجعة_يدوية.md)
ملحوظة: ممنوع أي ادعاء «إعجاز عددي» — أرقام ومواضع بس.
"""
import json, random, re, sys, datetime
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # store\reels
DATA = ROOT / "_data" / "quran_uthmani_qurancom.json"
QUL = ROOT.parent / "data" / "roots.json"
SURAHS = ROOT.parent / "data" / "surahList.js"
SEED = 20261214

TOPICS = [  # دفعة 2: (اسم الموضوع، الجذر). «نور» و«توبة» اتشالوا: جذرهم أجوف (و في النص) وQUL بيدمج «نار» مع «نور» و«تاب» مع «توب»، فالمطابقة مش ممكنة.
    ("العلم", "ع ل م"), ("المغفرة", "غ ف ر"), ("الذكر", "ذ ك ر"),
]

# كلمات بتطابق شكل الحروف بس جذرها حاجة تانية — اتراجعت واحدة واحدة وباستبعادها الأرقام بتطابق QUL بالظبط
FALSE_POSITIVES = {
    "لعلكم": "أداة الترجي «لعلّ» + كم",
    "لعلهم": "أداة الترجي «لعلّ» + هم",
    "ولعلكم": "«لعلّ»",
    "ولعلهم": "«لعلّ»",
    "أعملهم": "من «أعمال» (ع م ل)",
    "أعملكم": "من «أعمال» (ع م ل)",
    "عملكم": "من «عمل»",
    "عملهم": "من «عمل»",
    "لعملكم": "من «عمل»",
    "عملتم": "من «عمل»",
    "جعلكم": "من «جعل» (ج ع ل)",
    "لجعلكم": "من «جعل»",
    "وجعلكم": "من «جعل»",
    "ويجعلكم": "من «جعل»",
    "فجعلهم": "من «جعل»",
    "ونجعلهم": "من «جعل»",
    "نجعلهم": "من «جعل»",
    "نجعلهما": "من «جعل»",
    "لجعلهم": "من «جعل»",
    "جعلتم": "من «جعل»",
    "فجعلتم": "من «جعل»",
    "أجعلتم": "من «جعل»",
    "فعلتم": "من «فعل» (ف ع ل)",
    "أعجلتم": "من «عجل» (ع ج ل)",
    "استعجلتم": "من «عجل»",
}

norm = lambda w: re.sub(r"[^ء-غف-ي]", "", w.replace("ٱ", "ا"))  # نفس normWord في التطبيق (utils/wordCode.js)


def surah_names():
    txt = SURAHS.read_text(encoding="utf-8")
    return {int(i): n for i, n in re.findall(r'\{\s*id:\s*(\d+),\s*name:\s*t\("([^"]+)"\)', txt)}


ALT_FIRST = {"ذ": "[ذد]"}   # «ٱدَّكَرَ/مُّدَّكِرٖ» من ذكر بإدغام الذال في الدال (QUL بيعدّها)


def pattern(root, gap=1, pre=6, suf=4):
    a, b, c = root.split()
    a = ALT_FIRST.get(a, a)
    return re.compile(rf"^.{{0,{pre}}}{a}.{{0,{gap}}}{b}.{{0,{gap}}}{c}.{{0,{suf}}}$")


def main():
    verses = json.loads(DATA.read_text(encoding="utf-8"))["verses"]
    assert len(verses) == 6236, "نص ناقص"
    qul = {x["r"]: x for x in json.loads(QUL.read_text(encoding="utf-8"))["roots"]}
    names = surah_names()
    rnd = random.Random(SEED)
    today = datetime.date.today().isoformat()
    review = ["# مراجعة يدوية: 3 آيات عشوائية لكل موضوع", "",
              f"seed={SEED} | الكلمات المقصودة بين [ ]. النص حرفي من Quran.com. راجعها بعينك قبل أي نشر.", ""]
    summary = []

    for topic, root in TOPICS:
        pat = pattern(root)
        hits, per_verse, forms, skipped = 0, {}, Counter(), []
        for v in verses:
            for w in v["text_uthmani"].split():
                k = norm(w)
                if not pat.match(k):
                    continue
                if k in FALSE_POSITIVES:
                    skipped.append({"verse": v["verse_key"], "word": w, "reason": FALSE_POSITIVES[k]})
                    continue
                hits += 1
                forms[k] += 1
                per_verse.setdefault(v["verse_key"], []).append(w)
        q = qul.get(root, {})
        tie = {"qul_words": q.get("c"), "qul_verses": q.get("nk"),
               "words_match": hits == q.get("c"), "verses_match": len(per_verse) == q.get("nk"),
               "qul_first40_all_present": all(k in per_verse for k in q.get("k", []))}
        vlist = []
        by_key = {v["verse_key"]: v for v in verses}
        for key in per_verse:                       # ترتيب المصحف
            s, a = map(int, key.split(":"))
            vlist.append({"key": key, "surah": names.get(s, str(s)), "ayah": a,
                          "text_uthmani": by_key[key]["text_uthmani"], "matched_words": per_verse[key]})
        short = sorted(vlist, key=lambda x: (len(x["text_uthmani"].split()), x["key"]))[:3]
        out = {
            "topic": topic, "root": root,
            "counts": {"words": hits, "verses": len(per_verse), "surahs": len({k.split(":")[0] for k in per_verse})},
            "top_forms": [{"form": f, "count": c} for f, c in forms.most_common(12)],
            "tie_out_with_QUL": tie,
            "excluded_false_positives": skipped,
            "featured_verse_candidates": [{"key": x["key"], "surah": x["surah"], "ayah": x["ayah"],
                                           "text_uthmani": x["text_uthmani"]} for x in short],
            "verses": vlist,
            "source": {"text": "Quran.com (api.qurancdn.com/api/qdc/quran/verses/uthmani)", "roots": "QUL roots.json داخل التطبيق (للمقارنة فقط)",
                       "generated": today},
            "claims_policy": "أرقام ومواضع فقط. ممنوع إعجاز عددي أو شيفرة.",
        }
        d = ROOT / topic
        d.mkdir(parents=True, exist_ok=True)
        (d / "numbers.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        summary.append((topic, root, hits, len(per_verse), tie, [s["verse"] for s in skipped]))
        review.append(f"## {topic} ({root}) — {hits} كلمة في {len(per_verse)} آية")
        for x in rnd.sample(vlist, 3):
            t = x["text_uthmani"]
            for w in set(x["matched_words"]):
                t = t.replace(w, f"[{w}]")
            review.append(f"- **{x['surah']} : {x['ayah']}** ({x['key']}) — {t}")
        review.append("")

    (ROOT / "مراجعة_يدوية_دفعة2.md").write_text("\n".join(review), encoding="utf-8")
    print("| الموضوع | الجذر | كلمات | آيات | QUL كلمات/آيات | تطابق |")
    print("|---|---|---|---|---|---|")
    for t, r, h, v, tie, sk in summary:
        print(f"| {t} | {r} | {h} | {v} | {tie['qul_words']}/{tie['qul_verses']} | {'OK' if tie['words_match'] and tie['verses_match'] and tie['qul_first40_all_present'] else 'XX'} {('استبعاد: ' + ','.join(sk)) if sk else ''} |")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
