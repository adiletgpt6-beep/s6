"""Дворец на двоих: одна половина смотрит в утро, другая — в ночь."""
from arch import *


def half(p, y0, sg, night):
    """y0 — где на участке середина дворца, sg — куда смотрит фасад (+1 вперёд, −1 назад)."""
    class Turned:
        """Тот же участок, но фасад всегда смотрит в +y."""
        m = place(0, y0, 0, 0 if sg > 0 else math.pi)

        def solid(self, geo, mt, smooth_=False, dense=1.0, at=None, **k):
            p.solid(geo, mt, smooth_, dense, self.m if at is None else self.m @ at, **k)

        def live(self, geo, mt, at=None, smooth_=True, colors=None):
            p.live(geo, mt, self.m if at is None else self.m @ at, smooth_, colors)

        def plant(self, kind, y, x, scale=1.0, turn=None, z=0.0, tint=(1, 1, 1), tilt=0.0, lean=0.0):
            q = self.m @ np.array([x, y, z, 1]); p.plant(kind, q[1], q[0], scale, turn, z, tint, tilt, lean)

        def lamp(self, x, y, z, power, **k):
            q = self.m @ np.array([x, y, z, 1]); p.lamp(q[0], q[1], z, power, **k)

        def z(self, y, x):
            return 0.0

    q = Turned()
    wall, trim, stone, gold = PLASTER("#f3dcc4"), TRIM(), brick("#ddccb0", "#e9dbc4", "#b9a686", 0.9, 0.36, 0.014, "any", 0.6), GOLD()
    roof = ROOF("#76a5a6", 1.8)
    H = 6.0
    q.solid(bar(-8.7, 8.7, 0, 5.5, 0, 0.85, False), stone)
    for s in (-1, 1):
        q.solid(bar(s * 3.4, s * 8.5, 0, 5.3, 0.85, H, False), wall)
        q.solid(cornice(min(s * 3.4, s * 8.5), max(s * 3.4, s * 8.5), 0, 5.3, H, 0.42), trim)
        q.solid(bar(min(s * 3.4, s * 8.56), max(s * 3.4, s * 8.56), 0, 5.38, 3.28, 3.46), trim)
        for k in range(3):
            x = s * (4.35 + 1.55 * k)
            window(q, x, 5.3, 1.25, 0.82, 1.72, night, True, None, lit=4.2)
            window(q, x, 5.3, 3.95, 0.78, 1.42, night, False, "tri" if k % 2 else "flat", lit=3.4)
        for x in (3.55, 5.1, 6.65, 8.35):
            q.solid(bar(s * x - 0.13, s * x + 0.13, 5.3, 5.42, 0.85, H), trim)
        balustrade(q, (min(s * 3.6, s * 8.5), 5.35), (max(s * 3.6, s * 8.5), 5.35), H + 0.42, 0.55)
        # Торец.
        for y in (1.6, 3.6):
            window(q, s * 8.5, y, 1.25, 0.82, 1.72, night, True, None, -s * math.pi / 2, dense=0.6)
            window(q, s * 8.5, y, 3.95, 0.78, 1.42, night, False, "flat", -s * math.pi / 2, dense=0.6)
        for x in (3.8, 6.1, 8.4):
            urn(q, s * x, 5.35, H + 0.97, 0.62, x > 6)
    # Крылья накрыты мансардой.
    for s in (-1, 1):
        a, b = min(s * 3.2, s * 8.2), max(s * 3.2, s * 8.2)
        v = np.array([(a, 0, H + 0.4), (b, 0, H + 0.4), (b, 4.9, H + 0.4), (a, 4.9, H + 0.4), (a, 0, H + 1.75), (b - (0.9 if s > 0 else 0), 0, H + 1.75), (b - (0.9 if s > 0 else 0), 3.3, H + 1.75), (a + (0.9 if s < 0 else 0), 3.3, H + 1.75)])
        if s < 0:
            v[4, 0] += 0.9
        q.solid((v, np.array([(1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])), roof)
    # Середина: портик с колоннами и фронтоном.
    q.solid(bar(-3.5, 3.5, 0, 6.1, 0, 0.85, False), stone)
    q.solid(bar(-3.4, 3.4, 0, 6.0, 0.85, 6.7, False), wall)
    q.solid(bar(-3.55, 3.55, 6.0, 7.35, 0, 0.85, False), stone)
    for x in (-3.1, -1.95, 1.95, 3.1):
        q.solid(column(x, 6.95, 0.85, 5.05, 0.21), trim, True)
    q.solid(cornice(-3.4, 3.4, 5.9, 7.1, 5.9, 0.62, 0.22), trim)
    q.solid(triangle(-3.75, 3.75, 5.6, 7.4, 6.52, 1.35), trim)
    q.solid(triangle(-2.95, 2.95, 7.4, 7.42, 6.66, 0.98), mat("tympanum", "#f0c9b4", 0.8))
    q.live(move(lathe([(0.0, 0.05), (0.2, 0.045), (0.26, 0.02), (0.28, 0)], 28), place(0, 7.43, 7.05, 0, 1, 0, -math.pi / 2)), gold)
    for s in (-1, 1):
        a = np.linspace(0, TAU, 26)
        q.live(tube(np.stack([s * 0.2 + 0.26 * np.cos(a), np.full(26, 7.5), 7.05 + 0.26 * np.sin(a)], 1), 0.03, 6, False), gold)
    # Двери и окна портика.
    window(q, 0, 6.0, 0.86, 1.5, 3.1, night, True, None, bars=(2, 4), sill=False, t=0.16, lit=6.0)
    for x in (-2.52, 2.52):
        window(q, x, 6.0, 1.25, 0.62, 2.1, night, True, None, lit=4.0)
        window(q, x, 6.0, 4.05, 0.6, 1.25, night, False, "flat", lit=3.2)
    window(q, 0, 6.0, 4.35, 0.9, 1.25, night, True, None, lit=4.0)
    # Барабан и купол со стеклянными рёбрами.
    q.solid(bar(-3.1, 3.1, 0, 4.6, 6.7, 7.5, False), trim)
    q.solid(dome([(2.75, 7.5), (2.75, 7.7), (2.6, 7.72), (2.6, 8.95), (2.72, 9.0), (2.95, 9.12), (2.95, 9.24), (2.6, 9.28)], 30, 0, 0, 0, math.pi), trim)
    for k in range(7):
        a = math.pi * (k + 0.5) / 7
        window(q, 2.6 * math.cos(a), 2.6 * math.sin(a), 7.82, 0.62, 1.05, night, True, None, a - math.pi / 2, sill=False, bars=(2, 3), t=0.07, lit=4.0)
    t = np.linspace(0, math.pi / 2, 12)
    shape = np.stack([2.58 * np.cos(t) ** 0.92, 9.28 + 2.75 * np.sin(t)], 1); shape[-1, 0] = 0.3
    q.solid(dome(shape, 48, 24, 0.035, 0, math.pi), tex("noise", "#5f8f93", "#86b3b0", 2.0, 0.05, 0.5) if not night else tex("noise", "#4d7f8a", "#7fb0b4", 2.0, 0.05, 0.5), True)
    for k in range(9):
        a = math.pi * k / 8
        q.live(tube(np.stack([(shape[:, 0] + 0.035) * math.cos(a), (shape[:, 0] + 0.035) * math.sin(a) + (0.02 if k in (0, 8) else 0), shape[:, 1]], 1), 0.035, 5, False), gold)
    q.solid(dome([(0.46, 11.95), (0.46, 12.05), (0.36, 12.08), (0.36, 12.62), (0.5, 12.68), (0.5, 12.76)], 14, 0, 0, 0, math.pi), LIT(6.0) if night else trim)
    q.live(dome([(0.48, 12.76), (0.4, 12.95), (0.18, 13.12), (0.06, 13.25), (0.05, 13.4), (0.12, 13.5), (0.05, 13.62), (0.015, 14.1)], 14, 0, 0, 0, math.pi), gold)
    # Лестница, перила, розы.
    steps(-2.4, 2.4, 7.35, 9.6, 0.85, 6, MARBLE(), q, 0.9)
    for s in (-1, 1):
        q.solid(bar(min(s * 2.55, s * 3.5), max(s * 2.55, s * 3.5), 7.35, 8.0, 0, 1.0, False), stone)
        urn(q, s * 3.05, 7.68, 1.0, 1.05)
        rail = curve([(s * 2.62, 7.9, 1.35), (s * 2.95, 8.7, 0.95), (s * 3.35, 9.7, 0.55)], 12)
        for i in range(9):
            t_ = i / 8
            c = curve(rail, 9)[i]
            q.solid(lathe([(0.05, 0), (0.035, 0.1), (0.06, 0.24), (0.03, 0.4), (0.05, 0.5)], 7), trim, True, 0.8, place(c[0], c[1], c[2] - 0.55))
        q.solid(tube(rail, 0.065, 8), trim, True)
        for i in range(12):
            c = curve(rail, 12)[i]
            q.plant(("cluster0", "cluster1", "ivy")[i % 3], c[1] + rng.normal(0, 0.03), c[0] + rng.normal(0, 0.04), 0.95, None, c[2] + 0.07 - 0.12 * abs(math.sin(i * 1.3)))
        q.solid(bar(s * 3.45 - 0.3, s * 3.45 + 0.3, 9.55, 10.15, 0, 0.72, False), stone)
        urn(q, s * 3.45, 9.85, 0.72, 0.95)
    garland_line(q, (-3.1, 7.2, 5.75), (-1.95, 7.2, 5.75), 0.42, ("cluster0", "ivy", "cluster1"), 0.2, 0.75)
    garland_line(q, (-1.95, 7.2, 5.75), (1.95, 7.2, 5.75), 0.7, ("cluster0", "ivy", "cluster1"), 0.2, 0.8)
    garland_line(q, (1.95, 7.2, 5.75), (3.1, 7.2, 5.75), 0.42, ("cluster0", "ivy", "cluster1"), 0.2, 0.75)
    if night:
        for x in (-4.35, -5.9, -7.45, 4.35, 5.9, 7.45):
            q.lamp(x, 5.9, 1.0, 26, color=(1, 0.66, 0.36), radius=0.3)
        for x in (-2.5, 0, 2.5):
            q.lamp(x, 6.55, 5.2, 42, color=(1, 0.70, 0.42), radius=0.3)
        for x in (-3.0, 3.0):
            q.lamp(x, 8.1, 0.4, 40, color=(1, 0.62, 0.34), radius=0.3)
        q.lamp(0, 5.0, 8.3, 55, color=(1, 0.74, 0.5), radius=0.6)
    return q
