"""Участок планеты: собирает, освещает в Cycles, печёт свет в картинки, пакует для сайта.
python sector.py имя [--draft] [--look x,y,z,ax,ay,az,fov выход.jpg]"""
import importlib, sys, time
import cv2
from PIL import Image
from kit import *
from bl import *
from pack import *
import land

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/deep")


def pattern(v, f, step, uv=None, spin=None):
    """Координаты узора по углам граней, в повторах. spin = (повторов вокруг оси, точек в профиле)."""
    P = v[f]
    if uv is not None:
        q = np.asarray(uv, float)[f]
    elif spin:
        a = np.arctan2(P[..., 1], P[..., 0]) / TAU
        far = np.hypot(P[..., 0], P[..., 1]) > 1e-4
        ref = np.where(far[:, :1], a[:, :1], np.where(far[:, 1:2], a[:, 1:2], a[:, 2:3]))
        a = np.where(far, a, ref); a = a + np.round(ref - a)
        first = v[: spin[1]]
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(first, axis=0), axis=1))])
        q = np.stack([a * spin[0], l[f % spin[1]] / step], -1)
    else:
        n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        t = np.stack([-n[:, 1], n[:, 0], 0 * n[:, 0]], 1); flat = np.abs(n[:, 2]) > 0.985
        t[flat] = (1, 0, 0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
        # Соседние грани одной плоскости получают ровно одинаковые оси.
        t = np.round(t, 3); b = np.round(np.cross(n, t), 3); b[flat] = (0, 1, 0)
        q = np.stack([(P * t[:, None]).sum(-1), (P * b[:, None]).sum(-1)], -1) / step
        if len(q) and np.abs(q - np.round(q.reshape(-1, 2).mean(0))).max() > 44:
            P = P - v.mean(0); q = np.stack([(P * t[:, None]).sum(-1), (P * b[:, None]).sum(-1)], -1) / step
    return q - np.round(q.reshape(-1, 2).mean(0)) if len(q) else q


class Place:
    def __init__(self, name):
        self.name, self.s0, self.s1 = name, land.FROM[name], land.TO[name]
        self.L = self.s1 - self.s0
        self.mood = next(m for m in land.MOODS if m["name"] == name)
        self.parts, self.lives, self.plants, self.lamps, self.glows, self.marks, self.waters = [], [], [], [], [], {}, []
        self.night = self.mood["night"]
        self.movers = {}
        self.clear = []

    def glass(self, geo, at=None):
        """Стекло витрины: на сайте прозрачное, с бликами."""
        self.clear.append(move(geo, at) if at is not None else geo)

    def mover(self, name, pivot):
        """Подвижная часть построек: створка моста, дверь. Возвращает её номер."""
        k = len(self.movers) + 1; self.movers[k] = {"name": name, "pivot": pivot}
        return k

    def z(self, y, x):
        return float(land.height(self.s0 + y, x))

    def road(self, y):
        return float(land.X(self.s0 + y))

    def solid(self, geo, m, smooth_=False, dense=1.0, at=None, tag=0, uv=None, spin=None):
        """Постройка: свет запекается в картинку участка. tag — номер подвижной части, uv и spin — ход узора."""
        v, f = join(geo) if np.asarray(geo[1]).shape[1] == 4 else geo
        v, f = np.asarray(v, float), np.asarray(f)
        # Повторы и грани без площади Blender выбросил бы сам и сбил номера.
        k = np.sort(np.asarray(f), 1)
        _, one = np.unique(k, axis=0, return_index=True)
        one = np.sort(one)
        f = np.asarray(f)[one]; k = k[one]
        f = f[(k[:, 0] != k[:, 1]) & (k[:, 1] != k[:, 2])]
        layer = int(m.get("tile", -1)) + 1
        if m.name == "deck":
            w = v if at is None else move((v, f), at)[0]
            uv = np.stack([land.off(self.s0 + w[:, 1], w[:, 0]) / 1.9, w[:, 1] / 1.9], 1)
        q = pattern(v, f, m["step"], uv, spin) if layer else np.zeros((len(f), 3, 2))
        if at is not None:
            v = move((v, f), at)[0]
            if np.linalg.det(at[:3, :3]) < 0:
                f, q = f[:, ::-1], q[:, ::-1]
        self.parts.append((v, f, m, smooth_, dense, tag, q, layer))

    def live(self, geo, m, at=None, smooth_=True, colors=None):
        """Золото и другие зеркальные вещи: свет считается на сайте."""
        self.lives.append((move(geo, at) if at is not None else geo, m, smooth_, colors))

    def plant(self, kind, y, x, scale=1.0, turn=None, z=None, tint=(1, 1, 1), tilt=0.0, lean=0.0):
        turn = float(rng.uniform(0, TAU)) if turn is None else turn
        wide = {"cherry": 2.15, "linden": 1.75, "apple": 1.75, "pomegr": 1.75, "birch0": 1.2, "birch1": 1.2, "fir": 1.2, "poplar": 0.8, "cypres": 0.6}.get(kind[:6], 0)
        if wide and z is None:
            d = x - self.road(y); least = 2.75 + wide * float(np.mean(scale))
            if abs(d) < least:
                x = self.road(y) + math.copysign(least, d)
        self.plants.append((kind, place(x, y, self.z(y, x) if z is None else z, turn, scale, tilt, lean), tint))

    def lamp(self, x, y, z, power, color=(1, 0.62, 0.30), radius=0.12, glow=0.0):
        self.lamps.append(((x, y, z), power, color, radius))
        if glow:
            self.glows.append((x, y, z, glow))

    def spark(self, x, y, z, size):
        self.glows.append((x, y, z, size))

    def water(self, x0, x1, y0, y1, level, nx=24, ny=24, kind=0.0):
        """Вода: лист на уровне level, глубина в вершинах."""
        self.waters.append((x0, x1, y0, y1, level, nx, ny, kind))


def ground_mesh(p, nx=65, step=0.8, margin=0.0):
    xs, _ = land.grid_x(nx)
    ny = int(round((p.L + 2 * margin) / step)) + 1
    ys = np.linspace(-margin, p.L + margin, ny)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    v = np.stack([X, Y, land.height(p.s0 + Y, X)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
    f = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1)
    return v, f


FAR = 66.0


def far_mesh(p, side, step=1.25):
    """Земля от края подробной карты к полюсу: свет хранится в точках."""
    xs = side * np.concatenate([np.linspace(land.EDGE, 44, 17), np.linspace(44, FAR, 11)[1:]])
    ny = int(round(p.L / step)) + 1
    X, Y = np.meshgrid(xs, np.linspace(0, p.L, ny), indexing="ij")
    v = np.stack([X, Y, land.height(p.s0 + Y, X)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(xs) - 1), np.arange(ny - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
    f = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1)
    return v, f if side > 0 else f[:, ::-1]


def fresh_image(name, w, h):
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    return bpy.data.images.new(name, w, h, float_buffer=True)


def pixels(img):
    w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def light_up(p):
    m = p.mood
    top, low, soil, k = m["sky"]
    sky(top, low, soil, k)
    az, el, e, col = m["sun"]
    sun(az, el, e, col, 2.2 if p.night < 0.5 else 4)
    for at, power, color, radius in p.lamps:
        lamp(at, power, radius, color)


def clean(a, mask):
    """Мягкая очистка шума: в логарифме света, без размытия теней."""
    g = np.log(np.maximum(a[..., :3], 1e-4)).astype(np.float32)
    m = mask.astype(np.float32)
    if not mask.all():
        # Пустые места заполняются соседями, чтобы края не темнели.
        k = np.ones((5, 5), np.float32)
        w, fill = m.copy(), g * m[..., None]
        for _ in range(7):
            ws = cv2.filter2D(w, -1, k); fs = cv2.filter2D(fill, -1, k)
            new = (w == 0) & (ws > 0)
            fill[new] = fs[new] / ws[new][:, None]; w[new] = 1
        g = fill
        g[w == 0] = np.median(g[mask], 0)
    med = np.stack([cv2.medianBlur(g[..., c], 3) for c in range(3)], -1)
    spike = np.abs(g - med).max(-1) > 0.35
    g[spike] = med[spike]
    g = cv2.bilateralFilter(g, 7, 0.22, 2.0)
    return np.exp(g)


def materials_image(objects, img):
    for o in objects:
        for m in o.data.materials:
            nt = m.node_tree
            n = nt.nodes.get("bake") or nt.nodes.new("ShaderNodeTexImage")
            n.name = "bake"; n.image = img
            nt.nodes.active = n


def build(name, samples=32, look=False):
    p = Place(name)
    mod = importlib.import_module("s_" + name)
    reset(samples)
    mod.build(p)
    # Земля.
    gv, gf = ground_mesh(p, margin=6.0 if not look else 14.0)
    col = land.paint(p.s0 + gv[:, 1], gv[:, 0])
    ground = obj("ground", (gv, gf), mat("ground", rough=1.0, attr=True), True, col)
    p.far = [obj("far", far_mesh(p, sd), bpy.data.materials["ground"], True, land.paint(p.s0 + far_mesh(p, sd)[0][:, 1], far_mesh(p, sd)[0][:, 0])) for sd in (-1, 1)]
    # Постройки одной сеткой.
    solids = None
    if p.parts:
        mats, V, F, M, S, D, G, Q, K, n = [], [], [], [], [], [], [], [], [], 0
        for v, f, m, sm, dense, tag, q, layer in p.parts:
            if m not in mats:
                mats.append(m)
            V.append(v); F.append(f + n); n += len(v)
            M.append(np.full(len(f), mats.index(m))); S.append(np.full(len(f), sm)); D.append(np.full(len(f), dense)); G.append(np.full(len(f), tag)); Q.append(q); K.append(np.full(len(f), layer))
        solids = obj("solids", (np.concatenate(V), np.concatenate(F)), None, False)
        me = solids.data
        for m in mats:
            me.materials.append(m)
        keep = len(me.polygons) == sum(len(a) for a in M)
        assert keep, "плохие грани в постройках"
        me.polygons.foreach_set("material_index", np.concatenate(M).astype(np.int32))
        me.polygons.foreach_set("use_smooth", np.concatenate(S).astype(bool))
        p.dense, p.tag = np.concatenate(D), np.concatenate(G)
        p.weave = np.concatenate([np.concatenate(Q).reshape(-1, 2), np.repeat(np.concatenate(K), 3)[:, None]], 1)
    for g, m, sm, c in p.lives:
        obj("live", g, m, sm, c)
    # Растения: копии моделей.
    import flora
    made = {}
    for kind, m, tint in p.plants:
        key = (kind, tuple(np.round(tint, 2)))
        if key not in made:
            v, f, n, c, _ = flora.model(kind)
            o = obj("plant-" + kind, (v, f), mat("leaf", rough=0.8, attr=True, build=flora.leafy), True, c * np.array(tint))
            made[key] = o.data; bpy.data.objects.remove(o)
        o = bpy.data.objects.new("p", made[key]); o.matrix_world = Matrix(m.tolist())
        bpy.context.scene.collection.objects.link(o)
    for x0, x1, y0, y1, lv, nx, ny, kind in p.waters:
        obj("water", patch((x0, y0, lv), (x1 - x0, 0, 0), (0, y1 - y0, 0), 4.0), mat("water", "#1d5a6e", 0.08))
    light_up(p)
    return p, ground, solids


def unwrap(p, o, size):
    """Развёртка: все постройки участка на одной картинке."""
    me = o.data
    me.uv_layers.new(name="uv")
    activate(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    # Плотность: важное крупнее, дальнее мельче.
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    k = np.repeat(p.dense, 3).astype(np.float32)
    me.uv_layers.active.data.foreach_set("uv", (uv * k[:, None]).ravel())
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=1.6 / size, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")


def save_pair(pic, path, quality):
    """Полная картинка и половинная — для телефонов послабее."""
    pic.save(path + ".webp", quality=quality, method=6)
    pic.resize((pic.width // 2, pic.height // 2), Image.LANCZOS).save(path + "-m.webp", quality=quality, method=6)


def bake_place(name, draft):
    t0 = time.time()
    say = lambda *a: print(f"[{time.time() - t0:5.1f}]", *a, flush=True)
    p, ground, solids = build(name)
    s = bpy.context.scene
    s.render.bake.use_clear = True
    say("собрано:", "постройки", 0 if solids is None else len(solids.data.polygons), "растения", len(p.plants))
    out = Pack()
    # ——— земля ———
    W, H = (512, 512) if draft else (1024, 1024 if p.L < 45 else 1536)
    img = fresh_image("gl", W, H)
    me = ground.data
    uv = me.uv_layers.new(name="uv")
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
    xs, ts = land.grid_x(4001)
    u = np.interp(co[lv, 0], xs, ts) * 0.5 + 0.5
    uv.data.foreach_set("uv", np.stack([u, co[lv, 1] / p.L], 1).astype(np.float32).ravel())
    materials_image([ground], img)
    activate(ground)
    s.cycles.samples = 12 if draft else (110 if p.night > 0.5 else 56)
    s.render.bake.target, s.render.bake.margin = "IMAGE_TEXTURES", 2
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"})
    a = pixels(img)[..., :3].copy()
    lightmap = clean(a, np.ones(a.shape[:2], bool))
    uu, vv = np.meshgrid((np.arange(W) + 0.5) / W, (np.arange(H) + 0.5) / H)
    xx, ss = np.interp(uu * 2 - 1, ts, xs), p.s0 + vv * p.L
    albedo = np.concatenate([land.paint(ss[k : k + 128], xx[k : k + 128]) for k in range(0, H, 128)])
    rgb = tone(lightmap * albedo, p.mood["gain"])[::-1]
    pic = Image.fromarray((rgb * 255 + 0.5).astype(np.uint8))
    save_pair(pic, f"{OUT}/{name}-g", 74)
    say("земля", W, H)
    # ——— дальняя земля ———
    s.render.bake.target = "VERTEX_COLORS"
    s.cycles.samples = 16 if draft else 96
    F = []
    for o in p.far:
        o.data.color_attributes.active_color = o.data.color_attributes.new("bake", "FLOAT_COLOR", "POINT")
        activate(o)
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"})
        n = len(o.data.vertices)
        q = np.empty(n * 4, np.float32); o.data.color_attributes["bake"].data.foreach_get("color", q)
        v = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        F.append((v, q.reshape(-1, 4)[:, :3]))
    s.render.bake.target = "IMAGE_TEXTURES"
    for k, sd in enumerate((-1, 1)):
        v, f = far_mesh(p, sd)
        c = tone(F[k][1] * land.paint(p.s0 + v[:, 1], v[:, 0]), p.mood["gain"])
        out.mesh(f"far{k}", land.bend(v, p.s0), np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]), flat=True, c=((c * 255 + 0.5).astype(int), "u8"))
    # ——— постройки ———
    if solids is not None:
        size = 1024 if draft else 2048
        unwrap(p, solids, size)
        img = fresh_image("sl", size, size)
        materials_image([solids], img)
        activate(solids)
        s.cycles.samples = 10 if draft else (120 if p.night > 0.5 else 64)
        s.render.bake.margin = 0
        bpy.ops.object.bake(type="COMBINED")
        a = pixels(img)
        # Точки внутри других тел чёрные: их закрашивают соседи, иначе вокруг окон и букетов видна грязь.
        lum = a[..., :3].max(-1)
        rgb = tone(clean(a, (a[..., 3] > 0.5) & (lum > (0.012 if p.night < 0.5 else 0.0006))), p.mood["gain"])[::-1]
        pic = Image.fromarray((rgb * 255 + 0.5).astype(np.uint8))
        save_pair(pic, f"{OUT}/{name}-s", 76)
        say("постройки", f"{(a[..., 3] > 0.5).mean():.0%} картинки занято")
        # Узор: повторы ±48 в 16 битах и номер слоя.
        w = np.concatenate([np.round((p.weave[:, :2] / 96 + 0.5) * 65535), p.weave[:, 2:]], 1).astype(int)
        assert w.min() >= 0 and w.max() <= 65535, "узор не помещается"
        v, f, nn, uv_, _, first = geo_of(solids, w)
        e = w[first]
        me = solids.data
        poly = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("polygon_index", poly)
        for tag in np.unique(p.tag):
            name_ = "solid" if tag == 0 else f"part{tag}"
            pivot = np.zeros(3) if tag == 0 else np.array(p.movers[tag]["pivot"], float)
            entry = out.mesh(name_, land.bend(v, p.s0), f[p.tag[poly] == tag], flat=True, t=(np.round(np.clip(uv_, 0, 1) * 65535).astype(int), "u16"), e=(e, "u16"))
            if tag:
                entry["pivot"] = land.bend(pivot, p.s0).round(4).tolist(); entry["name"] = p.movers[tag]["name"]
    # Земля сайта: без запаса по краям.
    v, f = ground_mesh(p)
    d = land.off(p.s0 + v[:, 1], v[:, 0])
    u = np.interp(v[:, 0], xs, ts) * 0.5 + 0.5
    f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    out.mesh("ground", land.bend(v, p.s0), f, flat=True, t=(np.round(np.stack([u, v[:, 1] / p.L], 1) * 65535).astype(int), "u16"), d=(np.round((np.clip(d, -40, 40) / 80 + 0.5) * 65535).astype(int), "u16"))
    # Живые детали.
    lives = [o for o in s.collection.all_objects if o.name.startswith("live")]
    if lives:
        v, f, nn, c, m, soft = gather(lives)
        out.mesh("live", land.bend(v, p.s0), f, flat=True, n=(np.concatenate([n8(land.bend_n(nn, v, p.s0)), u8(soft)[:, None]], 1), "u8"), c=(srgb8(c), "u8"), m=(np.concatenate([u8(m), np.full((len(v), 1), 255)], 1), "u8"))
    if p.clear:
        v, f = join(*p.clear)
        o = obj("glass", (v, f), None, False); v, f, nn, *_ = geo_of(o); bpy.data.objects.remove(o)
        out.mesh("glass", land.bend(v, p.s0), f, flat=True, n=(np.concatenate([n8(land.bend_n(nn, v, p.s0)), np.zeros((len(v), 1), int)], 1), "u8"))
    # Растения: места, повороты, цвет и сколько солнца до них доходит.
    dg = bpy.context.evaluated_depsgraph_get()
    az, el = np.radians(p.mood["sun"][:2])
    to_sun = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    kinds = {}
    for kind, m, tint in p.plants:
        kinds.setdefault(kind, []).append((m, tint))
    book = {}
    LP, LE = np.array([a[0] for a in p.lamps], float).reshape(-1, 3), np.array([np.array(a[2]) * a[1] for a in p.lamps], float).reshape(-1, 3)
    import flora
    for kind, items in kinds.items():
        items.sort(key=lambda a: (round(a[0][1, 3] / 3), a[0][0, 3]))
        rows, tint = [], []
        for m, t in items:
            x, y, z = m[:3, 3]
            k = np.cbrt(np.linalg.det(m[:3, :3]))
            hgt = flora.model(kind)[0][:, 2].max() * k
            seen, _, _, _, hit, _ = s.ray_cast(dg, Vector((x, y, z + hgt * 0.75)) + to_sun * 1.6 * max(hgt * 0.45, 0.3), to_sun, distance=60)
            q = m[:3, :3] / k
            rows.append([x, y, z, k, *quat(q)])
            # Лампы вокруг: каждая добавляет свой цвет, чем ближе — тем сильнее.
            glow = np.zeros(3)
            if len(LP):
                d2 = ((LP - [x, y, z + min(hgt * 0.5, 1.2)]) ** 2).sum(1)
                glow = (LE / (4 * math.pi * np.maximum(d2, 0.30))[:, None]).sum(0) / math.pi * 0.8
            tint.append([*np.asarray(t, float), 0.25 if seen else 1.0, *np.sqrt(np.clip(glow / 2, 0, 1))])
        rows, tint = np.array(rows), np.array(tint)
        pos = land.bend(rows[:, :3], p.s0)
        lo, sz = pos.min(0), np.maximum(np.ptp(pos, 0), 1e-3)
        top = rows[:, 3].max()
        book[kind] = {"n": len(rows), "lo": lo.round(4).tolist(), "size": sz.round(4).tolist(), "top": round(float(top), 4), "p": out.keep(np.round((pos - lo) / sz * 65535).astype(int), "u16"), "k": out.keep(u8(rows[:, 3:4] / top), "u8"), "q": out.keep(np.round(rows[:, 4:] * 127).astype(int) + 128, "u8"),
                      "y": out.keep(np.round(rows[:, 1:2] / p.L * 65535).astype(int).clip(0, 65535), "u16"), "x": out.keep(np.round((rows[:, 0:1] / 60 + 0.5) * 65535).astype(int).clip(0, 65535), "u16"),
                      "t": out.keep(u8(np.sqrt(np.clip(tint[:, :3], 0, 4) / 4)), "u8"), "v": out.keep(u8(tint[:, 3:]), "u8")}
    out.book["plants"] = book
    # Вода.
    W_ = []
    for k, (x0, x1, y0, y1, lv_, nx, ny, kind) in enumerate(p.waters):
        X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing="ij")
        v = np.stack([X, Y, np.full_like(X, lv_)], -1).reshape(-1, 3)
        i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
        f = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1); f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
        deep = np.clip((lv_ - land.height(p.s0 + v[:, 1], v[:, 0])) / 1.4, 0, 1) if kind == 0 else np.ones(len(v))
        out.mesh(f"water{k}", land.bend(v, p.s0), f, flat=True, w=(u8(np.stack([deep, np.full(len(v), kind)], 1)), "u8"), a=(np.round(np.stack([v[:, 0] / 120 + 0.5, v[:, 1] / 120], 1) * 65535).astype(int).clip(0, 65535), "u16"))
        W_.append({"level": lv_})
    out.book["water"] = W_
    g = np.array(p.glows, float).reshape(-1, 4)
    out.book["glows"] = np.concatenate([land.bend(g[:, :3], p.s0), g[:, 3:]], 1).round(3).tolist() if len(g) else []
    out.book["marks"] = p.marks
    out.write(f"{OUT}/{name}.bin")
    say("готово")


def quat(m):
    q = Matrix(np.asarray(m).tolist()).to_quaternion()
    q = np.array([q.x, q.y, q.z, q.w])
    return q if q[3] >= 0 else -q


if __name__ == "__main__":
    name, *rest = sys.argv[1:]
    if "--look" in rest:
        k = rest.index("--look")
        c = [float(a) for a in rest[k + 1].split(",")]
        p, *_ = build(name, 24, True)
        camera(c[:3], c[3:6], c[6])
        save(render(420, 760), rest[k + 2], p.mood["gain"])
    else:
        bake_place(name, "--draft" in rest)
