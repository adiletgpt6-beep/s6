"""Растения планеты: по одной модели каждого вида, на сайте они повторяются сотнями и освещаются живьём."""
import functools
from kit import *
import flowers as fl


def leafy(nodes, links, b):
    """Листья в Blender пропускают немного света."""
    b.inputs["Transmission Weight"].default_value = 0.0


def tris(f):
    f = np.asarray(f)
    return np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f


def vnormals(v, f):
    n = np.zeros_like(v)
    c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], c)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)


class Plant:
    def __init__(self):
        self.a = [[], [], [], [], [], []]; self.n = 0

    def add(self, geo, color, normal=None, sway=0.0, ao=-1.0):
        v, f = np.asarray(geo[0], float), tris(geo[1])
        n = vnormals(v, f) if normal is None else (normal(v) if callable(normal) else np.asarray(normal, float))
        c = color(v) if callable(color) else np.tile(lin(color) if isinstance(color, str) else np.asarray(color, float), (len(v), 1)) if np.ndim(color) < 2 or isinstance(color, str) else color
        w = sway(v) if callable(sway) else np.full(len(v), sway)
        for k, x in zip(range(6), (v, f + self.n, n, c, w, np.broadcast_to(np.asarray(ao, float), (len(v),)))):
            self.a[k].append(x)
        self.n += len(v)
        return self

    def done(self):
        return tuple(np.concatenate(x) for x in self.a)


def leaves(blobs, count, size, q, fold=0.25, long_=1.7, up=0.0):
    """Листики-ромбы на поверхности кроны. Возвращает сетку и мягкие нормали."""
    b = np.array(blobs, float)
    pick = q.choice(len(b), count * 3, p=(b[:, 3] ** 2) / (b[:, 3] ** 2).sum())
    d = q.normal(size=(count * 3, 3)); d[:, 2] += up; d /= np.linalg.norm(d, axis=1, keepdims=True)
    c = b[pick, :3] + d * b[pick, 3:4] * b[pick][:, 4:5] ** np.array([0, 0, 1.0]) * q.uniform(0.92, 1.12, (count * 3, 1))
    inside = np.zeros(len(c), bool)
    for x in b:
        inside |= (((c - x[:3]) / (x[3] * np.array([1, 1, x[4]]))) ** 2).sum(1) < 0.72
    k = np.flatnonzero(~inside)[:count]
    c, d = c[k], d[k]
    t = q.normal(size=d.shape); t -= d * (t * d).sum(1, keepdims=True); t /= np.linalg.norm(t, axis=1, keepdims=True)
    t = t + d * q.uniform(-0.2, 0.75, (len(d), 1)); t /= np.linalg.norm(t, axis=1, keepdims=True)
    s = np.cross(d, t); s /= np.linalg.norm(s, axis=1, keepdims=True)
    z = size * q.uniform(0.7, 1.3, (len(d), 1))
    nn = np.cross(t, s)
    v = np.stack([c, c + t * z * long_ * 0.5 + s * z * 0.5 + nn * z * fold, c + t * z * long_, c + t * z * long_ * 0.5 - s * z * 0.5 + nn * z * fold], 1)
    i = np.arange(len(d)) * 4
    f = np.concatenate([np.stack([i, i + 1, i + 2], 1), np.stack([i, i + 2, i + 3], 1)])
    mid = b[:, :3].mean(0)
    soft = c - mid; soft /= np.linalg.norm(soft, axis=1, keepdims=True) + 1e-9
    n = d * 0.65 + soft * 0.45; n /= np.linalg.norm(n, axis=1, keepdims=True)
    return (v.reshape(-1, 3), f), np.repeat(n, 4, 0), c


def two(a, b, k):
    a, b = lin(a), lin(b)
    return a + (b - a) * np.clip(k, 0, 1)[:, None]


def crown(p, blobs, q, inner, light, count, size, sway=0.35, long_=1.7, seg=9, rows=6, spice=None):
    b = np.array(blobs, float)
    lo, hi = (b[:, 2] - b[:, 3]).min(), (b[:, 2] + b[:, 3]).max()
    mid = b[:, :3].mean(0)
    tone_ = lambda v, add=0.0: two(inner, light, 0.10 + 0.62 * (v[:, 2] - lo) / (hi - lo) + 0.30 * noise(v[:, 0] * 2.1, v[:, 1] * 2.1, v[:, 2] * 2.1) + add)

    def round_(v):
        n = v - mid; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)

    for k, (x, y, z, r, sq) in enumerate(blobs):
        g = ball(x, y, z, r * 0.87, r * 0.87, r * sq * 0.87, seg, rows, 0.22, 2.4, k * 1.7)
        n = vnormals(g[0], tris(g[1])); n = n * 0.6 + round_(g[0]) * 0.5; n /= np.linalg.norm(n, axis=1, keepdims=True)
        p.add(g, lambda v: tone_(v, -0.20), n, sway)
    g, n, c = leaves(blobs, count, size, q, long_=long_)
    col = np.repeat(tone_(c, 0.0) * q.uniform(0.86, 1.18, (len(c), 1)), 4, 0)
    if spice:
        k = np.repeat(q.random(len(c)) < spice[1], 4)
        col[k] = lin(spice[0])
    p.add(g, col, n, sway, np.repeat(0.58 + 0.42 * np.clip((c[:, 2] - lo) / (hi - lo), 0, 1), 4))


def trunk(p, points, radii, color, seg=7):
    c = curve(points, 9)
    p.add(tube(c, np.interp(np.linspace(0, len(radii) - 1, 9), np.arange(len(radii)), radii), seg, False), color)


def cherry(seed=0, inner="#ee9fb8", light="#fff4f5", big=1.0):
    p, q = Plant(), np.random.default_rng(40 + seed)
    bark = lambda v: two("#5a3a30", "#8a6350", 0.4 + 0.5 * noise(v[:, 0] * 9, v[:, 1] * 9, v[:, 2] * 3))
    lean = q.uniform(-0.25, 0.25, 2)
    top = np.array([lean[0], lean[1], 1.55])
    trunk(p, [(0, 0, -0.3), (0.05, 0.02, 0.6), (lean[0] * 0.6 + 0.04, lean[1] * 0.6, 1.1), top], [0.21, 0.15, 0.125, 0.12], bark)
    blobs = []
    n = 6
    for k in range(n):
        a = k * TAU / n + q.uniform(-0.3, 0.3)
        r = q.uniform(0.85, 1.25) * big
        e = np.array([math.cos(a) * r + lean[0], math.sin(a) * r + lean[1], q.uniform(2.2, 2.75)])
        trunk(p, [top - [0, 0, 0.1], top * 0.6 + e * 0.4 + [0, 0, 0.12], e], [0.10, 0.065, 0.035], bark, 5)
        blobs.append((*e, q.uniform(0.55, 0.78) * big, 0.82))
        if k % 2 == 0:
            blobs.append((e[0] * 1.35, e[1] * 1.35, e[2] - 0.22, 0.45 * big, 0.8))
    blobs += [(lean[0], lean[1], 3.05, 0.88 * big, 0.8), (lean[0] + 0.45, lean[1] - 0.3, 2.75, 0.75 * big, 0.8), (lean[0] - 0.5, lean[1] + 0.35, 2.8, 0.7 * big, 0.8)]
    crown(p, blobs, q, inner, light, 900, 0.115, 0.4, 1.2, 7, 5)
    return p.done()


def linden(seed=0, inner="#3f6a2c", light="#a9c65a", spice=None):
    p, q = Plant(), np.random.default_rng(70 + seed)
    bark = lambda v: two("#5b4632", "#8b7055", 0.4 + 0.5 * noise(v[:, 0] * 9, v[:, 1] * 9, v[:, 2] * 3))
    trunk(p, [(0, 0, -0.3), (0.03, 0, 0.7), (0, 0.04, 1.6), (0, 0, 2.2)], [0.2, 0.14, 0.12, 0.08], bark)
    blobs = [(0, 0, 2.7, 1.0, 0.95), (0, 0, 3.45, 0.72, 0.95)]
    for k in range(6):
        a = k * TAU / 6 + q.uniform(-0.3, 0.3)
        blobs.append((0.75 * math.cos(a), 0.75 * math.sin(a), q.uniform(2.1, 2.9), q.uniform(0.55, 0.72), 0.95))
    crown(p, blobs, q, inner, light, 600, 0.13, 0.35, 1.5, spice=spice)
    return p.done()


def birch(seed=0):
    p, q = Plant(), np.random.default_rng(90 + seed)
    bark = lambda v: two("#3a3633", "#f7f3ea", smooth(-0.62, -0.42, noise(np.arctan2(v[:, 1], v[:, 0]) * 1.3, v[:, 2] * 7.0, 3)) * smooth(0.0, 0.5, v[:, 2] + 0.2))
    bend_ = q.uniform(-0.2, 0.2, 2)
    c = curve([(0, 0, -0.3), (0.03, 0.02, 1.2), (bend_[0] * 0.5, bend_[1] * 0.5, 2.6), (bend_[0], bend_[1], 4.5)], 22)
    p.add(tube(c, np.linspace(0.12, 0.03, 22), 7, False), bark)
    blobs = []
    for k in range(11):
        t = k / 10
        a, r = k * 2.4, 0.55 * math.sin((t * 0.85 + 0.15) * math.pi) + 0.08
        blobs.append((bend_[0] * t + r * math.cos(a), bend_[1] * t + r * math.sin(a), 1.75 + 2.9 * t, 0.40 + 0.2 * math.sin(t * math.pi), 1.15))
    crown(p, blobs, q, "#6f9437", "#d2dc72", 560, 0.105, 0.55, 1.6, 7, 5)
    return p.done()


def cypress(seed=0, h=5.2):
    p, q = Plant(), np.random.default_rng(110 + seed)
    blobs = [(0.05 * math.sin(k * 2.1 + seed), 0.05 * math.cos(k * 1.7), 0.55 + (h - 0.9) * k / 9, 0.46 * (1 - k / 9) ** 0.55 + 0.10 if k else 0.36, 1.45) for k in range(10)]
    trunk(p, [(0, 0, -0.3), (0, 0, 0.2), (0, 0, 0.4), (0, 0, 0.8)], [0.1, 0.09, 0.08, 0.06], "#5b4632", 5)
    crown(p, blobs, q, "#24482c", "#6f9950", 420, 0.12, 0.5, 2.3, 8, 6)
    return p.done()


def poplar(seed=0):
    p, q = Plant(), np.random.default_rng(130 + seed)
    blobs = [(0.07 * math.sin(k * 2.1 + seed), 0.07 * math.cos(k * 1.7), 1.2 + 4.6 * k / 9, 0.62 * math.sin((k / 9 * 0.86 + 0.14) * math.pi) ** 0.7 + 0.06, 1.3) for k in range(10)]
    trunk(p, [(0, 0, -0.3), (0, 0, 0.5), (0, 0, 1.0), (0, 0, 2.0)], [0.14, 0.11, 0.09, 0.06], "#8f8068", 6)
    crown(p, blobs, q, "#4f7a34", "#b9cc62", 520, 0.12, 0.6, 1.7, 8, 6)
    return p.done()


def fir(seed=0, h=4.6):
    """Тянь-шаньская ель: узкая, ярусами, с отогнутыми лапами."""
    p, q = Plant(), np.random.default_rng(150 + seed)
    trunk(p, [(0, 0, -0.3), (0, 0, 0.4), (0, 0, 0.8), (0, 0, 1.4)], [0.12, 0.1, 0.09, 0.06], "#5b4030", 6)
    n = 9
    for k in range(n):
        t = k / (n - 1)
        z, r = 0.55 + (h - 1.0) * t, (0.98 - 0.84 * t) * (1 + 0.06 * (-1) ** k)
        m = 13
        ang = np.arange(m * 2) * TAU / (m * 2) + q.uniform(0, 1)
        rr = r * np.where(np.arange(m * 2) % 2, 0.62, 1.0) * q.uniform(0.86, 1.1, m * 2)
        rim = np.stack([rr * np.cos(ang), rr * np.sin(ang), np.full(m * 2, z - 0.22 * r) - np.where(np.arange(m * 2) % 2, 0, 0.10 * r)], 1)
        mid = np.stack([0.45 * r * np.cos(ang), 0.45 * r * np.sin(ang), np.full(m * 2, z + 0.10)], 1)
        v = np.vstack([rim, mid, [[0, 0, z + 0.55 + 0.1 * r]]])
        i = np.arange(m * 2); j = (i + 1) % (m * 2)
        f = np.concatenate([np.stack([i, j, j + m * 2], 1), np.stack([i, j + m * 2, i + m * 2], 1), np.stack([i + m * 2, j + m * 2, np.full(m * 2, m * 4)], 1)])
        nn = v * [1, 1, 0]; nn = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-6) * 0.8 + [0, 0, 0.6]; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        col = np.concatenate([two("#4f8257", "#7fae72", q.random(m * 2)), np.tile(lin("#2b5a41"), (m * 2, 1)), [lin("#1d4433")]])
        p.add((v, f), col, nn, 0.12 + 0.35 * t)
    return p.done()


def bush(seed=0, inner="#3f6a2c", light="#9dbb55", r=0.55, spice=None, count=260):
    p, q = Plant(), np.random.default_rng(170 + seed)
    blobs = [(0, 0, r * 0.7, r, 0.85)] + [(r * 0.65 * math.cos(a), r * 0.65 * math.sin(a), r * q.uniform(0.4, 0.75), r * q.uniform(0.5, 0.7), 0.85) for a in np.arange(5) * TAU / 5 + seed]
    crown(p, blobs, q, inner, light, count, 0.085, 0.2, 1.5, 9, 6, spice)
    return p.done()


def clipped(shape, seed=0):
    """Стриженые шары, конусы и кубики в саду."""
    p, q = Plant(), np.random.default_rng(190 + seed)
    green = lambda v: two("#2f5c2c", "#86a84c", 0.45 + 0.5 * noise(v[:, 0] * 6, v[:, 1] * 6, v[:, 2] * 6) + 0.2 * v[:, 2])
    if shape == "cone":
        g = lathe(fine([(0.0, 0.05), (0.42, 0.06), (0.44, 0.14), (0.03, 1.75), (0, 1.8)], 0.22), 16, lambda a, h: 1 + 0.05 * noise(np.cos(a) * 4, np.sin(a) * 4, h * 5))
    elif shape == "ball":
        g = ball(0, 0, 0.95, 0.42, seg=16, rows=11, rough=0.06, freq=5)
        trunk(p, [(0, 0, -0.1), (0, 0, 0.2), (0, 0, 0.4), (0, 0, 0.7)], [0.05, 0.05, 0.045, 0.045], "#6b4a30", 6)
    else:
        g = box(0, 0, 0, 1.02, 0.42, 0.5, 0.2)
        v = g[0] + 0.02 * np.stack([noise(g[0][:, 0] * 7, g[0][:, 1] * 7, g[0][:, 2] * 7 + k) for k in range(3)], 1); g = v, g[1]
    p.add(g, green)
    v = g[0]; k = q.integers(0, len(v), 150); n = vnormals(v, tris(g[1]))[k]
    blobs = np.concatenate([v[k], np.full((len(k), 1), 0.02), np.ones((len(k), 1))], 1)
    g2, _, c = leaves(blobs, 150, 0.05, q)
    p.add(g2, np.repeat(green(c) * 1.12, 4, 0), None)
    return p.done()


def bloom(kind, seed=0, stem=0.0, size=0.1, colors=None):
    p = Plant()
    rings, a, b, base = fl.KINDS[kind]
    if colors:
        a, b = colors
    v, f, tone_ = fl.bloom(rings, seed, 3, 3)
    c = fl.paint(tone_, a, b, base)
    v = v * size
    n = v + [0, 0, size * 0.25]; n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9) * 0.6 + vnormals(v, tris(f)) * 0.5
    p.add((v + [0, 0, stem], f), c, n / np.linalg.norm(n, axis=1, keepdims=True), 0.3 if stem else 0.0)
    if stem:
        p.add(tube([(0, 0, 0), (0.01, 0, stem * 0.6), (0, 0, stem)], 0.008, 4, False), "#4f7a34", None, lambda v: 0.3 * v[:, 2] / stem)
    return p.done()


def tulip(seed=0, a="#c81f2f", b="#ff7a4a"):
    p, q = Plant(), np.random.default_rng(seed + 3)
    h, r = 0.34, 0.052
    for k in range(6):
        t = k * TAU / 6
        out = 1.0 if k % 2 else 0.86

        def fn(u, v):
            w = (u - 0.5) * 1.25 * np.sin(np.clip(v * 0.86 + 0.14, 0, 1) * math.pi) ** 0.7
            rr = r * out * (0.45 + 0.75 * np.sin(np.clip(v * 1.25, 0, 1) * math.pi * 0.62) - 0.18 * v)
            return rr * np.cos(t + w), rr * np.sin(t + w), h + 0.115 * v

        g = sheet(fn, 3, 4)
        n = g[0] - [0, 0, h + 0.03]; n /= np.linalg.norm(n, axis=1, keepdims=True)
        p.add(g, lambda v: two(a, b, (v[:, 2] - h) / 0.115), n, 0.5)
    p.add(tube([(0, 0, 0), (0.012, 0, h * 0.5), (0, 0, h + 0.01)], 0.007, 4, False), "#6a9440", None, lambda v: 0.5 * v[:, 2] / h)
    for s in (-1, 1):
        g = sheet(lambda u, v: (s * (0.012 + 0.085 * v * v + 0.02 * v), (u - 0.5) * 0.05 * np.sin((v * 0.9 + 0.1) * math.pi), 0.27 * v - 0.05 * v**3), 3, 5)
        p.add(g, lambda v: two("#4f7f3a", "#9cc05a", v[:, 2] / 0.27), np.tile([s * 0.6, 0, 0.8], (len(g[0]), 1)), lambda v: 0.4 * v[:, 2])
    return p.done()


def poppy(seed=0, a="#c3221c", b="#ff6a3c"):
    p = Plant()
    h = 0.30
    for k in range(5):
        t = k * TAU / 5

        def fn(u, v):
            w = (u - 0.5) * 1.5 * v**0.6
            rr = 0.075 * v
            return rr * np.cos(t + w), rr * np.sin(t + w), h + 0.035 * v**1.6

        g = sheet(fn, 3, 3)
        p.add(g, lambda v: two(a, b, np.hypot(v[:, 0], v[:, 1]) / 0.075), np.tile([0.2 * math.cos(t), 0.2 * math.sin(t), 0.95], (len(g[0]), 1)), 0.6)
    p.add(ball(0, 0, h + 0.012, 0.015, seg=5, rows=4), "#2a2a1c", None, 0.6)
    p.add(tube([(0, 0, 0), (0.02, 0, h * 0.5), (0, 0, h)], 0.005, 3, False), "#6f8f43", None, lambda v: 0.6 * v[:, 2] / h)
    return p.done()


def daisy(seed=0, petal="#ffffff", eye="#f2b632", h=0.22, r=0.05, n=9):
    p = Plant()
    for k in range(n):
        t = k * TAU / n
        c, s = math.cos(t), math.sin(t)
        v = np.array([[0.2 * c, 0.2 * s, 0], [0.75 * c - 0.24 * s, 0.75 * s + 0.24 * c, 0.06], [c, s, -0.05], [0.75 * c + 0.24 * s, 0.75 * s - 0.24 * c, 0.06]]) * r + [0, 0, h]
        p.add((v, np.array([(0, 3, 2), (0, 2, 1)])), petal, np.tile([0.15 * c, 0.15 * s, 1.0], (4, 1)), 0.6)
    p.add(ball(0, 0, h, r * 0.3, r * 0.3, r * 0.2, 6, 4), eye, None, 0.6)
    p.add(tube([(0, 0, 0), (0.012, 0, h * 0.5), (0, 0, h)], 0.004, 3, False), "#6f8f43", None, lambda v: 0.6 * v[:, 2] / h)
    return p.done()


def lavender(seed=0, a="#6d4fb0", b="#b69af0"):
    p, q = Plant(), np.random.default_rng(seed + 9)
    for k in range(7):
        t, l = q.uniform(0, TAU), q.uniform(0.05, 0.2)
        top = np.array([math.cos(t) * l, math.sin(t) * l, q.uniform(0.34, 0.46)])
        p.add(tube([(top[0] * 0.2, top[1] * 0.2, 0), top * [0.6, 0.6, 0.6], top * [0.9, 0.9, 0.75]], 0.004, 3, False), "#7f9b5c", None, lambda v: v[:, 2])
        g = lathe([(0.004, 0), (0.02, 0.02), (0.015, 0.05), (0.02, 0.07), (0.012, 0.10), (0.0, 0.135)], 4)
        p.add(move(g, place(*(top * [0.9, 0.9, 0.75]), 0, 1, l * 1.2 * math.cos(t), -l * 1.2 * math.sin(t))), lambda v: two(a, b, (v[:, 2] - 0.25) / 0.25), None, 0.5)
    return p.done()


def tuft(seed=0, a="#567c30", b="#b6cc62", n=9, h=0.2):
    """Пучок травы."""
    p, q = Plant(), np.random.default_rng(seed + 20)
    for k in range(n):
        t, r, hh, w = q.uniform(0, TAU), q.uniform(0, 0.07), h * q.uniform(0.6, 1.2), q.uniform(0.010, 0.017)
        lean = q.uniform(0.25, 0.7) * hh
        c, s = math.cos(t), math.sin(t)
        o = np.array([r * c, r * s, 0])
        d, e = np.array([c, s, 0]), np.array([-s, c, 0])
        v = np.array([o - e * w, o + e * w, o + d * lean * 0.35 + [0, 0, hh * 0.6] + e * w * 0.7, o + d * lean * 0.35 + [0, 0, hh * 0.6] - e * w * 0.7, o + d * lean + [0, 0, hh]])
        p.add((v, np.array([(0, 1, 2), (0, 2, 3), (3, 2, 4)])), np.array([lin(a), lin(a), (lin(a) + lin(b)) / 2, (lin(a) + lin(b)) / 2, lin(b)]) * q.uniform(0.85, 1.15), np.tile([0.25 * c, 0.25 * s, 0.93], (5, 1)), np.array([0, 0, 0.5, 0.5, 1.0]))
    return p.done()


def cluster(seed=0, colors=("#e07b93", "#fbd9d6")):
    """Гроздь из трёх роз и листьев: из них собраны арки и гирлянды."""
    p, q = Plant(), np.random.default_rng(seed + 31)
    for k in range(4):
        a = k * TAU / 3 + 0.4
        n = np.array([math.cos(a) * 0.55, math.sin(a) * 0.55, 0.9]) if k < 3 else np.array([0.05, 0, 1.0])
        kind = ("rose", "cream", "bud", "rose")[(k + seed) % 4]
        rings, c0, c1, base = fl.KINDS[kind]
        if kind != "cream":
            c0, c1 = colors
        v, f, t = fl.bloom([r for r in rings[-3:]], seed * 3 + k, 3, 3)
        m = fl.aim(n, a, 0.115 if k else 0.13, np.array([math.cos(a), math.sin(a), 0]) * 0.105 if k < 3 else np.array([0, 0, 0.055]))
        vv, _ = move((v, f), m)
        nn = vv - [0, 0, -0.05]; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        p.add((vv, f), fl.paint(t, c0, c1, base), nn)
    for k in range(6):
        a = k * TAU / 6 + 0.2
        v, f, c = fl.leaf_geo()
        vv, _ = move((v, f), fl.aim((math.cos(a) * 0.9, math.sin(a) * 0.9, 0.35), a, 0.13, np.array([math.cos(a), math.sin(a), 0]) * 0.12))
        p.add((vv, f), c, np.tile([math.cos(a) * 0.5, math.sin(a) * 0.5, 0.8], (len(vv), 1)))
    return p.done()


def wisteria(seed=0, a="#8d68d0", b="#efe4ff"):
    """Свисающая кисть: плотная сердцевина и лепестки вокруг неё, к кончику темнее и мельче."""
    p, q = Plant(), np.random.default_rng(seed + 41)
    prof = [(0.0, -0.66), (0.014, -0.60), (0.026, -0.50), (0.036, -0.38), (0.050, -0.25), (0.060, -0.13), (0.062, -0.04), (0.02, 0.02)]
    p.add(lathe(prof, 7), lambda v: two(a, b, 0.72 + v[:, 2] / 0.66) * 0.80, None, lambda v: -v[:, 2] / 0.66)
    n = 58
    for k in range(n):
        t = (k + 0.5) / n; w = k * 2.39996 + q.normal() * 0.25; z = -0.64 * t ** 0.92; r = float(np.interp(-z, [-h for _, h in prof[::-1]], [x for x, _ in prof[::-1]])) * 0.9
        d = np.array([math.cos(w), math.sin(w), -0.18 - 0.30 * q.uniform()]); d /= np.linalg.norm(d); e = np.array([-math.sin(w), math.cos(w), 0]); u = np.cross(d, e); s = 0.040 * (1.12 - 0.62 * t) * q.uniform(0.85, 1.2); o = np.array([r * math.cos(w), r * math.sin(w), z])
        # Мотыльковый цветок: два крылышка чашечкой и носик вниз.
        v = np.array([o, o + d * s * 0.95 + e * s * 0.95 + u * s * 0.10, o + d * s * 1.55 + u * s * 0.55, o + d * s * 0.95 - e * s * 0.95 + u * s * 0.10, o + d * s * 1.25 - u * s * 0.75])
        k_ = 1.02 - 0.85 * t + q.uniform(-0.12, 0.12); hue = two(a, b, np.array([k_ - 0.30, k_, k_ + 0.18, k_, k_ - 0.22]))
        nn = v - np.array([0, 0, z]); nn = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9) * 0.8 + d * 0.4; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        p.add((v, np.array([(0, 1, 2), (0, 2, 3), (0, 4, 1), (0, 3, 4)])), hue, nn, t)
    return p.done()


def speck(inner, light, tall=1.0, dark="#6b4a34"):
    """Дерево для дальних холмов: несколько шариков."""
    p = Plant()
    for x, y, z, r in ((0, 0, 2.2, 1.05), (0.7, 0.2, 1.8, 0.7), (-0.6, 0.4, 1.9, 0.72), (0.1, -0.65, 1.75, 0.68)):
        g = ball(x, y, z * tall, r, r, r * (0.55 + 0.45 * tall), 7, 5, 0.2, 2.2, x)
        p.add(g, lambda v: two(inner, light, (v[:, 2] - 0.9) / 2.2 / tall), None, 0.3)
    p.add(tube([(0, 0, -0.4), (0, 0, 1.4)], 0.14, 5, False), dark)
    return p.done()


def spike(inner, light, h=4.4, r=0.95, n=3):
    """Ёлочка или кипарис для дальних холмов."""
    p = Plant()
    for k in range(n):
        z0, z1 = 0.4 + k * (h - 1.4) / n, 0.4 + k * (h - 1.4) / n + (h * 0.52 if n > 1 else h)
        p.add(lathe([(r * (1 - 0.24 * k), z0), (r * (1 - 0.24 * k) * 0.55, (z0 + z1) / 2), (0.0, z1)], 8), lambda v: two(inner, light, (v[:, 2]) / h), None, 0.25)
    return p.done()


# ————— лёгкие копии: их видно дальше 12–20 метров —————


def far_tree(make, count, size, seg=6, rows=4):
    """То же дерево с меньшим числом листьев, но крупнее."""
    global crown
    whole = crown
    def small(p, blobs, q, inner, light, n, s, sway=0.35, long_=1.7, sg=9, rw=6, spice=None):
        whole(p, blobs, q, inner, light, int(n * count), s * size, sway, long_, seg, rows, spice)
    crown = small
    try:
        return make()
    finally:
        crown = whole


def far_cluster(seed=0, colors=("#e07b93", "#fbd9d6")):
    p = Plant()
    for k in range(4):
        a = k * TAU / 3 + 0.4
        n = np.array([math.cos(a) * 0.55, math.sin(a) * 0.55, 0.9]) if k < 3 else np.array([0.05, 0, 1.0])
        kind = ("rose", "cream", "bud", "rose")[(k + seed) % 4]
        rings, c0, c1, base = fl.KINDS[kind]
        if kind != "cream":
            c0, c1 = colors
        v, f, t = fl.bloom([r for r in rings[-2:]], seed * 3 + k, 2, 3)
        vv, _ = move((v, f), fl.aim(n, a, 0.12, np.array([math.cos(a), math.sin(a), 0]) * 0.105 if k < 3 else np.array([0, 0, 0.055])))
        nn = vv - [0, 0, -0.05]; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        p.add((vv, f), fl.paint(t, c0, c1, base), nn)
    for k in range(4):
        a = k * TAU / 4 + 0.2; c, s = math.cos(a), math.sin(a)
        v = np.array([[0.10 * c, 0.10 * s, 0.0], [0.18 * c - 0.05 * s, 0.18 * s + 0.05 * c, 0.02], [0.27 * c, 0.27 * s, 0.0], [0.18 * c + 0.05 * s, 0.18 * s - 0.05 * c, 0.02]])
        p.add((v, np.array([(0, 3, 2), (0, 2, 1)])), "#6f9a45", np.tile([c * 0.5, s * 0.5, 0.8], (4, 1)))
    return p.done()


def far_wisteria(a="#8d68d0", b="#efe4ff"):
    p = Plant()
    g = lathe([(0.0, -0.63), (0.030, -0.55), (0.042, -0.46), (0.050, -0.36), (0.068, -0.25), (0.078, -0.14), (0.085, -0.04), (0.04, 0.02)], 9, lambda t, h: 1 + 0.26 * np.sin(t * 4 + h * 41))
    p.add(g, lambda v: two(a, b, 1 + v[:, 2] / 0.62 + 0.25 * np.sin(v[:, 2] * 60)), None, lambda v: -v[:, 2] / 0.62)
    return p.done()


def far_lavender(seed=0, a="#6d4fb0", b="#b69af0"):
    p, q = Plant(), np.random.default_rng(seed + 9)
    for k in range(6):
        t, l = q.uniform(0, TAU), q.uniform(0.05, 0.2)
        top = np.array([math.cos(t) * l, math.sin(t) * l, q.uniform(0.40, 0.56)])
        p.add(tube([(top[0] * 0.2, top[1] * 0.2, 0), top * 0.72, top * 0.86, top], [0.006, 0.006, 0.022, 0.002], 3, False), lambda v: np.where((v[:, 2] > 0.27)[:, None], two(a, b, (v[:, 2] - 0.25) / 0.25), lin("#7f9b5c")), None, lambda v: v[:, 2])
    return p.done()


def ivy(seed=0, inner="#2f5a2a", light="#8fb050"):
    """Кусок зелени для арок и стен."""
    p, q = Plant(), np.random.default_rng(seed + 51)
    blobs = [(q.uniform(-0.17, 0.17), q.uniform(-0.17, 0.17), q.uniform(-0.05, 0.0), 0.15, 0.55) for _ in range(3)]
    crown(p, blobs, q, inner, light, 80, 0.06, 0.1, 1.6, 6, 4)
    return p.done()


MAKE = {
    "cherry0": lambda: cherry(0), "cherry1": lambda: cherry(1), "linden0": lambda: linden(0), "linden1": lambda: linden(1), "birch0": lambda: birch(0), "birch1": lambda: birch(1),
    "cypress": lambda: cypress(0), "poplar": lambda: poplar(0), "fir": lambda: fir(0), "bush": lambda: bush(0), "rosebush": lambda: bush(1, spice=("#f28fa5", 0.34)), "whitebush": lambda: bush(2, spice=("#fff6f2", 0.4)),
    "cone": lambda: clipped("cone"), "globe": lambda: clipped("ball"), "hedge": lambda: clipped("hedge"), "apple": lambda: linden(3, spice=("#d8302a", 0.05)), "pomegranate": lambda: linden(4, "#2f5f2f", "#7fa848", ("#d13a2c", 0.06)),
    "tulip": lambda: tulip(), "tulipy": lambda: tulip(1, "#e39a1c", "#ffe07a"), "poppy": lambda: poppy(), "daisy": lambda: daisy(), "corn": lambda: daisy(1, "#4f74dd", "#2c3f9c", 0.26, 0.04, 8), "pink": lambda: daisy(2, "#f59ab5", "#ffe08a", 0.2, 0.05, 7),
    "lavender": lambda: lavender(), "tuft": lambda: tuft(), "steppe": lambda: tuft(2, "#8a8a3a", "#ecd88a", 10, 0.32), "rose": lambda: bloom("rose", 1, 0, 0.12), "peony": lambda: bloom("peony", 1, 0, 0.16),
    "cluster0": lambda: cluster(0), "cluster1": lambda: cluster(1, ("#f0a3a8", "#fff0e6")), "wisteria": lambda: wisteria(), "ivy": lambda: ivy(),
    "cherry0~": lambda: far_tree(lambda: cherry(0), 0.5, 1.45), "cherry1~": lambda: far_tree(lambda: cherry(1), 0.5, 1.45), "linden0~": lambda: far_tree(lambda: linden(0), 0.5, 1.45), "linden1~": lambda: far_tree(lambda: linden(1), 0.5, 1.45),
    "birch0~": lambda: far_tree(lambda: birch(0), 0.5, 1.45), "birch1~": lambda: far_tree(lambda: birch(1), 0.5, 1.45), "cypress~": lambda: far_tree(lambda: cypress(0), 0.5, 1.45), "poplar~": lambda: far_tree(lambda: poplar(0), 0.5, 1.45),
    "bush~": lambda: far_tree(lambda: bush(0), 0.36, 1.6), "rosebush~": lambda: far_tree(lambda: bush(1, spice=("#f28fa5", 0.34)), 0.36, 1.6), "whitebush~": lambda: far_tree(lambda: bush(2, spice=("#fff6f2", 0.4)), 0.36, 1.6),
    "apple~": lambda: far_tree(lambda: linden(3, spice=("#d8302a", 0.05)), 0.5, 1.45), "pomegranate~": lambda: far_tree(lambda: linden(4, "#2f5f2f", "#7fa848", ("#d13a2c", 0.06)), 0.5, 1.45),
    "cluster0~": lambda: far_cluster(0), "cluster1~": lambda: far_cluster(1, ("#f0a3a8", "#fff0e6")), "wisteria~": lambda: far_wisteria(), "lavender~": lambda: far_lavender(), "ivy~": lambda: far_tree(lambda: ivy(), 0.40, 1.55, 5, 3),
    "far_green": lambda: speck("#3f6a2c", "#a3bf58"), "far_pink": lambda: speck("#d97f9e", "#ffe6ea"), "far_gold": lambda: speck("#7f8a34", "#d9cf72"), "far_fir": lambda: spike("#1f4a35", "#6f9f66"), "far_cypress": lambda: spike("#24482c", "#6f9950", 4.8, 0.55, 1),
}


@functools.lru_cache(None)
def full(kind):
    return MAKE[kind]()


def model(kind):
    return full(kind)[:5]
