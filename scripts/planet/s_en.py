"""Англия, ночь: домик под соломой, красный автобус, башня с часами и туннель из роз."""
from arch import *

WARM = (1, 0.66, 0.36)


def cottage(p, y, x, turn):
    m = place(x, y, p.z(y, x) - 0.05, turn)
    wall, stone, wood, thatch = PLASTER("#f3e3c8"), brick("#b9a78c", "#cbb99c", "#8f7f68", 0.6), mat("oak", "#5a3a26", 0.8), THATCH("#c4a066")
    L, D = 2.75, 1.95
    p.solid(bar(-L, L, -D, D, -0.5, 0.62, False), stone, at=m)
    p.solid(bar(-L, L, -D, D, 0.62, 2.45, False), wall, at=m)
    for s in (-1, 1):
        v = np.array([(s * L, -D, 2.45), (s * L, D, 2.45), (s * L, 0, 4.4)]); p.solid((v, np.array([(0, 1, 2) if s > 0 else (1, 0, 2)])), wall, at=m)
    for xx in (-2.7, -1.35, 0.0, 1.35, 2.7):
        p.solid(bar(xx - 0.06, xx + 0.06, D, D + 0.05, 0.62, 2.45), wood, at=m)
    p.solid(bar(-L, L, D, D + 0.05, 2.3, 2.45), wood, at=m)
    # Соломенная крыша с «бровями» над окнами.
    X0 = 3.25
    def roof(lift):
        def fn(u, v):
            xx, t = (u * 2 - 1) * X0, v * 2 - 1
            brow = 0.42 * (np.exp(-(((xx - 1.35) / 0.55) ** 2)) + np.exp(-(((xx + 1.35) / 0.55) ** 2))) * smooth(0.35, 0.8, t) * smooth(1.02, 0.95, t + 0 * t) if lift > 0 else 0
            z = 1.98 + 2.75 * (1 - np.abs(t) ** 1.18) - 0.32 * (np.abs(xx) / X0) ** 5 + brow
            return xx, 2.62 * t, z + lift * (1 - 0.25 * np.abs(t))
        return fn
    top, low = sheet(roof(0.34), 27, 23), sheet(roof(0.0), 27, 23, flip=True)
    p.solid(top, thatch, True, 1.1, m); p.solid(low, thatch, True, 0.4, m)
    nv = 23
    for i, j in (([k * nv for k in range(27)], 0), ([k * nv + nv - 1 for k in range(27)], 1)):
        g = strip(low[0][i], top[0][i]); p.solid(g if j == 0 else (g[0], g[1][:, ::-1]), thatch, True, 0.8, m)
    for i, j in ((range(nv), 0), (range(26 * nv, 27 * nv), 1)):
        g = strip(low[0][list(i)], top[0][list(i)]); p.solid((g[0], g[1][:, ::-1]) if j == 0 else g, thatch, True, 0.8, m)
    ridge = np.stack([np.linspace(-X0, X0, 14), np.zeros(14), 5.10 - 0.32 * np.abs(np.linspace(-1, 1, 14)) ** 5], 1)
    p.solid(tube(ridge, 0.13, 8), THATCH("#a8834c"), True, 0.8, m)
    # Труба.
    p.solid(bar(1.75, 2.35, -0.3, 0.3, 3.6, 5.75), brick("#a8543c", "#bd6a4c", "#e0c4a4", 0.3), at=m); p.solid(bar(1.68, 2.42, -0.37, 0.37, 5.75, 5.9), stone, at=m)
    for k in (-0.14, 0.14):
        p.solid(lathe([(0.10, 5.9), (0.08, 6.22), (0.10, 6.26)], 10), mat("clay", "#b9633d", 0.9), at=m @ place(2.05 + k, 0))
    # Окна в мелкую клетку, дверь с розами.
    for xx in (-1.72, 1.72):
        q = (m @ np.array([xx, D, 0, 1]))[:3]
        window(p, q[0], q[1], q[2] + 0.85, 0.85, 0.95, True, False, None, turn, wood, bars=(4, 4), t=0.07, lit=4.0)
        p.solid(bar(xx - 0.55, xx + 0.55, D + 0.04, D + 0.30, 0.52, 0.74), wood, at=m)
        for k in range(6):
            e = (m @ np.array([xx - 0.45 + 0.18 * k, D + 0.18, 0, 1]))[:3]; p.plant(("cluster0", "cluster1", "ivy")[k % 3], e[1], e[0], 0.8, None, e[2] + 0.78)
        p.lamp(*(m @ np.array([xx, D + 0.7, 1.2, 1]))[:3], 14, WARM, 0.3)
    q = (m @ np.array([0, D, 0, 1]))[:3]
    p.solid(pane(0.86, 1.78, True), WOOD("#3f6f5c", 0.45), at=m @ place(0, D + 0.03, 0.02), dense=1.2); p.solid(frame(0.86, 1.78, 0.10, 0.12, True), wood, at=m @ place(0, D, 0.02))
    p.live(move(ball(0, 0, 0, 0.035, seg=8, rows=6), m @ place(0.3, D + 0.08, 0.9)), GOLD())
    p.solid(bar(-0.6, 0.6, D, D + 0.5, -0.4, 0.03), stone, at=m)
    e = (m @ np.array([0.72, D + 0.2, 1.75, 1]))[:3]; lantern(p, *e, power=18, s=0.7, drop=0.15, spark=0.8)
    for k in range(60):
        t = k / 59; a = math.pi * t
        xx, zz = -0.68 * math.cos(a), 1.35 + 0.72 * math.sin(a)
        if k % 3 == 0:
            zz = rng.uniform(0.1, 1.4); xx = rng.choice([-0.70, 0.70])
        e = (m @ np.array([xx + rng.normal(0, 0.05), D + 0.10, 0, 1]))[:3]
        p.plant(("ivy", "cluster0", "cluster1", "ivy")[k % 4], e[1], e[0], rng.uniform(0.8, 1.2), None, e[2] + zz, tilt=rng.uniform(-0.3, 0.3), lean=-1.2)
    for k in range(20):
        e = (m @ np.array([rng.uniform(-2.7, 2.7), D + rng.uniform(0.4, 0.9), 0, 1]))[:3]
        if abs(k % 20 - 9.5) > 1:
            p.plant(("lavender", "rosebush", "pink", "whitebush")[k % 4], e[1], e[0], (1.3, 0.42, 1.2, 0.42)[k % 4])


def bus(p, y, x, turn=0.0):
    """Двухэтажный автобус для гостей, в лентах."""
    m = place(x, y, 0.02, turn)
    red, cream, black = mat("busred", "#c9152b", 0.22, 0, 0.85), mat("cream", "#fff3d8", 0.5), mat("rubber", "#1a1a1c", 0.8)
    W, L = 1.12, 3.35
    sec = [(-L, 0.86, 0.62, 3.70, 7), (-L + 0.05, 1.0, 0.50, 3.86, 7), (-L + 0.22, W, 0.42, 3.98, 7), (0, W, 0.42, 4.0, 7), (L - 0.35, W, 0.42, 3.98, 7), (L - 0.08, 1.02, 0.50, 3.86, 7), (L, 0.88, 0.62, 3.70, 7)]
    p.solid(loft(sec, 40), red, True, 1.0, m)
    for s in (-1, 1):
        for z0, h, n in ((1.42, 0.72, 6), (2.86, 0.66, 7)):
            step = (2 * L - 0.7) / n
            for k in range(n):
                yy = -L + 0.35 + step * (k + 0.5)
                q = m @ place(s * (W + 0.006), yy, z0, -s * math.pi / 2)
                p.solid(pane(step - 0.12, h), LIT(2.6), at=q, dense=0.8); p.solid(frame(step - 0.12, h, 0.03, 0.02), red, at=q, dense=0.5)
        for z0, z1 in ((2.40, 2.52), (1.16, 1.22), (3.66, 3.72)):
            p.solid(bar(s * W, s * (W + 0.018), -L + 0.22, L - 0.35, z0, z1), cream, at=m)
        for yy in (-2.05, 2.05):
            p.solid(move(lathe([(0.0, 0.0), (0.30, 0.0), (0.44, 0.02), (0.46, 0.10), (0.44, 0.24)], 20), m @ place(s * (W - 0.16), yy, 0.46, 0, 1, s * math.pi / 2)), black, True, 0.7)
            p.solid(move(lathe([(0.0, 0.05), (0.12, 0.05), (0.27, 0.0), (0.27, -0.01)][::-1], 16), m @ place(s * (W + 0.085), yy, 0.46, 0, 1, s * math.pi / 2)), cream, True, 0.7)
        # Ленты и цветы под окнами.
        for k in range(8):
            a, b = -L + 0.4 + 0.77 * k, -L + 0.4 + 0.77 * (k + 1)
            for i in range(4):
                t = (i + 0.5) / 4; q = (m @ np.array([s * (W + 0.05), a + (b - a) * t, 2.42 - 0.22 * 4 * t * (1 - t), 1]))[:3]
                p.plant(("cluster1", "ivy", "cluster0", "ivy")[i], q[1], q[0], 0.62, None, q[2], tilt=s * 1.2)
    for s, z0, h, w in ((1, 2.86, 0.66, 0.84), (1, 1.50, 0.70, 0.84), (-1, 2.86, 0.66, 0.84), (-1, 1.42, 0.66, 0.84)):
        for xx in (-0.46, 0.46):
            q = m @ place(xx, s * (L + 0.012), z0, 0 if s > 0 else math.pi)
            p.solid(pane(w, h), LIT(2.4), at=q, dense=0.8); p.solid(frame(w, h, 0.03, 0.03), red, at=q, dense=0.5)
    for s in (-1, 1):
        q = m @ place(0, s * (L + 0.02), 2.44, 0 if s > 0 else math.pi)
        p.solid(pane(1.5, 0.30), black, at=q); p.solid(move(words("JUST MARRIED", 0.21, 0.02), q @ place(0, 0.02, 0.075, math.pi)), LIT(3.0), dense=1.2)
        for xx in (-0.72, 0.72):
            p.solid(move(lathe([(0.0, 0.06), (0.10, 0.05), (0.13, 0.0)][::-1], 14), m @ place(xx, s * (L - 0.02), 0.86, 0, 1, 0, -s * math.pi / 2)), LIT(6.0) if s > 0 else mat("tail", "#ff4030", 0.4, glow="#ff2418", power=2.0), True, 0.8)
        p.solid(bar(-1.0, 1.0, s * (L - 0.06) - 0.05, s * (L - 0.06) + 0.05, 0.42, 0.56), black, at=m)
    p.lamp(*(m @ np.array([0, -L - 0.9, 1.0, 1]))[:3], 14, WARM, 0.3); p.lamp(*(m @ np.array([-W - 0.9, 0, 1.9, 1]))[:3], 20, WARM, 0.4)


def phonebox(p, y, x, turn):
    m = place(x, y, p.z(y, x), turn)
    red, gold = mat("boxred", "#c9152b", 0.3, 0, 0.5), mat("paintgold", "#e2a640", 0.45, 0.2)
    p.solid(bar(-0.52, 0.52, -0.52, 0.52, -0.2, 0.10), mat("boxstone", "#8f8a86", 0.9), at=m)
    p.solid(bar(-0.38, 0.38, -0.38, 0.38, 0.12, 2.16, False), LIT(1.5), at=m)
    for a in range(4):
        q = m @ place(0, 0, 0, a * math.pi / 2)
        for s in (-1, 1):
            p.solid(bar(s * 0.45 - 0.05, s * 0.45 + 0.05, 0.35, 0.47, 0.10, 2.2), red, at=q)
        p.solid(bar(-0.45, 0.45, 0.38, 0.45, 0.10, 0.34), red, at=q); p.solid(bar(-0.45, 0.45, 0.38, 0.45, 2.04, 2.2), red, at=q)
        for j in range(1, 8):
            p.solid(bar(-0.40, 0.40, 0.38, 0.425, 0.34 + 0.2125 * j - 0.014, 0.34 + 0.2125 * j + 0.014), red, at=q, dense=0.6)
        for xx in (-0.23, 0.23):
            p.solid(bar(xx - 0.014, xx + 0.014, 0.38, 0.425, 0.34, 2.04), red, at=q, dense=0.6)
        p.solid(bar(-0.42, 0.42, 0.40, 0.49, 2.2, 2.42), red, at=q)
        p.solid(pane(0.72, 0.15), LIT(2.4), at=q @ place(0, 0.495, 2.235)); p.solid(move(words("TELEPHONE", 0.115, 0.01), q @ place(0, 0.505, 2.268, math.pi)), mat("ink", "#20160f", 0.5), dense=1.2)
        p.live(move(ball(0, 0, 0, 0.05, 0.012, 0.045, 8, 5), q @ place(0, 0.50, 2.50)), GOLD())
    p.solid(sheet(lambda u, v: ((u - 0.5) * 1.02 * np.sin(np.clip(v, 0.02, 1) * math.pi / 2 + 0) ** 0.0 * 1.0, (v - 0.5) * 1.02, 2.42 + 0.20 * (1 - np.abs(2 * u - 1) ** 2.4) * (1 - np.abs(2 * v - 1) ** 2.4)), 11, 11), red, True, 1.0, m)
    p.solid(bar(-0.51, 0.51, -0.51, 0.51, 2.36, 2.425), red, at=m)
    p.lamp(*(m @ np.array([0, 0.95, 1.2, 1]))[:3], 14, WARM, 0.2); p.lamp(*(m @ np.array([0.95, 0, 1.2, 1]))[:3], 10, WARM, 0.2)
    del gold


def bigben(p, y, x, turn=0.0):
    """Башня с часами: циферблат светится."""
    m = place(x, y, p.z(y, x) - 0.1, turn)
    st, trim, slate, gold = brick("#cfae76", "#dcc08a", "#a48854", 0.55), PLASTER("#e6cf9c"), ROOF("#4a5a6c", 0.9), mat("paintgold", "#e2a640", 0.45, 0.2)
    w = 0.98
    p.solid(bar(-1.35, 1.35, -1.35, 1.35, -0.6, 0.45), st, at=m)
    p.solid(bar(-w, w, -w, w, 0.45, 7.2, False), st, at=m)
    for a in range(4):
        q = m @ place(0, 0, 0, a * math.pi / 2)
        for s in (-1, 1):
            p.solid(bar(s * w - 0.14, s * w + 0.14, w - 0.14, w + 0.14, 0.45, 7.3), trim, at=q)
        for xx in (-0.33, 0.33):
            p.solid(bar(xx - 0.035, xx + 0.035, w, w + 0.07, 0.6, 7.1), trim, at=q)
        for z in (2.3, 4.1, 5.9):
            p.solid(bar(-w, w, w, w + 0.09, z, z + 0.14), trim, at=q)
            for xx in (-0.62, 0, 0.62):
                p.solid(pane(0.20, 1.15, True, 6), LIT(1.8), at=q @ place(xx, w + 0.012, z - 1.45), dense=0.8)
        # Часы.
        p.solid(bar(-1.08, 1.08, 0.9, 1.12, 7.25, 9.35), trim, at=q)
        c = q @ place(0, 1.125, 8.3)
        p.solid(move(lathe([(0.0, 0.004), (0.80, 0.004)][::-1], 30), c @ place(0, 0, 0, 0, 1, 0, -math.pi / 2)), mat("dial", "#fff6dc", 0.5, glow="#ffe6a8", power=2.6), dense=1.3)
        ring = np.linspace(0, TAU, 33)
        for r, t in ((0.86, 0.06), (0.60, 0.012)):
            p.solid(tube(np.stack([r * np.cos(ring), 0 * ring + 0.02, r * np.sin(ring)], 1), t, 6, False), gold, True, 0.9, c)
        for k in range(12):
            u = k * TAU / 12
            p.solid(tube([(0.64 * math.cos(u), 0.012, 0.64 * math.sin(u)), (0.76 * math.cos(u), 0.012, 0.76 * math.sin(u))], 0.022 if k % 3 == 0 else 0.013, 4), mat("ink", "#20160f", 0.5), at=c)
        for u, l, t in ((math.pi / 2 - 0.0, 0.62, 0.020), (math.pi / 2 + math.pi / 3, 0.40, 0.030)):
            p.solid(tube([(0, 0.03, 0), (l * math.cos(u), 0.03, l * math.sin(u))], t, 5), mat("ink"), at=c)
        # Звонница.
        for xx in (-0.56, 0, 0.56):
            p.solid(pane(0.36, 0.86, True, 7), LIT(2.6), at=q @ place(xx, 0.93, 9.62)); p.solid(frame(0.36, 0.86, 0.06, 0.09, True, 7), trim, at=q @ place(xx, 0.92, 9.62))
        p.spark(*(c @ np.array([0, 0.1, 0, 1]))[:3], 2.4)
        p.lamp(*(q @ np.array([0, 1.95, 7.0, 1]))[:3], 18, WARM, 0.3)
    p.solid(cornice(-1.1, 1.1, -1.1, 1.1, 9.35, 0.22, 0.14), gold, at=m)
    p.solid(bar(-0.92, 0.92, -0.92, 0.92, 9.4, 10.6, False), st, at=m)
    p.solid(cornice(-0.95, 0.95, -0.95, 0.95, 10.6, 0.2, 0.14), gold, at=m)
    r2 = math.sqrt(2)
    q = m @ place(0, 0, 0, math.pi / 4)
    p.solid(lathe([(1.08 * r2, 10.8), (0.72 * r2, 11.5), (0.52 * r2, 12.0)], 4), slate, at=q)
    p.solid(bar(-0.50, 0.50, -0.50, 0.50, 12.0, 12.55), LIT(2.0), at=m); p.solid(bar(-0.58, 0.58, -0.58, 0.58, 12.5, 12.65), gold, at=m)
    p.solid(lathe([(0.60 * r2, 12.62), (0.26 * r2, 13.6), (0.03, 15.3)], 4), slate, at=q)
    p.live(move(join(ball(0, 0, 15.35, 0.09, seg=10, rows=7), tube([(0, 0, 15.3), (0, 0, 16.0)], 0.025, 6)), m), GOLD())
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.solid(lathe([(0.15, 10.6), (0.15, 11.0), (0.02, 11.7)], 8), trim, at=m @ place(sx * 0.95, sy * 0.95))


def tunnel(p, y0, y1, n):
    """Туннель из роз: белые дуги, решётка, гирлянды огоньков."""
    white = TRIM()
    a_ = 3.0
    ys = np.linspace(y0, y1, n)
    t = np.linspace(0, math.pi, 23)
    arc = np.stack([-a_ * np.cos(t), 2.15 + 2.0 * np.sin(t)], 1)
    full = np.concatenate([[(-a_, -0.2)], [(-a_, 1.0)], arc, [(a_, 1.0)], [(a_, -0.2)]])
    for y in ys:
        for d in (-0.09, 0.09):
            p.solid(tube(np.stack([full[:, 0], 0 * full[:, 0] + y + d, full[:, 1]], 1), 0.035, 6, False), white, True, 0.7)
        for k in range(2, len(full) - 2, 2):
            p.solid(tube([(full[k, 0], y - 0.09, full[k, 1]), (full[k, 0], y + 0.09, full[k, 1])], 0.018, 4), white, dense=0.4)
    for k in (1, 4, 8, 12, 16, 20, 24):
        c = full[min(k, len(full) - 1)]
        p.solid(tube([(c[0], y0, c[1]), (c[0], y1, c[1])], 0.022, 5), white, True, 0.5)
    step = (y1 - y0) / (n - 1)
    for i, y in enumerate(ys):
        for k in range(58):
            u = (k + rng.uniform(-0.4, 0.4)) / 57
            l = np.clip(u, 0, 1) * (len(full) - 1); j = min(int(l), len(full) - 2); q = full[j] + (full[j + 1] - full[j]) * (l - j)
            side = rng.uniform(-1, 1)
            out = np.array([q[0] / a_, 0, max(0.0, (q[1] - 2.0) / 2.0)]); out /= np.linalg.norm(out) + 1e-6
            inward = -1 if k % 2 else 1
            r = 0.05 * inward
            p.plant(("cluster0", "cluster1", "ivy", "cluster0", "rose", "ivy")[k % 6], y + side * 0.22, q[0] + out[0] * r, rng.uniform(1.0, 1.55) * (1.7 if k % 6 == 4 else 1), None, q[1] + out[2] * r, tilt=math.atan2(out[0] * inward, out[2] * inward + 1e-6), lean=side * 0.6)
        # Глициния свисает между дугами.
        if i < n - 1:
            for k in range(9):
                u = math.pi * (0.16 + 0.68 * (k + 0.5) / 9)
                p.plant("wisteria", y + step * (0.5 + rng.uniform(-0.25, 0.25)), -a_ * 0.96 * math.cos(u), rng.uniform(0.7, 1.15), None, 2.15 + 1.95 * math.sin(u))
        # Огоньки по дуге.
        for k in range(2, len(full) - 2):
            if k % 2 == 0:
                q = full[k]; r = 0.90 if k > 1 else 1
                b = (q[0] * (1 - 0.055), y + 0.20 * (-1) ** (k // 2), q[1] - 0.10 * (q[1] > 2.2))
                p.solid(ball(*b, 0.038, seg=7, rows=5), LIT(8.0), True, 0.6); p.spark(*b, 0.36)
                if k in (6, 12, 18):
                    p.lamp(b[0] * 0.92, b[1], b[2] - 0.15, 21, (1, 0.68, 0.40), 0.12)
                del r


def build(p):
    R = p.road
    cottage(p, 5.2, -6.6, -math.pi / 2 - 0.12)
    bus(p, 6.2, R(6.2) + 4.5)
    phonebox(p, 1.6, R(1.6) + 3.35, math.pi / 2 + 0.3)
    tunnel(p, 11.2, 25.2, 9)
    bigben(p, 27.2, 6.4)
    fence(p, [(y, R(y) - 3.0) for y in (0.4, 2.2, 4.0)], 0.75); fence(p, [(y, R(y) - 3.0) for y in (6.4, 8.2, 10.0)], 0.75)
    for s in (-1, 1):
        for y in (0.8, 10.4, 26.4, 29.4):
            if not (s > 0 and y < 11):
                lamppost(p, s * 2.95 + R(y), y, 2.8, 34, glow=1.0)
        for y, x, k in ((1.0, 11.0, 1.2), (12.5, 8.2, 1.2), (17.5, 9.4, 1.3), (22.5, 8.8, 1.2), (28.6, 12.0, 1.2)):
            if not (s > 0 and y > 27):
                p.plant("linden0" if k == 1.2 else "linden1", y, s * x, k)
        for k in range(26):
            y = 11 + k * 0.56
            p.plant(("lavender", "whitebush", "rosebush", "lavender")[k % 4], y, s * 3.5 + rng.normal(0, 0.1), (1.35, 0.42, 0.42, 1.5)[k % 4])
        for k in range(90):
            y = rng.uniform(0, 30); x = R(y) + s * (2.7 + rng.exponential(2.0))
            if s > 0 and 2.4 < y < 10.2 and x < 6.2 or math.hypot(y - 27.2, x - 6.4) < 1.8:
                continue
            p.plant(("tuft", "daisy", "tuft", "pink", "lavender")[k % 5], y, x, rng.uniform(0.9, 1.4))
