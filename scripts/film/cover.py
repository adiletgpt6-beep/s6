"""Живая обложка из четырёх снимков кадра 0: python cover.py КАДР БЕЗ_ПОДВЕСКИ ПОДВЕСКА ГЛУБИНА — папки, снятые shoot.py (см. LAYER и CROP).
Пишет public/deep/cover.webp, charm.webp (подвеска и место под ней) и relief.webp (близость точек, 1/м ÷ 1,5)."""
import json, os, sys
import cv2, numpy as np, OpenEXR
import grade as g

ROOT = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + "/../..") + "/public/deep/"
BOX = (0.40, 0.60, 0.60, 0.82)                                   # доли кадра: x0, x1, снизу y0, y1 — те же, что в src/deep/photo.ts


def rgba(path):
    with OpenEXR.File(path, separate_channels=True) as f:
        k = {n.split(".")[-1]: v.pixels.astype(np.float32) for n, v in f.channels().items()}
    return np.stack([k[c] for c in "RGB"], -1), k.get("A")


def save(name, im, q):
    cv2.imwrite(ROOT + name, im, [cv2.IMWRITE_WEBP_QUALITY, q]); print(name, im.shape, os.path.getsize(ROOT + name) // 1024, "КБ")


def main():
    still, bare, hang, deep = sys.argv[1:5]; book = json.load(open(f"{still}/camera.json")); full, _ = rgba(f"{still}/000.exr"); h, w = full.shape[:2]
    x0, x1, y0, y1 = (round(v) for v in (BOX[0] * w, BOX[1] * w, (1 - BOX[3]) * h, (1 - BOX[2]) * h)); size = (x1 - x0, y1 - y0)
    under, (_, alpha) = rgba(f"{bare}/000.exr")[0], rgba(f"{hang}/000.exr"); under, alpha = cv2.resize(under, size, interpolation=cv2.INTER_AREA), cv2.resize(alpha, size, interpolation=cv2.INTER_AREA)
    # Обе картинки проходят одну и ту же обработку целым кадром, иначе свечение у них разное.
    read, frame = g.read, {}
    def graded(x):
        g.read = lambda _: x.astype(np.float32); y = g.grade(still, 0, book, True); g.read = read; return y
    empty = full.copy(); soft = cv2.GaussianBlur(cv2.dilate((alpha > 0.01).astype(np.float32), np.ones((9, 9))), (0, 0), 3 * w / 1180)[..., None]; empty[y0:y1, x0:x1] = full[y0:y1, x0:x1] * (1 - soft) + under * soft
    P, B = graded(full), graded(empty); p, b, a = P[y0:y1, x0:x1], B[y0:y1, x0:x1], np.clip(alpha, 0, 1)[..., None]
    own = np.clip((p - (1 - a) * b) / np.maximum(a, 0.05), 0, 1); spread = np.where(a > 0.4, own, 0); weight = (a > 0.4).astype(np.float32); k = (0, 0), 3 * w / 1180
    ink = np.where(a > 0.4, own, cv2.GaussianBlur(spread, *k) / np.maximum(cv2.GaussianBlur(weight, *k)[..., None], 1e-3)); mask = np.clip(cv2.GaussianBlur(cv2.dilate((alpha > 0.01).astype(np.float32), np.ones((15, 15))), (0, 0), 4 * w / 1180), 0, 1)[..., None]
    both = np.concatenate([np.concatenate([np.clip(ink, 0, 1), a], -1), np.concatenate([b, mask], -1)], 1)
    save("cover.webp", (P[..., ::-1] * 255 + 0.5).astype(np.uint8), 86); save("charm.webp", (both[..., [2, 1, 0, 3]] * 255 + 0.5).astype(np.uint8), 88)
    # Глубина: просветы неба и подвеска закрашены соседями, края смягчены — сдвиг взгляда не рвёт картинку.
    d = rgba(f"{deep}/000.exr")[0][..., 0]; H = 590; W = 295; d = cv2.resize(d, (W, H), interpolation=cv2.INTER_AREA); m = np.zeros((H, W), np.uint8); hole = cv2.resize((alpha > 0.01).astype(np.uint8), (round(0.2 * W), round(0.22 * H)), interpolation=cv2.INTER_NEAREST); m[round(0.18 * H):round(0.18 * H) + hole.shape[0], round(0.4 * W):round(0.4 * W) + hole.shape[1]] = hole
    y = np.arange(H)[:, None] / H; m[((d > 1.9) | (d < 0.45)) & (y < 0.62)] = 1; m = cv2.dilate(m, np.ones((5, 5), np.uint8)); im = cv2.inpaint((np.clip(d / 1.5, 0, 1) * 255).astype(np.uint8), m, 6, cv2.INPAINT_TELEA); im = cv2.GaussianBlur(cv2.dilate(im, np.ones((3, 3), np.uint8)), (0, 0), 2.2); save("relief.webp", im, 90)


if __name__ == "__main__":
    main()
