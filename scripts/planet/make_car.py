"""python make_car.py выход.bin — кабриолет с парой для сайта."""
import sys
from kit import *
from bl import *
from pack import *
import car, people, flowers as fl

reset(32)
mark = lambda: set(bpy.data.objects)


def fresh(fn, *a):
    old = mark(); r = fn(*a)
    return [o for o in bpy.data.objects if o not in old and not o.hide_render], r


def lighter(objects, share, least=60):
    """Доля треугольников, которая остаётся; мелочь не трогаем."""
    for o in objects:
        o.data.calc_loop_triangles()
        slim(o, max(least, int(len(o.data.loop_triangles) * share)))
    return objects


shell, bvh, whole = car.body()
d = shell.modifiers.new("d", "DECIMATE"); d.ratio = 0.22
bake_mods(shell); normals_from(shell, whole)
static = [shell]
chrome, _ = fresh(car.chrome_parts, bvh)
glass = [o for o in chrome if o.name.startswith("glass")]
static += lighter([o for o in chrome if o not in glass], 0.62)
static += lighter(fresh(car.interior, bvh)[0], 0.5)
static += fresh(car.lines, bvh)[0] + fresh(car.luggage, bvh)[0] + fresh(car.plates)[0]
tins, _ = fresh(car.trail)
crew, (_, wave, pivot, crown) = fresh(car.crew)
wave = [o for o in crew if o in wave]
for o in crew:
    kind = o.name.split(".")[0]
    lighter([o], {"hair": 0.27, "skin": 0.38, "suit": 0.38, "dress": 0.38, "pearl": 0.45, "face": 0.75}.get(kind, 0.8), 24)
static += [o for o in crew if o not in wave]
wheel, _ = fresh(car.wheel)


def bed(spots):
    """Цветы сразу на местах."""
    V, F, C, N, n = [], [], [], [], 0
    made = {}
    for kind, m in spots:
        if kind not in made:
            v, f, c = fl.leaf_geo() if kind == "leaf" else fl.flower(kind)
            f = np.asarray(f); f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f
            nn = np.zeros_like(v); t = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
            for k in range(3):
                np.add.at(nn, f[:, k], t)
            made[kind] = v, f, c, nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9)
        v, f, c, nn = made[kind]
        r = m[:3, :3] / np.cbrt(np.linalg.det(m[:3, :3]))
        V.append(v @ m[:3, :3].T + m[:3, 3]); F.append(f + n); C.append(c); N.append(nn @ r.T); n += len(v)
    V, F, C, N = (np.concatenate(a) for a in (V, F, C, N))
    return V, F, N, C, np.tile([0.0, 0.35, 0.0], (len(V), 1)), np.full(len(V), 0.8)


def both(a, b):
    n = len(a[0])
    return tuple(np.concatenate([x, y + n if k == 1 else y]) for k, (x, y) in enumerate(zip(a, b)))


body = both(gather(static), bed(car.garland(bvh) + car.bouquet() + crown))
arm, can, rim_ = gather(wave), gather(tins), gather(wheel)
wheels = [place(x, y, car.R, 0 if x > 0 else math.pi) for x, y in ((car.TRACK, car.FRONT), (-car.TRACK, car.FRONT), (car.TRACK, car.REAR), (-car.TRACK, car.REAR))]
turned = join(*((rim_[0] @ m[:3, :3].T + m[:3, 3], rim_[1]) for m in wheels))
ao = vertex_ao([body[:2], arm[:2], can[:2], turned])
n = len(rim_[0])
ao[3] = np.mean([ao[3][k * n : k * n + n] for k in range(4)], 0)
# Кожа, ткань и лепестки просвечивают: в глубокой тени они теплеют, но не чернеют.
for k, g in enumerate((body, arm)):
    ao[k] = np.maximum(ao[k], 0.52 * smooth(0.04, 0.22, g[5]))

# Тень под машиной: мягкое пятно на дороге.
s = bpy.context.scene
for o in list(s.collection.all_objects):
    if o.type == "MESH":
        o.hide_render = True
hull = obj("hull", join(body[:2], turned), mat("white"))
NX, NY = 48, 96
gx, gy = np.meshgrid(np.linspace(-1.6, 1.6, NX), np.linspace(-3.2, 3.2, NY), indexing="ij")
i, j = np.meshgrid(np.arange(NX - 1), np.arange(NY - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
spot = obj("spot", (np.stack([gx, gy, gx * 0], -1).reshape(-1, 3), np.stack([i * NY + j, (i + 1) * NY + j, (i + 1) * NY + j + 1, i * NY + j + 1], 1)), mat("white"))
spot.data.color_attributes.active_color = spot.data.color_attributes.new("bake", "FLOAT_COLOR", "POINT")
s.world.light_settings.distance = 1.4; s.cycles.samples = 256
activate(spot); bpy.ops.object.bake(type="AO")
d = np.empty(NX * NY * 4, np.float32); spot.data.color_attributes["bake"].data.foreach_get("color", d)

spot = d.reshape(-1, 4)[:, 0].reshape(NX, NY)
edge = np.minimum(np.abs(np.linspace(-1, 1, NX))[:, None] * np.ones(NY), 1), np.abs(np.linspace(-1, 1, NY))[None] * np.ones((NX, 1))
rim = min(spot[0].min(), spot[-1].min(), spot[:, 0].min(), spot[:, -1].min())
spot = 1 - (1 - np.clip(spot / rim, 0, 1)) * smooth(1.0, 0.7, edge[0]) * smooth(1.0, 0.8, edge[1])

out = Pack()
for name, g, a, at in (("car", body, ao[0], (0, 0, 0)), ("arm", arm, ao[1], pivot), ("tins", can, ao[2], (0, 0, 0)), ("wheel", rim_, ao[3], (0, 0, 0))):
    v, f, nn, c, m, soft = g
    e = out.mesh(name, v - np.array(at), f, n=(np.concatenate([n8(yup(nn)), u8(soft)[:, None]], 1), "u8"), c=(srgb8(c), "u8"), m=(np.concatenate([u8(m), u8(a)[:, None]], 1), "u8"))
    if any(at):
        e["pivot"] = yup(np.array(at)).round(4).tolist()
v, f, nn, *_ = gather(glass)
out.mesh("glass", v, f, n=(np.concatenate([n8(yup(nn)), np.zeros((len(v), 1), int)], 1), "u8"))
out.book["spot"] = {"w": NX, "h": NY, "x": 3.2, "y": 6.4, "a": out.keep(u8(spot).T.reshape(-1, 1), "u8")}
out.book["wheels"] = [[round(float(c), 4) for c in (x, car.R, -y)] + [1 if x > 0 else -1] for x, y in ((car.TRACK, car.FRONT), (-car.TRACK, car.FRONT), (car.TRACK, car.REAR), (-car.TRACK, car.REAR))]
C = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
out.book["plates"] = {k: [round(float(c), 4) for c in p] for k, p in {"front": (0, 0.30, -2.2525, 0), "back": (0, 0.52, 2.3625, 1)}.items()}
out.book["veil"] = yup(np.array([people.BX - 0.02, people.Y - 0.17, 1.29])).round(3).tolist()
out.write(sys.argv[1])
