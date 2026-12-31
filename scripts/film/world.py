"""Рассвет за стеклом: дорога, аллея цветущих вишен, цветочная арка и машина пары впереди. y — вперёд от нашего стекла."""
from petals import *
import flora

CACHE = os.environ.get("FILM_CACHE", "/tmp/s6-film-car.blend"); START = 8.6      # где машина пары в начале


def drive(t):
    """Путь машины пары: сначала катится медленно, потом разгоняется к арке."""
    return START + 0.5 * t + 0.9 * float(np.clip(t - 1.35, 0, None)) ** 1.8
ARCH = 17.0                                                                 # цветочная арка на дороге
wr = np.random.default_rng(21); outside = []


def bend_x(y):
    """Дорога мягко уходит влево, к солнцу."""
    y = np.asarray(y, float); return -0.0052 * np.clip(y - 6, 0, None) ** 1.75


def hill(x, y):
    """Высота земли: у дороги ровно, дальше мягкие холмы; за горизонтом земля уходит вниз."""
    d = np.abs(np.asarray(x, float) - bend_x(y)); far = smooth(3.0, 16, d); return far * (0.35 + 0.55 * fbm(np.asarray(x) / 9, np.asarray(y) / 9)) + smooth(12, 60, d) * 3.0 * (fbm(np.asarray(x) / 26 + 4, np.asarray(y) / 26) + 0.35) - 0.0011 * np.clip(y, 0, None) ** 2


def put(o):
    outside.append(o); return o


def leafmat():
    """Листва и цветы на просвет: солнце стоит за ними."""
    m = bpy.data.materials.new("foliage"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    out, mx, d, t, c, h = (N.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfDiffuse", "BsdfTranslucent", "VertexColor", "HueSaturation")); c.layer_name = "albedo"; mx.inputs[0].default_value = 0.52; h.inputs["Saturation"].default_value, h.inputs["Value"].default_value = 1.15, 1.25
    L.new(c.outputs[0], d.inputs[0]); L.new(c.outputs[0], h.inputs["Color"]); L.new(h.outputs[0], t.inputs[0]); L.new(d.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m


GREENERY, made = leafmat(), {}


def plant(kind, x, y, k=1.0, z=None, turn=None, tilt=0.0, lean=0.0):
    if kind not in made:
        v, f, _, c, _ = flora.model(kind); o = obj("model-" + kind, (v, f), GREENERY, True, c); o.hide_render = o.hide_viewport = True; made[kind] = o.data
    o = bpy.data.objects.new(kind, made[kind]); o.matrix_world = Matrix(place(x, y, float(hill(x, y)) if z is None else z, wr.uniform(0, TAU) if turn is None else turn, k, tilt, lean).tolist()); bpy.context.scene.collection.objects.link(o); return put(o)


def fluff(kind, n=5200, size=(0.10, 0.17)):
    """Пена цветов поверх кроны: настоящие лепестки на просвет, одна сетка на все деревья этого вида."""
    v, f, _, c, _ = flora.model(kind); q = np.random.default_rng(5); tri = v[f[:, :3]]; e = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); area = np.linalg.norm(e, axis=1); m = c[f[:, 0]]; pink = (m[:, 0] > m[:, 1] * 1.12) & (m[:, 0] > 0.35) & (tri[:, :, 2].mean(1) > 1.7); mid = v[c[:, 0] > 0.35].mean(0) if pink.any() else v.mean(0)
    k = q.choice(np.where(pink)[0], n, p=area[pink] / area[pink].sum()); w = q.dirichlet([1, 1, 1], n)[..., None]; P = (tri[k] * w).sum(1); out = P - mid; out /= np.linalg.norm(out, axis=1, keepdims=True); P = P + out * q.uniform(0.0, 0.10, n)[:, None]
    _, loc, uv, col = scatter("fluff", P, q.uniform(*size, n), q, 4); R = qmat(qmul(facing(out + q.normal(0, 0.55, (n, 3))), quat(np.tile([0, 0, 1.0], (n, 1)), q.uniform(0, TAU, n)))); o = flakes("model-fluff", np.einsum("nij,nkj->nki", R, loc) + P[:, None], 4, uv, col); o.hide_render = o.hide_viewport = True; made["fluff" + kind] = o.data


def ground():
    u, v = np.meshgrid(np.linspace(-1, 1, 180), np.linspace(0, 1, 260), indexing="ij"); y = 0.4 + 118 * v**1.6; x = bend_x(y) + (0.30 * u + 0.70 * u**3) * (10 + 60 * v); z = hill(x, y); p = np.stack([x, y, z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(179), np.arange(259), indexing="ij"); i, j = i.ravel(), j.ravel(); f = np.stack([i * 260 + j, (i + 1) * 260 + j, (i + 1) * 260 + j + 1, i * 260 + j + 1], 1)
    d = np.abs(p[:, 0] - bend_x(p[:, 1])); g = lin("#5d7a2e") + (lin("#b9b64e") - lin("#5d7a2e")) * smooth(-0.5, 0.6, fbm(p[:, 0] / 3, p[:, 1] / 3))[:, None]
    put(obj("earth", (p, f), mat("earth", rough=0.95, attr=True), True, g))
    y = np.concatenate([np.linspace(0.4, 40, 400), np.linspace(40.5, 118, 90)]); u = np.linspace(-1, 1, 15); U, Y = np.meshgrid(u, y); X = bend_x(Y) + U * 2.35; Z = -0.0011 * Y**2 + 0.035 * (1 - np.abs(U) ** 3); q = np.stack([X, Y, Z], -1).reshape(-1, 3); n = len(u)
    i, j = np.meshgrid(np.arange(len(y) - 1), np.arange(n - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); put(obj("road", (q, np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], 1)), cobbles(), True))
    for s in (-1, 1):
        yy = np.linspace(0.6, 60, 240); put(obj("kerb", tube(np.stack([bend_x(yy) + s * 2.42, yy, 0.02 - 0.0011 * yy**2], 1), 0.085, 8), mat("kerb", "#e8dcc6", 0.8)))
    carpet()


def cobbles():
    """Светлая брусчатка: камни чуть разного тона, на низком солнце блестят округлые спинки."""
    def make(N, L, B):
        co = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (7.4, 7.4, 7.4); L.new(co.outputs["Object"], mp.inputs[0]); w = N.new("ShaderNodeTexVoronoi"); w.feature = "DISTANCE_TO_EDGE"; w.inputs["Randomness"].default_value = 0.9; w.inputs["Scale"].default_value = 1; c = N.new("ShaderNodeTexVoronoi"); c.inputs["Randomness"].default_value = 0.9; c.inputs["Scale"].default_value = 1
        L.new(mp.outputs[0], w.inputs["Vector"]); L.new(mp.outputs[0], c.inputs["Vector"]); r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.02, 0.10; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*lin("#b39c78"), 1), (*lin("#e6d3b2"), 1); L.new(w.outputs[0], r.inputs[0])
        h = N.new("ShaderNodeHueSaturation"); sp = N.new("ShaderNodeSeparateColor"); L.new(c.outputs["Color"], sp.inputs[0]); m = N.new("ShaderNodeMapRange"); m.inputs[3].default_value, m.inputs[4].default_value = 0.78, 1.14; L.new(sp.outputs[0], m.inputs[0]); L.new(m.outputs[0], h.inputs["Value"]); L.new(r.outputs[0], h.inputs["Color"]); L.new(h.outputs[0], B.inputs["Base Color"])
        q = N.new("ShaderNodeMapRange"); q.inputs[1].default_value, q.inputs[2].default_value = 0.0, 0.22; L.new(w.outputs[0], q.inputs[0]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 0.7, 0.02; L.new(q.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], B.inputs["Normal"])
    m = mat("cobbles", "#e0cda9", 0.55); N, L = m.node_tree.nodes, m.node_tree.links; make(N, L, next(n for n in N if n.type == "BSDF_PRINCIPLED")); return m


def scatter(name, P, size, q, S=5, moving=False):
    """Россыпь лепестков одной сеткой: места, размеры и повороты заданы."""
    n = len(P); forms = [shape(S, q) for _ in range(16)]; k = q.integers(0, 16, n); loc = np.stack([forms[i][0] for i in k]); uv = np.stack([forms[i][1] for i in k]); col = hues(uv, n, q); return n, loc * np.asarray(size)[:, None, None], uv, col


def flakes(name, pts, S, uv, col, vel=None):
    n = len(pts); f = (grid(S)[None] + (np.arange(n) * S * S)[:, None, None]).reshape(-1, 4); o = obj(name, (pts.reshape(-1, 3), f), bpy.data.materials["petal"], True, col.reshape(-1, 3)); leaf = np.concatenate([uv, np.zeros((*uv.shape[:2], 1))], -1).reshape(-1, 3).astype(np.float32); o.data.attributes.new("leaf", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", leaf.ravel())
    if vel is not None:
        o.data.attributes.new("velocity", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", vel.reshape(-1, 3).astype(np.float32).ravel())
    return o


def carpet(n=9000):
    """Лепестки на дороге: гуще у краёв, посередине две колеи."""
    q = np.random.default_rng(31); y = 1.0 + 44 * q.uniform(size=n) ** 1.7; u = np.sign(q.uniform(-1, 1, n)) * q.uniform(size=n) ** 0.55; track = np.minimum(np.abs(np.abs(u * 2.3) - 0.76) / 0.2, 1); keep = q.uniform(size=n) < 0.25 + 0.75 * track; y, u = y[keep], u[keep]; P = np.stack([bend_x(y) + u * 2.32, y, -0.0011 * y**2 + 0.045 + 0.03 * q.uniform(size=len(y))], 1)
    m, loc, uv, col = scatter("carpet", P, q.uniform(0.05, 0.085, len(P)), q); up = np.tile([0, 0, 1.0], (m, 1)) + q.normal(0, 0.28, (m, 3)); R = qmat(qmul(facing(up), quat(np.tile([0, 0, 1.0], (m, 1)), q.uniform(0, TAU, m)))); put(flakes("carpet", np.einsum("nij,nkj->nki", R, loc) + P[:, None], 5, uv, col))


class Drift:
    """Лепестки в воздухе над дорогой: ветер несёт их навстречу, за машиной они взлетают вихрем."""
    def __init__(self, n=2600):
        q = np.random.default_rng(77); self.n = n; self.y = q.uniform(1.4, 40, n); self.P = np.stack([q.normal(0, 1, n) * (0.7 + 0.085 * self.y), self.y, 0.15 + np.abs(q.normal(0, 1, n)) * (0.9 + 0.055 * self.y)], 1); self.k, self.loc, self.uv, self.col = scatter("air", self.P, q.uniform(0.06, 0.12, n), q); self.ax = q.normal(0, 1, (n, 3)); self.w = q.uniform(1.5, 7, n) * np.sign(q.normal(size=n)); self.p = q.uniform(0, TAU, (n, 3)); self.f = q.uniform(0.7, 2.2, (n, 3)); self.w0 = q.uniform(0.6, 1.5, n)
        p, v = self.at(0); self.o = put(flakes("air", p, 5, self.uv, self.col, v)); self.o["moves"] = 1

    def centre(self, t):
        w = 0.35 * t + 1.7 * float(np.clip(t - 1.2, 0, None)) ** 1.4; c = self.P + np.stack([0 * self.w0, -w * self.w0, 0.10 * t * self.w0], 1); c = c + 0.22 * np.sin(self.p + self.f * t * 1.6) * [1, 0.7, 0.8]; c[:, 0] += bend_x(np.clip(c[:, 1], 0, None))
        s = drive(t) - 2.6 - c[:, 1]; near = np.exp(-((s - 1.6) / 2.2) ** 2) * np.exp(-np.abs(c[:, 0] - bend_x(drive(t))) * 0.6) * smooth(1.2, 2.2, t); a = self.p[:, 0] + t * 5; c[:, 2] = np.maximum(c[:, 2] + near * (0.55 + 0.5 * np.sin(a)), 0.06); c[:, 0] += near * 0.6 * np.cos(a); return c

    def at(self, t, h=1 / 60):
        c = self.centre(t); v = (self.centre(t + h) - self.centre(t - h)) / (2 * h); R = qmat(quat(self.ax, self.w * t + self.p[:, 1])); r = np.einsum("nij,nkj->nki", R, self.loc); ax = self.ax / np.linalg.norm(self.ax, axis=1, keepdims=True); return r + c[:, None], v[:, None] + np.cross((ax * self.w[:, None])[:, None], r)

    def pose(self, t):
        p, v = self.at(t); me = self.o.data; me.vertices.foreach_set("co", p.reshape(-1, 3).astype(np.float32).ravel()); me.attributes["velocity"].data.foreach_set("vector", v.reshape(-1, 3).astype(np.float32).ravel()); me.update()


def bonnet():
    """Наш капот: глянцевый, в нём отражается небо; на носу два сердца."""
    def top(u, v):
        y = 0.16 + 1.62 * v; w = 0.74 - 0.10 * v**2; s = (u - 0.5) * 2; x = s * w; crown = 0.090 * (1 - np.abs(s) ** 2.6); ridge = 0.022 * np.exp(-((s / 0.10) ** 2)); return x, y, 0.735 - 0.055 * v**2.2 - 0.20 * smooth(0.86, 1.0, v) + crown + ridge
    put(obj("bonnet", sheet(top, 90, 60), GREEN)); y = np.linspace(0.2, 1.70, 50); put(obj("bonnet", tube(np.stack([0 * y, y, 0.735 - 0.055 * ((y - 0.16) / 1.62) ** 2.2 + 0.118], 1), 0.0065, 10), CHROME))
    t = np.linspace(0, TAU, 80); h = np.stack([16 * np.sin(t) ** 3, 0 * t, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], 1) * 0.0040
    for s in (-1, 1):
        put(obj("mascot", tube(h @ np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.0]]) + [s * 0.040, 1.60, 0.895], 0.0065, 12, False), GOLD))
    put(obj("mascot", lathe([(0.0, 0.0), (0.030, 0.0), (0.020, 0.012), (0.008, 0.030), (0.006, 0.05), (0, 0.05)], 32), CHROME)).location = (0, 1.60, 0.785)
    for k in range(260):
        s_, v = wr.uniform(-1, 1), wr.uniform(0.02, 0.92); x, y, z = top(np.array(s_ / 2 + 0.5), np.array(v)); v_, uv = shape(8, wr); g = move((v_ * wr.uniform(0.05, 0.08), grid(8)), place(float(x), float(y), float(z) + 0.010, wr.uniform(0, TAU), 1, wr.normal(0, 0.3), wr.normal(0, 0.3))); put(obj("lying", g, bpy.data.materials["petal"], True, hues(uv[None], 1, wr)[0]))


def arch_(y0):
    """Арка из роз и глицинии: сквозь неё идёт дорога."""
    cx = float(bend_x(y0)); r = 3.05
    for a in np.linspace(0.02, math.pi - 0.02, 150):
        for kind, lift, k, deep in (("ivy", wr.normal(0, 0.05), 1.4, 0.45), (("cluster0", "cluster1", "cluster0", "cluster1")[int(wr.integers(4))], wr.uniform(0.04, 0.20), wr.uniform(1.5, 2.2), 0.45), (("peony", "cluster1", "rose")[int(wr.integers(3))], wr.uniform(-0.12, 0.16), wr.uniform(1.6, 2.4), -0.5)):
            x, z = cx - r * math.cos(a) * (1 + lift / r), 1.9 + 2.7 * math.sin(a) + lift; plant(kind, x, y0 + (wr.uniform(-0.45, 0.45) if deep > 0 else deep + wr.uniform(-0.12, 0.05)), k, z + float(hill(cx, y0)), None, wr.normal(0, 0.6), wr.normal(1.1 if deep < 0 else 0, 0.35))
    for s in (-1, 1):
        for k in range(46):
            plant(["ivy", "cluster0", "cluster1"][k % 3], cx + s * r + wr.normal(0, 0.13), y0 + wr.uniform(-0.4, 0.4), wr.uniform(1.1, 1.7), wr.uniform(0, 1.95) + float(hill(cx, y0)), None, wr.normal(0, 0.9), wr.normal(0, 0.9))
    for a in np.linspace(0.12, math.pi - 0.12, 40):
        plant("wisteria", cx - (r - 0.1) * math.cos(a), y0 + wr.uniform(-0.35, 0.35), wr.uniform(0.8, 1.35), 1.85 + 2.55 * math.sin(a) + float(hill(cx, y0)))


def grove():
    for kind in ("cherry0", "cherry1"):
        fluff(kind)
    for s in (-1, 1):
        for k, y in enumerate(np.arange(3.2, 66, 4.3)):
            x = float(bend_x(y)) + s * (4.7 + wr.uniform(-0.3, 0.5)); kind = f"cherry{(k + (s > 0)) % 2}"; tree = plant(kind, x, y + wr.normal(0, 0.5), wr.uniform(1.0, 1.3))
            if y < 34:
                o = bpy.data.objects.new("fluff", made["fluff" + kind]); o.matrix_world = tree.matrix_world.copy(); bpy.context.scene.collection.objects.link(o); put(o)
            if k % 2 == 0:
                plant(["linden0", "cherry1", "birch0", "cherry0"][(k // 2) % 4], x + s * wr.uniform(4, 7), y + 2, wr.uniform(1.2, 1.7))
        for k in range(26):
            y = wr.uniform(24, 100); plant(["far_green", "far_pink", "far_green"][k % 3], float(bend_x(y)) + s * wr.uniform(12, 42), y, wr.uniform(1.3, 2.4))
        for k in range(1500):
            y = 1.6 + 46 * wr.uniform() ** 1.5; x = float(bend_x(y)) + s * (2.45 + wr.exponential(1.7)); plant(["tuft", "tuft", "daisy", "poppy", "tuft", "pink", "tuft", "lavender", "tuft", "corn"][k % 10], x, y, wr.uniform(1.0, 1.9))
        for k in range(16):
            y = wr.uniform(4, 40); plant(["rosebush", "whitebush"][k % 2], float(bend_x(y)) + s * wr.uniform(3.2, 7), y, wr.uniform(0.8, 1.3))


def couple():
    """Кабриолет с парой: собирается один раз и хранится рядом с кадрами."""
    if not os.path.exists(CACHE):
        import car
        old = set(bpy.data.objects); b, bvh, whole = car.body(); car.chrome_parts(bvh)
        for x, y in ((car.TRACK, car.FRONT), (-car.TRACK, car.FRONT), (car.TRACK, car.REAR), (-car.TRACK, car.REAR)):
            for o in car.wheel():
                o.matrix_world = Matrix(place(x, y, car.R, 0 if x > 0 else math.pi).tolist()); o["wheel"] = [float(x), float(y), float(car.R)]
        car.interior(bvh); car.lines(bvh); car.luggage(bvh); car.trail(); car.plates(); before = set(bpy.data.objects); _, wave, pivot, crown = car.crew(); car.plant(car.garland(bvh) + car.bouquet() + crown); new = [o for o in bpy.data.objects if o not in old and not o.hide_render]
        for o in new:
            o["arm"] = 1 if o in wave else 0; o["pivot"] = [float(c) for c in pivot]
        bpy.data.libraries.write(CACHE, set(new), fake_user=True)
        for o in list(bpy.data.objects):
            if o not in old:
                bpy.data.objects.remove(o)
    with bpy.data.libraries.load(CACHE) as (a, b):
        b.objects = a.objects
    wheels = {}; e = bpy.data.objects.new("couple", None); arm = bpy.data.objects.new("arm", None); bpy.context.scene.collection.objects.link(e); bpy.context.scene.collection.objects.link(arm); arm.parent = e; piv = None
    for o in b.objects:
        bpy.context.scene.collection.objects.link(o); o.use_fake_user = False
        if o.get("arm"):
            piv = Vector(o["pivot"]); arm.location = piv; o.parent = arm; o.matrix_parent_inverse = Matrix.Translation(-piv)
        elif o.get("wheel"):
            w = tuple(round(c, 4) for c in o["wheel"])
            if w not in wheels:
                h = wheels[w] = bpy.data.objects.new("hub", None); bpy.context.scene.collection.objects.link(h); h.parent = e; h.location = w
            o.parent = wheels[w]; o.matrix_parent_inverse = Matrix.Translation(-Vector(w))
        else:
            o.parent = e
        put(o); o["moves"] = 1
    # На номере сердце вместо цифр: фильм один для всех пар.
    a = np.linspace(0, TAU, 60, endpoint=False); h = np.stack([16 * np.sin(a) ** 3, 0 * a, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)], 1) * 0.0029; v = np.concatenate([[[0, -2.366, 0.522]], h + [0, -2.366, 0.525], h * 1.0 + [0, -2.350, 0.525]]); n = len(a); k = np.arange(n); j = (k + 1) % n
    o = put(obj("plate", (v, np.concatenate([np.stack([0 * k, 1 + k, 1 + j, 1 + j], 1), np.stack([1 + k, 1 + n + k, 1 + n + j, 1 + j], 1)])), mat("heart", "#b3202e", 0.35))); o.parent = e; o["moves"] = 1
    return e, arm, list(wheels.values())


def pose_car(e, arm, hubs, t, key):
    """Машина катится по изгибу дороги, колёса крутятся, невеста машет рукой."""
    y = drive(t); x = float(bend_x(y)); a = math.atan2(-(float(bend_x(y + 0.5)) - float(bend_x(y - 0.5))), 1.0); e.location = (x + 0.12, y, -0.0011 * y * y + 0.03 + 0.008 * math.sin(t * 9)); e.rotation_euler = (-0.0022 * y + 0.004 * math.sin(t * 7), 0.006 * math.sin(t * 5), a); arm.rotation_euler = (0, 0.16 + 0.40 * math.sin(t * 8.5), 0)
    for o in (e, arm):
        o.keyframe_insert("rotation_euler", frame=key)
    e.keyframe_insert("location", frame=key)
    for h in hubs:
        h.rotation_euler = (-(y - START) / 0.345, 0, 0); h.keyframe_insert("rotation_euler", frame=key)


def dove_geo():
    """Голубь: тело, хвост и два крыла; четвёртый столбец — насколько точка принадлежит крылу."""
    G = [loft([(-0.20, 0.012 * 1.0, -0.01, 0.012), (-0.12, 0.038 * 1.0, -0.035, 0.035), (0.0, 0.058 * 1.0, -0.055, 0.055), (0.11, 0.046 * 1.0, -0.035, 0.058), (0.17, 0.030 * 1.0, 0.0, 0.065), (0.215, 0.034 * 1.0, 0.008, 0.072), (0.25, 0.018 * 1.0, 0.022, 0.056)], 12, 2.0), sheet(lambda u, v: ((u - 0.5) * (0.04 + 0.17 * v), -0.17 - 0.17 * v + 0.03 * np.abs(u - 0.5), 0.004 + 0.02 * np.abs(u - 0.5) * v), 7, 4)]
    for s in (-1, 1):
        def wing(u, v, s=s):
            x = 0.03 + u * 0.40; chord = 0.18 * (1 - u) ** 0.5 * (1 + 0.55 * np.sin(u * 2.6)) + 0.012; lead = 0.085 + 0.055 * np.sin(u * 2.5) - 0.10 * u ** 2; return s * x, lead - v * chord * (1 + 0.10 * np.sin(u * 26) * (v > 0.7) * u), 0.030 + 0.025 * np.sin(v * math.pi) * (1 - u) + 0.03 * np.sin(u * 2.2)
        G.append(sheet(wing, 13, 5, flip=s > 0))
    v, f = join(*G); return v, f, np.clip((np.abs(v[:, 0]) - 0.05) / 0.40, 0, 1)


class Doves:
    """Стая взлетает с обочин, когда машина подъезжает к арке."""
    def __init__(self, n=11):
        q = np.random.default_rng(8); self.v, f, self.k = dove_geo(); self.n = n; side = np.where(np.arange(n) % 2 == 0, -1, 1); y = ARCH + q.uniform(-6.2, 0.5, n); self.p0 = np.stack([bend_x(y) + side * q.uniform(1.6, 3.4, n), y, q.uniform(0.3, 1.6, n)], 1); self.vel = np.stack([-side * q.uniform(0.2, 1.3, n), q.uniform(1.8, 3.8, n), q.uniform(1.7, 2.9, n)], 1); self.go = 2.35 + q.uniform(0, 0.55, n); self.w, self.ph, self.size = q.uniform(24, 31, n), q.uniform(0, TAU, n), q.uniform(1.3, 1.8, n)
        m = len(self.v); F = np.concatenate([f] * n) + np.repeat(np.arange(n) * m, len(f))[:, None]; p, v = self.at(0); self.o = put(obj("doves", (p.reshape(-1, 3), F), GREENERY, True, np.tile([0.93, 0.91, 0.90], (n * m, 1)))); self.o["moves"] = 1; self.o.data.attributes.new("velocity", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", v.reshape(-1, 3).astype(np.float32).ravel())

    def shape(self, t):
        a = np.clip(t - self.go, 0, None); c = self.p0 + self.vel * (a**1.35)[:, None] + np.stack([0.25 * np.sin(a * 3 + self.ph), 0 * a, 0.10 * np.sin(a * self.w / 4)], 1); up = np.sin(self.w * a + self.ph) * 0.95 * smooth(0, 0.15, a) + 0.25; k = self.k[None]; ang = up[:, None] * (0.35 + 0.65 * k); x = self.v[None, :, 0]; r = np.abs(x); X = np.sign(x) * (r * np.cos(ang * (k > 0))); Z = self.v[None, :, 2] + r * np.sin(ang) * (k > 0)
        head = np.arctan2(-self.vel[:, 0], self.vel[:, 1])[:, None]; Y = self.v[None, :, 1]; pitch = 0.35; Y, Z = Y * math.cos(pitch) - Z * math.sin(pitch), Y * math.sin(pitch) + Z * math.cos(pitch); s = self.size[:, None]; return np.stack([(X * np.cos(head) - Y * np.sin(head)) * s, (X * np.sin(head) + Y * np.cos(head)) * s, Z * s], -1) + c[:, None]

    def at(self, t, h=1 / 120):
        return self.shape(t), (self.shape(t + h) - self.shape(t - h)) / (2 * h)

    def pose(self, t):
        p, v = self.at(t); me = self.o.data; me.vertices.foreach_set("co", p.reshape(-1, 3).astype(np.float32).ravel()); me.attributes["velocity"].data.foreach_set("vector", v.reshape(-1, 3).astype(np.float32).ravel()); me.update()


def veil_geo(t):
    """Фата летит по ветру назад и чуть вверх."""
    import people
    def fn(u, v):
        s = (u - 0.5) * 2; l = 1.35 * v; x = people.BX - 0.02 + s * (0.10 + 0.34 * v) + 0.07 * np.sin(v * 5 - t * 6) * v; y = people.Y - 0.13 - l * 0.95; z = 1.33 + 0.10 * v + 0.16 * np.sin(v * 4.4 - t * 7 + s) * v - 0.05 * s * s; return x, y, z
    return sheet(fn, 26, 40)


def veil():
    m = bpy.data.materials.new("tulle"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); out, mx, tr, ad, d, t = (N.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfTransparent", "MixShader", "BsdfDiffuse", "BsdfTranslucent"))
    mx.inputs[0].default_value = 0.42; d.inputs[0].default_value = t.inputs[0].default_value = (0.95, 0.93, 0.92, 1); L.new(d.outputs[0], ad.inputs[1]); L.new(t.outputs[0], ad.inputs[2]); L.new(tr.outputs[0], mx.inputs[1]); L.new(ad.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return put(obj("veil", veil_geo(0), m))
