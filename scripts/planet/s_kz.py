"""Казахстан, 18:30: Байтерек в закатной степи, тюльпаны, яблони, качели алтыбакан."""
from arch import *


def sun_gate(p, y):
    """Ворота с золотым солнцем."""
    x0 = p.road(y)
    blue, gold, white = MOSAIC("blue", 0.62), mat("paintgold", "#e2a640", 0.45, 0.2), TRIM()
    z = p.z(y, x0)
    for s in (-1, 1):
        x = x0 + s * 3.05
        m = place(x, y, p.z(y, x))
        p.solid(lathe([(0.42, -0.4), (0.42, 0.28), (0.34, 0.36)], 20), white, at=m)
        for k in range(6):
            p.solid(lathe([(0.29, 0.36 + 0.62 * k), (0.29, 0.98 + 0.62 * k)], 20), blue, True, at=m, spin=(3, 2))
        p.solid(lathe([(0.29, 4.08), (0.40, 4.18), (0.40, 4.32), (0.30, 4.36), (0.0, 4.36)], 20), gold, at=m)
        p.live(move(lathe(onion(0.27, 0.78, 14, 0.5), 18), m @ place(0, 0, 4.36)), GOLD())
    # Дуга и солнце.
    a = np.linspace(math.pi, 0, 26)
    line_ = np.stack([x0 + 3.05 * np.cos(a), 0 * a + y, z + 3.55 + 1.35 * np.sin(a)], 1)
    for dz, r, mt in ((0, 0.13, white), (0.30, 0.055, gold), (-0.24, 0.045, gold)):
        p.solid(tube(line_ + [0, 0, dz], r, 9), mt, True)
    for k in range(1, 25):
        q = line_[k]
        p.solid(tube([q + [0, 0, 0.1], q + [0, 0, 0.3]], 0.02, 4), gold, dense=0.4)
    c = np.array([x0, y, z + 5.95])
    p.live(move(join(lathe([(0.0, -0.05), (0.42, -0.05), (0.50, 0.0), (0.42, 0.05), (0.30, 0.09), (0.0, 0.11)], 30), move(lathe([(0.0, -0.05), (0.42, -0.05), (0.42, -0.04), (0.0, -0.10)][::-1], 30), place())), place(*c, 0, 1, 0, math.pi / 2)), GOLD())
    for k in range(24):
        u = k * TAU / 24
        d, o = np.array([math.cos(u), 0, math.sin(u)]), np.array([-math.sin(u), 0, math.cos(u)])
        l = 0.92 if k % 2 == 0 else 0.76
        tri = np.array([c + d * 0.57 + o * 0.055, c + d * 0.57 - o * 0.055, c + d * l, c + d * 0.62 + [0, 0.05, 0], c + d * 0.62 - [0, 0.05, 0]])
        p.live((tri, np.array([(0, 1, 3), (1, 2, 3), (2, 0, 3), (1, 0, 4), (2, 1, 4), (0, 2, 4)])), GOLD(), smooth_=False)
    for s in (-1, 1):
        for k in range(4):
            i = 4 + k * 2
            q = line_[i if s < 0 else 25 - i]
            tassel(p, q[0], q[1], q[2] - 0.2, mat("felt" + ("#d9973a", "#fdf6ea", "#1f7f92", "#c5283c")[k], ("#d9973a", "#fdf6ea", "#1f7f92", "#c5283c")[k], 0.95), 0.9)


def baiterek(p, y, x):
    """Дерево жизни: белая решётка держит золотой шар."""
    z = p.z(y, x) - 0.05
    m = place(x, y, z)
    white = mat("steelwhite", "#fbfcfa", 0.45)
    st = tiled("plinth", "#eadfca", 1, 1.3)
    for r, a, b in ((3.3, -0.8, 0.22), (2.8, 0.22, 0.44), (2.3, 0.44, 0.66)):
        p.solid(lathe([(r, a), (r, b), (r - 0.55 if r > 2.4 else 0, b)], 40), st, at=m)
    p.solid(lathe([(0.62, 0.66), (0.46, 3.0), (0.44, 8.4), (0.75, 9.6), (0.9, 9.9)], 18), mat("core", "#dfe8ea", 0.5), True, at=m)
    n = 13
    t = np.linspace(0, 1, 18)
    r = np.interp(t, [0, 0.1, 0.25, 0.42, 0.6, 0.75, 0.88, 1], [1.75, 1.42, 1.08, 0.86, 0.80, 0.98, 1.48, 2.3])
    h = 0.66 + 10.0 * t
    for k in range(n):
        for d in (-1, 1):
            a = k * TAU / n + d * 1.05 * t**0.9
            p.solid(tube(np.stack([r * np.cos(a), r * np.sin(a), h], 1), np.interp(t, [0, 0.5, 1], [0.075, 0.055, 0.035]), 6, False), white, True, 0.8, m)
    for q in (0.0, 0.18, 0.36, 0.55, 0.72, 0.87):
        a = np.linspace(0, TAU, 40); rr = np.interp(q, t, r)
        p.solid(tube(np.stack([rr * np.cos(a), rr * np.sin(a), 0 * a + 0.66 + 10 * q], 1), 0.04, 5, False), white, True, 0.6, m)
    # Шар из граней: каждая ловит своё небо.
    v, f = ball(0, 0, 11.35, 1.72, seg=26, rows=17)
    p.live((v, f), GOLD(), m, False)
    for q in (0.86, 1.0):
        a = np.linspace(0, TAU, 34)
        p.solid(tube(np.stack([(1.05 + q * 0.6) * np.cos(a), (1.05 + q * 0.6) * np.sin(a), 0 * a + 9.55 + q * 0.6], 1), 0.05, 5, False), white, True, 0.6, m)
    for k in range(10):
        a = (k + 0.5) * TAU / 10
        p.lamp(x + 2.6 * math.cos(a), y + 2.6 * math.sin(a), z + 0.55, 16, (1, 0.72, 0.42), 0.15)


def shatyr(p, y, x):
    """Шатёр, светящийся изнутри."""
    z = p.z(y, x) - 0.3
    m = place(x, y, z, 0.5)
    t = np.linspace(0, 1, 13)
    pr = np.stack([5.0 * (1 - t) ** 0.74 + 0.05, 7.6 * t], 1)
    lean = lambda g: (np.asarray(g[0]) * [1.18, 0.92, 1] + np.stack([1.7 * (np.asarray(g[0])[:, 2] / 7.6) ** 1.5, 0.5 * (np.asarray(g[0])[:, 2] / 7.6), 0 * np.asarray(g[0])[:, 2]], 1), g[1])
    p.solid(lean(lathe(pr, 34)), mat("tent", "#fff0d2", 0.5, glow="#ffcf86", power=0.55), True, 0.8, m)
    for k in range(17):
        a = k * TAU / 17
        p.solid(lean(tube(np.stack([(pr[:, 0] + 0.03) * np.cos(a), (pr[:, 0] + 0.03) * np.sin(a), pr[:, 1]], 1), 0.035, 4, False)), mat("cable", "#b9885a", 0.6), True, 0.4, m)
    for j in range(1, 12, 2):
        a = np.linspace(0, TAU, 35)
        p.solid(lean(tube(np.stack([(pr[j, 0] + 0.03) * np.cos(a), (pr[j, 0] + 0.03) * np.sin(a), 0 * a + pr[j, 1]], 1), 0.026, 4, False)), mat("cable"), True, 0.4, m)
    p.live(move(tube([(1.65, 0.5, 7.4), (1.95, 0.58, 9.3)], [0.06, 0.015], 6), m), GOLD())
    p.solid(lathe([(6.1, -0.8), (6.1, 0.15), (5.0, 0.4)], 34), tiled("plinth", "#eadfca", 1, 1.3), at=m)


def swing(p, y, x, turn):
    """Алтыбакан — свадебные качели на шести шестах."""
    z = p.z(y, x) - 0.05
    m = place(x, y, z, turn)
    pole, gold, red = mat("polewhite", "#fbf3e2", 0.7), mat("paintgold", "#e2a640", 0.45, 0.2), mat("felt#c5283c", "#c5283c", 0.95)
    top = 3.35
    for s in (-1, 1):
        c = np.array([s * 1.55, 0, top])
        for a in (math.pi / 2, math.pi * 7 / 6, -math.pi / 6):
            foot = np.array([s * 1.55 + 0.95 * math.cos(a) * (1 if s > 0 else -1), 1.15 * math.sin(a), 0])
            d = c - foot; e = c + d * 0.13
            p.solid(tube([foot, e], 0.055, 8), pole, True, at=m)
            for q in (0.22, 0.5, 0.78):
                w = foot + d * q
                p.solid(tube([w - d * 0.022, w + d * 0.022], 0.064, 8, False), red if q == 0.5 else gold, True, 0.5, m)
        p.solid(lathe([(0.16, -0.12), (0.2, 0), (0.16, 0.12)], 12), red, True, at=m @ place(*c))
    p.solid(tube([(-1.75, 0, top), (1.75, 0, top)], 0.07, 9), pole, True, at=m)
    p.solid(patch((-1.42, 0.075, top - 0.46), (2.84, 0, 0), (0, 0, 0.44), 1.0), MOSAIC("red", 0.44), at=m, dense=1.0)
    p.solid(patch((1.42, 0.070, top - 0.46), (-2.84, 0, 0), (0, 0, 0.44), 1.0), MOSAIC("red", 0.44), at=m, dense=1.0)
    for s in (-1, 1):
        rope = curve([(s * 0.95, 0, top), (s * 0.78, 0.10, 1.9), (s * 0.66, 0.16, 0.72)], 9)
        p.solid(tube(rope, 0.018, 5), mat("rope", "#e9dcc2", 0.9), True, 0.5, m)
        for k in range(5):
            q = rope[1 + k]
            p.plant("cluster0" if k % 2 else "ivy", *(m @ np.array([q[0], q[1], 0, 1]))[[1, 0]], 0.55, None, z + q[2])
    p.solid(bar(-0.8, 0.8, -0.02, 0.36, 0.64, 0.70), WOOD("#b98552"), at=m)
    p.solid(bar(-0.72, 0.72, 0.0, 0.34, 0.70, 0.77), red, at=m)


def build(p):
    sun_gate(p, 3.2)
    baiterek(p, 21.0, 7.2)
    shatyr(p, 32.0, -14.5)
    swing(p, 13.4, p.road(13.4) - 6.0, 0.9)
    horse(p, p.road(24.5) - 5.2, 24.5, 0.35, "#e8d3a8", "#fff6e2", 1.0, False, 11)
    horse(p, p.road(27.0) - 6.6, 26.4, -0.6, "#8c4a26", "#2a1a12", 1.0, True, 12)
    for y, x, k in ((7.5, -6.5, 1.15), (17.5, -10.0, 1.2), (6.0, 9.5, 1.25), (12.5, 11.0, 1.2), (30.0, 6.0, 1.15), (34.0, 9.5, 1.2), (21.5, -13.0, 1.2), (28.0, 14.0, 1.3), (1.2, -9.5, 1.2)):
        p.plant("apple", y, x, k)
    for y, x, k in ((9.0, 17.5, 1.1), (16.0, 18.5, 1.2), (24.0, 20.0, 1.1), (9.0, -16.0, 1.2), (3.5, -18.0, 1.1)):
        p.plant("poplar", y, x, k)
    clear = [(21.0, 7.2, 3.6), (13.4, p.road(13.4) - 6.0, 1.7)]
    # Тюльпаны сеются пятнами: рядом с дорогой гуще.
    n = 0
    while n < 1250:
        s = rng.choice([-1, 1]); y = rng.uniform(0, 36); x = p.road(y) + s * (2.6 + rng.exponential(3.3))
        if abs(x) > 22 or any(math.hypot(y - a, x - b) < r for a, b, r in clear):
            continue
        q = noise(y * 0.35, x * 0.35, 4.0)
        kind = ("tulip" if q > 0.05 else "tulipy") if n % 5 < 3 else ("steppe" if n % 5 == 3 else "tuft")
        p.plant(kind, y, x, rng.uniform(1.05, 1.7)); n += 1
    rock = tiled("rock", "#c2ab8b", 6, 1.2)
    for k in range(14):
        s = rng.choice([-1, 1]); y = rng.uniform(1, 35); x = p.road(y) + s * rng.uniform(4, 14); r = rng.uniform(0.15, 0.45)
        if all(math.hypot(y - a, x - b) > rr for a, b, rr in clear):
            p.solid(ball(x, y, p.z(y, x) + r * 0.1, r, r * 0.8, r * 0.62, 9, 6, 0.28, 2.0, k * 3.1), rock, True, 0.6)
