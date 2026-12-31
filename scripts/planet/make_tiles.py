"""Плитки узоров для построек: public/deep/tiles.webp — лента слоёв 512×512.
Слои 0–6 меняют яркость (среднее 0.5), слои 7+ — готовая краска мозаики."""
import cv2, math, os
import numpy as np
from scipy.ndimage import gaussian_filter
from kit import smooth

N, SS = 512, 2
M = N * SS
q = np.random.default_rng(11)
yy, xx = np.meshgrid((np.arange(M) + 0.5) / M, (np.arange(M) + 0.5) / M, indexing="ij")
blur = lambda r: (lambda a: a / a.std())(gaussian_filter(q.normal(size=(M, M)), r, mode="wrap"))
norm = lambda a, k=1.0: np.clip((a - a.mean()) * k + 0.5, 0, 1)
gray = lambda a: np.repeat(a[..., None], 3, -1)


def rows_(cols, rows, off=0.5, joint=0.035, bevel=0.06, vary=0.14, soft=0.02, wob=0.004):
    """Кладка: ряды камней со сдвигом."""
    x, y = xx + wob * blur(14), yy + wob * blur(14)
    v = y * rows; r = np.floor(v).astype(int) % rows
    u = x * cols + off * (r % 2); c = np.floor(u).astype(int) % cols
    fu, fv = u % 1, v % 1
    e = np.minimum(np.minimum(fu, 1 - fu) / cols, np.minimum(fv, 1 - fv) / rows)
    j = smooth(joint * 0.35, joint * 0.35 + soft, e * 2)
    t = q.uniform(1 - vary, 1 + vary, (rows, cols))[r, c]
    b = bevel * (smooth(0.0, 0.05, e) * 0 + (smooth(0.35, 0, fv) - smooth(0.65, 1, fv)) * -1) * j
    return j, t, b


def ashlar():
    j, t, b = rows_(2, 4, joint=0.018, soft=0.012, vary=0.10, bevel=0.03)
    return gray(norm(0.35 + 0.62 * t * j + b + 0.045 * blur(1.2) + 0.05 * blur(18), 0.80))


def bricks():
    j, t, b = rows_(3, 8, joint=0.030, soft=0.012, vary=0.20, bevel=0.03)
    return gray(norm(0.42 + 0.56 * t * j + b + 0.04 * blur(1.0) + 0.04 * blur(16), 0.85))


def scales():
    """Черепица-чешуя."""
    cols, rows = 8, 10
    out = np.zeros((M, M)); depth = np.full((M, M), -1.0)
    for r in range(rows + 2):
        for c in range(-1, cols + 1):
            cx, cy = (c + 0.5 + 0.5 * (r % 2)) / cols, (r - 0.1) / rows
            dx = ((xx - cx + 0.5) % 1 - 0.5) * cols; dy = (yy - cy) * rows
            on = (np.abs(dx) < 0.5) & (dy > -1.6) & (dy < 0.55 * np.sqrt(np.clip(1 - (dx / 0.5) ** 2, 0, 1)) + 0.25) & (r > depth * 0 - 1)
            edge = 0.55 * np.sqrt(np.clip(1 - (dx / 0.5) ** 2, 0, 1)) + 0.25 - dy
            val = (0.80 + 0.22 * q.uniform(-1, 1)) * (0.62 + 0.38 * smooth(0.0, 0.10, edge)) * (1.12 - 0.26 * smooth(0.2, 1.5, edge)) * (1 - 0.35 * smooth(0.40, 0.5, np.abs(dx)))
            new = on & (depth < rows - r)
            out[new] = val[new]; depth[new] = rows - r
    return gray(norm(out + 0.03 * blur(1.5), 0.95))


def planks():
    cols = 5
    c = np.floor(xx * cols).astype(int); f = (xx * cols) % 1
    g = gaussian_filter(q.normal(size=(M, M)), (42, 1.6), mode="wrap"); g /= g.std()
    g2 = gaussian_filter(q.normal(size=(M, M)), (90, 5), mode="wrap"); g2 /= g2.std()
    t = q.uniform(0.84, 1.16, cols)[c]
    j = smooth(0.0, 0.035, np.minimum(f, 1 - f))
    return gray(norm((0.55 + 0.42 * t + 0.06 * g + 0.05 * g2) * (0.45 + 0.55 * j), 0.95))


def thatch():
    g = gaussian_filter(q.normal(size=(M, M)), (26, 1.1), mode="wrap"); g /= g.std()
    s = 0.5 + 0.10 * g + 0.10 * ((yy * 4) % 1 - 0.5) + 0.05 * blur(20)
    return gray(norm(s, 1.0))


def plaster():
    return gray(norm(0.5 + 0.045 * blur(1.0) + 0.035 * blur(3) + 0.012 * blur(9), 1.0))


# ————— мозаика —————
COBALT, TURQ, SKY_, WHITE, GOLD, NAVY, SAND_ = (24, 62, 138), (36, 158, 168), (112, 198, 208), (248, 243, 228), (226, 170, 62), (15, 34, 84), (214, 176, 122)


def canvas(c):
    a = np.zeros((M, M, 3), np.float32); a[:] = c
    return a


def poly(a, pts, c, width=0, wrap=True):
    """Многоугольник в долях плитки; повторяется через края."""
    pts = np.asarray(pts, float)
    for ox in (-1, 0, 1) if wrap else (0,):
        for oy in (-1, 0, 1) if wrap else (0,):
            p = np.round((pts + [ox, oy]) * M * 16).astype(np.int32)
            if p.max() < 0 or p.min() > M * 16:
                continue
            if width:
                cv2.polylines(a, [p], True, c, int(width * M), cv2.LINE_AA, 4)
            else:
                cv2.fillPoly(a, [p], c, cv2.LINE_AA, 4)


def line(a, pts, c, width):
    pts = np.asarray(pts, float)
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            cv2.polylines(a, [np.round((pts + [ox, oy]) * M * 16).astype(np.int32)], False, c, max(1, int(width * M)), cv2.LINE_AA, 4)


star = lambda cx, cy, r0, r1, n, t0=0.0: [(cx + (r0 if k % 2 == 0 else r1) * math.cos(t0 + k * math.pi / n), cy + (r0 if k % 2 == 0 else r1) * math.sin(t0 + k * math.pi / n)) for k in range(2 * n)]
disc = lambda cx, cy, r, n=40: [(cx + r * math.cos(k * math.tau / n), cy + r * math.sin(k * math.tau / n)) for k in range(n)]


def glaze(a, amount=0.07):
    """Кусочки смальты чуть отличаются по тону, швы темнее."""
    cells = 64
    j, t, _ = rows_(cells, cells, 0.5, 0.004, 0, 0.16, 0.004, 0.0015)
    a = a * (1 - amount + amount * t * 1.1)[..., None] * (0.90 + 0.10 * j)[..., None]
    return np.clip(a * (1 + 0.02 * blur(6))[..., None], 0, 255) / 255


def girih():
    """Звёзды и кресты: восемь лучей, белые линии."""
    a = canvas(TURQ)
    k = math.cos(math.pi / 8) / 1.0
    R = 0.25 / math.cos(math.pi / 8) * 1.0
    for cx, cy in ((0.0, 0.0), (0.5, 0.5), (0.5, 0.0), (0.0, 0.5)):
        s = star(cx, cy, 0.25, 0.25 * 0.765, 8, 0)
        poly(a, s, COBALT); poly(a, s, WHITE, 0.012)
        poly(a, star(cx, cy, 0.165, 0.115, 8, math.pi / 8), SKY_ if (cx + cy) % 1 else GOLD)
        poly(a, star(cx, cy, 0.165, 0.115, 8, math.pi / 8), WHITE, 0.006)
        poly(a, star(cx, cy, 0.105, 0.045, 8, 0), COBALT)
        poly(a, disc(cx, cy, 0.026), WHITE)
    for cx, cy in ((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)):
        poly(a, star(cx, cy, 0.085, 0.032, 4, 0), NAVY); poly(a, star(cx, cy, 0.085, 0.032, 4, 0), WHITE, 0.006)
        poly(a, disc(cx, cy, 0.018), GOLD)
        for t in range(4):
            u = t * math.pi / 2 + math.pi / 4
            poly(a, disc(cx + 0.07 * math.cos(u), cy + 0.07 * math.sin(u), 0.012), WHITE)
    del k, R
    return glaze(a)


def flower(a, cx, cy, r, c, mid, n=6, t0=0.0):
    for k in range(n):
        u = t0 + k * math.tau / n
        e = np.array([(math.cos(w) * r * 0.42, math.sin(w) * r * 0.27) for w in np.linspace(0, math.tau, 18, endpoint=False)]) + [r * 0.58, 0]
        poly(a, [(cx + x * math.cos(u) - y * math.sin(u), cy + x * math.sin(u) + y * math.cos(u)) for x, y in e], c)
    poly(a, disc(cx, cy, r * 0.24), mid)


def leaf(a, x, y, t, l, w, c):
    s = np.linspace(0, 1, 9)
    up = [(k * l, w * math.sin(k * math.pi) ** 0.8) for k in s]; dn = [(k * l, -w * math.sin(k * math.pi) ** 0.8) for k in s[::-1]]
    poly(a, [(x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t)) for u, v in up + dn], c)


def arabesque():
    """Вьющийся узор на кобальте."""
    a = canvas(COBALT)
    for cx, cy, sg in ((0.25, 0.25, 1), (0.75, 0.25, -1), (0.75, 0.75, 1), (0.25, 0.75, -1)):
        t = np.linspace(0, 2.15 * math.pi, 70)
        r = 0.235 * np.exp(-0.17 * t)
        for flip in (0, math.pi):
            pts = [(cx + ri * math.cos(sg * ti + flip), cy + ri * math.sin(sg * ti + flip)) for ti, ri in zip(t, r)]
            line(a, pts, SKY_, 0.0075)
            for i in range(6, 66, 9):
                (x, y), (x2, y2) = pts[i], pts[i + 1]
                d = math.atan2(y2 - y, x2 - x)
                leaf(a, x, y, d + sg * 0.9, 0.052, 0.013, TURQ); leaf(a, x, y, d - sg * 0.9, 0.044, 0.011, WHITE if i % 2 else SKY_)
        flower(a, cx, cy, 0.062, WHITE, GOLD, 6, sg * 0.3)
    for cx, cy in ((0, 0), (0.5, 0.5)):
        flower(a, cx, cy, 0.075, GOLD, WHITE, 8); flower(a, cx, cy, 0.036, WHITE, COBALT, 8, 0.2)
    for cx, cy in ((0.5, 0), (0, 0.5)):
        flower(a, cx, cy, 0.066, TURQ, WHITE, 6); poly(a, disc(cx, cy, 0.012), GOLD)
    return glaze(a, 0.05)


def bannai():
    """Кирпич с глазурованными ромбами."""
    n = 32
    c, r = np.floor(xx * n).astype(int), np.floor(yy * n).astype(int)
    a = np.zeros((M, M, 3), np.float32)
    tone = q.uniform(0.88, 1.10, (n, n))[r, c]
    a[:] = SAND_; a *= tone[..., None]
    u, v = np.abs((c + 0.5) % 16 - 8), np.abs((r + 0.5) % 16 - 8)
    d = np.floor(u + v)
    for lvl, col in ((7, COBALT), (8, COBALT), (5, TURQ), (2, WHITE), (1, COBALT), (0, TURQ), (11, TURQ), (14, COBALT), (15, WHITE)):
        a[d == lvl] = col
    fu, fv = (xx * n) % 1, (yy * n) % 1
    j = smooth(0.0, 0.10, np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)))
    return np.clip(a * (0.74 + 0.26 * j)[..., None] * (1 + 0.03 * blur(5))[..., None], 0, 255) / 255


def cupola():
    """Бирюзовый купол: мелкая плитка с кобальтовыми ромбами."""
    n = 24
    c, r = np.floor(xx * n).astype(int), np.floor(yy * n).astype(int)
    a = np.zeros((M, M, 3), np.float32); a[:] = (46, 172, 178)
    a *= q.uniform(0.86, 1.14, (n, n))[r, c][..., None]
    u, v = np.abs((c + 0.5) % 12 - 6), np.abs((r + 0.5) % 12 - 6)
    d = np.floor(u + v)
    a[d == 5] = (26, 88, 158); a[d == 1] = (232, 240, 226); a[d == 0] = (26, 88, 158); a[d == 9] = (110, 208, 204)
    fu, fv = (xx * n) % 1, (yy * n) % 1
    j = smooth(0.0, 0.10, np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)))
    return np.clip(a * (0.80 + 0.20 * j)[..., None], 0, 255) / 255


def horn(bg, fg, second, dark):
    """Лента «кочкор мүйүз / қошқар мүйіз»."""
    def make():
        a = canvas(bg)
        for cx, up in ((0.25, 1), (0.75, -1)):
            for s in (-1, 1):
                t = np.linspace(-math.pi / 2, math.pi * 1.55, 40)
                r = np.linspace(0.135, 0.030, 40)
                pts = [(cx + s * (0.120 + ri * math.cos(ti)), 0.5 - up * (0.02 + 0.135 + ri * math.sin(ti)) + up * 0.05) for ti, ri in zip(t, r)]
                line(a, [(cx, 0.5 + up * 0.34), (cx, 0.5 + up * 0.10)] + pts, fg, 0.034)
            poly(a, [(cx, 0.5 + up * 0.40), (cx + 0.07, 0.5 + up * 0.30), (cx, 0.5 + up * 0.20), (cx - 0.07, 0.5 + up * 0.30)], second)
            poly(a, disc(cx, 0.5 - up * 0.30, 0.030), second)
        for y in (0.045, 0.955):
            line(a, [(-0.1, y), (1.1, y)], second, 0.022)
        for k in range(12):
            for y, d in ((0.075, 1), (0.925, -1)):
                poly(a, [(k / 12, y), ((k + 1) / 12, y), ((k + 0.5) / 12, y + d * 0.045)], dark)
        return np.clip(a * (1 + 0.035 * blur(1.2))[..., None], 0, 255) / 255
    return make


def gems():
    """Стекло мозаичного фонаря: огранённые кусочки в тёмной оправе."""
    a = canvas((205, 205, 205))
    n = 6
    for i in range(n):
        for j in range(n):
            cx, cy = (i + 0.5) / n, (j + 0.5) / n
            for t in range(4):
                u = t * math.pi / 2
                e = [(cx, cy), (cx + 0.5 / n * (math.cos(u) - math.sin(u)), cy + 0.5 / n * (math.sin(u) + math.cos(u))), (cx + 0.5 / n * (math.cos(u) + math.sin(u)), cy + 0.5 / n * (math.sin(u) - math.cos(u)))]
                v = float(q.uniform(120, 232)); poly(a, e, (v, v, v))
            poly(a, star(cx, cy, 0.40 / n, 0.26 / n, 4, (i + j) % 2 * math.pi / 4), (252, 252, 252)); poly(a, disc(cx, cy, 0.15 / n), (170, 170, 170) if (i + j) % 2 else (255, 255, 255))
            poly(a, star(cx, cy, 0.40 / n, 0.26 / n, 4, (i + j) % 2 * math.pi / 4), (64, 56, 50), 0.007)
            poly(a, [(cx - 0.5 / n, cy - 0.5 / n), (cx + 0.5 / n, cy - 0.5 / n), (cx + 0.5 / n, cy + 0.5 / n), (cx - 0.5 / n, cy + 0.5 / n)], (64, 56, 50), 0.007)
    return np.clip(a, 0, 255) / 255


LAYERS = [None, ashlar, bricks, scales, planks, thatch, plaster, girih, arabesque, bannai, cupola, horn((196, 40, 58), (250, 240, 220), (232, 172, 62), (120, 18, 36)), horn((28, 140, 158), (250, 240, 214), (236, 180, 70), (14, 84, 110)), gems]

if __name__ == "__main__":
    out = []
    pave = cv2.imread("/home/user/s6/public/deep/detail.webp")[..., 2].astype(np.float32) / 255
    out.append(gray(pave))
    for f in LAYERS[1:]:
        out.append(cv2.resize(f().astype(np.float32), (N, N), interpolation=cv2.INTER_AREA))
    im = (np.concatenate([a[::-1] for a in out]) * 255 + 0.5).astype(np.uint8)
    path = "/home/user/s6/public/deep/tiles.webp"
    cv2.imwrite(path, im[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 80])
    cv2.imwrite(path.replace(".webp", "-m.webp"), cv2.resize(im, (N // 2, N // 2 * len(out)), interpolation=cv2.INTER_AREA)[..., ::-1], [cv2.IMWRITE_WEBP_QUALITY, 80])
    print(len(out), "слоёв", os.path.getsize(path) // 1024, "КБ", os.path.getsize(path.replace(".webp", "-m.webp")) // 1024, "КБ")
    cv2.imwrite("/tmp/claude-0/s/144521969476/scratchpad/look/tiles.jpg", np.concatenate([np.concatenate(out[k : k + 7] + [np.zeros((N, N, 3), np.float32)] * max(0, 7 - len(out[k : k + 7])), 1) for k in range(0, len(out), 7)])[::2, ::2, ::-1] * 255)
