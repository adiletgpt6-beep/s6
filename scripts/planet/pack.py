"""Упаковка геометрии для сайта: байтовые плоскости разностей и gzip. Читает src/deep/pack.ts."""
import gzip, json, struct
import numpy as np
from kit import *


def yup(v):
    """Blender (x, y вперёд, z вверх) → сайт (x, y вверх, z назад)."""
    v = np.asarray(v, float)
    return np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)


def srgb8(c):
    c = np.clip(np.asarray(c, float), 0, None)
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return np.round(np.clip(c, 0, 1) * 255).astype(int)


def u8(c):
    return np.round(np.clip(np.asarray(c, float), 0, 1) * 255).astype(int)


def n8(n):
    return np.round(np.asarray(n, float) * 127).astype(int) + 128


def solid(v, f):
    a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
    return f[a > 1e-9]


def tidy(f):
    """Номера точек в порядке, в котором их спрашивают треугольники."""
    flat = f.ravel()
    used, first = np.unique(flat, return_index=True)
    order = used[np.argsort(first)]
    inv = np.zeros(int(flat.max()) + 1, int)
    inv[order] = np.arange(len(order))
    return order, inv[f]


def near_order(v, f):
    """Соседние треугольники рядом: разности меньше, сжатие лучше."""
    c = v[f].mean(1)
    lo, size = c.min(0), np.ptp(c, 0) + 1e-6
    q = np.minimum(((c - lo) / size * 64).astype(int), 63)
    code = np.zeros(len(q), int)
    for b in range(6):
        for a in range(3):
            code |= ((q[:, a] >> b) & 1) << (3 * b + a)
    return f[np.argsort(code, kind="stable")]


class Pack:
    def __init__(self):
        self.blob, self.book = bytearray(), {}

    def keep(self, a, kind):
        a = np.asarray(a)
        a = a.reshape(len(a), -1)
        n, k = a.shape
        d = np.diff(a.astype(np.int64), axis=0, prepend=0)
        if kind == "u8":
            raw = (d & 255).astype(np.uint8).T.tobytes()
        else:
            if kind == "index":
                d = np.where(d >= 0, d * 2, -d * 2 - 1)
            d = d & (0xFFFFFFFF if kind == "index" else 0xFFFF)
            raw = b"".join(((d >> (8 * b)) & 255).astype(np.uint8).T.tobytes() for b in range(4 if kind == "index" else 2))
        at = len(self.blob)
        self.blob.extend(raw)
        return [kind, at, n, k]

    def mesh(self, name, v, f, lo=None, size=None, sort=True, flat=False, **planes):
        """planes: имя → (данные по вершинам, вид). flat — координаты уже как на сайте."""
        v = np.asarray(v, float) if flat else yup(v)
        f = solid(v, np.asarray(f))
        if sort:
            f = near_order(v, f)
        order, f = tidy(f)
        p = v[order]
        lo = p.min(0) if lo is None else np.asarray(lo, float)
        size = np.maximum(np.ptp(p, 0), 1e-4) if size is None else np.asarray(size, float)
        e = {"lo": lo.round(4).tolist(), "size": size.round(4).tolist(), "p": self.keep(np.round((p - lo) / size * 65535).astype(int), "u16"), "i": self.keep(f.reshape(-1, 1), "index")}
        for k, (a, kind) in planes.items():
            e[k] = self.keep(np.asarray(a)[order], kind)
        self.book[name] = e
        print(f"  {name}: точек {len(order)}, треугольников {len(f)}")
        return e

    def write(self, path):
        head = json.dumps(self.book, separators=(",", ":")).encode()
        head += b" " * (-len(head) % 4)
        data = struct.pack("<I", len(head)) + head + bytes(self.blob)
        packed = gzip.compress(data, 9, mtime=0)
        open(path, "wb").write(packed)
        print(f"{path}: {len(data) // 1024} КБ, сжато {len(packed) // 1024} КБ")
