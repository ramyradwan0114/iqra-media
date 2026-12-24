# ============================================================
#  صانع بوستات «اقرأ» بالشكل الهادي (خلفية صورة + إطار دهبي)
# ------------------------------------------------------------
#  الاستخدام (من المهمة اليومية):
#     python3 make_post.py spec.json
#  spec.json مثال:
#  {
#    "date": "2026-10-16",
#    "theme": "mosques",            // sky|mountains|water|forest|desert|flowers|mosques|night
#    "kind": "quran",               // quran (خط المصحف) | text (دعاء/ذكر/حديث)
#    "text": "النص بالحرف من المصدر",
#    "ref": "﴿ الكهف : ١٠ ﴾",        // أو «حصن المسلم» …
#    "trans": "English translation (اختياري)",
#    "trans_src": "Saheeh International · Quran.com",
#    "title": "سطر صغير فوق (اختياري)",
#    "reel": true
#  }
#  الناتج في social/: DATE.jpg (1080×1350) و DATE-story.jpg (1080×1920)
#  و DATE-reel.mp4 (20 ثانية، من غير صوت — الصوت من مكتبة المنصة).
#  الخلفية بتتختار من backgrounds/manifest.json: الأقل استخدامًا من النوع
#  المطلوب، وبيتسجّل إنها اتستخدمت النهارده. اسم المصوّر والرخصة بيتكتبوا تحت.
# ============================================================
import json, os, sys, random, subprocess, textwrap

from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BGDIR = os.path.join(HERE, "backgrounds")
SOCIAL = os.path.join(HERE, "social")
ICON_PATH = os.path.join(HERE, "assets", "icon-512.png")  # جوّه store عشان المهمة اليومية تشوفه
FONTS = "/tmp/fonts/node_modules/@expo-google-fonts"
GOLD, WHITE = (214, 178, 102), (255, 255, 255)


def ensure_fonts():
    if not os.path.exists(f"{FONTS}/amiri-quran"):
        os.makedirs("/tmp/fonts", exist_ok=True)
        subprocess.run("cd /tmp/fonts && npm i -s @expo-google-fonts/amiri @expo-google-fonts/amiri-quran @expo-google-fonts/cairo",
                       shell=True, check=True)


def fnt(name, s):
    p = {
        "quran": f"{FONTS}/amiri-quran/400Regular/AmiriQuran_400Regular.ttf",
        "amiri": f"{FONTS}/amiri/400Regular/Amiri_400Regular.ttf",
        "amiri_b": f"{FONTS}/amiri/700Bold/Amiri_700Bold.ttf",
        "cairo": f"{FONTS}/cairo/400Regular/Cairo_400Regular.ttf",
        "cairo_b": f"{FONTS}/cairo/700Bold/Cairo_700Bold.ttf",
    }[name]
    return ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)


def tw(d, s, f, rtl=True):
    return d.textlength(s, font=f, **({"direction": "rtl", "language": "ar"} if rtl else {}))


def ctext(d, cx, y, s, f, fill, rtl=True):
    kw = {"direction": "rtl", "language": "ar"} if rtl else {}
    d.text((cx - tw(d, s, f, rtl) / 2, y), s, font=f, fill=fill, **kw)


WAQF = __import__("re").compile(r"^[\u06D6-\u06ED\u08D3-\u08FF]+$")


def wrap_ar(d, text, f, maxw):
    # علامات الوقف (ۚ ۖ ۗ …) بتيجي كلمة لوحدها — نلزقها في اللي قبلها عشان ماتنزلش سطر لوحدها
    words = []
    for w in text.split():
        if words and WAQF.match(w):
            words[-1] += "\u00A0" + w
        else:
            words.append(w)
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------- اختيار الخلفية ----------
def pick_background(theme, date):
    mpath = os.path.join(BGDIR, "manifest.json")
    m = json.load(open(mpath, encoding="utf-8"))
    pool = [e for e in m if not e.get("excluded") and e["theme"] == theme and os.path.exists(os.path.join(BGDIR, e["file"]))]
    if not pool:
        pool = [e for e in m if not e.get("excluded") and os.path.exists(os.path.join(BGDIR, e["file"]))]
    least = min(len(e.get("used", [])) for e in pool)
    cands = [e for e in pool if len(e.get("used", [])) == least]
    e = random.Random(date).choice(cands)
    e.setdefault("used", []).append(date)
    json.dump(m, open(mpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    author = e["author"] if len(e["author"]) <= 40 else e["author"][:38] + "…"
    credit = f"Photo: {author} · {e['license']} · Wikimedia Commons"
    return os.path.join(BGDIR, e["file"]), credit


def brand_background(W, H):
    """خلفية «اقرأ»: أخضر غامق بتدرّج + نجمة ثمانية دهبي خفيفة في النص (من غير صورة)."""
    import math
    img = Image.new("RGB", (W, H))
    px = img.load()
    cx, cy, R = W / 2, H * 0.42, math.hypot(W, H) / 2
    for y in range(H):
        for x in range(0, W, 2):
            t = min(1, math.hypot(x - cx, y - cy) / R)
            c = (int(14 - 10 * t), int(66 - 50 * t), int(48 - 36 * t))
            px[x, y] = c
            if x + 1 < W:
                px[x + 1, y] = c
    d = ImageDraw.Draw(img, "RGBA")
    # ٣.٨ (رامي): مفيش نجوم — محراب (قوس مدبّب) دهبي خفيف + هلال، وإطار بنقط في الأركان
    import math as _m
    def arch(x0, x1, yb, ys, ya, alpha, w):
        pts = [(x0, yb), (x0, ys)]
        cx = (x0 + x1) / 2
        for side in (0, 1):
            for k in range(1, 41):
                tt = k / 40
                if side == 0:  # من (x0,ys) للقمة
                    px = (1 - tt) ** 2 * x0 + 2 * (1 - tt) * tt * x0 + tt ** 2 * cx
                    py = (1 - tt) ** 2 * ys + 2 * (1 - tt) * tt * (ya + (ys - ya) * 0.15) + tt ** 2 * ya
                else:          # من القمة لـ (x1,ys)
                    px = (1 - tt) ** 2 * cx + 2 * (1 - tt) * tt * x1 + tt ** 2 * x1
                    py = (1 - tt) ** 2 * ya + 2 * (1 - tt) * tt * (ya + (ys - ya) * 0.15) + tt ** 2 * ys
                pts.append((px, py))
        pts.append((x1, yb))
        d.line(pts, fill=GOLD + (alpha,), width=w, joint="curve")
    arch(W * 0.10, W * 0.90, H * 0.80, H * 0.30, H * 0.10, 60, 3)
    arch(W * 0.10 + 16, W * 0.90 - 16, H * 0.80, H * 0.30 + 8, H * 0.10 + 20, 30, 1)
    # إطار رفيع دهبي + نقطة في كل ركن
    m = 34
    d.rounded_rectangle((m, m, W - m, H - m), 26, outline=GOLD + (95,), width=2)
    for (sx, sy) in ((m + 18, m + 18), (W - m - 18, m + 18), (m + 18, H - m - 18), (W - m - 18, H - m - 18)):
        d.ellipse((sx - 5, sy - 5, sx + 5, sy + 5), fill=GOLD + (200,))
    return img


def cover(img, W, H):
    r = max(W / img.width, H / img.height)
    im = img.resize((round(img.width * r) + 1, round(img.height * r) + 1), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def background(path, W, H, scale=1):
    if path == "BRAND":
        return brand_background(W * scale, H * scale)
    im =cover(Image.open(path).convert("RGB"), W * scale, H * scale).filter(ImageFilter.GaussianBlur(3.5 * scale))
    shade = Image.new("L", (1, 256))
    for i in range(256):
        t = i / 255
        shade.putpixel((0, i), int(150 + 80 * (abs(t - 0.5) * 2) ** 1.5))
    shade = shade.resize((W * scale, H * scale))
    return Image.composite(Image.new("RGB", im.size, (6, 10, 20)), im, shade)


# ---------- الطبقات ----------
def layer_text(W, spec, max_h):
    """النص جوّه إطار دهبي + المرجع. بيصغّر الخط لحد ما يدخل في max_h."""
    font_name = "quran" if spec.get("kind") == "quran" else "amiri"
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for size in (74, 68, 62, 56, 50, 46, 42, 38):
        f = fnt(font_name, size)
        lines = wrap_ar(probe, spec["text"], f, W - 240)
        lh = int(size * 1.85)
        h = 70 + lh * len(lines) + 55 + 110
        if h <= max_h:
            break
    L = Image.new("RGBA", (W, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    x0, y0, x1, y1 = 70, 20, W - 70, 70 + lh * len(lines) + 55
    d.rounded_rectangle((x0, y0, x1, y1), 40, outline=GOLD + (230,), width=3)
    d.rounded_rectangle((x0 + 14, y0 + 14, x1 - 14, y1 - 14), 30, outline=GOLD + (110,), width=1)
    cx = W / 2
    for cy in (y0, y1):
        d.polygon([(cx, cy - 16), (cx + 16, cy), (cx, cy + 16), (cx - 16, cy)], fill=GOLD + (255,))
    # توسيط النص رأسيًا جوّه البرواز حسب الحبر الفعلي (التشكيل فوق وتحت) — ٤ نوفمبر
    ink = [d.textbbox((0, 70 + i * lh), ln, font=f, direction="rtl", language="ar") for i, ln in enumerate(lines)]
    ink_mid = (min(b[1] for b in ink) + max(b[3] for b in ink)) / 2
    y = 70 + round((y0 + y1) / 2 - ink_mid)
    y_ref = 70 + lh * len(lines)
    kw = spec.get("keyword")
    for line in lines:
        ctext(d, cx, y, line, f, WHITE)
        if kw and kw in line:
            # الكلمة المفتاحية جوّه الآية بالدهبي (RTL: اللي قبلها منطقيًا على يمينها)
            right = cx + tw(d, line, f) / 2
            pre = line[: line.index(kw)]
            x = right - tw(d, pre, f) - tw(d, kw, f) if pre else right - tw(d, kw, f)
            d.text((x, y), kw, font=f, fill=GOLD + (255,), direction="rtl", language="ar")
        y += lh
    if spec.get("ref"):
        ctext(d, cx, y_ref + 75, spec["ref"], fnt("amiri", 44), GOLD)
    return L, h


def layer_trans(W, spec):
    L = Image.new("RGBA", (W, 340), (0, 0, 0, 0))
    if not spec.get("trans"):
        return L, 0
    d = ImageDraw.Draw(L)
    y = 0
    trans = spec["trans"].translate(str.maketrans("ḤḥĀāĪīŪūṢṣḌḍṬṭẒẓ", "HhAaIiUuSsDdTtZz"))  # خط Cairo مافيهوش الحروف دي
    for line in textwrap.wrap(trans, 52)[:5]:
        ctext(d, W / 2, y, line, fnt("cairo", 32), (235, 235, 235), rtl=False)
        y += 48
    if spec.get("trans_src"):
        ctext(d, W / 2, y + 8, spec["trans_src"], fnt("cairo", 23), (190, 190, 190), rtl=False)
        y += 40
    return L, y


def layer_brand(W, H, credit, story):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    base = H - (330 if story else 250)
    ic = Image.open(ICON_PATH).convert("RGBA").resize((86, 86), Image.LANCZOS)
    L.paste(ic, (W // 2 - 43, base), ic)
    ctext(d, W / 2, base + 96, "اقرأ — تعلّم القراءة والقرآن", fnt("cairo_b", 40), WHITE)
    sub = "@iqraa0150  ·  الرابط في البايو" if story else "@iqraa0150  ·  iqra-beta.vercel.app/get"
    ctext(d, W / 2, base + 148, sub, fnt("cairo", 28), (215, 215, 215), rtl=story)
    if credit:
        ctext(d, W / 2, H - 40, credit, fnt("cairo", 20), (170, 170, 170), rtl=False)
    return L


def draw_keyword(img, W, y, spec):
    """قالب «كلمة وآية»: كلمة مفتاحية من الآية نفسها بخط كبير دهبي + توهّج هادي وراها. بيرجّع ارتفاعها."""
    kw = spec.get("keyword")
    if not kw:
        return 0
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for size in (150, 130, 112, 96):
        f = fnt("quran", size)
        if probe.textlength(kw, font=f, direction="rtl") <= W - 160:
            break
    h = int(size * 2.35)
    L = Image.new("RGBA", (W, h + 60), (0, 0, 0, 0))
    ctext(ImageDraw.Draw(L), W / 2, 30, kw, f, (255, 214, 140, 255))
    glow = L.filter(ImageFilter.GaussianBlur(size * 0.22))
    a = glow.getchannel("A").point(lambda v: int(v * 0.85))  # توهّج هادي (رامي: من غير زغللة)
    glow = Image.merge("RGBA", (*Image.new("RGB", glow.size, (240, 190, 90)).split(), a))
    sharp = Image.new("RGBA", L.size, (0, 0, 0, 0))
    ctext(ImageDraw.Draw(sharp), W / 2, 30, kw, f, GOLD + (255,))
    img.alpha_composite(glow, (0, max(0, y - 30)))
    img.alpha_composite(sharp, (0, max(0, y - 30)))
    return h


def draw_hook(img, W, y, spec):
    """٣.٨ (من Zidni): «خطّاف» سطرين فوق الآية — السطر الأول أبيض والتاني دهبي.
    spec["hook"] = ["سطر ١", "سطر ٢"]. بيرجّع الارتفاع."""
    hook = spec.get("hook")
    if not hook:
        return 0
    lines = [hook] if isinstance(hook, str) else list(hook)[:2]
    d = ImageDraw.Draw(img)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for size in (64, 58, 52, 46, 40):
        f = fnt("amiri_b", size)
        if all(tw(probe, ln, f) <= W - 160 for ln in lines):
            break
    yy = y
    for i, ln in enumerate(lines):
        ctext(d, W / 2, yy, ln, f, WHITE if i == 0 else GOLD)
        yy += int(size * 1.55)
    return yy - y + 30


def compose(bg, spec, credit, W, H, story, top):
    title_h = 0
    out = bg.convert("RGBA")
    if spec.get("title"):
        d = ImageDraw.Draw(out)
        # أميري عشان فيها رمز ﷺ (خط Cairo مافيهوش)
        ctext(d, W / 2, top - 74, spec["title"], fnt("amiri_b", 42), GOLD)
    top += draw_hook(out, W, top, spec)
    top += draw_keyword(out, W, top, spec)
    brand_top = H - (330 if story else 250)
    tr, tr_h = layer_trans(W, spec)
    avail = brand_top - top - (tr_h + 30 if tr_h else 0) - 30
    tx, tx_h = layer_text(W, spec, avail)
    out.alpha_composite(tx, (0, top))
    if tr_h:
        out.alpha_composite(tr, (0, top + tx_h + 10))
    out.alpha_composite(layer_brand(W, H, credit, story))
    return out, tx, tx_h, tr, tr_h


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    ensure_fonts()
    os.makedirs(SOCIAL, exist_ok=True)
    date = spec["date"]
    if spec.get("theme") == "brand":
        bg_path, credit = "BRAND", ""
    else:
        bg_path, credit = pick_background(spec.get("theme", "sky"), date)

    # 1) بوست 1080×1350
    W, H = 1080, 1350
    post, *_ = compose(background(bg_path, W, H), spec, credit, W, H, False, 140 if spec.get("title") else 110)
    post.convert("RGB").save(os.path.join(SOCIAL, f"{date}.jpg"), quality=92)

    # 2) ستوري 1080×1920 — المحتوى فوق، ومساحة للملصق تحت
    W, H = 1080, 1920
    story, *_ = compose(background(bg_path, W, H), spec, credit, W, H, True, 300)
    # مساحة الملصق: بنمسح حتة فوق البراند عشان الملصق يبان
    story.convert("RGB").save(os.path.join(SOCIAL, f"{date}-story.jpg"), quality=92)

    # 3) ريل 20 ثانية من غير صوت
    if spec.get("reel", True):
        import tempfile
        tmp = tempfile.mkdtemp(prefix="mkpost-")
        background(bg_path, W, H, scale=2).save(f"{tmp}/bg.png")
        top = 430
        brand_top = H - 330
        k = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        top += draw_hook(k, W, top, spec)
        top += draw_keyword(k, W, top, spec)
        k.save(f"{tmp}/k.png")
        a = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        tr, tr_h = layer_trans(W, spec)
        tx, tx_h = layer_text(W, spec, brand_top - top - (tr_h + 30 if tr_h else 0) - 30)
        a.alpha_composite(tx, (0, top)); a.save(f"{tmp}/a.png")
        t = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if tr_h:
            t.alpha_composite(tr, (0, top + tx_h + 10))
        t.save(f"{tmp}/t.png")
        layer_brand(W, H, credit, True).save(f"{tmp}/b.png")
        DUR, FPS = 20, 30
        # ٢٧ أكتوبر: تلاوة حقيقية جوّه الريل — spec "audio": ["001001.mp3", …]
        # في social/audio (بينزلها push-media.cmd من EveryAyah على جهاز رامي).
        # لو ناقص أي ملف → الريل من غير صوت زي الأول.
        aud = [os.path.join(SOCIAL, "audio", f) for f in (spec.get("audio") or [])]
        aud = aud if aud and all(os.path.isfile(f) and os.path.getsize(f) > 2000 for f in aud) else []
        if aud:
            alist = f"{tmp}/a.txt"
            with open(alist, "w") as fh:
                fh.writelines(f"file '{f}'\n" for f in aud)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", alist,
                            "-ar", "44100", "-ac", "2", f"{tmp}/rec.wav"], check=True)
            adur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                         f"{tmp}/rec.wav"], capture_output=True, text=True).stdout.strip() or 0)
            DUR = int(min(50, max(20, adur + 3.5)) + 0.999)  # أطول من كده = بطيء على السيرفر
        N = DUR * FPS
        # الكلمة المفتاحية الأول (٠.٦ث) ← الآية (٢.٨ث) ← الترجمة (٧ث) ← البراند (١١ث)
        ka = 2.8 if spec.get("keyword") else 1.2
        flt = (f"[0:v]zoompan=z='1+0.08*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={N}:s={W}x{H}:fps={FPS},format=yuva420p[bg];"
               f"[1:v]format=rgba,fade=in:st=0.6:d=1.6:alpha=1[k];"
               f"[2:v]format=rgba,fade=in:st={ka}:d=1.5:alpha=1[a];[3:v]format=rgba,fade=in:st=7:d=1.5:alpha=1[t];"
               f"[4:v]format=rgba,fade=in:st=11:d=1.5:alpha=1[b];[bg][k]overlay[v0];[v0][a]overlay[v1];[v1][t]overlay[v2];[v2][b]overlay,"
               f"fade=in:st=0:d=0.8,fade=out:st={DUR-1}:d=1,format=yuv420p[v]")
        cmd = ["ffmpeg", "-y", "-loglevel", "error"]
        for n in ("bg", "k", "a", "t", "b"):
            cmd += ["-loop", "1", "-framerate", str(FPS), "-t", str(DUR), "-i", f"{tmp}/{n}.png"]
        if aud:  # التلاوة تبدأ بعد ثانية ونص، وسكوت لآخر الفيديو
            cmd += ["-i", f"{tmp}/rec.wav"]
            flt += f";[5:a]adelay=1500|1500,apad,atrim=0:{DUR},afade=out:st={DUR-0.8}:d=0.8[au]"
            amap = "[au]"
        else:
            cmd += ["-f", "lavfi", "-t", str(DUR), "-i", "anullsrc=r=44100:cl=stereo"]
            amap = "5:a"
        cmd += ["-filter_complex", flt,
                "-map", "[v]", "-map", amap, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-t", str(DUR), "-movflags", "+faststart",
                os.path.join(SOCIAL, f"{date}-reel.mp4")]
        subprocess.run(cmd, check=True)
    print(json.dumps({"post": f"{date}.jpg", "story": f"{date}-story.jpg",
                      "reel": f"{date}-reel.mp4" if spec.get("reel", True) else None,
                      "reel_audio": bool(spec.get("reel", True) and spec.get("audio") and aud),
                      "background": os.path.relpath(bg_path, BGDIR), "credit": credit}, ensure_ascii=False))


if __name__ == "__main__":
    main()
