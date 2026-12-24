# ============================================================
#  ريل يومي «الكلمة بتنوّر مع الشيخ» (٢ نوفمبر — رامي)
# ------------------------------------------------------------
#  python3 make_glow.py spec.json
#  بيعمل social/DATE-reel.mp4 من جديد (بيكتب فوق ريل make_post.py) لأيام الآيات:
#  نفس السطر اللي فوق (title / hook / keyword من spec)، والآية جوّه الإطار
#  الدهبي باهتة، وكل كلمة بتنوّر دهبي وقت ما الشيخ بيقولها (توقيت Quran.com).
#
#  spec (نفس spec بتاع make_post + حقل parts):
#   "parts": [ {"text":"نص الآية بالحرف من Quran.com",
#               "seg":[[startMs,endMs], ...],          ← من recitations/7/by_ayah/S:A?fields=segments
#               "audio":"Alafasy-SSSAAA.mp3"}, ... ]    ← آية أو أكتر بالترتيب
#  عدد الـ seg لازم = عدد كلمات الآية (علامات الوقف بتلزق في اللي قبلها) — لو مش مساوي
#  السكربت بيقف بخطأ، وساعتها سيب ريل make_post.py العادي.
# ============================================================
import json, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_post as MP
import make_art as MA

SOCIAL = os.path.join(HERE, "social")
AUDIO = os.path.join(SOCIAL, "audio")


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout.strip() or 0)


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    MP.ensure_fonts()
    date = spec["date"]
    parts = spec["parts"]
    W, H, FPS, LEAD = 1080, 1920, 30, 1.5

    # الصوت: الآيات ورا بعض، والتوقيت بيتزق بطول اللي قبلها
    files, seg, texts, off = [], [], [], 0.0
    for p in parts:
        f = os.path.join(AUDIO, p["audio"])
        if not os.path.isfile(f):
            sys.exit(f"missing audio {p['audio']}")
        words = MA.ayah_words({"text": p["text"]})
        if len(words) != len(p["seg"]):
            sys.exit(f"seg mismatch: {len(words)} words vs {len(p['seg'])} seg in «{p['text'][:30]}…»")
        seg += [[off + a / 1000, off + b / 1000] for a, b in p["seg"]]
        texts.append(p["text"])
        files.append(f)
        off += dur(f)
    adur = off

    # ---------- الطبقات ----------
    top = Image.new("RGBA", (W, H))
    y = 300
    if spec.get("title"):
        MP.ctext(ImageDraw.Draw(top), W / 2, y - 80, spec["title"], MP.fnt("amiri_b", 46), MP.GOLD)
    y += MP.draw_hook(top, W, y, spec)
    y += MP.draw_keyword(top, W, y, spec)
    y = max(y + 30, 560)
    brand_top = H - 330
    P = {"text": " ".join(texts), "ref": spec.get("ref", "")}
    fr, dim, patches, endy = MA.ayah_layers(W, H, P, y, brand_top - y - 20)
    # لو الآية قصيرة ننزّل الإطار لنص الشاشة
    shift = max(0, int((brand_top - endy) / 2) - 20)
    if shift:
        fr, dim, patches, endy = MA.ayah_layers(W, H, P, y + shift, brand_top - y - shift - 20)
    brand = MP.layer_brand(W, H, None, True)

    bg = MA.bg_array(W, H)
    L = [(MA.rgba_layer(top), 0.2), (MA.rgba_layer(fr), 0.6), (MA.rgba_layer(dim), 0.6), (MA.rgba_layer(brand), 1.5)]
    ws = [LEAD + a for a, b in seg]
    we = [min(LEAD + b + 0.25, ws[i + 1] if i + 1 < len(ws) else 1e9) for i, (a, b) in enumerate(seg)]
    DUR = round(max(12.0, LEAD + adur + 2.5), 2)

    # ---------- الصوت المجمّع ----------
    lst = "/tmp/glow-audio.txt"
    with open(lst, "w") as fh:
        fh.writelines(f"file '{f}'\n" for f in files)
    wav = "/tmp/glow-audio.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "44100", "-ac", "2", wav], check=True)

    out = os.path.join(SOCIAL, f"{date}-reel.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-filter_complex", f"[1:a]adelay={int(LEAD*1000)}|{int(LEAD*1000)},apad,atrim=0:{DUR},afade=out:st={DUR - 0.8}:d=0.8[au]",
           "-map", "0:v", "-map", "[au]", "-c:a", "aac", "-b:a", "160k",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", str(DUR), out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    static = None
    for i in range(int(DUR * FPS)):
        t = i / FPS
        if static is None:
            frame = bg.copy()
            for lay, st in L:
                k = min(1, max(0, (t - st) / 0.8))
                if k > 0:
                    frame = MA.over(frame, lay, k)
            if t >= 2.4:
                static = frame
        frame = static.copy() if static is not None else frame
        for k, ((x0, y0, x1, y1), CRp, GDp) in enumerate(patches):
            if t >= ws[k]:
                frame[y0:y1, x0:x1] = MA.over(frame[y0:y1, x0:x1], GDp if t < we[k] else CRp)
        fade = min(1, t / 0.5, (DUR - t) / 0.8)
        # الغلاف: أول لقطة مش سودة (عشان شبكة إنستجرام) — الـ fade يبدأ من ٣٥٪
        fade = 0.35 + 0.65 * fade if t < 0.5 else fade
        pr.stdin.write((np.clip(frame * fade, 0, 1) * 255).astype(np.uint8).tobytes())
    pr.stdin.close()
    pr.wait()
    # الغلاف كصورة (لـ videoThumbnailUrl لو حبينا): آخر لقطة والكلمات كلها منوّرة
    print(json.dumps({"reel": f"{date}-reel.mp4", "glow": True, "dur": DUR, "words": len(seg)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
