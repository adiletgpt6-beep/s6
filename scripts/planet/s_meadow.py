"""Луг с письмом: пруд, лебеди, беседка, сакуры и маки."""
from arch import *


def rotunda(p, x, y, r=1.75):
    z = p.z(y, x) + 0.05
    stone, trim = MARBLE(), TRIM()
    for k, (rr, h) in enumerate(((r + 0.62, 0.17), (r + 0.4, 0.34), (r + 0.2, 0.5))):
        p.solid(lathe([(rr, -0.5 if k == 0 else 0), (rr, h), (0, h)], 28), stone, at=place(x, y, z))
    for k in range(8):
        a = k * TAU / 8 + 0.2
        p.solid(column(x + r * math.cos(a), y + r * math.sin(a), z + 0.5, 2.35, 0.105, 10), trim, True)
    p.solid(lathe([(r - 0.2, 2.85), (r + 0.18, 2.85), (r + 0.18, 3.0), (r + 0.30, 3.05), (r + 0.30, 3.18), (r + 0.05, 3.22)], 32), trim, at=place(x, y, z))
    t = np.linspace(0, math.pi / 2, 9)
    p.solid(dome(np.stack([(r + 0.05) * np.cos(t), 3.2 + 1.05 * np.sin(t)], 1), 32, 16, 0.04), tex("noise", "#7fb3a4", "#a9d0bd", 2.0, 0.05, 0.6), True, at=place(x, y, z))
    p.live(move(lathe([(0.10, 0), (0.06, 0.10), (0.11, 0.2), (0.05, 0.3), (0.015, 0.62)], 12), place(x, y, z + 4.2)), GOLD())
    for k in range(8):
        a, b = k * TAU / 8 + 0.2, (k + 1) * TAU / 8 + 0.2
        garland_line(p, (x + (r + 0.16) * math.cos(a), y + (r + 0.16) * math.sin(a), z + 2.85), (x + (r + 0.16) * math.cos(b), y + (r + 0.16) * math.sin(b), z + 2.85), 0.28, ("cluster1", "ivy", "cluster0"), 0.24, 0.72)


def build(p):
    p.water(2.4, 11.6, 14.6, 26.6, land_level("POND"), 26, 30)
    swan(p, 6.05 + 0.80, 19.6, land_level("POND") - 0.02, 0.0, 1.0)
    swan(p, 6.05 - 0.80, 19.6, land_level("POND") - 0.02, math.pi, 1.0)
    rotunda(p, 9.4, 28.4)
    # Мостки у пруда.
    wood = tex("wood", "#a9794f", "#d3a878", 6.0, 0.3, 0.8, stretch=(1.0, 12.0, 12.0))
    for k in range(9):
        p.solid(bar(1.6 + k * 0.24, 1.8 + k * 0.24, 21.8, 22.9, -0.14, -0.08), wood)
    for x in (1.7, 3.6):
        for y in (21.9, 22.8):
            p.solid(tube([(x, y, -0.9), (x, y, 0.32)], 0.05, 6), wood)
    # Почтовый ящик с письмом.
    x, y = p.road(8.0) - 3.05, 8.0
    z = p.z(y, x)
    p.solid(bar(x - 0.05, x + 0.05, y - 0.05, y + 0.05, z - 0.2, z + 0.95), wood)
    red = mat("post", "#c8344a", 0.35, 0, 0.6)
    p.solid(sheet(lambda u, v: ((v - 0.5) * 0.62, 0.16 * np.cos(u * math.pi), 0.16 * np.sin(u * math.pi) + 0.14), 13, 2, flip=True), red, True, 1.4, place(x, y, z + 0.93, 0.5))
    p.solid(bar(-0.31, 0.31, -0.16, 0.16, 0, 0.14), red, dense=1.4, at=place(x, y, z + 0.93, 0.5))
    p.solid(bar(0.30, 0.52, -0.12, 0.12, 0.10, 0.115), mat("paper", "#fffaf0", 0.8), dense=2, at=place(x, y, z + 0.93, 0.5))
    p.solid(ball(0.40, 0, 0.12, 0.028, 0.028, 0.012, 8, 5), mat("wax", "#b3202e", 0.4), True, 2, place(x, y, z + 0.93, 0.5))
    # Заборчик и флажки.
    for s in (-1, 1):
        fence(p, [(yy, p.road(yy) + s * 3.0) for yy in np.linspace(0.6 if s > 0 else 9.4, 12.5 if s > 0 else 17.5, 6)])
    trees = [(3.0, -6.2, 1.25), (6.5, 7.6, 1.3), (11.0, -5.6, 1.2), (12.4, 4.4, 1.0), (16.6, -8.6, 1.35), (21.0, -7.6, 1.2), (25.6, -8.4, 1.3), (30.5, -4.6, 1.15), (33.6, -9.0, 1.3), (31.6, 5.0, 1.1), (34.0, 9.2, 1.25), (4.0, 13.5, 1.4), (12.0, 13.6, 1.4), (24.0, 15.6, 1.4), (9.0, -14.0, 1.4), (19.0, -15.5, 1.45), (29.5, -15.0, 1.4)]
    for k, (y, x, c) in enumerate(trees):
        p.plant(f"cherry{k % 2}" if k % 4 != 3 else "linden0", y, x, c)
    p.solid(join(*[tube([(x_, 15.75, 0.72 + p.z(16, -7.6)), (x_, 15.75, 2.75 + p.z(16, -7.6))], 0.014, 5) for x_ in (-7.7, -6.6)]), mat("rope", "#e9dcc2", 0.9))
    p.solid(bar(-7.85, -6.45, 15.5, 15.95, p.z(16, -7.6) + 0.66, p.z(16, -7.6) + 0.72), wood)
    p.solid(bar(-7.85, -6.45, 15.46, 15.5, p.z(16, -7.6) + 0.72, p.z(16, -7.6) + 1.12), wood)
    for s in (-1, 1):
        for k in range(520):
            y = rng.uniform(0, 36)
            x = p.road(y) + s * (2.65 + rng.exponential(2.6))
            if math.hypot((y - 20.5) / 4.6, (x - 6.9) / 4.1) < 1.0 or math.hypot(y - 28.4, x - 9.4) < 2.6 or abs(x) > 23:
                continue
            p.plant(("poppy", "daisy", "tuft", "corn", "tuft", "poppy", "pink", "tuft")[k % 8], y, x, rng.uniform(0.95, 1.6))
    for k in range(40):
        a = rng.uniform(0, TAU)
        p.plant("tuft", 20.5 + 4.5 * math.sin(a), 6.9 + 4.0 * math.cos(a), rng.uniform(1.4, 2.3))
    for k in range(12):
        y = rng.uniform(1, 35); s = rng.choice([-1, 1])
        p.plant(("rosebush", "whitebush", "bush")[k % 3], y, p.road(y) + s * rng.uniform(4.2, 9) if s < 0 else 12 + rng.uniform(0, 6), rng.uniform(0.8, 1.3))


def land_level(name):
    import land
    return getattr(land, name)
