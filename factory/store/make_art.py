# ============================================================
#  «رسومات من القرآن» — رسمة خطوط دهبي بتترسم قدامك + الآية + التلاوة
# ------------------------------------------------------------
#  python3 make_art.py palm|whale|ship|tree [--post] [--test]
#  الناتج في social/art/: art-<name>-reel.mp4 (1080×1920) و art-<name>.jpg (1080×1350)
#  الصوت (اختياري): social/audio/Alafasy-SSSAAA.mp3 (بينزّله push-media.cmd)
#  نص الآيات من Quran.com (api v4، text_uthmani + Saheeh International) — ولا حرف من الذاكرة.
# ============================================================
import math, os, sys, json, subprocess, random
import numpy as np
import cairo
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_post as MP  # الخطوط + layer_text + draw_hook + layer_brand

OUT = os.path.join(HERE, "social", "art")
AUDIO = os.path.join(HERE, "social", "audio")
GOLD = (214 / 255, 178 / 255, 102 / 255)
LIGHT = (1.0, 0.86, 0.58)

PIECES = {
    "palm": dict(n=1, key="019025", open="وَهُزِّىٓ إِلَيْكِ بِجِذْعِ ٱلنَّخْلَةِ…", seg=[[30, 2480], [2490, 3390], [3400, 4360], [4370, 6060], [6070, 7260], [7270, 8120], [8130, 9910], [9920, 10310]], ref="﴿ مريم : ٢٥ ﴾",
                 text="وَهُزِّىٓ إِلَيْكِ بِجِذْعِ ٱلنَّخْلَةِ تُسَـٰقِطْ عَلَيْكِ رُطَبًا جَنِيًّا",
                 trans="And shake toward you the trunk of the palm tree; it will drop upon you ripe, fresh dates.",
                 hook=["عليكِ إنكِ تهزّي…", "«تُسَـٰقِطْ عَلَيْكِ رُطَبًا جَنِيًّا»"]),
    "whale": dict(n=2, key="021087", open="وَذَا ٱلنُّونِ إِذ ذَّهَبَ مُغَـٰضِبًا…", seg=[[30, 410], [420, 1860], [1870, 2290], [2300, 2870], [2880, 3890], [3900, 6010], [6020, 6220], [6230, 7560], [7570, 8270], [8280, 9000], [9010, 11620], [11630, 11830], [11840, 13090], [13100, 13270], [13280, 13580], [13590, 16200], [16210, 16680], [16690, 19470], [19480, 20740], [20750, 21990], [22000, 23360], [23370, 23680], [23690, 25910]], ref="﴿ الأنبياء : ٨٧ ﴾",
                  text="فَنَادَىٰ فِى ٱلظُّلُمَـٰتِ أَن لَّآ إِلَـٰهَ إِلَّآ أَنتَ سُبْحَـٰنَكَ إِنِّى كُنتُ مِنَ ٱلظَّـٰلِمِينَ",
                  full="وَذَا ٱلنُّونِ إِذ ذَّهَبَ مُغَـٰضِبًا فَظَنَّ أَن لَّن نَّقْدِرَ عَلَيْهِ فَنَادَىٰ فِى ٱلظُّلُمَـٰتِ أَن لَّآ إِلَـٰهَ إِلَّآ أَنتَ سُبْحَـٰنَكَ إِنِّى كُنتُ مِنَ ٱلظَّـٰلِمِينَ",
                  trans="And he called out within the darknesses, \"There is no deity except You; exalted are You. Indeed, I have been of the wrongdoers.\"",
                  hook=["من جوّه الظلمات… نادى", "«لَّآ إِلَـٰهَ إِلَّآ أَنتَ سُبْحَـٰنَكَ»"]),
    "ship": dict(n=3, key="011041", open="وَقَالَ ٱرْكَبُوا۟ فِيهَا بِسْمِ ٱللَّهِ…", seg=[[40, 810], [820, 1710], [1720, 2610], [2620, 3270], [3280, 4120], [4130, 5410], [5420, 7760], [7770, 9060], [9070, 9950], [9960, 11310], [11320, 13930]], ref="﴿ هود : ٤١ ﴾",
                 text="وَقَالَ ٱرْكَبُوا۟ فِيهَا بِسْمِ ٱللَّهِ مَجْر۪ىٰهَا وَمُرْسَىٰهَآ ۚ إِنَّ رَبِّى لَغَفُورٌ رَّحِيمٌ",
                 trans="And [Noah] said, \"Embark therein; in the name of Allah [are] its course and its anchorage. Indeed, my Lord is Forgiving and Merciful.\"",
                 hook=["قبل ما تبدأ أي رحلة…", "«بِسْمِ ٱللَّهِ مَجْر۪ىٰهَا وَمُرْسَىٰهَآ»"]),
    "tree": dict(n=4, key="014024", open="أَلَمْ تَرَ كَيْفَ ضَرَبَ ٱللَّهُ مَثَلًا…", seg=[[120, 620], [630, 1050], [1060, 1660], [1670, 2290], [2300, 3230], [3240, 4380], [4390, 6260], [6270, 8060], [8070, 10070], [10080, 14820], [14830, 15890], [15900, 17710], [17720, 18970], [18980, 19190], [19200, 20340]], ref="﴿ إبراهيم : ٢٤ ﴾",
                 text="أَلَمْ تَرَ كَيْفَ ضَرَبَ ٱللَّهُ مَثَلًا كَلِمَةً طَيِّبَةً كَشَجَرَةٍ طَيِّبَةٍ أَصْلُهَا ثَابِتٌ وَفَرْعُهَا فِى ٱلسَّمَآءِ",
                 trans="Have you not considered how Allah presents an example, [making] a good word like a good tree, whose root is firmly fixed and its branches [high] in the sky?",
                 hook=["الكلمة الطيبة… شجرة", "«أَصْلُهَا ثَابِتٌ وَفَرْعُهَا فِى ٱلسَّمَآءِ»"]),
    "hoopoe": dict(n=5, key="027020", open="وَتَفَقَّدَ ٱلطَّيْرَ فَقَالَ…", seg=[[40, 1590], [1600, 2180], [2190, 3140], [3150, 3570], [3580, 4070], [4080, 4080], [4090, 6420], [6430, 7530], [7540, 7960], [7970, 8680], [8690, 9060], [9070, 13660]], ref="﴿ النمل : ٢٠ ﴾",
                   text="وَتَفَقَّدَ ٱلطَّيْرَ فَقَالَ مَا لِىَ لَآ أَرَى ٱلْهُدْهُدَ أَمْ كَانَ مِنَ ٱلْغَآئِبِينَ",
                   trans="And he took attendance of the birds and said, \"Why do I not see the hoopoe - or is he among the absent?",
                   hook=["وَتَفَقَّدَ ٱلطَّيْرَ فَقَالَ…", "«مَا لِىَ لَآ أَرَى ٱلْهُدْهُدَ»"]),
    "spider": dict(n=6, key="029041", open="مَثَلُ ٱلَّذِينَ ٱتَّخَذُوا۟ مِن دُونِ ٱللَّهِ…", seg=[[80, 640], [650, 1690], [1700, 2740], [2750, 3850], [3860, 4470], [4480, 5310], [5320, 7780], [7790, 8620], [8630, 10660], [10670, 11700], [11710, 13370], [13380, 14640], [14650, 15460], [15470, 16550], [16560, 17360], [17370, 21170], [21180, 21500], [21510, 22390], [22400, 24810]], ref="﴿ العنكبوت : ٤١ ﴾",
                   text="مَثَلُ ٱلَّذِينَ ٱتَّخَذُوا۟ مِن دُونِ ٱللَّهِ أَوْلِيَآءَ كَمَثَلِ ٱلْعَنكَبُوتِ ٱتَّخَذَتْ بَيْتًا ۖ وَإِنَّ أَوْهَنَ ٱلْبُيُوتِ لَبَيْتُ ٱلْعَنكَبُوتِ ۖ لَوْ كَانُوا۟ يَعْلَمُونَ",
                   trans="The example of those who take allies other than Allāh is like that of the spider who takes [i.e., constructs] a home. And indeed, the weakest of homes is the home of the spider, if they only knew.",
                   hook=["مَثَلُ ٱلَّذِينَ ٱتَّخَذُوا۟…", "«وَإِنَّ أَوْهَنَ ٱلْبُيُوتِ لَبَيْتُ ٱلْعَنكَبُوتِ»"]),

    # ٧ و ٨ — رسمتين خميس ١٣ نوفمبر (النص والتوقيت من Quran.com api v4)
    "bee": dict(n=7, key="016068", open="وَأَوْحَىٰ رَبُّكَ إِلَى ٱلنَّحْلِ…", seg=[[40, 1140], [1150, 2000], [2010, 2430], [2440, 3830], [3840, 4270], [4280, 5460], [5470, 5870], [5880, 7030], [7040, 7930], [7940, 9310], [9320, 10230], [10240, 12050], [12060, 14280]], ref="﴿ النحل : ٦٨ ﴾",
                text="وَأَوْحَىٰ رَبُّكَ إِلَى ٱلنَّحْلِ أَنِ ٱتَّخِذِى مِنَ ٱلْجِبَالِ بُيُوتًا وَمِنَ ٱلشَّجَرِ وَمِمَّا يَعْرِشُونَ",
                trans="And your Lord inspired to the bee, \"Take for yourself among the mountains, houses [i.e., hives], and among the trees and [in] that which they construct.",
                hook=["وَأَوْحَىٰ رَبُّكَ إِلَى ٱلنَّحْلِ…", "«أَنِ ٱتَّخِذِى مِنَ ٱلْجِبَالِ بُيُوتًا»"]),
    "mountains": dict(n=8, key="078007", open="وَٱلْجِبَالَ…", seg=[[80, 1420], [1430, 3060]], ref="﴿ النبأ : ٧ ﴾",
                      text="وَٱلْجِبَالَ أَوْتَادًا",
                      trans="And the mountains as stakes?",
                      hook=["وَٱلْجِبَالَ…", "«وَٱلْجِبَالَ أَوْتَادًا»"]),
}


# ---------------- هندسة ----------------
def cubic(p0, p1, p2, p3, n=60):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def quad(p0, p1, p2, n=30):
    return cubic(p0, (p0[0] + 2 / 3 * (p1[0] - p0[0]), p0[1] + 2 / 3 * (p1[1] - p0[1])),
                 (p2[0] + 2 / 3 * (p1[0] - p2[0]), p2[1] + 2 / 3 * (p1[1] - p2[1])), p2, n)


def arc(cx, cy, r, a0, a1, n=40, ry=None):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def plen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) or 1e-6


def S(pts, w=3.0, a=1.0, col=GOLD, grp=None):
    return {"pts": pts, "w": w, "a": a, "col": col, "grp": grp}


def D(x, y, r, a=1.0, col=GOLD, grp=None, ring=False):
    return {"dot": (x, y), "r": r, "a": a, "col": col, "grp": grp, "ring": ring}


def seq(items, t0, t1):
    """رسم ورا بعض على قد الطول، بين t0 و t1"""
    L = [plen(s["pts"]) if "pts" in s else 30 for s in items]
    tot, acc = sum(L), 0
    for s, l in zip(items, L):
        s["t0"] = t0 + (t1 - t0) * acc / tot
        acc += l
        s["t1"] = t0 + (t1 - t0) * acc / tot
    return items


def together(items, t0, t1):
    for s in items:
        s["t0"], s["t1"] = t0, t1
    return items


# ---------------- الرسومات (صندوق ١٠٠٠×٨٠٠) ----------------
def palm():
    out = []
    dunes = [S(cubic((40, 742), (300, 700), (650, 780), (960, 728), 80), 2.4, 0.9),
             S(cubic((140, 772), (380, 752), (700, 800), (880, 770), 60), 1.4, 0.45)]
    out += seq(dunes, 0.0, 0.08)
    cl = cubic((470, 740), (425, 540), (575, 410), (560, 258), 90)
    left, right, rings = [], [], []
    for i, (x, y) in enumerate(cl):
        j0, j1 = max(0, i - 1), min(len(cl) - 1, i + 1)
        tx, ty = cl[j1][0] - cl[j0][0], cl[j1][1] - cl[j0][1]
        n = math.hypot(tx, ty) or 1
        nx, ny = -ty / n, tx / n
        w = 25 - 12 * i / (len(cl) - 1)
        left.append((x + nx * w, y + ny * w))
        right.append((x - nx * w, y - ny * w))
    out += together([S(left, 3.2), S(right, 3.2)], 0.06, 0.3)
    for i in range(5, len(cl) - 3, 6):
        L, R, c = left[i], right[i], cl[i]
        rings.append(S(quad(L, (c[0], c[1] + 16), R, 16), 1.8, 0.85))
    rings.reverse()  # من تحت لفوق
    out += seq(rings, 0.28, 0.42)
    C = (560, 250)
    fronds = [(165, 330, 175), (142, 320, 95), (118, 290, 30), (93, 240, 0), (68, 290, 30), (42, 330, 95),
              (16, 345, 175), (205, 250, 215), (-25, 260, 215)]
    t = 0.42
    dt = 0.44 / len(fronds)
    for k, (th, L, droop) in enumerate(fronds):
        r = math.radians(th)
        dx, dy = math.cos(r), -math.sin(r)
        end = (C[0] + dx * L, C[1] + dy * L * 0.62 + droop)
        c1 = (C[0] + dx * L * 0.35, C[1] + dy * L * 0.35 - 55)
        c2 = (C[0] + dx * L * 0.75, C[1] + dy * L * 0.55 - 25 + droop * 0.35)
        sp = cubic(C, c1, c2, end, 60)
        items = [S(sp, 2.8)]
        for i in range(5, 58, 3):
            f = i / 60
            px, py = sp[i]
            tx, ty = sp[i + 1][0] - sp[i - 1][0], sp[i + 1][1] - sp[i - 1][1]
            n = math.hypot(tx, ty) or 1
            tx, ty = tx / n, ty / n
            ln = 78 * math.sin(math.pi * min(1, f * 1.08)) + 14
            for side in (1, -1):
                a = math.radians(48) * side
                ex, ey = tx * math.cos(a) - ty * math.sin(a), tx * math.sin(a) + ty * math.cos(a)
                e = (px + ex * ln, py + ey * ln + ln * 0.42)
                m = (px + ex * ln * 0.55, py + ey * ln * 0.55)
                items.append(S(quad((px, py), m, e, 10), 1.5, 0.9))
        out += seq(items, t + k * dt, t + (k + 1.6) * dt)
    dates = [S(quad((548, 262), (530, 280), (522, 298), 12), 2), S(quad((572, 262), (592, 276), (606, 292), 12), 2)]
    for (cx, cy) in ((522, 300), (606, 294)):
        for row in range(4):
            for j in range(4 - row):
                x = cx - (3 - row) * 7.5 + j * 15
                dates.append(D(x, cy + 10 + row * 14, 7.2, 0.95, LIGHT))
    out += seq(dates, 0.86, 1.0)
    for x in (430, 470, 640, 675):  # رطب على الأرض
        out += together([D(x, 726 + (x % 3), 7, 0.9, LIGHT)], 0.97, 1.0)
    return out


def palm_fx(ctx, t, done):
    sky(ctx, t, [(80, 90), (180, 40), (300, 120), (770, 60), (930, 160), (700, 150), (130, 220)])
    crescent(ctx, 860, 95, 34, t)
    if done is None:
        return {}
    for k in range(3):  # رطب بيقع
        ph = ((t - done) / 2.4 + k / 3) % 1
        x0 = (515, 600, 560)[k]
        y = 360 + (722 - 360) * ph ** 2
        x = x0 + (k - 1) * 40 * ph
        a = min(1, ph * 6) * (1 - max(0, ph - 0.9) * 10)
        ctx.set_source_rgba(*LIGHT, a)
        ctx.arc(x, y, 7, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgba(*GOLD, a * 0.35)
        ctx.set_line_width(1.5)
        ctx.move_to(x, y - 12)
        ctx.line_to(x - (k - 1) * 6, y - 40 * min(1, ph * 3))
        ctx.stroke()
    return {}


def whale():
    out = []
    dark = [S(arc(500, 470, rx, math.radians(200), math.radians(340), 50, ry), 1.4, 0.32)
            for rx, ry in ((450, 250), (500, 290), (550, 330))]
    out += seq(dark, 0.02, 0.2)
    body = [S(cubic((110, 480), (150, 290), (560, 280), (790, 420), 90), 3.4),
            S(cubic((110, 480), (170, 645), (560, 640), (790, 445), 90), 3.4)]
    out += together(body, 0.2, 0.5)
    tail = [S(cubic((790, 420), (840, 380), (880, 320), (955, 298), 40) + cubic((955, 298), (925, 360), (885, 410), (818, 432), 40), 3),
            S(cubic((790, 445), (840, 482), (880, 545), (958, 562), 40) + cubic((958, 562), (918, 500), (882, 462), (818, 436), 40), 3)]
    out += together(tail, 0.5, 0.64)
    det = [S(cubic((112, 482), (170, 500), (240, 510), (310, 496), 30), 2.4),
           D(250, 444, 6.5, 1.0, LIGHT), S(arc(250, 444, 13, 0, 2 * math.pi, 30), 1.6, 0.8)]
    for i in range(1, 4):
        det.append(S(cubic((150, 482 + i * 8), (210, 502 + i * 9), (300, 516 + i * 8), (420, 538 + i * 6), 40), 1.4, 0.6))
    det.append(S(cubic((335, 548), (322, 610), (300, 652), (268, 674), 30) + cubic((268, 674), (330, 642), (372, 602), (392, 560), 30), 2.4))
    for i in range(6):  # خطوط ضهر خفيفة
        x = 380 + i * 60
        det.append(S(quad((x, 336 + i * 6), (x + 18, 350 + i * 5), (x + 34, 342 + i * 8), 10), 1.2, 0.45))
    out += seq(det, 0.64, 1.0)
    return out


def whale_fx(ctx, t, done):
    sea(ctx, t, 128, 1000, 4)
    crescent(ctx, 840, 58, 30, t)
    sky(ctx, t, [(120, 40), (260, 70), (430, 30), (640, 60), (930, 40)])
    if done is None:
        return {}
    life = t - done
    # نور جوّه الحوت — النداء
    for r, a in ((70, 0.10), (42, 0.18), (22, 0.35)):
        k = 1 + 0.12 * math.sin(life * 2.4)
        g = cairo.RadialGradient(470, 455, 0, 470, 455, r * k)
        g.add_color_stop_rgba(0, *LIGHT, a * min(1, life))
        g.add_color_stop_rgba(1, *LIGHT, 0)
        ctx.set_source(g)
        ctx.arc(470, 455, r * k, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgba(*LIGHT, min(1, life))
    ctx.arc(470, 455, 5, 0, 2 * math.pi)
    ctx.fill()
    for k in range(6):  # فقاعات
        ph = (life / 3.5 + k / 6) % 1
        x = 112 - 10 * math.sin(ph * 9 + k) - k * 3
        y = 455 - ph * 320
        ctx.set_source_rgba(*GOLD, 0.7 * (1 - ph))
        ctx.set_line_width(1.4)
        ctx.arc(x, y, 3 + k % 3 + ph * 4, 0, 2 * math.pi)
        ctx.stroke()
    return {}


def ship():
    out = []
    clouds = []
    for cx, cy, s in ((250, 120, 1.0), (730, 86, 0.8)):
        pts = [(cx - 120 * s, cy + 20 * s)]
        for (bx, by, r) in ((-80, 0, 38), (-22, -22, 52), (52, -6, 44), (104, 8, 28)):
            pts += arc(cx + bx * s, cy + by * s, r * s, math.pi, 2 * math.pi, 24)
        pts.append((cx + 132 * s, cy + 20 * s))
        pts.append((cx - 120 * s, cy + 20 * s))
        clouds.append(S(pts, 2.2, 0.75))
    out += seq(clouds, 0.0, 0.16)
    G = "ship"
    hull = [S(cubic((200, 440), (230, 540), (300, 592), (380, 596), 40) + [(640, 596)] +
              cubic((640, 596), (730, 590), (790, 520), (832, 422), 40), 3.4, grp=G),
            S(cubic((200, 440), (380, 472), (640, 472), (832, 422), 60), 3, grp=G)]
    out += together(hull, 0.16, 0.42)
    planks = [S(cubic((214, 492), (380, 522), (640, 522), (812, 476), 50), 1.6, 0.7, grp=G),
              S(cubic((250, 548), (390, 562), (640, 562), (782, 530), 50), 1.6, 0.7, grp=G)]
    out += seq(planks, 0.42, 0.5)
    cab = [S([(330, 463), (330, 362)], 2.6, grp=G), S([(560, 462), (560, 362)], 2.6, grp=G),
           S([(306, 368), (445, 290), (584, 368)], 2.8, grp=G), S([(330, 362), (560, 362)], 1.6, 0.6, grp=G)]
    for x in (378, 445, 512):
        cab.append(S([(x - 16, 440), (x - 16, 410)] + arc(x, 410, 16, math.pi, 2 * math.pi, 16) + [(x + 16, 440)], 1.8, 0.9, grp=G))
    out += seq(cab, 0.5, 0.7)
    mast = [S([(690, 455), (690, 128)], 2.8, grp=G),
            S(cubic((694, 146), (812, 222), (822, 336), (698, 418), 50), 2.6, grp=G),
            S(cubic((694, 190), (770, 240), (778, 330), (698, 380), 40), 1.3, 0.55, grp=G),
            S([(690, 128), (642, 142), (690, 156)], 2, grp=G)]
    out += seq(mast, 0.7, 0.9)
    return out


def ship_fx(ctx, t, done):
    # مطر خفيف
    rnd = random.Random(3)
    for k in range(38):
        x0, sp, ph0 = rnd.uniform(0, 1000), rnd.uniform(0.6, 1.0), rnd.random()
        ph = (t * sp * 0.7 + ph0) % 1
        y = 150 + ph * 520
        x = x0 - ph * 60
        ctx.set_source_rgba(*GOLD, 0.22)
        ctx.set_line_width(1.2)
        ctx.move_to(x, y)
        ctx.line_to(x - 7, y + 26)
        ctx.stroke()
    reveal = min(1, t / 2.0)
    for row, (y, amp, a, w) in enumerate(((600, 22, 0.95, 3.0), (660, 26, 0.75, 2.4), (722, 30, 0.55, 2.0))):
        ctx.set_source_rgba(*GOLD, a)
        ctx.set_line_width(w)
        ph = t * (1.1 + row * 0.35) * (1 if row % 2 == 0 else -1)
        xmax = 1000 * reveal
        ctx.move_to(0, y)
        for x in range(0, int(xmax) + 1, 8):
            yy = y + amp * math.sin(x / 70 + ph) + amp * 0.35 * math.sin(x / 23 - ph * 1.7)
            ctx.line_to(x, yy)
        ctx.stroke()
        # لفّة موجة عند كل قمة
        for c in range(4):
            cx = (c * 260 + row * 120 + (t * 40 * (1 if row % 2 == 0 else -1))) % 1100 - 50
            if cx > xmax:
                continue
            cy = y - amp * 0.9
            ctx.set_line_width(w * 0.8)
            ctx.new_sub_path()
            ctx.arc(cx, cy, 13 + row * 2, math.pi * 0.2, math.pi * 1.6)
            ctx.stroke()
    if done is None:
        return {"ship": (0, 0, 0)}
    life = t - done
    return {"ship": (math.radians(2.2) * math.sin(life * 1.4), 0, 6 * math.sin(life * 1.4 + 0.8))}


def tree():
    rnd = random.Random(11)
    out = []
    out += together([S([(70, 470), (930, 470)], 2.6, 0.95)], 0.0, 0.1)
    tips = []

    def grow(x, y, ang, L, w, d, maxd, up):
        a = math.radians(ang)
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L
        bend = rnd.uniform(-0.12, 0.12) * L
        mx, my = (x + ex) / 2 - math.sin(a) * bend, (y + ey) / 2 + math.cos(a) * bend
        step = 0.105 if up else 0.12
        t0 = 0.08 + d * step
        out.append(dict(S(quad((x, y), (mx, my), (ex, ey), 16), max(1.1, w), 1.0 if up else 0.78), t0=t0, t1=t0 + step * 1.15))
        if d >= maxd:
            if up:
                tips.append((ex, ey, t0 + step))
            return
        spread = (22, 26) if up else (32, 30)
        kids = [-spread[0] + rnd.uniform(-6, 6), spread[1] + rnd.uniform(-6, 6)]
        if d < 3 and up:
            kids.append(rnd.uniform(-6, 6))
        for k in kids:
            grow(ex, ey, ang + k, L * rnd.uniform(0.68, 0.8), w * 0.7, d + 1, maxd, up)

    grow(500, 470, -90, 108, 10, 0, 7, True)
    grow(500, 470, 90, 92, 8, 0, 6, False)
    for (x, y, t0) in tips:
        out.append(dict(D(x, y, rnd.uniform(3.5, 6.5), 0.95, LIGHT), t0=min(0.97, t0), t1=min(1.0, t0 + 0.06)))
    return out


def tree_fx(ctx, t, done):
    sky(ctx, t, [(90, 60), (200, 120), (330, 40), (680, 50), (820, 110), (930, 40), (560, 25)])
    crescent(ctx, 860, 80, 30, t)
    if done is None:
        return {}
    life = t - done
    for k in range(5):  # نور بيطلع لفوق من الشجرة
        ph = (life / 4 + k / 5) % 1
        x = 500 + 220 * math.sin(k * 2.1) * (0.4 + ph * 0.6)
        y = 300 - ph * 260
        ctx.set_source_rgba(*LIGHT, 0.55 * math.sin(math.pi * ph))
        ctx.arc(x, y, 2.5, 0, 2 * math.pi)
        ctx.fill()
    return {}


# ---------------- إضافات مشتركة ----------------
def sky(ctx, t, pts):
    for i, (x, y) in enumerate(pts):
        a = 0.25 + 0.3 * (0.5 + 0.5 * math.sin(t * 1.7 + i * 1.3))
        ctx.set_source_rgba(*GOLD, a * min(1, t / 1.5))
        ctx.arc(x, y, 2.4, 0, 2 * math.pi)
        ctx.fill()


def crescent(ctx, x, y, r, t):
    a = min(1, t / 1.5)
    ctx.save()
    ctx.set_source_rgba(*GOLD, 0.9 * a)
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.new_sub_path()
    ctx.arc_negative(x + r * 0.42, y - r * 0.22, r * 0.86, 2 * math.pi, 0)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.fill()
    ctx.restore()


def sea(ctx, t, y, xmax, rows):
    reveal = min(1, t / 1.5)
    for r in range(rows):
        ctx.set_source_rgba(*GOLD, (0.75 - r * 0.15) * reveal)
        ctx.set_line_width(2.2 - r * 0.35)
        ph = t * (0.9 + r * 0.3)
        yy0 = y + r * 16
        ctx.move_to(0, yy0)
        for x in range(0, int(xmax * reveal) + 1, 8):
            ctx.line_to(x, yy0 + 7 * math.sin(x / 55 + ph + r))
        ctx.stroke()


# ---------------- ٥) الهدهد — النمل ٢٠ ----------------
def hoopoe():
    out = []
    # الغصن + ورق
    br = [S(cubic((60, 600), (300, 560), (620, 600), (960, 548), 90), 3.2),
          S(cubic((700, 586), (760, 560), (800, 530), (850, 520), 30), 2.0, 0.85),
          S(cubic((260, 584), (230, 620), (215, 660), (190, 690), 30), 1.8, 0.8)]
    for (x, y, a, L) in ((850, 520, -20, 46), (190, 690, 120, 40), (420, 590, 70, 36), (905, 552, 30, 40)):
        r = math.radians(a)
        ex, ey = x + math.cos(r) * L, y + math.sin(r) * L
        nx, ny = -math.sin(r) * L * 0.32, math.cos(r) * L * 0.32
        br.append(S(quad((x, y), ((x + ex) / 2 + nx, (y + ey) / 2 + ny), (ex, ey), 14) +
                    quad((ex, ey), ((x + ex) / 2 - nx, (y + ey) / 2 - ny), (x, y), 14), 1.6, 0.8))
    out += seq(br, 0.0, 0.18)
    G = "bird"
    body = [S(arc(420, 340, 40, math.radians(200), math.radians(520), 50), 3.0, grp=G),  # الراس
            S(cubic((452, 318), (540, 318), (660, 372), (770, 470), 70), 3.2, grp=G),   # الضهر
            S(cubic((392, 372), (408, 470), (530, 528), (690, 500), 70), 3.2, grp=G),   # البطن
            S(cubic((770, 470), (810, 500), (850, 530), (888, 572), 30) + [(864, 594)] +
              cubic((864, 594), (800, 560), (740, 520), (690, 500), 30), 2.8, grp=G)]  # الديل
    out += together(body, 0.18, 0.42)
    beak = [S(cubic((384, 334), (350, 350), (318, 372), (282, 404), 30) +
              cubic((282, 404), (322, 384), (356, 368), (388, 356), 30), 2.4, grp=G),
            D(410, 334, 6, 1.0, LIGHT, grp=G), S(arc(410, 334, 12, 0, 2 * math.pi, 26), 1.4, 0.8, grp=G)]
    out += seq(beak, 0.42, 0.52)
    # الجناح المخطط
    wing = [S(cubic((500, 380), (580, 360), (690, 400), (780, 500), 50) +
              cubic((780, 500), (700, 480), (600, 470), (520, 440), 50), 2.6, grp=G)]
    for k in range(5):
        x = 560 + k * 42
        wing.append(S(quad((x, 378 + k * 14), (x + 14, 420 + k * 10), (x - 4, 462 + k * 6), 14), 1.6, 0.7, grp=G))
    for k in range(3):
        wing.append(S(quad((812 + k * 8, 520 + k * 14), (840 + k * 6, 540 + k * 12), (868, 560 + k * 10), 10), 1.3, 0.6, grp=G))
    out += seq(wing, 0.52, 0.7)
    # الرجلين
    legs = [S([(540, 514), (532, 556), (512, 566)], 2.2, grp=G), S([(532, 556), (548, 568)], 1.8, grp=G),
            S([(588, 508), (590, 552), (570, 566)], 2.2, grp=G), S([(590, 552), (608, 566)], 1.8, grp=G)]
    out += seq(legs, 0.7, 0.76)
    # التاج (القُنزعة) — ريش مروحة
    crest = []
    for k, ang in enumerate(range(-160, -55, 15)):
        a = math.radians(ang)
        L = 92 - abs(ang + 105) * 0.5
        x0, y0 = 425 + math.cos(a) * 34, 336 + math.sin(a) * 34
        ex, ey = x0 + math.cos(a) * L, y0 + math.sin(a) * L
        crest.append(S(quad((x0, y0), (x0 + math.cos(a + 0.25) * L * 0.6, y0 + math.sin(a + 0.25) * L * 0.6), (ex, ey), 16), 2.2, grp="crest"))
        crest.append(D(ex, ey, 4.2, 1.0, LIGHT, grp="crest"))
    out += seq(crest, 0.76, 1.0)
    return out


def hoopoe_fx(ctx, t, done):
    sky(ctx, t, [(80, 50), (210, 110), (330, 40), (600, 70), (760, 30), (940, 90)])
    crescent(ctx, 880, 70, 28, t)
    # سرب طيور صغير بيعدّي في السما
    for k in range(5):
        ph = (t / 9 + k * 0.07) % 1
        x = 1050 - ph * 1150 + k * 30
        y = 150 + k * 18 + 10 * math.sin(t * 2 + k)
        fl = 8 * math.sin(t * 7 + k)
        ctx.set_source_rgba(*GOLD, 0.55 * min(1, t / 2))
        ctx.set_line_width(1.6)
        ctx.move_to(x - 14, y - fl)
        ctx.curve_to(x - 8, y - 6, x - 3, y - 2, x, y)
        ctx.curve_to(x + 3, y - 2, x + 8, y - 6, x + 14, y - fl)
        ctx.stroke()
    if done is None:
        return {}
    life = t - done
    # ورقة بتقع
    for k in range(2):
        ph = (life / 6 + k * 0.5) % 1
        x = 860 - k * 520 + 30 * math.sin(ph * 8)
        y = 560 + ph * 240
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(math.sin(ph * 6) * 0.8)
        ctx.set_source_rgba(*GOLD, 0.7 * (1 - ph))
        ctx.set_line_width(1.4)
        ctx.move_to(-10, 0)
        ctx.curve_to(-4, -7, 4, -7, 10, 0)
        ctx.curve_to(4, 7, -4, 7, -10, 0)
        ctx.stroke()
        ctx.restore()
    # التاج بيتفتح ويتقفل والطائر بيتنفّس
    c = math.radians(2.5) * math.sin(life * 2.2)
    cx, cy = 425 - 500, 336 - 470  # الدوران حوالين الراس
    return {"crest": (c, cx - (cx * math.cos(c) - cy * math.sin(c)), cy - (cx * math.sin(c) + cy * math.cos(c))),
            "bird": (0, 0, 2.5 * math.sin(life * 1.6))}


# ---------------- ٦) العنكبوت — العنكبوت ٤١ ----------------
WEB_C = (430, 400)
WEB_SPOKES = [(-100, 300), (-70, 330), (-40, 340), (-10, 320), (20, 300), (50, 280), (80, 300),
              (110, 300), (140, 290), (170, 300), (200, 310), (230, 300), (260, 320), (290, 310)]


def _web_pt(i, r):
    ang, R = WEB_SPOKES[i % len(WEB_SPOKES)]
    a = math.radians(ang)
    return WEB_C[0] + math.cos(a) * r, WEB_C[1] + math.sin(a) * r * 0.92


def spider():
    out = []
    # الفروع اللي البيت متعلّق فيها
    fr = [S(cubic((40, 790), (110, 560), (70, 300), (150, 40), 80), 3.2),
          S(cubic((60, 70), (360, 40), (650, 90), (960, 60), 80), 3.0),
          S(cubic((110, 520), (60, 500), (40, 470), (20, 430), 20), 1.8, 0.8),
          S(cubic((620, 72), (650, 40), (690, 24), (730, 20), 20), 1.8, 0.8)]
    out += seq(fr, 0.0, 0.16)
    G = "web"
    spokes = []
    for i, (ang, R) in enumerate(WEB_SPOKES):
        spokes.append(S([WEB_C, _web_pt(i, R)], 1.5, 0.95, grp=G))
    out += seq(spokes, 0.16, 0.4)
    # الحلزون — من بره لجوّه، كل حلقة مترخية شوية لجوّه
    rings = []
    radii = [250, 215, 182, 152, 125, 100, 78, 58, 40, 26]
    for k, r in enumerate(radii):
        pts = []
        n = len(WEB_SPOKES)
        for i in range(n):
            p0, p1 = _web_pt(i, r), _web_pt(i + 1, r)
            if i == n - 1:  # الحتة اللي بين آخر شعاع وأولهم (فتحة صغيرة = بيت ضعيف)
                break
            mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            ctrl = (mid[0] + (WEB_C[0] - mid[0]) * 0.07, mid[1] + (WEB_C[1] - mid[1]) * 0.07)
            pts += quad(p0, ctrl, p1, 8)
        rings.append(S(pts, 1.1 if k > 1 else 1.3, 0.75, grp=G))
    out += seq(rings, 0.4, 0.82)
    # خيط مقطوع متدلدل (الوهن)
    out += together([S(cubic(_web_pt(3, 300), (470, 760), (520, 720), (540, 640), 30), 1.0, 0.5, grp=G)], 0.8, 0.86)
    # العنكبوت نازل على خيطه
    SP = "spider"
    sx, sy = 760, 430
    sp = [S([(sx, 62), (sx, sy - 30)], 1.2, 0.9),
          S(arc(sx, sy, 24, 0, 2 * math.pi, 40, 28), 2.6, grp=SP),
          S(arc(sx, sy - 40, 13, 0, 2 * math.pi, 26), 2.4, grp=SP)]
    for side in (-1, 1):
        for k, (dy, a1, a2) in enumerate(((-44, -40, -70), (-38, -10, -30), (-32, 15, 30), (-26, 40, 70))):
            x0, y0 = sx + side * 10, sy + dy + 4
            knee = (x0 + side * 46 * math.cos(math.radians(a1)), y0 + 46 * math.sin(math.radians(a1)) - 18)
            foot = (knee[0] + side * 34 * math.cos(math.radians(a2)), knee[1] + 40 * math.sin(math.radians(abs(a2))) + 10)
            sp.append(S(quad((x0, y0), ((x0 + knee[0]) / 2, knee[1] - 6), knee, 10) + [foot], 1.8, grp=SP))
    sp.append(D(sx - 5, sy - 44, 2.6, 1.0, LIGHT, grp=SP))
    sp.append(D(sx + 5, sy - 44, 2.6, 1.0, LIGHT, grp=SP))
    out += seq(sp, 0.84, 1.0)
    return out


def spider_fx(ctx, t, done):
    sky(ctx, t, [(860, 160), (930, 260), (620, 200), (880, 380), (950, 520)])
    crescent(ctx, 900, 140, 26, t)
    if done is None:
        return {}
    life = t - done
    # قطرات ندى بتلمع على الحلقات
    rnd = random.Random(5)
    for k in range(14):
        i = rnd.randrange(len(WEB_SPOKES) - 1)
        r = rnd.choice([250, 215, 182, 152, 125, 100])
        x, y = _web_pt(i, r)
        a = 0.25 + 0.6 * max(0, math.sin(life * 1.8 + k * 1.1))
        ctx.set_source_rgba(*LIGHT, a * min(1, life))
        ctx.arc(x, y, 2.6, 0, 2 * math.pi)
        ctx.fill()
    # هوا خفيف
    for k in range(3):
        ph = (life / 3.2 + k / 3) % 1
        x = 980 - ph * 600
        y = 600 + k * 50
        ctx.set_source_rgba(*GOLD, 0.35 * math.sin(math.pi * ph))
        ctx.set_line_width(1.3)
        ctx.move_to(x, y)
        ctx.curve_to(x - 40, y - 10, x - 80, y + 10, x - 130, y)
        ctx.stroke()
    sway = math.radians(0.8) * math.sin(life * 1.3)
    return {"web": (sway, 0, 0), "spider": (0, 0, 9 * math.sin(life * 1.1))}



# ---------------- ٧) النحل — النحل ٦٨ ----------------
def _leaf(x, y, a, L, w=1.6, al=0.8, grp=None):
    r = math.radians(a)
    ex, ey = x + math.cos(r) * L, y + math.sin(r) * L
    nx, ny = -math.sin(r) * L * 0.32, math.cos(r) * L * 0.32
    return S(quad((x, y), ((x + ex) / 2 + nx, (y + ey) / 2 + ny), (ex, ey), 14) +
             quad((ex, ey), ((x + ex) / 2 - nx, (y + ey) / 2 - ny), (x, y), 14), w, al, grp=grp)


def _hex(cx, cy, r):
    return [(cx + r * math.cos(math.radians(60 * k + 30)), cy + r * math.sin(math.radians(60 * k + 30))) for k in range(7)]


HIVE = (620, 300)


def bee():
    out = []
    # الجبال ورا + الأرض
    bg = [S(cubic((30, 700), (110, 600), (170, 500), (235, 430), 50) + cubic((235, 430), (280, 480), (320, 520), (360, 552), 30) +
            cubic((360, 552), (410, 500), (450, 450), (505, 410), 30) + cubic((505, 410), (560, 480), (610, 560), (660, 640), 40), 2.2, 0.6),
          S(cubic((200, 470), (215, 500), (225, 540), (230, 580), 16), 1.3, 0.45),
          S(cubic((480, 440), (490, 480), (495, 520), (500, 560), 16), 1.3, 0.45),
          S(cubic((20, 724), (300, 700), (700, 736), (980, 712), 90), 2.6)]
    out += seq(bg, 0.0, 0.16)
    # الشجرة + الغصن اللي الخلية متعلّقة فيه
    tr = [S(cubic((850, 724), (838, 600), (862, 460), (836, 300), 60), 3.2),
          S(cubic((898, 722), (884, 600), (906, 470), (884, 318), 60), 3.0),
          S(cubic((846, 330), (770, 296), (680, 284), (560, 296), 60), 3.0),
          S(cubic((870, 420), (928, 380), (956, 340), (980, 300), 30), 2.0, 0.85),
          S(cubic((862, 300), (880, 240), (900, 200), (930, 160), 30), 2.0, 0.85)]
    for (x, y, a, L) in ((560, 296, 200, 40), (700, 288, -70, 36), (760, 292, -110, 34), (980, 300, -40, 40),
                         (930, 160, -60, 42), (905, 205, 10, 36), (950, 345, 40, 34)):
        tr.append(_leaf(x, y, a, L))
    out += seq(tr, 0.16, 0.34)
    # الخلية (بيت النحل) متدلّية من الغصن
    G = "hive"
    hx, hy = HIVE
    hv = [S([(hx, hy - 6), (hx, hy + 14)], 1.6, grp=G),
          S(cubic((hx, hy + 14), (548, hy + 40), (530, hy + 180), (hx, hy + 232), 60) +
            cubic((hx, hy + 232), (710, hy + 180), (692, hy + 40), (hx, hy + 14), 60), 3.0, grp=G)]
    for k, (y, half) in enumerate(((hy + 60, 52), (hy + 100, 70), (hy + 140, 74), (hy + 180, 62))):
        hv.append(S(quad((hx - half, y), (hx, y + 16), (hx + half, y), 20), 1.6, 0.75, grp=G))
    hv.append(S(arc(hx, hy + 205, 11, math.pi, 2 * math.pi, 20, 8) + [(hx + 11, hy + 205)], 1.8, grp=G))  # باب الخلية
    out += seq(hv, 0.34, 0.52)
    # قرص عسل (شمع سداسي) على الأرض جنب الجبل
    comb = []
    r = 25
    for row in range(3):
        for col in range(4 - (row % 2)):
            cx = 140 + col * r * 1.732 + (row % 2) * r * 0.866
            cy = 610 + row * r * 1.5
            comb.append(S(_hex(cx, cy, r), 1.6, 0.85))
    comb.append(D(140 + r * 1.732, 610, 5, 1.0, LIGHT))
    comb.append(D(140 + r * 0.866 * 3, 610 + r * 1.5, 4, 1.0, LIGHT))
    out += seq(comb, 0.52, 0.72)
    # النحلة طايرة
    B = "bee"
    bx, by = 380, 250
    b = [S(arc(bx, by, 50, 0, 2 * math.pi, 50, 30), 2.8, grp=B),
         S(arc(bx - 64, by - 4, 22, 0, 2 * math.pi, 30), 2.6, grp=B),
         S([(bx + 50, by), (bx + 72, by + 4)], 2.4, grp=B)]
    for k in (-18, 2, 22):
        b.append(S(quad((bx + k, by - 28), (bx + k + 6, by), (bx + k, by + 28), 14), 2.0, 0.9, grp=B))
    b += [S(cubic((bx - 10, by - 28), (bx - 40, by - 110), (bx + 40, by - 120), (bx + 20, by - 30), 40), 2.0, 0.9, grp=B),
          S(cubic((bx + 4, by - 28), (bx + 30, by - 90), (bx + 100, by - 80), (bx + 32, by - 24), 40), 1.8, 0.75, grp=B),
          S(quad((bx - 76, by - 22), (bx - 90, by - 60), (bx - 110, by - 70), 14), 1.6, grp=B),
          S(quad((bx - 70, by - 24), (bx - 70, by - 64), (bx - 84, by - 82), 14), 1.6, grp=B),
          D(bx - 110, by - 70, 3.4, 1.0, LIGHT, grp=B), D(bx - 84, by - 82, 3.4, 1.0, LIGHT, grp=B),
          D(bx - 72, by - 6, 3.0, 1.0, LIGHT, grp=B)]
    out += seq(b, 0.72, 1.0)
    return out


def bee_fx(ctx, t, done):
    sky(ctx, t, [(80, 60), (200, 130), (320, 50), (480, 90), (720, 60), (960, 110)])
    crescent(ctx, 120, 90, 26, t)
    if done is None:
        return {}
    life = t - done
    hx, hy = HIVE
    # نحل صغير بيلف حوالين الخلية
    for k in range(4):
        a = life * (1.3 + k * 0.2) + k * 1.6
        x = hx + math.cos(a) * (110 + k * 14)
        y = hy + 120 + math.sin(a) * (70 + k * 8)
        ctx.set_source_rgba(*LIGHT, 0.9 * min(1, life))
        ctx.arc(x, y, 3.2, 0, 2 * math.pi)
        ctx.fill()
        fl = 5 + 3 * math.sin(life * 30 + k)
        ctx.set_source_rgba(*GOLD, 0.6 * min(1, life))
        ctx.set_line_width(1.1)
        ctx.arc(x - 2, y - fl, 3.4, 0, 2 * math.pi)
        ctx.stroke()
    # نقطة عسل بتنزل من الخلية وتنوّر
    ph = (life / 3.5) % 1
    ctx.set_source_rgba(*LIGHT, 0.85 * (1 - ph))
    ctx.arc(hx, hy + 240 + ph * 150, 4.5 + 1.5 * math.sin(ph * math.pi), 0, 2 * math.pi)
    ctx.fill()
    sway = math.radians(1.2) * math.sin(life * 1.2)
    return {"hive": (sway, hx - (hx * math.cos(sway) - hy * math.sin(sway)), hy - (hx * math.sin(sway) + hy * math.cos(sway))),
            "bee": (0, 10 * math.sin(life * 1.4), 8 * math.sin(life * 2.1))}


# ---------------- ٨) الجبال — النبأ ٧ ----------------
GROUND = 520
PEAKS = [(230, 300, 120, 170), (520, 130, 170, 250), (800, 250, 130, 190)]  # (x, قمة y, نص عرض القاعدة, عمق الوتد)


def mountains():
    out = []
    out += seq([S(cubic((20, GROUND), (330, GROUND - 6), (670, GROUND + 6), (980, GROUND), 90), 3.0)], 0.0, 0.1)
    # الجبال فوق الأرض
    mts, ridges = [], []
    for (x, top, half, deep) in PEAKS:
        mts.append(S(cubic((x - half, GROUND), (x - half * 0.55, GROUND - (GROUND - top) * 0.55), (x - half * 0.18, top + 14), (x, top), 50) +
                     cubic((x, top), (x + half * 0.2, top + 16), (x + half * 0.6, GROUND - (GROUND - top) * 0.5), (x + half, GROUND), 50), 3.0, grp="mt"))
        ridges.append(S(cubic((x, top), (x - 6, top + (GROUND - top) * 0.35), (x + 14, top + (GROUND - top) * 0.6), (x + 4, GROUND - 6), 30), 1.4, 0.55, grp="mt"))
        ridges.append(S(quad((x - half * 0.22, top + 34), (x - 4, top + 46), (x + half * 0.22, top + 32), 16), 1.6, 0.8, grp="mt"))
    out += seq(mts, 0.1, 0.46)
    out += seq(ridges, 0.46, 0.58)
    # الأوتاد: كل جبل ليه جذر نازل في الأرض زي الوتد
    stakes = []
    for (x, top, half, deep) in PEAKS:
        w = half * 0.42
        stakes.append(S(cubic((x - w, GROUND + 4), (x - w * 0.7, GROUND + deep * 0.5), (x - w * 0.25, GROUND + deep * 0.85), (x, GROUND + deep), 40) +
                        cubic((x, GROUND + deep), (x + w * 0.25, GROUND + deep * 0.85), (x + w * 0.7, GROUND + deep * 0.5), (x + w, GROUND + 4), 40), 2.2, 0.85, grp="stake"))
        stakes.append(S([(x, GROUND + 10), (x, GROUND + deep - 12)], 1.0, 0.45, grp="stake"))
    out += seq(stakes, 0.58, 0.84)
    # طبقات الأرض
    strata = []
    for k, y in enumerate((GROUND + 60, GROUND + 120, GROUND + 180, GROUND + 235)):
        strata.append(S(cubic((30, y), (330, y + 10 * (-1) ** k), (670, y - 10 * (-1) ** k), (970, y), 70), 1.1, 0.35))
    out += seq(strata, 0.84, 1.0)
    return out


def mountains_fx(ctx, t, done):
    sky(ctx, t, [(70, 60), (180, 140), (360, 70), (660, 50), (900, 120), (960, 40)])
    crescent(ctx, 900, 80, 28, t)
    # سحاب بيعدّي ورا القمم
    for k in range(2):
        ph = (t / 18 + k * 0.5) % 1
        x = 1080 - ph * 1250
        y = 170 + k * 90
        ctx.set_source_rgba(*GOLD, 0.4 * min(1, t / 2))
        ctx.set_line_width(1.5)
        ctx.move_to(x, y)
        ctx.curve_to(x + 10, y - 26, x + 50, y - 30, x + 62, y - 10)
        ctx.curve_to(x + 80, y - 30, x + 120, y - 20, x + 118, y)
        ctx.stroke()
    if done is None:
        return {}
    life = t - done
    # نور بينزل في الأوتاد — ثابتة في الأرض
    for k, (x, top, half, deep) in enumerate(PEAKS):
        ph = (life / 2.6 + k / 3) % 1
        ctx.set_source_rgba(*LIGHT, 0.9 * math.sin(math.pi * ph) * min(1, life))
        ctx.arc(x, GROUND + 14 + ph * (deep - 30), 3.6, 0, 2 * math.pi)
        ctx.fill()
    # طيرين صغيرين
    for k in range(2):
        ph = (life / 8 + k * 0.4) % 1
        x = 60 + ph * 900
        y = 110 + k * 40 + 8 * math.sin(life * 2 + k)
        fl = 7 * math.sin(life * 7 + k)
        ctx.set_source_rgba(*GOLD, 0.6)
        ctx.set_line_width(1.5)
        ctx.move_to(x - 12, y - fl)
        ctx.curve_to(x - 7, y - 5, x - 3, y - 2, x, y)
        ctx.curve_to(x + 3, y - 2, x + 7, y - 5, x + 12, y - fl)
        ctx.stroke()
    return {}


BUILD = {"palm": (palm, palm_fx), "whale": (whale, whale_fx), "ship": (ship, ship_fx), "tree": (tree, tree_fx), "hoopoe": (hoopoe, hoopoe_fx), "spider": (spider, spider_fx), "bee": (bee, bee_fx), "mountains": (mountains, mountains_fx)}


# ---------------- الرسم على cairo ----------------
def render_art(strokes, fx, t, p, done, W, H, scale, ox, oy):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.translate(ox, oy)
    ctx.scale(scale, scale)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    tf = fx(ctx, t, done) or {}
    for s in strokes:
        if p <= s["t0"]:
            continue
        f = 1.0 if p >= s["t1"] else (p - s["t0"]) / max(1e-6, s["t1"] - s["t0"])
        ctx.save()
        g = tf.get(s.get("grp"))
        if g:
            ang, dx, dy = g
            ctx.translate(500 + dx, 470 + dy)
            ctx.rotate(ang)
            ctx.translate(-500, -470)
        if "fill" in s:
            draw_fill(ctx, s, f)
        elif "ball" in s:
            draw_ball(ctx, s, f)
        elif "dot" in s:
            x, y = s["dot"]
            r = s["r"] * min(1, f * 1.6) * (1 + 0.25 * math.sin(math.pi * min(1, f)))
            ctx.set_source_rgba(*s["col"], s["a"])
            ctx.arc(x, y, max(0.1, r), 0, 2 * math.pi)
            ctx.fill()
        else:
            pts = s["pts"]
            budget = plen(pts) * f
            ctx.set_source_rgba(*s["col"], s["a"])
            ctx.set_line_width(s["w"])
            ctx.move_to(*pts[0])
            acc = 0
            for i in range(len(pts) - 1):
                d = math.dist(pts[i], pts[i + 1])
                if acc + d >= budget:
                    k = (budget - acc) / d if d else 0
                    ctx.line_to(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
                    break
                ctx.line_to(*pts[i + 1])
                acc += d
            ctx.stroke()
            if f < 1:  # رأس القلم بينوّر
                ctx.restore()
                ctx.save()
        ctx.restore()
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    rgb = a[..., [2, 1, 0]].astype(np.float32) / 255  # premultiplied
    al = a[..., 3].astype(np.float32) / 255
    # توهّج
    small = Image.fromarray(a[..., 3]).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3.2))
    glow = np.asarray(small.resize((W, H), Image.BILINEAR), np.float32) / 255 * GLOWK.get(CUR[0], GLOWK["default"])
    return rgb, al, glow


def bg_array(W, H):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip(np.hypot(x - W / 2, y - H * 0.4) / (math.hypot(W, H) / 2), 0, 1)
    c0, c1 = np.array([20, 74, 56], np.float32), np.array([4, 14, 11], np.float32)
    img = (c0 * (1 - t[..., None] ** 1.2) + c1 * t[..., None] ** 1.2) / 255
    im = Image.fromarray((img * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    m = 34
    d.rounded_rectangle((m, m, W - m, H - m), 26, outline=MP.GOLD + (95,), width=2)
    for (sx, sy) in ((m + 18, m + 18), (W - m - 18, m + 18), (m + 18, H - m - 18), (W - m - 18, H - m - 18)):
        d.ellipse((sx - 5, sy - 5, sx + 5, sy + 5), fill=MP.GOLD + (200,))
    return np.asarray(im, np.float32) / 255


def rgba_layer(img):
    a = np.asarray(img, np.float32) / 255
    return a[..., :3] * a[..., 3:4], a[..., 3]


def over(base, layer, k=1.0):
    rgb, al = layer
    return base * (1 - al[..., None] * k) + rgb * k


QMARK = __import__("re").compile(r"^[\u06D6-\u06ED\u08D3-\u08FF\u06DE]+$")


def ayah_words(P):
    """كلمات الآية زي ما Quran.com بيعدّها: علامات الوقف بتلزق في اللي قبلها و۞ في اللي بعدها"""
    out, pre = [], ""
    for w in P.get("full", P["text"]).split():
        if w == "۞":
            pre = w + " "
        elif out and QMARK.match(w):
            out[-1] += "\u00A0" + w
        else:
            out.append(pre + w)
            pre = ""
    return out


def ayah_layers(W, H, P, y, max_h):
    """٣ نسخ من الآية (باهتة / كريمي / دهبي منوّرة) + الإطار والمرجع + مكان كل كلمة"""
    words = ayah_words(P)
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for size in (66, 60, 56, 52, 48, 44, 40, 36, 33):
        f = MP.fnt("quran", size)
        sp = MP.tw(probe, " ", f)
        rows, cur, cw = [], [], 0
        for i, w in enumerate(words):
            ww = MP.tw(probe, w, f)
            if cur and cw + sp + ww > W - 230:
                rows.append(cur); cur, cw = [], 0
            cw += (sp if cur else 0) + ww
            cur.append(i)
        rows.append(cur)
        lh = int(size * 1.9)
        box_h = 55 + lh * len(rows) + 25
        if box_h + 90 <= max_h:
            break
    frame = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(frame)
    x0, x1, y0, y1 = 70, W - 70, y, y + box_h
    d.rounded_rectangle((x0, y0, x1, y1), 40, outline=MP.GOLD + (230,), width=3)
    d.rounded_rectangle((x0 + 14, y0 + 14, x1 - 14, y1 - 14), 30, outline=MP.GOLD + (110,), width=1)
    for cy in (y0, y1):
        d.polygon([(W / 2, cy - 16), (W / 2 + 16, cy), (W / 2, cy + 16), (W / 2 - 16, cy)], fill=MP.GOLD + (255,))
    MP.ctext(d, W / 2, y1 + 22, P["ref"], MP.fnt("amiri", 44), MP.GOLD)
    # ٢٨ أكتوبر: كل كلمة في «رقعة» لوحدها (نفس المكان بالظبط) + توهّج ناعم
    # من غير حواف — بدل المستطيلات اللي كانت بتقص التشكيل والنور
    dim = Image.new("RGBA", (W, H))
    dd = ImageDraw.Draw(dim)
    patches = [None] * len(words)
    kw = dict(font=f, direction="rtl", language="ar")
    PAD = 30
    yy = y0 + 40
    for row in rows:
        ws = [MP.tw(probe, words[i], f) for i in row]
        xr = W / 2 + (sum(ws) + sp * (len(row) - 1)) / 2
        for i, ww in zip(row, ws):
            x = xr - ww
            dd.text((x, yy), words[i], fill=(255, 255, 255, 70), **kw)
            bx0, by0, bx1, by1 = dd.textbbox((x, yy), words[i], **kw)
            X0, Y0 = int(bx0) - PAD, int(by0) - PAD
            X1, Y1 = int(bx1) + PAD, int(by1) + PAD
            cw_, ch_ = X1 - X0, Y1 - Y0
            cr = Image.new("RGBA", (cw_, ch_))
            ImageDraw.Draw(cr).text((x - X0, yy - Y0), words[i], fill=(250, 244, 230, 255), **kw)
            gd = Image.new("RGBA", (cw_, ch_))
            ImageDraw.Draw(gd).text((x - X0, yy - Y0), words[i], fill=(255, 214, 140, 255), **kw)
            gl = gd.filter(ImageFilter.GaussianBlur(10))
            ga = gl.getchannel("A").point(lambda v: min(255, int(v * 1.5)))
            gl = Image.merge("RGBA", (*Image.new("RGB", gl.size, (245, 190, 90)).split(), ga))
            gl.alpha_composite(gd)
            patches[i] = ((X0, Y0, X1, Y1), rgba_layer(cr), rgba_layer(gl))
            xr = x - sp
        yy += lh
    return frame, dim, patches, y1 + 90


def text_layers(W, H, P, story, top, art_h):
    title = Image.new("RGBA", (W, H))
    MP.ctext(ImageDraw.Draw(title), W / 2, top - 70, f"رسومات من القرآن ({MP_digits(P['n'])})", MP.fnt("amiri_b", 40), MP.GOLD)
    # ٢٨ أكتوبر (رامي): مفيش «خطّاف» بكلامنا — أول الآية نفسها + «…»
    hook = Image.new("RGBA", (W, H))
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for size in (66, 60, 54, 48):
        f = MP.fnt("quran", size)
        if MP.tw(probe, P["open"], f) <= W - 180:
            break
    MP.ctext(ImageDraw.Draw(hook), W / 2, top, P["open"], f, MP.GOLD)
    hh = int(size * 2.1)
    y = top + hh + art_h
    brand_top = H - (330 if story else 250)
    ay = ayah_layers(W, H, P, y, brand_top - y - 10)
    brand = MP.layer_brand(W, H, None, story)
    return top + hh, title, hook, ay, brand


def MP_digits(n):
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def build(name, test=False, rid=7):
    MP.ensure_fonts()
    os.makedirs(OUT, exist_ok=True)
    CUR[0] = name
    P = PIECES[name]
    mk, fx = BUILD[name]
    strokes = mk()

    # ---------- صورة البوست 1080×1350 ----------
    if rid == 7:
        _post(name, P, strokes, fx)

    # ---------- الريل 1080×1920 ----------
    _reel(name, P, strokes, fx, test, rid)


def _post(name, P, strokes, fx):
    W, H = 1080, 1350
    sc = 0.46
    art_top, title, hook, (fr, dim, patches, _), brand = text_layers(W, H, P, False, 150, int(800 * sc) + 10)
    base = bg_array(W, H)
    for lay in (title, hook, fr, brand):
        base = over(base, rgba_layer(lay))
    for (X0, Y0, X1, Y1), CRp, _g in patches:
        base[Y0:Y1, X0:X1] = over(base[Y0:Y1, X0:X1], CRp)
    rgb, al, glow = render_art(strokes, fx, 30.0, 1.0, 20.0, W, int(800 * sc) + 10, sc, (W - 1000 * sc) / 2, 0)
    reg = base[art_top:art_top + rgb.shape[0]]
    reg = reg * (1 - glow[..., None]) + np.array([0.94, 0.75, 0.35]) * glow[..., None]
    base[art_top:art_top + rgb.shape[0]] = reg * (1 - al[..., None]) + rgb
    Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, f"art-{name}.jpg"), quality=93)


_FR = None


def _frame_call(i):
    return _FR(i)


def _reel(name, P, strokes, fx, test, rid):
    W, H = 1080, 1920
    sc = 0.8
    art_h = int(800 * sc)
    art_top, title, hook, (fr, dim, patches, _), brand = text_layers(W, H, P, True, 250, art_h + 10)
    layers = [(rgba_layer(title), -1), (rgba_layer(hook), -1), (rgba_layer(fr), -1), (rgba_layer(dim), -1), (rgba_layer(brand), 1.0)]
    bg = bg_array(W, H)
    # ٤.٢: أكتر من شيخ — التوقيت والصوت من Quran.com (social/art/seg/KEY-RID.json)
    if rid != 7:
        sj = json.load(open(os.path.join(OUT, "seg", f"{P['key']}-{rid}.json")))
        P = dict(P, seg=[tuple(x) for x in sj["seg"]])
        mp3 = os.path.join(AUDIO, f"Q{rid}-{P['key']}.mp3")
    else:
        mp3 = os.path.join(AUDIO, f"Alafasy-{P['key']}.mp3")
    adur = 0
    if os.path.isfile(mp3):
        adur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3],
                                    capture_output=True, text=True).stdout.strip() or 0)
    DUR = 6 if test else max(14, adur + 4)
    FPS = 30
    TD = min(9.0, DUR * 0.6)  # وقت الرسم
    LEAD = 1.5
    seg = P["seg"]
    assert len(seg) == len(patches), (len(seg), len(patches))
    # الكلمة بتنوّر دهبي وقت ما الشيخ بيقولها (توقيت Quran.com — نفس تسجيل العفاسي)
    ws = [LEAD + a / 1000 for a, b in seg]
    we = [min(LEAD + b / 1000 + 0.25, ws[i + 1] if i + 1 < len(ws) else 1e9) for i, (a, b) in enumerate(seg)]
    out = os.path.join(OUT, f"art-{name}-reel.mp4" if rid == 7 else f"art-{name}-r{rid}-reel.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if adur:
        cmd += ["-i", mp3, "-filter_complex", f"[1:a]adelay=1500|1500,apad,atrim=0:{DUR},afade=out:st={DUR - 0.8}:d=0.8[au]",
                "-map", "0:v", "-map", "[au]", "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", str(DUR), out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    static = [None]
    ease = lambda x: 1 - (1 - x) ** 2

    def _mk(i):
        t = i / FPS
        p = ease(min(1, max(0, (t - 0.5) / TD)))
        done = (0.5 + TD) if t >= 0.5 + TD else None
        if static[0] is None:
            frame = bg.copy()
            for lay, st in layers:
                k = min(1, max(0, (t - st) / 1.0))
                if k > 0:
                    frame = over(frame, lay, k)
            if t >= 3.6:
                static[0] = frame
        frame = static[0].copy() if static[0] is not None else frame
        for k, ((x0, y0, x1, y1), CRp, GDp) in enumerate(patches):
            if t < ws[k]:
                continue
            frame[y0:y1, x0:x1] = over(frame[y0:y1, x0:x1], GDp if t < we[k] else CRp)
        rgb, al, glow = render_art(strokes, fx, t, p, done, W, art_h + 10, sc, (W - 1000 * sc) / 2, 0)
        reg = frame[art_top:art_top + rgb.shape[0]]
        reg = reg * (1 - glow[..., None]) + np.array([0.94, 0.75, 0.35], np.float32) * glow[..., None]
        frame[art_top:art_top + rgb.shape[0]] = reg * (1 - al[..., None]) + rgb
        fade = min(1, t / 0.6, (DUR - t) / 0.8)
        if t < 0.6:  # ٤.٢: أول لقطة مش سودة (غلاف واتساب/إنستجرام)
            fade = 0.45 + 0.55 * fade
        return (np.clip(frame * fade, 0, 1) * 255).astype(np.uint8).tobytes()

    global _FR
    _FR = _mk
    import multiprocessing as _mp
    with _mp.get_context('fork').Pool(4) as pool:
        for chunk in pool.imap(_frame_call, range(int(DUR * FPS)), chunksize=2):
            pr.stdin.write(chunk)
    pr.stdin.close()
    pr.wait()
    print(json.dumps({"reel": out, "post": os.path.join(OUT, f"art-{name}.jpg"), "audio": bool(adur), "dur": DUR}))


# ---------------- ٩) القلم — القلم ١ ----------------
def qalam():
    out = []
    paper = [S(quad((70, 580), (500, 530), (930, 580), 60), 2.6, 0.9, grp="paper"),
             S(quad((70, 720), (500, 770), (930, 720), 60), 2.6, 0.9, grp="paper"),
             S([(70, 580), (70, 720)], 2.2, 0.9, grp="paper"), S([(930, 580), (930, 720)], 2.2, 0.9, grp="paper")]
    out += together(paper, 0.0, 0.22)
    pen = [S(cubic((830, 70), (790, 150), (660, 300), (478, 452), 60), 4.6, grp="pen"),
           S(cubic((852, 96), (812, 176), (690, 322), (494, 466), 60), 2.0, 0.8, grp="pen")]
    out += seq(pen, 0.22, 0.42)
    nib = [S([(478, 452), (462, 480), (494, 466), (478, 452)], 2.0, grp="pen"), D(478, 474, 3.5, 1.0, LIGHT, grp="pen")]
    out += seq(nib, 0.42, 0.48)
    ink = [S([(120 + i * 4.0, 640 + 22 * math.sin(i * 0.14) + 8 * math.sin(i * 0.5)) for i in range(181)], 3.2, grp="ink")]
    out += seq(ink, 0.48, 0.86)
    ink2 = [S([(140 + i * 4.0, 690 + 14 * math.sin(i * 0.12)) for i in range(160)], 2.2, 0.8, grp="ink")]
    out += seq(ink2, 0.86, 1.0)
    return out


def qalam_fx(ctx, t, done):
    sky(ctx, t, [(70, 60), (210, 120), (330, 50), (560, 80), (720, 30), (930, 110)])
    if done is None:
        return {}
    life = t - done
    # قطرة حبر بتقع من طرف القلم
    for k in range(2):
        ph = (life / 2.6 + k * 0.5) % 1
        x = 478 + 6 * math.sin(ph * 6 + k)
        y = 480 + ph * 110
        ctx.set_source_rgba(*GOLD, 0.65 * (1 - ph))
        ctx.arc(x, y, 2.6, 0, 2 * math.pi)
        ctx.fill()
    # لمعة بتتحرك على الحبر
    ph = (life / 5.0) % 1
    x = 120 + ph * 720
    y = 650 + 14 * math.sin((x - 120) / 4 * 0.14) + 6 * math.sin((x - 120) / 4 * 0.5)
    ctx.set_source_rgba(*LIGHT, 0.7)
    ctx.arc(x, y, 3.2, 0, 2 * math.pi)
    ctx.fill()
    return {}


# ---------------- ١٠) القمر — يس ٣٩ ----------------
def qamar():
    out = []
    moon = [D(470, 240, 150, 0.0, GOLD, grp="moon")]
    out += together(moon, 0.0, 0.0)
    pts = cubic((230, 770), (330, 640), (450, 600), (650, 500), 90)
    stalk = [S(pts, 4.2, grp="stalk"), S([(x, y - 9) for x, y in pts], 1.6, 0.8, grp="stalk")]
    out += seq(stalk, 0.32, 0.6)
    dates = []
    n = len(pts) - 1
    for k in range(1, 8):
        x, y = pts[int(k * n / 8)]
        dates.append(D(x + (-18 if k % 2 else 18), y + 14, 10, 1.0, GOLD, grp="dates", ring=True))
        dates.append(S([(x, y), (x + (-30 if k % 2 else 30), y + 26)], 1.6, 0.8, grp="dates"))
    out += seq(dates, 0.6, 1.0)
    return out


def qamar_fx(ctx, t, done):
    sky(ctx, t, [(90, 80), (250, 150), (380, 60), (700, 90), (860, 40), (960, 180)])
    crescent(ctx, 470, 240, 150, t)
    if done is None:
        return {}
    life = t - done
    for k in range(2):
        ph = (life / 7 + k * 0.5) % 1
        x = 700 - ph * 380 + 20 * math.sin(ph * 8 + k)
        y = 300 + ph * 240
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(math.sin(ph * 6 + k) * 0.9)
        ctx.set_source_rgba(*GOLD, 0.6 * (1 - ph))
        ctx.set_line_width(1.4)
        ctx.move_to(-9, 0)
        ctx.curve_to(-3, -6, 3, -6, 9, 0)
        ctx.curve_to(3, 6, -3, 6, -9, 0)
        ctx.stroke()
        ctx.restore()
    return {}


PIECES.update({
    "qalam": dict(n=9, key="068001", open="نٓ ۚ وَٱلْقَلَمِ…", seg=[[420, 4160], [4170, 5180], [5190, 5800], [5810, 8950]], ref="﴿ القلم : ١ ﴾",
                  text="نٓۚ وَٱلْقَلَمِ وَمَا يَسْطُرُونَ",
                  trans="Nūn. By the pen and what they inscribe,",
                  hook=["ن والقلم… وما يسطرون", "«وَٱلْقَلَمِ وَمَا يَسْطُرُونَ»"]),
    "qamar": dict(n=10, key="036039", open="وَٱلْقَمَرَ قَدَّرْنَـٰهُ…", seg=[[60, 1060], [1070, 2540], [2550, 3540], [3550, 4390], [4400, 5020], [5030, 6500], [6510, 9240]], ref="﴿ يس : ٣٩ ﴾",
                  text="وَٱلْقَمَرَ قَدَّرْنَـٰهُ مَنَازِلَ حَتَّىٰ عَادَ كَٱلْعُرْجُونِ ٱلْقَدِيمِ",
                  trans="And the moon - We have determined for it phases, until it returns [appearing] like the old date stalk.",
                  hook=["وَٱلْقَمَرَ قَدَّرْنَـٰهُ…", "«كَٱلْعُرْجُونِ ٱلْقَدِيمِ»"]),
})
BUILD.update({"qalam": (qalam, qalam_fx), "qamar": (qamar, qamar_fx)})


# ---------------- مساعد: دوران حوالين نقطة ----------------
def _rot(ang, px, py, dx=0, dy=0):
    cx, cy = px - 500, py - 470
    return (ang, cx - (cx * math.cos(ang) - cy * math.sin(ang)) + dx, cy - (cx * math.sin(ang) + cy * math.cos(ang)) + dy)


def _vbird(ctx, x, y, s, fl, a):
    ctx.set_source_rgba(*GOLD, a)
    ctx.set_line_width(1.6)
    ctx.move_to(x - 14 * s, y - fl * s)
    ctx.curve_to(x - 8 * s, y - 6 * s, x - 3 * s, y - 2 * s, x, y)
    ctx.curve_to(x + 3 * s, y - 2 * s, x + 8 * s, y - 6 * s, x + 14 * s, y - fl * s)
    ctx.stroke()


# ---------------- ١١) الفيل — الفيل ١ ----------------
EL_GROUND = 650
FLOCK = [(170, 120), (240, 90), (300, 140), (380, 100), (450, 70), (520, 120), (600, 85), (680, 130), (760, 95), (830, 140)]


def elephant():
    out = []
    # الرملة والكثبان ورا
    bg = [S(cubic((20, EL_GROUND), (330, EL_GROUND - 8), (670, EL_GROUND + 8), (980, EL_GROUND), 90), 3.0),
          S(cubic((560, 470), (660, 410), (780, 400), (980, 450), 60), 1.8, 0.55),
          S(cubic((20, 500), (90, 455), (170, 450), (260, 480), 40), 1.6, 0.5),
          S(cubic((60, 700), (200, 690), (300, 710), (420, 700), 40), 1.2, 0.4),
          S(cubic((620, 712), (740, 700), (850, 716), (960, 706), 40), 1.2, 0.4)]
    out += seq(bg, 0.0, 0.14)
    E = "el"
    # الجسم: الراس + الضهر + الردف
    body = [S(cubic((250, 372), (240, 300), (280, 250), (338, 252), 40) +       # الجبهة
              cubic((338, 252), (380, 254), (400, 282), (430, 290), 30) +       # الرقبة
              cubic((430, 290), (500, 240), (620, 236), (700, 290), 60) +       # الضهر
              cubic((700, 290), (745, 330), (752, 400), (728, 470), 40), 3.4, grp=E),  # الردف
            S(cubic((432, 492), (500, 520), (600, 522), (664, 494), 50), 3.0, grp=E)]  # البطن
    out += seq(body, 0.14, 0.36)
    # الزلومة (الخرطوم) بتلف في الآخر
    trunk = [S(cubic((250, 372), (228, 430), (212, 500), (226, 560), 50) +
               cubic((226, 560), (232, 596), (276, 600), (272, 570), 30), 3.2, grp="trunk"),
             S(cubic((300, 404), (272, 450), (258, 510), (262, 552), 40), 2.6, grp="trunk")]
    for k in range(5):  # تجاعيد الزلومة
        y = 430 + k * 26
        trunk.append(S(quad((232 - k * 3, y), (248, y + 7), (276 - k * 3, y + 2), 10), 1.1, 0.55, grp="trunk"))
    out += seq(trunk, 0.36, 0.5)
    # الودن الكبيرة + العين + الناب
    ear = [S(cubic((352, 292), (430, 270), (500, 330), (488, 410), 40) +
             cubic((488, 410), (480, 460), (420, 470), (392, 440), 30) +
             cubic((392, 440), (370, 410), (372, 360), (352, 330), 30), 2.8, grp="ear"),
           S(cubic((382, 312), (440, 320), (462, 380), (440, 430), 30), 1.3, 0.55, grp="ear"),
           S(cubic((300, 410), (276, 444), (246, 456), (214, 446), 30), 2.6, 1.0, LIGHT, grp=E),
           D(306, 328, 5.5, 1.0, LIGHT, grp=E),
           S(arc(306, 328, 13, math.radians(200), math.radians(340), 16), 1.4, 0.8, grp=E)]
    out += seq(ear, 0.5, 0.64)
    # الرجلين الأربعة (اللي ورا أخف) + الضوافر
    legs = []
    for (x0, x1, a) in ((404, 462, 1.0), (468, 520, 0.5), (604, 662, 0.5), (660, 718, 1.0)):
        legs.append(S(cubic((x0 + 4, 470), (x0 - 4, 540), (x0 + 2, 600), (x0, EL_GROUND - 4), 30) +
                      quad((x0, EL_GROUND - 4), ((x0 + x1) / 2, EL_GROUND + 6), (x1, EL_GROUND - 4), 16) +
                      cubic((x1, EL_GROUND - 4), (x1 + 2, 600), (x1 - 6, 540), (x1 - 2, 490), 30), 3.0 if a == 1 else 2.0, a, grp=E))
        for k in range(3):
            xx = x0 + 10 + k * (x1 - x0 - 20) / 2
            legs.append(S(arc(xx, EL_GROUND - 4, 7, math.pi, 2 * math.pi, 10), 1.2, 0.7 * a, grp=E))
    legs.append(S(cubic((740, 360), (770, 400), (774, 450), (768, 500), 30), 2.0, grp=E))  # الديل
    legs.append(S(quad((760, 500), (768, 524), (780, 502), 10), 1.6, grp=E))
    for k in range(3):  # تجاعيد الجلد
        legs.append(S(quad((540 + k * 36, 300), (530 + k * 36, 380), (548 + k * 36, 470), 16), 1.1, 0.4, grp=E))
    out += seq(legs, 0.64, 0.84)
    # الطير (أبابيل) جاية من فوق
    birds = []
    for (x, y) in FLOCK:
        birds.append(S(quad((x - 16, y - 8), (x - 6, y - 6), (x, y), 8) + quad((x, y), (x + 6, y - 6), (x + 16, y - 8), 8), 1.8, 0.9, grp="flock"))
    out += seq(birds, 0.84, 1.0)
    return out


def elephant_fx(ctx, t, done):
    sky(ctx, t, [(80, 60), (220, 200), (360, 40), (640, 50), (900, 60), (960, 220)])
    crescent(ctx, 900, 230, 24, t)
    if done is None:
        return {}
    life = t - done
    # غبار رملة خفيف بيعدّي على الأرض
    for k in range(3):
        ph = (life / 5 + k / 3) % 1
        x = 980 - ph * 960
        y = EL_GROUND + 22 + k * 14
        ctx.set_source_rgba(*GOLD, 0.45 * math.sin(math.pi * ph))
        ctx.set_line_width(1.2)
        ctx.move_to(x, y)
        ctx.curve_to(x + 20, y - 6, x + 40, y + 6, x + 64, y)
        ctx.stroke()
    # الطير بترفرف وكل واحدة شايلة حجر صغير منوّر
    for k, (x, y) in enumerate(FLOCK):
        ctx.set_source_rgba(*LIGHT, 0.8 * min(1, life) * (0.6 + 0.4 * math.sin(life * 3 + k)))
        ctx.arc(x + 4 * math.sin(life * 2 + k), y + 12 + 6 * math.sin(life * 2.2 + k), 2.8, 0, 2 * math.pi)
        ctx.fill()
    trunk = math.radians(3) * math.sin(life * 1.3)
    ear = math.radians(4) * math.sin(life * 2.0)
    return {"trunk": _rot(trunk, 270, 380), "ear": _rot(ear, 360, 300),
            "flock": (0, 14 * math.sin(life * 0.8), 6 * math.sin(life * 1.7))}


# ---------------- ١٢) الإبل — الغاشية ١٧ ----------------
CA_GROUND = 660


def camel():
    out = []
    # الكثبان + النخلة البعيدة
    bg = [S(cubic((20, CA_GROUND), (330, CA_GROUND - 8), (670, CA_GROUND + 8), (980, CA_GROUND), 90), 3.0),
          S(cubic((20, 520), (160, 450), (320, 440), (480, 500), 60) + cubic((480, 500), (600, 470), (760, 430), (980, 480), 60), 1.6, 0.5),
          S(cubic((120, 512), (118, 470), (124, 440), (116, 400), 30), 2.0, 0.7)]
    for a in (-160, -120, -60, -20, -95):
        bg.append(_leaf(116, 400, a, 44, 1.5, 0.7))
    bg += [S(cubic((80, 720), (200, 708), (300, 726), (420, 716), 40), 1.2, 0.4),
           S(cubic((600, 728), (720, 716), (840, 732), (960, 722), 40), 1.2, 0.4)]
    out += seq(bg, 0.0, 0.16)
    # قافلة صغيرة بعيدة على الكتيب
    far = []
    for (x, y) in ((820, 458), (870, 454), (920, 456)):
        far.append(S(cubic((x - 18, y), (x - 14, y - 20), (x + 4, y - 22), (x + 8, y - 8), 14) +
                     cubic((x + 8, y - 8), (x + 14, y - 22), (x + 18, y - 26), (x + 22, y - 20), 10), 1.4, 0.65, grp="far"))
        far.append(S([(x - 14, y - 2), (x - 14, y + 12)], 1.0, 0.6, grp="far"))
        far.append(S([(x + 6, y - 6), (x + 6, y + 10)], 1.0, 0.6, grp="far"))
    out += seq(far, 0.16, 0.24)
    C = "camel"
    # الجسم والسنام
    body = [S(cubic((316, 440), (300, 390), (330, 352), (380, 340), 30) +          # الردف
              cubic((380, 340), (420, 250), (520, 240), (560, 330), 50) +          # السنام
              cubic((560, 330), (580, 360), (600, 370), (620, 380), 20), 3.4, grp=C),
            S(cubic((350, 470), (420, 500), (540, 500), (598, 470), 40), 3.0, grp=C),  # البطن
            S(cubic((420, 300), (460, 270), (510, 276), (530, 320), 30), 1.3, 0.5, grp=C)]
    # حبل زينة على السنام وشراشيب منوّرة
    rope = cubic((400, 330), (440, 360), (520, 362), (556, 336), 30)
    body.append(S(rope, 1.6, 0.85, grp=C))
    for k in range(1, 6):
        x, y = rope[k * 5]
        body.append(S([(x, y), (x, y + 18)], 1.1, 0.7, grp=C))
        body.append(D(x, y + 22, 3.0, 1.0, LIGHT, grp=C))
    out += seq(body, 0.24, 0.42)
    # الرقبة والراس (بتتحرك سوا)
    H = "head"
    neck = [S(cubic((620, 380), (680, 400), (690, 320), (706, 262), 40) +        # ضهر الرقبة
              cubic((706, 262), (720, 236), (760, 236), (796, 248), 30) +        # فوق الراس
              cubic((796, 248), (820, 256), (822, 284), (800, 290), 20) +        # البوز
              cubic((800, 290), (780, 296), (756, 292), (742, 288), 20), 3.0, grp=H),
            S(cubic((598, 470), (680, 470), (736, 380), (742, 288), 40), 3.0, grp=H),  # الزور
            S(cubic((712, 250), (704, 228), (708, 220), (718, 234), 10), 1.8, grp=H),   # الودن
            D(752, 260, 4.5, 1.0, LIGHT, grp=H),
            S(quad((742, 252), (752, 246), (764, 252), 8), 1.3, 0.8, grp=H),            # الرمش
            S(quad((800, 276), (806, 282), (812, 276), 6), 1.2, 0.8, grp=H)]
    out += seq(neck, 0.42, 0.6)
    # الرجلين الطويلة بالركب
    legs = []
    for (x, a) in ((360, 1.0), (398, 0.55), (566, 0.55), (600, 1.0)):
        w = 2.8 if a == 1 else 1.9
        legs.append(S(cubic((x, 470), (x - 6, 520), (x + 6, 560), (x, 580), 20) +
                      cubic((x, 580), (x - 4, 610), (x + 2, 640), (x - 2, CA_GROUND - 6), 20), w, a, grp=C))
        legs.append(S(cubic((x + 22, 476), (x + 18, 520), (x + 26, 560), (x + 20, 580), 20) +
                      cubic((x + 20, 580), (x + 16, 610), (x + 20, 640), (x + 18, CA_GROUND - 6), 20), w, a, grp=C))
        legs.append(S(arc(x + 10, 580, 13, 0, 2 * math.pi, 24, 9), 1.2, 0.6 * a, grp=C))       # الركبة
        legs.append(S(quad((x - 8, CA_GROUND - 4), (x + 9, CA_GROUND - 14), (x + 28, CA_GROUND - 4), 10), 2.0, a, grp=C))  # الخف
    legs.append(S(cubic((318, 400), (300, 430), (296, 470), (300, 506), 20), 1.8, grp=C))   # الديل
    legs.append(S(quad((292, 506), (300, 526), (308, 506), 8), 1.4, grp=C))
    out += seq(legs, 0.6, 0.82)
    # أثر الخطوات في الرملة ورا الجمل
    steps = [D(260 - k * 46, CA_GROUND + 20 + (k % 2) * 14, 3.2, 0.7) for k in range(5)]
    steps.append(D(752, 260, 0.1))
    out += seq(steps, 0.82, 1.0)
    return out


def camel_fx(ctx, t, done):
    sky(ctx, t, [(120, 90), (420, 60), (560, 140), (660, 50), (880, 160), (960, 60)])
    # شمس الغروب ورا الكتيب
    a = min(1, t / 1.5)
    ctx.set_source_rgba(*GOLD, 0.75 * a)
    ctx.set_line_width(2.0)
    ctx.arc(270, 210, 52, 0, 2 * math.pi)
    ctx.stroke()
    for k in range(10):
        ang = k * math.pi / 5 + t * 0.15
        ctx.set_source_rgba(*GOLD, 0.35 * a)
        ctx.set_line_width(1.2)
        ctx.move_to(270 + math.cos(ang) * 64, 210 + math.sin(ang) * 64)
        ctx.line_to(270 + math.cos(ang) * 80, 210 + math.sin(ang) * 80)
        ctx.stroke()
    if done is None:
        return {}
    life = t - done
    # ريح بتشيل رملة
    for k in range(4):
        ph = (life / 4 + k / 4) % 1
        x = 40 + ph * 920
        y = CA_GROUND - 30 + k * 22
        ctx.set_source_rgba(*GOLD, 0.4 * math.sin(math.pi * ph))
        ctx.set_line_width(1.1)
        ctx.move_to(x, y)
        ctx.curve_to(x + 18, y - 5, x + 36, y + 5, x + 56, y)
        ctx.stroke()
    head = math.radians(2.5) * math.sin(life * 1.4)
    return {"head": _rot(head, 620, 400), "camel": (0, 0, 1.5 * math.sin(life * 1.4)),
            "far": (0, 6 * math.sin(life * 0.5), 0)}


PIECES.update({
    "elephant": dict(n=11, key="105001", open="أَلَمْ تَرَ كَيْفَ فَعَلَ رَبُّكَ…", seg=[[50, 560], [570, 1030], [1040, 1650], [1660, 2380], [2390, 3250], [3260, 4520], [4530, 6980]], ref="﴿ الفيل : ١ ﴾",
                     text="أَلَمْ تَرَ كَيْفَ فَعَلَ رَبُّكَ بِأَصْحَـٰبِ ٱلْفِيلِ",
                     trans="Have you not considered, [O Muḥammad], how your Lord dealt with the companions of the elephant?",
                     hook=["أَلَمْ تَرَ كَيْفَ فَعَلَ رَبُّكَ…", "«بِأَصْحَـٰبِ ٱلْفِيلِ»"]),
    "camel": dict(n=12, key="088017", open="أَفَلَا يَنظُرُونَ إِلَى ٱلْإِبِلِ…", seg=[[30, 790], [800, 2720], [2730, 3080], [3090, 3950], [3960, 4550], [4560, 5480]], ref="﴿ الغاشية : ١٧ ﴾",
                  text="أَفَلَا يَنظُرُونَ إِلَى ٱلْإِبِلِ كَيْفَ خُلِقَتْ",
                  trans="Then do they not look at the camels - how they are created?",
                  hook=["أَفَلَا يَنظُرُونَ إِلَى ٱلْإِبِلِ…", "«كَيْفَ خُلِقَتْ»"]),
})
BUILD.update({"elephant": (elephant, elephant_fx), "camel": (camel, camel_fx)})


CUR = [None]

# ============================================================
#  ٣ ديسمبر — ستايل «دهبي مجسّم» (gold3d)
#  الخط بيترسم الأول، وبعدين الشكل يتملى تدرّج دهبي (من تحت لفوق) + لمعة بيضا + ظل خفيف
# ============================================================
GOLD_HI = (1.0, 0.95, 0.76)
GOLD_MID = (0.93, 0.74, 0.36)
GOLD_LO = (0.50, 0.32, 0.10)
GLOWK = {"default": 0.85}


def F(pts, grp=None, a=1.0, shade=1.0, hl=1.0, shadow=True):
    """شكل مقفول بيتملى دهبي مجسّم"""
    return {"fill": pts, "grp": grp, "a": a, "shade": shade, "hl": hl, "shadow": shadow}


def B(x, y, r, grp=None, a=1.0):
    """كورة/لولي دهبي مجسّمة"""
    return {"ball": (x, y), "r": r, "grp": grp, "a": a}


def chain(*segs):
    out = []
    for s in segs:
        out += s if not out else s[1:]
    return out


def mx(pts, c=500):
    return [(2 * c - x, y) for x, y in pts]


def _path(ctx, pts):
    ctx.new_path()
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def draw_fill(ctx, s, f):
    pts = s["fill"]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    a = s["a"] * min(1, f * 1.8)
    ctx.save()
    # المليان بيطلع من تحت لفوق
    ctx.rectangle(x0 - 30, y1 + 30 - (y1 - y0 + 60) * min(1, f * 1.15), x1 - x0 + 60, (y1 - y0 + 60) * 2)
    ctx.clip()
    if s["shadow"]:
        ctx.save()
        ctx.translate(6, 9)
        _path(ctx, pts)
        ctx.set_source_rgba(0.0, 0.05, 0.03, 0.42 * a)
        ctx.fill()
        ctx.restore()
    _path(ctx, pts)
    g = cairo.LinearGradient(x0, y0, x0 + (x1 - x0) * 0.55, y1)
    k = s["shade"]
    g.add_color_stop_rgba(0.0, *GOLD_HI, a)
    g.add_color_stop_rgba(0.38, *GOLD_MID, a)
    g.add_color_stop_rgba(1.0, *[c * k + GOLD_MID[i] * (1 - k) for i, c in enumerate(GOLD_LO)], a)
    ctx.set_source(g)
    ctx.fill_preserve()
    # لمعة بيضا
    ctx.save()
    ctx.clip_preserve()
    r = max(x1 - x0, y1 - y0)
    hx, hy = x0 + (x1 - x0) * 0.32, y0 + (y1 - y0) * 0.22
    rg = cairo.RadialGradient(hx, hy, 0, hx, hy, r * 0.42)
    rg.add_color_stop_rgba(0, 1, 1, 1, 0.55 * a * s["hl"])
    rg.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.set_source(rg)
    ctx.paint()
    # ضل جوّه من تحت (حجم)
    lg = cairo.LinearGradient(0, y0 + (y1 - y0) * 0.55, 0, y1)
    lg.add_color_stop_rgba(0, 0.3, 0.17, 0.03, 0)
    lg.add_color_stop_rgba(1, 0.3, 0.17, 0.03, 0.45 * a * k)
    ctx.set_source(lg)
    ctx.paint()
    ctx.restore()
    ctx.set_source_rgba(*GOLD_LO, 0.8 * a)
    ctx.set_line_width(1.3)
    ctx.stroke()
    ctx.restore()


def draw_ball(ctx, s, f):
    x, y = s["ball"]
    r = s["r"] * min(1, f * 1.5)
    a = s["a"] * min(1, f * 2)
    if r <= 0.2:
        return
    ctx.set_source_rgba(0, 0.05, 0.03, 0.35 * a)
    ctx.arc(x + r * 0.25, y + r * 0.35, r, 0, 2 * math.pi)
    ctx.fill()
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.05, x, y, r)
    g.add_color_stop_rgba(0, 1, 1, 0.97, a)
    g.add_color_stop_rgba(0.35, *GOLD_HI, a)
    g.add_color_stop_rgba(0.75, *GOLD_MID, a)
    g.add_color_stop_rgba(1, *GOLD_LO, a)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def sparkle(ctx, x, y, s, a):
    """نجمة دهبي بأربع سنون بتلمع"""
    if a <= 0.01:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, s * 2.2)
    g.add_color_stop_rgba(0, 1, 0.92, 0.65, 0.5 * a)
    g.add_color_stop_rgba(1, 1, 0.92, 0.65, 0)
    ctx.set_source(g)
    ctx.arc(x, y, s * 2.2, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(1, 0.97, 0.85, a)
    ctx.move_to(x, y - s)
    for (px, py) in ((x + s * 0.18, y - s * 0.18), (x + s, y), (x + s * 0.18, y + s * 0.18), (x, y + s),
                     (x - s * 0.18, y + s * 0.18), (x - s, y), (x - s * 0.18, y - s * 0.18)):
        ctx.line_to(px, py)
    ctx.close_path()
    ctx.fill()


def sparkles(ctx, t, pts, start=0.0):
    for i, (x, y, s) in enumerate(pts):
        ph = 0.5 + 0.5 * math.sin(t * 2.1 + i * 1.7)
        sparkle(ctx, x, y, s * (0.6 + 0.4 * ph), ph ** 2 * min(1, max(0, t - start) / 1.2))


def soft_glow(ctx, x, y, r, a, col=(1, 0.85, 0.5)):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a)
    g.add_color_stop_rgba(1, *col, 0)
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def outline(pts, w=2.6, a=1.0, grp=None, col=GOLD):
    return S(pts + [pts[0]], w, a, col, grp)


# ---------------- ١٣) البحرين — الرحمن ١٩ (gold3d) ----------------
SEA_BED = 712


def _wave_left(dx=0, s=1.0, top=0):
    def P(x, y):
        return (40 + (x - 40) * s + dx, SEA_BED - (SEA_BED - y) * s + top)
    return chain(cubic(P(40, SEA_BED), P(60, 560), P(170, 380), P(320, 330), 50),
                 cubic(P(320, 330), P(436, 292), P(506, 350), P(474, 428), 40),
                 cubic(P(474, 428), P(458, 470), P(414, 470), P(404, 438), 24),
                 cubic(P(404, 438), P(394, 404), P(346, 414), P(342, 470), 24),
                 cubic(P(342, 470), P(342, 566), P(420, 652), P(490, SEA_BED), 40),
                 [P(40, SEA_BED)])


def seas():
    out = []
    # الأفق والسما
    hz = [S(cubic((40, 300), (330, 296), (670, 304), (960, 300), 80), 1.4, 0.45),
          S(cubic((40, SEA_BED), (330, SEA_BED - 4), (670, SEA_BED + 4), (960, SEA_BED), 80), 2.6, 0.9)]
    out += seq(hz, 0.0, 0.08)
    # موجتين ورا (أخف)
    backL, backR = _wave_left(-10, 0.78, -46), mx(_wave_left(-10, 0.78, -46))
    out += together([outline(backL, 1.6, 0.6, "L"), outline(backR, 1.6, 0.6, "R")], 0.08, 0.22)
    # الموجتين الكبار
    L, R = _wave_left(), mx(_wave_left())
    out += together([outline(L, 3.0, 1.0, "L"), outline(R, 3.0, 1.0, "R")], 0.18, 0.46)
    # لفّة الموجة (حلزون)
    curl = [S(cubic((452, 420), (446, 452), (414, 452), (418, 430), 20) + cubic((418, 430), (422, 416), (440, 418), (436, 434), 14), 2.0, 0.95, LIGHT, "L")]
    curl.append(S(mx(curl[0]["pts"]), 2.0, 0.95, LIGHT, "R"))
    out += together(curl, 0.44, 0.52)
    # الحاجز: خط منوّر في النص
    bar = [S([(500, 330 + k * 4 + 6 * math.sin(k / 3)) for k in range(0, 96)], 2.2, 1.0, LIGHT)]
    out += seq(bar, 0.48, 0.6)
    # الملي الدهبي المجسّم: ورا الأول بعدين قدّام
    fills = [F(backL, "L", 0.55, 0.8, 0.5), F(mx(backL), "R", 0.55, 0.8, 0.5)]
    out = fills + out  # تحت الخطوط
    for f_ in fills:
        f_["t0"], f_["t1"] = 0.5, 0.72
    front = together([F(L, "L"), F(R, "R")], 0.58, 0.86)
    # خطوط المية جوّه الموجة (فوق المليان)
    flow = []
    for k in range(4):
        y = 470 + k * 52
        p = cubic((80 + k * 22, y + 40), (150, y - 6), (240, y - 26 + k * 6), (318 + k * 8, y - 14), 30)
        flow.append(S(p, 1.4, 0.55, LIGHT, "L"))
        flow.append(S(mx(p), 1.4, 0.55, LIGHT, "R"))
    flow = seq(flow, 0.82, 0.92)
    # رغوة على قمة الموج
    foam = []
    for (x, y, r) in ((280, 344, 6), (330, 326, 7.5), (380, 316, 6), (428, 318, 5), (468, 340, 4.5), (232, 366, 4.5)):
        foam.append(B(x, y, r, "L"))
        foam.append(B(1000 - x, y, r, "R"))
    foam = seq(foam, 0.86, 0.94)
    # موجات صغيرة على القاع
    for k in range(4):
        x = 70 + k * 90
        p = chain(quad((x, SEA_BED), (x + 30, SEA_BED - 40), (x + 62, SEA_BED - 22), 14),
                  quad((x + 62, SEA_BED - 22), (x + 44, SEA_BED - 30), (x + 40, SEA_BED - 14), 8), [(x + 70, SEA_BED)])
        foam += together([F(p, "L", 0.9, 0.9, 0.5), F(mx(p), "R", 0.9, 0.9, 0.5)], 0.88, 0.96)
    # صدفة ولولي تحت الحاجز
    shell_pts = chain(cubic((440, SEA_BED + 2), (430, 660), (470, 626), (500, 624), 30),
                      cubic((500, 624), (530, 626), (570, 660), (560, SEA_BED + 2), 30),
                      [(440, SEA_BED + 2)])
    shell = [F(shell_pts, None, 1.0, 1.0, 0.8)]
    ribs = [S(quad((500, SEA_BED), (500 + (k - 3) * 5, 672), (500 + (k - 3) * 12, 640 + abs(k - 3) * 5), 12), 1.2, 0.8, GOLD_LO) for k in range(7)]
    shell = together(shell, 0.9, 0.98) + seq(ribs, 0.92, 0.99) + together([B(500, SEA_BED - 6, 11)], 0.96, 1.0)
    return out + front + flow + foam + shell


def seas_fx(ctx, t, done):
    sky(ctx, t, [(90, 80), (200, 170), (330, 60), (680, 70), (820, 180), (930, 90)])
    crescent(ctx, 840, 120, 30, t)
    # توهّج الحاجز
    a = min(1, max(0, (t - 3.5) / 2))
    if a > 0:
        for k in range(5):
            soft_glow(ctx, 500, 360 + k * 80, 70, 0.10 * a)
    if done is None:
        return {}
    life = t - done
    # جزيئات نور طالعة على الحاجز
    for k in range(7):
        ph = (life / 3.2 + k / 7) % 1
        y = SEA_BED - 30 - ph * 380
        x = 500 + 7 * math.sin(life * 2 + k * 2)
        sparkle(ctx, x, y, 6 + 3 * (k % 2), math.sin(math.pi * ph) * 0.9)
    sparkles(ctx, life, [(150, 250, 9), (860, 250, 9), (300, 300, 6), (700, 300, 6), (500, 260, 11), (90, 560, 6), (910, 560, 6)])
    bob = 5 * math.sin(life * 1.3)
    return {"L": (0, -2 + 3 * math.sin(life * 0.9), bob), "R": (0, 2 - 3 * math.sin(life * 0.9), -bob)}


# ---------------- ١٤) الطير صافّات — الملك ١٩ (gold3d) ----------------
def _feather(bx, by, ang, L, w):
    ca, sa = math.cos(ang), math.sin(ang)
    tip = (bx + ca * L, by + sa * L)
    nx, ny = -sa * w, ca * w
    m1 = (bx + ca * L * 0.45 + nx, by + sa * L * 0.45 + ny)
    m2 = (bx + ca * L * 0.45 - nx, by + sa * L * 0.45 - ny)
    return chain(quad((bx, by), m1, tip, 14), quad(tip, m2, (bx, by), 14))


def _wing_left():
    lead = chain(cubic((486, 384), (440, 330), (390, 292), (334, 282), 30),
                 cubic((334, 282), (270, 272), (200, 250), (132, 222), 40))
    trail = cubic((132, 222), (210, 300), (340, 408), (486, 444), 60)
    return lead, trail


def _cloud(x0, x1, yb, bumps):
    """سحابة منفوشة: قبب فوق وخط تحت"""
    pts = [(x0, yb)]
    n = len(bumps)
    xs = [x0 + (x1 - x0) * k / n for k in range(n + 1)]
    for k, h in enumerate(bumps):
        a, b = xs[k], xs[k + 1]
        pts += cubic((a, yb - (0 if k == 0 else bumps[k - 1] * 0.45)), (a, yb - h * 1.25), (b, yb - h * 1.25), (b, yb - (0 if k == n - 1 else h * 0.45)), 20)[1:]
    pts.append((x0, yb))
    return pts


def birds():
    out = []
    # سحاب تحت
    clouds = [_cloud(640, 900, 700, (34, 58, 40)), _cloud(160, 350, 726, (26, 40, 24))]
    out += seq([outline(c, 1.8, 0.75) for c in clouds], 0.0, 0.12)
    lead, trail = _wing_left()
    wing_l = chain(lead, trail)
    # الريش: الطويل عند طرف الجناح، والقصير على طول الحافة
    feathers_l = []
    for i in range(6):  # primaries
        u = 0.02 + i * 0.055
        bx, by = trail[int(u * (len(trail) - 1))]
        feathers_l.append(_feather(bx + 8, by + 2, math.radians(170 - i * 9), 94 - i * 4, 15))
    for i in range(7):  # secondaries
        u = 0.36 + i * 0.085
        bx, by = trail[int(u * (len(trail) - 1))]
        feathers_l.append(_feather(bx, by - 6, math.radians(122 - i * 4), 66 - i * 3, 21))
    feathers_l.reverse()  # الداخلي تحت
    fl_lines = [outline(p, 1.5, 0.85, "wl") for p in feathers_l]
    fr_lines = [outline(mx(p), 1.5, 0.85, "wr") for p in feathers_l]
    out += together([outline(wing_l, 3.0, 1.0, "wl"), outline(mx(wing_l), 3.0, 1.0, "wr")], 0.12, 0.34)
    out += seq(fl_lines, 0.3, 0.48) + seq(fr_lines, 0.3, 0.48)
    # الجسم + الراس + الديل
    body = chain(cubic((500, 350), (556, 360), (562, 452), (526, 522), 30),
                 cubic((526, 522), (512, 542), (488, 542), (474, 522), 14),
                 cubic((474, 522), (438, 452), (444, 360), (500, 350), 30))
    tail = chain(cubic((482, 516), (456, 560), (440, 592), (446, 618), 20),
                 quad((446, 618), (472, 604), (500, 626), 10), quad((500, 626), (528, 604), (554, 618), 10),
                 cubic((554, 618), (560, 592), (544, 560), (518, 516), 20))
    head = chain(arc(506, 326, 34, math.radians(112), math.radians(394), 40),
                 [(546, 322), (578, 334), (541, 342)])
    out += seq([outline(tail, 2.4, 1.0, "body"), outline(body, 2.8, 1.0, "body"), outline(head, 2.6, 1.0, "body")], 0.46, 0.62)
    # العصفورة التانية جناحها مقفول (ويقبضن) — نازلة بزاوية
    def R(pts, ang=math.radians(18), c=(230, 560)):
        ca, sa = math.cos(ang), math.sin(ang)
        return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]
    small = R(chain(cubic((150, 560), (190, 532), (250, 530), (284, 540), 30),
                    arc(298, 548, 17, math.radians(200), math.radians(330), 12),
                    [(312, 540), (338, 551), (312, 558)],
                    arc(298, 548, 17, math.radians(30), math.radians(110), 8),
                    cubic((292, 565), (260, 588), (196, 590), (150, 560), 30)))
    swing = R(chain(cubic((176, 552), (214, 526), (262, 528), (282, 548), 24),
                    cubic((282, 548), (240, 568), (200, 572), (176, 552), 24),))
    stail = R(chain([(156, 556), (100, 530), (126, 560), (98, 590), (156, 566)]))
    out += seq([outline(stail, 1.8, 0.95, "sb"), outline(small, 2.2, 1.0, "sb"), outline(swing, 1.6, 0.9, "sb")], 0.6, 0.7)
    eye_s = R([(302, 545)])[0]
    # الملي المجسّم (تحت الخطوط)
    fills = []
    for p in feathers_l:
        fills.append(F(p, "wl", 0.95, 0.9, 0.6))
        fills.append(F(mx(p), "wr", 0.95, 0.9, 0.6))
    fills = together(fills, 0.6, 0.78)
    fills += together([F(wing_l, "wl"), F(mx(wing_l), "wr")], 0.66, 0.86)
    fills += seq([F(tail, "body", 1, 1, 0.7), F(body, "body"), F(head, "body", 1, 0.8)], 0.78, 0.94)
    fills += seq([F(stail, "sb", 1, 0.9, 0.6), F(small, "sb"), F(swing, "sb", 1, 1, 0.5)], 0.84, 0.96)
    for c in clouds:
        fills.append(dict(F(c, None, 0.55, 0.5, 0.9, False), t0=0.7, t1=0.9))
    out = fills + out
    # تفاصيل فوق المليان: ريش صغير على الجناح + العين
    det = []
    for k in range(3):
        p = cubic((450 - k * 50, 404 - k * 22), (410 - k * 50, 362 - k * 22), (340 - k * 52, 336 - k * 18), (290 - k * 56, 326 - k * 14), 20)
        det.append(S(p, 1.2, 0.6, GOLD_LO, "wl"))
        det.append(S(mx(p), 1.2, 0.6, GOLD_LO, "wr"))
    for k in range(5):
        det.append(S(quad((500, 528), (476 + k * 12, 572), (458 + k * 21, 612), 10), 1.0, 0.6, GOLD_LO, "body"))
    det = seq(det, 0.9, 0.98)
    det += together([D(516, 318, 4.6, 1.0, (0.18, 0.1, 0.02), "body"), D(517.5, 316.5, 1.5, 1.0, (1, 1, 1), "body"),
                     D(eye_s[0], eye_s[1], 3, 1.0, (0.18, 0.1, 0.02), "sb")], 0.96, 1.0)
    return out + det


def birds_fx(ctx, t, done):
    sky(ctx, t, [(120, 90), (260, 50), (420, 120), (640, 60), (820, 110), (930, 200)])
    # شمس ورا الطير
    a = min(1, t / 2)
    soft_glow(ctx, 500, 330, 260, 0.16 * a)
    for k in range(16):
        ang = k * math.pi / 8 + t * 0.06
        ctx.set_source_rgba(*GOLD, 0.22 * a)
        ctx.set_line_width(1.2)
        ctx.move_to(500 + math.cos(ang) * 150, 330 + math.sin(ang) * 150)
        ctx.line_to(500 + math.cos(ang) * 230, 330 + math.sin(ang) * 230)
        ctx.stroke()
    if done is None:
        return {}
    life = t - done
    sparkles(ctx, life, [(110, 160, 9), (890, 160, 9), (360, 180, 6), (640, 180, 6), (500, 200, 10), (80, 420, 6), (920, 420, 6), (760, 600, 7)])
    fl = math.radians(5) * math.sin(life * 1.6)
    by = 6 * math.sin(life * 1.6 + 0.5)
    wl = _rot(fl, 468, 410, 0, by)
    wr = _rot(-fl, 532, 410, 0, by)
    sb = (0, 10 * math.sin(life * 0.7), 5 * math.sin(life * 1.1))
    return {"wl": wl, "wr": wr, "body": (0, 0, by), "sb": sb}


PIECES.update({
    "seas": dict(n=13, key="055019", style="gold3d", open="مَرَجَ ٱلْبَحْرَيْنِ…", seg=[[30, 650], [660, 1930], [1940, 5200]], ref="﴿ الرحمن : ١٩ ﴾",
                 text="مَرَجَ ٱلْبَحْرَيْنِ يَلْتَقِيَانِ",
                 trans="He released the two seas, meeting [one another];",
                 hook=["مَرَجَ ٱلْبَحْرَيْنِ…", "«مَرَجَ ٱلْبَحْرَيْنِ يَلْتَقِيَانِ»"]),
    "birds": dict(n=14, key="067019", style="gold3d", open="أَوَلَمْ يَرَوْا۟ إِلَى ٱلطَّيْرِ فَوْقَهُمْ…",
                  seg=[[100, 770], [780, 1400], [1410, 1970], [1980, 2530], [2540, 3540], [3550, 7980], [7990, 10750], [10760, 11090], [11100, 13340], [13350, 13900], [13910, 17630], [17640, 19290], [19300, 20100], [20110, 21660], [21670, 24240]],
                  ref="﴿ الملك : ١٩ ﴾",
                  text="أَوَلَمْ يَرَوْا۟ إِلَى ٱلطَّيْرِ فَوْقَهُمْ صَـٰٓفَّـٰتٍ وَيَقْبِضْنَ ۚ مَا يُمْسِكُهُنَّ إِلَّا ٱلرَّحْمَـٰنُ ۚ إِنَّهُۥ بِكُلِّ شَىْءٍۭ بَصِيرٌ",
                  trans="Do they not see the birds above them with wings outspread and [sometimes] folded in? None holds them [aloft] except the Most Merciful. Indeed He is, of all things, Seeing.",
                  hook=["أَوَلَمْ يَرَوْا۟ إِلَى ٱلطَّيْرِ…", "«مَا يُمْسِكُهُنَّ إِلَّا ٱلرَّحْمَـٰنُ»"]),
})
BUILD.update({"seas": (seas, seas_fx), "birds": (birds, birds_fx)})
GLOWK.update({"seas": 0.4, "birds": 0.4})


# ============================================================
#  ١٠ ديسمبر — التين والزيتون (خطوط رفيعة) + الشمس وضحاها (دهبي مجسّم)
# ============================================================
def _nleaf(x, y, a, L, wf=0.17, w=1.8, al=0.9, grp=None):
    r = math.radians(a)
    ex, ey = x + math.cos(r) * L, y + math.sin(r) * L
    nx, ny = -math.sin(r) * L * wf, math.cos(r) * L * wf
    return S(quad((x, y), ((x + ex) / 2 + nx, (y + ey) / 2 + ny), (ex, ey), 16) +
             quad((ex, ey), ((x + ex) / 2 - nx, (y + ey) / 2 - ny), (x, y), 16), w, al, grp=grp)


def _fig_leaf(cx, cy, R, rot, grp=None):
    pts = []
    for i in range(0, 121):
        ph = math.radians(-100 + 200 * i / 120)
        r = R * (0.52 + 0.48 * abs(math.cos(4.5 * ph))) * (1 - 0.18 * (abs(ph) / math.radians(100)) ** 2)
        pts.append((r * math.sin(ph), -r * math.cos(ph)))
    pts = [(0.0, 0.18 * R)] + pts + [(0.0, 0.18 * R)]
    c, s_ = math.cos(rot), math.sin(rot)
    return [(cx + x * c - y * s_, cy + x * s_ + y * c) for x, y in pts]


def _rotpt(cx, cy, x, y, rot):
    c, s_ = math.cos(rot), math.sin(rot)
    return (cx + x * c - y * s_, cy + x * s_ + y * c)


TIN_BASE = (500, 742)


def tin():
    out = []
    # الأرض
    ground = [S(cubic((250, 744), (400, 738), (600, 746), (750, 742), 40), 2.4, 0.9)]
    out += seq(ground, 0.0, 0.06)
    # فرع الزيتون (شمال)
    olive = cubic(TIN_BASE, (430, 650), (330, 560), (205, 420), 70)
    ob = [S(olive, 4.0, 1.0, grp="L"), S([(x + 3, y - 4) for x, y in olive], 1.4, 0.7, grp="L")]
    out += seq(ob, 0.04, 0.28)
    leaves = []
    n = len(olive) - 1
    for k in range(1, 12):
        x, y = olive[int(k * n / 12)]
        side = -1 if k % 2 else 1
        leaves.append(_nleaf(x, y, -112 + side * 58 - 10 * (k / 12), 78 - 3 * k, 0.16, 1.9, 0.95, "L"))
    leaves.append(_nleaf(olive[-1][0], olive[-1][1], -125, 84, 0.16, 1.9, 0.95, "L"))
    out += seq(leaves, 0.26, 0.56)
    # الزيتونات
    ol = []
    for (k, dx, dy) in ((3, -34, 52), (6, 34, 58), (9, -30, 46)):
        x, y = olive[int(k * n / 12)]
        ol.append(S([(x, y), (x + dx * 0.4, y + dy * 0.5), (x + dx, y + dy)], 1.5, 0.85, grp="L"))
        ol.append(D(x + dx, y + dy + 10, 11, 1.0, GOLD, "L", ring=True))
    out += seq(ol, 0.54, 0.66)
    # فرع التين (يمين)
    fig = mx(olive)
    fb = [S(fig, 4.0, 1.0, grp="R"), S([(x - 3, y - 4) for x, y in fig], 1.4, 0.7, grp="R")]
    out += seq(fb, 0.04, 0.28)
    # ورقة تين كبيرة (٥ فصوص) على طرف الفرع + ورقة أصغر
    big = _fig_leaf(792, 392, 150, math.radians(12), "R")
    out += seq([S(big, 2.4, 1.0, grp="R")], 0.56, 0.74)
    veins = []
    for k in range(-2, 3):
        a = math.radians(12) + math.radians(k * 36 * 0.5)
        veins.append(S([(792, 392 + 27), (792 + math.sin(a) * 112, 392 - math.cos(a) * 112)], 1.3, 0.7, grp="R"))
    out += seq(veins, 0.72, 0.8)
    sl = []
    for (k, R_, rot) in ((3, 78, -0.55), (7, 86, 0.75), (9, 70, -0.2)):
        bx, by = fig[int(k * n / 12)]
        sl.append(S(_fig_leaf(bx, by, R_, rot, "R"), 2.0, 0.95, grp="R"))
    out += seq(sl, 0.62, 0.78)
    # حبّة تين (كمثرى) متدلّية
    fx0, fy0 = fig[int(5 * n / 12)]
    stem = [S([(fx0, fy0), (fx0 + 8, fy0 + 26), (fx0 + 4, fy0 + 48)], 1.6, 0.9, grp="R")]
    figf = chain(cubic((fx0 + 4, fy0 + 48), (fx0 - 24, fy0 + 62), (fx0 - 40, fy0 + 110), (fx0 - 12, fy0 + 146), 30),
                 cubic((fx0 - 12, fy0 + 146), (fx0 + 6, fy0 + 166), (fx0 + 52, fy0 + 160), (fx0 + 62, fy0 + 124), 30),
                 cubic((fx0 + 62, fy0 + 124), (fx0 + 70, fy0 + 84), (fx0 + 30, fy0 + 60), (fx0 + 4, fy0 + 48), 30))
    fruit = [S(figf, 2.4, 1.0, grp="R"), S([(fx0 + 20, fy0 + 66), (fx0 + 14, fy0 + 110), (fx0 + 22, fy0 + 150)], 1.1, 0.6, grp="R"),
             S([(fx0 + 36, fy0 + 70), (fx0 + 40, fy0 + 112), (fx0 + 38, fy0 + 140)], 1.1, 0.5, grp="R")]
    out += seq(stem, 0.78, 0.82) + seq(fruit, 0.8, 0.95)
    # نجمة صغيرة وسط التركيبة
    out += together([D(500, 330, 7, 1.0, LIGHT), D(500, 330, 13, 0.5, GOLD, ring=True)], 0.94, 1.0)
    return out


def tin_fx(ctx, t, done):
    sky(ctx, t, [(70, 70), (190, 150), (340, 60), (560, 90), (700, 40), (930, 120), (400, 190), (610, 210)])
    crescent(ctx, 870, 110, 30, t)
    if done is None:
        return {}
    life = t - done
    # ورقة زيتون بتقع
    for k in range(2):
        ph = (life / 6.5 + k * 0.5) % 1
        x = 300 + 120 * k + ph * 170 + 24 * math.sin(ph * 9 + k)
        y = 230 + ph * 440
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(math.sin(ph * 7 + k) * 1.0)
        ctx.set_source_rgba(*GOLD, 0.7 * math.sin(math.pi * ph))
        ctx.set_line_width(1.5)
        ctx.move_to(-11, 0)
        ctx.curve_to(-4, -4, 4, -4, 11, 0)
        ctx.curve_to(4, 4, -4, 4, -11, 0)
        ctx.stroke()
        ctx.restore()
    sparkles(ctx, life, [(790, 190, 8), (240, 300, 7), (500, 330, 10), (700, 600, 6), (330, 600, 6)])
    sw = 0.012 * math.sin(life * 1.2)
    return {"L": (sw, 0, 0), "R": (-sw, 0, 0)}


# ---------------- الشمس وضحاها (gold3d) ----------------
SUN_C = (500, 470)


def _ray(a, r0, r1, wd):
    cx, cy = SUN_C
    ca, sa = math.cos(a), math.sin(a)
    nx, ny = -sa, ca
    return [(cx + ca * r0 + nx * wd, cy + sa * r0 + ny * wd), (cx + ca * r1, cy + sa * r1), (cx + ca * r0 - nx * wd, cy + sa * r0 - ny * wd)]


def shams():
    out = []
    cx, cy = SUN_C
    out += seq([S(arc(cx, cy, 176, 0, 2 * math.pi, 90), 1.8, 0.7, grp="rays")], 0.0, 0.14)
    outl, fills = [], []
    N = 16
    for i in range(N):
        a = 2 * math.pi * i / N
        long_ = (i % 2 == 0)
        pts = _ray(a, 188, 318 if long_ else 262, 20 if long_ else 15)
        outl.append(S(pts + [pts[0]], 2.4, 1.0, grp="rays"))
        fills.append(F(pts, "rays", 1.0, 0.9, 0.8))
    out += seq(outl, 0.12, 0.5)
    out += seq([S(arc(cx, cy, 150, 0, 2 * math.pi, 90), 2.8, 1.0)], 0.46, 0.58)
    out += together(fills, 0.52, 0.8)
    out += together([B(cx, cy, 142)], 0.72, 0.92)
    # لمعة صغيرة وحلقة داخل القرص
    out += together([S(arc(cx, cy, 108, math.radians(200), math.radians(300), 30), 2.2, 0.55, LIGHT)], 0.9, 1.0)
    return out


def shams_fx(ctx, t, done):
    sky(ctx, t, [(60, 60), (180, 140), (320, 50), (700, 60), (850, 150), (950, 70), (90, 640), (910, 650)])
    a = min(1, max(0, (t - 3.0) / 2.5))
    if a > 0:
        soft_glow(ctx, SUN_C[0], SUN_C[1], 260, 0.22 * a)
    if done is None:
        return {}
    life = t - done
    sparkles(ctx, life, [(250, 250, 9), (750, 250, 9), (220, 700, 7), (780, 700, 7), (500, 130, 11), (130, 470, 6), (870, 470, 6)])
    pulse = 1 + 0.015 * math.sin(life * 1.6)
    return {"rays": (life * 0.07, 0, 0)}


PIECES.update({
    "tin": dict(n=15, key="095001", open="وَٱلتِّينِ…", seg=[[30, 1040], [1050, 4050]], ref="﴿ التين : ١ ﴾",
                text="وَٱلتِّينِ وَٱلزَّيْتُونِ",
                trans="By the fig and the olive",
                hook=["وَٱلتِّينِ…", "«وَٱلتِّينِ وَٱلزَّيْتُونِ»"]),
    "shams": dict(n=16, key="091001", style="gold3d", open="وَٱلشَّمْسِ…", seg=[[30, 1040], [1050, 2520]], ref="﴿ الشمس : ١ ﴾",
                  text="وَٱلشَّمْسِ وَضُحَىٰهَا",
                  trans="By the sun and its brightness",
                  hook=["وَٱلشَّمْسِ…", "«وَٱلشَّمْسِ وَضُحَىٰهَا»"]),
})
BUILD.update({"tin": (tin, tin_fx), "shams": (shams, shams_fx)})
GLOWK.update({"tin": 0.85, "shams": 0.4})


# ============================================================
#  ١٠ ديسمبر (دفعة تانية) — العاديات (دهبي مجسّم) + اللؤلؤ والمرجان (خطوط رفيعة)
# ============================================================
def _cr(pts, n=10):
    """Catmull-Rom ناعم بيعدّي على كل النقط"""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    out.append(tuple(pts[-1]))
    return out


def _blob(pts, n=10):
    """شكل مقفول ناعم من نقط تحكّم"""
    P = list(pts) + list(pts[:3])
    out = []
    for i in range(1, len(pts) + 1):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    return out


def _leg(joints, n=8):
    """رجل بمفاصل: joints = [(x, y, نص العرض), ...] → شكل مقفول + خط النص"""
    cl = _cr([(x, y) for x, y, _ in joints], n)
    ws = []
    for i in range(len(joints) - 1):
        for k in range(n):
            ws.append(joints[i][2] + (joints[i + 1][2] - joints[i][2]) * k / n)
    ws.append(joints[-1][2])
    L, R = [], []
    m = len(cl) - 1
    for i, (x, y) in enumerate(cl):
        j0, j1 = max(0, i - 1), min(m, i + 1)
        tx, ty = cl[j1][0] - cl[j0][0], cl[j1][1] - cl[j0][1]
        d = math.hypot(tx, ty) or 1
        nx, ny = -ty / d, tx / d
        L.append((x + nx * ws[i], y + ny * ws[i]))
        R.append((x - nx * ws[i], y - ny * ws[i]))
    return L + R[::-1], cl


def _hoof(x, y, ang, s=13):
    c, s_ = math.cos(ang), math.sin(ang)
    pts = [(-s * 0.8, -s * 0.2), (s * 0.8, -s * 0.2), (s * 1.0, s * 1.05), (-s * 1.05, s * 1.05)]
    return [(x + px * c - py * s_, y + px * s_ + py * c) for px, py in pts]


def _lock(root, ctrl, w0):
    """خصلة شعر (معرفة/ديل) شريط بيرفع"""
    sh, _ = _leg([(root[0], root[1], w0)] + [(x, y, w0 * (1 - (i + 1) / len(ctrl)) * 0.9 + 1.2) for i, (x, y) in enumerate(ctrl)], 8)
    return sh


AD_GROUND = 640
# جسم الحصان من غير رجلين (شكل واحد مقفول، باصص شمال)
H_SIL = [(200, 300), (214, 272), (252, 230), (296, 190), (318, 178), (362, 188), (410, 216), (446, 258), (472, 294),
         (560, 304), (650, 306), (722, 292), (776, 302), (802, 334), (806, 378), (788, 418), (748, 440), (680, 446),
         (600, 456), (520, 466), (462, 462), (420, 436), (400, 396), (382, 350), (356, 306), (338, 272), (316, 290),
         (276, 304), (240, 316), (212, 318)]
FORE = [(436, 432), (458, 440)]      # كتف: بعيدة، قريبة
HIND = [(742, 412), (722, 420)]      # ورك: بعيدة، قريبة
LEG_PH = {"hf": 0.0, "hn": 0.22, "ff": 0.52, "fn": 0.74}   # ترتيب الجري (rotary gallop)
STRIDE = 1.55   # خطوة في الثانية


def _fk(base, segs):
    """مفاصل الرجل: كل جزء (طول، زاوية من الرأسي؛ موجب = لقدّام/شمال)"""
    pts = [base]
    x, y = base
    for L, a in segs:
        x, y = x - L * math.sin(a), y + L * math.cos(a)
        pts.append((x, y))
    return pts


def _leg_pose(kind, ph):
    s = math.sin(2 * math.pi * ph)
    c = math.cos(2 * math.pi * ph)
    r = math.radians
    if kind == "fore":
        a1 = r(8 + 38 * s)                           # الدراع بيتمرجح
        fold = r(95) * max(0.0, c) ** 1.4            # الركبة بتتطوي وهي رايحة لقدّام (مش راجعة)
        a2 = a1 - fold
        return [(98, a1), (80, a2), (22, a2 + r(28) - fold * 0.2)]
    a1 = r(-18 + 30 * s)                             # الفخد
    fold = r(70) * max(0.0, c) ** 1.4
    a2 = a1 + r(32) + fold * 0.9                     # العرقوب بيتني لقدّام
    return [(92, a1 - r(10)), (88, a2 - r(42)), (22, a2 - r(30) + fold * 0.3)]


def _leg_edges(joints, w):
    """حرفين الرجل (قدّام وورا) كخطوط مفتوحة + الحافر"""
    cl = _cr(joints, 8)
    m = len(cl) - 1
    L, R = [], []
    for i, (x, y) in enumerate(cl):
        j0, j1 = max(0, i - 1), min(m, i + 1)
        tx, ty = cl[j1][0] - cl[j0][0], cl[j1][1] - cl[j0][1]
        d = math.hypot(tx, ty) or 1
        nx, ny = -ty / d, tx / d
        u = i / m
        ww = w[0] + (w[1] - w[0]) * min(1, u * 1.6) if u < 0.62 else w[1] + (w[2] - w[1]) * (u - 0.62) / 0.38
        L.append((x + nx * ww, y + ny * ww))
        R.append((x - nx * ww, y - ny * ww))
    (x0, y0), (x1, y1) = cl[-5], cl[-1]
    a = math.atan2(y1 - y0, x1 - x0) - math.pi / 2
    ca, sa = math.cos(a), math.sin(a)
    hf = [(-8, -2), (8, -2), (10, 12), (-11, 12), (-8, -2)]
    hoof = [(x1 + px * ca - py * sa, y1 + px * sa + py * ca) for px, py in hf]
    return L, R, hoof


def _stroke_part(ctx, pts, f, w, a, col=GOLD):
    if f <= 0 or len(pts) < 2:
        return
    budget = plen(pts) * min(1, f)
    ctx.set_source_rgba(*col, a)
    ctx.set_line_width(w)
    ctx.move_to(*pts[0])
    acc = 0
    for i in range(len(pts) - 1):
        d = math.dist(pts[i], pts[i + 1])
        if acc + d >= budget:
            k = (budget - acc) / d if d else 0
            ctx.line_to(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k)
            break
        ctx.line_to(*pts[i + 1])
        acc += d
    ctx.stroke()


def _draw_legs(ctx, ph_t, reveal):
    legs = [("hf", "hind", HIND[0], (15, 9, 6), 0.55), ("ff", "fore", FORE[0], (12, 8, 6), 0.55),
            ("hn", "hind", HIND[1], (17, 10, 6), 1.0), ("fn", "fore", FORE[1], (13, 8, 6), 1.0)]
    for key, kind, base, w, al in legs:
        j = _fk(base, _leg_pose(kind, ph_t + LEG_PH[key]))
        L, R, hoof = _leg_edges(j, w)
        _stroke_part(ctx, L, reveal, 2.2 if al == 1 else 1.8, al)
        _stroke_part(ctx, R, reveal, 2.2 if al == 1 else 1.8, al)
        if reveal >= 1:
            _stroke_part(ctx, hoof, 1, 2.0, al)
            # مفصل الركبة/العرقوب نقطة صغيرة
            ctx.set_source_rgba(*GOLD, 0.5 * al)
            ctx.arc(j[2][0], j[2][1], 2.2, 0, 2 * math.pi)
            ctx.fill()


def _hoof_dust(ctx, life):
    """عفرة بتطلع من كل حافر لحظة ما يزق الأرض ويرجع لورا"""
    legs = [("hf", "hind", HIND[0], 0.6), ("ff", "fore", FORE[0], 0.6), ("hn", "hind", HIND[1], 1.0), ("fn", "fore", FORE[1], 1.0)]
    PUSH = 0.72          # آخر الخطوة على الأرض (الرجل في أبعد نقطة لورا)
    for key, kind, base, al in legs:
        off = LEG_PH[key]
        n = math.floor(life * STRIDE + off - PUSH)
        for back in range(3):
            te = (n - back + PUSH - off) / STRIDE
            age = life - te
            if age < 0 or age > 1.5:
                continue
            j = _fk(base, _leg_pose(kind, PUSH))
            hx, hy = j[-1]
            hy = max(hy, AD_GROUND - 8)
            u = age / 1.5
            fade = (1 - u) ** 1.3 * al
            for g in range(6):
                gx = hx + 30 + 150 * u * (0.7 + 0.12 * g) + 10 * math.sin(g * 2.3)
                gy = hy - 50 * u * (0.5 + 0.18 * g) + 60 * u * u - 6 * (g % 3)
                gr = 5 + 26 * u * (0.6 + 0.1 * g)
                soft_glow(ctx, gx, gy, gr * 1.6, 0.40 * fade, (0.95, 0.80, 0.52))
                ctx.set_source_rgba(*GOLD, 0.8 * fade)
                ctx.arc(gx + gr * 0.3, gy - gr * 0.2, 1.4 + 1.2 * (g % 2), 0, 2 * math.pi)
                ctx.fill()


def _tail_lines(life, wave=1.0):
    out = []
    for k in range(6):
        pts = []
        for i in range(26):
            u = i / 25
            x = 800 + u * (130 + 10 * k)
            y = 326 - 34 * u + (70 + 16 * k) * u * u + wave * 12 * u * math.sin(u * 5 - life * 7 + k * 0.6)
            pts.append((x, y))
        out.append(pts)
    return out


def adiyat():
    out = []
    ground = [S(cubic((80, AD_GROUND), (380, AD_GROUND - 4), (640, AD_GROUND + 4), (940, AD_GROUND), 60), 2.2, 0.85),
              S(cubic((180, AD_GROUND + 24), (420, AD_GROUND + 20), (620, AD_GROUND + 28), (820, AD_GROUND + 24), 40), 1.2, 0.4)]
    out += seq(ground, 0.0, 0.06)
    sil = _blob(H_SIL, 8)
    out += seq([S(sil + [sil[0]], 2.6, 1.0, grp="H")], 0.05, 0.42)
    # ودنين
    out += seq([S(_cr([(312, 182), (318, 150), (326, 128), (334, 154), (332, 182)], 6), 2.2, 1.0, grp="H"),
                S(_cr([(300, 188), (298, 160), (304, 140), (314, 162)], 6), 1.6, 0.6, grp="H")], 0.4, 0.46)
    # تفاصيل جوّه: عين، منخار، بوق، خد، كتف، ورك، بطن
    det = [S(_cr([(256, 226), (266, 220), (276, 226)], 6), 1.6, 0.9, grp="H"),
           S(_cr([(208, 286), (216, 278), (224, 288)], 6), 1.8, 0.9, grp="H"),
           S(_cr([(206, 306), (222, 310), (238, 304)], 6), 1.4, 0.7, grp="H"),
           S(_cr([(300, 222), (322, 244), (326, 272), (312, 290)], 8), 1.6, 0.75, grp="H"),
           S(_cr([(444, 300), (468, 340), (474, 390), (458, 432)], 10), 1.6, 0.7, grp="H"),
           S(_cr([(700, 308), (744, 330), (756, 380), (740, 414)], 10), 1.6, 0.7, grp="H"),
           S(_cr([(520, 440), (600, 446), (680, 432)], 10), 1.2, 0.45, grp="H")]
    out += seq(det, 0.44, 0.62)
    out += together([D(266, 230, 4.6, 1.0, GOLD, "H"), D(267.5, 228.5, 1.4, 1.0, (1, 1, 0.95), "H")], 0.6, 0.64)
    # المعرفة: خطوط طايرة لورا
    crest = _cr([(318, 178), (362, 188), (410, 216), (446, 258), (468, 290)], 6)
    mane = []
    for k, i in enumerate(range(1, len(crest) - 1, 2)):
        x, y = crest[i]
        L = 64 + 12 * (k % 3)
        mane.append(S(_cr([(x, y), (x + L * 0.4, y - 26), (x + L * 0.75, y - 26 + 6 * (k % 2)), (x + L, y - 14 - 10 * (k % 2))], 6),
                      1.8 if k % 2 else 1.3, 0.95 if k % 2 else 0.7, grp="M"))
    mane.append(S(_cr([(312, 186), (296, 200), (282, 206), (268, 204)], 6), 1.6, 0.85, grp="M"))
    out += seq(mane, 0.6, 0.78)
    # لمعة فوق الضهر
    out += seq([S(_cr([(480, 298), (560, 300), (650, 302), (718, 288)], 10), 1.4, 0.55, LIGHT, "H")], 0.9, 1.0)
    return out


def adiyat_fx(ctx, t, done):
    sky(ctx, t, [(80, 80), (210, 150), (420, 70), (620, 110), (760, 50), (930, 150), (560, 190)])
    life = 0.0 if done is None else t - done
    ph_t = (life * STRIDE) % 1 if done is not None else 0.1
    bob = 0 if done is None else 7 * math.sin(2 * math.pi * (ph_t * 2 + 0.15))
    reveal = min(1, max(0, (t - 4.2) / 2.2))       # الرجلين بتترسم بعد الجسم
    treveal = min(1, max(0, (t - 3.6) / 1.6))
    ctx.save()
    ctx.translate(0, bob)
    # الرجلين والديل يترسموا برّه الجسم بس (من غير ما يعدّوا فوق خط البطن)
    sil = _blob(H_SIL, 8)
    ctx.new_path()
    ctx.rectangle(-50, -50, 1100, 900)
    ctx.move_to(*sil[0])
    for p_ in sil[1:]:
        ctx.line_to(*p_)
    ctx.close_path()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.clip()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    for pts in _tail_lines(life, 1.0 if done is not None else 0.0):
        _stroke_part(ctx, pts, treveal, 1.6, 0.85)
    _draw_legs(ctx, ph_t, reveal)
    ctx.restore()
    if done is None:
        return {}
    # عفرة من الحوافر + خطوط سرعة
    _hoof_dust(ctx, life)
    for k in range(5):
        ph = (life / 0.9 + k / 5) % 1
        x0 = 960 - ph * 860
        yy = AD_GROUND + 10 + 7 * k
        ctx.set_source_rgba(*GOLD, 0.4 * math.sin(math.pi * ph))
        ctx.set_line_width(1.4)
        ctx.move_to(x0, yy)
        ctx.line_to(x0 + 70 + 30 * (k % 2), yy)
        ctx.stroke()
    # الضَّبْح: نفَس قدّام المنخار
    ph = (life / 0.65) % 1
    for k in range(3):
        ctx.set_source_rgba(1, 0.95, 0.8, 0.55 * math.sin(math.pi * ph) * (1 - 0.3 * k))
        ctx.set_line_width(1.5)
        ctx.arc(192 - ph * 44 - 12 * k, 296 + bob + 5 * k, 6 + ph * 12 + 3 * k, math.radians(120), math.radians(240))
        ctx.stroke()
    sparkles(ctx, life, [(560, 200, 9), (150, 430, 6), (640, 560, 6), (900, 200, 8), (360, 560, 6)])
    return {"H": (0, 0, bob), "M": (0.03 * math.sin(life * 9), 0, bob)}


# ---------------- اللؤلؤ والمرجان (خطوط رفيعة) ----------------
SH_C = (520, 600)   # مفصلة المحارة


def _coral(x, y, ang, L, depth, out, grp):
    if depth == 0 or L < 14:
        out.append(D(x, y, 4.2, 0.9, GOLD, grp, ring=True))
        return
    r = math.radians(ang)
    ex, ey = x + math.cos(r) * L, y + math.sin(r) * L
    bend = 0.18 * L * (1 if depth % 2 else -1)
    out.append(S(quad((x, y), ((x + ex) / 2 - math.sin(r) * bend, (y + ey) / 2 + math.cos(r) * bend), (ex, ey), 14),
                 1.0 + 0.6 * depth, 0.95, grp=grp))
    _coral(ex, ey, ang - 26, L * 0.74, depth - 1, out, grp)
    _coral(ex, ey, ang + 24, L * 0.7, depth - 1, out, grp)


def lulu():
    out = []
    # البحرين: موج فوق من الشمال ومن اليمين وبينهم حد رفيع
    wl, wr = [], []
    for r in range(3):
        y = 110 + r * 34
        wl.append(S([(x, y + 9 * math.sin(x / 38 + r)) for x in range(90, 486, 6)], 2.0 - r * 0.4, 0.85 - r * 0.2))
        wr.append(S([(x, y + 12 * math.sin(x / 26 + r * 2)) for x in range(910, 514, -6)], 2.0 - r * 0.4, 0.85 - r * 0.2))
    out += together(wl[:1] + wr[:1], 0.0, 0.14) + together(wl[1:] + wr[1:], 0.06, 0.2)
    out += seq([S([(500, 90), (500, 210)], 1.2, 0.5, LIGHT)], 0.16, 0.22)
    # قاع البحر
    out += seq([S(cubic((80, 700), (360, 690), (640, 712), (930, 698), 60), 2.2, 0.85),
                S(cubic((160, 726), (420, 720), (600, 732), (840, 724), 40), 1.2, 0.4)], 0.18, 0.28)
    # المحارة: النص اللي تحت (مروحة بضلوع) + الغطا مفتوح لفوق
    cx, cy = SH_C
    low = chain(cubic((cx - 170, cy), (cx - 150, cy + 80), (cx + 150, cy + 80), (cx + 170, cy), 40))
    lid = chain(cubic((cx - 170, cy), (cx - 190, cy - 120), (cx + 60, cy - 230), (cx + 170, cy - 140), 40))
    out += seq([S(low, 2.8), S([(cx - 170, cy), (cx + 170, cy)], 2.2, 0.9)], 0.28, 0.44)
    ribs = []
    for k in range(1, 9):
        u = k / 9
        x, y = low[int(u * (len(low) - 1))]
        ribs.append(S(quad((cx + (u - 0.5) * 120, cy + 8), ((x + cx) / 2, (y + cy) / 2 + 10), (x, y), 12), 1.4, 0.75))
    out += seq(ribs, 0.4, 0.52)
    out += seq([S(lid, 2.8, 1.0, grp="lid"), S([(cx - 170, cy), (cx + 170, cy - 140)], 1.6, 0.8, grp="lid")], 0.44, 0.58)
    lribs = []
    for k in range(1, 9):
        u = k / 9
        x, y = lid[int(u * (len(lid) - 1))]
        bx, by = cx - 170 + u * 340 * 0.95, cy - u * 140 * 0.95
        lribs.append(S(quad((bx, by), ((x + bx) / 2, (y + by) / 2 - 6), (x, y), 12), 1.3, 0.7, grp="lid"))
    out += seq(lribs, 0.54, 0.64)
    # اللولي
    out += together([D(cx + 6, cy - 34, 30, 0.25, LIGHT), D(cx + 6, cy - 34, 22, 1.0, GOLD, ring=True)], 0.62, 0.7)
    out += together([D(cx + 6, cy - 34, 20, 1.0, LIGHT), D(cx - 2, cy - 42, 6, 1.0, (1, 1, 0.95))], 0.68, 0.76)
    # المرجان: شمال كبير ويمين صغير
    cl, cr = [], []
    _coral(200, 700, -88, 118, 5, cl, "C")
    _coral(840, 702, -96, 86, 3, cr, "C2")
    out += seq(cl, 0.62, 0.9) + seq(cr, 0.7, 0.92)
    # حصى صغيرة على القاع
    out += together([D(330, 702, 5, 0.8, GOLD, ring=True), D(372, 706, 3.5, 0.7), D(700, 708, 4.5, 0.8, GOLD, ring=True),
                     D(740, 704, 3, 0.7)], 0.9, 0.98)
    return out


def lulu_fx(ctx, t, done):
    sky(ctx, t, [(70, 60), (930, 60), (500, 40)])
    if done is None:
        return {}
    life = t - done
    # فقاقيع طالعة من المحارة والمرجان
    for k in range(9):
        ph = (life / 4.2 + k / 9) % 1
        x0 = (SH_C[0] + 6, 210, 840)[k % 3] + 18 * math.sin(k * 2.1)
        x = x0 + 10 * math.sin(ph * 8 + k)
        y = (SH_C[1] - 60 if k % 3 == 0 else 560) - ph * 300
        r = 3 + 4 * ((k * 7) % 5) / 5
        ctx.set_source_rgba(*GOLD, 0.7 * math.sin(math.pi * ph))
        ctx.set_line_width(1.3)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.stroke()
    # نور اللولي بينبض
    pl = 0.5 + 0.5 * math.sin(life * 2.2)
    soft_glow(ctx, SH_C[0] + 6, SH_C[1] - 34, 90 + 20 * pl, 0.16 + 0.12 * pl)
    sparkles(ctx, life, [(SH_C[0] + 40, SH_C[1] - 80, 9), (300, 420, 6), (760, 440, 6), (500, 260, 7)])
    return {"lid": (-0.03 * (0.5 + 0.5 * math.sin(life * 1.1)), 0, 0),
            "C": (0.012 * math.sin(life * 1.3), 0, 0), "C2": (-0.014 * math.sin(life * 1.5 + 1), 0, 0)}


PIECES.update({
    "adiyat": dict(n=17, key="100001", open="وَٱلْعَـٰدِيَـٰتِ…", seg=[[100, 1830], [1840, 2800]], ref="﴿ العاديات : ١ ﴾",
                   text="وَٱلْعَـٰدِيَـٰتِ ضَبْحًا",
                   trans="By the racers, panting,",
                   hook=["وَٱلْعَـٰدِيَـٰتِ…", "«وَٱلْعَـٰدِيَـٰتِ ضَبْحًا»"]),
    "lulu": dict(n=18, key="055022", open="يَخْرُجُ مِنْهُمَا…", seg=[[30, 880], [890, 1710], [1720, 2830], [2840, 6680]], ref="﴿ الرحمن : ٢٢ ﴾",
                 text="يَخْرُجُ مِنْهُمَا ٱللُّؤْلُؤُ وَٱلْمَرْجَانُ",
                 trans="From both of them emerge pearl and coral.",
                 hook=["يَخْرُجُ مِنْهُمَا…", "«ٱللُّؤْلُؤُ وَٱلْمَرْجَانُ»"]),
})
BUILD.update({"adiyat": (adiyat, adiyat_fx), "lulu": (lulu, lulu_fx)})
GLOWK.update({"adiyat": 0.85, "lulu": 0.85})



# ============================================================
#  ١٩ ديسمبر — النجم والشجر (خطوط رفيعة) + السماء والطارق (دهبي مجسّم)
#  النص والتوقيت من Quran.com (by_key 55:6 و 86:1 + recitations 7/2/9/6)
# ============================================================
NJ_BASE = (520, 738)


def _pivot(ang, px, py):
    """دوران حوالين نقطة (px,py) بدل مركز الصندوق (500,470)"""
    rx, ry = px - 500, py - 470
    c, s_ = math.cos(ang), math.sin(ang)
    return (ang, rx - (rx * c - ry * s_), ry - (rx * s_ + ry * c))


def _star4(x, y, r, w=1.4, a=0.9, grp=None):
    """نجمة خطوط بأربع سنون ناعمة"""
    pts = []
    for k in range(4):
        a0 = k * math.pi / 2
        tip = (x + r * math.cos(a0), y + r * math.sin(a0))
        nxt = (x + r * math.cos(a0 + math.pi / 2), y + r * math.sin(a0 + math.pi / 2))
        seg = quad(tip, (x + r * 0.16 * math.cos(a0 + math.pi / 4), y + r * 0.16 * math.sin(a0 + math.pi / 4)), nxt, 12)
        pts += seg if not pts else seg[1:]
    return S(pts, w, a, grp=grp)


def _tuft(x, y, h, n, lean, grp):
    out = []
    for k in range(n):
        u = (k - (n - 1) / 2) / max(1, (n - 1) / 2)
        hh = h * (1 - 0.35 * abs(u))
        tip = (x + u * h * 0.55 + lean * hh, y - hh)
        out.append(S(quad((x + u * 6, y), (x + u * h * 0.12, y - hh * 0.6), tip, 14), 1.5, 0.85, grp=grp))
    return out


def _herb(x, y, h, side, grp):
    """نبتة صغيرة من غير ساق طويل (النجم): ورق خارج من الأرض"""
    out = [S(quad((x, y), (x + side * 8, y - h * 0.5), (x + side * 4, y - h), 16), 1.6, 0.9, grp=grp)]
    for k in range(4):
        u = (k + 1) / 5
        px, py = x + side * 7 * u, y - h * u
        out.append(_nleaf(px, py, -90 + (-1) ** k * 52, 26 - 3 * k, 0.22, 1.4, 0.85, grp))
    out.append(D(x + side * 4, y - h - 6, 4, 0.95, LIGHT, grp))
    return out


def najm():
    out = []
    bx, by = NJ_BASE
    # الأرض: تلّة ناعمة + خط تاني باهت
    out += seq([S(cubic((70, 748), (300, 724), (720, 730), (930, 750), 60), 2.4, 0.9),
                S(cubic((150, 768), (380, 756), (640, 762), (860, 772), 40), 1.1, 0.4)], 0.0, 0.08)
    # الجذع: خطين بيضيقوا لفوق + جذور
    tl = cubic((bx - 28, by), (bx - 14, by - 90), (bx - 30, by - 190), (bx - 8, by - 300), 50)
    tr = cubic((bx + 26, by), (bx + 18, by - 100), (bx + 2, by - 200), (bx + 12, by - 300), 50)
    out += together([S(tl, 2.8, 1.0, grp="T"), S(tr, 2.8, 1.0, grp="T")], 0.06, 0.26)
    roots = [S(quad((bx - 26, by - 4), (bx - 60, by + 2), (bx - 92, by + 12), 14), 1.8, 0.85, grp="T"),
             S(quad((bx + 24, by - 4), (bx + 58, by + 2), (bx + 86, by + 14), 14), 1.8, 0.85, grp="T"),
             S(quad((bx - 6, by), (bx - 14, by + 10), (bx - 30, by + 20), 10), 1.4, 0.7, grp="T")]
    out += together(roots, 0.08, 0.2)
    bark = []
    for k in range(5):
        yy = by - 40 - k * 48
        bark.append(S(quad((bx - 14 + k % 2 * 6, yy), (bx - 4, yy - 14), (bx - 8 + k % 2 * 10, yy - 30), 8), 1.0, 0.5, grp="T"))
    out += seq(bark, 0.22, 0.3)
    # الفروع (منحنيات) — وكل فرع عليه ورق
    top = (bx + 2, by - 300)
    branches = [cubic(top, (bx - 60, by - 340), (bx - 150, by - 360), (bx - 230, by - 330), 40),
                cubic(top, (bx + 60, by - 345), (bx + 150, by - 370), (bx + 232, by - 336), 40),
                cubic((bx - 10, by - 250), (bx - 80, by - 270), (bx - 140, by - 280), (bx - 190, by - 250), 30),
                cubic((bx + 8, by - 240), (bx + 80, by - 262), (bx + 140, by - 268), (bx + 196, by - 238), 30),
                cubic(top, (bx - 20, by - 380), (bx - 40, by - 430), (bx - 70, by - 470), 36),
                cubic(top, (bx + 24, by - 390), (bx + 50, by - 440), (bx + 84, by - 476), 36),
                cubic(top, (bx + 4, by - 360), (bx + 2, by - 420), (bx + 6, by - 500), 30)]
    out += seq([S(b, 2.4 - 0.15 * (i % 3), 0.95, grp="T") for i, b in enumerate(branches)], 0.26, 0.5)
    leaves = []
    rnd = random.Random(19)
    for i, b in enumerate(branches):
        n = len(b) - 1
        cnt = 7 if i < 2 or i >= 4 else 5
        for k in range(1, cnt + 1):
            x, y = b[int(n * k / (cnt + 0.3))]
            dx, dy = b[min(n, int(n * k / (cnt + 0.3)) + 2)][0] - x, b[min(n, int(n * k / (cnt + 0.3)) + 2)][1] - y
            base = math.degrees(math.atan2(dy, dx))
            side = 1 if k % 2 else -1
            leaves.append(_nleaf(x, y, base + side * (48 + rnd.uniform(-8, 8)), 44 + rnd.uniform(-6, 8), 0.2, 1.5, 0.9, "T"))
        ex, ey = b[-1]
        leaves.append(_nleaf(ex, ey, math.degrees(math.atan2(b[-1][1] - b[-3][1], b[-1][0] - b[-3][0])), 50, 0.2, 1.6, 0.95, "T"))
    out += seq(leaves, 0.46, 0.8)
    # ثمرات صغيرة منوّرة جوّه الشجرة
    out += together([D(bx - 120, by - 300, 6, 1.0, LIGHT, "T"), D(bx + 130, by - 312, 6, 1.0, LIGHT, "T"),
                     D(bx - 30, by - 420, 5, 1.0, LIGHT, "T"), D(bx + 60, by - 400, 5, 1.0, LIGHT, "T")], 0.78, 0.86)
    # النبات اللي من غير ساق (شمال ويمين)
    g1 = _herb(250, 736, 70, 1, "G1") + _tuft(200, 738, 46, 5, 0.25, "G1") + _tuft(310, 734, 34, 4, 0.2, "G1")
    g2 = _herb(790, 740, 62, -1, "G2") + _tuft(840, 742, 42, 5, 0.25, "G2") + _tuft(730, 738, 30, 4, 0.2, "G2")
    out += seq(g1, 0.62, 0.86) + seq(g2, 0.66, 0.9)
    # النجوم: نجمة كبيرة فوق شمال + نجوم أصغر
    stars = [_star4(170, 150, 46, 2.0, 1.0, "S1"), _star4(840, 120, 30, 1.6, 0.95, "S2"),
             _star4(700, 230, 18, 1.3, 0.85, "S3"), _star4(300, 260, 16, 1.2, 0.8, "S3")]
    out += seq(stars, 0.82, 0.96)
    out += together([D(170, 150, 6, 1.0, LIGHT), D(840, 120, 4, 1.0, LIGHT), D(170, 150, 64, 0.12, LIGHT)], 0.92, 1.0)
    return out


def najm_fx(ctx, t, done):
    sky(ctx, t, [(60, 70), (330, 60), (460, 140), (600, 70), (950, 220), (90, 330), (920, 400), (560, 180)])
    if done is None:
        return {}
    life = t - done
    # السجود: ميلة هادية لقدّام ورجوع — الشجرة والنبات مع بعض
    k = 0.5 - 0.5 * math.cos(min(1, life / 2.2) * math.pi) if life < 2.2 else 0.5 + 0.5 * math.cos((life - 2.2) * 0.9)
    ang = 0.05 * k
    sparkles(ctx, life, [(170, 150, 12), (840, 120, 9), (700, 230, 6), (300, 260, 6), (450, 90, 5)])
    # نور خفيف نازل من النجمة الكبيرة
    soft_glow(ctx, 170, 150, 120, 0.10 + 0.06 * math.sin(life * 1.6))
    # ورقة بتقع
    ph = (life / 7.0) % 1
    x = 640 + ph * 160 + 22 * math.sin(ph * 9)
    y = 330 + ph * 380
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.sin(ph * 7) * 1.1)
    ctx.set_source_rgba(*GOLD, 0.75 * math.sin(math.pi * ph))
    ctx.set_line_width(1.5)
    ctx.move_to(-11, 0)
    ctx.curve_to(-4, -4, 4, -4, 11, 0)
    ctx.curve_to(4, 4, -4, 4, -11, 0)
    ctx.stroke()
    ctx.restore()
    return {"T": _pivot(ang, *NJ_BASE), "G1": _pivot(ang * 1.6, 250, 738), "G2": _pivot(ang * 1.6, 790, 740),
            "S1": _pivot(0.06 * math.sin(life * 0.7), 170, 150)}


# ---------------- السماء والطارق (gold3d) ----------------
TQ_C = (500, 430)


def _star_pts(cx, cy, n, r_long, r_short, r_in, rot=0.0):
    tips, inner = [], []
    for k in range(2 * n):
        a = rot + k * math.pi / n - math.pi / 2
        r = r_long if k % 2 == 0 else r_short
        tips.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        a2 = a + math.pi / (2 * n)
        inner.append((cx + r_in * math.cos(a2), cy + r_in * math.sin(a2)))
    return tips, inner


def tariq():
    out = []
    cx, cy = TQ_C
    # الأفق: جبال بعيدة بخط دهبي
    hills = chain(cubic((40, 760), (140, 690), (210, 650), (290, 700), 30),
                  cubic((290, 700), (350, 735), (420, 690), (500, 716), 30),
                  cubic((500, 716), (580, 742), (660, 660), (760, 690), 30),
                  cubic((760, 690), (840, 712), (900, 700), (960, 760), 30))
    out += seq([S(hills, 2.2, 0.85), S(cubic((40, 776), (360, 768), (640, 772), (960, 776), 40), 1.1, 0.4)], 0.0, 0.12)
    # مدار رفيع حوالين النجمة
    out += seq([S(arc(cx, cy, 262, -math.pi / 2, 1.5 * math.pi, 110), 1.3, 0.55, grp="orb")], 0.08, 0.26)
    # النجمة الثاقبة: ٤ سنون طويلة + ٤ قصيرة — الخط الأول وبعدين الأوجه بتتملى
    tips, inner = _star_pts(cx, cy, 4, 236, 120, 40)
    N = len(tips)
    ring = []
    for k in range(N):
        ring += [inner[k - 1], tips[k]]
    ring.append(inner[-1])
    out += seq([S(ring + [ring[0]], 2.6, 1.0, grp="star")], 0.22, 0.48)
    rays = [S([(cx, cy), tips[k]], 1.2, 0.6, LIGHT, grp="star") for k in range(N)]
    out += seq(rays, 0.4, 0.52)
    facets = []
    for k in range(N):
        L, T, R = inner[k - 1], tips[k], inner[k]
        facets.append(F([(cx, cy), L, T], "star", 1.0, 0.55, 1.0))
        facets.append(F([(cx, cy), T, R], "star", 1.0, 1.0, 0.25))
    out += together(facets, 0.5, 0.82)
    out += together([B(cx, cy, 40, "star")], 0.78, 0.92)
    # نجوم دهبي صغيرة مجسّمة على المدار
    orb = []
    for k, a in enumerate((-60, 30, 140, 215)):
        r = math.radians(a)
        orb.append(B(cx + 262 * math.cos(r), cy + 262 * math.sin(r), 9 - (k % 2) * 3, "orb"))
    out += together(orb, 0.84, 0.96)
    # هلال صغير فوق يمين
    cres = chain(arc(870, 110, 34, math.radians(70), math.radians(330), 40),
                 list(reversed(arc(884, 100, 28, math.radians(58), math.radians(322), 40))))
    out += seq([outline(cres, 2.0, 1.0)], 0.9, 0.96)
    out += together([F(cres, None, 1.0, 0.8, 0.8, False)], 0.94, 1.0)
    return out


def tariq_fx(ctx, t, done):
    sky(ctx, t, [(60, 60), (200, 140), (330, 50), (680, 70), (130, 420), (900, 380), (80, 600), (930, 600), (600, 150)])
    cx, cy = TQ_C
    a = min(1, max(0, (t - 3.0) / 2.5))
    if a > 0:
        soft_glow(ctx, cx, cy, 330, 0.20 * a)
    if done is None:
        return {}
    life = t - done
    pl = 0.5 + 0.5 * math.sin(life * 2.0)
    soft_glow(ctx, cx, cy, 140 + 30 * pl, 0.18 + 0.14 * pl, (1, 0.95, 0.75))
    # «الثاقب»: شعاع نور بيخرق الضلمة من السنون الطويلة
    for k in range(4):
        ang = -math.pi / 2 + k * math.pi / 2 + 0.06 * math.sin(life * 0.5)
        ph = (life / 2.6 + k * 0.25) % 1
        r0, r1 = 250, 250 + 170 * ph
        g = cairo.LinearGradient(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))
        g.add_color_stop_rgba(0, 1, 0.92, 0.65, 0.0)
        g.add_color_stop_rgba(1, 1, 0.92, 0.65, 0.65 * math.sin(math.pi * ph))
        ctx.set_source(g)
        ctx.set_line_width(2.2)
        ctx.move_to(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang))
        ctx.line_to(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang))
        ctx.stroke()
    sparkles(ctx, life, [(250, 230, 8), (760, 240, 8), (230, 600, 6), (780, 610, 6), (500, 120, 9), (120, 300, 5), (880, 470, 5)])
    return {"star": _pivot(0.06 * math.sin(life * 0.5), cx, cy), "orb": _pivot(-life * 0.03, cx, cy)}


PIECES.update({
    "najm": dict(n=19, key="055006", open="وَٱلنَّجْمُ وَٱلشَّجَرُ…", seg=[[30, 1580], [1590, 2700], [2710, 5800]], ref="﴿ الرحمن : ٦ ﴾",
                 text="وَٱلنَّجْمُ وَٱلشَّجَرُ يَسْجُدَانِ",
                 trans="And the stars and trees prostrate.",
                 hook=["وَٱلنَّجْمُ وَٱلشَّجَرُ…", "«وَٱلنَّجْمُ وَٱلشَّجَرُ يَسْجُدَانِ»"]),
    "tariq": dict(n=20, key="086001", style="gold3d", open="وَٱلسَّمَآءِ…", seg=[[30, 3170], [3180, 4400]], ref="﴿ الطارق : ١ ﴾",
                  text="وَٱلسَّمَآءِ وَٱلطَّارِقِ",
                  trans="By the sky and the night comer",
                  hook=["وَٱلسَّمَآءِ…", "«وَٱلسَّمَآءِ وَٱلطَّارِقِ»"]),
})
BUILD.update({"najm": (najm, najm_fx), "tariq": (tariq, tariq_fx)})
GLOWK.update({"najm": 0.85, "tariq": 0.4})


# ============================================================
#  ٢٤ ديسمبر — المرعى (خطوط رفيعة) + السماء المرفوعة (دهبي مجسّم)
#  النص والتوقيت من Quran.com (by_key 87:4 و 88:18 + recitations 7/2/9/6)
# ============================================================
def _flower(x, y, stem, grp, petals=6, R=17):
    out = [S(quad((x, y), (x + 5, y - stem * 0.5), (x, y - stem), 16), 1.5, 0.9, grp=grp)]
    out.append(_nleaf(x + 2, y - stem * 0.45, -35, 20, 0.25, 1.3, 0.8, grp))
    for k in range(petals):
        out.append(_nleaf(x, y - stem, k * 360 / petals - 90, R, 0.3, 1.4, 0.95, grp))
    out.append(D(x, y - stem, 3.6, 1.0, LIGHT, grp))
    return out


def _sprout(x, y, h, side, nl, grp, L0=58):
    """نبتة طالعة من الأرض: ساق بتتحني وأوراق متبادلة وبرعم نوّر فوق"""
    stem = quad((x, y), (x + side * 16, y - h * 0.55), (x + side * 8, y - h), 26)
    out = [S(stem, 2.2, 0.95, grp=grp)]
    for k in range(nl):
        u = (k + 1) / (nl + 1)
        px, py = stem[int(25 * u)]
        s_ = 1 if k % 2 == 0 else -1
        out.append(_nleaf(px, py, -90 + s_ * 58, L0 - 4 * k, 0.24, 1.6, 0.92, grp))
    ex, ey = stem[-1]
    out.append(_nleaf(ex, ey, -90 + side * 8, L0 * 0.7, 0.22, 1.6, 0.95, grp))
    out.append(D(ex + side * 2, ey - 6, 4.5, 1.0, LIGHT, grp))
    return out


def mar3a():
    out = []
    # الأرض: تلال ناعمة بخطين
    out += seq([S(cubic((40, 742), (220, 700), (420, 724), (560, 716), 40) + cubic((560, 716), (700, 708), (840, 690), (960, 726), 40)[1:], 2.4, 0.9),
                S(cubic((120, 768), (360, 752), (640, 764), (900, 756), 40), 1.1, 0.4),
                S(cubic((60, 690), (180, 640), (300, 650), (420, 690), 30), 1.2, 0.45)], 0.0, 0.1)
    # الشمس فوق يمين: دايرة + أشعة
    out += seq([S(arc(850, 170, 58, 0, 2 * math.pi, 60), 2.4, 1.0, grp="sun")], 0.08, 0.2)
    rays = []
    for k in range(12):
        a = k * math.pi / 6
        rays.append(S([(850 + 66 * math.cos(a), 170 + 66 * math.sin(a)), (850 + (88 if k % 2 == 0 else 80) * math.cos(a), 170 + (88 if k % 2 == 0 else 80) * math.sin(a))], 1.6, 0.8, grp="sun"))
    out += together(rays, 0.18, 0.28)
    # النبتة الكبيرة في النص
    out += seq(_sprout(500, 722, 340, 1, 9, "G0", 88), 0.26, 0.52)
    # نبتتين جنبها
    out += seq(_sprout(330, 726, 210, -1, 5, "G1", 60), 0.46, 0.62)
    out += seq(_sprout(690, 716, 250, 1, 6, "G2", 66), 0.52, 0.68)
    # حشيش على صفّين
    gl = _tuft(200, 744, 80, 7, 0.2, "G1") + _tuft(420, 738, 40, 5, -0.2, "G0") + _tuft(110, 752, 38, 4, 0.2, "G1")
    gr = _tuft(590, 730, 46, 5, 0.2, "G2") + _tuft(870, 726, 84, 7, -0.2, "G2") + _tuft(900, 736, 38, 4, 0.2, "G2")
    out += seq(gl, 0.62, 0.84) + seq(gr, 0.66, 0.88)
    # زهور صغيرة
    out += seq(_flower(215, 744, 110, "G1", 6, 24) + _flower(800, 722, 130, "G2", 6, 28) + _flower(590, 724, 80, "G0", 5, 22) + _flower(420, 730, 70, "G0", 5, 20), 0.8, 0.96)
    # نقط ندى منوّرة
    out += together([D(430, 716, 3.5, 1.0, LIGHT, "G0"), D(640, 704, 3.5, 1.0, LIGHT, "G2"), D(180, 734, 3.0, 1.0, LIGHT, "G1")], 0.94, 1.0)
    return out


def mar3a_fx(ctx, t, done):
    sky(ctx, t, [(80, 90), (240, 150), (420, 70), (640, 120), (120, 300), (930, 360), (330, 240)])
    if done is None:
        return {}
    life = t - done
    sw = 0.035 * math.sin(life * 1.25)
    sparkles(ctx, life, [(850, 170, 9), (500, 470, 7), (330, 590, 6), (690, 560, 6)])
    soft_glow(ctx, 850, 170, 150, 0.10 + 0.05 * math.sin(life * 1.4))
    # ورقة خفيفة بتنزل
    ph = (life / 7.5) % 1
    x = 220 + ph * 200 + 24 * math.sin(ph * 8)
    y = 250 + ph * 420
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.sin(ph * 6) * 1.0)
    ctx.set_source_rgba(*GOLD, 0.7 * math.sin(math.pi * ph))
    ctx.set_line_width(1.5)
    ctx.move_to(-11, 0)
    ctx.curve_to(-4, -4, 4, -4, 11, 0)
    ctx.curve_to(4, 4, -4, 4, -11, 0)
    ctx.stroke()
    ctx.restore()
    return {"G0": _pivot(sw * 1.4, 500, 722), "G1": _pivot(sw * 1.8, 300, 735), "G2": _pivot(sw * 1.7, 700, 722),
            "sun": _pivot(life * 0.12, 850, 170)}


# ---------------- السماء المرفوعة (gold3d) ----------------
def _gstar(cx, cy, rl, grp):
    """نجمة دهبي مجسّمة بـ٤ سنون: خط + أوجه"""
    tips, inner = _star_pts(cx, cy, 4, rl, rl * 0.5, rl * 0.17)
    ring = []
    for k in range(len(tips)):
        ring += [inner[k - 1], tips[k]]
    ring.append(inner[-1])
    items = [S(ring + [ring[0]], 2.2, 1.0, grp=grp)]
    facets = []
    for k in range(len(tips)):
        L, T, R = inner[k - 1], tips[k], inner[k]
        facets.append(F([(cx, cy), L, T], grp, 1.0, 0.55, 1.0))
        facets.append(F([(cx, cy), T, R], grp, 1.0, 1.0, 0.25))
    return items, facets


def samaa():
    out = []
    # الأفق: تلال بعيدة
    hills = chain(cubic((30, 748), (130, 700), (230, 690), (330, 726), 30),
                  cubic((330, 726), (430, 760), (560, 700), (680, 722), 30),
                  cubic((680, 722), (790, 742), (880, 690), (970, 744), 30))
    out += seq([S(hills, 2.2, 0.85), S(cubic((30, 774), (360, 766), (640, 772), (970, 774), 40), 1.1, 0.4)], 0.0, 0.1)
    # قبّة السما: ٣ أقواس متداخلة بترتفع
    out += seq([S(arc(500, 740, 440, math.pi, 2 * math.pi, 120), 2.4, 0.95, grp="dome"),
                S(arc(500, 740, 372, math.pi, 2 * math.pi, 110), 1.6, 0.6, grp="dome"),
                S(arc(500, 740, 306, math.pi, 2 * math.pi, 100), 1.1, 0.4, grp="dome")], 0.06, 0.3)
    # الهلال الكبير في النص
    cx, cy, R = 500, 320, 118
    outer = arc(cx, cy, R, math.radians(52), math.radians(308), 70)
    innr = list(reversed(arc(cx + 44, cy - 14, R * 0.84, math.radians(40), math.radians(320), 70)))
    cres = chain(outer, innr)
    out += seq([outline(cres, 2.6, 1.0, "moon")], 0.26, 0.5)
    out += together([F(cres, "moon", 1.0, 0.9, 1.0)], 0.48, 0.78)
    # نجوم مجسّمة
    allf = []
    for (x, y, r, g, t0) in [(245, 355, 54, "s1", 0.5), (770, 330, 60, "s2", 0.56), (370, 160, 34, "s3", 0.62),
                              (650, 150, 38, "s4", 0.66), (880, 520, 30, "s5", 0.7), (130, 520, 30, "s6", 0.72)]:
        items, facets = _gstar(x, y, r, g)
        out += seq(items, t0, t0 + 0.14)
        allf += facets
    out += together(allf, 0.74, 0.92)
    # سحاب واطي مجسّم
    c1 = _blob([(80, 690), (120, 662), (190, 656), (236, 676), (300, 672), (330, 700), (260, 716), (140, 716)], 8)
    c2 = _blob([(640, 700), (684, 670), (752, 664), (800, 686), (868, 684), (906, 708), (830, 726), (700, 726)], 8)
    out += seq([outline(c1, 2.0, 0.9, "cl1"), outline(c2, 2.0, 0.9, "cl2")], 0.84, 0.94)
    out += together([F(c1, "cl1", 0.95, 0.5, 0.8, False), F(c2, "cl2", 0.95, 0.5, 0.8, False)], 0.92, 1.0)
    return out


def samaa_fx(ctx, t, done):
    sky(ctx, t, [(60, 60), (200, 140), (330, 50), (700, 60), (120, 430), (930, 400), (80, 610), (940, 620), (540, 70)])
    a = min(1, max(0, (t - 3.0) / 2.5))
    if a > 0:
        soft_glow(ctx, 500, 320, 330, 0.18 * a)
    if done is None:
        return {}
    life = t - done
    pl = 0.5 + 0.5 * math.sin(life * 1.8)
    soft_glow(ctx, 500, 320, 150 + 25 * pl, 0.14 + 0.10 * pl, (1, 0.95, 0.75))
    # «رُفعت»: خيوط نور طالعة لفوق من الأفق
    for k in range(9):
        x = 110 + k * 97
        ph = (life / 3.2 + k * 0.137) % 1
        y1 = 735 - 520 * ph
        y0 = y1 + 70
        g = cairo.LinearGradient(x, y0, x, y1)
        g.add_color_stop_rgba(0, 1, 0.92, 0.65, 0.0)
        g.add_color_stop_rgba(1, 1, 0.92, 0.65, 0.55 * math.sin(math.pi * ph))
        ctx.set_source(g)
        ctx.set_line_width(1.8)
        ctx.move_to(x, y0)
        ctx.line_to(x, y1)
        ctx.stroke()
    sparkles(ctx, life, [(245, 355, 9), (770, 330, 10), (370, 160, 7), (650, 150, 7), (880, 520, 6), (130, 520, 6)])
    k = 0.5 - 0.5 * math.cos(min(1, life / 2.6) * math.pi) if life < 2.6 else 0.5 + 0.5 * math.cos((life - 2.6) * 0.8)
    return {"dome": (0, 0, -22 * k), "moon": (0.05 * math.sin(life * 0.6), 0, -6 * math.sin(life * 0.9)),
            "cl1": (0, 18 * math.sin(life * 0.5), 0), "cl2": (0, -18 * math.sin(life * 0.5 + 1), 0)}


PIECES.update({
    "mar3a": dict(n=21, key="087004", open="وَٱلَّذِىٓ أَخْرَجَ…", seg=[[30, 2530], [2540, 3290], [3300, 4870]], ref="﴿ الأعلى : ٤ ﴾",
                  text="وَٱلَّذِىٓ أَخْرَجَ ٱلْمَرْعَىٰ",
                  trans="And who brings out the pasture",
                  hook=["وَٱلَّذِىٓ أَخْرَجَ…", "«وَٱلَّذِىٓ أَخْرَجَ ٱلْمَرْعَىٰ»"]),
    "samaa": dict(n=22, key="088018", style="gold3d", open="وَإِلَى ٱلسَّمَآءِ…", seg=[[30, 540], [550, 3120], [3130, 3720], [3730, 4600]], ref="﴿ الغاشية : ١٨ ﴾",
                  text="وَإِلَى ٱلسَّمَآءِ كَيْفَ رُفِعَتْ",
                  trans="And at the sky - how it is raised?",
                  hook=["وَإِلَى ٱلسَّمَآءِ…", "«وَإِلَى ٱلسَّمَآءِ كَيْفَ رُفِعَتْ»"]),
})
BUILD.update({"mar3a": (mar3a, mar3a_fx), "samaa": (samaa, samaa_fx)})
GLOWK.update({"mar3a": 0.85, "samaa": 0.4})


if __name__ == "__main__":
    r = 7
    if "--reciter" in sys.argv:
        r = int(sys.argv[sys.argv.index("--reciter") + 1])
    build(sys.argv[1], "--test" in sys.argv, r)
