"""Жених и невеста: фигурки, как на свадебном торте. Он за рулём (x < 0), она рядом и машет гостям."""
from kit import *
from bl import *

SKIN, SUIT, WHITE = "#f2c6a4", "#232a3d", "#fffaf0"
GX, BX, Y = -0.33, 0.31, -0.50


def clay(name, geos, m, voxel=0.012, smooth_n=6, keep=0.35):
    """Слепляет несколько тел в одно, как глину: общая оболочка, сглаживание, меньше треугольников."""
    o = obj(name, join(*geos), m)
    r = o.modifiers.new("r", "REMESH"); r.mode, r.voxel_size, r.use_smooth_shade = "VOXEL", voxel, True
    s = o.modifiers.new("s", "SMOOTH"); s.factor, s.iterations = 0.5, smooth_n
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = keep
    bake_mods(o)
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    return o


def limb(points, radii, seg=12):
    c = curve(points, 22)
    r = np.interp(np.linspace(0, len(radii) - 1, 22), np.arange(len(radii)), radii)
    return join(tube(c, r, seg), ball(*c[0], r[0], seg=seg, rows=8), ball(*c[-1], r[-1], seg=seg, rows=8))


def standing(sections, seg=26, power=2.3):
    """Тело по высоте: (z, полуширина x, полуглубина y, сдвиг x, сдвиг y)."""
    a = np.arange(seg) * TAU / seg
    k = 2 / power
    rings = []
    for z, w, d, x0, y0 in sections:
        rings.append(np.stack([x0 + w * np.sign(np.cos(a)) * abs(np.cos(a)) ** k, y0 + d * np.sign(np.sin(a)) * abs(np.sin(a)) ** k, np.full(seg, z)], 1))
    v = np.concatenate(rings)
    i, j = np.meshgrid(np.arange(len(rings) - 1), np.arange(seg), indexing="ij"); i, j = i.ravel(), j.ravel()
    f = np.stack([i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j], 1)
    ends = []
    for idx, flip in ((0, True), (len(rings) - 1, False)):
        ring = rings[idx]; tri = np.array([[seg, q, (q + 1) % seg] for q in range(seg)])
        ends.append((np.vstack([ring, ring.mean(0)]), tri[:, ::-1] if flip else tri))
    return join((v, f), *ends)


def hand(at, d, size=0.043):
    """Ладонь с пальцами: d — куда направлена."""
    d = np.asarray(d, float); d /= np.linalg.norm(d)
    side = np.cross(d, [0, 1.0, 0.2]); side /= np.linalg.norm(side)
    g = [ball(*(np.array(at) + d * 0.02), size * 0.8, size * 0.55, size * 0.95, 12, 8)]
    for k in range(4):
        s = (k - 1.5) / 1.5
        b = np.array(at) + d * 0.045 + side * s * 0.024
        g.append(tube([b, b + (d + side * s * 0.28) * 0.05], [0.0115, 0.0095], 8))
        g.append(ball(*(b + (d + side * s * 0.28) * 0.05), 0.0098, seg=8, rows=6))
    b = np.array(at) + d * 0.012 + side * -0.032
    g.append(tube([b, b + (d * 0.6 - side) * 0.036], [0.012, 0.0095], 8))
    return g


def head(m, girl=False):
    """Голова в своей системе: лицо смотрит в +y, центр в нуле, высота около 0.27."""
    p = []
    skin, lip, brow, blush = mat("skin", SKIN, 0.5, sss=0.25), mat("lip", "#c9545c" if girl else "#c56f62", 0.4), mat("brow", "#3a2119", 0.7), mat("blush", "#f0a08e", 0.7)
    A = lambda g, mm, name="face": p.append(obj(name, move(g, m), mm))
    # Лицо: шар, чуть вытянутый к подбородку, щёки.
    def face(u, v):
        a, b = u * TAU, (v - 0.5) * math.pi
        dx, dy, dz = np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)
        jaw = smooth(0.1, -0.95, dz)
        wide = 1 - (0.24 if girl else 0.17) * jaw
        chin = 0.012 * smooth(0.5, 1.0, dy) * smooth(-0.35, -0.8, dz)
        cheek = 0.006 * np.exp(-((np.abs(dx) - 0.55) ** 2 + (dz + 0.22) ** 2 + (dy - 0.75) ** 2) / 0.05)
        return 0.112 * dx * (wide + cheek * 8), (0.118 * dy + chin) * (1 - 0.06 * jaw), 0.132 * dz - 0.004
    A(sheet(face, 40, 28, wrap=True), skin, "skin")
    # Шея с кольцами по высоте: тень под подбородком мягкая, а не сплошная чернота.
    k = np.linspace(0, 1, 9)
    A(tube(np.stack([k * 0, -0.012 + 0.008 * k, -0.21 + 0.12 * k], 1), (0.052 if girl else 0.06) - 0.006 * k, 16), skin, "skin")
    on = lambda x, z: 0.118 * math.sqrt(max(0.0, 1 - (x / 0.112) ** 2 - ((z + 0.004) / 0.132) ** 2))
    for s in (-1, 1):
        # Закрытые от счастья глаза с ресницами.
        xs = np.linspace(0.024, 0.062, 7)
        arc = [(s * x, on(x, 0.012) + 0.003, 0.004 + 0.018 * math.sin((x - 0.024) / 0.038 * math.pi)) for x in xs]
        A(tube(arc, [0.0022, 0.0034, 0.0042, 0.0045, 0.0042, 0.0034, 0.0022], 6), brow)
        if girl:
            for k, x in enumerate((0.052, 0.061)):
                z = 0.004 + 0.018 * math.sin((x - 0.024) / 0.038 * math.pi)
                A(tube([(s * x, on(x, 0.012) + 0.004, z), (s * (x + 0.011), on(x, 0.012) + 0.006, z + 0.006 - 0.002 * k)], [0.0028, 0.0012], 5), brow)
        A(tube([(s * x, on(x, 0.05) + 0.002, 0.045 + 0.008 * math.sin((x - 0.02) / 0.05 * math.pi * 0.8)) for x in np.linspace(0.02, 0.068, 6)], [0.002, 0.0036, 0.0042, 0.004, 0.003, 0.0015] if not girl else [0.0014, 0.0024, 0.0028, 0.0026, 0.002, 0.001], 6), brow)
        A(ball(s * 0.064, on(0.064, -0.03) - 0.004, -0.03, 0.021, 0.008, 0.015, 12, 8), blush)
        A(ball(s * 0.113, -0.004, -0.004, 0.014, 0.022, 0.028, 10, 8), skin, "skin")
        if girl:
            A(ball(s * 0.119, 0.002, -0.042, 0.0085, seg=8, rows=6), mat("pearl", "#fff8ee", 0.15, 0, 1))
    A(ball(0, 0.119, -0.022, 0.0125, 0.013, 0.0115, 10, 8), skin, "skin")
    smile = [(x, on(x, -0.062) + 0.002, -0.066 + 14 * x * x) for x in np.linspace(-0.032, 0.032, 9)]
    A(tube(smile, [0.0018, 0.0035, 0.0045, 0.0052, 0.0055, 0.0052, 0.0045, 0.0035, 0.0018], 7), lip)
    return p


def groom():
    p = []
    suit, white = mat("suit", SUIT, 0.75, sheen=0.4), mat("shirt", WHITE, 0.7)
    gx, y = GX, Y
    lean = 0.0
    torso = standing([(0.60, 0.15, 0.12, gx, y + 0.02), (0.72, 0.155, 0.112, gx, y - 0.005), (0.90, 0.19, 0.122, gx, y - 0.015), (1.01, 0.208, 0.112, gx, y - 0.02), (1.075, 0.185, 0.088, gx, y - 0.02), (1.115, 0.10, 0.066, gx, y - 0.015)])
    left = limb([(gx - 0.185, y - 0.02, 1.04), (gx - 0.255, y + 0.10, 0.86), (gx - 0.22, y + 0.33, 0.86), (gx - 0.165, y + 0.545, 0.975)], [0.066, 0.058, 0.05, 0.038])
    # Правая рука лежит на плечах невесты.
    right = limb([(gx + 0.18, y - 0.03, 1.04), (gx + 0.32, y - 0.13, 0.99), (gx + 0.56, y - 0.16, 1.03), (gx + 0.80, y - 0.05, 1.02)], [0.066, 0.058, 0.052, 0.04])
    p.append(clay("suit", [torso, left, right], suit, 0.011, 5, 0.4))
    # Рубашка, лацканы, галстук-бабочка, бутоньерка.
    def bib(u, v):
        z = 0.80 + 0.33 * v
        w = 0.008 + 0.062 * v ** 1.1
        return gx + (u - 0.5) * 2 * w, y + 0.112 - 0.055 * smooth(0.55, 1.0, v) - 0.02 * (2 * u - 1) ** 2 + 0.004, z
    p.append(obj("shirt", sheet(bib, 9, 12, flip=False), white))
    for s in (-1, 1):
        def lapel(u, v):
            z = 0.79 + 0.31 * v
            w0 = 0.006 + 0.062 * v ** 1.1
            wide = 0.05 * np.sin(np.clip(v * 1.12, 0, 1) * math.pi * 0.86) + 0.004
            return gx + s * (w0 + u * wide), y + 0.121 - 0.058 * smooth(0.55, 1.0, v) - 0.03 * u + 0.012 * np.sin(u * math.pi), z
        p.append(obj("suit", sheet(lapel, 6, 14, flip=s < 0), mat("satin", "#151a28", 0.35)))
        p.append(obj("suit", move(ball(0, 0, 0, 0.034, 0.013, 0.022, 12, 8), place(gx + s * 0.032, y + 0.088, 1.115, 0, 1, s * 0.12)), mat("satin")))
    p.append(obj("suit", ball(gx, y + 0.095, 1.115, 0.012, 0.014, 0.014, 10, 8), mat("satin")))
    p.append(obj("shirt", tube([(gx + 0.066 * math.cos(a), y - 0.012 + 0.064 * math.sin(a), 1.125 + 0.006 * math.sin(a)) for a in np.linspace(0, TAU, 25)], 0.017, 8, False), white))
    p.append(clay("skin", hand((gx - 0.16, y + 0.575, 0.985), (0.35, 0.75, 0.45)), mat("skin", SKIN, 0.5, sss=0.25), 0.006, 3, 0.5))
    p.append(clay("skin", hand((gx + 0.83, y - 0.02, 1.0), (0.35, 0.75, -0.45)), mat("skin"), 0.006, 3, 0.5))
    p.append(obj("shirt", tube([(gx - 0.17, y + 0.53, 0.965), (gx - 0.162, y + 0.56, 0.982)], 0.037, 12), white))
    m = place(gx + 0.01, y + 0.002, 1.303, -0.30, 1.04, 0.05, 0.02)
    p += head(m)
    # Волосы: пробор и волна надо лбом.
    hair = mat("hair-he", "#2e1a12", 0.45)
    g = [move(ball(0, -0.022, 0.038, 0.118, 0.115, 0.108, 24, 16), m), move(ball(0, -0.055, -0.02, 0.107, 0.075, 0.098, 20, 14), m)]
    for t in np.linspace(-1, 1, 7):
        g.append(move(tube(curve([(0.05 + 0.02 * t, -0.03 + 0.025 * t, 0.142), (0.02 + 0.045 * t, 0.055, 0.152 - 0.012 * abs(t)), (-0.03 + 0.055 * t, 0.112 - 0.018 * t * t, 0.118 - 0.02 * abs(t))], 10), np.linspace(0.026, 0.017, 10), 8), m))
    for s in (-1, 1):
        g.append(move(ball(s * 0.104, 0.012, 0.03, 0.014, 0.03, 0.042, 10, 8), m))
    p.append(clay("hair", g, hair, 0.007, 3, 0.45))
    return p


def bride():
    p = []
    white, skin = mat("dress", WHITE, 0.6, sheen=0.5), mat("skin", SKIN, 0.5, sss=0.25)
    bx, y = BX, Y
    body = standing([(0.60, 0.16, 0.13, bx, y + 0.02), (0.72, 0.125, 0.10, bx, y), (0.86, 0.14, 0.115, bx, y), (0.945, 0.15, 0.118, bx, y), (0.985, 0.146, 0.098, bx, y - 0.004)])
    p.append(clay("dress", [body, ball(bx - 0.055, y + 0.075, 0.915, 0.062, 0.05, 0.055), ball(bx + 0.055, y + 0.075, 0.915, 0.062, 0.05, 0.055)], white, 0.011, 4, 0.4))
    neck = standing([(0.93, 0.140, 0.092, bx, y - 0.006), (1.0, 0.150, 0.084, bx, y - 0.008), (1.045, 0.135, 0.068, bx, y - 0.01), (1.085, 0.07, 0.054, bx, y - 0.008), (1.12, 0.046, 0.044, bx, y - 0.006)])
    left = limb([(bx - 0.14, y - 0.01, 1.015), (bx - 0.20, y + 0.09, 0.88), (bx - 0.10, y + 0.24, 0.90)], [0.043, 0.037, 0.026])
    p.append(clay("skin", [neck, left, *hand((bx - 0.075, y + 0.27, 0.905), (0.75, 0.6, 0.25))], skin, 0.009, 4, 0.4))
    # Пышные рукава и юбка облаком.
    for s in (-1, 1):
        p.append(obj("dress", ball(bx + s * 0.158, y + 0.0, 0.985, 0.062, 0.062, 0.052, 18, 12, 0.18, 5, s), white))
    q = np.random.default_rng(3)
    puffs = [ball(bx + q.uniform(-0.30, 0.17), y + q.uniform(0.02, 0.42), 0.66 + q.uniform(-0.02, 0.07), q.uniform(0.09, 0.14), seg=14, rows=9, rough=0.12, freq=4, seed=k) for k in range(16)]
    p.append(clay("dress", puffs, white, 0.016, 3, 0.35))
    # Жемчуг на шее.
    for a in np.linspace(-1.35, 1.35, 15):
        p.append(obj("pearl", ball(bx + 0.062 * math.sin(a), y - 0.004 + 0.072 * math.cos(a), 1.072 - 0.026 * math.cos(a) ** 2, 0.0078, seg=8, rows=6), mat("pearl", "#fff8ee", 0.15, 0, 1)))
    m = place(bx - 0.032, y + 0.006, 1.262, 0.30, 1.02, -0.13, 0.03)
    p += head(m, True)
    hair = mat("hair-she", "#5a2f1d", 0.42)
    g = [move(ball(0, -0.025, 0.034, 0.121, 0.118, 0.112, 24, 16), m), move(ball(0, -0.06, -0.012, 0.108, 0.07, 0.085, 20, 14), m), move(ball(0, -0.165, 0.045, 0.072, 0.066, 0.07, 18, 12, 0.10, 5), m)]
    for s in (-1, 1):
        # Пряди от пробора к пучку и завиток у щеки.
        for k in range(4):
            t = k / 3
            g.append(move(tube(curve([(s * 0.006, 0.098 - 0.05 * t, 0.103 + 0.034 * t), (s * (0.066 + 0.02 * t), 0.078 - 0.05 * t, 0.082 + 0.03 * t), (s * 0.114, 0.0 - 0.03 * t, 0.03 + 0.03 * t), (s * 0.07, -0.12, 0.03 + 0.02 * t)], 12), 0.02, 8), m))
        g.append(move(tube(curve([(s * 0.108, 0.03, 0.02), (s * 0.122, 0.035, -0.03), (s * 0.112, 0.045, -0.07), (s * 0.120, 0.045, -0.095)], 12), np.linspace(0.011, 0.005, 12), 7), m))
    p.append(clay("hair", g, hair, 0.007, 3, 0.45))
    return p, m


def waving():
    """Машущая рука отдельно: на сайте она качается. Возвращает части и плечо."""
    bx, y = BX, Y
    pivot = (bx + 0.145, y - 0.005, 1.015)
    arm = limb([pivot, (bx + 0.26, y + 0.01, 1.08), (bx + 0.30, y + 0.03, 1.32)], [0.043, 0.037, 0.026])
    return [clay("skin", [arm, *hand((bx + 0.302, y + 0.032, 1.345), (0.05, 0.05, 1.0))], mat("skin"), 0.009, 4, 0.45)], pivot


def crown_spots(m):
    """Цветы в волосах невесты: места и направления."""
    out = []
    for a in np.linspace(-1.9, 1.9, 13):
        q = np.array([0.118 * math.sin(a), -0.02 + 0.075 * math.cos(a), 0.108 + 0.022 * math.cos(a), 1.0])
        n = np.array([math.sin(a), 0.35 * math.cos(a), 0.9])
        out.append((*(m @ q)[:3], *(m[:3, :3] @ n)))
    return out
