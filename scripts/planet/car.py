"""Свадебный кабриолет: +y — вперёд, колёса стоят на z = 0, единица — метр."""
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
from kit import *
from bl import *

PAINT, CREAM, CHROME = "#0d4a33", "#f1e2c4", "#e9ecef"
FRONT, REAR, TRACK, R = 1.28, -1.24, 0.76, 0.345

# y, низ, полуширина, высота борта, гребень крыла (z, x), ложбина (z, x), середина (z)
ROWS = np.array([
    (2.10, 0.40, 0.66, 0.54, 0.64, 0.56, 0.585, 0.38, 0.60),
    (2.06, 0.31, 0.82, 0.55, 0.77, 0.645, 0.655, 0.40, 0.675),
    (1.93, 0.27, 0.885, 0.57, 0.86, 0.675, 0.73, 0.42, 0.765),
    (1.62, 0.25, 0.915, 0.59, 0.90, 0.70, 0.80, 0.44, 0.855),
    (1.15, 0.24, 0.925, 0.61, 0.915, 0.735, 0.865, 0.47, 0.925),
    (0.70, 0.23, 0.928, 0.62, 0.925, 0.77, 0.905, 0.52, 0.965),
    (0.30, 0.23, 0.93, 0.62, 0.925, 0.80, 0.915, 0.60, 0.97),
    (-0.25, 0.23, 0.932, 0.62, 0.915, 0.82, 0.91, 0.62, 0.95),
    (-0.75, 0.23, 0.932, 0.62, 0.93, 0.83, 0.915, 0.64, 0.945),
    (-1.15, 0.24, 0.928, 0.62, 0.985, 0.845, 0.915, 0.67, 0.945),
    (-1.55, 0.26, 0.912, 0.62, 1.05, 0.855, 0.875, 0.70, 0.915),
    (-1.95, 0.29, 0.885, 0.61, 1.115, 0.848, 0.76, 0.71, 0.82),
    (-2.18, 0.33, 0.85, 0.59, 1.14, 0.832, 0.64, 0.70, 0.70),
    (-2.27, 0.40, 0.80, 0.56, 1.08, 0.80, 0.56, 0.66, 0.60),
])


def cage():
    y = np.array([2.10, 2.06, 1.93, 1.62, 1.3, 0.95, 0.6, 0.2, -0.25, -0.75, -1.1, -1.5, -1.85, -2.16, -2.27])
    order = np.argsort(ROWS[:, 0])
    p = {k: PchipInterpolator(ROWS[order, 0], ROWS[order, k])(y) for k in range(1, 9)}
    rings = []
    for i, yy in enumerate(y):
        zb, w, zw, hf, xf, hv, xv, hc = (p[k][i] for k in range(1, 9))
        sharp = float(smooth(-0.6, -1.7, yy))              # к хвосту крыло превращается в плавник
        side = [
            (0.0, zb), (0.38 * w, zb), (0.8 * w, zb), (0.965 * w, zb + min(0.05, 0.3 * (zw - zb))), (w, zb + min(0.16, 0.62 * (zw - zb))), (w * 1.0, zw),
            (w * 0.992, zw + (hf - zw) * 0.55), (xf + (w - xf) * (0.78 - 0.25 * sharp), hf - min(0.055, 0.3 * (hf - zw)) * (1 - 0.5 * sharp)),
            (xf + 0.012, hf + 0.012), (xf - 0.075 * (1 - 0.45 * sharp), hf - 0.004 - 0.05 * sharp),
            (xv + (xf - xv) * 0.33, hv + 0.012), (xv - 0.10, hv + (hc - hv) * 0.45), (0.21, hc - 0.012), (0.0, hc),
        ]
        ring = [(x, yy, z) for x, z in side] + [(-x, yy, z) for x, z in side[1:-1][::-1]]
        rings.append(ring)
    v = np.array(rings)
    n, m = v.shape[:2]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing="ij")
    i, j = i.ravel(), j.ravel()
    k = (j + 1) % m
    f = [np.stack([i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j], 1)]
    # Перед и зад закрыты стоячими полосами: точка низа соединена с точкой верха, поэтому плавники остаются плавниками.
    h = m // 2
    for r, flip in ((0, False), (n - 1, True)):
        q = []
        for a in range(6):
            quad = [r * m + a, r * m + a + 1, r * m + h - a - 1, r * m + h - a]
            q.append(quad if flip else quad[::-1])
            mirror = [r * m + (m - x) % m for x in (a, a + 1, h - a - 1, h - a)]
            q.append(mirror[::-1] if flip else mirror)
        f.append(np.array(q))
    return v.reshape(-1, 3), np.concatenate(f)


def round_slot(w, h, d, r, seg=8):
    """Брусок со скруглёнными углами вдоль y: выемка под решётку радиатора."""
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for a in np.linspace(a0, a0 + 90, seg):
            pts.append((cx + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))))
    pts = np.array(pts)
    n = len(pts)
    v = np.concatenate([np.stack([pts[:, 0], np.full(n, y), pts[:, 1]], 1) for y in (-d / 2, d / 2)])
    k = np.arange(n)
    f = np.stack([k, (k + 1) % n, (k + 1) % n + n, k + n], 1)
    caps = [np.array([[0, a + 1, a] for a in range(1, n - 1)]), np.array([[n, n + a, n + a + 1] for a in range(1, n - 1)])]
    return join((v, f), *((v, c) for c in caps))


def cylinder(r, d, seg=48):
    a = np.arange(seg) * TAU / seg
    v = np.concatenate([np.stack([np.full(seg, x), r * np.cos(a), r * np.sin(a)], 1) for x in (-d / 2, d / 2)] + [np.array([[-d / 2, 0, 0], [d / 2, 0, 0]])])
    k = np.arange(seg)
    return join((v, np.stack([k, (k + 1) % seg, (k + 1) % seg + seg, k + seg], 1)[:, ::-1]), (v, np.stack([np.full(seg, 2 * seg), (k + 1) % seg, k], 1)[:, ::-1]), (v, np.stack([np.full(seg, 2 * seg + 1), k + seg, (k + 1) % seg + seg], 1)[:, ::-1]))


def rim(points, r=0.02, seg=8, n=None, closed=False):
    return tube(curve(points, n or max(10, len(points) * 6)), r, seg)


def band(line, out, w, t):
    """Полоса молдинга на поверхности: out — наружу, w — ширина, t — толщина."""
    p = np.asarray(line, float)
    d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    n = np.broadcast_to(np.asarray(out, float), p.shape); n = n - d * (n * d).sum(1, keepdims=True); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    u = np.cross(n, d)
    prof = np.array([(-0.5, -0.4), (-0.42, 0.7), (-0.2, 1), (0.2, 1), (0.42, 0.7), (0.5, -0.4)])
    w = np.broadcast_to(np.asarray(w, float), (len(p),))
    v = (p[:, None] + prof[None, :, :1] * w[:, None, None] * u[:, None] + prof[None, :, 1:] * t * n[:, None]).reshape(-1, 3)
    k = len(prof)
    i, j = np.meshgrid(np.arange(len(p) - 1), np.arange(k - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
    return v, np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1], 1)


def body():
    """Кузов: сетка, сглаживание, вырезы под салон и колёса. Решётка лежит на целом носу: край выреза не рвётся при упрощении."""
    v, f = cage()
    whole = subsurf(obj("body", (v, f), mat("paint", PAINT, 0.28, 0.0, 1.0)), 3)
    bvh = tree(whole)
    b = whole.copy(); b.data = whole.data.copy(); bpy.context.scene.collection.objects.link(b)
    for y, r in ((FRONT, 0.405), (REAR, 0.395)):
        for s in (-1, 1):
            c = obj("arch", move(cylinder(r, 0.62), place(s * 0.86, y, R + 0.015)), mat("well", "#0b0d0c", 0.9))
            cut(b, c)
    # Салон: скруглённый вырез сверху.
    cab = obj("cabin", move(round_slot(1.33, 1.42, 1.2, 0.2, 10), place(0, -0.29, 1.12, 0, 1, 0, math.pi / 2)), mat("tub", CREAM, 0.55))
    cut(b, cab)
    normals_from(b, whole)
    whole.hide_render = True
    b.name = "shell"
    return b, bvh, whole


def shell_line(bvh, pts, direction, lift=0.004):
    return onto(bvh, pts, direction, lift)


def chrome_parts(bvh):
    p = []
    ch = mat("chrome", CHROME, 0.07, 1.0)
    A = lambda g, m=ch, smooth=True, name="trim": p.append(obj(name, g, m, smooth))
    for s in (-1, 1):
        # Фары: гнездо в цвет кузова, хромированный ободок, отражатель с лампочкой и стеклянный купол.
        m = place(s * 0.69, 2.128, 0.69, 0, 1, 0, -math.pi / 2)
        A(move(lathe([(0.105, -0.40), (0.142, -0.24), (0.154, -0.08), (0.152, 0.004)], 40), m), mat("paint"), name="nest")
        A(move(lathe([(0.151, -0.006), (0.163, 0.002), (0.168, 0.020), (0.163, 0.040), (0.151, 0.049), (0.139, 0.044), (0.133, 0.030)], 44), m))
        A(move(lathe([(0.134, 0.032), (0.120, 0.010), (0.092, -0.008), (0.052, -0.020), (0.0, -0.024)], 32), m), mat("dish", "#fff3da", 0.12, 0.85, 0.0, "#ffe6b0", 0.16), name="lens")
        A(move(ball(0, 0, 0, 0.024, 0.024, 0.030, 14, 10), m @ place(0, 0, 0.004)), mat("bulb", "#fff3d2", 0.2, 0.0, 0.0, "#ffdf9a", 1.2), name="lens")
        A(move(lathe([(0.135, 0.034), (0.122, 0.052), (0.094, 0.068), (0.052, 0.079), (0.0, 0.082)], 32), m), mat("glass", "#e4f3f1", 0.02, 0.0, 0.0, clear=1.0), name="glass")
        # Поворотники под фарами.
        A(ball(s * 0.70, 2.088, 0.452, 0.044, 0.026, 0.030, 18, 12), mat("amber", "#f2a33a", 0.12, 0, 1.0, "#ff9a2a", 0.25), name="lens")
        A(move(lathe([(0.050, -0.012), (0.056, 0.006), (0.048, 0.016)], 24), place(s * 0.70, 2.080, 0.452, 0, (1, 0.72, 1), 0, -math.pi / 2)))
        # Молдинг вдоль борта: от фары до плавника.
        line = [(s * 1.4, y, z) for y, z in ((1.78, 0.70), (1.3, 0.715), (0.7, 0.71), (0.1, 0.685), (-0.5, 0.65), (-0.95, 0.64), (-1.3, 0.70), (-1.75, 0.735), (-2.06, 0.745))]
        c = shell_line(bvh, curve(line, 60), (-s, 0, 0), 0.0)
        A(band(c, (s, 0, 0), np.interp(np.linspace(0, 1, 60), [0, 0.06, 0.5, 0.9, 1], [0.01, 0.034, 0.03, 0.036, 0.012]), 0.013))
        # Порог.
        c = shell_line(bvh, curve([(s * 1.4, 0.82, 0.285), (s * 1.4, 0, 0.28), (s * 1.4, -0.8, 0.285)], 24), (-s, 0, 0), 0.0)
        A(band(c, (s, 0, 0), 0.04, 0.012))
        # Ручка двери.
        c = shell_line(bvh, [(s * 1.4, -0.42, 0.775), (s * 1.4, -0.26, 0.775)], (-s, 0, 0), 0.0)
        A(rim([c[0], c[0] + [s * 0.028, 0.02, 0], (c[0] + c[1]) / 2 + [s * 0.034, 0, 0], c[1] + [s * 0.028, -0.02, 0], c[1]], 0.011, 8))
        # Кромка плавника.
        # Зеркало.
        base = near(bvh, [(s * 0.80, 0.56, 0.95)])[0]
        A(rim([base, base + [s * 0.035, 0.0, 0.07], base + [s * 0.055, -0.01, 0.135]], 0.011, 8))
        A(move(lathe([(0.0, -0.045), (0.035, -0.036), (0.058, -0.012), (0.064, 0.008), (0.06, 0.016)], 24), place(*(base + [s * 0.06, -0.01, 0.185]), 0, 1, 0, math.pi / 2)))
        A(move(lathe([(0.06, 0.014), (0.0, 0.016)], 24), place(*(base + [s * 0.06, -0.01, 0.185]), 0, 1, 0, math.pi / 2)), mat("mirror", "#cfe2ee", 0.02, 1.0))
    # Решётка радиатора: тёмный рот лежит на носу, над ним планки и двойная рамка.
    arc = lambda t, w, h: (w * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.42, 0.468 + h * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** 0.55)
    a, r = np.meshgrid(np.linspace(0, TAU, 49), np.linspace(0, 1, 5), indexing="ij"); gx, gz = arc(a, 0.545, 0.108); gx, gz = gx * r, 0.468 + (gz - 0.468) * r
    i, j = np.meshgrid(np.arange(48), np.arange(4), indexing="ij"); i, j = i.ravel(), j.ravel()
    A((onto(bvh, np.stack([gx, np.full_like(gx, 2.0), gz], -1).reshape(-1, 3), (0, -1, 0), 0.006), np.stack([i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j], 1)), mat("mouth", "#0d1311", 0.8), name="mouth")
    a = np.linspace(0, TAU, 65); x, z = arc(a, 0.555, 0.115); face = lambda x: 2.120 - 0.010 * (np.abs(x) / 0.55) ** 3
    A(tube(onto(bvh, np.stack([x, np.full_like(x, 2.0), z], 1), (0, -1, 0), 0.012), 0.018, 8, False))
    for z, w in ((0.398, 0.505), (0.433, 0.53), (0.468, 0.535), (0.503, 0.53), (0.538, 0.505)):
        x = np.linspace(-w, w, 17); A(tube(np.stack([x, face(x) - 0.002, np.full(17, z)], 1), 0.0088, 6))
    for x in np.linspace(-0.45, 0.45, 9):
        A(tube([(x, float(face(x)) - 0.010, z) for z in (0.366, 0.468, 0.570)], 0.0055, 5))
    # Бамперы: толстая дуга вокруг углов и два клыка.
    for sgn, y0, z0 in ((1, 2.2, 0.33), (-1, -2.31, 0.37)):
        path = curve([(-0.955, y0 - sgn * 0.52, z0 + 0.01), (-0.94, y0 - sgn * 0.25, z0), (-0.80, y0 - sgn * 0.07, z0), (-0.42, y0 - sgn * 0.012, z0), (0, y0, z0), (0.42, y0 - sgn * 0.012, z0), (0.80, y0 - sgn * 0.07, z0), (0.94, y0 - sgn * 0.25, z0), (0.955, y0 - sgn * 0.52, z0 + 0.01)], 72)
        t = np.gradient(path, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
        out = np.cross(t, [0, 0, 1.0]) * sgn
        prof = np.array([(math.cos(q) * (0.036 if math.cos(q) > 0 else 0.02) , math.sin(q) * 0.074) for q in np.linspace(0, TAU, 14, endpoint=False)])
        fade = np.interp(np.linspace(0, 1, 72), [0, 0.04, 0.96, 1], [0.25, 1, 1, 0.25])
        vv = (path[:, None] + out[:, None] * prof[None, :, :1] * fade[:, None, None] + np.array([0, 0, 1.0]) * prof[None, :, 1:] * fade[:, None, None]).reshape(-1, 3)
        k = len(prof); i, j = np.meshgrid(np.arange(71), np.arange(k), indexing="ij"); i, j = i.ravel(), j.ravel()
        ff = np.stack([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j], 1)
        A((vv, ff if sgn > 0 else ff[:, ::-1]))
        for s in (-1, 1):
            A(move(lathe([(0.0, -0.10), (0.03, -0.095), (0.05, -0.06), (0.056, 0.0), (0.05, 0.05), (0.034, 0.085), (0.0, 0.1)], 20), place(s * 0.40, y0 + sgn * 0.022, z0 + 0.03, 0, (1, 0.85, 1.12))))
    # Стрела по середине капота и фигурка.
    c = shell_line(bvh, curve([(0, 2.02, 2), (0, 1.75, 2), (0, 1.3, 2), (0, 0.72, 2)], 40), (0, 0, -1), 0.0)
    A(band(c, (0, 0, 1), np.interp(np.linspace(0, 1, 40), [0, 0.15, 1], [0.05, 0.028, 0.012]), 0.013))
    A(move(ball(0, 0, 0, 0.022, 0.12, 0.028, 14, 10), place(0, 1.90, float(c[5][2]) + 0.03, 0, 1, 0, -0.16)))
    # Рамка лобового стекла.
    zc = 0.955
    foot = [(-0.70, 0.40, zc - 0.03), (-0.66, 0.56, zc), (-0.40, 0.66, zc + 0.012), (0, 0.69, zc + 0.02), (0.40, 0.66, zc + 0.012), (0.66, 0.56, zc), (0.70, 0.40, zc - 0.03)]
    head = [(-0.665, 0.21, zc + 0.27), (-0.63, 0.32, zc + 0.335), (-0.38, 0.41, zc + 0.355), (0, 0.435, zc + 0.36), (0.38, 0.41, zc + 0.355), (0.63, 0.32, zc + 0.335), (0.665, 0.21, zc + 0.27)]
    lo, hi = curve(foot, 40), curve(head, 40)
    A(tube(lo, 0.019, 8)); A(tube(hi, 0.015, 8))
    for k in (0, -1):
        A(tube([lo[k], (lo[k] + hi[k]) / 2 + [0, 0.01, 0], hi[k]], 0.017, 8))
    t = np.linspace(0, 1, 7)[:, None, None]
    g = (lo[None] * (1 - t) + hi[None] * t).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(6), np.arange(39), indexing="ij"); i, j = i.ravel(), j.ravel()
    A((g, np.stack([i * 40 + j, i * 40 + j + 1, (i + 1) * 40 + j + 1, (i + 1) * 40 + j], 1)), mat("glass", "#e4f3f1", 0.02, 0.0, 0.0, clear=1.0), name="glass")
    # Дворники лежат у нижней кромки.
    for x0, x1 in ((-0.36, 0.06), (0.10, 0.5)):
        A(tube([(x0, 0.665, zc + 0.035), ((x0 + x1) / 2, 0.665, zc + 0.05), (x1, 0.63, zc + 0.06)], 0.007, 6))
    # Задние фонари в плавниках.
    for s in (-1, 1):
        A(ball(s * 0.80, -2.2, 0.90, 0.045, 0.05, 0.115, 16, 12), mat("ruby", "#c4161c", 0.08, 0, 1.0, "#ff2a1c", 0.4), name="lens")
        A(move(lathe([(0.058, 0), (0.064, 0.012), (0.058, 0.024), (0.05, 0.024)], 22), place(s * 0.80, -2.185, 0.90, 0, (1, 1.95, 1), 0, math.pi / 2)))
    return p


def wheel():
    """Ось вдоль x, снаружи +x."""
    p = []
    m = np.eye(4); m[:3, :3] = np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]])
    A = lambda prof, mm, seg=48, bump=None: p.append(obj("wheel", move(lathe(prof, seg, bump), m), mm))
    A([(0.235, -0.09), (0.30, -0.098), (0.332, -0.078), (R, -0.045), (R + 0.002, 0.0), (R, 0.045), (0.334, 0.076), (0.322, 0.088)], mat("rubber", "#1c1b1c", 0.75))
    A([(0.322, 0.088), (0.31, 0.096), (0.28, 0.100), (0.243, 0.094), (0.236, 0.085)], mat("whitewall", "#fbf5e8", 0.6))
    A([(0.238, 0.085), (0.236, 0.098), (0.222, 0.102), (0.212, 0.09), (0.205, 0.06)], mat("chrome"))
    A([(0.207, 0.062), (0.17, 0.052), (0.13, 0.066), (0.108, 0.078)], mat("disc", PAINT, 0.3, 0, 1.0))
    A([(0.112, 0.076), (0.108, 0.098), (0.085, 0.122), (0.05, 0.136), (0.0, 0.14)], mat("chrome"))
    for k in range(10):
        a = k * TAU / 10
        p.append(obj("wheel", move(ball(0.158, 0, 0.06, 0.014, 0.022, 0.012, 10, 6), m @ place(turn=a)), mat("chrome")))
    return p


def interior(bvh):
    p = []
    A = lambda g, m, smooth=True, name="inside": p.append(obj(name, g, m, smooth))
    cream, dark, ch, green = mat("cream", CREAM, 0.5, sheen=0.3), mat("seam", "#cdb68d", 0.6), mat("chrome"), mat("paint")
    # Диван: подушка и спинка из мягких валиков.
    def roll(x, w):
        """Один валик спинки и сиденья: дуга в плоскости yz, выпуклая поперёк."""
        path = curve([(-0.20, 0.52), (-0.22, 0.60), (-0.38, 0.645), (-0.62, 0.63), (-0.74, 0.66), (-0.80, 0.80), (-0.86, 0.98), (-0.92, 1.05), (-1.00, 1.04), (-1.03, 0.94)] and [(-0.20, 0.52, 0), (-0.22, 0.60, 0), (-0.38, 0.645, 0), (-0.62, 0.63, 0), (-0.74, 0.66, 0), (-0.80, 0.80, 0), (-0.86, 0.98, 0), (-0.92, 1.05, 0), (-1.00, 1.04, 0), (-1.03, 0.94, 0)], 30)[:, :2]
        d = np.gradient(path, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
        n = np.stack([d[:, 1], -d[:, 0]], 1)
        def fn(u, v):
            i = v * 29; k = np.clip(i.astype(int), 0, 28); f = i - k
            q = path[k] * (1 - f[..., None]) + path[k + 1] * f[..., None]
            nn = n[k] * (1 - f[..., None]) + n[k + 1] * f[..., None]
            puff = 0.028 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) - 0.012
            return x + (u - 0.5) * w, q[..., 0] + nn[..., 0] * puff, q[..., 1] + nn[..., 1] * puff
        return sheet(fn, 7, 30, flip=False)
    n = 11
    w = 1.30 / n
    for k in range(n):
        A(roll((k - (n - 1) / 2) * w, w), cream)
    A(rim([(-0.66, -1.03, 0.98), (-0.45, -1.045, 1.035), (0, -1.05, 1.045), (0.45, -1.045, 1.035), (0.66, -1.03, 0.98)], 0.022, 8), cream)
    # Пол и борта внутри.
    A(box(0, -0.29, 0.528, 1.36, 1.45, 0.02, 0.5), mat("carpet", "#5d3a33", 0.95))
    for s in (-1, 1):
        A(patch((s * 0.668, 0.42, 0.32), (0, -1.42, 0) if s > 0 else (0, 0, 0.61), (0, 0, 0.61) if s > 0 else (0, -1.42, 0), 0.2), cream)
        top = near(bvh, [(s * 0.70, y, 0.96) for y in np.linspace(0.42, -0.98, 14)], 0.008)
        top[:, 0] = s * 0.692
        A(tube(top, 0.030, 10), cream)
        A(rim([(s * 0.655, 0.02, 0.72), (s * 0.625, -0.06, 0.72), (s * 0.625, -0.22, 0.72), (s * 0.655, -0.30, 0.72)], 0.014, 8), ch)
    # Панель приборов.
    def dash(u, v):
        x = (u - 0.5) * 1.32
        a = v * math.pi * 0.98
        bow = 0.10 * (1 - (2 * u - 1) ** 2)
        return x, 0.40 + bow - 0.075 * np.sin(a) + 0.06 * (1 - np.cos(a)) * 0.2, 0.70 + 0.27 * (0.5 - 0.5 * np.cos(a)) ** 0.9
    A(sheet(dash, 28, 14, flip=True), green)
    A(tube([(x, 0.385 + 0.10 * (1 - (x / 0.66) ** 2), 0.965) for x in np.linspace(-0.65, 0.65, 24)], 0.03, 10), cream)
    for x, r in ((-0.44, 0.062), (-0.28, 0.062)):
        m = place(x, 0.375 + 0.085 * (1 - (x / 0.66) ** 2), 0.855, 0, 1, math.radians(0), 0) @ place(lean=math.pi / 2 - 0.1)
        A(move(lathe([(r + 0.008, -0.02), (r + 0.01, 0.012), (r, 0.018), (r - 0.004, 0.01)], 28), m), ch)
        A(move(lathe([(r - 0.002, 0.010), (0, 0.010)], 28), m), mat("dial", "#fff7e2", 0.4))
        A(move(tube([(0, 0, 0.013), (0.6 * r, 0.45 * r, 0.013)], 0.0025, 5), m), mat("needle", "#b3261e", 0.4))
    A(move(box(0.22, 0, 0, 0.26, 0.03, 0.085, 0.3, True), place(0, 0.415, 0.81)), ch)
    # Руль: слоновая кость и хром.
    a = np.linspace(0, TAU, 45)
    st = place(-0.33, 0.13, 0.93, 0, 1, 0, 1.02)
    A(move(tube(np.stack([0.178 * np.cos(a), 0.178 * np.sin(a), 0 * a], 1), 0.0125, 10, False), st), mat("ivory", "#fff3d6", 0.25, 0, 0.6))
    for t in (0, 2.4, -2.4):
        t += -math.pi / 2
        A(move(tube([(0.03 * math.cos(t), 0.03 * math.sin(t), -0.012), (0.17 * math.cos(t), 0.17 * math.sin(t), 0)], 0.008, 6), st), ch)
    A(move(tube(np.stack([0.105 * np.cos(a), 0.105 * np.sin(a), 0 * a - 0.004], 1), 0.005, 6, False), st), ch)
    A(move(lathe([(0.0, 0.022), (0.026, 0.018), (0.036, 0.0), (0.03, -0.03), (0.014, -0.05), (0.014, -0.32)], 20), st), ch)
    # Сложенная крыша за спинкой.
    for k, (r, y, z) in enumerate(((0.085, -1.12, 0.985), (0.07, -1.24, 0.985), (0.05, -1.12, 1.055))):
        q = curve([(-0.76, y + 0.18, z - 0.05), (-0.66, y + 0.03, z), (-0.35, y - 0.035, z + 0.02), (0, y - 0.05, z + 0.025), (0.35, y - 0.035, z + 0.02), (0.66, y + 0.03, z), (0.76, y + 0.18, z - 0.05)], 44)
        rr = r * (1 + 0.07 * np.sin(np.linspace(0, 40, 44) + k * 2))
        A(tube(q, rr, 12), mat("hood", "#e9d6b0", 0.8, sheen=0.3))
    return p




def garland(bvh):
    """Гирлянда на капоте, букет на багажнике и цветы на ручках: (вид, матрица)."""
    import flowers as fl
    q = np.random.default_rng(12)
    spots = []

    def strew(line, n, wide, main, leaves=2.2):
        c = curve(line, n)
        for i, pt in enumerate(c):
            t = i / (n - 1)
            hit = onto(bvh, [pt], (0, 0, -1), 0.0)[0]
            _, nn, _, _ = bvh.find_nearest(Vector(hit)); nn = np.array(nn)
            for _ in range(int(leaves)):
                a = q.uniform(0, TAU); side = np.array([math.cos(a), math.sin(a), 0.25 + q.uniform(0, 0.4)])
                m = fl.aim(nn + side * 0.9, q.uniform(0, TAU), q.uniform(0.085, 0.125), hit + nn * 0.02 + side * np.array([0.03, 0.03, 0.0]))
                spots.append(("leaf", m))
            kind = q.choice(["jasmine", "jasmine", "cream", "bud", "jasmine"])
            size = {"jasmine": 0.062, "cream": 0.075, "bud": 0.06}[kind] * q.uniform(0.9, 1.15)
            o = q.normal(0, wide, 2)
            spots.append((kind, fl.aim(nn + np.array([o[0] * 4, o[1] * 4, 0.2]), q.uniform(0, TAU), size, hit + nn * 0.05 + np.array([o[0], o[1], 0]))))
        for t, size, kind in main:
            pt = c[int(t * (n - 1))]
            hit = onto(bvh, [pt], (0, 0, -1), 0.0)[0]
            _, nn, _, _ = bvh.find_nearest(Vector(hit)); nn = np.array(nn)
            spots.append((kind, fl.aim(nn + np.array([0, 0.45, 0.1]), 0.4, size, hit + nn * 0.045)))

    strew([(-0.80, 0.92, 2), (-0.62, 1.22, 2), (-0.30, 1.50, 2), (0, 1.60, 2), (0.30, 1.50, 2), (0.62, 1.22, 2), (0.80, 0.92, 2)], 38, 0.035, [(0.5, 0.17, "peony"), (0.22, 0.115, "rose"), (0.78, 0.115, "rose"), (0.36, 0.09, "cream"), (0.64, 0.09, "cream")])
    strew([(-0.70, -1.36, 2), (-0.66, -1.75, 2), (-0.52, -2.08, 2), (0, -2.16, 2), (0.52, -2.08, 2), (0.66, -1.75, 2), (0.70, -1.36, 2)], 34, 0.025, [(0.5, 0.125, "peony"), (0.3, 0.10, "rose"), (0.7, 0.10, "rose"), (0.4, 0.085, "cream"), (0.6, 0.085, "rose"), (0.18, 0.08, "cream"), (0.82, 0.08, "rose")], 2)
    return spots


def bouquet():
    import flowers as fl, people
    q = np.random.default_rng(5)
    c = np.array([people.BX - 0.035, people.Y + 0.335, 0.965])
    spots = []
    for k in range(17):
        n = q.normal(0, 1, 3) * [1, 1, 0.7] + [0, 0.35, 0.95]; n /= np.linalg.norm(n)
        kind = ["rose", "cream", "jasmine", "bud"][k % 4] if k else "peony"
        spots.append((kind, fl.aim(n, q.uniform(0, TAU), {"peony": 0.09, "rose": 0.066, "cream": 0.062, "jasmine": 0.05, "bud": 0.052}[kind], c + n * [0.085, 0.085, 0.075])))
    for k in range(12):
        a = k * TAU / 12
        spots.append(("leaf", fl.aim((math.cos(a), math.sin(a), 0.25), q.uniform(0, TAU), 0.1, c + [0.05 * math.cos(a), 0.05 * math.sin(a), 0.0])))
    return spots


def crew():
    import people, flowers as fl
    p = people.groom()
    b, m = people.bride()
    p += b
    w, pivot = people.waving()
    q = np.random.default_rng(2)
    spots = [(q.choice(["jasmine", "bud", "jasmine", "cream"]), fl.aim(s[3:], q.uniform(0, TAU), 0.03, s[:3])) for s in people.crown_spots(m)]
    spots.append(("cream", fl.aim((-0.3, 1, 0.3), 0, 0.034, (people.GX - 0.105, people.Y + 0.125, 1.0))))
    return p, w, pivot, spots


def plant(spots):
    """Цветы для картинки: копии на своих местах."""
    import flowers as fl
    made = {}
    for kind in {k for k, _ in spots}:
        v, f, c = fl.leaf_geo() if kind == "leaf" else fl.flower(kind)
        made[kind] = obj("flower-" + kind, (v, f), mat("petals", attr=True, rough=0.65), True, c)
        made[kind].hide_render = True
    for kind, m in spots:
        o = bpy.data.objects.new(kind, made[kind].data)
        o.matrix_world = Matrix(m.tolist())
        bpy.context.scene.collection.objects.link(o)


def lines(bvh):
    """Швы кузова: двери, капот, багажник."""
    p, dark = [], mat("gap", "#04140e", 0.8)
    A = lambda pts, d, n=26: p.append(obj("gap", band(shell_line(bvh, curve(pts, n), d, 0.0), -np.asarray(d, float), 0.008, 0.0016), dark))
    for s in (-1, 1):
        A([(s * 1.4, 0.445, 0.865), (s * 1.4, 0.47, 0.75), (s * 1.4, 0.46, 0.5), (s * 1.4, 0.40, 0.33)], (-s, 0, 0))
        A([(s * 1.4, 0.40, 0.33), (s * 1.4, 0.0, 0.325), (s * 1.4, -0.52, 0.33)], (-s, 0, 0))
        A([(s * 1.4, -0.52, 0.33), (s * 1.4, -0.60, 0.5), (s * 1.4, -0.62, 0.75), (s * 1.4, -0.607, 0.865)], (-s, 0, 0))
        A([(s * 0.60, 0.74, 2), (s * 0.60, 1.2, 2), (s * 0.565, 1.7, 2), (s * 0.50, 1.98, 2)], (0, 0, -1))
        A([(s * 0.60, -1.34, 2), (s * 0.62, -1.7, 2), (s * 0.60, -2.05, 2), (s * 0.57, -2.2, 2)], (0, 0, -1))
    A([(-0.50, 1.98, 2), (-0.25, 2.035, 2), (0, 2.05, 2), (0.25, 2.035, 2), (0.50, 1.98, 2)], (0, 0, -1))
    A([(-0.60, -1.34, 2), (0, -1.36, 2), (0.60, -1.34, 2)], (0, 0, -1))
    return p


def luggage(bvh):
    """Хромовый багажник с чемоданами: молодые едут вокруг света."""
    p, ch = [], mat("chrome")
    A = lambda g, m, smooth=False, name="case": p.append(obj(name, g, m, smooth))
    top = lambda x, y: onto(bvh, [(x, y, 2)], (0, 0, -1), 0.0)[0]
    a, b = top(0, -1.40), top(0, -1.98)
    slope = math.atan2(a[2] - b[2], a[1] - b[1])
    m = place(0, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + 0.075, 0, 1, 0, slope)
    for y in (-0.24, 0.0, 0.24):
        A(move(tube([(-0.50, y, 0), (0.50, y, 0)], 0.011, 8), m), ch, True)
    for x in (-0.50, -0.17, 0.17, 0.50):
        A(move(tube([(x, -0.29, 0.0), (x, 0.29, 0.0)], 0.011, 8), m), ch, True)
        for y in (-0.27, 0.27):
            A(move(tube([(x, y, 0), (x, y, -0.09)], 0.011, 6), m), ch, True)

    def case(at, w, d, h, turn, leather, strap, stickers):
        k = m @ place(*at, turn)
        o = obj("case", move(box(0, 0, 0, w, d, h, 9, True), k), mat("leather" + leather, leather, 0.45, 0, 0.25), False)
        outward(o)
        p.append(bevel(o, min(w, d, h) * 0.16, 3))
        for x in (-w * 0.29, w * 0.29):
            A(move(box(x, 0, -0.002, 0.038, d + 0.012, h + 0.012, 9, True), k), mat("strap" + strap, strap, 0.5))
            A(move(box(x, d / 2 + 0.006, h * 0.52, 0.052, 0.012, 0.036, 9, True), k), mat("brass", "#d9a441", 0.2, 1.0))
            A(move(box(x, -d / 2 - 0.006, h * 0.52, 0.052, 0.012, 0.036, 9, True), k), mat("brass"))
        A(move(tube(curve([(-0.06, -d / 2, h * 0.62), (-0.05, -d / 2 - 0.035, h * 0.64), (0.05, -d / 2 - 0.035, h * 0.64), (0.06, -d / 2, h * 0.62)], 10), 0.009, 6), k), mat("strap" + strap), True)
        for sx, sz, r, c, side in stickers:
            q = k @ (place(sx * w, -d / 2 - 0.0035, sz * h, 0, 1, 0, math.pi / 2) if side else place(sx * w, (sz - 0.5) * d, h + 0.0035))
            for rr, cc, lift in ((r, "#fff6e4", 0), (r * 0.82, c, 0.0012), (r * 0.42, "#fff6e4", 0.0024)):
                A(move(lathe([(rr, lift), (0, lift + 0.0004)], 18), q), mat("sticker" + cc, cc, 0.5))

    case((0.02, 0.0, 0.016), 0.82, 0.48, 0.19, 0.0, "#8a4a2a", "#4c2413", [(-0.40, 0.55, 0.045, "#c8344a", 1), (0.02, 0.36, 0.05, "#2f7fb5", 1), (0.41, 0.6, 0.042, "#e2a33a", 1), (0.12, 0.72, 0.04, "#3f8f5b", 1)])
    case((-0.09, 0.02, 0.212), 0.56, 0.37, 0.155, 0.09, "#ead6ad", "#9c5a34", [(-0.05, 0.55, 0.045, "#d9566b", 1), (0.42, 0.5, 0.036, "#2f8f96", 1), (0.0, 0.5, 0.06, "#c8344a", 0)])
    # Шляпная коробка.
    k = m @ place(0.32, 0.03, 0.212)
    A(move(lathe([(0.0, 0), (0.115, 0), (0.115, 0.115), (0.122, 0.115), (0.122, 0.155), (0.118, 0.16), (0.0, 0.162)], 26), k), mat("hatbox", "#f1b8bd", 0.6), False)
    A(move(lathe([(0.1165, 0.045), (0.1175, 0.045), (0.1175, 0.075), (0.1165, 0.075)], 26), k), mat("band", "#c65b72", 0.5), True)
    return p


def trail():
    """Ленты с жестянками за бампером и номера. Банки подпрыгивают на сайте, здесь они лежат."""
    p = []
    q = np.random.default_rng(4)
    tins = ["#c9d2d8", "#d9a441", "#c8344a", "#c9d2d8", "#7fb0c4"]
    for k, x in enumerate((-0.46, -0.24, 0.0, 0.25, 0.47)):
        far = -2.62 - 0.27 * ((k * 2) % 5) / 2 - 0.12
        end = (x * 1.25 + q.normal(0, 0.03), far, 0.055)
        p.append(obj("string", tube(curve([(x, -2.27, 0.36), (x * 1.05, -2.40, 0.14), (x * 1.15, far + 0.24, 0.05), end], 14), 0.006, 5), mat("ribbon", "#fff3e6", 0.7)))
        m = place(end[0], end[1] - 0.06, 0.05, q.uniform(-0.8, 0.8), 1, math.pi / 2)
        p.append(obj("tin", move(lathe([(0, -0.062), (0.044, -0.062), (0.047, -0.058), (0.044, -0.05), (0.044, 0.05), (0.047, 0.058), (0.044, 0.062), (0.036, 0.062), (0.036, 0.05), (0, 0.05)], 16), m), mat("tin" + tins[k], tins[k], 0.22, 0.9)))
    return p


PLATES = {"front": place(0, 2.262, 0.30, math.pi, 1, 0, math.pi / 2), "back": place(0, -2.372, 0.52, 0, 1, 0, math.pi / 2)}


def plates():
    p = []
    for y, z, s in ((2.245, 0.30, 1), (-2.355, 0.52, -1)):
        p.append(obj("plate", box(0, y, z - 0.062, 0.46, 0.014, 0.124, 9, True), mat("chrome"), False))
    p.append(obj("plate", box(0, -2.31, 0.44, 0.10, 0.09, 0.05, 9, True), mat("chrome"), False))
    return p


def extras(bvh):
    interior(bvh); lines(bvh); luggage(bvh); trail(); plates()
    _, _, _, crown = crew()
    plant(garland(bvh) + bouquet() + crown)
