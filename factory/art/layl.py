# -*- coding: utf-8 -*-
# الليل — الليل ١ (خطوط رفيعة): ستارة الليل بتنزل على بيوت ونخل ساكنة. مفيش أي شخص.
META = {"key": "92:1", "title": "الليل", "icon": "🌙", "open_words": 1, "preview": True}

HOUSES = [(150, 96, 92, "flat"), (262, 120, 128, "dome"), (392, 90, 78, "flat"), (640, 104, 104, "dome"), (760, 118, 82, "flat")]
WINDOWS = []


def _palm(x, y, h, lean, grp):
    trunk = quad((x, y), (x + lean * 0.2, y - h * 0.55), (x + lean, y - h), 26)
    out = [S([(px - 4 + 1.5 * i / 26, py) for i, (px, py) in enumerate(trunk)], 1.7, 0.9, grp=grp),
           S([(px + 4 - 1.5 * i / 26, py) for i, (px, py) in enumerate(trunk)], 1.7, 0.9, grp=grp)]
    cx, cy = trunk[-1]
    for ang, L, dr in [(-168, 74, 34), (-142, 80, 10), (-112, 66, -6), (-80, 66, -8), (-46, 80, 8), (-14, 76, 34), (165, 60, 46), (18, 60, 48)]:
        r = math.radians(ang)
        ex, ey = cx + math.cos(r) * L, cy + math.sin(r) * L * 0.62 + dr
        sp = quad((cx, cy), ((cx + ex) / 2, min(cy, ey) - 16), (ex, ey), 18)
        out.append(S(sp, 1.9, 0.95, grp=grp))
        for i in range(4, 18, 2):
            px, py = sp[i]
            ln = 17 * math.sin(math.pi * i / 19) + 4
            sx = 1 if ex > cx else -1
            out.append(S([(px, py), (px - sx * ln * 0.25, py + ln)], 1.0, 0.75, grp=grp))
    return out


def _house(x, w, h, kind):
    base = 716
    top = base - h
    items = [S([(x, base), (x, top), (x + w, top), (x + w, base)], 2.2, 0.95)]
    if kind == "dome":
        items.append(S(cubic((x + 12, top), (x + 14, top - w * 0.62), (x + w - 14, top - w * 0.62), (x + w - 12, top), 34), 2.2, 0.95))
        ty = top - w * 0.465
        items += [S([(x + w / 2, ty), (x + w / 2, ty - 20)], 1.6, 0.9), D(x + w / 2, ty - 24, 3.4, 1.0, LIGHT)]
    else:
        items.append(S([(x - 5, top), (x + w + 5, top)], 2.8, 0.9))
        for k in range(4):
            cx = x + 10 + k * (w - 20) / 3
            items.append(S([(cx - 5, top), (cx - 5, top - 9), (cx + 5, top - 9), (cx + 5, top)], 1.3, 0.8))
    # باب مقوّس وشباكين منوّرين
    dx = x + w / 2
    items.append(S([(dx - 11, base)] + arc(dx, base - 30, 11, math.pi, 2 * math.pi, 16) + [(dx + 11, base)], 1.5, 0.85))
    for wx in (x + w * 0.2, x + w * 0.8):
        wy = top + 26
        items.append(S([(wx - 7, wy + 11), (wx - 7, wy)] + arc(wx, wy, 7, math.pi, 2 * math.pi, 12) + [(wx + 7, wy + 11), (wx - 7, wy + 11)], 1.5, 1.0, LIGHT))
        WINDOWS.append((wx, wy + 2))
    return items


def _veil(side, j):
    """ستارة الليل: طيّات خارجة من نقطة واحدة فوق وبتتفرد على الجنبين فوق البيوت (زي خيمة)"""
    ex, ey = 500 + side * (506 - j * 74), 610 - j * 116
    return cubic((500, 48), (500 + side * (70 + j * 26), 126 - j * 12), (500 + side * (330 - j * 20), 120 - j * 14 + (4 - j) * 16), (ex, ey), 60)


def draw():
    WINDOWS.clear()
    out = []
    out += seq([S(cubic((30, 730), (260, 700), (520, 728), (970, 716), 60), 2.4, 0.95),
                S(cubic((90, 758), (360, 740), (640, 764), (910, 746), 50), 1.2, 0.45),
                S(cubic((200, 782), (420, 772), (620, 786), (800, 776), 40), 1.0, 0.3)], 0.0, 0.08)
    t = 0.06
    for x, w, h, kind in HOUSES:
        out += seq(_house(x, w, h, kind), t, t + 0.1)
        t += 0.075
    out += seq(_palm(548, 720, 218, 22, "P1"), 0.4, 0.58)
    out += seq(_palm(926, 722, 168, -20, "P2"), 0.48, 0.64)
    out += seq(_palm(84, 730, 150, 16, "P3"), 0.52, 0.68)
    # الهلال
    cx, cy, R = 508, 262, 66
    cres = chain(arc(cx, cy, R, math.radians(52), math.radians(308), 60),
                 list(reversed(arc(cx + 23, cy - 8, R * 0.84, math.radians(40), math.radians(320), 60))))
    out += seq([outline(cres, 2.4, 1.0, "moon")], 0.62, 0.7)
    out += together([S([(cx - R * 0.93 + i * 5, cy - 26 + i * 7), (cx - R * 0.6 + i * 5, cy - 14 + i * 7)], 1.0, 0.55, grp="moon") for i in range(6)], 0.69, 0.74)
    # ستارة الليل بتغشى: من فوق للجنبين
    for j in range(5):
        out += together([S(_veil(side, j), 2.2 - j * 0.28, 0.95 - j * 0.14, grp="VL" if side < 0 else "VR") for side in (-1, 1)], 0.66 + j * 0.04, 0.88 + j * 0.02)
    out += together([D(500, 48, 5, 1.0, LIGHT)], 0.66, 0.7)
    # نجوم مطرّزة على الطيّات
    st = []
    for side in (-1, 1):
        for j, i, r in [(0, 24, 9), (0, 40, 12), (1, 32, 8), (1, 50, 10), (2, 42, 8), (3, 52, 7)]:
            x, y = _veil(side, j)[i]
            st.append(_star4(x, y, r, 1.5, 1.0, "VL" if side < 0 else "VR"))
    out += seq(st, 0.86, 1.0)
    return out


def fx(ctx, t, done):
    sky(ctx, t, [(330, 330), (400, 230), (610, 210), (670, 340), (640, 430), (760, 420), (360, 430), (250, 430), (470, 410), (190, 520), (830, 520)])
    a = min(1, max(0, (t - 1.6) / 2.5))
    for i, (x, y) in enumerate(WINDOWS):                       # شبابيك منوّرة بنور خفيف
        soft_glow(ctx, x, y, 26, a * (0.42 + 0.12 * math.sin(t * 1.9 + i * 1.4)), (1, 0.82, 0.42))
    if t > 5:
        soft_glow(ctx, 508, 262, 165, 0.16 * min(1, (t - 5) / 2))
    if done is None:
        return {}
    life = t - done
    k = min(1, life / 3.0)
    sparkles(ctx, life, [(330, 330, 6), (400, 230, 5), (670, 340, 7), (610, 210, 5), (760, 420, 5)])
    sw = 0.016 * math.sin(life * 0.9)
    b = 0.012 * math.sin(life * 0.8)                            # الستارة بتتهز بهدوء
    tf = {"VL": _pivot(-0.02 * k + b, 500, 48), "VR": _pivot(0.02 * k - b, 500, 48)}
    tf.update(P1=_pivot(sw, 548, 720), P2=_pivot(-sw * 1.2, 926, 722), P3=_pivot(sw * 1.3, 84, 730), moon=(0, 0, 4 * math.sin(life * 0.8)))
    return tf
