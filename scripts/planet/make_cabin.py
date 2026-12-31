"""Салон для вступления: рендер Cycles с одной точки, который сайт проецирует на ту же геометрию.
python make_cabin.py [--draft] — public/deep/cabin.bin, cabin.webp, cabin-b.webp"""
import sys
from PIL import Image
from arch import *
from pack import *
import flowers as fl
from car import band, rim

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/deep")
E0 = np.array([0.0, -1.5, 1.30])            # глаз
K = 0.006134                                 # тангенс угла на 1rem
LOW, WIDE, TALL = -0.83, 124, 236            # нижний край снимка и его размер в rem
draft = "--draft" in sys.argv


def at(rx, rz, y):
    """Точка салона по месту на экране: rx — rem от середины, rz — rem от низа снимка."""
    d = y - E0[1]
    return np.array([rx * K * d, y, E0[2] + (LOW + rz * K) * d])


def yg(x, z):
    """Лобовое стекло: выгнуто наружу и наклонено к водителю."""
    return 0.02 - 0.42 * x * x - 0.20 * (z - 0.83)


def on_glass(x, z, lift=0.0):
    return np.stack([x, yg(x, z) + lift, z], -1)


# ————— контур стекла —————
W0, W1, Z0, Z1, RC = 0.405, 0.372, 0.838, 1.852, 0.13


def outline(n=160, grow=0.0):
    """Скруглённый прямоугольник, кверху уже."""
    pts = []
    half = lambda z: W0 + (W1 - W0) * (z - Z0) / (Z1 - Z0)
    r0, r1 = 0.07 + grow, RC + grow
    for cx, cz, r, a0 in ((half(Z1) - RC, Z1 - RC, r1, 0), (-half(Z1) + RC, Z1 - RC, r1, 90), (-half(Z0) + 0.07, Z0 + 0.07, r0, 180), (half(Z0) - 0.07, Z0 + 0.07, r0, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, 14)):
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    p = np.array(pts + pts[:1])
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.linspace(0, l[-1], n)
    return np.stack([np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])], 1)


def leather(name, a, b):
    """Кожа: мелкое зерно и мягкий блеск."""
    def make(N, L, B):
        co = N.new("ShaderNodeTexCoord")
        v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 420
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9
        r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*lin(a), 1), (*lin(b), 1)
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.3, 0.7
        u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = 0.28, 0.0012
        L.new(co.outputs["Object"], v.inputs["Vector"]); L.new(co.outputs["Object"], n.inputs["Vector"])
        L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], B.inputs["Base Color"]); L.new(v.outputs[0], u.inputs["Height"]); L.new(u.outputs[0], B.inputs["Normal"])
        B.inputs["Coat Weight"].default_value = 0.25; B.inputs["Coat Roughness"].default_value = 0.35
    return mat(name, a, 0.5, build=make)


def walnut():
    def make(N, L, B):
        co = N.new("ShaderNodeTexCoord"); m = N.new("ShaderNodeMapping"); m.inputs["Scale"].default_value = (3.2, 3, 34)
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = 2.2, 6, 1.4
        r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
        e[0].position, e[0].color = 0.28, (*lin("#4a2413"), 1); e[1].position, e[1].color = 0.74, (*lin("#b06a35"), 1); k = e.new(0.5); k.color = (*lin("#7d4221"), 1)
        L.new(co.outputs["Object"], m.inputs["Vector"]); L.new(m.outputs[0], n.inputs["Vector"]); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], B.inputs["Base Color"])
    return mat("walnut", "#7d4221", 0.3, 0, 1.0, build=make)


reset(48)
CREAM, SEAM = leather("leather", "#ecd9b6", "#f8ecd4"), leather("piping", "#b9854f", "#cf9d66")
GREEN, CHROME, WOODY = mat("paint", "#0d5138", 0.32, 0.0, 0.55), mat("chrome", "#eceff2", 0.055, 1.0), walnut()
IVORY, GOLD_, DARK = mat("ivory", "#fff1d2", 0.22, 0, 0.8), mat("gold", "#eeb552", 0.16, 1.0), mat("rubber", "#1b1a1a", 0.6)
stay, moving, sets = [], {}, {}


def A(geo, m, smooth_=True, mover=None):
    o = obj("m" if mover else "s", geo, m, smooth_)
    if mover:
        moving.setdefault(mover, []).append(o)
    else:
        stay.append(o)
    return o


# ————— рама стекла, стойки, козырёк —————
p = outline(200)
ring = on_glass(p[:, 0], p[:, 1])
A(tube(ring, 0.0085, 8, False), DARK)
q = outline(200, 0.012); A(tube(on_glass(q[:, 0], q[:, 1], -0.013), 0.0125, 12, False), CHROME)
prof = np.array([(0.020, -0.012), (0.026, -0.030), (0.045, -0.046), (0.080, -0.060), (0.125, -0.082), (0.170, -0.125), (0.200, -0.20), (0.21, -0.34)])


def surround(u, v):
    i = np.clip(np.round(u * 199).astype(int), 0, 199)
    c = outline(200)[i]
    n = np.gradient(outline(200), axis=0); n = np.stack([n[:, 1], -n[:, 0]], 1); n[0] = n[-1] = (n[0] + n[-1]) / 2; n /= np.linalg.norm(n, axis=1, keepdims=True); n = n[i]
    # Внизу рама прячется под панель, а не выходит поверх приборов.
    t = v * (len(prof) - 1) * (1 - 0.84 * smooth(0.0, -0.7, n[..., 1]))
    out, y = np.interp(t, np.arange(len(prof)), prof[:, 0]), np.interp(t, np.arange(len(prof)), prof[:, 1])
    x, z = c[..., 0] + n[..., 0] * out, c[..., 1] + n[..., 1] * out
    return x, yg(c[..., 0], c[..., 1]) + y, z


A(sheet(surround, 200, 22, flip=True), CREAM)
for k, r in ((3.35, 0.0042), (5.4, 0.0042)):
    o_, y_ = np.interp(k, np.arange(len(prof)), prof[:, 0]), np.interp(k, np.arange(len(prof)), prof[:, 1])
    c = outline(200); n = np.gradient(c, axis=0); n = np.stack([n[:, 1], -n[:, 0]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)
    e = c + n * o_; keep = np.where(n[:, 1] > -0.25)[0]; cut_ = int(np.argmax(np.diff(keep))) + 1; keep = np.concatenate([keep[cut_:], keep[:cut_]]) if len(keep) and np.diff(keep).max() > 1 else keep
    A(tube(np.stack([e[:, 0], yg(c[:, 0], c[:, 1]) + y_ - 0.003, e[:, 1]], 1)[keep], r, 6, False), SEAM)

# ————— верх панели: стёганая кожа —————
pad = curve([(0, 0.03, 0.795), (0, -0.05, 0.832), (0, -0.14, 0.838), (0, -0.215, 0.822), (0, -0.262, 0.785), (0, -0.270, 0.745), (0, -0.245, 0.715)], 34)[:, 1:]
pd = np.gradient(pad, axis=0); pd /= np.linalg.norm(pd, axis=1, keepdims=True); pn = np.stack([pd[:, 1], -pd[:, 0]], 1)
if pn[12, 1] < 0:
    pn = -pn
CELL = 0.104


def quilt(u, v):
    x = (u - 0.5) * 1.30; i = np.clip(np.round(v * 33).astype(int), 0, 33)
    s = v * 5.0
    a, b = x / CELL + s, x / CELL - s                      # ромбы
    puff = np.sqrt(np.abs(np.sin(a * math.pi) * np.sin(b * math.pi)))
    h = 0.012 * puff - 0.004 + 0.004 * np.sin(np.clip(v, 0, 1) * math.pi)
    bow = -0.30 * x * x * 0.42
    return x, pad[i, 0] + pn[i, 0] * h + bow, pad[i, 1] + pn[i, 1] * h


A(sheet(quilt, 261, 34, flip=True), CREAM)
for i in range(-7, 8):
    for j in range(0, 6):
        x = (i + 0.5 * (j % 2)) * CELL; v = j / 5
        if 0.02 < v < 0.98 and abs(x) < 0.62:
            k = int(round(v * 33)); A(ball(x, pad[k, 0] - 0.126 * x * x + pn[k, 0] * -0.001, pad[k, 1] + pn[k, 1] * -0.001, 0.0062, seg=10, rows=7), SEAM)

# ————— панель —————
face = curve([(0, -0.245, 0.722), (0, -0.236, 0.690), (0, -0.228, 0.640), (0, -0.228, 0.560), (0, -0.236, 0.490), (0, -0.262, 0.430), (0, -0.31, 0.37), (0, -0.37, 0.31), (0, -0.40, 0.22)], 40)[:, 1:]


def fy(x, z):
    return float(np.interp(-z, -face[:, 1], face[:, 0])) - 0.126 * x * x


def panel(u, v):
    x = (u - 0.5) * 1.30; i = np.clip(np.round(v * 39).astype(int), 0, 39)
    return x, face[i, 0] - 0.126 * x * x, face[i, 1]


A(sheet(panel, 60, 40, flip=False), GREEN)
# Полоса ореха между двумя хромированными молдингами.
def strip(u, v):
    x = (u - 0.5) * 1.30; z = 0.672 - v * 0.142
    return x, np.interp(-z, -face[:, 1], face[:, 0]) - 0.126 * x * x - 0.006 - 0.004 * np.sin(v * math.pi), z


A(sheet(strip, 60, 12, flip=False), WOODY)
for z, r in ((0.676, 0.0052), (0.526, 0.0052), (0.455, 0.003), (0.443, 0.003)):
    x = np.linspace(-0.62, 0.62, 60); A(tube(np.stack([x, [fy(a, z) - 0.008 for a in x], 0 * x + z], 1), r, 8), CHROME)

FACE = lambda x, z, lift=0.0: place(x, fy(x, z) - lift, z, 0, 1, 0, math.pi / 2)      # z вверх → к водителю


def dial(x, z, r, marks, name, angle):
    m = FACE(x, z, 0.021)
    A(move(lathe([(r + 0.012, -0.03), (r + 0.013, 0.004), (r + 0.009, 0.012), (r + 0.003, 0.013), (r, 0.006), (r - 0.001, 0.0)], 56), m), CHROME)
    A(move(lathe([(r, 0.001), (0, 0.001)], 48), m), mat("dialface", "#fff6e0", 0.35, 0, 0.7))
    A(move(lathe([(r * 0.62, 0.0014), (r * 0.60, 0.0014)], 48), m), mat("dialline", "#b98a3c", 0.4))
    for i in range(marks * 5 + 1):
        a = math.radians(225 - 270 * i / (marks * 5)); big = i % 5 == 0
        A(move(tube([(math.cos(a) * r * (0.78 if big else 0.86), math.sin(a) * r * (0.78 if big else 0.86), 0.002), (math.cos(a) * r * 0.93, math.sin(a) * r * 0.93, 0.002)], 0.0011 if big else 0.0006, 4), m), mat("ink", "#1b3a2d", 0.5))
    # Сердце на циферблате.
    t = np.linspace(0, TAU, 40); s = r * 0.0125
    h = np.stack([16 * np.sin(t) ** 3 * s, (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) * s - r * 0.36, 0 * t + 0.0016], 1)
    A(move((np.vstack([h, [[0, -r * 0.36, 0.0016]]]), np.array([(40, i, i + 1) for i in range(39)])), m), mat("heart", "#c9445a", 0.4))
    a = math.radians(angle)
    A(move(tube([(-math.cos(a) * r * 0.16, -math.sin(a) * r * 0.16, 0.0055), (math.cos(a) * r * 0.80, math.sin(a) * r * 0.80, 0.0055)], [0.0024, 0.0008], 6), m), mat("needle", "#c0261f", 0.35), mover=name)
    A(move(lathe([(0.0, 0.009), (0.005, 0.0085), (0.007, 0.004)], 18), m), CHROME, mover=name)
    sets[name] = m[:3, 3] + np.array([0, -0.005, 0])


dial(-0.292, 0.602, 0.053, 8, "needle0", 225)
dial(-0.158, 0.602, 0.040, 4, "needle1", 200)
# Радио: шкала с тёплым светом, ручки и клавиши.
m = FACE(0.0, 0.602, 0.015)
g = round_ = lambda w, h, d, r: box(0, 0, 0, w, h, d, 9)
A(move(box(0.012, 0, 0, 0.150, 0.098, 0.006, 9), m), CHROME)
A(move(box(0.012, 0.018, 0.006, 0.122, 0.036, 0.001, 9), m), mat("scale", "#ffe3a8", 0.4, glow="#ffbf6a", power=1.1))
for i in range(23):
    x = 0.012 - 0.055 + 0.005 * i; A(move(tube([(x, 0.006 if i % 4 else 0.004, 0.0074), (x, 0.012 if i % 4 else 0.018, 0.0074)], 0.0005, 4), m), mat("ink"))
A(move(box(0.030, 0.018, 0.0072, 0.0016, 0.034, 0.0008, 9), m), mat("needle"))
for i in range(5):
    A(move(box(0.012 - 0.044 + 0.022 * i, -0.022, 0.006, 0.0185, 0.030, 0.009, 9), m), IVORY)
for s in (-1, 1):
    A(move(lathe([(0.016, 0), (0.016, 0.014), (0.013, 0.019), (0.0, 0.020)], 26, lambda a, z: 1 + 0.03 * np.cos(a * 14)), m @ place(0.012 + s * 0.094, 0, 0)), IVORY); A(move(lathe([(0.019, 0.0), (0.019, 0.004), (0.016, 0.005)], 26), m @ place(0.012 + s * 0.094, 0, 0)), CHROME)
# Бардачок и кнопки под орехом.
c = np.array([(0.265, 0.505), (0.555, 0.505), (0.555, 0.375), (0.265, 0.375), (0.265, 0.505)])
A(tube(np.array([(x, fy(x, z) - 0.002, z) for x, z in np.concatenate([np.linspace(c[i], c[i + 1], 14)[:-1] for i in range(4)] + [c[:1]])]), 0.0032, 6, False), DARK)
A(tube(curve([(0.34, fy(0.34, 0.455), 0.455), (0.35, fy(0.35, 0.455) - 0.02, 0.455), (0.41, fy(0.41, 0.455) - 0.025, 0.455), (0.47, fy(0.47, 0.455) - 0.02, 0.455), (0.48, fy(0.48, 0.455), 0.455)], 20), 0.0055, 8), CHROME)
for i in range(4):
    x = -0.055 + i * 0.045; m = FACE(x, 0.487, 0.004)
    A(move(lathe([(0.012, 0), (0.012, 0.006), (0.009, 0.010), (0.0, 0.011)], 20), m), CHROME if i % 2 else IVORY)

# ————— руль —————
wheel = place(-0.262, -0.56, 0.475, 0, 1, 0, 1.13)
a = np.linspace(0, TAU, 97); RW = 0.186
A(move(tube(np.stack([RW * np.cos(a), RW * np.sin(a), 0 * a], 1), 0.0118 + 0.0011 * np.cos(a * 32), 12, False), wheel), IVORY)
A(move(tube(np.stack([0.118 * np.cos(a), 0.118 * np.sin(a), 0 * a - 0.006], 1), 0.0042, 8, False), wheel), CHROME)
for t in (math.pi / 2, math.pi * 7 / 6, -math.pi / 6):
    for s in (-1, 1):
        n = np.array([-math.sin(t), math.cos(t), 0]) * 0.008 * s; d = np.array([math.cos(t), math.sin(t), 0])
        A(move(tube([d * 0.03 + n + [0, 0, -0.018], d * 0.10 + n + [0, 0, -0.010], d * (RW - 0.004) + n * 0.7], 0.0040, 7), wheel), CHROME)
A(move(lathe([(0.0, 0.016), (0.026, 0.014), (0.036, 0.004), (0.040, -0.010), (0.034, -0.03), (0.018, -0.05), (0.016, -0.30)], 40), wheel), CHROME)
A(move(lathe([(0.0, 0.0185), (0.022, 0.0165), (0.026, 0.0135)], 34), wheel), GREEN)
for s in (-1, 1):
    A(move(tube(np.stack([s * 0.0065 + 0.0105 * np.cos(a), 0.0105 * np.sin(a), 0 * a + 0.0195], 1), 0.0016, 6, False), wheel), GOLD_)

# ————— зеркало с жасмином —————
mm = at(0, 188, -0.30); w_, h_ = 0.115, 0.036
sup = lambda k, y: np.array([(k * w_ * np.sign(math.cos(t)) * abs(math.cos(t)) ** 0.45 + mm[0], mm[1] + y - 0.10 * (k * w_ * np.sign(math.cos(t)) * abs(math.cos(t)) ** 0.45) ** 2, mm[2] + k * h_ * np.sign(math.sin(t)) * abs(math.sin(t)) ** 0.6) for t in np.linspace(0, TAU, 73)])
A(tube(sup(1.0, 0.0), 0.0052, 8, False), CHROME)
e = sup(0.985, 0.001)[:-1]; A((np.vstack([e, [mm + [0, 0.001, 0]]]), np.array([(72, (i + 1) % 72, i) for i in range(72)])), mat("mirrorface", "#ffe9e4", 0.03, 1.0))
e2 = sup(1.0, 0.03)[:-1]; A((np.vstack([sup(1.0, 0)[:-1], e2]), np.array([(i, (i + 1) % 72, (i + 1) % 72 + 72, i + 72) for i in range(72)])), CREAM)
top_ = on_glass(np.array(0.0), np.array(Z1), -0.05); A(tube(curve([mm + [0, 0.03, 0.01], mm + [0, 0.045, 0.05], (mm + top_) / 2 + [0, 0.02, 0.05], top_ + [0, 0, 0.012]], 16), 0.0065, 10), CHROME)
bed = {}


def flower(kind, m, mover=None):
    v, f, c = fl.leaf_geo() if kind == "leaf" else fl.flower(kind)
    v, f = move((v, f), m)
    o = obj("m" if mover else "s", (v, f), mat("petal", rough=0.6, attr=True, sss=0.25), True, c)
    (moving.setdefault(mover, []) if mover else stay).append(o)


qr = np.random.default_rng(4)
hang = np.array([mm[0], mm[1] - 0.012, mm[2] - h_])
sets["charm"] = hang
strand = curve([hang, hang + [0.006, 0, -0.05], hang + [-0.002, 0, -0.10], hang + [0.002, 0, -0.135]], 14)
A(tube(strand, 0.0012, 5), mat("thread", "#f6e3bd", 0.8), mover="charm")
for i, s in enumerate(strand[1:]):
    for k in range(3):
        t = qr.uniform(0, TAU); n = np.array([math.cos(t), -0.8, 0.25 + math.sin(t) * 0.5])
        flower("jasmine" if (i + k) % 4 else "leaf", fl.aim(n, qr.uniform(0, TAU), 0.021 if (i + k) % 4 else 0.034, s + n * 0.006), "charm")
flower("peony", fl.aim((0, -1, 0.1), 0.3, 0.034, strand[-1] + [0, -0.008, -0.012]), "charm")
for k in range(16):
    t = k * TAU / 16; e = strand[-1] + [0, 0, -0.035]
    A(tube([e + [0.004 * math.cos(t), 0.004 * math.sin(t), 0], e + [0.007 * math.cos(t), 0.007 * math.sin(t), -0.045]], 0.0011, 4), mat("silk", "#d9536b", 0.5, sheen=0.5), mover="charm")
for x in np.linspace(-0.105, 0.105, 13):
    n = np.array([qr.normal(0, 0.4), -0.8, 0.8]); flower(["jasmine", "leaf", "jasmine", "bud"][int(qr.integers(4))], fl.aim(n, qr.uniform(0, TAU), 0.026, (x, mm[1] - 0.004, mm[2] + h_ + 0.004)))

# ————— ключ —————
kx, kz, big = 0.158, 0.512, 1.72
pod = np.array([kx, fy(kx, kz), kz])
ax = np.array([0.50, -0.42, 0.76]); ax /= np.linalg.norm(ax)
fwd = np.array([0.0, -1.0, 0.0]); nb = fwd - ax * ax.dot(fwd); nb /= np.linalg.norm(nb); sb = np.cross(nb, ax)
M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = sb * big, nb * big, ax * big, pod + np.array([0, -0.004, 0])     # z — вдоль ключа, y — к зрителю
A(move(lathe([(0.031, -0.03), (0.031, 0.004), (0.027, 0.010), (0.021, 0.012), (0.020, 0.022), (0.016, 0.026), (0.006, 0.026), (0.006, 0.0)], 36), M @ place(0, 0, 0, 0, 0.84)), CHROME)
key = lambda g, m_=GOLD_, s=True: A(move(g, M), m_, s, mover="key")
key(tube([(0, 0, 0.0), (0, 0, 0.070)], 0.0062, 14)); key(lathe([(0.0062, 0.036), (0.0105, 0.040), (0.0105, 0.044), (0.0062, 0.048)], 20)); key(lathe([(0.0062, 0.060), (0.013, 0.066), (0.0095, 0.072), (0.0, 0.074)], 20))
c0 = 0.112
for t in (0, 1, 2):
    b = math.pi / 2 + t * TAU / 3 + math.pi; cc = np.array([math.cos(b) * 0.0235, 0, c0 + math.sin(b) * 0.0235])
    key(tube(np.stack([cc[0] + 0.0205 * np.cos(a), 0 * a, cc[2] + 0.0205 * np.sin(a)], 1), 0.0056, 10, False))
    key(tube(np.stack([cc[0] + 0.0115 * np.cos(a), 0 * a, cc[2] + 0.0115 * np.sin(a)], 1), 0.0022, 7, False))
key(move(lathe([(0.0, 0.009), (0.007, 0.007), (0.0105, 0.0), (0.007, -0.007), (0.0, -0.009)], 24), place(0, 0, c0, 0, 1, 0, math.pi / 2)), mat("gem", "#d4294a", 0.05, 0, 1.0))
# Шёлковый бант на ключе.
silk = mat("satin", "#e58297", 0.32, 0.0, 0.3, sheen=0.6)


def ribbon(path, w, twist=0.0):
    pth = curve(path, 26); d = np.gradient(pth, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.cross(d, [0, 1.0, 0]); side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
    nn = np.cross(side, d); ang = np.linspace(0, twist, 26)[:, None]; side = side * np.cos(ang) + nn * np.sin(ang)
    ww = np.broadcast_to(np.asarray(w, float), (26,)) if np.ndim(w) == 0 else np.interp(np.linspace(0, 1, 26), np.linspace(0, 1, len(w)), w)
    j = np.linspace(-1, 1, 5)
    v = (pth[:, None] + side[:, None] * (ww[:, None] * j)[..., None] + np.array([0, -1.0, 0]) * (0.0035 * (1 - j**2))[None, :, None]).reshape(-1, 3)
    i, k = np.meshgrid(np.arange(25), np.arange(4), indexing="ij"); i, k = i.ravel(), k.ravel()
    return v, np.stack([i * 5 + k, i * 5 + k + 1, (i + 1) * 5 + k + 1, (i + 1) * 5 + k], 1)


kn = (M @ np.array([0.0, 0.007, 0.054, 1]))[:3]
for s in (-1, 1):
    A(ribbon([kn, kn + [s * 0.024, -0.012, 0.016], kn + [s * 0.046, -0.014, 0.010], kn + [s * 0.048, -0.008, -0.008], kn + [s * 0.024, -0.004, -0.010], kn], [0.004, 0.012, 0.015, 0.014, 0.010, 0.004]), silk, mover="key")
    A(ribbon([kn, kn + [s * 0.012 + 0.004, -0.014, -0.030], kn + [s * 0.026 + 0.008, -0.030, -0.070], kn + [s * 0.024 + 0.012, -0.040, -0.112]], [0.004, 0.010, 0.012, 0.0125], 0.5 * s), silk, mover="key")
A(ball(*(kn + [0, -0.006, 0]), 0.0095, 0.008, 0.0085, 16, 10), silk, mover="key")
sets["key"], axis = pod, ax

# ————— букет на панели и упавшие лепестки —————
base = np.array([0.235, -0.115, 0.862])
for k in range(20):
    t = qr.uniform(0, TAU); r = 0.0 if k == 0 else (0.050 if k < 8 else 0.088); n = np.array([math.cos(t) * r * 11, -0.62 + math.sin(t) * r * 5, 0.75]); n /= np.linalg.norm(n)
    kind = "peony" if k in (0, 3) else ["rose", "cream", "bud", "jasmine", "cream"][k % 5]
    flower(kind, fl.aim(n, qr.uniform(0, TAU), {"peony": 0.056, "rose": 0.040, "cream": 0.040, "bud": 0.032, "jasmine": 0.028}[kind], base + [math.cos(t) * r * 1.35, math.sin(t) * r * 0.6, 0.022 * (1 - r * 9)]))
for k in range(20):
    t = k * TAU / 20; n = np.array([math.cos(t), -0.35, 0.35 + 0.3 * math.sin(t * 3)]); flower("leaf", fl.aim(n, qr.uniform(0, TAU), 0.075, base + [math.cos(t) * 0.09, math.sin(t) * 0.045, -0.016]))
for k in range(12):
    x = -0.30 + 0.043 * k + qr.normal(0, 0.012); y = -0.05 - 0.13 * qr.uniform(); i = int(np.argmin(np.abs(pad[:20, 0] - y)))
    v, f = fl.petal(0.034, 0.030, 0.18, 0.1, 5, 5); g = move((v, f), place(x, y - 0.126 * x * x, pad[i, 1] + 0.014, qr.uniform(0, TAU), 1, qr.normal(0, 0.2), qr.normal(0, 0.2)))
    A(g, mat("fallen", "#f4b9c4", 0.6, sss=0.3))

# ————— свет —————
s = bpy.context.scene
sky((0.35, 0.52, 1.0), (1.0, 0.92, 0.9), (0.42, 0.33, 0.22), 1.15)
sun(-38, 47, 4.6, (1.0, 0.88, 0.70), 3.0)


def area(pos, aim, w, h, power, color):
    l = bpy.data.lights.new("area", "AREA"); l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", w, h, power, color
    o = bpy.data.objects.new("area", l); o.matrix_world = Matrix.Translation(pos) @ (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_matrix().to_4x4(); s.collection.objects.link(o)
    o.visible_camera = False; o.visible_glossy = False
    return o


area((0.25, -2.0, 2.35), (0, -0.2, 0.6), 1.5, 1.0, 26, (1, 0.92, 0.82))        # мягкий свет из-за спины
area((-1.2, -1.2, 1.5), (0, -0.2, 0.7), 0.8, 1.2, 9, (0.82, 0.90, 1.0))
# За стеклом лепестки: сквозь них свет розовый и пятнистый, их же ловит хром.
gx, gz = np.meshgrid(np.linspace(-0.55, 0.55, 45), np.linspace(0.78, 1.95, 47), indexing="ij")
for k in range(420):
    x, z = qr.uniform(-0.40, 0.40), qr.uniform(0.86, 1.84)
    if qr.uniform() < 0.30:
        continue
    v, f = fl.petal(0.095, 0.085, 0.22, 0.1, 5, 5); n = np.array([qr.normal(0, 0.35), -1, qr.normal(0, 0.35)])
    o = obj("veil", move((v, f), fl.aim(n, qr.uniform(0, TAU), 1.0, on_glass(np.array(x), np.array(z), 0.02 + 0.03 * qr.uniform()))), mat(f"veil{k % 3}", ["#f6bccb", "#fde3e4", "#e995ad"][k % 3], 0.6, sss=0.6, glow=["#f3a9bd", "#fdd8da", "#e88aa5"][k % 3], power=0.55))
    o.visible_camera = False

# За спиной — задняя часть салона с окном: её отражают хром, краска и зеркало.
back = [obj("rear", patch((2.2, -3.3, -0.4), (-4.4, 0, 0), (0, 0, 3.9), 9), mat("rearwall", "#6b4a38", 0.9), False), obj("rear", patch((0.95, -3.25, 2.545), (-1.9, 0, 0), (0, 0, 0.30), 9), mat("rearwindow", "#000000", 0.9, glow="#8fbdf0", power=0.75), False), obj("rear", patch((0.95, -3.25, 2.28), (-1.9, 0, 0), (0, 0, 0.265), 9), mat("rearfield", "#000000", 0.9, glow="#b9c77e", power=0.6), False)]
for sx in (-1, 1):
    back.append(obj("rear", patch((sx * 1.6, -3.3, -0.4) if sx < 0 else (1.6, -0.7, -0.4), (0, 2.6, 0) if sx < 0 else (0, -2.6, 0), (0, 0, 1.55), 9), mat("rearwall"), False))
back.append(obj("rear", patch((-2.2, -3.3, 3.4), (4.4, 0, 0), (0, 2.6, 0), 9), mat("rearroof", "#e8d8bd", 0.9), False)); back.append(obj("rear", patch((-2.2, -3.3, 0.05), (4.4, 0, 0), (0, 3.0, 0), 9), mat("rearfloor", "#7a3a3a", 0.95), False))
for o in back:
    o.visible_camera = False; o.visible_shadow = False; o.visible_diffuse = False

# ————— снимки —————
cam = bpy.data.cameras.new("c"); cam.sensor_fit = "HORIZONTAL"; cam.sensor_width = 36
cam.lens = 36 / (WIDE * K); cam.clip_start, cam.clip_end = 0.01, 200
mid = LOW + TALL / 2 * K
cam.shift_y = mid / (WIDE * K)
co = bpy.data.objects.new("c", cam); co.location = E0; co.rotation_euler = (math.pi / 2, 0, 0); s.collection.objects.link(co); s.camera = co
px = 5 if draft else 10
s.cycles.samples = 40 if draft else 110
s.cycles.sample_clamp_indirect = 6
s.cycles.glossy_bounces = 6
movers = [o for l in moving.values() for o in l]
for o in movers:
    o.visible_camera = False
a = render(WIDE * px, TALL * px, True)
print("снимок А")


def fill(a, solid):
    """Цвет продолжается под край: иначе вокруг стекла и хрома видна тёмная кайма."""
    import cv2
    al = a[..., 3:4]; c = np.where(al > solid, a[..., :3] / np.maximum(al, 1e-4), 0).astype(np.float32); w = (al[..., 0] > solid).astype(np.float32)
    k = np.ones((5, 5), np.float32)
    for _ in range(12):
        ws, fs = cv2.filter2D(w, -1, k), cv2.filter2D(c * 1.0, -1, k)
        new = (w == 0) & (ws > 0); c[new] = fs[new] / ws[new][:, None]; w[new] = 1
    c[w == 0] = np.array([0.35, 0.22, 0.18]); return c


rgb = tone(fill(a, 0.6), 1.0, 1.06)
Image.fromarray((rgb * 255 + 0.5).astype(np.uint8)).save(f"{OUT}/cabin.webp", quality=84, method=6)
# Подвижное — отдельным снимком: под ключом и стрелками остаётся чистая панель.
for o in movers:
    o.visible_camera = True
for o in stay:
    o.is_holdout = True
b = render(WIDE * px, TALL * px, True)
print("снимок Б")
if draft:
    al = np.clip(b[..., 3:4], 0, 1); mix_ = np.where(a[..., 3:4] > 0, a[..., :3], 0) + (1 - np.clip(a[..., 3:4], 0, 1)) * np.array([0.5, 0.75, 1.0])
    Image.fromarray((tone(mix_ * (1 - al) + b[..., :3], 1.0, 1.06) * 255 + 0.5).astype(np.uint8)).save("/tmp/claude-0/s/144521969476/scratchpad/look/cab.jpg", quality=92)
c = tone(fill(b, 0.55), 1.0, 1.06)
out = Pack(); out.book["cut"] = {}
C0 = Image.fromarray((c * 255 + 0.5).astype(np.uint8))
H = TALL * px
sheets, y = [], 0
for name, objs in moving.items():
    v = np.concatenate([np.array([co_[:] for co_ in [ve.co for ve in o.data.vertices]]) for o in objs])
    d = v[:, 1] - E0[1]; X, Y = (v[:, 0] / d / K + WIDE / 2) * px, H - ((v[:, 2] - E0[2]) / d - LOW) / K * px
    box_ = [max(0, int(X.min()) - 4), max(0, int(Y.min()) - 4), min(WIDE * px, int(X.max()) + 5), min(H, int(Y.max()) + 5)]
    sheets.append((name, box_))
wide = max(b_[2] - b_[0] for _, b_ in sheets); tall = sum(b_[3] - b_[1] for _, b_ in sheets)
S = Image.new("RGB", (wide, tall)); y = 0
for name, b_ in sheets:
    S.paste(C0.crop(b_), (0, y)); out.book["cut"][name] = [round((b_[0]) / px, 3), round((H - b_[3]) / px, 3), round((b_[2] - b_[0]) / px, 3), round((b_[3] - b_[1]) / px, 3), 0, round(1 - (y + b_[3] - b_[1]) / tall, 5), round((b_[2] - b_[0]) / wide, 5), round((b_[3] - b_[1]) / tall, 5)]; y += b_[3] - b_[1]
S.save(f"{OUT}/cabin-b.webp", quality=86, method=6)

# ————— геометрия —————


def body(objs, share):
    V, F, n = [], [], 0
    for o in objs:
        o.data.calc_loop_triangles(); t = len(o.data.loop_triangles)
        if t > 700 and share < 1:
            d = o.modifiers.new("d", "DECIMATE"); d.ratio = max(share, 500 / t); bake_mods(o); o.data.calc_loop_triangles()
        me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); f = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", f)
        V.append(v.reshape(-1, 3)); F.append(f.reshape(-1, 3) + n); n += len(V[-1])
    return np.concatenate(V), np.concatenate(F)


out.mesh("shell", *body(stay, 0.42))
for name, objs in moving.items():
    v, f = body(objs, 0.6); e = out.mesh(name, v - sets[name], f); e["pivot"] = yup(sets[name]).round(5).tolist()
out.book["axis"] = yup(axis).round(5).tolist()
q = outline(48, 0.006); v = np.vstack([on_glass(q[:-1, 0], q[:-1, 1]), [on_glass(np.array(0.0), np.array(1.33))]])
out.book["glass"] = {"w0": W0, "w1": W1, "z0": Z0, "z1": Z1, "bend": [0.02, -0.42, -0.20, 0.83]}
out.book["view"] = {"eye": yup(E0).tolist(), "k": K, "low": LOW, "wide": WIDE, "tall": TALL}
out.book["keyhole"] = yup(M[:3, 3] + ax * 0.10 * big).round(4).tolist()
# Лепестки для копий: три формы и листок.
for k, (l, w, cup, curl, nu, nv, notch) in enumerate(((1.0, 0.92, 0.20, 0.10, 5, 5, 0.16), (1.0, 0.72, 0.30, 0.18, 5, 5, 0.0), (1.0, 1.05, 0.14, 0.05, 5, 5, 0.06))):
    v, f = fl.petal(l, w, cup, curl, nu, nv, notch); v = v - [0.5, 0, 0]
    o = obj("pet", (v, f)); vv, ff, nn, *_ = geo_of(o); bpy.data.objects.remove(o)
    out.mesh(f"petal{k}", vv, ff, n=(np.concatenate([n8(yup(nn)), np.full((len(vv), 1), 255)], 1), "u8"), t=(u8(np.stack([vv[:, 0] + 0.5, vv[:, 1] + 0.5], 1)), "u8"))
out.write(f"{OUT}/cabin.bin")
