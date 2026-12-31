"""Обработка кадров: рассветное небо, дымка, лучи сквозь лепестки, свечение, плёночная кривая и вспышка в конце.
python grade.py ПАПКА ВЫХОД [кадры] — выход .mp4 (фильм), .png/.webp (один кадр) или папка с PNG.
Готовые кадры лежат в FRAMES (по умолчанию ПАПКА/graded) и второй раз не считаются; WIDTH — ширина уменьшенной копии, CRF — сжатие."""
import json, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np, OpenEXR

cv2.setNumThreads(1)
WHITE = np.array([1.0, 0.958, 0.868], np.float32)            # цвет вспышки: тот же, что на странице
FLASH = (125, 147)                                          # кадры, за которые свет заливает экран: последний — чистый цвет вспышки
f32 = np.float32


def smooth(a, b, x):
    t = np.clip((np.asarray(x, f32) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def read(path):
    with OpenEXR.File(path, separate_channels=True) as f:
        k = {n.split(".")[-1]: v.pixels for n, v in f.channels().items()}
    return np.stack([k["R"], k["G"], k["B"]], -1).astype(f32)


# ————— небо —————
def octaves(w, h, sx, sy, n, seed):
    """Гладкий шум на карте неба, склеенный по кругу."""
    q = np.random.default_rng(seed); out = np.zeros((h, w), f32); amp = 1.0; tot = 0
    for k in range(n):
        a, b = max(3, int(sx * 2**k)), max(3, int(sy * 2**k)); g = q.normal(0, 1, (b + 3, a)).astype(f32); g = np.concatenate([g, g[:, :3]], 1); x, y = np.meshgrid(np.arange(w) / w * a + 1, np.arange(h) / h * b + 1); out += amp * cv2.remap(g, x.astype(f32), y.astype(f32), cv2.INTER_CUBIC); tot += amp * amp; amp *= 0.52
    return out / np.sqrt(tot)


def make_sky(sun, w=4096, h=2048):
    """Карта всего неба: азимут −180…180, высота 90…−90 градусов, линейный свет."""
    az, el = np.meshgrid((np.arange(w) + 0.5) / w * 360 - 180, 90 - (np.arange(h) + 0.5) / h * 180); a, e = np.radians(az), np.radians(el); d = np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], -1).astype(f32)
    s = np.radians(sun); s = np.array([np.sin(s[0]) * np.cos(s[1]), np.cos(s[0]) * np.cos(s[1]), np.sin(s[1])], f32); ang = np.degrees(np.arccos(np.clip(d @ s, -1, 1))).astype(f32); near = np.exp(-(ang / 42) ** 1.5)[..., None]
    t = np.clip(el / 46, 0, 1)[..., None].astype(f32); low = np.array([0.86, 0.42, 0.34], f32) * (1 - near) + np.array([1.45, 0.62, 0.20], f32) * near; mid = np.array([0.52, 0.36, 0.52], f32) * (1 - near) + np.array([0.95, 0.52, 0.34], f32) * near; top = np.array([0.10, 0.23, 0.60], f32) * (1 - 0.3 * near) + np.array([0.26, 0.32, 0.60], f32) * 0.3 * near
    sky = low * (1 - t) ** 3.4 + mid * 3 * t * (1 - t) ** 1.9 * 0.66 + top * (1 - (1 - t) ** 1.8); sky *= 0.92
    sky += np.array([1.0, 0.56, 0.22], f32) * (0.75 * np.exp(-((ang / 11.0) ** 1.25)))[..., None] + np.array([1.0, 0.70, 0.40], f32) * (2.6 * np.exp(-((ang / 4.4) ** 1.3)))[..., None]
    # Облака: длинные слоистые гряды, края горят золотом со стороны солнца.
    lay = np.clip(el / 40, 0, 1); n = octaves(w, h, 9, 26, 6, 5) + 0.35 * octaves(w, h, 26, 80, 4, 9); band = np.exp(-((el - 21 - 5 * np.sin(np.radians(az * 2 + 40))) / 10.5) ** 2) + 0.8 * np.exp(-((el - 41) / 9.0) ** 2) + 0.42 * np.exp(-((el - 7) / 3.4) ** 2); dens = smooth(0.62, 1.45, n * 0.86 + band * 0.92).astype(f32)
    to = np.stack([np.clip((sun[0] - az), -40, 40), np.clip(sun[1] - el, -30, 30)], -1); to /= np.linalg.norm(to, axis=-1, keepdims=True) + 1e-3; x, y = np.meshgrid(np.arange(w), np.arange(h)); shade = np.zeros((h, w), f32)
    for k in (7, 17, 32):
        shade += cv2.remap(dens, (x + to[..., 0] * k).astype(f32), (y - to[..., 1] * k).astype(f32), cv2.INTER_LINEAR) / 3
    lit = np.clip(1.15 - 1.05 * shade, 0, 1)[..., None]; g = np.exp(-(ang / 30) ** 1.2)[..., None]; body = np.array([0.50, 0.30, 0.44], f32) * (1 - lay[..., None] * 0.18); gold = np.array([1.60, 0.76, 0.40], f32) * (0.80 + 1.6 * g); col = body + (gold - body) * lit; sky += (col - sky) * (dens * 0.90 * smooth(-1, 4, el))[..., None]
    # Дымка у горизонта и земля под ним.
    haze = np.exp(-(np.clip(el, 0, None) / 5.0) ** 1.2)[..., None]; warm = np.array([0.88, 0.48, 0.38], f32) * (1 - near) + np.array([1.55, 0.74, 0.30], f32) * near; sky += (warm - sky) * haze * 0.70; sky = np.where(el[..., None] < 0, warm * 0.92, sky)
    sky += np.array([1.0, 0.80, 0.52], f32) * (46 * np.exp(-((ang / 1.15) ** 4)) + 5 * np.exp(-((ang / 2.1) ** 1.6)))[..., None]
    return sky.astype(f32)


def save_sky(sun, path):
    """Та же карта для Blender: ноль азимута смотрит вдоль +y."""
    s = make_sky(sun); s = np.roll(s, -s.shape[1] // 4, 1); OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGB": s.astype(np.float16)}).write(path)


def spot(cam, w, h, book):
    """Место солнца на экране, в пикселях."""
    a, e = np.radians(book["sun"]); s = np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)]); m = np.array(cam)[:, :3]; c = m.T @ s; k = book["k"]; x, y = c[0] / -c[2], c[1] / -c[2]; return (x / (book["wide"] * k) + 0.5) * w, h - (y - book["low"]) / (book["tall"] * k) * h


def blur(x, s):
    """Широкое размытие через уменьшенную копию."""
    k = max(1, int(s / 3)); h, w = x.shape[:2]; y = cv2.resize(x, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA) if k > 1 else x; y = cv2.GaussianBlur(y, (0, 0), s / k); return cv2.resize(y, (w, h), interpolation=cv2.INTER_CUBIC) if k > 1 else y


def tone(x):
    """Плёночная кривая: мягкие света, оттенок у ярких мест сохраняется."""
    f = lambda v: np.clip((v * (2.51 * v + 0.03)) / (v * (2.43 * v + 0.59) + 0.14), 0, 1); x = np.clip(x, 0, None); l = x.max(-1, keepdims=True) + 1e-6; a, b = f(x), f(l) * (x / l); y = a * 0.72 + b * 0.28; return np.where(y <= 0.0031308, y * 12.92, 1.055 * np.power(np.maximum(y, 1e-6), 1 / 2.4) - 0.055)


def grade(src, n, book, still=False):
    """Кадр n целиком: линейный рендер с небом → готовая картинка 0…1."""
    x = read(f"{src}/{n:03d}.exr"); h, w = x.shape[:2]; r = w / book["wide"]; cam = book["cam"][n]
    # Лучи: свет солнца тянется от него сквозь просветы.
    sx, sy = spot(cam, w, h, book); q = 2 if w > 500 else 1; W, H = w // q, h // q; light = np.maximum(np.minimum(x, 10.0).mean(-1) - 1.15, 0); xx, yy = np.meshgrid(np.arange(w), np.arange(h)); dist = np.hypot(xx - sx, yy - sy) / r; light = light * np.exp(-((dist / 34) ** 1.5)).astype(f32); L = cv2.resize(light.astype(f32), (W, H), interpolation=cv2.INTER_AREA); c = np.array([sx / q, sy / q])
    for k, z in enumerate((1.42, 1.19, 1.09, 1.044, 1.021)):
        M = np.array([[z, 0, c[0] * (1 - z)], [0, z, c[1] * (1 - z)]], f32); L = 0.5 * L + 0.5 * cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    beam = cv2.resize(cv2.GaussianBlur(L, (0, 0), 0.5 * r / q), (w, h), interpolation=cv2.INTER_CUBIC); x = x + beam[..., None] * np.array([1.0, 0.62, 0.30], f32) * 0.24
    # Свечение ярких мест.
    hot = np.minimum(np.maximum(x - 1.05, 0), 12); x = x + blur(hot, 0.9 * r) * 0.16 + blur(hot, 3.2 * r) * 0.065 * np.array([1.0, 0.86, 0.70], f32) + blur(hot, 10 * r) * 0.036 * np.array([1.0, 0.74, 0.50], f32)
    # Блик объектива виден, пока солнце открыто.
    m = np.exp(-((dist / 1.3) ** 2)); open_ = float((smooth(4, 16, x.mean(-1)) * m).sum() / (m.sum() + 1e-6))
    if open_ > 0.02:
        x = x + (np.exp(-np.abs(yy - sy) / (0.42 * r)) * np.exp(-np.abs(xx - sx) / (15 * r)) * 0.55 * open_)[..., None].astype(f32) * np.array([1.0, 0.72, 0.46], f32)
    # Вспышка: солнце растёт и заливает экран.
    k = float(np.clip((n - FLASH[0]) / (FLASH[1] - FLASH[0]), 0, 1)) if not still else 0.0
    if k > 0:
        x = x * (1 + 5.0 * k**2.2) + np.array([1.0, 0.80, 0.55], f32) * (np.exp(-dist / (6 + 95 * k**1.6)) * 7.5 * k**1.5)[..., None].astype(f32)
    y = tone(x * 0.98).astype(f32); g = y.mean(-1, keepdims=True); y = g + (y - g) * 1.07; y = y * (1 - 0.030 * (1 - y) * np.array([0.0, 0.2, -0.6], f32)); X, Y = (xx / w - 0.5) * book["wide"] / 104, (h - yy) / r / 224.178 - 0.5; y = y * (1 - 0.20 * smooth(0.30, 0.86, np.sqrt((X * 0.86) ** 2 + (Y * 0.98) ** 2)) * (1 - k))[..., None]
    if k > 0:
        y = y + (WHITE - y) * float(smooth(0.45, 1.0, k))
    return np.clip(y, 0, 1).astype(f32)


def job(z):
    src, n, book, path = z; cv2.imwrite(path, (grade(src, n, book)[..., ::-1] * 255 + 0.5).astype(np.uint8)); return n


def main():
    src, out = sys.argv[1:3]; book = json.load(open(f"{src}/camera.json")); have = sorted(int(f[:3]) for f in os.listdir(src) if f.endswith(".exr")); want = have
    if len(sys.argv) > 3:
        want = [n for p in sys.argv[3].split(",") for a, _, b in [p.partition("-")] for n in range(int(a), int(b or a) + 1) if n in have]
    if out.endswith((".png", ".webp", ".jpg")):
        im = (grade(src, want[0], book, "still" in src)[..., ::-1] * 255 + 0.5).astype(np.uint8); cv2.imwrite(out, im, [cv2.IMWRITE_WEBP_QUALITY, 84] if out.endswith("webp") else []); return
    tmp = out if not out.endswith(".mp4") else os.environ.get("FRAMES", f"{src}/graded"); os.makedirs(tmp, exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "4"))) as pool:
        list(pool.map(job, [(src, n, book, f"{tmp}/{n:03d}.png") for n in want if not os.path.exists(f"{tmp}/{n:03d}.png") or os.path.getmtime(f"{tmp}/{n:03d}.png") < os.path.getmtime(f"{src}/{n:03d}.exr")]))
    if out.endswith(".mp4"):
        size = f"{os.environ['WIDTH']}:-2:flags=lanczos:" if os.environ.get("WIDTH") else ""
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(book["fps"]), "-start_number", str(want[0]), "-i", f"{tmp}/%03d.png", "-frames:v", str(len(want)), "-vf", f"scale={size}out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryslow", "-profile:v", "high", "-level:v", "4.0", "-refs", "5", "-crf", os.environ.get("CRF", "28"), "-x264-params", "aq-mode=3", "-g", "30", "-bf", "2", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "iec61966-2-1", "-color_range", "tv", "-movflags", "+faststart", "-an", out], check=True); print(out, os.path.getsize(out) // 1024, "КБ")


if __name__ == "__main__":
    main()
