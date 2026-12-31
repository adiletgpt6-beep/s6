"""Архитектура: колонны, карнизы, окна, купола, лестницы, фонари. Фасады смотрят в +y, если не повернуть."""
from kit import *
from bl import *

# ————— материалы с рисунком: он запекается в картинку участка —————


def tex(kind, a, b, scale=4.0, bump=0.25, rough=0.85, detail=3.0, dist=0.02, name=None, **kw):
    """Шумный материал из двух цветов: штукатурка, камень, дерево, черепица."""
    name = name or f"{kind}{a}{b}{scale}"

    def make(N, L, B):
        co = N.new("ShaderNodeTexCoord")
        ramp = N.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*lin(a), 1), (*lin(b), 1)
        out = None
        if kind in ("noise", "stone"):
            n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = scale, detail
            L.new(co.outputs["Object"], n.inputs["Vector"]); out = n.outputs[0]
            ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.32, 0.68
        elif kind == "cells":
            n = N.new("ShaderNodeTexVoronoi"); n.inputs["Scale"].default_value = scale
            L.new(co.outputs["Object"], n.inputs["Vector"]); out = n.outputs[0]
            ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.0, 0.75
        elif kind == "wood":
            m = N.new("ShaderNodeMapping"); m.inputs["Scale"].default_value = kw.get("stretch", (scale, scale, scale * 0.08))
            n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 3.0, 4.0
            L.new(co.outputs["Object"], m.inputs["Vector"]); L.new(m.outputs[0], n.inputs["Vector"]); out = n.outputs[0]
            ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.3, 0.7
        L.new(out, ramp.inputs[0]); L.new(ramp.outputs[0], B.inputs["Base Color"])
        if bump:
            u = N.new("ShaderNodeBump"); u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = bump, dist
            L.new(out, u.inputs["Height"]); L.new(u.outputs[0], B.inputs["Normal"])

    return mat(name, a, rough, build=make)


def brick(a, b, mortar, w=0.42, h=0.15, gap=0.012, axis="xz", bump=0.5, offset=0.5, name=None, rough=0.85, rot=0.0):
    """Кладка: камень, кирпич, брусчатка. axis — в какой плоскости лежит рисунок."""
    name = name or f"brick{a}{b}{w}{h}{axis}{rot}"

    def make(N, L, B):
        co = N.new("ShaderNodeTexCoord"); s = N.new("ShaderNodeSeparateXYZ"); c = N.new("ShaderNodeCombineXYZ")
        L.new(co.outputs["Object"], s.inputs[0])
        if axis == "any":
            add = N.new("ShaderNodeMath"); add.operation = "ADD"
            L.new(s.outputs[0], add.inputs[0]); L.new(s.outputs[1], add.inputs[1]); L.new(add.outputs[0], c.inputs[0]); L.new(s.outputs[2], c.inputs[1])
        else:
            i = {"x": 0, "y": 1, "z": 2}
            L.new(s.outputs[i[axis[0]]], c.inputs[0]); L.new(s.outputs[i[axis[1]]], c.inputs[1])
        t = N.new("ShaderNodeTexBrick")
        t.offset = offset
        for k, v in (("Color1", a), ("Color2", b), ("Mortar", mortar)):
            t.inputs[k].default_value = (*lin(v), 1)
        t.inputs["Scale"].default_value, t.inputs["Brick Width"].default_value, t.inputs["Row Height"].default_value, t.inputs["Mortar Size"].default_value, t.inputs["Mortar Smooth"].default_value = 1.0, w, h, gap, 0.3
        L.new(c.outputs[0], t.inputs["Vector"])
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3.0; n.inputs["Detail"].default_value = 4.0
        L.new(co.outputs["Object"], n.inputs["Vector"])
        mx = N.new("ShaderNodeMix"); mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"; mx.inputs[0].default_value = 0.35
        L.new(t.outputs["Color"], mx.inputs[6]); L.new(n.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], B.inputs["Base Color"])
        g = N.new("ShaderNodeGamma"); g.inputs[1].default_value = 0.88
        L.new(mx.outputs[2], g.inputs[0]); L.new(g.outputs[0], B.inputs["Base Color"])
        if bump:
            u = N.new("ShaderNodeBump"); u.invert = True; u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = bump, 0.015
            L.new(t.outputs["Fac"], u.inputs["Height"]); L.new(u.outputs[0], B.inputs["Normal"])

    return mat(name, a, rough, build=make)


GOLD = lambda: mat("gold", "#e9b04a", 0.22, 1.0)
GLASS = lambda: mat("dayglass", "#33506a", 0.12, 0.0, 0.6)
LIT = lambda k=5.0: mat(f"litglass{k}", "#ffd79a", 0.4, glow="#ffb45a", power=k)
IRON = lambda: mat("iron", "#22262b", 0.45, 0.5)
PLASTER = lambda c="#f4e7cd": tex("noise", c, "#fffaf0", 1.3, 0.05, 0.9)
TRIM = lambda: mat("trimwhite", "#fffaf0", 0.75)
DECK = lambda: tex("noise", "#d9c39b", "#eadabb", 0.9, 0.0, 0.95, name="deck")
MARBLE = lambda: tex("noise", "#efe5d6", "#fffdf8", 2.2, 0.04, 0.55)


def column(x, y, z, h, r, seg=14):
    return move(lathe([(r * 1.5, 0), (r * 1.5, r * 0.5), (r * 1.25, r * 0.55), (r * 1.3, r * 0.9), (r, r * 1.2), (r * 0.98, h * 0.4), (r * 0.84, h - r * 1.9), (r * 0.9, h - r * 1.75), (r * 1.05, h - r * 1.3), (r * 1.42, h - r * 0.65), (r * 1.5, h - r * 0.6), (r * 1.5, h)], seg), place(x, y, z))


def bar(x0, x1, y0, y1, z0, z1, bottom=True):
    return box((x0 + x1) / 2, (y0 + y1) / 2, z0, abs(x1 - x0), abs(y1 - y0), z1 - z0, 50, bottom)


def cornice(x0, x1, y0, y1, z, h=0.42, out=0.28):
    """Карниз вокруг прямоугольника: три ступени и зубчики."""
    g = [bar(x0 - out * k, x1 + out * k, y0 - out * k, y1 + out * k, z + h * a, z + h * b) for k, a, b in ((0.35, 0, 0.35), (0.72, 0.35, 0.7), (1.0, 0.7, 1.0))]
    n = int((x1 - x0) / 0.3)
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        g.append(bar(x - 0.06, x + 0.06, y1, y1 + out * 0.62, z + h * 0.16, z + h * 0.36))
    return join(*g)


def triangle(x0, x1, y0, y1, z, h):
    """Фронтон: призма с треугольным торцом, смотрящим в +y."""
    m = (x0 + x1) / 2
    v = np.array([(x0, y1, z), (x1, y1, z), (m, y1, z + h), (x0, y0, z), (x1, y0, z), (m, y0, z + h)], float)
    return v, np.array([(0, 2, 1), (3, 4, 5), (0, 3, 5), (0, 5, 2), (1, 2, 5), (1, 5, 4), (0, 1, 4), (0, 4, 3)])


def pane(w, h, round_=False, seg=10):
    """Плоское окно в плоскости xz, лицом к +y, низ в нуле."""
    if not round_:
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
    else:
        r = w / 2
        pts = [(-r, 0), (r, 0)] + [(r * math.cos(a), h - r + r * math.sin(a)) for a in np.linspace(0, math.pi, seg)]
    v = np.array([(x, 0, z) for x, z in pts] + [(0, 0, h * 0.45)])
    n = len(pts)
    return v, np.array([(n, (i + 1) % n, i) for i in range(n)])


def frame(w, h, t, d, round_=False, seg=10):
    """Наличник вокруг окна: толщина t, вынос d."""
    if round_:
        r = w / 2
        inner = [(r, 0), (r, h - r)] + [(r * math.cos(a), h - r + r * math.sin(a)) for a in np.linspace(0, math.pi, seg)[1:-1]] + [(-r, h - r), (-r, 0)]
        k = (r + t) / r
        outer = [(r + t, 0), (r + t, h - r)] + [((r + t) * math.cos(a), h - r + (r + t) * math.sin(a)) for a in np.linspace(0, math.pi, seg)[1:-1]] + [(-r - t, h - r), (-r - t, 0)]
    else:
        inner = [(w / 2, 0), (w / 2, h), (-w / 2, h), (-w / 2, 0)]
        outer = [(w / 2 + t, 0), (w / 2 + t, h + t), (-w / 2 - t, h + t), (-w / 2 - t, 0)]
    n = len(inner)
    I, O = np.array(inner), np.array(outer)
    v = np.concatenate([np.stack([I[:, 0], np.zeros(n), I[:, 1]], 1), np.stack([I[:, 0], np.full(n, d), I[:, 1]], 1), np.stack([O[:, 0], np.full(n, d), O[:, 1]], 1), np.stack([O[:, 0], np.zeros(n), O[:, 1]], 1)])
    i = np.arange(n - 1)
    f = np.concatenate([np.stack([i + a * n, i + 1 + a * n, i + 1 + (a + 1) * n, i + (a + 1) * n], 1) for a in range(3)])
    return v, f


def window(p, x, y, z, w, h, night=False, round_=False, top=None, turn=0.0, trim=None, glass=None, bars=(2, 4), sill=True, t=0.11, lit=5.0, dense=1.0):
    """Окно с наличником, переплётом и подоконником на стене, смотрящей в +y."""
    m = place(x, y, z, turn)
    trim = trim or TRIM()
    p.solid(pane(w, h, round_), glass or (LIT(lit) if night else GLASS()), at=m @ place(0, 0.015, 0), dense=dense)
    p.solid(frame(w, h, t, 0.09, round_), trim, at=m, dense=dense)
    nx, nz = bars
    for i in range(1, nx):
        p.solid(bar(-0.018, 0.018, 0, 0.035, 0, h - (w / 2 * (1 - math.sqrt(max(0, 1 - (2 * i / nx - 1) ** 2))) if round_ else 0)), trim, at=m @ place(-w / 2 + i * w / nx, 0.01, 0), dense=dense)
    for j in range(1, nz):
        zz = j * h / nz
        if round_ and zz > h - w / 2:
            half = math.sqrt(max(0, (w / 2) ** 2 - (zz - h + w / 2) ** 2))
        else:
            half = w / 2
        p.solid(bar(-half, half, 0, 0.03, -0.016, 0.016), trim, at=m @ place(0, 0.01, zz), dense=dense)
    if sill:
        p.solid(bar(-w / 2 - t * 1.6, w / 2 + t * 1.6, 0, 0.17, -0.10, 0), trim, at=m, dense=dense)
    if top == "tri":
        p.solid(triangle(-w / 2 - t * 1.8, w / 2 + t * 1.8, 0, 0.2, h + t, w * 0.28), trim, at=m, dense=dense)
    elif top == "flat":
        p.solid(bar(-w / 2 - t * 1.7, w / 2 + t * 1.7, 0, 0.2, h + t, h + t + 0.1), trim, at=m, dense=dense)


def balustrade(p, a, b, z, h=0.62, gap=0.26, m=None, dense=0.8, seg=7):
    """Балюстрада от точки a до точки b."""
    m = m or TRIM()
    a, b = np.array(a, float), np.array(b, float)
    l = np.linalg.norm(b - a); turn = math.atan2(b[1] - a[1], b[0] - a[0]); k = place(*a, z, turn)
    p.solid(bar(0, l, -0.09, 0.09, 0, 0.10), m, at=k, dense=dense)
    p.solid(bar(0, l, -0.10, 0.10, h - 0.10, h), m, at=k, dense=dense)
    n = max(1, int(l / gap))
    one = lathe([(0.045, 0.10), (0.05, 0.16), (0.032, 0.2), (0.068, 0.3), (0.03, 0.42), (0.045, h - 0.1)], seg)
    p.solid(join(*[move(one, k @ place((i + 0.5) * l / n)) for i in range(n)]), m, True, dense)


def urn(p, x, y, z, s=1.0, flowers=True, m=None, kinds=("cluster0", "cluster1", "ivy")):
    p.solid(lathe([(0.16, 0), (0.16, 0.05), (0.07, 0.09), (0.06, 0.16), (0.16, 0.26), (0.24, 0.42), (0.27, 0.46), (0.24, 0.47), (0.2, 0.44), (0, 0.42)], 14), m or MARBLE(), True, at=place(x, y, z, 0, s))
    if flowers:
        for k in range(5):
            a = k * TAU / 4
            r = 0.13 * s if k < 4 else 0
            p.plant(kinds[k % len(kinds)], y + r * math.sin(a), x + r * math.cos(a), s * 1.05, None, z + (0.5 if k < 4 else 0.60) * s)


def steps(x0, x1, y0, y1, z0, n, m, p, widen=0.0, dense=1.0):
    """Лестница: верх у y0 на высоте z0, низ у y1."""
    d, h = (y1 - y0) / n, z0 / n
    for i in range(n):
        w = widen * (i + 1) / n
        p.solid(bar(x0 - w, x1 + w, y0, y0 + d * (i + 1), 0 if i == n - 1 else z0 - h * (i + 1), z0 - h * i, False), m, dense=dense)


def dome(profile, seg, ribs=0, depth=0.05, a0=0.0, a1=TAU):
    """Купол (или его половина) из профиля (радиус, высота), с рёбрами."""
    pr = np.array(profile, float)
    whole = abs(a1 - a0 - TAU) < 1e-6

    def fn(u, v):
        a = a0 + (a1 - a0) * u
        t = v * (len(pr) - 1)
        r, z = np.interp(t, np.arange(len(pr)), pr[:, 0]), np.interp(t, np.arange(len(pr)), pr[:, 1])
        if ribs:
            r = r * (1 + depth * (np.abs(np.cos(a * ribs / 2)) ** 0.7 - 0.5))
        return r * np.cos(a), r * np.sin(a), z

    return sheet(fn, seg if whole else seg + 1, len(pr), wrap=whole)


def onion(r, h, n=16, neck=0.62, belly=1.0):
    """Профиль луковицы высотой h."""
    t = np.linspace(0, 1, n)
    x = np.interp(t, [0, 0.08, 0.22, 0.36, 0.52, 0.68, 0.82, 0.92, 1], [neck, 0.86, 1.0 * belly, 0.98 * belly, 0.74, 0.42, 0.2, 0.09, 0.015])
    return np.stack([x * r, t * h], 1)


def lamppost(p, x, y, h=2.6, power=None, z=None, color="#22262b", two=False, turn=0.0, glow=0.9):
    z = p.z(y, x) if z is None else z
    m = mat("post" + color, color, 0.45, 0.4)
    at_ = place(x, y, z, turn)
    p.solid(lathe([(0.13, 0), (0.13, 0.08), (0.08, 0.14), (0.07, 0.4), (0.042, 0.5), (0.034, h * 0.95), (0.05, h * 0.97), (0.02, h)], 10), m, True, at=at_)
    heads = [(-0.3, h - 0.12), (0.3, h - 0.12)] if two else [(0, h)]
    if two:
        p.solid(tube(curve([(-0.3, 0, h - 0.12), (-0.2, 0, h - 0.3), (0, 0, h - 0.22), (0.2, 0, h - 0.3), (0.3, 0, h - 0.12)], 18), 0.018, 6), m, True, at=at_)
    for hx, hz in heads:
        k = at_ @ place(hx, 0, hz)
        p.solid(lathe([(0.05, 0), (0.095, 0.06), (0.10, 0.2), (0.07, 0.25)], 10), mat("lampday", "#fff3d6", 0.3, glow="#ffd89a", power=0.25) if power is None else LIT(14.0), True, at=k)
        p.solid(lathe([(0.125, 0.24), (0.10, 0.27), (0.045, 0.34), (0.015, 0.36), (0.02, 0.4), (0, 0.43)], 10), m, True, at=k)
        if power:
            q = (k @ np.array([0, 0, 0.13, 1]))[:3]
            p.lamp(q[0], q[1], q[2], power, glow=glow)
        # Лампочка сидит в стекле: сам фонарь не должен гасить свет.


def garland_line(p, a, b, drop, kinds, step=0.22, size=0.9, jitter=0.03):
    """Цветочная гирлянда провисает между двумя точками (x, y, z)."""
    a, b = np.array(a, float), np.array(b, float)
    n = max(2, int(np.linalg.norm(b - a) / step))
    for i in range(n + 1):
        t = i / n
        q = a + (b - a) * t - [0, 0, drop * 4 * t * (1 - t)] + rng.normal(0, jitter, 3)
        p.plant(kinds[i % len(kinds)], q[1], q[0], size * rng.uniform(0.85, 1.15), None, q[2], tilt=rng.uniform(-0.5, 0.5), lean=rng.uniform(-0.5, 0.5))


# ————— мелочи дороги —————


def swan(p, x, y, z, turn, s=1.0):
    """Лебедь: клюв смотрит вдоль −x своей системы, вдвоём шеи складываются в сердце."""
    m = place(x, y, z, turn, s)
    white = mat("swan", "#ffffff", 0.7)
    p.solid(sheet(lambda u, v: ((v - 0.42) * 1.25, 0.31 * np.sin(np.clip(v * 0.93 + 0.05, 0, 1) * math.pi) ** 0.7 * np.cos(u * TAU), 0.10 + 0.20 * np.sin(np.clip(v * 0.93 + 0.05, 0, 1) * math.pi) ** 0.8 * np.sin(u * TAU) + 0.30 * v**3), 16, 12, wrap=True, flip=True), white, True, 1.3, m)
    for k in (-1, 1):
        p.solid(sheet(lambda u, v: ((v - 0.28) * 0.95, k * (0.20 + 0.10 * np.sin(v * math.pi)) + k * 0.02 * np.sin(u * 9), 0.16 + 0.24 * (1 - np.abs(2 * u - 1) ** 2) * np.sin(np.clip(v + 0.08, 0, 1) * math.pi) ** 0.6 + 0.22 * v * v), 7, 8, flip=k > 0), white, True, 1.3, m)
    neck = curve([(-0.42, 0, 0.12), (-0.56, 0, 0.36), (-0.50, 0, 0.62), (-0.36, 0, 0.86), (-0.42, 0, 1.06), (-0.60, 0, 1.10), (-0.76, 0, 0.98)], 20)
    p.solid(tube(neck, np.interp(np.linspace(0, 1, 20), [0, 0.3, 0.85, 1], [0.10, 0.062, 0.05, 0.062]), 9), white, True, 1.3, m)
    p.solid(ball(-0.74, 0, 1.0, 0.085, 0.062, 0.062, 10, 8), white, True, 1.3, m)
    p.solid(move(lathe([(0.034, 0), (0.02, 0.09), (0, 0.13)], 7), m @ place(-0.80, 0, 0.97, 0, 1, -math.pi / 2 - 0.45)), mat("beak", "#e8742c", 0.5), True)
    p.solid(ball(-0.795, 0, 0.985, 0.03, 0.036, 0.024, 7, 5), mat("ink", "#20160f", 0.5), True, 1, m)


def fence(p, pts, h=0.8, gap=0.19, m=None):
    """Белый штакетник по точкам (y, x)."""
    m = m or TRIM()
    for (y0, x0), (y1, x1) in zip(pts, pts[1:]):
        l = math.hypot(y1 - y0, x1 - x0); n = max(1, int(l / gap)); a = math.atan2(y1 - y0, x1 - x0)
        for i in range(n):
            t = (i + 0.5) / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; z = p.z(y, x)
            v, f = box(0, 0, 0, 0.09, 0.022, h - 0.07, 9); tip = triangle(-0.045, 0.045, -0.011, 0.011, h - 0.07, 0.07)
            p.solid(join((v, f), tip), m, at=place(x, y, z, a), dense=0.6)
        for zz in (0.22, 0.55):
            p.solid(tube([(x0, y0, p.z(y0, x0) + zz), (x1, y1, p.z(y1, x1) + zz)], 0.022, 4), m, dense=0.5)


def bunting(p, a, b, drop, colors, n=12, size=0.26, face=None):
    """Флажки на верёвке между точками (x, y, z)."""
    a, b = np.array(a, float), np.array(b, float)
    line = np.array([a + (b - a) * t - [0, 0, drop * 4 * t * (1 - t)] for t in np.linspace(0, 1, n * 2 + 1)])
    p.solid(tube(line, 0.008, 4), mat("rope", "#e9dcc2", 0.9), dense=0.4)
    d = (b - a) / np.linalg.norm(b - a)
    for i in range(n):
        q, r, w = line[2 * i], line[2 * i + 1], line[2 * i + 2]
        l, rr = r + (q - r) * 0.72, r + (w - r) * 0.72
        tip = r - [0, 0, size]
        c = colors[i % len(colors)]
        p.solid((np.array([l, rr, tip]), np.array([[0, 1, 2], [2, 1, 0]])), mat("flag" + c, c, 0.8), dense=1.0)


def bulbs(p, a, b, drop, n=14, r=0.035, power=0.0, k=9.0, color=(1, 0.62, 0.3)):
    """Гирлянда лампочек; часть лампочек действительно светит."""
    a, b = np.array(a, float), np.array(b, float)
    line = np.array([a + (b - a) * t - [0, 0, drop * 4 * t * (1 - t)] for t in np.linspace(0, 1, n * 2 + 1)])
    p.solid(tube(line, 0.007, 4), IRON(), dense=0.4)
    for i in range(n + 1):
        q = line[2 * i]
        p.solid(ball(q[0], q[1], q[2] - r * 1.3, r, seg=7, rows=5), LIT(k), True, 0.7)
        p.spark(q[0], q[1], q[2] - r * 1.3, r * 7)
        if power and i % 3 == 1:
            p.lamp(q[0], q[1], q[2] - 0.12, power, color, 0.08)


def clay_(geos, m, voxel=0.05, smooth_n=5, keep=0.3):
    """Слитная фигурка из шаров и трубок: зверь, статуя. Возвращает сетку."""
    from people import clay
    o = clay("clay", geos, m, voxel, smooth_n, keep)
    v, f, *_ = geo_of(o)
    bpy.data.objects.remove(o)
    return v, f


def horse(p, x, y, turn, coat, mane, s=1.0, graze=False, seed=0):
    """Лошадь: голова смотрит в +y своей системы."""
    from people import limb
    m = place(x, y, p.z(y, x) - 0.02, turn, s)
    g = [ball(0, 0, 1.08, 0.27, 0.56, 0.31, 14, 10), ball(0, 0.42, 1.12, 0.24, 0.30, 0.32, 12, 8), ball(0, -0.44, 1.14, 0.265, 0.32, 0.31, 12, 8)]
    if graze:
        g += [limb([(0, 0.62, 1.16), (0, 0.92, 0.98), (0, 1.10, 0.62)], [0.21, 0.15, 0.11]), limb([(0, 1.08, 0.62), (0, 1.20, 0.38), (0, 1.27, 0.20)], [0.115, 0.095, 0.07])]
        crest = [(0, 0.55, 1.42), (0, 0.86, 1.18), (0, 1.02, 0.86), (0, 1.10, 0.66)]
        ears = (1.02, 0.70, -1.6)
    else:
        g += [limb([(0, 0.58, 1.22), (0, 0.82, 1.52), (0, 0.92, 1.84)], [0.22, 0.15, 0.115]), limb([(0, 0.92, 1.86), (0, 1.12, 1.74), (0, 1.32, 1.58)], [0.12, 0.10, 0.072])]
        crest = [(0, 0.45, 1.45), (0, 0.66, 1.64), (0, 0.80, 1.86), (0, 0.92, 1.99)]
        ears = (0.90, 1.97, 0.1)
    q = np.random.default_rng(seed)
    for sx in (-1, 1):
        for yy, k in ((0.45, 1), (-0.50, -1)):
            a = q.uniform(-0.10, 0.12)
            g.append(limb([(sx * 0.15, yy, 0.95), (sx * 0.155, yy + a * 0.5 + 0.03 * k, 0.52), (sx * 0.15, yy + a, 0.06)], [0.12, 0.062, 0.052], 9))
        g.append(limb([(sx * 0.055, ears[0], ears[1]), (sx * 0.075, ears[0] + 0.02 + 0.1 * math.sin(ears[2]), ears[1] + 0.12 * math.cos(ears[2]))], [0.03, 0.012], 7))
    p.solid(clay_(g, mat("coat" + coat, coat, 0.7), 0.042, 4, 0.22), mat("coat" + coat), True, 0.8, m)
    hair = mat("mane" + mane, mane, 0.8)
    for dx in (-0.035, 0.035):
        p.solid(tube(curve([(c[0] + dx, c[1], c[2]) for c in crest], 10), [0.05, 0.07, 0.075, 0.075, 0.07, 0.07, 0.065, 0.06, 0.05, 0.03], 7), hair, True, 0.8, m)
    p.solid(tube(curve([(0, -0.70, 1.28), (0, -0.88, 1.16), (0.03, -0.96, 0.82), (0.0, -0.90, 0.48)], 12), np.interp(np.linspace(0, 1, 12), [0, 0.2, 0.7, 1], [0.05, 0.07, 0.085, 0.02]), 8), hair, True, 0.8, m)
    for sx in (-1, 1):
        for yy in (0.45, -0.50):
            p.solid(ball(sx * 0.15, yy + 0.02, 0.06, 0.062, 0.07, 0.062, 8, 5), mat("hoof", "#3a2a20", 0.6), True, 0.6, m)
