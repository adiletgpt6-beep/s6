"""Салон для съёмки вступления: стекло во весь кадр, кожа, орех, хром, цветы. Только неподвижное и то, чем управляет съёмка.
Оси: x вправо, y вперёд по дороге, z вверх. Глаз гостя — в E0, рисунок размечен в rem, как страница."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../planet"))
from arch import *
import flowers as fl

E0 = np.array([0.0, -1.5, 1.30])             # глаз
K = 0.006134                                  # тангенс угла на 1rem
LOW, WIDE, TALL = -0.83, 118, 236             # нижний край кадра и его размер в rem: ровно 1 : 2
Z0, Z1 = 0.838, 1.846                         # стекло по высоте
HALF = 0.80                                   # и в стороны: стойки остаются за кадром
qr = np.random.default_rng(4)
reset(64)


def at(rx, rz, y):
    """Точка салона по месту на экране: rx — rem от середины, rz — rem от низа кадра."""
    d = y - E0[1]
    return np.array([rx * K * d, y, E0[2] + (LOW + rz * K) * d])


def yg(x, z):
    """Лобовое стекло: выгнуто наружу и наклонено к водителю."""
    return 0.02 - 0.34 * x * x - 0.20 * (z - 0.83)


def on_glass(x, z, lift=0.0):
    return np.stack(np.broadcast_arrays(x, yg(x, z) + lift, z), -1)


def off_glass(x, z):
    """Нормаль стекла наружу."""
    n = np.stack(np.broadcast_arrays(0.68 * x, 1.0, 0.20), -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


# ————— материалы —————
def leather(name, a, b, grain=300, rough=0.42, depth=0.0009):
    """Кожа: зерно, крупные мягкие заломы, потёртый блеск."""
    def make(N, L, B):
        co = N.new("ShaderNodeTexCoord")
        v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = grain
        w = N.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value, w.inputs["Detail"].default_value = 7, 5
        f = N.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value, f.inputs["Detail"].default_value = 60, 3
        r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].color, e[1].color = (*lin(a), 1), (*lin(b), 1); e[0].position, e[1].position = 0.32, 0.68
        u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = 0.55, depth
        q = N.new("ShaderNodeBump"); q.inputs["Strength"].default_value, q.inputs["Distance"].default_value = 0.35, 0.006
        m = N.new("ShaderNodeMapRange"); m.inputs[1].default_value, m.inputs[2].default_value, m.inputs[3].default_value, m.inputs[4].default_value = 0.35, 0.7, rough - 0.10, rough + 0.12
        for t in (v, w, f):
            L.new(co.outputs["Object"], t.inputs["Vector"])
        L.new(w.outputs[0], r.inputs[0]); L.new(r.outputs[0], B.inputs["Base Color"]); L.new(f.outputs[0], m.inputs[0]); L.new(m.outputs[0], B.inputs["Roughness"])
        L.new(w.outputs[0], q.inputs["Height"]); L.new(v.outputs[0], u.inputs["Height"]); L.new(q.outputs[0], u.inputs["Normal"]); L.new(u.outputs[0], B.inputs["Normal"])
        B.inputs["Coat Weight"].default_value = 0.18; B.inputs["Coat Roughness"].default_value = 0.30
    return mat(name, a, rough, build=make)


def walnut():
    """Каповый орех под лаком."""
    def make(N, L, B):
        co = N.new("ShaderNodeTexCoord"); m = N.new("ShaderNodeMapping"); m.inputs["Scale"].default_value = (5.5, 5, 15)
        d = N.new("ShaderNodeTexNoise"); d.inputs["Scale"].default_value, d.inputs["Detail"].default_value = 1.4, 3
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = 2.6, 9, 3.4
        r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
        e[0].position, e[0].color = 0.30, (*lin("#2a1108"), 1); e[1].position, e[1].color = 0.76, (*lin("#b8713a"), 1)
        for p, c in ((0.44, "#5a2b13"), (0.52, "#8a4a22"), (0.60, "#6b3518")):
            k = e.new(p); k.color = (*lin(c), 1)
        L.new(co.outputs["Object"], m.inputs["Vector"]); L.new(m.outputs[0], n.inputs["Vector"]); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], B.inputs["Base Color"])
        B.inputs["Coat Weight"].default_value = 1.0; B.inputs["Coat Roughness"].default_value = 0.045
    return mat("walnut", "#7d4221", 0.42, 0, 1.0, build=make)


def metal(name, color, rough=0.06):
    """Металл с едва заметными следами полировки."""
    def make(N, L, B):
        co = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 40, 4
        m = N.new("ShaderNodeMapRange"); m.inputs[1].default_value, m.inputs[2].default_value, m.inputs[3].default_value, m.inputs[4].default_value = 0.4, 0.75, rough, rough + 0.10
        L.new(co.outputs["Object"], n.inputs["Vector"]); L.new(n.outputs[0], m.inputs[0]); L.new(m.outputs[0], B.inputs["Roughness"])
    return mat(name, color, rough, 1.0, build=make)


def glowing(name, color, glow):
    """Подсветка приборов: силой управляет узел «life»."""
    m = mat(name, color, 0.4, glow=glow, power=0.0)
    return m


LIT = []
CREAM, SEAM, GREEN = leather("leather", "#e9d3ab", "#f7e8cb"), mat("thread", "#a8733c", 0.7), mat("paint", "#0b4630", 0.34, 0.0, 1.0)
CHROME, GOLD, WOODY = metal("chrome", "#eef0f2", 0.045), metal("gold", "#f0b24a", 0.14), walnut()
IVORY, DARK = mat("ivory", "#fff0d0", 0.22, 0, 0.9), mat("rubber", "#141313", 0.55)
stay, rigs = [], {}


def A(geo, m, smooth_=True, rig=None, colors=None):
    """rig — подвижная часть: ключ, стрелка, подвеска."""
    o = obj(rig or "s", geo, m, smooth_, colors)
    (rigs.setdefault(rig, []) if rig else stay).append(o)
    return o


# ————— проём стекла —————
def outline(n=240, grow=0.0):
    """Проём: по бокам уходит за кадр, сверху скруглён к стойкам."""
    r0, r1 = 0.09 + grow, 0.24 + grow
    pts = []
    for cx, cz, r, a0 in ((HALF - 0.24, Z1 - 0.24, r1, 0), (-HALF + 0.24, Z1 - 0.24, r1, 90), (-HALF + 0.09, Z0 + 0.09, r0, 180), (HALF - 0.09, Z0 + 0.09, r0, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, 16)):
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    p = np.array(pts + pts[:1])
    p[:, 1] += 0.030 * np.clip(1 - (p[:, 0] / HALF) ** 2, 0, 1) * (p[:, 1] > 1.4)          # верх чуть выгнут
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.linspace(0, l[-1], n)
    return np.stack([np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])], 1)


p = outline(260); A(tube(on_glass(p[:, 0], p[:, 1]), 0.0095, 10, False), DARK)
q = outline(260, 0.013); A(tube(on_glass(q[:, 0], q[:, 1], -0.013), 0.0125, 14, False), CHROME)
prof = np.array([(0.020, -0.012), (0.026, -0.030), (0.045, -0.046), (0.080, -0.060), (0.125, -0.082), (0.170, -0.125), (0.200, -0.20), (0.23, -0.34), (0.25, -0.55), (0.26, -0.9)])


def ring_normals(c):
    n = np.gradient(c, axis=0); n = np.stack([n[:, 1], -n[:, 0]], 1); n[0] = n[-1] = (n[0] + n[-1]) / 2
    return n / np.linalg.norm(n, axis=1, keepdims=True)


def surround(u, v):
    i = np.clip(np.round(u * 259).astype(int), 0, 259); c, n = outline(260)[i], ring_normals(outline(260))[i]
    t = v * (len(prof) - 1) * (1 - 0.88 * smooth(0.0, -0.7, n[..., 1]))                     # внизу рама прячется под панель
    out, y = np.interp(t, np.arange(len(prof)), prof[:, 0]), np.interp(t, np.arange(len(prof)), prof[:, 1])
    x, z = c[..., 0] + n[..., 0] * out, c[..., 1] + n[..., 1] * out
    return x, yg(c[..., 0], c[..., 1]) + y, z


A(sheet(surround, 260, 40, flip=True), CREAM)


def stitches(path, m, step=0.0085, r=0.00085):
    """Строчка: ряд коротких стежков."""
    p = np.asarray(path, float); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = int(l[-1] / step); out = []
    for k in range(n):
        s = [np.array([np.interp(l0, l, p[:, i]) for i in range(3)]) for l0 in ((k + 0.12) * step, (k + 0.5) * step, (k + 0.80) * step)]; out.append(tube(s, r, 5))
    return A(join(*out), m)


for k in (2.5, 3.3):
    c = outline(260); n = ring_normals(c); o_, y_ = np.interp(k, np.arange(len(prof)), prof[:, 0]), np.interp(k, np.arange(len(prof)), prof[:, 1])
    e = c + n * o_; keep = (n[:, 1] > 0.35) & (np.abs(e[:, 0]) < 0.72); line = np.stack([e[:, 0], yg(c[:, 0], c[:, 1]) + y_ - 0.0012, e[:, 1]], 1)[keep]
    stitches(line[np.argsort(line[:, 0])], SEAM)

# ————— верх панели: гладкая кожа с двойной строчкой —————
pad = curve([(0, 0.05, 0.800), (0, -0.03, 0.828), (0, -0.12, 0.834), (0, -0.20, 0.824), (0, -0.248, 0.796), (0, -0.262, 0.758), (0, -0.244, 0.722)], 60)[:, 1:]


def bow(x):
    return -0.126 * x * x


def pad_at(x, v):
    k = v * 59; i = np.arange(60)
    return np.stack(np.broadcast_arrays(x, np.interp(k, i, pad[:, 0]) + bow(x), np.interp(k, i, pad[:, 1])), -1)


def cushion(u, v):
    x = (u - 0.5) * 1.8; q = pad_at(x, v)
    sag = 0.0022 * noise(x * 9, v * 6) + 0.0012 * noise(x * 24, v * 15)
    return q[..., 0], q[..., 1] - sag * smooth(0.5, 1, v), q[..., 2] + sag


A(sheet(cushion, 300, 60, flip=True), CREAM)
x = np.linspace(-0.72, 0.72, 160)
for v in (0.665, 0.715):
    q = pad_at(x, v); stitches(q + [0, -0.0004, 0.0010], SEAM)
A(tube(pad_at(x, 0.69) + [0, 0.0012, -0.0012], 0.0022, 6, False), mat("crease", "#7a5a34", 0.8))

# ————— панель —————
face = curve([(0, -0.245, 0.724), (0, -0.236, 0.690), (0, -0.228, 0.640), (0, -0.228, 0.560), (0, -0.236, 0.490), (0, -0.262, 0.430), (0, -0.31, 0.37), (0, -0.37, 0.31), (0, -0.40, 0.20)], 60)[:, 1:]


def fy(x, z):
    return np.interp(-np.asarray(z, float), -face[:, 1], face[:, 0]) + bow(np.asarray(x, float))


def panel(u, v):
    x = (u - 0.5) * 1.8; z = np.interp(v * 59, np.arange(60), face[:, 1])
    return x, fy(x, z), z


A(sheet(panel, 90, 60, flip=False), GREEN)


def strip(u, v):
    x = (u - 0.5) * 1.8; z = 0.676 - v * 0.150
    return x, fy(x, z) - 0.006 - 0.0045 * np.sin(v * math.pi), z


A(sheet(strip, 120, 18, flip=False), WOODY)
for z, r in ((0.680, 0.0056), (0.522, 0.0056), (0.452, 0.0030), (0.440, 0.0030)):
    A(tube(np.stack([x, fy(x, z) - 0.008, 0 * x + z], 1), r, 12), CHROME)

FACE = lambda x, z, lift=0.0: place(x, float(fy(x, z)) - lift, z, 0, 1, 0, math.pi / 2)    # z вверх → к водителю


def dial(x, z, r, marks, name, angle):
    m = FACE(x, z, 0.022)
    A(move(lathe([(r + 0.012, -0.03), (r + 0.0135, 0.002), (r + 0.012, 0.010), (r + 0.007, 0.0150), (r + 0.002, 0.0135), (r - 0.001, 0.006), (r - 0.001, 0.0)], 96), m), CHROME)
    face_ = glowing("dialface", "#fff3d8", "#ffb45e"); LIT.append((face_, 0.55)); A(move(lathe([(r, 0.001), (0, 0.001)], 64), m), face_)
    for k, w in ((0.62, 0.0009), (0.965, 0.0007)):
        A(move(lathe([(r * k, 0.0014), (r * k - w, 0.0014)], 64), m), mat("dialline", "#a9772c", 0.4))
    for i in range(marks * 5 + 1):
        a = math.radians(225 - 270 * i / (marks * 5)); big = i % 5 == 0
        A(move(tube([(math.cos(a) * r * (0.76 if big else 0.86), math.sin(a) * r * (0.76 if big else 0.86), 0.002), (math.cos(a) * r * 0.93, math.sin(a) * r * 0.93, 0.002)], 0.0012 if big else 0.0006, 5), m), mat("ink", "#16302a", 0.5))
    t = np.linspace(0, TAU, 60); s = r * 0.0125
    h = np.stack([16 * np.sin(t) ** 3 * s, (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) * s - r * 0.36, 0 * t + 0.0016], 1)
    A(move((np.vstack([h, [[0, -r * 0.36, 0.0016]]]), np.array([(60, i, i + 1) for i in range(59)])), m), mat("heart", "#c12c46", 0.35, 0, 0.6))
    a = math.radians(angle); rig = name
    A(move(tube([(-math.cos(a) * r * 0.18, -math.sin(a) * r * 0.18, 0.0058), (math.cos(a) * r * 0.82, math.sin(a) * r * 0.82, 0.0058)], [0.0024, 0.0007], 8), m), mat("needle", "#c0261f", 0.35), rig=rig)
    A(move(lathe([(0.0, 0.0095), (0.005, 0.009), (0.007, 0.004)], 24), m), CHROME, rig=rig)
    # Выпуклое стекло ловит небо.
    A(move(lathe([(r + 0.001, 0.009), (r * 0.8, 0.0125), (r * 0.5, 0.0150), (r * 0.2, 0.0160), (0, 0.0162)], 64), m), pane_())
    pivots[name] = m[:3, 3].copy()


def pane_():
    """Тонкое стекло: видно только блик."""
    m = bpy.data.materials.get("pane")
    if m:
        return m
    m = bpy.data.materials.new("pane"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out, mix_, t, g, w = (N.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel"))
    g.inputs["Roughness"].default_value = 0.02; w.inputs["IOR"].default_value = 1.45
    L.new(w.outputs[0], mix_.inputs[0]); L.new(t.outputs[0], mix_.inputs[1]); L.new(g.outputs[0], mix_.inputs[2]); L.new(mix_.outputs[0], out.inputs[0])
    return m


pivots = {}
dial(-0.292, 0.602, 0.053, 8, "needle0", 225)
dial(-0.158, 0.602, 0.040, 4, "needle1", 200)

# Радио: светящаяся шкала, ручки, клавиши.
m = FACE(0.0, 0.602, 0.015); b9 = lambda *a: box(*a, 9)
rx = 0.012


def soft_box(x, y, z, w, h, d, r, material, rig=None):
    o = A(move(b9(x, y, z, w, h, d), m), material, rig=rig); bevel(o, r, 3, 40)
    return o


soft_box(rx, 0, 0, 0.156, 0.102, 0.008, 0.003, CHROME); soft_box(rx, 0, 0.006, 0.144, 0.090, 0.003, 0.001, mat("radio", "#2a1a10", 0.35, 0, 0.8))
scale = glowing("scale", "#ffe2a4", "#ffb055"); LIT.append((scale, 2.6)); soft_box(rx, 0.019, 0.0085, 0.124, 0.036, 0.0012, 0.0005, scale)
for i in range(25):
    x_ = rx - 0.057 + 0.00475 * i; A(move(tube([(x_, 0.008 if i % 4 else 0.005, 0.0102), (x_, 0.013 if i % 4 else 0.019, 0.0102)], 0.0005, 5), m), mat("ink"))
A(move(b9(rx + 0.018, 0.019, 0.0100, 0.0016, 0.034, 0.0009), m), mat("needle"))
for i in range(5):
    soft_box(rx - 0.048 + 0.024 * i, -0.022, 0.0085, 0.0205, 0.031, 0.010, 0.003, IVORY)
for s in (-1, 1):
    A(move(lathe([(0.0165, 0), (0.0165, 0.014), (0.0145, 0.019), (0.010, 0.0212), (0.0, 0.0216)], 48, lambda a, z: 1 + 0.035 * np.cos(a * 16)), m @ place(rx + s * 0.101, 0, 0)), IVORY); A(move(lathe([(0.0205, 0.0), (0.0205, 0.004), (0.0165, 0.006)], 40), m @ place(rx + s * 0.101, 0, 0)), CHROME)
for i in range(4):
    x_ = -0.055 + i * 0.045; m2 = FACE(x_, 0.487, 0.004)
    A(move(lathe([(0.0125, 0), (0.0125, 0.005), (0.0105, 0.009), (0.006, 0.0112), (0.0, 0.0116)], 32), m2), CHROME if i % 2 else IVORY)
# Бардачок.
c = np.array([(0.265, 0.505), (0.555, 0.505), (0.555, 0.375), (0.265, 0.375), (0.265, 0.505)]); g = np.concatenate([np.linspace(c[i], c[i + 1], 16)[:-1] for i in range(4)] + [c[:1]])
A(tube(np.stack([g[:, 0], fy(g[:, 0], g[:, 1]) - 0.001, g[:, 1]], 1), 0.0026, 6, False), DARK)
hx = np.linspace(0.34, 0.48, 24); A(tube(np.stack([hx, fy(hx, 0.455) - 0.026 * np.sin(np.linspace(0, math.pi, 24)) ** 0.45, 0 * hx + 0.455], 1), 0.0058, 12), CHROME)

# ————— руль —————
wheel = place(-0.262, -0.56, 0.475, 0, 1, 0, 1.13); a = np.linspace(0, TAU, 193); RW = 0.186
A(move(tube(np.stack([RW * np.cos(a), RW * np.sin(a), 0 * a], 1), 0.0118 + 0.0010 * np.cos(a * 32), 18, False), wheel), IVORY)
A(move(tube(np.stack([0.118 * np.cos(a), 0.118 * np.sin(a), 0 * a - 0.006], 1), 0.0040, 12, False), wheel), CHROME)
for t in (math.pi / 2, math.pi * 7 / 6, -math.pi / 6):
    for s in (-1, 1):
        n = np.array([-math.sin(t), math.cos(t), 0]) * 0.008 * s; d = np.array([math.cos(t), math.sin(t), 0])
        A(move(tube([d * 0.03 + n + [0, 0, -0.018], d * 0.10 + n + [0, 0, -0.010], d * (RW - 0.004) + n * 0.7], 0.0038, 10), wheel), CHROME)
A(move(lathe([(0.0, 0.016), (0.026, 0.014), (0.036, 0.004), (0.040, -0.010), (0.034, -0.03), (0.018, -0.05), (0.016, -0.30)], 56), wheel), CHROME)
A(move(lathe([(0.0, 0.0185), (0.022, 0.0165), (0.026, 0.0135)], 48), wheel), GREEN)

# ————— зеркало с жасмином —————
mm = at(0, 187, -0.30); w_, h_ = 0.125, 0.036


def rim_(k, y, n=97):
    t = np.linspace(0, TAU, n); c, s = np.cos(t), np.sin(t); X = k * w_ * np.sign(c) * np.abs(c) ** 0.45
    return np.stack([mm[0] + X, mm[1] + y - 0.10 * X ** 2, mm[2] + k * h_ * np.sign(s) * np.abs(s) ** 0.6], 1)


A(tube(rim_(1.0, 0.0), 0.0052, 12, False), CHROME)
e = rim_(0.985, 0.001)[:-1]; A((np.vstack([e, [mm + [0, 0.001, 0]]]), np.array([(96, (i + 1) % 96, i) for i in range(96)])), mat("mirrorface", "#f4e6df", 0.02, 1.0))
e1, e2 = rim_(1.0, 0)[:-1], rim_(0.94, 0.030)[:-1]; A((np.vstack([e1, e2]), np.array([(i, (i + 1) % 96, (i + 1) % 96 + 96, i + 96) for i in range(96)])), CHROME)
top_ = on_glass(np.array(0.0), np.array(Z1 + 0.03), -0.05); A(tube(curve([mm + [0, 0.03, 0.01], mm + [0, 0.045, 0.05], (mm + top_) / 2 + [0, 0.02, 0.05], top_ + [0, 0, 0.012]], 24), 0.0065, 14), CHROME)


def petalmat(name="flower"):
    """Живой лепесток: свет проходит насквозь."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out, ad, mx, d, t, g, c, h = (N.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeMixShader", "ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeBsdfGlossy", "ShaderNodeVertexColor", "ShaderNodeHueSaturation"))
    c.layer_name = "albedo"; mx.inputs[0].default_value = 0.5; g.inputs["Roughness"].default_value = 0.42; ad.inputs[0].default_value = 0.05; h.inputs["Saturation"].default_value = 1.35; h.inputs["Value"].default_value = 1.0
    L.new(c.outputs[0], d.inputs[0]); L.new(c.outputs[0], h.inputs["Color"]); L.new(h.outputs[0], t.inputs[0]); L.new(d.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], ad.inputs[1]); L.new(g.outputs[0], ad.inputs[2]); L.new(ad.outputs[0], out.inputs[0])
    return m


def flower(kind, m, rig=None):
    v, f, c = fl.leaf_geo() if kind == "leaf" else fl.flower(kind)
    v, f = move((v, f), m); o = A((v, f), petalmat(), True, rig, c)
    subsurf(o, 1)
    return o


hang = np.array([mm[0], mm[1] - 0.012, mm[2] - h_]); pivots["charm"] = hang
strand = curve([hang, hang + [0.006, 0, -0.05], hang + [-0.002, 0, -0.10], hang + [0.002, 0, -0.140]], 14)
A(tube(strand, 0.0012, 5), mat("cord", "#f6e3bd", 0.8), rig="charm")
for i, s in enumerate(strand[1:]):
    for k in range(3):
        t = qr.uniform(0, TAU); n = np.array([math.cos(t), -0.8, 0.25 + math.sin(t) * 0.5]); leafy = (i + k) % 4 == 0
        flower("leaf" if leafy else "jasmine", fl.aim(n, qr.uniform(0, TAU), 0.034 if leafy else 0.021, s + n * 0.006), "charm")
flower("peony", fl.aim((0, -1, 0.1), 0.3, 0.036, strand[-1] + [0, -0.008, -0.012]), "charm")
for k in range(40):
    t = k * 2.4; r_ = 0.0045 * math.sqrt(k / 40); e = strand[-1] + [r_ * math.cos(t), r_ * math.sin(t), -0.034]
    A(tube([e, e + [0.001 * math.cos(t), 0.001 * math.sin(t), -0.02], e + [0.0035 * math.cos(t), 0.0035 * math.sin(t), -0.056]], 0.0006, 4), mat("silk", "#c9425c", 0.35, sheen=0.6), rig="charm")
for x_ in np.linspace(-0.110, 0.110, 13):
    n = np.array([qr.normal(0, 0.4), -0.8, 0.8]); flower(["jasmine", "leaf", "jasmine", "bud"][int(qr.integers(4))], fl.aim(n, qr.uniform(0, TAU), 0.026, (x_, mm[1] - 0.004, mm[2] + h_ + 0.004)))

# ————— ключ —————
kx, kz, big = 0.158, 0.512, 1.72
pod = np.array([kx, float(fy(kx, kz)), kz]); ax = np.array([0.50, -0.42, 0.76]); ax /= np.linalg.norm(ax)
fwd = np.array([0.0, -1.0, 0.0]); nb = fwd - ax * ax.dot(fwd); nb /= np.linalg.norm(nb); sb = np.cross(nb, ax)
M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = sb * big, nb * big, ax * big, pod + np.array([0, -0.004, 0])     # z — вдоль ключа, y — к зрителю
A(move(lathe([(0.031, -0.03), (0.031, 0.004), (0.029, 0.009), (0.024, 0.012), (0.021, 0.013), (0.020, 0.022), (0.0175, 0.026), (0.006, 0.0265), (0.006, 0.0)], 56), M @ place(0, 0, 0, 0, 0.84)), CHROME)
key = lambda g, m_=GOLD, s=True: A(move(g, M), m_, s, rig="key")
key(tube([(0, 0, 0.0), (0, 0, 0.070)], 0.0062, 24)); key(lathe([(0.0062, 0.036), (0.0105, 0.040), (0.0105, 0.044), (0.0062, 0.048)], 32)); key(lathe([(0.0062, 0.060), (0.013, 0.066), (0.0095, 0.072), (0.0, 0.074)], 32))
c0 = 0.112
for t in (0, 1, 2):
    b_ = math.pi / 2 + t * TAU / 3 + math.pi; cc = np.array([math.cos(b_) * 0.0235, 0, c0 + math.sin(b_) * 0.0235])
    key(tube(np.stack([cc[0] + 0.0205 * np.cos(a), 0 * a, cc[2] + 0.0205 * np.sin(a)], 1), 0.0056, 16, False))
    key(tube(np.stack([cc[0] + 0.0115 * np.cos(a), 0 * a, cc[2] + 0.0115 * np.sin(a)], 1), 0.0022, 10, False))
key(move(lathe([(0.0, 0.009), (0.007, 0.007), (0.0105, 0.0), (0.007, -0.007), (0.0, -0.009)], 32), place(0, 0, c0, 0, 1, 0, math.pi / 2)), mat("gem", "#c3123a", 0.05, 0, 1.0))
satin = mat("satin", "#e27a92", 0.34, 0.0, 0.25, sheen=0.5)


def ribbon(path, w, twist=0.0, n=60):
    pth = curve(path, n); d = np.gradient(pth, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.cross(d, [0, 1.0, 0]); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
    nn = np.cross(side, d); ang = np.linspace(0, twist, n)[:, None]; side = side * np.cos(ang) + nn * np.sin(ang)
    ww = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w); j = np.linspace(-1, 1, 9)
    ruffle = 0.0016 * np.sin(np.linspace(0, 9, n))[:, None] * j[None] ** 2
    v = (pth[:, None] + side[:, None] * (ww[:, None] * j)[..., None] + np.array([0, -1.0, 0]) * (0.0035 * (1 - j**2)[None] + ruffle)[..., None]).reshape(-1, 3)
    i, k = np.meshgrid(np.arange(n - 1), np.arange(8), indexing="ij"); i, k = i.ravel(), k.ravel()
    return v, np.stack([i * 9 + k, i * 9 + k + 1, (i + 1) * 9 + k + 1, (i + 1) * 9 + k], 1)


kn = (M @ np.array([0.0, 0.007, 0.054, 1]))[:3]
for s in (-1, 1):
    A(ribbon([kn, kn + [s * 0.024, -0.012, 0.016], kn + [s * 0.046, -0.014, 0.010], kn + [s * 0.048, -0.008, -0.008], kn + [s * 0.024, -0.004, -0.010], kn], [0.004, 0.012, 0.015, 0.014, 0.010, 0.004]), satin, rig="key")
    A(ribbon([kn, kn + [s * 0.012 + 0.004, -0.014, -0.030], kn + [s * 0.026 + 0.008, -0.030, -0.070], kn + [s * 0.024 + 0.012, -0.040, -0.112]], [0.004, 0.010, 0.012, 0.0125], 0.5 * s), satin, rig="key")
A(ball(*(kn + [0, -0.006, 0]), 0.0095, 0.008, 0.0085, 24, 14), satin, rig="key")
pivots["key"], AXIS = pod, ax

# ————— букет под стеклом —————
base = np.array([0.235, -0.115, 0.862])
for k in range(22):
    t = qr.uniform(0, TAU); r_ = 0.0 if k == 0 else (0.050 if k < 8 else 0.092); n = np.array([math.cos(t) * r_ * 11, -0.62 + math.sin(t) * r_ * 5, 0.75]); n /= np.linalg.norm(n)
    kind = "peony" if k in (0, 3) else ["rose", "cream", "bud", "jasmine", "cream"][k % 5]
    flower(kind, fl.aim(n, qr.uniform(0, TAU), {"peony": 0.058, "rose": 0.042, "cream": 0.042, "bud": 0.032, "jasmine": 0.028}[kind], base + [math.cos(t) * r_ * 1.35, math.sin(t) * r_ * 0.6, 0.022 * (1 - r_ * 9)]))
for k in range(22):
    t = k * TAU / 22; n = np.array([math.cos(t), -0.35, 0.35 + 0.3 * math.sin(t * 3)]); flower("leaf", fl.aim(n, qr.uniform(0, TAU), 0.078, base + [math.cos(t) * 0.09, math.sin(t) * 0.045, -0.016]))

# ————— за спиной: тёмный салон, его отражают хром и лак —————
back = [obj("rear", patch((2.4, -3.3, -0.4), (-4.8, 0, 0), (0, 0, 3.9), 9), mat("rearwall", "#3a2418", 0.9), False),
        obj("rear", patch((0.95, -3.25, 1.75), (-1.9, 0, 0), (0, 0, 0.45), 9), mat("rearwindow", "#000000", 0.9, glow="#ffd9b0", power=0.55), False)]
for sx in (-1, 1):
    back.append(obj("rear", patch((sx * 1.6, -3.3, -0.4) if sx < 0 else (1.6, -0.2, -0.4), (0, 3.1, 0) if sx < 0 else (0, -3.1, 0), (0, 0, 2.9), 9), mat("rearwall"), False))
back.append(obj("rear", patch((-2.4, -3.3, 2.35), (4.8, 0, 0), (0, 3.1, 0), 9), mat("rearroof", "#c8ad80", 0.9), False)); back.append(obj("rear", patch((-2.4, -3.3, 0.02), (4.8, 0, 0), (0, 3.4, 0), 9), mat("rearfloor", "#2a1512", 0.95), False))
for o in back:
    o.visible_camera = False


def film_camera(wide=WIDE, tall=TALL):
    """Камера в той же точке и с тем же сдвигом объектива, что разметка страницы."""
    c = bpy.data.cameras.new("c"); c.sensor_fit, c.sensor_width = "HORIZONTAL", 36; c.lens = 36 / (wide * K); c.clip_start, c.clip_end = 0.004, 400; c.shift_y = (LOW + tall / 2 * K) / (wide * K)
    o = bpy.data.objects.new("c", c); o.location = E0; o.rotation_euler = (math.pi / 2, 0, 0); s = bpy.context.scene; s.collection.objects.link(o); s.camera = o
    return o
