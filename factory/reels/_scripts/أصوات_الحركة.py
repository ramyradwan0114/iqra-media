# -*- coding: utf-8 -*-
"""يضيف أصوات حركة هادية (سحبة + تقليب كروت + نقرة) لحلقة «أرقام من القرآن» قبل ما التلاوة تبدأ.
الأصوات: «سحبة» من فيديو البرومو بتاع اقرأ (Iqra_promo_v5) + تقليب ونقرات متولّدة بالكود. مفيش موسيقى.
بتقف خالص قبل التلاوة بنص ثانية، وترجع سحبة هادية واحدة في النهاية بعد ما التلاوة تخلص.
الاستخدام: python add_sfx.py in.mp4 numbers.json out.mp4 [words|letters] whoosh.wav
"""
import json, subprocess, sys, wave
try:
    import numpy as np
except ImportError:                       # أول مرة على الويندوز
    subprocess.run([sys.executable, "-m", "pip", "install", "--user", "-q", "numpy"], check=True)
    import numpy as np

SR = 48000
import os, tempfile
TMP_O = os.path.join(tempfile.gettempdir(), "iqra_sfx_orig.wav")
TMP_M = os.path.join(tempfile.gettempdir(), "iqra_sfx_mix.wav")


def read_wav(p):
    w = wave.open(p)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).astype(np.float32) / 32768
    return a if a.shape[1] == 2 else np.repeat(a, 2, 1)


def band(x, lo, hi):
    """فلتر ناعم بالـ FFT (حواف متدرجة، من غير صفير)"""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def flip(seed):
    """٢٤ ديسمبر (رامي: «أهدى أو ستايل أفضل»): حفيف صفحة ناعم — ضوضاء دافية (350–1900 هرتز) بدخول وخروج تدريجي، مش طقطقة"""
    rng = np.random.default_rng(seed)
    n = int(rng.uniform(0.17, 0.23) * SR)
    t = np.linspace(0, 1, n)
    y = band(rng.standard_normal(n), 350, rng.uniform(1500, 1900)) * np.sin(np.pi * t ** 0.6) ** 2
    y = y / (np.sqrt(np.mean(y ** 2)) * 5)
    pan = rng.uniform(-0.35, 0.35)
    return np.stack([y * (1 - pan), y * (1 + pan)], 1).astype(np.float32)


def pop(freq=520):
    n = int(0.16 * SR); t = np.arange(n) / SR
    f = freq * (1.4 - 0.4 * t / t[-1])
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.05)
    return np.stack([y, y], 1)


def chime(freq=1320):
    n = int(0.35 * SR); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * freq * 2 * t)) * np.exp(-t / 0.12)
    return np.stack([y, y], 1) / 1.4


def place(buf, s, t, gain):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(s))
    buf[i:j] += s[: j - i] * gain


def main():
    src, numsf, out, kind, whoosh_p = sys.argv[1:6]
    nums = json.load(open(numsf, encoding="utf-8"))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-vn", "-ac", "2", "-ar", str(SR), TMP_O], check=True)
    orig = read_wav(TMP_O)
    sfx = np.zeros_like(orig)
    wh = read_wav(whoosh_p)
    T_OUT = dur - 3.0
    W, F, P, C = 0.22, 0.05, 0.16, 0.07      # «هادي»: السحبة ‎-13dB تقريبًا، والتقليب أهدى
    if kind == "words":
        T_COUNT, T_MAP = 4.6, 9.4
        T_VERSE = T_MAP + 3.6
        T_AUDIO = T_VERSE + 0.9
        s = nums["counts"]["surahs"]
        place(sfx, wh, 0.45, W)                                    # الكلمات بتطلع
        place(sfx, pop(560), 1.9, P)                               # الجذر
        place(sfx, wh, T_COUNT - 0.15, W)                          # الرقم والكروت
        k = min(nums["counts"]["words"], 14)                       # تقليب هادي: 14 حفيف بالكتير، بيهدى في الآخر
        for i in range(k):
            place(sfx, flip(i), T_COUNT + 0.6 + i * (2.3 / k), F * (1 - 0.45 * i / k))
        place(sfx, pop(620), T_COUNT + 3.1, P * 0.6)               # الرقم وصل (مع آخر مربع)
        place(sfx, wh, T_MAP - 0.15, W)                            # خريطة السور
        k = min(s, 20)
        for i in range(k):
            place(sfx, chime(1180 + (i % 4) * 60), T_MAP + 0.5 + i * (2.0 / k), C)
        place(sfx, wh, T_VERSE - 0.1, W * 0.9)                     # الورقة بتتفتح
    else:                                                          # «كل الحروف»
        T_TWO, T_CIRCLE = 4.4, 8.6
        T_AUDIO = T_CIRCLE + 1.2
        place(sfx, wh, 0.3, W)
        place(sfx, wh, T_TWO - 0.15, W)
        for i in range(14):
            place(sfx, flip(i), T_TWO + 0.5 + i * 0.22, F)
        place(sfx, wh, T_CIRCLE - 0.15, W)
    cut = int((T_AUDIO - 0.45) * SR)                               # سكوت تام قبل التلاوة
    fade = int(0.3 * SR)
    sfx[cut - fade:cut] *= np.linspace(1, 0, fade)[:, None]
    sfx[cut:int(T_OUT * SR)] = 0
    place(sfx, wh, T_OUT + 0.05, W * 0.7)                          # النهاية
    mix = np.clip(orig + sfx, -0.98, 0.98)
    with wave.open(TMP_M, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-i", TMP_M, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("ok", out, round(dur, 2))


if __name__ == "__main__":
    main()
