"""Живые цветы для крупного плана: пион, роза, жасмин, лист. Лепестки — тонкие изогнутые листы."""
from kit import *


def aim(n, turn=0.0, scale=1.0, at=(0, 0, 0)):
    """Матрица: ось z смотрит вдоль n."""
    n = np.asarray(n, float); n = n / (np.linalg.norm(n) + 1e-9)
    a = np.array([1.0, 0, 0]) if abs(n[0]) < 0.8 else np.array([0, 1.0, 0])
    x = np.cross(a, n); x /= np.linalg.norm(x); y = np.cross(n, x)
    c, s = math.cos(turn), math.sin(turn)
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2] = (x * c + y * s) * scale, (-x * s + y * c) * scale, n * scale
    m[:3, 3] = at
    return m


def petal(length, width, cup, curl, nu=5, nv=5, notch=0.0):
    """Лепесток от нуля вдоль +x, чашей вверх. curl отгибает край наружу."""
    def fn(u, v):
        t = v
        w = width * np.sin(np.clip(t * 0.93 + 0.07, 0, 1) * math.pi) ** 0.62 * (1 - 0.12 * t)
        s = (u - 0.5) * 2
        r = length * t * (1 - notch * (1 - np.abs(s)) * t ** 4)
        z = cup * (t ** 1.4) * length + 0.35 * cup * width * s * s * np.sin(t * math.pi) - curl * length * smooth(0.6, 1.0, t)
        return r, s * w / 2, z
    return sheet(fn, nu, nv)


def bloom(rings, seed=0, nu=5, nv=5):
    """Цветок из колец лепестков: (число, длина, ширина, подъём в градусах, чаша, отгиб, радиус основания, высота)."""
    q = np.random.default_rng(seed)
    out, tone = [], []
    for k, (n, l, w, lift, cup, curl, r0, z0) in enumerate(rings):
        g = petal(1, w / l, cup, curl, nu, nv)
        off = q.uniform(0, TAU)
        for i in range(n):
            a = off + i * TAU / n + q.normal(0, 0.12)
            size = l * q.uniform(0.9, 1.08)
            m = place(r0 * math.cos(a), r0 * math.sin(a), z0, a, size, -math.radians(lift + q.normal(0, 5)))
            v, f = move(g, m)
            out.append((v, f))
            t = np.linalg.norm(g[0][:, :2], axis=1)
            tone.append(np.stack([np.full(len(v), k / max(1, len(rings) - 1)), t], 1))
    v, f = join(*out)
    return v, f, np.concatenate(tone)


def paint(tone, inner, outer, base=None):
    """Цвет лепестков: сердцевина темнее, края светлее."""
    a, b = lin(inner), lin(outer)
    k = (0.25 + 0.75 * tone[:, :1]) * (0.45 + 0.55 * tone[:, 1:])
    c = a + (b - a) * np.clip(k, 0, 1)
    if base is not None:
        c = c + (lin(base) - c) * (smooth(0.35, 0.0, tone[:, 1:]) * 0.7)
    return c


PEONY = [(5, 0.34, 0.30, 80, 0.5, -0.05, 0.02, 0.10), (7, 0.44, 0.36, 66, 0.55, -0.02, 0.05, 0.07), (8, 0.56, 0.44, 48, 0.5, 0.05, 0.07, 0.04), (9, 0.70, 0.52, 30, 0.42, 0.10, 0.08, 0.02), (9, 0.86, 0.60, 13, 0.32, 0.12, 0.08, 0.0)]
ROSE = [(3, 0.30, 0.34, 86, 0.6, 0.0, 0.02, 0.16), (4, 0.40, 0.42, 76, 0.55, 0.05, 0.05, 0.12), (5, 0.52, 0.52, 58, 0.5, 0.16, 0.06, 0.07), (5, 0.66, 0.62, 34, 0.42, 0.24, 0.07, 0.02)]
JASMINE = [(6, 0.95, 0.42, 14, 0.12, 0.05, 0.04, 0.0)]
BUD = [(3, 0.40, 0.55, 72, 0.6, 0.05, 0.03, 0.1), (5, 0.70, 0.75, 36, 0.45, 0.2, 0.05, 0.0)]


def leaf(length=1.0, width=0.42):
    """Лист с жилкой: сложен лодочкой."""
    def fn(u, v):
        s = (u - 0.5) * 2
        w = width * np.sin(np.clip(v * 0.97 + 0.03, 0, 1) * math.pi) ** 0.8 * (1 - 0.25 * v)
        return length * v, s * w / 2, 0.22 * np.abs(s) * width + 0.10 * np.sin(v * 2.6) - 0.16 * v * v
    return sheet(fn, 3, 4)


KINDS = {
    "peony": (PEONY, "#e8788f", "#fbd3d3", None), "rose": (ROSE, "#d9808c", "#f9d5cf", None), "cream": (ROSE, "#efc79a", "#fff4e2", None),
    "jasmine": (JASMINE, "#fff9ee", "#ffffff", "#f3dc8a"), "bud": (BUD, "#df8a90", "#fbdcd4", None),
}


def flower(kind, seed=0):
    rings, a, b, base = KINDS[kind]
    v, f, tone = bloom(rings, seed, *{"peony": (5, 5), "jasmine": (3, 4), "bud": (3, 4)}.get(kind, (4, 4)))
    c = paint(tone, a, b, base)
    if kind == "jasmine":
        g = ball(0, 0, 0.06, 0.09, 0.09, 0.07, 6, 4)
        f = np.concatenate([np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f, np.concatenate([g[1][:, [0, 1, 2]], g[1][:, [0, 2, 3]]]) + len(v)])
        c = np.concatenate([c, np.tile(lin("#f0c648"), (len(g[0]), 1))]); v = np.concatenate([v, g[0]])
    return v, f, c


def leaf_geo(a="#2f5d2b", b="#6f9a4a"):
    v, f = leaf()
    return v, f, lin(a) + (lin(b) - lin(a)) * np.clip(np.abs(v[:, 1:2]) * 3 + 0.25 * v[:, :1], 0, 1)
