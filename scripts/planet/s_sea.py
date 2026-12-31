"""Море: каменный мост, маяк, белая часовня на острове."""
import land
from arch import *


def bridge(p, y0, y1, spans):
    """Мост с арками. Полотно повторяет высоту дороги."""
    st, w = brick("#e3d3b4", "#eee1c8", "#b8a27c", 0.62, 0.27, 0.014, "yz", 0.7), 2.62
    deck = DECK()
    ys = np.linspace(y0, y1, int((y1 - y0) / 0.22) + 1)
    top = land.Z(p.s0 + ys)
    l = (y1 - y0 - 1.4) / spans
    t = (ys - y0 - 0.7) / l
    k = np.clip(t, 0, spans) % 1.0
    k[(t < 0) | (t > spans)] = 0
    pier = 0.09
    q = np.clip((k - pier) / (1 - 2 * pier), 0, 1)
    arch_ = np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1))
    low = np.where((q > 0) & (q < 1), -0.75 + arch_ * (top - 0.42 + 0.75) * 0.96, -2.2)
    n = len(ys)
    i = np.arange(n - 1)
    f = np.stack([i, i + 1, i + 1 + n, i + n], 1)
    for s in (-1, 1):
        v = np.concatenate([np.stack([np.full(n, s * w), ys, low], 1), np.stack([np.full(n, s * w), ys, top + 0.02], 1)])
        p.solid((v, f if s > 0 else f[:, ::-1]), st, dense=1.1)
        # Замковые камни вдоль арок.
        edge = np.stack([np.full(n, s * (w + 0.045)), ys, low + 0.02], 1)
        on = (q > 0) & (q < 1)
        for a in np.split(np.arange(n), np.flatnonzero(np.diff(on.astype(int))) + 1):
            if on[a[0]] and len(a) > 4:
                rib = edge[a]; up = rib + [0, 0, 0.0]
                d = np.gradient(rib, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
                nn = np.stack([0 * d[:, 0], -d[:, 2], d[:, 1]], 1)
                v = np.concatenate([rib, rib + nn * 0.26]); m = len(a); j = np.arange(m - 1)
                ff = np.stack([j, j + 1, j + 1 + m, j + m], 1)
                p.solid((v, ff if s > 0 else ff[:, ::-1]), TRIM(), dense=0.9)
        # Парапет с карнизом.
        for a, b, x0, x1, mt in ((-0.02, 0.60, w - 0.24, w, st), (0.60, 0.72, w - 0.31, w + 0.07, TRIM()), (-0.12, 0.0, w, w + 0.09, TRIM())):
            v = np.concatenate([np.stack([np.full(n, s * x), ys, top + z], 1) for x, z in ((x0, a), (x0, b), (x1, b), (x1, a))])
            ff = np.concatenate([np.stack([i + c * n, i + (c + 1) * n, i + 1 + (c + 1) * n, i + 1 + c * n], 1) for c in range(3)])
            p.solid((v, ff[:, ::-1] if s > 0 else ff), mt, dense=1.0)
        # Быки с фонарями и вазонами.
        for c in range(spans + 1):
            y = y0 + 0.7 + c * l
            z = float(land.Z(p.s0 + y))
            p.solid(bar(s * (w - 0.33), s * (w + 0.36), y - 0.40, y + 0.40, -2.2, z + 0.80), st)
            p.solid(bar(s * (w - 0.40), s * (w + 0.43), y - 0.47, y + 0.47, z + 0.80, z + 0.93), TRIM())
            if c % 2 == 0:
                lamppost(p, s * (w + 0.02), y, 1.75, None, z + 0.93)
            else:
                urn(p, s * (w + 0.02), y, z + 0.93, 0.95)
            if c < spans:
                a, b = np.array([s * (w + 0.13), y + 0.45, z + 0.62]), np.array([s * (w + 0.13), y + l - 0.45, float(land.Z(p.s0 + y + l)) + 0.62])
                garland_line(p, a, b, 0.30, ("cluster0", "ivy", "cluster1", "ivy"), 0.27, 0.95)
                a[0], b[0] = s * (w - 0.33), s * (w - 0.33)
                garland_line(p, a, b, 0.22, ("cluster1", "ivy", "cluster0", "ivy"), 0.30, 0.72)
    v = np.concatenate([np.stack([np.full(n, x), ys, top + 0.012], 1) for x in (-w + 0.2, -0.9, 0.9, w - 0.2)])
    f4 = np.concatenate([np.stack([i + c * n, i + (c + 1) * n, i + 1 + (c + 1) * n, i + 1 + c * n], 1) for c in range(3)])
    p.solid((v, f4), deck, dense=1.35)
    v = np.concatenate([np.stack([np.full(n, x), ys, low], 1) for x in (-w, w)])
    p.solid((v, np.stack([i, i + 1, i + 1 + n, i + n], 1)), st, dense=0.6)


def lighthouse(p, y, x):
    z = p.z(y, x) - 0.1
    m = place(x, y, z)
    white, red = PLASTER("#f6ecdc"), mat("stripe", "#d2434a", 0.7)
    h, r0, r1 = 7.0, 1.12, 0.70
    for k in range(6):
        a, b = k / 6, (k + 1) / 6
        p.solid(lathe([(r0 + (r1 - r0) * t, h * t) for t in np.linspace(a, b, 4)], 26), white if k % 2 == 0 else red, True, at=m)
    p.solid(lathe([(1.35, -0.6), (1.35, 0.3), (1.12, 0.34)], 26), brick("#d9c7a6", "#e8dac0", "#a89470", 0.5, 0.2, 0.012, "any"), at=m)
    p.solid(lathe([(0.70, h), (1.02, h + 0.12), (1.02, h + 0.24), (0.5, h + 0.24)], 26), TRIM(), at=m)
    for k in range(18):
        a = k * TAU / 18
        p.solid(tube([(0.98 * math.cos(a), 0.98 * math.sin(a), h + 0.24), (0.98 * math.cos(a), 0.98 * math.sin(a), h + 0.7)], 0.016, 4), IRON(), dense=0.5, at=m)
    a = np.linspace(0, TAU, 28)
    p.solid(tube(np.stack([0.98 * np.cos(a), 0.98 * np.sin(a), 0 * a + h + 0.7], 1), 0.022, 5, False), IRON(), dense=0.5, at=m)
    p.solid(lathe([(0.52, h + 0.24), (0.52, h + 1.15)], 12), mat("lens", "#fff2c8", 0.1, glow="#ffdf9a", power=0.8), at=m)
    p.solid(lathe([(0.66, h + 1.15), (0.62, h + 1.24), (0.3, h + 1.62), (0.07, h + 1.78), (0.09, h + 1.9), (0, h + 2.0)], 18), red, True, at=m)
    for k in range(3):
        window(p, x + (1.06 - 0.12 * k) * math.sin(0.6), y - (1.06 - 0.12 * k) * math.cos(0.6), z + 1.4 + 1.9 * k, 0.34, 0.6, False, True, None, math.pi + 0.6, t=0.05, bars=(2, 2))
    # Домик смотрителя.
    q = place(x + 1.9, y + 1.0, z, 0.5)
    p.solid(bar(-0.9, 0.9, -0.7, 0.7, -0.6, 1.25), white, at=q)
    v = np.array([(-1.05, -0.85, 1.2), (1.05, -0.85, 1.2), (1.05, 0.85, 1.2), (-1.05, 0.85, 1.2), (-1.05, 0, 2.05), (1.05, 0, 2.05)])
    p.solid((v, np.array([(0, 1, 5, 4), (2, 3, 4, 5)])), tex("noise", "#c9573f", "#e58a63", 5, 0.2), at=q)
    p.solid((np.array([(-0.9, -0.7, 1.25), (-0.9, 0.7, 1.25), (-0.9, 0, 1.93), (0.9, -0.7, 1.25), (0.9, 0.7, 1.25), (0.9, 0, 1.93)]), np.array([(0, 2, 1), (3, 4, 5)])), white, at=q)


def chapel(p, y, x):
    """Белая часовня с синим куполом."""
    z = p.z(y, x) - 0.1
    m = place(x, y, z, 0.35)
    white, blue = PLASTER("#fbf5ea"), tex("noise", "#2f6fb8", "#5b98d6", 2.0, 0.04, 0.5)
    p.solid(bar(-1.1, 1.1, -1.4, 1.4, -0.8, 1.9), white, at=m)
    p.solid(cornice(-1.1, 1.1, -1.4, 1.4, 1.9, 0.16, 0.10), white, at=m)
    t = np.linspace(0, math.pi / 2, 9)
    p.solid(lathe([(0.98, 2.0), (0.98, 2.35)] + [(0.98 * math.cos(a), 2.35 + 0.95 * math.sin(a)) for a in t[:-1]] + [(0.06, 3.3)], 26), blue, True, at=m)
    p.live(move(join(tube([(0, 0, 0), (0, 0, 0.55)], 0.03, 5), tube([(-0.14, 0, 0.36), (0.14, 0, 0.36)], 0.028, 5)), m @ place(0, 0, 3.25)), GOLD())
    p.solid(bar(-1.02, -0.3, -1.75, -1.4, -0.8, 3.0), white, at=m)
    p.solid(pane(0.7, 1.25, True), blue, at=m @ place(0.35, -1.42, 0, math.pi))
    p.solid(pane(0.3, 0.55, True), GLASS(), at=m @ place(-0.66, -1.77, 2.15, math.pi))


def build(p):
    bridge(p, 5.2, 50.6, 6)
    lighthouse(p, 33.0, -13.5)
    chapel(p, 20.0, 15.3)
    p.water(-42, 42, 1.0, 55.0, land.SEA, 60, 44)
    for y, x in ((18.0, 13.6), (22.6, 17.4), (31.0, -15.6), (35.6, -12.2)):
        p.plant("cypress", y, x, 0.62)
    for k in range(20):
        a, r = rng.uniform(0, TAU), rng.uniform(1.6, 2.7)
        y, x = ((20.0, 15.3), (33.0, -13.5))[k % 2]
        p.plant(("rosebush", "bush", "lavender", "whitebush")[k % 4], y + r * math.sin(a), x + r * math.cos(a), 0.7 if k % 4 != 2 else 1.6)
    # Берега: трава, валуны, лодка на песке.
    rock = tex("stone", "#a39a8c", "#d3c9b8", 2.5, 0.5, 0.9, dist=0.05)
    for s in (-1, 1):
        for y0, y1 in ((0, 5), (51, 56)):
            for k in range(70):
                y = rng.uniform(y0, y1); x = land.X(p.s0 + y) + s * (2.8 + rng.exponential(3.0))
                if abs(x) < 22 and p.z(y, x) > -0.2:
                    p.plant(("tuft", "daisy", "pink", "tuft", "poppy")[k % 5], y, x, rng.uniform(1, 1.7))
            for k in range(7):
                y = (y1 if y0 == 0 else y0) + rng.normal(0, 1.4); x = s * rng.uniform(3.6, 13); r = rng.uniform(0.25, 0.7)
                p.solid(ball(x, y, p.z(y, x) + r * 0.1, r, r * 0.8, r * 0.62, 10, 7, 0.28, 2.0, k * 3.1 + s), rock, True, 0.7)
        p.plant("cherry0", 1.6, s * 5.4, 1.15); p.plant("cherry1", 53.6, s * 6.0, 1.2); p.plant("cypress", 54.6, s * 9.4, 0.95)
