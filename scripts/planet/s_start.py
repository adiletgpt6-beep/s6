"""Утро: парадный двор, цветочные ворота, сакуры у дороги."""
from arch import *
import palace


def gate(p, y):
    """Арка из пионов и глицинии над каменными столбами."""
    stone, iron = brick("#e4d5b9", "#efe4cf", "#c0ad8a", 0.5, 0.22, 0.012, "any", 0.6), IRON()
    for s in (-1, 1):
        x = s * 2.95
        p.solid(bar(x - 0.36, x + 0.36, y - 0.36, y + 0.36, -0.2, 0.32, False), stone)
        p.solid(bar(x - 0.29, x + 0.29, y - 0.29, y + 0.29, 0.32, 2.75, False), stone)
        p.solid(cornice(x - 0.29, x + 0.29, y - 0.29, y + 0.29, 2.75, 0.26, 0.13), TRIM())
        # Фонарь на столбе.
        p.solid(lathe([(0.05, 0), (0.05, 0.12), (0.13, 0.16), (0.16, 0.42), (0.12, 0.46)], 8), mat("lampday", "#fff3d6", 0.3, glow="#ffd89a", power=0.25), True, at=place(x, y, 3.01))
        p.solid(lathe([(0.2, 0.46), (0.14, 0.52), (0.05, 0.64), (0.02, 0.66), (0.03, 0.72), (0, 0.77)], 8), iron, True, at=place(x, y, 3.01))
        # Створка открыта внутрь.
        m = place(s * 2.64, y + 0.1, 0.12, math.pi / 2 - s * 0.16)
        for k in range(9):
            h = 1.75 + 0.55 * (k / 8 if s < 0 else k / 8) ** 1.5
            p.solid(tube([(k * 0.245, 0, 0), (k * 0.245, 0, h)], 0.017, 5), iron, True, 0.6, m)
            p.live(move(lathe([(0.0, 0), (0.028, 0.02), (0.0, 0.11)], 6), m @ place(k * 0.245, 0, h)), GOLD())
        for z in (0.12, 0.95, 1.6):
            p.solid(tube([(0, 0, z), (1.96, 0, z)], 0.02, 5), iron, True, 0.6, m)
        for k in range(4):
            a = np.linspace(0, TAU, 14)
            p.solid(tube(np.stack([0.245 + k * 0.49 + 0.2 * np.cos(a), 0 * a, 1.28 + 0.2 * np.sin(a)], 1), 0.012, 4, False), iron, True, 0.6, m)
        # Стенка с цветами в стороны.
        p.solid(bar(min(x + s * 0.3, x + s * 4.6), max(x + s * 0.3, x + s * 4.6), y - 0.16, y + 0.16, -0.3, 1.0, False), stone)
        p.solid(bar(min(x + s * 0.3, x + s * 4.7), max(x + s * 0.3, x + s * 4.7), y - 0.24, y + 0.24, 1.0, 1.14), TRIM())
        for k in range(16):
            p.plant(("ivy", "cluster0", "ivy", "cluster1")[k % 4], y + rng.normal(0, 0.14), x + s * (0.5 + k * 0.27), rng.uniform(1.0, 1.4), None, 1.15 + rng.uniform(-0.1, 0.1))
    # Арка: сначала зелень, поверх неё розы и пионы.
    def spot(kind, t, lift, size, side):
        a = math.pi * t
        r = 1.0 + lift
        q = np.array([-2.95 * math.cos(a) * r, y + side * 0.37, 2.9 + 1.95 * math.sin(a) * r])
        out = np.array([-math.cos(a), side * 1.3, math.sin(a) + 0.15]); out /= np.linalg.norm(out)
        p.plant(kind, q[1], q[0], size, None, q[2], tilt=math.atan2(out[0], out[2]), lean=-math.asin(out[1]))

    for k in range(70):
        spot("ivy", k / 69, rng.normal(0.0, 0.03), rng.uniform(1.1, 1.45), rng.uniform(-1, 1) * 0.5)
    for k in range(150):
        spot(("cluster0", "cluster1", "cluster0")[k % 3], (k + rng.uniform(-0.4, 0.4)) / 149 if 0 < k < 149 else k / 149, rng.uniform(0.02, 0.10), rng.uniform(1.15, 1.75), rng.choice([-1, -0.6, 0, 0.6, 1]))
    for k in range(17):
        for side in (-1, 1):
            spot("peony", (k + 0.5 + rng.uniform(-0.3, 0.3)) / 17, rng.uniform(0.03, 0.09), rng.uniform(1.3, 1.9), side * 1.1)
    for k in range(34):
        a = math.pi * (0.06 + 0.88 * k / 33)
        p.plant("wisteria", y + rng.normal(0, 0.18), -2.8 * math.cos(a), rng.uniform(0.75, 1.25), None, 2.75 + 1.85 * math.sin(a))
    for s in (-1, 1):
        for k in range(44):
            face, zz = rng.integers(0, 3), rng.uniform(0.0, 2.75)
            dx, dy, ti, le = ((-s * 0.31, rng.uniform(-0.3, 0.3), -s * 1.4, 0), (rng.uniform(-0.3, 0.3), 0.31, 0, -1.4), (rng.uniform(-0.3, 0.3), -0.31, 0, 1.4))[face]
            if rng.random() < 0.35 + 0.25 * zz:
                p.plant(("ivy", "cluster0", "cluster1", "cluster0")[k % 4], y + dy, s * 2.95 + dx, rng.uniform(0.9, 1.4), None, zz, tilt=ti, lean=le)


def build(p):
    palace.half(p, 0, 1, False)
    gate(p, 24.0)
    # Двор: клумбы, стриженые кусты, живая изгородь.
    for s in (-1, 1):
        for k in range(5):
            y = 12.6 + k * 2.1
            p.plant("globe" if k % 2 else "cone", y, s * 3.6, 1.05 if k % 2 else 0.9, 0)
        for k in range(9):
            p.plant("hedge", 12.3 + k * 1.02, s * 4.7, 1.0, math.pi / 2)
        for y in (13.4, 17.6, 21.6):
            lamppost(p, s * 2.95, y, 2.5)
        for k in range(70):
            y, x = rng.uniform(12.2, 21.8), s * rng.uniform(3.2, 4.35)
            p.plant(("pink", "daisy", "rose", "lavender")[k % 4], y, x, rng.uniform(0.9, 1.3))
        # Сакуры вдоль дороги и за воротами.
        for y, x, k in ((14.5, 7.4, 1.15), (19.2, 8.6, 1.25), (23.2, 9.6, 1.1), (27.6, 4.9, 1.1), (31.6, 5.6, 1.2), (34.9, 4.8, 1.0), (30.2, 9.4, 1.3), (35.0, 11.5, 1.2), (26.2, 14.5, 1.3), (17.0, 14.8, 1.35), (10.4, 12.6, 1.2)):
            p.plant("cherry0" if rng.random() < 0.5 else "cherry1", y + rng.normal(0, 0.4), s * x + p.road(y) * (y > 25), k)
        for y in (6.5, 9.3):
            p.plant("cypress", y, s * 10.2, 1.0)
        for k in range(150):
            y = rng.uniform(25.5, 36)
            x = p.road(y) + s * (2.75 + rng.exponential(1.4))
            p.plant(("pink", "daisy", "poppy", "corn", "daisy")[k % 5], y, x, rng.uniform(0.9, 1.5))
        for k in range(190):
            y = rng.uniform(25, 36) if k % 3 else rng.uniform(12, 25)
            x = (p.road(y) + s * (2.6 + rng.exponential(1.6))) if y > 25 else s * rng.uniform(5.2, 9)
            p.plant("tuft", y, x, rng.uniform(0.9, 1.6))
        for k in range(10):
            p.plant("rosebush" if k % 2 else "whitebush", rng.uniform(25.6, 35.5), s * rng.uniform(4, 8), rng.uniform(0.8, 1.2))
