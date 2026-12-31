"""Узбекистан, 20:00: дорога проходит сквозь портал Регистана."""
from arch import *

LAMP = (1, 0.64, 0.34)


def pishtaq(p, y, W=6.3, H=11.2, a=2.95, h0=4.1, h1=8.0, D=3.4):
    """Портал: мозаика на обе стороны, свод над дорогой."""
    star, vine, bricks, trim = MOSAIC("star", 1.35), MOSAIC("vine", 1.5), MOSAIC("brick", 1.5), PLASTER("#efd9ae")
    for face in (0, 1):
        m = place(0, y + (D / 2 if face else -D / 2), 0, 0 if face else math.pi)
        ol = arcade(p, m, 1, 2 * a + 1.5, H - 1.5, a, h0, h1, 0, bricks, back=None, over=vine, n=14)
        # Жгут по краю арки.
        full = np.concatenate([[(-a, 0)], ol, [(a, 0)]])
        p.solid(tube(np.stack([full[:, 0], 0 * full[:, 0] + 0.02, full[:, 1]], 1), 0.13, 8, False), MOSAIC("dome", 0.7), True, 0.9, m)
        # Рама портала: широкая лента звёзд между двумя узкими.
        e = a + 0.75
        for x0, x1, mt, d in ((e, e + 0.16, trim, 0.10), (e + 0.16, W - 0.42, star, 0.05), (W - 0.42, W, bricks, 0.12)):
            for s in (-1, 1):
                p.solid(bar(min(s * x0, s * x1), max(s * x0, s * x1), -0.02, d, -0.2, H - 1.5 if mt is trim else H - (0 if mt is bricks else 0.42)), mt, at=m, dense=1.0)
        p.solid(bar(-e - 0.16, e + 0.16, -0.02, 0.10, H - 1.5, H - 1.34), trim, at=m)
        p.solid(bar(-(W - 0.42), W - 0.42, -0.02, 0.05, H - 1.34, H - 0.42), star, at=m)
        p.solid(bar(-W, W, -0.02, 0.12, H - 0.42, H), bricks, at=m)
        p.solid(cornice(-W, W, -0.4, 0.12, H, 0.36, 0.2), trim, at=m)
        n = 21
        for k in range(n):
            x = -W + (k + 0.5) * 2 * W / n
            p.solid(pane(0.42, 0.52, True), MOSAIC("dome", 0.7), at=m @ place(x, 0.02, H + 0.36), dense=0.6)
    full = np.concatenate([[(-a, 0)], ogive(a, h0, h1, 14), [(a, 0)]])
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(full, axis=0), axis=1))]) / 1.35
    rows = np.linspace(-D / 2, D / 2, 5)
    for y0, y1 in zip(rows, rows[1:]):
        A = np.stack([full[:, 0], np.full(len(full), y + y1), full[:, 1]], 1); B = A.copy(); B[:, 1] = y + y0
        p.solid(strip(A, B), star, dense=1.0, uv=np.concatenate([np.stack([0 * l - y1 / 1.35, l], 1), np.stack([0 * l - y0 / 1.35, l], 1)]))
    for s in (-1, 1):
        p.solid(patch((s * W, y - s * D / 2, -0.2), (0, s * D, 0), (0, 0, H + 0.2), 1.5), bricks)
    p.solid(bar(-W, W, y - D / 2, y + D / 2, H - 0.1, H), trim)
    # Фонарь в середине свода и свет снизу.
    lantern(p, 0, y, h1 - 0.75, power=150, s=2.2, drop=0.4, spark=0.9)
    for s in (-1, 1):
        for f, k in ((-1, 95), (1, 60)):
            p.lamp(s * (a + 1.3), y + f * (D / 2 + 1.5), 0.35, k, LAMP, 0.25)
        p.lamp(s * 2.5, y, 0.5, 60, LAMP, 0.25)


def minaret(p, y, x, h=12.6, lean=0.0):
    m = place(x, y, p.z(y, x) - 0.1, 0, 1, lean)
    trim, blue = PLASTER("#efd9ae"), MOSAIC("dome", 1.0)
    p.solid(lathe([(1.18, -0.4), (1.18, 0.55), (1.0, 0.62)], 28), brick("#dcb988", "#e8c99a", "#fff", 0.42), at=m)
    pr = fine([(0.95, 0.62), (0.90, 1.4), (0.66, h - 1.6)], 1.6)
    p.solid(lathe(pr, 28), MOSAIC("brick", 1.5), True, 1.0, m, spin=(4, len(pr)))
    for z in (1.4, h * 0.45, h - 1.7):
        r = np.interp(z, [1.4, h - 1.6], [0.90, 0.66]) + 0.03
        p.solid(lathe([(r, z), (r + 0.05, z + 0.05), (r + 0.05, z + 0.32), (r, z + 0.37)], 28), blue, True, 0.8, m, spin=(6, 4))
    # Сталактитовый карниз и фонарь наверху.
    p.solid(lathe([(0.66, h - 1.35), (0.72, h - 1.1), (0.88, h - 0.85), (0.98, h - 0.55), (1.12, h - 0.42), (1.12, h - 0.22), (0.95, h - 0.2)], 32, lambda a, hh: 1 + 0.045 * np.abs(np.sin(a * 8)) * (hh < h - 0.45)), trim, True, 1.0, m)
    for k in range(8):
        a = k * TAU / 8
        p.solid(lathe([(0.07, h - 0.2), (0.06, h + 0.75)], 7), trim, True, 0.5, m @ place(0.62 * math.cos(a), 0.62 * math.sin(a)))
    p.solid(lathe([(0.30, h - 0.2), (0.30, h + 0.7)], 10), LIT(3.0), at=m)
    p.solid(lathe([(0.78, h + 0.72), (0.80, h + 0.86), (0.72, h + 0.9)], 24), trim, at=m)
    pr = [(0.72, h + 0.9), (0.80, h + 1.1), (0.74, h + 1.45), (0.50, h + 1.85), (0.2, h + 2.12), (0.03, h + 2.3)]
    p.solid(dome(pr, 48, 16, 0.07), blue, True, 1.0, m, spin=(6, len(pr)))
    p.live(move(lathe([(0.04, 0), (0.09, 0.09), (0.03, 0.2), (0.06, 0.3), (0.012, 0.62)], 9), m @ place(0, 0, h + 2.26)), GOLD())
    p.spark(x, y, p.z(y, x) + h + 0.3, 1.1)


def blue_dome(p, y, x, r=2.45, base=6.2):
    """Ребристый бирюзовый купол на высоком барабане."""
    m = place(x, y, 0)
    drum = [(r * 0.90, base - 0.6), (r * 0.90, base + 2.0)]
    p.solid(lathe(drum, 44), MOSAIC("vine", 1.5), True, 1.0, m, spin=(9, 2))
    p.solid(lathe([(r * 0.90, base + 2.0), (r * 1.0, base + 2.12), (r * 1.0, base + 2.3), (r * 0.94, base + 2.35)], 44), PLASTER("#efd9ae"), at=m)
    for k in range(8):
        a = (k + 0.5) * TAU / 8
        p.solid(pane(0.5, 1.25, True), LIT(2.6), at=m @ place(r * 0.915 * math.cos(a), r * 0.915 * math.sin(a), base + 0.35, a - math.pi / 2), dense=0.7)
    b = base + 2.35
    pr = [(0.94, 0), (1.03, 0.16), (1.06, 0.36), (1.03, 0.58), (0.94, 0.82), (0.79, 1.04), (0.60, 1.24), (0.38, 1.40), (0.16, 1.52), (0.02, 1.58)]
    pr = [(q * r, b + w * r) for q, w in pr]
    p.solid(dome(pr, 96, 32, 0.075), MOSAIC("dome", 1.25), True, 1.1, m, spin=(16, len(pr)))
    p.live(move(lathe([(0.06, 0), (0.16, 0.16), (0.05, 0.36), (0.11, 0.52), (0.02, 1.15)], 11), m @ place(0, 0, b + 1.55 * r)), GOLD())


def madrasa(p, y0, y1, side):
    """Двухъярусные ниши вдоль площади."""
    n = max(2, int(round((y1 - y0) / 2.3))); w = (y1 - y0) / n
    x = side * 7.3
    star, bricks, trim, inner = MOSAIC("star", 1.15), MOSAIC("brick", 1.5), PLASTER("#efd9ae"), PLASTER("#e8c89a")
    m = place(x, (y0 + y1) / 2, 0, math.pi / 2 if side > 0 else -math.pi / 2)
    for z, H, h0, h1 in ((0.0, 2.95, 1.35, 2.45), (2.95, 2.75, 1.2, 2.25)):
        arcade(p, m @ place(0, 0, z), n, w, H, w * 0.36, h0, h1, 0.75, bricks if z == 0 else star, inner, inner, n=6, over=star)
        for i in range(n):
            c = m @ place((i - (n - 1) / 2) * w, -0.72, z)
            if z == 0:
                p.solid(pane(w * 0.40, 1.75), WOOD("#8a5a36", 0.8), at=c); p.solid(frame(w * 0.40, 1.75, 0.07, 0.05), trim, at=c)
            else:
                p.solid(pane(w * 0.36, 1.3, True), LIT(2.6), at=c @ place(0, 0, 0.35)); p.solid(frame(w * 0.36, 1.3, 0.06, 0.05, True), trim, at=c @ place(0, 0, 0.35))
                p.solid(bar(-w * 0.36, w * 0.36, 0.70, 0.76, 0, 0.55), WOOD("#8a5a36", 0.4), at=c)
    L = (y1 - y0) / 2
    p.solid(cornice(-L, L, -2.4, 0.05, 5.7, 0.34, 0.16), trim, at=m)
    p.solid(bar(-L, L, -2.4, 0.03, 2.88, 3.02), trim, at=m)
    p.solid(bar(-L, L, -2.4, -0.75, 0, 5.7), bricks, at=m)
    for i in range(0, n):
        q = m @ np.array([(i - (n - 1) / 2) * w, 1.1, 0.25, 1])
        if i % 2 == 0:
            p.lamp(q[0], q[1], 0.3, 42, LAMP, 0.2)
        q = m @ np.array([(i - (n - 1) / 2) * w, 0.12, 2.35, 1])
        lantern(p, q[0], q[1], 2.35, power=0, s=0.8, drop=0.15, spark=0.7)


def tapchan(p, y, x, turn):
    """Топчан с коврами, подушками и чайником."""
    m = place(x, y, 0, turn)
    wood = WOOD("#9a6238", 0.6)
    for a in (-1, 1):
        for b in (-1, 1):
            p.solid(lathe([(0.07, 0), (0.05, 0.12), (0.075, 0.3), (0.05, 0.42), (0.06, 0.95), (0.08, 1.0), (0.0, 1.08)], 9), wood, True, 0.8, m @ place(a * 1.05, b * 0.85))
    p.solid(bar(-1.05, 1.05, -0.85, 0.85, 0.36, 0.44), wood, at=m)
    p.solid(patch((-1.0, -0.8, 0.447), (2.0, 0, 0), (0, 1.6, 0), 0.6), MOSAIC("red", 1.6), at=m, dense=1.4)
    for a, b, l, t in ((-1.05, -0.85, 1.7, math.pi / 2), (-1.05, 0.85, 2.1, 0), (1.05, -0.85, 1.7, math.pi / 2)):
        for h in (0.62, 0.92):
            p.solid(tube([(0, 0, h), (l, 0, h)], 0.025, 6), wood, True, 0.6, m @ place(a, b, 0, t))
        for k in range(1, 8):
            p.solid(tube([(l * k / 8, 0, 0.62), (l * k / 8, 0, 0.92)], 0.016, 5), wood, True, 0.5, m @ place(a, b, 0, t))
    for k, c in enumerate(("#1f7f92", "#e0a63a", "#c5283c", "#24487f")):
        p.solid(ball(-0.72 + 0.46 * k, 0.66, 0.60, 0.21, 0.09, 0.16, 10, 7), mat("cushion" + c, c, 0.95), True, 0.9, m)
    p.solid(lathe([(0.0, 0.44), (0.30, 0.44), (0.30, 0.62), (0.36, 0.64), (0.36, 0.67), (0, 0.67)], 16), mat("table", "#f4e6cc", 0.7), at=m)
    p.solid(ball(0.06, 0.02, 0.76, 0.095, 0.095, 0.085, 12, 8), mat("pot", "#1d5fa8", 0.25), True, 1.6, m)
    p.solid(tube(curve([(0.14, 0.02, 0.74), (0.21, 0.02, 0.78), (0.23, 0.02, 0.85)], 6), [0.02, 0.018, 0.016, 0.014, 0.012, 0.012], 6), mat("pot"), True, 1.2, m)
    for a in (0.5, 2.1, 3.8, 5.3):
        p.solid(lathe([(0.02, 0.67), (0.045, 0.72), (0.05, 0.735)], 9), mat("cup", "#ffffff", 0.3), True, 1.2, m @ place(0.24 * math.cos(a), 0.24 * math.sin(a)))


def build(p):
    pishtaq(p, 21.6)
    for s in (-1, 1):
        madrasa(p, 1.6, 17.4, s)
        blue_dome(p, 24.6, s * 9.4)
        minaret(p, 18.9, s * 7.45, 12.4, -s * 0.022)
        # Крыло за порталом.
        p.solid(bar(min(s * 6.3, s * 13.2), max(s * 6.3, s * 13.2), 20.4, 27.6, -0.2, 5.75), MOSAIC("brick", 1.5))
        p.solid(cornice(min(s * 6.3, s * 13.2), max(s * 6.3, s * 13.2), 20.4, 27.6, 5.75, 0.34, 0.16), PLASTER("#efd9ae"))
        for y in (29.5, 33.5):
            p.plant("poplar", y, s * 5.4 + p.road(y), 1.0); p.plant("pomegranate", y + 1.8, s * 7.4 + p.road(y), 1.15)
        for y in (3.4, 7.2, 11.0, 14.8):
            p.plant("globe" if s > 0 else "cone", y, s * 5.75, 1.0)
            p.solid(lathe([(0.22, 0), (0.33, 0.1), (0.36, 0.34), (0.28, 0.46), (0.32, 0.5), (0.0, 0.5)], 16), MOSAIC("dome", 0.6), True, 0.9, place(s * 5.75, y, 0.0), spin=(5, 6))
        for k in range(60):
            y = rng.uniform(27.6, 36)
            p.plant(("tuft", "rosebush", "tulip", "poppy", "tuft", "steppe")[k % 6], y, p.road(y) + s * (2.8 + rng.exponential(2.2)), rng.uniform(0.8, 1.3) if k % 6 != 1 else rng.uniform(0.5, 0.8))
        # Фонарики над площадью.
        for y in (6.0, 12.6):
            a, b = np.array([s * 7.2, y, 5.5]), np.array([0.0, y, 4.75])
            line_ = np.array([a + (b - a) * t - [0, 0, 1.0 * t * (1 - t)] for t in np.linspace(0, 1, 9)])
            p.solid(tube(line_, 0.012, 4), IRON(), dense=0.4)
            for i in (2, 5, 8):
                if i < 8 or s > 0:
                    lantern(p, *line_[i], power=26 if i != 5 else 0, s=0.95, drop=0.0, k=6.0, spark=0.8)
    tapchan(p, 9.6, -5.15, math.pi / 2)
    p.plant("linden1", 11.6, -5.0, 0.62)
