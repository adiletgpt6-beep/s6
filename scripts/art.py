"""Режет исходные рисунки Higgsfield на детали сайта: python3 scripts/art.py <папка с PNG>.
Исходники в репозиторий не входят, запускать нужно только при замене рисунков."""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage
SRC, OUT = sys.argv[1], os.path.join(os.path.dirname(__file__), "..", "public", "media")
os.makedirs(OUT, exist_ok=True)
load = lambda n: Image.open(os.path.join(SRC, n + ".png")).convert("RGBA")
def box(im, pad=4):
    b = im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    return im.crop((max(0, b[0] - pad), max(0, b[1] - pad), min(im.width, b[2] + pad), min(im.height, b[3] + pad)))
def clean(im):  # полупрозрачная пыль вокруг рисунка
    a = np.array(im); a[..., 3] = np.where(a[..., 3] < 10, 0, np.minimum(255, a[..., 3].astype(int) * 255 // 250)); return Image.fromarray(a.astype("uint8"))
def save(im, name, w, small=True, q=84):
    for s, k in ([("", 1), ("-s", .55)] if small else [("", 1)]):
        t = im.resize((round(w * k), round(w * k * im.height / im.width)), Image.LANCZOS)
        if t.getextrema()[3][0] == 255: t = t.convert("RGB")
        t.save(os.path.join(OUT, name + s + ".webp"), quality=q if not s else q - 8, method=6, alpha_quality=90)
def cells(name, cols, rows):
    """Каждая фигура целиком уходит в ту клетку, где её центр, даже если она вылезла за сетку."""
    im = clean(load(name)); a = np.array(im); mask = a[..., 3] > 40
    lab, n = ndimage.label(ndimage.binary_dilation(mask[::4, ::4], iterations=2)); mid = ndimage.center_of_mass(lab > 0, lab, range(1, n + 1)); size = ndimage.sum(lab > 0, lab, range(1, n + 1))
    home = np.full(n + 1, -1)
    for i, (y, x) in enumerate(mid):
        if size[i] > 60: home[i + 1] = int(y * 4 / im.height * rows) * cols + int(x * 4 / im.width * cols)
    own = np.kron(home[lab], np.ones((4, 4), int))[:im.height, :im.width]; out = []
    for k in range(cols * rows):
        b = a.copy(); b[own != k] = 0; out.append(box(Image.fromarray(b)))
    return out
def exists(n): return os.path.exists(os.path.join(SRC, n + ".png"))

save(clean(load("dash")), "dash", 1080)
for n in "gate kg ru kz uz tr en shop palace".split(): save(box(clean(load(n))), n, 1100)
save(load("sky"), "sky", 900); save(load("night"), "night", 1080)
stone = load("stone"); a = np.array(stone).astype(float); g = a[..., :3].mean(-1, keepdims=True)
a[..., :3] = np.clip((a[..., :3] * .8 + g * .2) * .74 + np.array([255, 240, 214]) * .27, 0, 255)  # спокойнее, под цвет дороги у ворот
save(Image.fromarray(a.astype("uint8")), "stone", 700, False)
if exists("bridge"): save(clean(load("bridge")), "bridge", 1080)
if exists("meadow"): save(load("meadow"), "meadow", 800, False, 78)
# Машина: три ракурса с общей высотой
for i, c in enumerate(cells("car", 3, 1)): c.thumbnail((520, 520)); c.save(os.path.join(OUT, f"car{i}.webp"), quality=88, method=6)
# Лепестки: лист 4×4 по 128 px
sheet = Image.new("RGBA", (512, 512))
for i, c in enumerate(cells("petals", 4, 4)): c.thumbnail((116, 116), Image.LANCZOS); sheet.paste(c, (i % 4 * 128 + (128 - c.width) // 2, i // 4 * 128 + (128 - c.height) // 2))
sheet.save(os.path.join(OUT, "petals.webp"), quality=88, method=6)
for n, c in zip("cypress birch olive sakura fir jacaranda pomegranate palm peony lavender tulips hydrangea".split(), cells("plants", 4, 3)): c.thumbnail((420, 420)); c.save(os.path.join(OUT, n + ".webp"), quality=84, method=6)
for n, c in zip("sign banner key lamp balloon1 balloon2 jasmine doves cases".split(), cells("props", 3, 3)): c.thumbnail((640, 640)); c.save(os.path.join(OUT, n + ".webp"), quality=86, method=6); print(n, c.size)
