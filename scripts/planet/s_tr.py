"""Турция, 21:30: Каппадокия в сумерках — каменные трубы с окнами, мозаичные фонари над дорогой."""
from arch import *


def tuff():
    m = tex("strata", "#cf9c78", "#f7dfc2", 1.15, 0.35, 0.95, 4.0, 0.05, name="tuff"); m["tile"], m["step"] = 6, 1.7
    return m


def basalt():
    m = tex("strata", "#6f5448", "#a88672", 1.4, 0.4, 0.95, 4.0, 0.05, name="basalt"); m["tile"], m["step"] = 6, 1.3
    return m


class Chimney:
    """Каменная труба: знает, где её поверхность, чтобы вырезать окна."""

    def __init__(self, p, y, x, h, r, seed, turn=0.0, slim=1.0):
        self.p, self.y, self.x, self.h, self.seed = p, y, x, h, seed
        self.z = p.z(y, x) - 0.5
        self.pr = np.array(fine([(r * 1.34, 0), (r * 1.10, h * 0.10), (r * 0.93, h * 0.30), (r * 0.78 * slim, h * 0.55), (r * 0.60 * slim, h * 0.78), (r * 0.46 * slim, h * 0.90)], 0.42))
        self.m = place(x, y, self.z, turn)
        p.solid(lathe(self.pr, 26, self.bump), tuff(), True, 0.9, self.m)
        top = self.pr[-1]
        p.solid(ball(0.10 * r, 0.05 * r, top[1] + h * 0.045, r * 0.80, r * 0.74, h * 0.075, 18, 10, 0.32, 2.2, seed), basalt(), True, 0.9, self.m)
        p.solid(ball(0.04 * r, 0.02 * r, top[1] + h * 0.115, r * 0.42, r * 0.40, h * 0.055, 14, 8, 0.3, 2.0, seed + 5), basalt(), True, 0.9, self.m)

    def bump(self, a, z):
        c, s = np.cos(a), np.sin(a)
        return 1 + 0.20 * noise(c * 1.5 + self.seed, s * 1.5 - self.seed, z * 0.42) + 0.07 * noise(c * 4 + self.seed, s * 4, z * 1.4) + 0.05 * np.sin(z * 2.6 + self.seed)

    def at(self, a, z, out=0.0):
        """Точка поверхности под углом a на высоте z и матрица «лицом наружу»."""
        r = float(np.interp(z, self.pr[:, 1], self.pr[:, 0]) * self.bump(np.array(a), np.array(z)))
        return self.m @ place((r + out) * math.cos(a), (r + out) * math.sin(a), z, a - math.pi / 2)

    def hole(self, a, z, w=0.5, h=0.75, k=3.4, door=False, light=0.0):
        """Окно, вырезанное в скале."""
        p, q = self.p, self.at(a, z, -0.05)
        rim = mat("rim", "#f6e2c6", 0.95)
        p.solid(frame(w, h, 0.11 if not door else 0.14, 0.17, True), rim, at=q)
        p.solid(pane(w, h, True), WOOD("#7a4a2c", 0.5) if door else LIT(k), at=q @ place(0, 0.05, 0))
        if not door:
            p.solid(bar(-0.016, 0.016, 0.05, 0.08, 0, h - 0.02), WOOD("#7a4a2c", 0.5), at=q, dense=0.5); p.solid(bar(-w / 2, w / 2, 0.05, 0.08, h * 0.45 - 0.016, h * 0.45 + 0.016), WOOD("#7a4a2c", 0.5), at=q, dense=0.5)
        else:
            p.solid(pane(0.2, 0.26, True), LIT(4.0), at=q @ place(0, 0.06, h * 0.62))
        p.solid(bar(-w / 2 - 0.14, w / 2 + 0.14, 0, 0.24, -0.09, 0), rim, at=q)
        if light:
            e = (q @ np.array([0, 0.75, h * 0.4, 1]))[:3]; p.lamp(*e, light, (1, 0.62, 0.32), 0.2)
        c = (q @ np.array([0, 0.12, h * 0.5, 1]))[:3]; p.spark(*c, 0.9 * h)

    def doves(self, a, z):
        """Голубятня: ряд маленьких тёмных ниш."""
        for i in range(-2, 3):
            q = self.at(a + i * 0.16, z, 0.0)
            self.p.solid(pane(0.13, 0.19, True), mat("niche", "#4a2f28", 1.0), at=q @ place(0, 0.02, 0), dense=0.8)
            self.p.solid(frame(0.13, 0.19, 0.035, 0.05, True, 6), mat("rim"), at=q, dense=0.6)


COLORS = [("#ff5a5a", "#ff2a3a", (1.0, 0.16, 0.18)), ("#4fd0dc", "#1aa6b8", (0.10, 0.70, 0.85)), ("#ffc04a", "#ff9a1a", (1.0, 0.55, 0.16)), ("#c07bff", "#8a3cff", (0.55, 0.22, 1.0)), ("#7be08a", "#27b85a", (0.16, 0.80, 0.36)), ("#ff8ad0", "#ff3fa8", (1.0, 0.24, 0.62))]


def lamps_line(p, a, b, drop, n, first=0):
    """Мозаичные турецкие фонари на проводе."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.array([a + (b - a) * t - [0, 0, drop * 4 * t * (1 - t)] for t in np.linspace(0, 1, 4 * n + 1)])
    p.solid(tube(L, 0.014, 4), IRON(), dense=0.4)
    for i in range(n):
        q = L[4 * i + 2]
        c, g, l = COLORS[(i + first) % len(COLORS)]
        s = 1.15 + 0.35 * ((i * 7 + first) % 3) / 2
        lantern(p, q[0], q[1], q[2] - 0.35, c, g, 34, s, l, 0.35 / s, 1.7, 1.0, True)


def terrace(p, y, x, turn):
    """Терраса пещерного дома: арки, ковры, подушки."""
    z = p.z(y, x) - 0.1
    m = place(x, y, z, turn)
    st, rim = tuff(), mat("rim", "#f6e2c6", 0.95)
    arcade(p, m, 3, 1.55, 2.75, 0.56, 1.35, 2.15, 0.9, st, rim, LIT(1.6), n=7, over=st, sharp=0.12)
    p.solid(bar(-2.9, 2.9, -2.8, -0.9, 0, 3.0), st, at=m)
    p.solid(bar(-2.75, 2.75, -2.8, 0.12, 2.75, 2.92), rim, at=m)
    p.solid(bar(-2.9, 2.9, 0, 2.6, -1.4, 0.06), st, at=m)
    p.solid(patch((-2.2, 0.35, 0.075), (4.4, 0, 0), (0, 1.7, 0), 0.7), MOSAIC("red", 1.7), at=m, dense=1.3)
    for k in range(7):
        c = ("#d23b52", "#1f8f98", "#e8a53a", "#7b4aa6")[k % 4]
        p.solid(ball(-2.1 + 0.7 * k, 0.26, 0.26, 0.27, 0.11, 0.19, 10, 7), mat("cushion" + c, c, 0.95), True, 0.9, m)
    p.solid(lathe([(0, 0.07), (0.26, 0.07), (0.07, 0.14), (0.06, 0.34), (0.40, 0.39), (0.40, 0.43), (0, 0.43)], 18), mat("copper", "#c97b46", 0.3, 0.7), True, at=m @ place(0.2, 1.2))
    for a in (0.6, 2.4, 4.4):
        p.solid(lathe([(0.03, 0.43), (0.022, 0.48), (0.038, 0.54)], 8), mat("tea", "#c23a1c", 0.2), True, 1.4, m @ place(0.2 + 0.24 * math.cos(a), 1.2 + 0.24 * math.sin(a)))
    p.solid(patch((-2.75, 2.62, -0.95), (1.7, 0, 0), (0, 0, 1.05), 0.6), MOSAIC("blue", 1.05), at=m @ place(0, 0, 0, 0), dense=1.2)
    p.solid(patch((2.6, 2.62, -0.95), (-1.7, 0, 0), (0, 0, 1.05), 0.6), MOSAIC("red", 1.05), at=m, dense=1.2)
    p.solid(patch((-1.05, 2.62, -0.95), (-1.7, 0, 0), (0, 0, 1.05), 0.6), MOSAIC("blue", 1.05), at=m, dense=1.2)
    for i, xx in enumerate((-1.55, 0, 1.55)):
        q = (m @ np.array([xx, 0.35, 2.35, 1]))[:3]
        c, g, l = COLORS[i * 2]
        lantern(p, *q, c, g, 26, 1.0, l, 0.35, 1.6, 0.8, True)
    for s in (-1, 1):
        q = (m @ np.array([s * 2.45, 2.35, 0, 1]))[:3]
        p.solid(lathe([(0.10, 0), (0.24, 0.18), (0.26, 0.4), (0.15, 0.62), (0.18, 0.68), (0, 0.66)], 14), mat("clay", "#b9633d", 0.9), True, at=m @ place(s * 2.45, 2.3, 0.06))
        p.plant("rosebush", q[1], q[0], 0.55, None, z + 0.62)


def build(p):
    R = p.road
    list_ = [(5.0, R(5.0) + 7.2, 7.6, 1.75, 1.3, 1), (9.4, R(9.4) - 7.6, 9.4, 2.05, 4.2, 1), (14.6, R(14.6) + 6.4, 6.6, 1.5, 7.7, 1), (17.8, R(17.8) + 9.8, 10.2, 2.1, 9.1, 1), (22.4, R(22.4) - 7.2, 8.2, 1.8, 12.4, 1), (26.6, R(26.6) + 7.4, 8.8, 1.9, 15.8, 1), (31.4, R(31.4) - 6.8, 7.0, 1.6, 19.5, 1), (33.8, R(33.8) + 9.0, 7.8, 1.7, 23.0, 1)]
    for k, (y, x, h, r, seed, sl) in enumerate(list_):
        c = Chimney(p, y, x, h, r, seed, 0, sl)
        # К дороге и навстречу машине.
        face = math.atan2(-2.2, R(y) - x)
        c.hole(face, 0.55, 0.62, 1.35, door=True, light=22)
        c.hole(face + 0.75, h * 0.24, 0.46, 0.62, light=0); c.hole(face - 0.15, h * 0.42, 0.42, 0.58, light=12); c.hole(face + 0.55, h * 0.58, 0.34, 0.46)
        if k % 2 == 0:
            c.hole(face - 0.8, h * 0.30, 0.42, 0.56)
        c.doves(face + 0.1, h * 0.73)
    for y, x, h, r, seed in ((3.0, -15.5, 9.0, 2.2, 31.0), (15.5, -16.0, 11.5, 2.6, 34.0), (27.5, -15.0, 9.5, 2.2, 37.0), (11.0, 16.5, 11.0, 2.5, 41.0), (23.5, 17.5, 12.0, 2.7, 44.0), (32.5, 17.0, 9.5, 2.2, 47.0)):
        c = Chimney(p, y, x, h, r, seed)
        face = math.atan2(-6.0, R(y) - x)
        c.hole(face, h * 0.28, 0.55, 0.75); c.hole(face + 0.6, h * 0.46, 0.45, 0.6)
    terrace(p, 15.4, R(15.4) - 7.6, -math.pi / 2 - 0.25)
    # Фонари над дорогой.
    for k, (y, h) in enumerate(((2.6, 4.7), (7.4, 4.9), (12.4, 4.7), (18.6, 4.9), (24.4, 4.7), (29.4, 4.9), (34.6, 4.7))):
        x0 = R(y)
        for s in (-1, 1):
            z = p.z(y, x0 + s * 3.5)
            p.solid(tube([(x0 + s * 3.5, y, z - 0.3), (x0 + s * 3.42, y, h + 0.5)], [0.08, 0.055], 8), WOOD("#8a5a36", 0.5), True)
            p.live(ball(x0 + s * 3.42, y, h + 0.58, 0.10, seg=10, rows=7), GOLD())
        lamps_line(p, (x0 - 3.42, y, h + 0.45), (x0 + 3.42, y, h + 0.45), 0.42, 6, k)
    for s in (-1, 1):
        for y, d, k in ((1.5, 5.2, 0.85), (12.0, 5.0, 0.8), (20.6, 5.0, 0.85), (28.8, 5.0, 0.8), (35.0, 5.4, 0.85)):
            p.plant("cypress", y, R(y) + s * d, k)
        for k in range(150):
            y = rng.uniform(0, 36); x = R(y) + s * (2.75 + rng.exponential(2.1))
            if abs(x) < 23:
                p.plant(("steppe", "lavender", "poppy", "steppe", "tuft", "daisy")[k % 6], y, x, rng.uniform(0.9, 1.5))
        n = 0
        while n < 9:
            y = rng.uniform(0.5, 35.5); x = R(y) + s * rng.uniform(4.0, 6.0)
            if all(math.hypot(y - c[0], x - c[1]) > c[3] * 1.45 + 0.6 for c in list_) and not (s < 0 and 11.5 < y < 19.5):
                p.plant(("rosebush", "bush", "whitebush")[n % 3], y, x, rng.uniform(0.6, 0.9)); n += 1
    for k in range(20):
        s = rng.choice([-1, 1]); y = rng.uniform(1, 35); x = R(y) + s * rng.uniform(3.6, 12); r = rng.uniform(0.15, 0.6)
        p.solid(ball(x, y, p.z(y, x) + r * 0.1, r, r * 0.8, r * 0.62, 9, 6, 0.28, 2.0, k * 3.1), tuff(), True, 0.6)
