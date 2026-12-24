# ============================================================
#  «🧠 اختبر حفظك» — ريل أسئلة للصفحات (٣١ أكتوبر)
# ------------------------------------------------------------
#  python3 make_quiz.py spec.json
#  spec: {"date":"YYYY-MM-DD","surah":19,"ayah":25,
#         "text":"نص الآية بالحرف من Quran.com",
#         "audio":["Alafasy-019025.mp3"]}          (الصوت اختياري)
#  الآية على الشاشة ← «الآية دي من أنهي سورة؟» + ٤ اختيارات ← عدّاد ٥ ثواني
#  ← الإجابة تنوّر أخضر ← «⚔️ تحدّى صاحبك في تطبيق اقرأ».
#  الاختيارات الغلط بتتختار لوحدها من سور قريبة (من src/data/surahList.js).
#  الناتج: social/DATE-reel.mp4 (نفس اسم الريل اليومي) + social/DATE.jpg (الغلاف)
# ============================================================
import json, os, re, sys, random, subprocess
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_post as MP

SOCIAL = os.path.join(HERE, "social")
AUDIO = os.path.join(SOCIAL, "audio")
GOLD, CREAM, GREEN = MP.GOLD, (245, 240, 232), (46, 158, 107)


def surah_names():
    src = open(os.path.join(HERE, "..", "data", "surahList.js"), encoding="utf-8").read()
    return {int(i): n for i, n in re.findall(r'\{\s*id:\s*(\d+),\s*name:\s*t\("([^"]+)"\)', src)}


def toar(n):
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    MP.ensure_fonts()
    names = surah_names()
    sid, ayah, date = int(spec["surah"]), int(spec["ayah"]), spec["date"]
    rnd = random.Random(f"{date}-{sid}-{ayah}")
    near = [i for i in range(max(1, sid - 12), min(114, sid + 12) + 1) if i != sid]
    opts = rnd.sample(near, 3) + [sid]
    rnd.shuffle(opts)
    ans = opts.index(sid)
    W, H = 1080, 1920

    # ---------- الطبقات الثابتة ----------
    base = MP.brand_background(W, H).convert("RGBA")
    d = ImageDraw.Draw(base)
    MP.ctext(d, W / 2, 175, "اختبر حفظك", MP.fnt("amiri_b", 92), GOLD)
    MP.ctext(d, W / 2, 330, "الآية دي من أنهي سورة؟", MP.fnt("cairo_b", 58), CREAM)
    tx, tx_h = MP.layer_text(W, {"kind": "quran", "text": spec["text"]}, 560)
    base.alpha_composite(tx, (0, 430))
    oy = 430 + min(tx_h, 560) + 30
    boxes = []
    bw, bh, gap = 440, 130, 30
    for k, s in enumerate(opts):
        r_, c_ = divmod(k, 2)
        x1 = W / 2 + gap / 2 + bw if c_ == 0 else W / 2 - gap / 2  # RTL: الأول يمين
        x0 = x1 - bw
        y0 = oy + r_ * (bh + gap)
        boxes.append((x0, y0, x1, y0 + bh, f"سورة {names.get(s, s)}"))
    brand = MP.layer_brand(W, H, None, True)

    def frame(state, count=None):
        im = base.convert("RGB")  # الرسم الشفاف بيتمزج بس على صورة RGB
        dd = ImageDraw.Draw(im, "RGBA")
        for k, (x0, y0, x1, y1, label) in enumerate(boxes):
            if state == "reveal" and k == ans:
                dd.rounded_rectangle((x0, y0, x1, y1), 30, fill=GREEN + (255,), outline=GOLD + (255,), width=4)
                col = (255, 255, 255)
            elif state == "reveal":
                dd.rounded_rectangle((x0, y0, x1, y1), 30, fill=(255, 255, 255, 18), outline=(255, 255, 255, 60), width=2)
                col = (170, 170, 170)
            else:
                dd.rounded_rectangle((x0, y0, x1, y1), 30, fill=(255, 255, 255, 30), outline=GOLD + (200,), width=3)
                col = CREAM
            MP.ctext(dd, (x0 + x1) / 2, y0 + 30, label, MP.fnt("amiri_b", 52), col)
        yb = boxes[-1][3] + 50
        if state == "count" and count:
            cx, cy, r = W / 2, yb + 95, 85
            dd.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD + (255,), width=8)
            MP.ctext(dd, cx, cy - 78, toar(count), MP.fnt("cairo_b", 110), GOLD)
        elif state == "ask":
            MP.ctext(dd, W / 2, yb + 50, "اكتب إجابتك في الكومنتات 👇".replace(" 👇", ""), MP.fnt("cairo_b", 50), CREAM)
        elif state == "reveal":
            MP.ctext(dd, W / 2, yb + 20, f"✓ سورة {names.get(sid, sid)} — آية {toar(ayah)}".replace("✓ ", ""), MP.fnt("cairo_b", 56), GOLD)
            MP.ctext(dd, W / 2, yb + 110, "تحدّى صاحبك في تطبيق «اقرأ»", MP.fnt("cairo_b", 52), CREAM)
        im = im.convert("RGBA")
        im.alpha_composite(brand)
        return im.convert("RGB")

    # ---------- الصوت والتوقيت ----------
    mp3 = [os.path.join(AUDIO, f) for f in spec.get("audio") or []]
    mp3 = [f for f in mp3 if os.path.isfile(f)]
    adur = 0.0
    if mp3:
        adur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3[0]],
                                    capture_output=True, text=True).stdout.strip() or 0)
    T_COUNT = max(4.0, min(adur + 1.0, 20.0) - 5.0)  # العدّاد يبدأ قبل آخر التلاوة بـ٥ ثواني
    T_REVEAL = T_COUNT + 5
    DUR = T_REVEAL + 4.5
    FPS = 30
    frames = {"ask": frame("ask"), "reveal": frame("reveal")}
    for c in range(1, 6):
        frames[c] = frame("count", c)
    frames["reveal"].save(os.path.join(SOCIAL, f"{date}.jpg"), quality=92)
    frames["ask"].save(os.path.join(SOCIAL, f"{date}-story.jpg"), quality=92)

    out = os.path.join(SOCIAL, f"{date}-reel.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if mp3:
        cmd += ["-i", mp3[0], "-filter_complex", f"[1:a]adelay=1000|1000,apad,atrim=0:{DUR},afade=out:st={DUR - 0.8}:d=0.8[au]",
                "-map", "0:v", "-map", "[au]", "-c:a", "aac", "-b:a", "160k"]
    else:
        cmd += ["-f", "lavfi", "-i", f"anullsrc=r=44100:cl=stereo", "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", f"{DUR:.2f}", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cache = {}
    for i in range(int(DUR * FPS)):
        t = i / FPS
        key = "ask" if t < T_COUNT else (5 - int(t - T_COUNT)) if t < T_REVEAL else "reveal"
        if key not in cache:
            arr = np.asarray(frames[key], np.float32)
            cache[key] = arr
        a = cache[key]
        fade = min(1.0, t / 0.5, (DUR - t) / 0.6)
        pr.stdin.write((a * fade).astype(np.uint8).tobytes() if fade < 1 else a.astype(np.uint8).tobytes())
    pr.stdin.close()
    pr.wait()
    print(json.dumps({"reel": f"{date}-reel.mp4", "cover": f"{date}.jpg", "answer": names.get(sid),
                      "options": [names.get(o) for o in opts], "reel_audio": bool(mp3), "dur": round(DUR, 1)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
