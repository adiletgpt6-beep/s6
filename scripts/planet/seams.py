"""Стыки стран: свет на земле соседних участков плавно сходится к общему цвету.
python seams.py — правит все public/deep/*-g.webp; повторный запуск ничего не меняет."""
import json, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d

ROOT = "/home/user/s6/"
moods = json.load(open(ROOT + "src/deep/moods.json"))
length = {m["name"]: m["to"] - m["from"] for m in moods}
pic = {n: np.asarray(Image.open(f"{ROOT}public/deep/{n}-g.webp").convert("RGB")).astype(float) for n in length}


def edge(im, metre, top):
    """Цвет кромки поперёк дороги: среднее по полуметру, сглаженное на метр."""
    k = max(4, int(metre * 0.5))
    return gaussian_filter1d((im[:k] if top else im[-k:]).mean(0) + 6, im.shape[1] / 60, axis=0, mode="nearest")


changed = set()
for a, b in zip(moods, moods[1:]):
    a, b = a["name"], b["name"]
    A, B = pic[a], pic[b]
    ma, mb = A.shape[0] / length[a], B.shape[0] / length[b]
    # Верх картинки — конец участка, низ — начало.
    ea, eb = edge(A, ma, True), edge(B, mb, False)
    step = np.abs(np.log(ea / eb)).mean()
    print(f"{a:8} → {b:8} разница {100 * (np.exp(step) - 1):.0f}%")
    if step < 0.05:
        continue
    for im, m, gain, top in ((A, ma, np.sqrt(eb / ea), True), (B, mb, np.sqrt(ea / eb), False)):
        n = int(7 * m)
        t = np.linspace(0, 1, n)
        k = (1 - t * t * (3 - 2 * t))[:, None, None]
        g = np.exp(np.log(np.clip(gain, 0.55, 1.8))[None] * k)
        if top:
            im[:n] *= g
        else:
            im[-n:] *= g[::-1]
    changed |= {a, b}
for n in changed:
    p = Image.fromarray(np.clip(pic[n] + 0.5, 0, 255).astype(np.uint8))
    p.save(f"{ROOT}public/deep/{n}-g.webp", quality=82, method=6)
    p.resize((p.width // 2, p.height // 2), Image.LANCZOS).save(f"{ROOT}public/deep/{n}-g-m.webp", quality=80, method=6)
print("переписано:", len(changed))
