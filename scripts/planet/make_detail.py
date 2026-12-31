"""Мелкий рисунок земли для сайта: R — брусчатка дугами, G — трава, B — зерно. Плитка без швов."""
import cv2
from scipy.ndimage import gaussian_filter
from kit import *

N = 512
blur = lambda r: gaussian_filter(rng_.normal(size=(N, N)), r, mode="wrap")
rng_ = np.random.default_rng(7)
yy, xx = np.meshgrid((np.arange(N) + 0.5) / N, (np.arange(N) + 0.5) / N, indexing="ij")
# Брусчатка: ряды выгнуты дугами, через один сдвинуты на полкамня.
rows, cols, lanes = 16, 15, 3
v = yy * rows + 0.62 * np.abs(np.sin(xx * lanes * math.pi)) ** 1.15 * 1.35
r = np.floor(v).astype(int)
jit = rng_.uniform(-0.1, 0.1, (rows, cols + 1))
u = xx * cols + 0.5 * (r % 2)
c = np.floor(u).astype(int)
fu, fv = u - c, v - r
wob = 0.035 * blur(5) * 12
edge = np.minimum(np.minimum(fu, 1 - fu) * 1.05, np.minimum(fv, 1 - fv)) + wob * 0.4
joint = smooth(0.03, 0.17, edge)
tone_ = rng_.uniform(0.78, 1.16, (rows, cols + 2))[r % rows, c % cols]
bev = 0.10 * (smooth(0.0, 0.35, fv) - smooth(0.65, 1.0, fv)) * joint
grain = blur(0.9)
pave = (0.44 + (0.60 * tone_ - 0.02) * joint * 0.93 + bev + 0.06 * grain) * 0.5
# Трава: тысячи штрихов.
big = np.full((N * 2, N * 2), 0.42, np.float32)
for k in range(15000):
    x, y = rng_.integers(0, N, 2)
    a, l = rng_.normal(math.pi / 2, 0.75), rng_.uniform(7, 22)
    s = float(np.clip(rng_.normal(0.5, 0.2), 0.05, 1.0))
    for ox in (0, N):
        for oy in (0, N):
            p = (int(x + ox), int(y + oy))
            cv2.line(big, p, (int(p[0] + l * math.cos(a)), int(p[1] - l * math.sin(a))), s, 1, cv2.LINE_AA)
grass = big[N // 2 : N // 2 + N, N // 2 : N // 2 + N]
grass = np.roll(np.roll(grass, 0, 0), 0, 1)
sand = 0.5 + 0.09 * grain + 0.10 * blur(3) * 6
norm = lambda a, k: np.clip((a - a.mean()) * k + 0.5, 0, 1)
im = np.stack([norm(pave, 1.35), norm(grass, 0.95), norm(sand, 1.0)], -1)
cv2.imwrite("/home/user/s6/public/deep/detail.webp", (im[..., ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 82])
cv2.imwrite("/tmp/claude-0/s/144521969476/scratchpad/look/detail.png", np.hstack([(im[..., k] * 255).astype(np.uint8) for k in range(3)]))
print([round(float(im[..., k].mean()), 3) for k in range(3)])
