# -*- coding: utf-8 -*-
# الرياح اللواقح — الحجر ٢٢ (خطوط رفيعة): ريح شايلة لقاح الزهر، وسحابة بتمطر. مفيش أي شخص.
META = {"key": "15:22", "title": "الرياح اللواقح", "icon": "🌬️", "open_words": 2}

BUMPS = [(395, 262, 58), (462, 196, 80), (572, 164, 96), (684, 206, 76), (752, 262, 56)]
CLOUD_Y = 318
FLOWERS = [(230, 736, 112, 26, "F0"), (362, 728, 158, 33, "F1"), (506, 725, 122, 28, "F2"), (640, 727, 172, 36, "F3"), (786, 735, 118, 27, "F4")]


def _cloud_line():
    """حرف السحابة من فوق: أقواس متوصلة ببعض + قاعدة ناعمة"""
    top = []
    xs = [337 + i * (808 - 337) / 240 for i in range(241)]
    for x in xs:
        ys = [cy - math.sqrt(max(0, r * r - (x - cx) ** 2)) for cx, cy, r in BUMPS if abs(x - cx) <= r]
        top.append((x, min(ys) if ys else 262))
    left = quad((372, CLOUD_Y), (334, 312), (337, 262), 14)
    right = quad((808, 262), (810, 314), (770, CLOUD_Y), 14)
    return chain(left, top, right, [(770, CLOUD_Y), (372, CLOUD_Y)])


def _wind(y0, x1, y1, r, sag, up=1):
    """خط ريح طويل بينتهي بلفّة ناعمة"""
    a = cubic((44, y0), (44 + (x1 - 44) * 0.35, y0 - sag), (44 + (x1 - 44) * 0.68, y1 + sag * 0.7), (x1, y1), 70)
    cy = y1 - up * r
    curl = []
    for i in range(61):
        u = i / 60
        rr = r * (1 - 0.62 * u)
        th = up * (math.pi / 2 - u * 1.62 * math.pi)
        curl.append((x1 + rr * math.cos(th), cy + rr * math.sin(th)))
    return chain(a, curl)


def _winds():
    return [_wind(372, 262, 356, 36, 20), _wind(418, 500, 412, 42, 28), _wind(462, 850, 452, 50, 34), _wind(506, 300, 498, 24, 14, -1)]


def _bloom(x, y, h, R, grp):
    """زهرة ساقها مايلة مع الريح: بتلات مدوّرة وقلب منقّط"""
    lean = h * 0.2
    stem = quad((x, y), (x + lean * 0.15, y - h * 0.6), (x + lean, y - h), 26)
    out = [S(stem, 2.0, 0.95, grp=grp),
           _nleaf(*stem[8], -28, 0.30 * h, 0.2, 1.6, 0.9, grp), _nleaf(*stem[14], -142, 0.24 * h, 0.2, 1.6, 0.9, grp)]
    cx, cy = stem[-1]
    for k in range(8):
        a = k * math.pi / 4 + 0.2
        c, s_ = math.cos(a), math.sin(a)
        pet = [(0.28, 0), (0.62, 0.23), (0.95, 0.17), (1.05, 0), (0.95, -0.17), (0.62, -0.23)]
        out.append(outline(_blob([(cx + R * (p * c - q * s_), cy + R * (p * s_ + q * c)) for p, q in pet], 5), 1.6, 0.95, grp))
    out.append(S(arc(cx, cy, R * 0.27, 0, 2 * math.pi, 24), 1.6, 1.0, LIGHT, grp))
    out += [D(cx + R * 0.13 * math.cos(b), cy + R * 0.13 * math.sin(b), 1.6, 1.0, LIGHT, grp) for b in (0.5, 2.6, 4.7)]
    return out


def draw():
    out = []
    out += seq([S(cubic((60, 744), (320, 716), (620, 722), (950, 746), 60), 2.4, 0.95),
                S(cubic((150, 768), (380, 754), (640, 758), (850, 770), 50), 1.1, 0.4)], 0.0, 0.07)
    t = 0.05
    for f in FLOWERS:
        out += seq(_bloom(*f), t, t + 0.13)
        t += 0.07
    for x, h, g in [(170, 44, "F0"), (314, 40, "F1"), (590, 42, "F3"), (720, 38, "F4"), (866, 46, "F4")]:
        out += seq(_tuft(x, 738, h, 5, 0.3, g), 0.36, 0.48)
    for i, w in enumerate(_winds()):
        out += seq([S(w, 2.5 - 0.25 * (i % 3), 0.95 - 0.1 * (i % 2), LIGHT if i == 1 else GOLD, grp=f"W{i}")], 0.42 + 0.05 * i, 0.62 + 0.05 * i)
    cl = _cloud_line()
    out += seq([S(cl, 2.8, 1.0, grp="C")], 0.62, 0.86)
    inner = [S(arc(572, 176, 70, math.radians(205), math.radians(300), 26), 1.3, 0.55, grp="C"),
             S(arc(462, 206, 56, math.radians(195), math.radians(275), 20), 1.3, 0.5, grp="C"),
             S(arc(684, 214, 52, math.radians(255), math.radians(340), 20), 1.3, 0.5, grp="C"),
             S(quad((430, 296), (520, 284), (600, 296), 20), 1.2, 0.45, grp="C"),
             S(quad((630, 290), (690, 280), (744, 290), 20), 1.2, 0.45, grp="C")]
    out += seq(inner, 0.84, 0.94)
    small = [(150 + (x - 337) * 0.36, 128 + (y - 90) * 0.40) for x, y in cl]      # سحابة صغيرة الريح سايقاها
    out += seq([S(small, 1.8, 0.75, grp="C2")], 0.86, 0.98)
    return out


def _drop(ctx, x, y, s, a):
    ctx.set_source_rgba(*LIGHT, a)
    ctx.move_to(x + s * 0.25, y - s * 1.7)
    ctx.curve_to(x + s * 0.3, y - s * 0.7, x + s * 0.8, y - s * 0.2, x + s * 0.7, y + s * 0.3)
    ctx.curve_to(x + s * 0.5, y + s, x - s * 0.6, y + s, x - s * 0.7, y + s * 0.2)
    ctx.curve_to(x - s * 0.7, y - s * 0.4, x, y - s * 0.8, x + s * 0.25, y - s * 1.7)
    ctx.fill()


def fx(ctx, t, done):
    sky(ctx, t, [(120, 110), (70, 200), (330, 80), (880, 110), (930, 230), (160, 290), (880, 360)])
    if done is None:
        return {}
    life = t - done
    k = min(1, life / 1.6)
    soft_glow(ctx, 575, 232, 222, 0.11 * k)
    # المطر نازل من السحابة على الزهر
    for i in range(17):
        x = 392 + i * 22.5
        ph = (life * 0.62 + (i * 0.382) % 1) % 1
        if life * 0.62 + (i * 0.382) % 1 < 1:
            continue
        y = 340 + ph * 340
        _drop(ctx, x - 14 * ph, y, 5.6 + (i % 3), 0.95 * math.sin(math.pi * min(1, ph * 1.05)) ** 0.6)
    # اللقاح ماشي مع خطوط الريح
    for w, pts in enumerate(_winds()):
        n = len(pts) - 1
        for j in range(6):
            ph = (life * 0.16 + j / 6 + w * 0.09) % 1
            x, y = pts[int(ph * n * 0.8)]
            a = math.sin(math.pi * ph) * k
            yy = y - 11 + 8 * math.sin(life * 1.7 + j * 2 + w)
            soft_glow(ctx, x, yy, 11, 0.5 * a)
            ctx.set_source_rgba(1, 0.93, 0.7, a)
            ctx.arc(x, yy, 2.2 + (j % 2), 0, 2 * math.pi)
            ctx.fill()
    tf = {"C": (0, 7 * math.sin(life * 0.55), 0)}
    tf["C2"] = (0, 16 * math.sin(life * 0.45), 3 * math.sin(life * 0.8))
    for i in range(4):
        tf[f"W{i}"] = (0, 9 * math.sin(life * 0.9 + i * 1.3), 2 * math.sin(life * 0.7 + i))
    for i, (x, y, h, R, g) in enumerate(FLOWERS):
        tf[g] = _pivot(0.045 * k * (0.6 + math.sin(life * 1.3 - i * 0.7)), x, y)
    return tf
