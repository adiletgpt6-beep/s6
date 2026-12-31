"""Земля планеты: дорога, высоты, участки. s — метры вдоль дороги (0…C), x — вправо от экватора, z — вверх."""
import json, os
from scipy.interpolate import CubicSpline, PchipInterpolator
from kit import *

R = 64.0
C = TAU * R
MOODS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/deep/moods.json")))
FROM = {m["name"]: m["from"] for m in MOODS}
TO = {m["name"]: m["to"] for m in MOODS}
EDGE = 24.0            # до этого места земля подробная, дальше — шапки планеты
ROAD = 2.25            # половина ширины дороги

_kx = np.array([(0, 0), (12, 0), (24, 0), (31, 0.6), (41, 3.4), (56, -3.0), (68, -0.4), (76, 0), (100, 0), (124, 0), (131, 0.8), (141, 3.6), (155, -3.2), (166, -0.2), (174, 0), (186, 0), (197, 0), (206, 0.8), (216, 3.4), (230, -2.6), (243, 0), (258, 0), (270, 0), (279, -0.8), (289, -3.8), (302, 3.2), (312, 0.6), (320, 0), (336, 0), (344, 0.3), (353, 1.8), (364, -1.6), (374, 0), (390, 0), (C, 0)])
_kz = np.array([(0, 0), (72, 0), (78, 0.5), (88, 1.7), (100, 2.15), (112, 1.7), (122, 0.5), (128, 0), (174, 0), (180, 0.55), (186, 0.85), (192, 0.55), (198, 0), (C, 0)])
_X = CubicSpline(_kx[:, 0], _kx[:, 1], bc_type="periodic")
_Z = PchipInterpolator(_kz[:, 0], _kz[:, 1])


def X(s):
    return _X(np.mod(s, C))


def Z(s):
    return _Z(np.mod(s, C))


def off(s, x):
    """Насколько точка в стороне от оси дороги."""
    return np.asarray(x) - X(s)


def win(s, a, b, soft=6.0):
    """1 внутри участка, 0 снаружи; участок может перешагнуть через ноль."""
    s = np.mod(np.asarray(s, float) - (a + b) / 2 + C / 2, C) - C / 2
    h = (b - a) / 2
    return smooth(h + soft / 2, h - soft / 2, np.abs(s))


def gap(s, a):
    """Расстояние вдоль дороги с учётом круга."""
    return np.mod(np.asarray(s, float) - a + C / 2, C) - C / 2


def ring(s, x, n=2.0, o=3, seed=0.0):
    """Шум на сфере: без шва там, где дорога замыкается."""
    a, b = np.asarray(s, float) / R, np.asarray(x, float) / R
    c = np.cos(b)
    return fbm(np.sin(b) * R / n + seed, c * np.cos(a) * R / n + 40, c * np.sin(a) * R / n + 40, o)


def peak(s, x, s0, x0, h, r, seed=0.0, sharp=1.25, ridge=0.5):
    """Гора: конус с рёбрами."""
    ds, dx = np.mod(np.asarray(s, float) - s0 + C / 2, C) - C / 2, np.asarray(x, float) - x0
    d, a = np.hypot(ds, dx), np.arctan2(dx, ds)
    q = np.clip(1 - d / (r * (1 + 0.22 * noise(np.cos(a) * 1.6 + seed, np.sin(a) * 1.6, seed))), 0, 1)
    rough = 1 + ridge * (np.abs(noise(np.cos(a) * 3.2 + seed, np.sin(a) * 3.2, d / r * 2 + seed)) - 0.35) * smooth(0, 0.45, q) * smooth(1.05, 0.6, q)
    return h * q**sharp * rough


SEA, LAKE, CANAL, POND = -0.55, -0.30, -1.25, -0.28


def height(s, x):
    s, x = np.broadcast_arrays(np.asarray(s, float), np.asarray(x, float))
    d = np.abs(off(s, x))
    away, far = smooth(3.0, 10, d), smooth(9, 26, d)
    # Обычная земля: мягкие холмы.
    h = away * (0.30 + 0.45 * ring(s, x, 9)) + far * (1.5 + 3.4 * ring(s, x, 21, 3, 5)) + smooth(26, 70, np.abs(x)) * 2.0 * (ring(s, x, 26, 4, 9) + 0.3)
    flat = np.maximum(win(s, -16, 13, 8) * smooth(17, 11, np.abs(x)), np.maximum(win(s, 170, 203, 6) * smooth(20, 15, np.abs(x)), np.maximum(win(s, 246, 275, 7) * smooth(17, 11, np.abs(x)), win(s, 342, 390, 8) * smooth(14, 9, np.abs(x)))))
    h = h * (1 - flat)
    # Пруд с лебедями.
    pond = np.exp(-(((s - 56.5) / 4.0) ** 2 + ((x - 6.9) / 3.5) ** 2) ** 1.8)
    h = h * (1 - pond) - 0.95 * pond
    # Море под мостом.
    sea = win(s, 81, 119, 11)
    isle = np.maximum(peak(s, x, 105, -13.5, 2.9, 5.6, 2, 0.75, 0.25), peak(s, x, 92, 15.5, 2.5, 5.0, 7, 0.75, 0.25))
    h = h * (1 - sea) + sea * np.maximum(-1.9, -1.9 + isle * 1.25)
    # Ала-Тоо, озеро перед ним.
    k = win(s, 130, 166, 9)
    m = peak(s, x, 143, 24, 12.5, 14, 1) + peak(s, x, 155, 27, 10.5, 12, 3) + peak(s, x, 133, 29, 8.5, 11, 5) + peak(s, x, 150, -28, 13.5, 13, 8) + peak(s, x, 138, -29, 10, 12, 9) + peak(s, x, 163, -30, 8.5, 11, 4) + peak(s, x, 149, 41, 15, 18, 12) + peak(s, x, 146, -45, 16, 19, 13)
    lake = np.exp(-(((s - 147.5) / 7.2) ** 2 + ((x + 11.8) / 4.6) ** 2) ** 1.6)
    h = h * (1 - 0.55 * k) + k * (m - 1.5 * lake)
    # Канал в городе.
    h = np.where(win(s, 180, 192, 0.02) > 0.5, -2.6 * smooth(40, 30, np.abs(x)) + h * smooth(30, 40, np.abs(x)), h)
    # Степь ровнее, вдали курганы.
    k = win(s, 206, 240, 8)
    h = h * (1 - 0.55 * k) + k * (peak(s, x, 219, -19, 2.2, 6, 3, 0.8, 0.1) + peak(s, x, 232, 21, 2.0, 6, 6, 0.8, 0.1))
    # Каппадокия: слоистые холмы.
    k = win(s, 278, 312, 7)
    h = h + k * smooth(6, 20, d) * (2.0 + 2.6 * np.abs(ring(s, x, 7, 3, 15)))
    # У самой дороги земля ровно под ней.
    # Насыпь доходит до самого моста и заходит под его настил: щели между ними нет.
    dip = win(s, 82.5, 117.5, 3.6)
    road = Z(s) * (1 - dip) * (1 - win(s, 180, 192, 0.02))
    on = smooth(4.2, 2.4, d) * (1 - dip) * (1 - win(s, 180, 192, 0.02))
    return h * (1 - on) + road * on - 0.015


def grid_x(n):
    """Точки поперёк дороги: у дороги чаще."""
    t = np.linspace(-1, 1, n)
    return EDGE * (0.52 * t + 0.48 * t**3), t


def bend(p, s0):
    """Плоский участок → планета, координаты сайта (y вверх у s = 0)."""
    p = np.asarray(p, float)
    a, b, r = (p[..., 1] + s0) / R, p[..., 0] / R, R + p[..., 2]
    return np.stack([r * np.sin(b), r * np.cos(b) * np.cos(a), -r * np.cos(b) * np.sin(a)], -1)


def bend_n(n, p, s0):
    """Нормали тем же поворотом."""
    a, b = (p[..., 1] + s0) / R, p[..., 0] / R
    ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b)
    ex = np.stack([cb, -sb * ca, sb * sa], -1); ey = np.stack([0 * a, -sa, -ca], -1); ez = np.stack([sb, cb * ca, -cb * sa], -1)
    return n[..., :1] * ex + n[..., 1:2] * ey + n[..., 2:] * ez


# ————— краски земли —————
STONE, GRASS, SAND = "#dccaa8", "#7f9c45", "#ecd9ae"


def mixc(a, b, k):
    a, b = (lin(q) if isinstance(q, str) else np.asarray(q) for q in (a, b))
    k = np.asarray(k)[..., None]
    return a * (1 - k) + b * k


def paint(s, x):
    """Цвет земли без света, линейный."""
    d, h = np.abs(off(s, x)), height(s, x)
    n1, n2, n3 = ring(s, x, 5, 3, 3), ring(s, x, 1.1, 3, 8), ring(s, x, 0.32, 2, 21)
    c = mixc("#6c9040", "#a2b657", np.clip(0.45 + 0.8 * n1 + 0.4 * n2, 0, 1))
    c = c * (1 + 0.22 * n3)[..., None]
    in_ = lambda name, soft=8: win(s, FROM[name], TO[name], soft)
    lay = lambda c, k, col: c * (1 - k[..., None]) + (lin(col) if isinstance(col, str) else col) * k[..., None]
    # Пляж и дно.
    c = lay(c, smooth(0.9, 0.25, h) * win(s, 70, 130, 8), mixc("#f0dfb6", "#e3cd9d", np.clip(0.5 + n2, 0, 1)))
    c = lay(c, smooth(-0.05, -0.32, h) * win(s, 48, 65, 3), "#6f7f4e")
    # Горы: трава, скалы, снег.
    k = in_("kg")
    c = lay(c, k * smooth(2.2, 4.2, h + 1.2 * n1), mixc("#8d8a80", "#6d6f78", np.clip(0.5 + n2 * 1.5, 0, 1)))
    c = lay(c, k * smooth(4.6, 6.2, h + 1.6 * n2), "#ffffff")
    # Город: гранит.
    k = win(s, 171, 203, 5) * smooth(19, 16, np.abs(x))
    c = lay(c, k, mixc("#c9bba8", "#ddd2c0", np.clip(0.5 + n2, 0, 1)))
    # Степь золотистая.
    k = in_("kz")
    c = lay(c, k * 0.8, mixc("#93a047", "#cdbb66", np.clip(0.45 + n1 + 0.5 * n2, 0, 1)))
    # Площадь Регистана и пески.
    k = in_("uz", 7)
    c = lay(c, k, mixc("#e0c391", "#edd8ac", np.clip(0.5 + n1 + n2 * 0.5, 0, 1)))
    # Туф Каппадокии.
    k = in_("tr", 8)
    band = 0.5 + 0.5 * np.sin(h * 5.2 + 2.2 * n1)
    c = lay(c, k * smooth(2.8, 6.5, d), mixc("#dcae88", "#f0d4b4", np.clip(band * 0.8 + n2 * 0.4, 0, 1)))
    # Ночные лужайки темнее.
    k = np.maximum(in_("en"), np.maximum(in_("atelier"), in_("palace")))
    c = lay(c, k * 0.55, mixc("#4f7a3a", "#77994a", np.clip(0.5 + n1, 0, 1)))
    # Мостовая ателье и двор дворца.
    k = win(s, 345, 371, 5) * smooth(8.6, 7.4, np.abs(x))
    c = lay(c, k, mixc("#c9b496", "#dccaae", np.clip(0.5 + n2, 0, 1)))
    ds = np.mod(np.asarray(s, float) + C / 2, C) - C / 2
    k = np.maximum(smooth(10.4, 10.0, np.abs(x)) * smooth(12.2, 11.8, np.abs(ds + 1)), smooth(7.6, 7.2, np.hypot(ds + 13.5, x)))
    c = lay(c, k, mixc("#e4d5b8", "#efe3cb", np.clip(0.5 + n2, 0, 1)))
    # Дорога: светлый камень с потёртой кромкой.
    e = 0.16 * n2 + 0.05 * n3
    c = lay(c, smooth(ROAD + 0.62 + e, ROAD + 0.25 + e, d) * 0.55, "#a98f62")
    c = lay(c, smooth(ROAD + 0.10 + e * 0.5, ROAD - 0.02 + e * 0.5, d), mixc("#d9c39b", "#eadabb", np.clip(0.5 + 0.9 * n2 + 0.3 * n1, 0, 1)))
    return c
