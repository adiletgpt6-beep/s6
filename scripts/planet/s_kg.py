"""Кыргызстан, 17:00: Ала-Тоо, озеро, юрты, лошади."""
import land
from arch import *

RED, WHITE, BLUE, GOLDEN = "#c5283c", "#fdf6ea", "#2f6f9e", "#e0a63a"


def horns(w, h):
    """Узор «кочкор мүйүз» — бараньи рога: завиток из трубок в плоскости xz."""
    out = []
    for s in (-1, 1):
        a = np.linspace(-math.pi / 2, math.pi * 1.35, 12)
        r = np.linspace(0.26, 0.10, 12)
        out.append(np.stack([s * (0.26 + r * np.cos(a)) * w, 0 * a, (0.30 + r * np.sin(a)) * h], 1))
    return out


def yurt(p, x, y, turn, r=1.95, trim=RED, felt="#fbf4e6"):
    z = p.z(y, x) - 0.03
    m = place(x, y, z, turn)
    wool, red = tex("noise", felt, "#ffffff", 3.0, 0.12, 0.95), mat("felt" + trim, trim, 0.9)
    h = 1.42
    roof = [(r + 0.02, h), (r * 0.93, h + 0.22), (r * 0.72, h + 0.58), (r * 0.45, h + 0.92), (r * 0.25, h + 1.08)]
    p.solid(lathe([(r, -0.2), (r + 0.03, 0.4), (r + 0.03, h - 0.2), (r, h)], 36), wool, True, 1.0, m)
    p.solid(lathe(fine(roof, 0.3), 36, lambda a, hh: 1 + 0.006 * np.cos(a * 18)), wool, True, 1.0, m)
    # Тундук.
    p.solid(lathe([(r * 0.27, h + 1.05), (r * 0.27, h + 1.17), (r * 0.21, h + 1.2), (r * 0.20, h + 1.08)], 24), red, at=m)
    for a in (0, math.pi / 2, math.pi / 4, -math.pi / 4):
        c, s_ = math.cos(a), math.sin(a)
        p.solid(tube(curve([(-c * r * 0.23, -s_ * r * 0.23, h + 1.15), (0, 0, h + 1.33), (c * r * 0.23, s_ * r * 0.23, h + 1.15)], 8), 0.018, 5), red, True, 0.6, m)
    # Пояса с узором.
    for z0, z1, c in ((h - 0.10, h + 0.03, trim), (0.02, 0.10, trim), (h - 0.56, h - 0.53, trim), (h - 0.16, h - 0.13, GOLDEN)):
        p.solid(lathe([(r + 0.036, z0), (r + 0.05, z0 + 0.01), (r + 0.05, z1 - 0.01), (r + 0.036, z1)], 36), mat("felt" + c, c, 0.9), at=m)
    n = 14
    for k in range(n):
        a = (k + 0.5) * TAU / n
        if abs(math.remainder(a - math.pi / 2, TAU)) < 0.30:
            continue
        q = m @ place((r + 0.045) * math.cos(a), (r + 0.045) * math.sin(a), h - 0.52, a - math.pi / 2)
        for line in horns(0.42, 0.60):
            p.solid(tube(line, 0.019, 5), mat("felt" + (trim if k % 2 else BLUE), trim if k % 2 else BLUE, 0.9), True, 1.0, q)
        p.solid((np.array([(-0.05, 0.01, 0.02), (0.05, 0.01, 0.02), (0, 0.01, 0.30), (0, 0.03, 0.12)]) * [1.4, 1, 1], np.array([(0, 3, 2), (3, 1, 2), (0, 1, 3)])), mat("felt" + GOLDEN, GOLDEN, 0.9), at=q)
    # Треугольники по крыше.
    n = 12
    for k in range(n):
        a = (k + 0.5) * TAU / n
        rr = lambda t: (r + 0.035) * (1 - t) + (r * 0.74) * t
        pts = []
        for da, t in ((-0.17, 0.05), (0.17, 0.05), (0, 0.98)):
            pts.append((rr(t) * math.cos(a + da), rr(t) * math.sin(a + da), h + 0.03 + 0.585 * t + 0.02))
        p.solid((np.array(pts), np.array([[0, 1, 2]])), mat("felt" + trim), at=m, dense=1.0)
    # Верёвки и дверь.
    door = m @ place(0, r + 0.02, 0)
    p.solid(bar(-0.44, 0.44, -0.12, 0.05, -0.1, 1.32), mat("felt" + trim), at=door)
    p.solid(pane(0.70, 1.2), tex("wood", "#8a4a2a", "#b9713f", 7, 0.2), at=door @ place(0, 0.052, 0))
    for zz in (0.32, 0.86):
        for line in horns(0.5, 0.42):
            p.solid(tube(line, 0.018, 5), mat("felt" + GOLDEN), True, 1.0, door @ place(0, 0.07, zz - 0.1))
    p.solid(bar(-0.55, 0.55, 0.05, 1.5, -0.02, 0.035), mat("rug", "#a8233a", 0.95), at=door)
    for k in range(3):
        p.solid((np.array([(-0.2, 0, 0.04), (0, -0.2, 0.04), (0.2, 0, 0.04), (0, 0.2, 0.04)]), np.array([(0, 1, 2), (0, 2, 3)])), mat("felt" + (WHITE if k % 2 else GOLDEN), WHITE if k % 2 else GOLDEN, 0.9), at=door @ place(0, 0.38 + 0.42 * k, 0))


def tunduk_gate(p, y):
    """Ворота с большим тундуком."""
    x0 = p.road(y)
    wood, red = tex("wood", "#8c5a34", "#c08a55", 7, 0.3), mat("felt" + RED, RED, 0.9)
    for s in (-1, 1):
        x = x0 + s * 2.95; z = p.z(y, x)
        p.solid(lathe([(0.24, -0.3), (0.24, 0.35), (0.17, 0.42), (0.15, 3.55), (0.2, 3.62), (0.2, 3.8), (0.0, 3.95)], 14), wood, True, at=place(x, y, z))
        for h in (0.6, 1.2, 1.8, 2.4, 3.0):
            p.solid(lathe([(0.172, h), (0.182, h + 0.03), (0.182, h + 0.17), (0.172, h + 0.2)], 14), red if h in (0.6, 1.8, 3.0) else mat("felt" + GOLDEN, GOLDEN, 0.9), at=place(x, y, z))
        # Войлочные кисти.
        for k in range(4):
            xx = x0 + s * (0.85 + 0.5 * k)
            p.solid(lathe([(0.0, 0), (0.06, -0.06), (0.05, -0.16), (0.075, -0.2), (0.055, -0.62), (0, -0.60)], 9), mat("felt" + (RED, WHITE, BLUE, GOLDEN)[k], (RED, WHITE, BLUE, GOLDEN)[k], 0.95), True, at=place(xx, y, z + 3.42 + 0.07 * (3 - k)))
    z = p.z(y, x0)
    p.solid(tube(curve([(x0 - 3.25, y, z + 3.62), (x0 - 1.6, y, z + 3.80), (x0, y, z + 3.86), (x0 + 1.6, y, z + 3.80), (x0 + 3.25, y, z + 3.62)], 20), 0.115, 9), wood, True)
    c = z + 4.72
    a = np.linspace(0, TAU, 40)
    for r, t, mt in ((0.98, 0.10, red), (0.80, 0.045, mat("felt" + GOLDEN, GOLDEN, 0.9))):
        p.solid(tube(np.stack([x0 + r * np.cos(a), 0 * a + y, c + r * np.sin(a)], 1), t, 8, False), mt, True)
    for d in (-1, 0, 1):
        for sgn in (0, 1):
            pts = [(0.92 * math.cos(q), 0.92 * math.sin(q)) for q in ((0.0, math.pi) if sgn == 0 else (math.pi / 2, -math.pi / 2))]
            off_ = 0.21 * d
            if sgn == 0:
                h = math.sqrt(0.92**2 - off_**2); line = curve([(x0 - h, y, c + off_), (x0, y + 0.0, c + off_ * 1.9), (x0 + h, y, c + off_)], 12)
            else:
                h = math.sqrt(0.92**2 - off_**2); line = curve([(x0 + off_, y, c - h), (x0 + off_ * 1.9, y, c), (x0 + off_, y, c + h)], 12)
            p.solid(tube(line, 0.036, 6), red, True)


def build(p):
    tunduk_gate(p, 4.4)
    yurt(p, p.road(10.0) - 6.3, 10.0, -math.pi / 2 - 0.25, 1.95)
    yurt(p, p.road(28.5) + 6.4, 28.5, math.pi / 2 + 0.45, 2.0, BLUE)
    yurt(p, p.road(34.5) + 9.8, 34.0, math.pi / 2 + 0.3, 1.7)
    p.water(-20.5, -4.0, 8.6, 31.0, land.LAKE, 34, 40)
    horse(p, p.road(17) - 4.6, 17.0, 0.7, "#7a4526", "#2a1a12", 1.0, True, 1)
    horse(p, p.road(20) - 5.6, 20.4, -0.5, "#f4ece0", "#d9ccb8", 1.0, False, 2)
    horse(p, p.road(15) + 5.0, 15.2, 2.6, "#b06a34", "#f0d9ae", 1.0, False, 3)
    horse(p, p.road(20) + 6.6, 19.2, 1.4, "#54321f", "#1f1410", 0.95, True, 4)
    horse(p, p.road(18) + 6.0, 16.8, 2.2, "#c98d52", "#f3e2c0", 0.62, False, 5)
    rock = tex("stone", "#8d8a84", "#c3bfb6", 2.5, 0.5, 0.9, dist=0.05)
    for k in range(26):
        s = rng.choice([-1, 1]); y = rng.uniform(1, 37); x = p.road(y) + s * rng.uniform(4.5, 15); r = rng.uniform(0.14, 0.5)
        if p.z(y, x) > land.LAKE - 0.15:
            p.solid(ball(x, y, p.z(y, x) + r * 0.1, r, r * 0.8, r * 0.62, 9, 6, 0.28, 2.0, k * 3.1), rock, True, 0.6)
    n = 0
    while n < 62:
        s = rng.choice([-1, 1]); y, x = rng.uniform(0.5, 37.5), s * rng.uniform(8.5, 23.5)
        h = p.z(y, x)
        if 0.35 < h < 4.6 and abs(x - p.road(y)) > 6 and not (x < 0 and 7 < y < 32 and x > -17):
            p.plant("fir", y, x, rng.uniform(0.65, 1.15)); n += 1
    for s in (-1, 1):
        for k in range(420):
            y = rng.uniform(0, 38); x = p.road(y) + s * (2.65 + rng.exponential(2.9))
            if abs(x) > 23 or p.z(y, x) < land.LAKE + 0.06:
                continue
            p.plant(("tuft", "daisy", "tuft", "corn", "tuft", "poppy", "tulipy", "tuft")[k % 8], y, x, rng.uniform(0.95, 1.6))
