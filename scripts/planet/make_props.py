"""Реквизит живой сцены: парусник отсчёта, воздушные шары, птицы, кольцо, верстовой столб. python make_props.py → public/deep/props.bin"""
from arch import *
from pack import *
import flowers as fl
from car import band

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/deep")
reset(24)
out = Pack()
qr = np.random.default_rng(21)


def bloom(spots):
    """Цветы одной сеткой: (вид, матрица)."""
    objs = []
    made = {}
    for kind, m in spots:
        if kind not in made:
            made[kind] = fl.leaf_geo() if kind == "leaf" else fl.flower(kind)
        v, f, c = made[kind]
        objs.append(obj("bloom", move((v, f), m), mat("petal", rough=0.7, attr=True, sheen=0.3), True, c))
    return objs


def pack(name, objs, floor=False, ao=1.2, extra=None):
    v, f, nn, c, m, soft = gather(objs)
    shade = vertex_ao([(v, f)], floor, 40, ao)[0]
    for o in objs:
        bpy.data.objects.remove(o)
    a = np.zeros((len(v), 1)) if extra is None else extra(v)[:, None]
    return out.mesh(name, v, f, n=(np.concatenate([n8(yup(nn)), u8(soft)[:, None]], 1), "u8"), c=(np.concatenate([srgb8(c), u8(a)], 1), "u8"), m=(np.concatenate([u8(m), u8(shade)[:, None]], 1), "u8"))


# ————— парусник: смотрит вдоль +y, паруса поперёк взгляда с дороги —————
hull, trim, deck, gold = mat("hull", "#fffaf0", 0.25, 0, 0.8), mat("keel", "#1f6b5a", 0.3, 0, 0.8), mat("deckwood", "#b8824e", 0.6), mat("gold", "#e9b04a", 0.22, 1.0)
o = []
sec = [(-1.55, 0.30, 0.10, 0.62, 2.2), (-1.35, 0.50, -0.12, 0.60, 2.2), (-0.7, 0.66, -0.25, 0.56, 2.2), (0.1, 0.68, -0.28, 0.57, 2.2), (0.9, 0.52, -0.22, 0.64, 2.0), (1.45, 0.26, -0.05, 0.74, 1.9), (1.75, 0.04, 0.30, 0.82, 1.8)]
o.append(obj("s", loft(sec, 26), hull)); o.append(obj("s", loft([(y, w + 0.012, lo, lo + (hi - lo) * 0.42, 2.2) for y, w, lo, hi, _ in sec], 26, caps=False), trim))
rail = curve([(-0.30, -1.52, 0.64), (-0.52, -1.3, 0.62), (-0.68, -0.6, 0.58), (-0.69, 0.1, 0.59), (-0.53, 0.9, 0.66), (-0.27, 1.45, 0.76), (0, 1.80, 0.86), (0.27, 1.45, 0.76), (0.53, 0.9, 0.66), (0.69, 0.1, 0.59), (0.68, -0.6, 0.58), (0.52, -1.3, 0.62), (0.30, -1.52, 0.64)], 60)
o.append(obj("s", tube(rail, 0.035, 7), gold))
dk = rail[:, :2]; o.append(obj("s", (np.vstack([np.column_stack([dk * 0.97, np.full(60, 0.55)]), [[0, 0, 0.55]]]), np.array([(60, i, (i + 1) % 60) for i in range(60)])[:, ::-1]), deck))
o.append(obj("s", tube([(0, 0.35, 0.3), (0, 0.35, 4.15)], [0.055, 0.03], 9), deck)); o.append(obj("s", tube([(0, 0.35, 0.98), (0, -1.75, 0.92)], 0.035, 7), deck)); o.append(obj("s", ball(0, 0.35, 4.2, 0.07, seg=10, rows=7), gold))
for e in ((0, 1.72, 0.85), (0, -1.5, 0.66)):
    o.append(obj("s", tube([(0, 0.35, 4.05), e], 0.008, 4, False), mat("rope", "#8a6b45", 0.9)))
jib = sheet(lambda u, v: (0.16 * np.sin(u * math.pi) * (1 - v) + 0.02, 1.66 * (1 - v) + 0.42 * v - (1 - v) * u * 1.12, 0.92 + v * 2.75 + 0.02 * u), 7, 9); o.append(obj("s", jib, mat("jib", "#ffe9e6", 0.8, sheen=0.4)))
pen = sheet(lambda u, v: (0.05 * np.sin(u * 7), 0.33 - u * 0.75, 4.05 - 0.02 * u + (v - 0.5) * 0.24 * (1 - u)), 9, 3); o.append(obj("s", pen, mat("pennant", "#d9536b", 0.8)))
spots = []
for i in range(3, 57):
    p_ = rail[i]; d = np.array([p_[0], p_[1] * 0.4, 0]); d /= np.linalg.norm(d) + 1e-6
    if i % 1 == 0:
        k = ["cream", "leaf", "rose", "leaf", "jasmine", "leaf"][i % 6]; spots.append((k, fl.aim(d + [0, 0, 0.5], qr.uniform(0, TAU), {"leaf": 0.19}.get(k, 0.13), p_ + d * 0.03 - [0, 0, 0.05 + 0.10 * abs(math.sin(i * 0.52))])))
o += bloom(spots); e = pack("boat", o); e["draft"] = 0.0
# Большой парус: на нём пишут число.
SW, SH = 2.0, 2.55
v, f = sheet(lambda u, v: (0.30 * np.sin(u * math.pi) * np.sin(np.clip(v * 0.9 + 0.1, 0, 1) * math.pi) ** 0.7 + 0.05, 0.30 - u * SW * (1 - 0.10 * v), 1.04 + v * SH - 0.10 * u * v + 0.06 * np.sin(u * math.pi) * (1 - v)), 13, 13)
s_ = obj("sail", (v, f)); vv, ff, nn, *_ = geo_of(s_); bpy.data.objects.remove(s_)
uv = np.stack([1 - (0.30 - vv[:, 1]) / SW, (vv[:, 2] - 1.04) / SH], 1)
out.mesh("sail", vv, ff, n=(np.concatenate([n8(yup(nn)), np.full((len(vv), 1), 200)], 1), "u8"), t=(u8(uv), "u8"))


# ————— воздушные шары —————
def balloon(name, cols, belt):
    prof = [(0.42, 1.62), (0.60, 1.98), (1.12, 2.7), (1.68, 3.5), (1.98, 4.2), (2.05, 4.9), (1.83, 5.7), (1.28, 6.35), (0.60, 6.75), (0.0, 6.85)]
    N = 12
    objs = []
    for k in range(N):
        a0 = k * TAU / N
        g = sheet(lambda u, v: (lambda r, h, a, puff: (r * puff * np.cos(a), r * puff * np.sin(a), h))(np.interp(v * 9, range(10), [p_[0] for p_ in prof]), np.interp(v * 9, range(10), [p_[1] for p_ in prof]), a0 + u * TAU / N, 1 + 0.055 * np.sin(u * math.pi)), 3, 11)
        c = np.where(((g[0][:, 2] > 3.72) & (g[0][:, 2] < 4.3))[:, None], lin(belt), lin(cols[k % len(cols)]))
        objs.append(obj("s", g, mat("envelope", rough=0.55, attr=True, sheen=0.5), True, c))
    a = np.linspace(0, TAU, 25)
    for h, r in ((3.70, 1.80), (4.32, 2.03)):
        objs.append(obj("s", tube(np.stack([r * 1.05 * np.cos(a), r * 1.05 * np.sin(a), 0 * a + h], 1), 0.03, 4, False), gold))
    # Фестоны и кисти.
    for k in range(N):
        a0, a1 = k * TAU / N, (k + 1) * TAU / N; t = np.linspace(a0, a1, 7); r = 1.12 * 1.07
        g = curve([(math.cos(x) * r * (1.38 - 0.16 * math.sin((x - a0) / (a1 - a0) * math.pi)), math.sin(x) * r * (1.38 - 0.16 * math.sin((x - a0) / (a1 - a0) * math.pi)), 3.25 - 0.32 * math.sin((x - a0) / (a1 - a0) * math.pi)) for x in t], 6); objs.append(obj("s", tube(g, 0.045, 4, False), mat("swag", belt, 0.7)))
    objs.append(obj("s", box(0, 0, 0, 0.66, 0.66, 0.5, 9, True), mat("wicker", "#a8713f", 0.9))); objs.append(obj("s", tube([(-0.34, -0.34, 0.5), (0.34, -0.34, 0.5), (0.34, 0.34, 0.5), (-0.34, 0.34, 0.5), (-0.34, -0.34, 0.5)], 0.045, 5), mat("leatherb", "#7a4b2a", 0.6)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(obj("s", tube([(sx * 0.31, sy * 0.31, 0.5), (sx * 0.32, sy * 0.32, 1.66)], 0.012, 4, False), mat("leatherb")))
    m = mat("flame", "#ffd27a", 0.5, glow="#ffb84a", power=1.0); m["glows"] = 1
    objs.append(obj("s", lathe([(0.0, 1.05), (0.07, 1.12), (0.05, 1.3), (0.0, 1.5)], 8), m))
    objs += bloom([(["rose", "leaf", "cream", "leaf"][k % 4], fl.aim((math.cos(t), math.sin(t), 0.35), qr.uniform(0, TAU), 0.22 if k % 2 == 0 else 0.30, (0.42 * math.cos(t), 0.42 * math.sin(t), 0.42 + 0.05 * math.sin(k * 2.0)))) for k, t in enumerate(np.linspace(0, TAU, 13)[:-1])])
    # Огонь подсвечивает шар изнутри: сила зависит от высоты.
    return pack(name, objs, extra=lambda v: np.where(v[:, 2] > 1.6, smooth(6.6, 1.7, v[:, 2]) * 0.85 + 0.1, 0))


balloon("balloon0", ["#e78f96", "#fff3e2", "#d5626f", "#fff3e2"], "#fbe6b8")
balloon("balloon1", ["#5fb0b7", "#fff3e2", "#2f7f8a", "#fff3e2"], "#f0b75c")
balloon("balloon2", ["#f2b65a", "#fff3e2", "#e58a3f", "#fff3e2"], "#b2475a")


# ————— птицы: в четвёртом байте цвета — насколько точка принадлежит крылу —————
def bird(name, body, tip, tail, beak, span, thick=1.0):
    c = lin(body)
    o = [obj("s", loft([(-0.20, 0.012 * thick, -0.01, 0.012), (-0.12, 0.038 * thick, -0.035, 0.035), (0.0, 0.058 * thick, -0.055, 0.055), (0.11, 0.046 * thick, -0.035, 0.058), (0.17, 0.030 * thick, 0.0, 0.065), (0.215, 0.034 * thick, 0.008, 0.072), (0.25, 0.018 * thick, 0.022, 0.056)], 12, 2.0), mat("b" + name, body, 0.8, sheen=0.5))]
    o.append(obj("s", lathe([(0.013, 0.0), (0.007, 0.03), (0.0, 0.05)], 6), mat("beak" + name, beak, 0.5))); o[-1].data.transform(Matrix.Translation((0, 0.245, 0.036)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    for s in (-1, 1):
        o.append(obj("s", ball(s * 0.026 * thick, 0.222, 0.050, 0.0065, seg=6, rows=5), mat("eye", "#141414", 0.2)))
    o.append(obj("s", sheet(lambda u, v: ((u - 0.5) * (0.04 + 0.17 * v), -0.17 - 0.17 * v + 0.03 * np.abs(u - 0.5), 0.004 + 0.02 * np.abs(u - 0.5) * v), 7, 4), mat("tail" + name, tail, 0.8, sheen=0.5)))
    for s in (-1, 1):
        def wing(u, v):
            x = 0.03 + u * span; chord = 0.17 * (1 - u) ** 0.55 * (1 + 0.55 * np.sin(u * 2.6)) + 0.012
            lead = 0.085 + 0.055 * np.sin(u * 2.5) - 0.10 * u ** 2
            return s * x, lead - v * chord * (1 + 0.10 * np.sin(u * 26) * (v > 0.7) * u), 0.030 + 0.025 * np.sin(v * math.pi) * (1 - u) + 0.03 * np.sin(u * 2.2)
        g = sheet(wing, 13, 5, flip=s > 0)
        cc = c + (lin(tip) - c) * smooth(0.45, 1.0, np.abs(g[0][:, :1]) / span)
        o.append(obj("s", g, mat("feather", rough=0.8, attr=True, sheen=0.5), True, cc))
    return pack(name, o, extra=lambda v: np.clip((np.abs(v[:, 0]) - 0.05) / span, 0, 1), ao=0.3)


bird("dove", "#ffffff", "#ffffff", "#ffffff", "#e8a05a", 0.34)
bird("eagle", "#6b4326", "#2d1a10", "#e9dcc4", "#e8b04a", 0.52, 0.95)

# ————— обручальное кольцо: лежит в плоскости xy, камень наверху по +y —————
a = np.linspace(0, TAU, 121)
prof = [(math.cos(t) * 0.050 * (1.0 if math.cos(t) > 0 else 0.55), math.sin(t) * 0.066) for t in np.linspace(0, TAU, 17)[:-1]]
v = np.array([[(1.0 + r * (1 - 0.25 * smooth(0.5, 1, math.sin(b)))) * math.cos(b), (1.0 + r * (1 - 0.25 * smooth(0.5, 1, math.sin(b)))) * math.sin(b), z * (1 - 0.28 * float(smooth(0.6, 1, math.sin(b))))] for b in a[:-1] for r, z in prof]); k = len(prof)
i, j = np.meshgrid(np.arange(120), np.arange(k), indexing="ij"); i, j = i.ravel(), j.ravel()
o = [obj("s", (v, np.stack([i * k + j, i * k + (j + 1) % k, ((i + 1) % 120) * k + (j + 1) % k, ((i + 1) % 120) * k + j], 1)), gold)]
white = mat("pave", "#ffffff", 0.03, 0.0, 1.0)
for s in (-1, 1):
    for n in range(11):
        b = math.pi / 2 + s * (0.235 + n * 0.066); r = 0.030 - 0.0008 * n; q = np.array([1.052 * math.cos(b), 1.052 * math.sin(b), 0])
        m = fl.aim((math.cos(b), math.sin(b), 0), 0.0, 1.0, q); o.append(obj("s", move(lathe([(0.0, 0.012), (r * 0.62, 0.012), (r, 0.0), (r * 0.7, -0.016)], 8), m), white, False))
        for sz in (-1, 1):
            o.append(obj("s", ball(q[0] - s * -0.033 * math.sin(b) * 0, q[1], sz * 0.034, 0.008, seg=6, rows=4), gold))
# Корона из шести лапок.
for n in range(6):
    b = n * TAU / 6 + math.pi / 6; r0, r1 = 0.052, 0.176
    o.append(obj("s", tube(curve([(r0 * math.cos(b), 1.045, r0 * math.sin(b)), (r1 * 0.72 * math.cos(b), 1.12, r1 * 0.72 * math.sin(b)), (r1 * math.cos(b), 1.225, r1 * math.sin(b)), (r1 * 0.96 * math.cos(b), 1.262, r1 * 0.96 * math.sin(b))], 9), [0.013, 0.013, 0.013, 0.013, 0.013, 0.013, 0.013, 0.013, 0.010], 7), gold))
for h, r in ((1.085, 0.085), (1.15, 0.138)):
    o.append(obj("s", tube(np.stack([r * np.cos(a[::3]), 0 * a[::3] + h, r * np.sin(a[::3])], 1), 0.009, 6, False), gold))
pack("ring", o, ao=0.12)

# ————— верстовой столб с табличкой —————
wood, enamel = mat("signwood", "#1f5a46", 0.35, 0, 0.6), mat("enamel", "#fff8e6", 0.3, 0, 0.8)
o = [obj("s", lathe([(0.17, -0.2), (0.17, 0.16), (0.12, 0.20), (0.075, 0.26), (0.065, 2.55), (0.09, 2.6), (0.06, 2.66), (0.0, 2.68)], 14), wood), obj("s", ball(0, 0, 2.76, 0.10, seg=14, rows=9), gold)]
W, H = 0.78, 0.40
arc = [(-W, 1.55), (W, 1.55), (W, 2.1)] + [(W * math.cos(t), 2.1 + 0.30 * math.sin(t)) for t in np.linspace(0, math.pi, 15)[1:-1]] + [(-W, 2.1)]
n = len(arc); A_ = np.array(arc)
for y0, y1, g, mt in ((-0.115, -0.060, 1.075, gold), (-0.150, -0.110, 1.0, enamel)):
    c0 = np.array([0, 1.92]); B = c0 + (A_ - c0) * g
    fr = np.column_stack([B[:, 0], np.full(n, y0), B[:, 1]]); bk = np.column_stack([B[:, 0], np.full(n, y1), B[:, 1]]); vv = np.vstack([fr, bk, [[0, y0, 1.92]], [[0, y1, 1.92]]])
    o.append(obj("s", (vv, np.array([(2 * n, i, (i + 1) % n) for i in range(n)] + [(2 * n + 1, n + (i + 1) % n, n + i) for i in range(n)] + [(i, n + i, n + (i + 1) % n) for i in range(n)] + [(i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])), mt, False))
sp = []
for t in np.linspace(-1, 1, 17):
    q = np.array([t * 0.80, -0.16, 1.50 - 0.05 * (1 - t * t)]); kd = ["rose", "leaf", "cream", "leaf", "bud"][int(round((t + 1) * 8)) % 5]; sp.append((kd, fl.aim((t * 0.4, -1, 0.35 + 0.2 * qr.normal()), qr.uniform(0, TAU), 0.12 if kd != "leaf" else 0.20, q)))
for t in np.linspace(0, TAU, 13)[:-1]:
    sp.append((["leaf", "peony", "leaf", "cream"][int(t * 12 / TAU + 0.5) % 4], fl.aim((math.cos(t), math.sin(t), 0.5), qr.uniform(0, TAU), 0.17, (0.17 * math.cos(t), 0.17 * math.sin(t), 0.2))))
o += bloom(sp)
e = pack("sign", o, True); e["face"] = [0.0, 1.97, 0.152, 1.42, 0.66]
out.write(f"{OUT}/props.bin")
