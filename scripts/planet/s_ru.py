"""Россия, 17:30: разводной мост, пастельные дворцы, луковки и шпиль."""
import land
from arch import *


def mansion(p, y0, y1, side, h, color, front=4.9, deep=5.0, style=0, floors=2, night=False, dark=0.3):
    """Особняк вдоль дороги: фасад смотрит на дорогу."""
    yc = (y0 + y1) / 2
    x0 = p.road(yc) + side * front
    w = y1 - y0
    # Система фасада: x вдоль улицы, +y к дороге.
    m = place(x0, yc, 0, math.pi / 2 if side > 0 else -math.pi / 2)
    wall, trim, stone = PLASTER(color), TRIM(), brick("#b9a894", "#cfc0ab", "#93836d", 0.7, 0.3, 0.012, "any")
    S = lambda g, mt, sm=False, d=1.0: p.solid(g, mt, sm, d, m)
    S(bar(-w / 2 - 0.04, w / 2 + 0.04, -deep, 0.06, -0.3, 0.7, False), stone)
    S(bar(-w / 2, w / 2, -deep, 0, 0.7, h, False), wall)
    S(cornice(-w / 2, w / 2, -deep, 0, h, 0.4, 0.26), trim)
    v = np.array([(-w / 2 - 0.1, 0.1, h + 0.4), (w / 2 + 0.1, 0.1, h + 0.4), (w / 2 + 0.1, -deep, h + 0.4), (-w / 2 - 0.1, -deep, h + 0.4), (-w / 2 + 0.9, -1.3, h + 1.35), (w / 2 - 0.9, -1.3, h + 1.35), (w / 2 - 0.9, -deep, h + 1.35), (-w / 2 + 0.9, -deep, h + 1.35)])
    S((v, np.array([(1, 0, 4, 5), (2, 1, 5, 6), (0, 3, 7, 4), (5, 4, 7, 6)])), ROOF("#7f9e94", 1.7))
    n = max(3, int(round(w / 1.35)))
    fh = (h - 0.7) / floors
    for i in range(n):
        x = -w / 2 + (i + 0.5) * w / n
        mid = style and abs(i - (n - 1) / 2) < 1.1
        for k in range(floors):
            z = 0.7 + fh * k + fh * 0.22
            window(p, *(m @ np.array([x, 0, 0, 1]))[:2], z, 0.62, fh * 0.56, night and noise(i * 7.3 + y0, k * 5.1) > dark * 2 - 1, (k == floors - 1 and mid) or style == 2, "tri" if k == 1 and not mid else ("flat" if k == 0 else None), math.pi / 2 if side > 0 else -math.pi / 2, dense=0.9, lit=2.4)
        if i:
            S(bar(-w / 2 + i * w / n - 0.10, -w / 2 + i * w / n + 0.10, 0, 0.10, 0.7, h), trim)
    if style == 1:
        for i in range(4):
            S(column(-1.05 * 1.35 + i * 0.945, 0.42, 0.7, h - 0.7, 0.13, 10), trim, True)
        S(bar(-1.75, 1.75, 0, 0.66, -0.3, 0.7, False), stone)
        S(bar(-1.75, 1.75, 0, 0.62, h, h + 0.42), trim)
        S(triangle(-1.85, 1.85, -0.6, 0.66, h + 0.42, 0.8), trim)
    for s in (-1, 1):
        S(bar(s * (w / 2 - 0.13), s * (w / 2 + 0.02), -0.1, 0.10, 0.7, h), trim)


def swirl(p, prof, at, a, b, seg=24, twist=8, bands=8):
    """Луковка с закрученными полосами: полосы блестят, как майолика."""
    v, f = lathe(prof, seg)
    n = len(prof)
    i, j = np.meshgrid(np.arange(seg), np.arange(n - 1), indexing="ij")
    k = ((i.ravel() * bands / seg * 2 + j.ravel() * twist / (n - 1)) % 2 < 1)
    for q, c in ((k, a), (~k, b)):
        p.live((v, f[q]), mat("maj" + c, c, 0.25, 0, 0.7), at)


def cross(p, at, s=1.0):
    p.live(join(tube([(0, 0, 0), (0, 0, 0.75 * s)], 0.028 * s, 5), tube([(-0.2 * s, 0, 0.48 * s), (0.2 * s, 0, 0.48 * s)], 0.026 * s, 5), ball(0, 0, 0, 0.06 * s, seg=8, rows=6)), GOLD(), at)


def church(p, y, x):
    m = place(x, y, 0, math.pi / 2)
    red, trim = brick("#b8573f", "#cf7658", "#e8c9a8", 0.36, 0.14, 0.012, "any", 0.4), TRIM()
    p.solid(bar(-2.4, 2.4, -2.3, 2.3, -0.3, 4.2, False), red, at=m)
    p.solid(cornice(-2.4, 2.4, -2.3, 2.3, 4.2, 0.3, 0.2), trim, at=m)
    for s in (-1, 1):
        for k in range(3):
            xx = -1.55 + 1.55 * k
            p.solid(pane(1.3, 1.05, True), trim, at=m @ place(xx, s * 2.33, 4.45, 0 if s > 0 else math.pi))
            p.solid(pane(0.95, 0.80, True), mat("koko", "#3f8f9c", 0.6), at=m @ place(xx, s * 2.35, 4.5, 0 if s > 0 else math.pi))
            window(p, *(m @ np.array([xx, s * 2.3, 0, 1]))[:2], 1.1, 0.5, 1.9, False, True, None, math.pi / 2 + (0 if s > 0 else math.pi), t=0.13, bars=(2, 4))
            p.solid(pane(1.3, 1.05, True), trim, at=m @ place(s * 2.43, xx * 0.97, 4.45, -s * math.pi / 2))
            p.solid(pane(0.95, 0.80, True), mat("koko2", "#d99a3c", 0.6), at=m @ place(s * 2.45, xx * 0.97, 4.5, -s * math.pi / 2))
            window(p, *(m @ np.array([s * 2.4, xx * 0.97, 0, 1]))[:2], 1.1, 0.5, 1.9, False, True, None, math.pi / 2 - s * math.pi / 2, t=0.13, bars=(2, 4))
    looks = [("#2f6fb8", "#f4f1e6"), ("#3f9a5a", "#f2c84a"), ("#c8344a", "#f7e7c4"), ("#e0a63a", "#2f8f96")]
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        q = m @ place(sx * 1.5, sy * 1.4, 4.5)
        p.solid(lathe([(0.52, 0), (0.52, 1.5), (0.62, 1.55), (0.62, 1.68), (0.5, 1.72)], 18), PLASTER("#f6ead6"), at=q)
        for w in range(6):
            a = w * TAU / 6
            p.solid(pane(0.2, 0.75, True), GLASS(), at=q @ place(0.53 * math.cos(a), 0.53 * math.sin(a), 0.5, a - math.pi / 2))
        o = onion(0.72, 1.45, 18, 0.66)
        swirl(p, o + [0, 0], q @ place(0, 0, 1.7), *looks[k])
        cross(p, q @ place(0, 0, 3.12), 0.8)
    # Середина — шатёр.
    q = m @ place(0, 0, 4.5)
    p.solid(lathe([(1.02, 0), (1.02, 2.1), (1.2, 2.2), (1.2, 2.36), (1.0, 2.42)], 8), red, at=q)
    for w in range(8):
        a = (w + 0.5) * TAU / 8
        p.solid(pane(0.36, 1.2, True), GLASS(), at=q @ place(0.96 * math.cos(a), 0.96 * math.sin(a), 0.6, a - math.pi / 2))
        p.solid(pane(0.62, 0.62, True), trim, at=q @ place(1.12 * math.cos(a), 1.12 * math.sin(a), 2.36, a - math.pi / 2))
    p.solid(lathe([(1.0, 2.4), (0.62, 3.7), (0.34, 5.0), (0.36, 5.1), (0.30, 5.16)], 8), ROOF("#5fa884", 1.3), at=q)
    p.live(lathe(onion(0.5, 1.05, 16, 0.6), 22), GOLD(), q @ place(0, 0, 5.12))
    cross(p, q @ place(0, 0, 6.14), 1.0)


def spire(p, y, x):
    """Башня с золотым шпилем и часами."""
    m = place(x, y, 0, -math.pi / 2)
    ochre, trim = PLASTER("#f0c56a"), TRIM()
    for w, z0, z1 in ((1.55, -0.3, 3.4), (1.25, 3.75, 6.2), (0.92, 6.5, 8.1)):
        p.solid(bar(-w, w, -w, w, z0, z1, False), ochre, at=m)
        p.solid(cornice(-w, w, -w, w, z1, 0.34, 0.2), trim, at=m)
        for a in range(4):
            q = m @ place(0, 0, 0, a * math.pi / 2)
            for s in (-1, 1):
                p.solid(bar(s * w - 0.12 * (s > 0) - 0.0, s * w + 0.12 * (s < 0), w, w + 0.07, z0 + 0.3, z1), trim, at=q)
            p.solid(pane(w * 0.7, (z1 - max(z0, 0)) * 0.6, True), GLASS(), at=q @ place(0, w + 0.02, max(z0, 0) + (z1 - max(z0, 0)) * 0.16))
            p.solid(frame(w * 0.7, (z1 - max(z0, 0)) * 0.6, 0.1, 0.08, True), trim, at=q @ place(0, w, max(z0, 0) + (z1 - max(z0, 0)) * 0.16))
    for a in range(4):
        q = m @ place(0, 0, 0, a * math.pi / 2)
        p.solid(move(lathe([(0.0, 0.05), (0.42, 0.05), (0.46, 0.07), (0.5, 0.05), (0.5, 0)], 24), q @ place(0, 1.25, 5.45, 0, 1, 0, -math.pi / 2)), mat("clock", "#fffaf0", 0.5))
        p.solid(tube([(0, 1.32, 5.45), (0.0, 1.32, 5.75)], 0.02, 4), IRON(), at=q); p.solid(tube([(0, 1.32, 5.45), (0.2, 1.32, 5.40)], 0.02, 4), IRON(), at=q)
    p.live(lathe([(0.80, 8.4), (0.74, 8.75), (0.5, 9.05), (0.42, 9.2), (0.42, 9.75), (0.5, 9.8), (0.40, 9.95), (0.20, 10.3), (0.14, 10.7), (0.03, 14.4)], 12), GOLD(), m)
    p.live(join(ball(0, 0, 14.45, 0.11, seg=10, rows=8), move(ball(0, 0, 0, 0.05, 0.02, 0.2, 8, 6), place(0, 0, 14.75)), move(ball(0, 0, 0, 0.24, 0.02, 0.07, 8, 6), place(0.14, 0, 14.8, 0, 1, -0.5))), GOLD(), m)


def drawbridge(p):
    """Две створки: они опускаются, когда подъезжает машина."""
    gran = brick("#b7a08c", "#cdb8a2", "#8d7a66", 0.62, 0.3, 0.014, "any", 0.6)
    ya, yb, yc = 14.0, 26.0, 20.0
    for y, s in ((ya, 1), (yb, -1)):
        tag = p.mover("leaf" + ("A" if s > 0 else "B"), (0, y, float(land.Z(p.s0 + y)) - 0.12))
        ys = np.linspace(y, yc - s * 0.03, 20)
        top = land.Z(p.s0 + ys)
        n = 20; i = np.arange(n - 1)
        for a, b, x0, x1, mt in ((0.0, 0.0, -2.45, 2.45, DECK()),):
            v = np.concatenate([np.stack([np.full(n, x), ys, top + 0.012], 1) for x in (-2.35, -0.9, 0.9, 2.35)])
            f = np.concatenate([np.stack([i + c * n, i + (c + 1) * n, i + 1 + (c + 1) * n, i + 1 + c * n], 1) for c in range(3)])
            p.solid((v, f if s > 0 else f[:, ::-1]), mt, dense=1.2, tag=tag)
        iron = mat("bridgeiron", "#3f6f63", 0.5, 0.3)
        for sx in (-1, 1):
            for x0, x1, z0, z1 in ((2.35, 2.62, -0.36, 0.10), (2.2, 2.35, -0.45, -0.02)):
                v = np.concatenate([np.stack([np.full(n, sx * x), ys, top + z], 1) for x, z in ((x0, z0), (x0, z1), (x1, z1), (x1, z0), (x0, z0))])
                f = np.concatenate([np.stack([i + c * n, i + (c + 1) * n, i + 1 + (c + 1) * n, i + 1 + c * n], 1) for c in range(4)])
                p.solid((v, f), iron, dense=0.8, tag=tag)
            rail = np.stack([np.full(n, sx * 2.49), ys, top + 0.78], 1)
            p.solid(tube(rail, 0.04, 6), iron, True, 0.7, tag=tag)
            for k in range(13):
                q = rail[int(k * 19 / 12)]
                p.solid(tube([(q[0], q[1], q[2] - 0.72), (q[0], q[1], q[2])], 0.022, 5), iron, True, 0.6, tag=tag)
                if k < 12:
                    a = np.linspace(0, TAU, 12); yy = (rail[int(k * 19 / 12)][1] + rail[int((k + 1) * 19 / 12)][1]) / 2
                    p.solid(tube(np.stack([0 * a + q[0], yy + 0.17 * np.cos(a), q[2] - 0.38 + 0.2 * np.sin(a)], 1), 0.014, 4, False), mat("bridgegold", "#d8a640", 0.4, 0.6), True, 0.6, tag=tag)
        # Нижние фермы.
        for x in (-1.6, 0, 1.6):
            v = np.concatenate([np.stack([np.full(n, x + dx), ys, top + z], 1) for dx, z in ((-0.08, -0.05), (-0.08, -0.5), (0.08, -0.5), (0.08, -0.05))])
            f = np.concatenate([np.stack([i + c * n, i + (c + 1) * n, i + 1 + (c + 1) * n, i + 1 + c * n], 1) for c in range(3)])
            p.solid((v, f), iron, dense=0.4, tag=tag)
    # Пилоны.
    for y in (ya - 0.5, yb + 0.5):
        for sx in (-1, 1):
            p.solid(bar(sx * 2.75, sx * 3.75, y - 0.7, y + 0.7, -2.6, 2.15), gran)
            p.solid(cornice(min(sx * 2.75, sx * 3.75), max(sx * 2.75, sx * 3.75), y - 0.7, y + 0.7, 2.15, 0.26, 0.14), TRIM())
            p.live(move(ball(0, 0, 0.26, 0.27, seg=18, rows=12), place(sx * 3.25, y, 2.42)), GOLD())
            lamppost(p, sx * 4.35, y + (0.2 if y < 20 else -0.2), 2.6, None, 0.35, two=True)


def quay(p, y, s):
    """Гранитная набережная: s — куда смотрит стенка."""
    gran = brick("#b09a86", "#c9b49d", "#8a7763", 0.8, 0.36, 0.014, "xz", 0.6)
    for sx in (-1, 1):
        a, b = sorted((sx * 3.7, sx * 24))
        p.solid(patch((a, y, -2.6), (b - a, 0, 0), (0, 0, 2.62), 40) if s < 0 else patch((b, y, -2.6), (a - b, 0, 0), (0, 0, 2.62), 40), gran)
        p.solid(bar(a, b, y - 0.16 - s * 0.16, y + 0.16 - s * 0.16, 0, 0.62), gran)
        p.solid(bar(a, b, y - 0.24 - s * 0.16, y + 0.24 - s * 0.16, 0.62, 0.76), TRIM())


def abutment(p, y, s):
    """Въезд на створку: мостовая доходит до самого шарнира, под ней гранитная стенка."""
    gran, n = brick("#b09a86", "#c9b49d", "#8a7763", 0.8, 0.36, 0.014, "xz", 0.6), 9
    ys = np.linspace(y - s * 1.25, y - s * 0.015, n); top = land.Z(p.s0 + ys); i = np.arange(n - 1)
    v = np.concatenate([np.stack([np.full(n, x), ys, top + 0.010], 1) for x in (-2.62, -0.9, 0.9, 2.62)])
    f = np.concatenate([np.stack([i + c * n, i + (c + 1) * n, i + 1 + (c + 1) * n, i + 1 + c * n], 1) for c in range(3)])
    p.solid((v, f if s > 0 else f[:, ::-1]), DECK(), dense=1.2)
    z = float(top[-1]) + 0.010
    p.solid(bar(-3.75, 3.75, min(y - s * 0.02, y - s * 0.30), max(y - s * 0.02, y - s * 0.30), -2.6, z - 0.012), gran)
    for sx in (-1, 1):
        a, b = sorted((sx * 2.62, sx * 24)); p.solid(bar(a, b, min(y - s * 0.02, y - s * 1.1), max(y - s * 0.02, y - s * 1.1), -0.4, 0.022), gran)


def build(p):
    drawbridge(p)
    abutment(p, 14.0, 1); abutment(p, 26.0, -1)
    quay(p, 14.0, 1); quay(p, 26.0, -1)
    p.water(-40, 40, 13.9, 26.1, land.CANAL, 60, 14, 1.0)
    mansion(p, 0.8, 6.4, -1, 5.2, "#7cc0b8", style=1)
    mansion(p, 7.0, 12.4, -1, 4.7, "#f3cf86", style=2)
    mansion(p, 0.6, 5.8, 1, 4.8, "#f0b3a4", style=2)
    mansion(p, 6.4, 12.4, 1, 5.4, "#f6dfa6", style=1)
    church(p, 31.6, 8.2)
    spire(p, 30.4, -7.0)
    mansion(p, 33.0, 37.6, -1, 4.4, "#a9c8df", 5.4, 4.5, style=2)
    # Лодочка на воде.
    m = place(8.5, 20.5, land.CANAL + 0.02, 1.35)
    def hull(u, v):
        t = v * 2 - 1
        w = 0.52 * (1 - np.abs(t) ** 2.4)
        a = (u - 0.5) * math.pi
        return w * np.sin(a), 1.55 * t, 0.42 - 0.40 * np.cos(a) * (1 - 0.35 * t * t) + 0.16 * t * t
    p.solid(sheet(hull, 13, 17), tex("wood", "#8c5a34", "#c08a55", 7, 0.2), True, 1.0, m)
    p.solid(bar(-0.42, 0.42, -0.15, 0.15, 0.26, 0.31), mat("seat", "#fff3df", 0.8), at=m)
    for s in (-1, 1):
        for y in (15.4, 24.6):
            pass
        for y in (12.9, 27.1):
            for x in (7.4, 11.4, 15.4):
                lamppost(p, s * x, y, 2.3)
        for k, (y, x, c) in enumerate(((13.0, 5.4, 0.8), (27.4, 5.4, 0.9), (29.0, 13.2, 1.0), (33.5, 13.8, 1.1), (36.8, 5.6, 0.95), (9.0, 13.0, 1.1), (4.0, 13.6, 1.1), (36.4, 11.0, 1.0))):
            p.plant(f"birch{k % 2}", y, s * x, c)
        for k in range(16):
            y = 0.8 + k * 0.75 if k < 8 else 28.0 + (k - 8) * 1.2
            p.plant(("globe", "lavender", "rosebush")[k % 3], y, p.road(y) + s * 3.25, (0.62, 1.4, 0.55)[k % 3])
