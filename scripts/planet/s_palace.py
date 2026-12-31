"""Дворец ночью: фонтан, столы под звёздами, розы и огни."""
from arch import *
import palace

WARM = (1, 0.66, 0.36)


def fountain(p, y, x=0.0):
    """Трёхъярусный фонтан; вода и струи — на сайте."""
    m = place(x, y, 0)
    st, tr, gold = MARBLE(), TRIM(), GOLD()
    p.solid(lathe([(2.75, -0.2), (2.75, 0.10), (2.62, 0.12), (2.55, 0.18), (2.50, 0.44), (2.62, 0.50), (2.66, 0.60), (2.50, 0.64), (2.36, 0.60), (2.34, 0.10)], 56, lambda a, z: 1 + 0.012 * np.cos(a * 16) * (0.15 < z < 0.46 if np.ndim(z) == 0 else (z > 0.15) & (z < 0.46))), st, True, 1.2, m)
    p.solid(lathe([(2.36, 0.10), (0, 0.10)], 40), tiled("poolmosaic", "#eeeeee", 10, 0.9), at=m)
    for k in range(16):
        a = k * TAU / 16
        p.solid(lathe([(0.0, 0.0), (0.05, 0.0), (0.09, 0.10), (0.05, 0.2), (0, 0.22)], 8), tr, True, 0.7, m @ place(2.58 * math.cos(a), 2.58 * math.sin(a), 0.62))
    p.solid(lathe([(0.62, 0.05), (0.60, 0.22), (0.36, 0.34), (0.28, 0.62), (0.34, 0.88), (0.24, 1.02), (0.55, 1.12), (1.08, 1.30), (1.18, 1.42), (1.14, 1.47), (1.05, 1.42), (0.0, 1.34)], 40, lambda a, z: 1 + 0.03 * np.cos(a * 12) * ((z > 1.05) & (z < 1.45))), st, True, 1.3, m)
    p.solid(lathe([(0.20, 1.34), (0.17, 1.62), (0.22, 1.84), (0.15, 1.92), (0.36, 2.00), (0.62, 2.12), (0.68, 2.20), (0.65, 2.24), (0.58, 2.20), (0, 2.16)], 34, lambda a, z: 1 + 0.03 * np.cos(a * 10) * ((z > 1.95) & (z < 2.22))), st, True, 1.3, m)
    p.solid(lathe([(0.11, 2.16), (0.09, 2.36), (0.13, 2.46), (0.05, 2.52)], 18), st, True, 1.1, m)
    # Два золотых лебедя складываются в сердце.
    for s in (-1, 1):
        q = m @ place(s * 0.17, 0, 2.52, 0 if s > 0 else math.pi, 0.42)
        p.live(sheet(lambda u, v: ((v - 0.42) * 0.9, 0.25 * np.sin(np.clip(v * 0.93 + 0.05, 0, 1) * math.pi) ** 0.7 * np.cos(u * TAU), 0.10 + 0.18 * np.sin(np.clip(v * 0.93 + 0.05, 0, 1) * math.pi) ** 0.8 * np.sin(u * TAU) + 0.28 * v**3), 16, 12, wrap=True, flip=True), gold, q)
        neck = curve([(-0.30, 0, 0.12), (-0.40, 0, 0.36), (-0.30, 0, 0.62), (-0.14, 0, 0.86), (-0.18, 0, 1.06), (-0.34, 0, 1.08), (-0.46, 0, 0.94)], 18)
        p.live(tube(neck, np.interp(np.linspace(0, 1, 18), [0, 0.3, 0.85, 1], [0.10, 0.065, 0.055, 0.03]), 9), gold, q)
    p.water(-2.36, 2.36, y - 2.36, y + 2.36, 0.46, 22, 22, 1.0)
    for k in range(10):
        a = (k + 0.5) * TAU / 10
        p.lamp(x + 1.75 * math.cos(a), y + 1.75 * math.sin(a), 0.34, 17, (0.55, 0.85, 1.0) if k % 2 else (1, 0.74, 0.45), 0.12)
        p.spark(x + 1.75 * math.cos(a), y + 1.75 * math.sin(a), 0.5, 0.8)
    for k in range(6):
        a = k * TAU / 6
        p.lamp(x + 0.8 * math.cos(a), y + 0.8 * math.sin(a), 1.62, 9, (1, 0.74, 0.45), 0.08)


def table(p, y, x):
    """Круглый стол: скатерть, букет, свечи, стулья."""
    m = place(x, y, p.z(y, x))
    white, gold = mat("cloth", "#fffaf2", 0.9), mat("paintgold", "#e2a640", 0.45, 0.2)
    p.solid(lathe([(0.98, 0.02), (0.90, 0.40), (0.86, 0.73), (0.83, 0.765), (0, 0.77)], 44, lambda a, z: 1 + 0.05 * np.sin(a * 15) * np.clip((0.7 - z) / 0.7, 0, 1)), white, True, 1.0, m)
    z = p.z(y, x) + 0.77
    p.solid(lathe([(0.10, 0.77), (0.04, 0.81), (0.03, 1.05), (0.13, 1.14), (0, 1.14)], 14), gold, True, 0.8, m)
    for k in range(7):
        a = k * TAU / 6; r = 0.15 if k < 6 else 0
        p.plant(("cluster0", "cluster1", "peony")[k % 3], y + r * math.sin(a), x + r * math.cos(a), 1.0, None, z + (0.36 if k < 6 else 0.46), tilt=0.5 * math.cos(a) * (k < 6), lean=-0.5 * math.sin(a) * (k < 6))
    for k in range(3):
        a = k * TAU / 3 + 0.5; e = (0.46 * math.cos(a), 0.46 * math.sin(a))
        p.solid(lathe([(0.06, 0.77), (0.02, 0.79), (0.02, 0.9), (0.03, 0.92), (0.022, 0.92), (0.022, 1.14), (0, 1.15)], 9), gold, True, 0.7, m @ place(*e))
        p.solid(ball(e[0], e[1], 1.185, 0.016, 0.016, 0.036, 7, 6), LIT(12.0), True, 0.6, m); p.spark(x + e[0], y + e[1], z + 0.42, 0.45)
    p.lamp(x, y, z + 0.62, 24, WARM, 0.2)
    for k in range(8):
        a = (k + 0.5) * TAU / 8
        q = m @ place(1.28 * math.cos(a), 1.28 * math.sin(a), 0, a + math.pi / 2)
        p.solid(bar(-0.20, 0.20, -0.20, 0.20, 0.43, 0.47), white, at=q, dense=0.7)
        for sx in (-1, 1):
            p.solid(tube([(sx * 0.18, -0.18, 0), (sx * 0.18, -0.18, 0.94)], 0.014, 4), gold, dense=0.4, at=q); p.solid(tube([(sx * 0.18, 0.18, 0), (sx * 0.18, 0.18, 0.44)], 0.014, 4), gold, dense=0.4, at=q)
        for h in (0.62, 0.78, 0.94):
            p.solid(tube([(-0.18, -0.18, h), (0.18, -0.18, h)], 0.012, 4), gold, dense=0.4, at=q)
        p.solid(lathe([(0.0, 0.775), (0.13, 0.775), (0.14, 0.79)], 12), mat("plate", "#ffffff", 0.3), True, 0.6, m @ place(0.62 * math.cos(a), 0.62 * math.sin(a)))
        p.solid(lathe([(0.03, 0.775), (0.006, 0.785), (0.006, 0.87), (0.03, 0.91), (0.028, 0.96)], 7), mat("crystal", "#f4faff", 0.15), True, 0.5, m @ place(0.48 * math.cos(a + 0.22), 0.48 * math.sin(a + 0.22)))


def build(p):
    palace.half(p, p.L, -1, True)
    fountain(p, 16.6)
    red = MOSAIC("red", 2.0)
    # Аллея к фонтану.
    for s in (-1, 1):
        for k in range(5):
            y = 0.8 + 2.0 * k
            p.plant("globe" if k % 2 else "cone", y, s * 3.5, 1.15 if k % 2 else 0.95, 0)
            bulbs(p, (s * 3.5, y, 1.5 if k % 2 == 0 else 1.45), (s * 3.5, y + 2.0, 1.5 if k % 2 else 1.45), 0.18, 6, 0.035, 0, 9.0)
            if k % 2 == 0:
                lamppost(p, s * 3.05, y + 1.0, 3.0, 40, glow=1.1, two=True, turn=0.0)
        for k in range(9):
            p.plant("hedge", 0.6 + k * 1.02, s * 4.6, 1.0, math.pi / 2)
        for k in range(26):
            a = math.pi * (0.10 + 0.80 * k / 25)
            y, x = 16.6 - 7.6 * math.cos(a), s * 7.6 * math.sin(a)
            p.plant(("rosebush", "whitebush", "rosebush", "lavender")[k % 4], y, x, (0.62, 0.58, 0.66, 1.6)[k % 4])
            if k % 6 == 3:
                lamppost(p, x * 1.09, 16.6 + (y - 16.6) * 1.09, 2.7, 38, glow=1.0)
        table(p, 9.2, s * 7.4); table(p, 13.2, s * 10.6); table(p, 5.0, s * 7.8)
        # Клумбы у фонтана.
        for k in range(30):
            a = TAU * (k + 0.5) / 60 - math.pi / 2
            r = 3.15 + 0.12 * (k % 2)
            p.plant(("cluster0", "cluster1", "ivy")[k % 3], 16.6 + r * math.sin(a), s * r * math.cos(a), 1.5, None, 0.02)
        for y, x, k in ((2.6, 11.5, 1.25), (9.0, 14.0, 1.3), (17.5, 13.5, 1.25), (22.5, 11.8, 1.1), (4.0, 17.5, 1.3), (14.0, 18.5, 1.3)):
            p.plant("cherry0" if k > 1.2 else "cherry1", y, s * x, k)
        for y in (20.8, 23.4):
            p.plant("cypress", y, s * 9.8, 0.95)
        # Огни от дворца к столбам.
        for (y, x), h in (((11.0, 6.0), 4.6), ((4.2, 5.4), 4.4)):
            p.solid(tube([(s * x, y, -0.2), (s * x, y, h)], [0.06, 0.045], 8), TRIM(), True, 0.7); p.live(ball(s * x, y, h + 0.08, 0.10, seg=10, rows=7), GOLD())
        bulbs(p, (s * 6.0, 11.0, 4.6), (s * 5.2, 24.6, 6.4), 1.3, 20, 0.05, 20, 8.0)
        bulbs(p, (s * 5.4, 4.2, 4.4), (s * 6.0, 11.0, 4.6), 0.7, 12, 0.05, 18, 8.0)
        for k in range(50):
            y = rng.uniform(0, 26); x = s * rng.uniform(5.2, 16)
            if math.hypot(y - 16.6, x) > 8.4 and all(math.hypot(y - a, x - s * b) > 1.9 for a, b in ((9.2, 7.4), (13.2, 10.6), (5.0, 7.8))):
                p.plant(("tuft", "daisy", "tuft", "pink")[k % 4], y, x, rng.uniform(0.9, 1.4))
    for k in range(4):
        y = 4.2 + 6.8 * (k % 2); bulbs(p, (-5.4 - 0.6 * (k % 2), y, 4.4 + 0.2 * (k % 2)), (5.4 + 0.6 * (k % 2), y, 4.4 + 0.2 * (k % 2)), 0.55, 18, 0.05, 16, 8.0) if k < 2 else None
    # Ковёр от фонтана к лестнице.
    p.solid(patch((-1.05, 19.9, 0.012), (2.1, 0, 0), (0, 0.75, 0), 0.6), red)
