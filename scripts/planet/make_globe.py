"""Вся планета ночью, вид из космоса: лёгкие копии участков, огни дороги, полюса.
python make_globe.py part имя … — считает участки в /tmp; python make_globe.py join — собирает public/deep/globe.bin"""
import copy, pickle, sys
from sector import *
import flora

TMP = "/tmp/globe-parts"
os.makedirs(TMP, exist_ok=True)
NIGHT = next(m for m in land.MOODS if m["name"] == "palace")
KEEP = {"start": 9000, "palace": 11000, "ru": 6500, "uz": 6500, "kg": 4500, "sea": 5000, "atelier": 6500, "en": 5500, "tr": 5500, "kz": 4500, "meadow": 2200}
FARS = {"cherry": "far_pink", "linden": "far_green", "apple": "far_green", "pomegr": "far_green", "birch0": "far_gold", "birch1": "far_gold", "poplar": "far_cypress", "cypres": "far_cypress", "fir": "far_fir"}


def axes(s):
    a = s / land.R
    return np.array([1.0, 0, 0]), np.array([0, -math.sin(a), -math.cos(a)]), np.array([0, math.cos(a), -math.sin(a)])


def moon(s):
    """Одна луна на всю планету: в каждом месте своя высота."""
    x, f, u = axes(NIGHT["from"] + 10)
    az, el = np.radians(NIGHT["sun"][:2])
    d = math.sin(az) * math.cos(el) * x + math.cos(az) * math.cos(el) * f + math.sin(el) * u
    x, f, u = axes(s)
    return math.degrees(math.atan2(d @ x, d @ f)), math.degrees(math.asin(d @ u))


def corner_bake(o, samples):
    me = o.data
    me.color_attributes.active_color = me.color_attributes.new("bake", "FLOAT_COLOR", "CORNER")
    s = bpy.context.scene; s.cycles.samples = samples; s.render.bake.target = "VERTEX_COLORS"
    activate(o); bpy.ops.object.bake(type="COMBINED")
    c = np.empty(len(me.loops) * 4, np.float32); me.color_attributes["bake"].data.foreach_get("color", c)
    return c.reshape(-1, 4)[:, :3]


def flat_mesh(o, c, s0):
    """Углы с близким цветом свариваются: граней много, а точек мало."""
    me = o.data; me.calc_loop_triangles()
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
    t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", t)
    q = (tone(c, NIGHT["gain"]) * 255 + 0.5).astype(int)
    key = np.concatenate([lv[:, None], q // 14], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return land.bend(co[lv[first]], s0), inv.reshape(-1)[t].reshape(-1, 3), q[first]


def part(name):
    p = Place(name)
    p.mood = copy.deepcopy(NIGHT); p.night = 1.0
    reset(24)
    importlib.import_module("s_" + name).build(p)
    mid = (p.s0 + p.s1) / 2
    # Цепочка фонарей вдоль всей дороги.
    n = int(p.L // 6)
    for k in range(n):
        y = (k + 0.5) * p.L / n; sd = 1 if (k + round(p.s0 / 6)) % 2 else -1
        x = p.road(y) + sd * 3.0; z = p.z(y, x)
        p.lamp(x, y, z + 2.3, 70, (1, 0.66, 0.36), 0.3); p.spark(x, y, z + 2.4, 1.0)
    for name_, k in (("dayglass", 3.2), ("lampday", 6.0)):
        m = bpy.data.materials.get(name_)
        if m:
            b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (*lin("#ffb45a"), 1); b.inputs["Emission Strength"].default_value = k
    # Земля: до ±66 м, крупной сеткой.
    xs = np.concatenate([np.linspace(-FAR, -24, 14), np.linspace(-24, 24, 25)[1:-1], np.linspace(24, FAR, 14)])
    ny = int(round(p.L / 2.0)) + 1
    X, Y = np.meshgrid(xs, np.linspace(0, p.L, ny), indexing="ij")
    v = np.stack([X, Y, land.height(p.s0 + Y, X)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(xs) - 1), np.arange(ny - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
    f = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1)
    earth = obj("earth", (v, f), mat("ground", rough=1.0, attr=True), True, land.paint(p.s0 + v[:, 1], v[:, 0]))
    # Постройки: мелочь выбрасываем, остальное упрощаем.
    V, F, M, mats, n = [], [], [], [], 0
    for v_, f_, m, *_ in p.parts:
        size = np.ptp(v_, 0)
        if np.sort(size)[1] < 0.30 or (m.name.startswith("deck")):
            continue
        if m not in mats:
            mats.append(m)
        V.append(v_); F.append(f_ + n); M.append(np.full(len(f_), mats.index(m))); n += len(v_)
    town = None
    if V:
        town = obj("town", (np.concatenate(V), np.concatenate(F)), None, False)
        for m in mats:
            town.data.materials.append(m)
        town.data.polygons.foreach_set("material_index", np.concatenate(M).astype(np.int32)); town.data.update()
        d = town.modifiers.new("d", "DECIMATE"); town.data.calc_loop_triangles(); d.ratio = min(1.0, KEEP[name] / len(town.data.loop_triangles)); bake_mods(town)
        town.data.polygons.foreach_set("use_smooth", np.zeros(len(town.data.polygons), bool))
    sky(*NIGHT["sky"])
    az, el = moon(mid)
    if el > 2:
        sun(az, el, NIGHT["sun"][2] * min(1, el / 20), NIGHT["sun"][3], 4)
    for at, power, color, radius in p.lamps:
        lamp(at, power, radius, color)
    out = {"earth": flat_mesh(earth, corner_bake(earth, 90), p.s0)}
    if town:
        out["town"] = flat_mesh(town, corner_bake(town, 60), p.s0)
    LP, LE = np.array([a[0] for a in p.lamps], float).reshape(-1, 3), np.array([np.array(a[2]) * a[1] for a in p.lamps], float).reshape(-1, 3)
    rows = []
    for kind, m, tint in p.plants:
        to = FARS.get(kind[:6]) or FARS.get(kind[:3])
        if not to:
            continue
        x, y, z = m[:3, 3]; k = np.cbrt(np.linalg.det(m[:3, :3]))
        d2 = ((LP - [x, y, z + 1.2]) ** 2).sum(1); glow = (LE / (4 * math.pi * np.maximum(d2, 0.5))[:, None]).sum(0) / math.pi
        rows.append((to, x, y, z, k, float(rng.uniform(0, TAU)), *np.sqrt(np.clip(glow / 2, 0, 1)), 1.0 if el > 6 else 0.25))
    out["trees"], out["glows"], out["s0"], out["L"] = rows, [(*land.bend(np.array(g[:3], float), p.s0), g[3]) for g in p.glows], p.s0, p.L
    pickle.dump(out, open(f"{TMP}/{name}.pkl", "wb"))
    print(name, {k: len(out[k][1]) for k in ("earth", "town") if k in out}, len(rows), len(out["glows"]), flush=True)


def caps():
    """Полюса: снег, ельник и горы за краем стран."""
    reset(16)
    out = []
    for sd in (-1, 1):
        xs = sd * np.linspace(FAR, land.R * math.pi / 2 - 0.05, 13); S = np.linspace(0, land.C, 129)
        X, Y = np.meshgrid(xs, S, indexing="ij")
        h = land.height(Y, np.clip(X, -FAR, FAR)); far = smooth(FAR, FAR + 9, np.abs(X))
        rise = 3.2 * land.ring(Y, X, 16.0, 3, 7.0) + 2.4 * far
        Z = h * (1 - far) + np.maximum(rise, -0.3) * far
        c = land.paint(Y.ravel(), np.clip(X, -FAR, FAR).ravel()).reshape(*X.shape, 3)
        snow = smooth(1.6, 3.6, Z)[..., None]; c = c * (1 - far[..., None]) + (lin("#37506a") * (1 - snow) + lin("#dfe9ff") * snow) * far[..., None]
        P = land.bend(np.stack([X, Y, Z], -1).reshape(-1, 3), 0.0).reshape(*X.shape, 3)
        n = P / np.linalg.norm(P, axis=-1, keepdims=True); dx, dy = np.gradient(P, axis=0), np.gradient(P, axis=1); nn = np.cross(dx, dy); nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-9; nn *= np.sign((nn * n).sum(-1, keepdims=True))
        x, f, u = axes(NIGHT["from"] + 10); az, el = np.radians(NIGHT["sun"][:2]); d = math.sin(az) * math.cos(el) * x + math.cos(az) * math.cos(el) * f + math.sin(el) * u
        top, low, soil, k = NIGHT["sky"]
        light = np.array(top) * k * 0.8 + np.array(low) * k * 0.35 + np.array(NIGHT["sun"][3]) * NIGHT["sun"][2] / math.pi * np.clip((nn @ d), 0, 1)[..., None] * smooth(0.0, 0.25, n @ d)[..., None]
        q = (tone(c * light, NIGHT["gain"]) * 255 + 0.5).astype(int).reshape(-1, 3)
        a, b = X.shape; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
        F = np.concatenate([np.stack([i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1], 1), np.stack([i * b + j, (i + 1) * b + j + 1, i * b + j + 1], 1)])
        out.append((P.reshape(-1, 3), F if sd > 0 else F[:, ::-1], q))
    return out


def join_all():
    out = Pack(); glows, trees = [], {}
    for m in land.MOODS:
        e = pickle.load(open(f"{TMP}/{m['name']}.pkl", "rb"))
        for k in ("earth", "town"):
            if k in e:
                v, f, c = e[k]; out.mesh(f"{k}-{m['name']}", v, f, flat=True, c=(c, "u8"))
        glows += [(*g[:3], g[3]) for g in e["glows"]]
        for kind, x, y, z, k, turn, *lit in e["trees"]:
            trees.setdefault(kind, []).append((*land.bend(np.array([x, y, z]), e["s0"]), k, (e["s0"] + y) / land.C, x / 140 + 0.5, turn / TAU, *lit))
    for k, (v, f, c) in enumerate(caps()):
        out.mesh(f"cap{k}", v, f, flat=True, c=(c, "u8"))
    book = {}
    for kind, r in trees.items():
        r = np.array(r); lo, sz = r[:, :3].min(0), np.ptp(r[:, :3], 0) + 1e-6; top = r[:, 3].max()
        book[kind] = {"n": len(r), "lo": lo.round(3).tolist(), "size": sz.round(3).tolist(), "top": round(float(top), 3), "p": out.keep(np.round((r[:, :3] - lo) / sz * 65535).astype(int), "u16"), "k": out.keep(u8(r[:, 3:4] / top), "u8"), "y": out.keep(np.round(r[:, 4:5] * 65535).astype(int), "u16"), "x": out.keep(np.round(np.clip(r[:, 5:6], 0, 1) * 65535).astype(int), "u16"), "w": out.keep(u8(r[:, 6:7]), "u8"), "v": out.keep(u8(r[:, 7:11]), "u8")}
    out.book["trees"] = book
    g = np.array(glows, float); keep = np.argsort(-g[:, 3], kind="stable")[:900]; g = g[np.sort(keep)]
    out.book["glows"] = [[round(float(c), 2) for c in r] for r in g]
    out.write(f"{OUT}/globe.bin")


if __name__ == "__main__":
    if sys.argv[1] == "join":
        join_all()
    else:
        for n in sys.argv[2:]:
            part(n)
