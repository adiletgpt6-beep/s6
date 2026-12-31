"""Вся планета ночью, вид из космоса: лёгкие копии участков, огни дороги, полюса.
python make_globe.py lamps — огни всех участков; part имя … — считает участки в /tmp; join — собирает public/deep/globe.bin"""
import copy, pickle, sys
from sector import *
import flora
from arch import bar

TMP = "/tmp/globe-parts"
os.makedirs(TMP, exist_ok=True)
NIGHT = next(m for m in land.MOODS if m["name"] == "palace")
KEEP = {"start": 9000, "palace": 11000, "ru": 6500, "uz": 6500, "kg": 4500, "sea": 5000, "atelier": 6500, "en": 5500, "tr": 5500, "kz": 4500, "meadow": 2200}
FARS = {"cherry": "far_pink", "linden": "far_green", "apple": "far_green", "pomegr": "far_green", "birch0": "far_gold", "birch1": "far_gold", "poplar": "far_cypress", "cypres": "far_cypress", "fir": "far_fir"}


# Ночной свет без луны: она светит уже на сайте и всегда со стороны зрителя, как бы гость ни крутил планету.
DIM = (np.array(NIGHT["sky"][0]) * 0.55 + np.array(NIGHT["sky"][1]) * 0.45) * NIGHT["sky"][3] * 1.25
IN = lambda s, n, soft=12: land.win(s, land.FROM[n], land.TO[n], soft)
#  место по дороге, вбок, высота, радиус
PEAKS = [(140, 40, 13, 13), (152, 34, 9, 10), (149, 52, 16, 14), (131, 50, 9, 11), (163, 47, 10, 12), (138, -41, 12, 13), (151, -50, 15, 14), (161, -36, 8, 9), (129, -55, 8, 11), (172, -58, 9, 12), (174, 60, 8, 11),
         (12, 56, 7, 12), (30, -54, 6, 11), (330, 57, 6, 13), (355, -58, 7, 13), (222, 56, 6, 13), (236, -55, 6, 12)]
ISLES = [(88, 31, 3.6, 7.5), (109, 38, 4.6, 9.5), (99, 55, 4.0, 8), (118, 25, 2.9, 5.5), (92, -30, 3.8, 8), (112, -34, 4.4, 9), (101, -52, 4.8, 9.5), (82, -49, 3.2, 6.5)]


def relief(s, x):
    """Рельеф всей планеты: у дороги настоящий, по бокам — горы, острова, холмы, у полюсов снега."""
    s, x = np.broadcast_arrays(np.asarray(s, float), np.asarray(x, float))
    ax = np.abs(x); h = land.height(s, np.clip(x, -FAR, FAR)); side = smooth(20, 29, ax)
    sea = land.win(s, 77, 124, 13) * side * smooth(80, 68, ax)
    h = h * (1 - sea) + sea * np.maximum(-1.6, -1.6 + sum(land.peak(s, x, a, b, k, r, a, 0.75, 0.25) for a, b, k, r in ISLES))
    # Озёра и река.
    for a, b, r in ((57, 33, 6.5), (20, -37, 7.5), (187, -34, 6.5), (322, 35, 6.5), (262, -39, 5.5), (392, 40, 7.5), (214, 37, 6)):
        q = np.exp(-((land.gap(s, a) / r) ** 2 + ((x - b) / (r * 0.8)) ** 2) ** 1.7 * (1 + 0.5 * land.ring(s, x, 6, 2, a))); h = h * (1 - q) - 0.9 * q
    # Вершины не складываются в плато: каждая гора стоит отдельно.
    m = np.max([land.peak(s, x, a, b, k, r, a + b, 1.15, 0.7) for a, b, k, r in PEAKS], 0) * side; dry = np.maximum(h, 0); h = h + np.maximum(0, m - dry) + 0.18 * np.minimum(dry, m)
    h = h + IN(s, "tr") * side * 1.6 * np.abs(land.ring(s, x, 5, 3, 15))
    # Большие горы ниже и острее: рёбра и ущелья видны из космоса.
    h = np.where(h > 11, 11 + (h - 11) * 0.6, h); big = smooth(2.5, 7.5, h) * side * (1 - IN(s, "tr"))
    h = h + big * h * (0.26 * (1 - 3.2 * np.abs(land.ring(s, x, 7, 2, 31))) + 0.15 * (1 - 3.2 * np.abs(land.ring(s, x, 3.4, 2, 57))))
    # Канал уходит в поля извилистой рекой.
    r = np.maximum(0, ax - 22); bed = np.abs(land.gap(s, 186 + np.sign(x) * 1.5 + 5.5 * np.sin(r * 0.13 + (x > 0) * 0.9) * smooth(24, 36, ax))) - (5.6 - 2.9 * smooth(24, 44, ax)); river = smooth(0.8, -0.8, bed) * smooth(70, 62, ax) * smooth(18, 26, ax)
    h = h * (1 - river) - 0.95 * river
    cold = smooth(62, 74, ax); rise = 0.5 + 3.4 * np.maximum(0, land.ring(s, x, 15, 3, 7)) + 1.8 * cold
    return h * (1 - cold) + rise * cold


def patches(s, x, size, seed, colors, hedge="#4c6a34"):
    """Лоскуты полей с живыми изгородями."""
    a = seed * 0.7; u = (s * math.cos(a) + x * math.sin(a)) / size + 0.22 * land.ring(s, x, 9, 2, seed); v = (x * math.cos(a) - s * math.sin(a)) / size * 1.35 + 0.22 * land.ring(s, x, 9, 2, seed + 5)
    i, j = np.floor(u), np.floor(v); k = np.mod(np.sin(i * 127.1 + j * 311.7 + seed) * 43758.5453, 1.0); P = np.array([lin(q) for q in colors]); c = P[np.minimum((k * len(P)).astype(int), len(P) - 1)]
    e = np.minimum(np.minimum(u - i, 1 - (u - i)), np.minimum(v - j, 1 - (v - j))); w = smooth(0.13, 0.05, e)[..., None]
    return c * (1 - w) + lin(hedge) * w


def tint(s, x, h):
    """Краски вида из космоса: вода, поля, леса, снег."""
    c = land.paint(s, np.clip(x, -FAR, FAR)); ax = np.abs(x); side = smooth(13, 20, ax)
    lay = lambda c, k, col: c * (1 - np.asarray(k)[..., None]) + (lin(col) if isinstance(col, str) else col) * np.asarray(k)[..., None]
    for n, size, cols in (("ru", 7.5, ("#d9b84f", "#7fa345", "#a9b955", "#e2cd7a", "#6b9440")), ("en", 6.5, ("#7fb04c", "#5f9a43", "#b4c95e", "#8fbf5a", "#d8c668")), ("atelier", 6.5, ("#79ab4b", "#5d9442", "#a8c45c", "#c9a6c8", "#8ab855")), ("palace", 7.5, ("#7bb04e", "#9cc65e", "#e7a5bb", "#66a046", "#8fbd57")),
                          ("start", 7.5, ("#7bb04e", "#a5c963", "#f0b3c3", "#69a349", "#90be58")), ("meadow", 6.5, ("#86b851", "#e9b9c6", "#b7cf62", "#f2dc84", "#6fa649")), ("kz", 9.0, ("#dcb950", "#e8cf74", "#c5a244", "#a9ab52", "#f0dc8c")), ("uz", 7.0, ("#e3c58d", "#8fb35a", "#efdcae", "#c9a566", "#79a552"))):
        k = IN(s, n) * side
        if np.max(k) > 0: c = lay(c, k * 0.86, patches(s, x, size, land.FROM[n] * 0.1 + 1, cols, "#5a7a3a" if n not in ("kz", "uz") else "#a98f4c"))
    c = lay(c, IN(s, "tr") * side, mixc_("#d99a78", "#f3cfae", 0.5 + 0.5 * np.sin(h * 4.6 + 3 * land.ring(s, x, 8, 2, 4))))
    k = IN(s, "kg") * side; c = lay(c, k * 0.8, mixc_("#4f8a45", "#8dbb5a", np.clip(0.5 + land.ring(s, x, 7, 3, 9), 0, 1)))
    # Леса темнее, скалы серые и крутые, вершины и полюса белые.
    c = lay(c, smooth(0.10, 0.34, wood(s, x)) * side * smooth(0.0, 0.3, h) * 0.55, "#3f7038")
    n2 = land.ring(s, x, 2.6, 3, 8); high = IN(s, "kg", 20); steep = np.hypot(relief(s + 0.7, x) - relief(s - 0.7, x), relief(s, x + 0.7) - relief(s, x - 0.7)) / 1.4
    rock = np.maximum(smooth(2.6 + 1.9 * high, 4.4 + 2.8 * high, h + 1.6 * n2), smooth(0.95, 1.5, steep) * smooth(1.6, 3.0, h)) * side * (1 - IN(s, "tr"))
    c = lay(c, rock, mixc_("#9a8d88", "#4f536b", np.clip(0.45 + 1.3 * n2 + 0.42 * (steep - 1), 0, 1)))
    c = lay(c, smooth(4.8 + 3.9 * high, 6.0 + 4.6 * high, h + 2.2 * n2) * smooth(2.3, 1.3, steep) * side * (1 - IN(s, "tr")), "#ffffff"); c = lay(c, smooth(66, 80, ax + 6 * land.ring(s, x, 9, 3, 2)), "#f1f6ff")
    # Берег и вода.
    c = lay(c, smooth(0.42, 0.12, h) * side * smooth(74, 66, ax), "#efdcae"); wet = np.maximum(smooth(-0.12, -0.34, h) * np.maximum(side, IN(s, "sea")), smooth(-0.31, -0.42, h))
    return lay(c, wet, mixc_("#39a9c9", "#0f4f96", smooth(-0.3, -1.3, h)))


mixc_ = lambda a, b, k: land.mixc(a, b, np.clip(k, 0, 1))
wood = lambda s, x: land.ring(s, x, 10, 3, 77)
WATER = -0.30
level = lambda s, x: np.where((land.win(s, 180, 192, 0.02) > 0.5) & (np.abs(x) < 30), -1.25, WATER)


def corner_bake(o, samples):
    me = o.data
    old = me.color_attributes.get("bake")
    if old: me.color_attributes.remove(old)
    me.color_attributes.active_color = me.color_attributes.new("bake", "FLOAT_COLOR", "CORNER")
    s = bpy.context.scene; s.cycles.samples = samples; s.render.bake.target = "VERTEX_COLORS"
    activate(o); bpy.ops.object.bake(type="COMBINED")
    c = np.empty(len(me.loops) * 4, np.float32); me.color_attributes["bake"].data.foreach_get("color", c)
    return c.reshape(-1, 4)[:, :3]


def warm(c):
    """Зелень под лампой уходит в янтарь, ночная трава остаётся как есть."""
    c = np.array(c); r, g, b = c[:, 0], c[:, 1], c[:, 2]; k = smooth(0.40, 0.80, (g - b) / (g + 1e-4)) * smooth(0.015, 0.08, g)
    c[:, 1] = g * (1 - 0.24 * k); c[:, 0] = r + 0.12 * k * g; return c


def flat_mesh(o, c, day, normals=False):
    """Углы с близким цветом свариваются: граней много, а точек мало. Цветов два: ночь с огнями и чистый дневной."""
    me = o.data; me.calc_loop_triangles()
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
    t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", t)
    see = lambda c, d: (np.concatenate([tone(warm(c), NIGHT["gain"]), np.clip(d, 0, 1) ** (1 / 2.2)], 1) * 255 + 0.5).astype(int)
    if normals:
        # Земля гладкая: свет усредняется в точке, рёбра не видны.
        both = np.concatenate([c, day], 1); s = np.zeros((len(co), 6)); n = np.zeros(len(co)); np.add.at(s, lv, both); np.add.at(n, lv, 1); s /= np.maximum(n, 1)[:, None]
        nn = np.empty(len(co) * 3, np.float32); me.vertices.foreach_get("normal", nn)
        return co, lv[t].reshape(-1, 3), see(s[:, :3], s[:, 3:]), nn.reshape(-1, 3)
    q = see(c, day); key = np.concatenate([lv[:, None], q[:, :3] // 15, q[:, 3:] // 21], 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return co[lv[first]], inv.reshape(-1)[t].reshape(-1, 3), q[first]


def bent(o, s0):
    """Готовая сетка садится на шар: дальше свет считается уже на настоящей планете."""
    me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
    me.vertices.foreach_set("co", land.bend(co.reshape(-1, 3), s0).astype(np.float32).ravel()); me.update()
    return o


# ————— деревни, юрты, башни и лодки на боках: из космоса видно, что планета обитаема —————
def hut(kind, q):
    """Домик размером с куклу: список (сетка, материал) и место огонька."""
    glow = mat("hutglow", "#ffdf9e", 0.5, glow="#ffbe62", power=7.0)
    if kind == "yurt":
        return [(lathe([(1.45, -0.4), (1.5, 1.0), (1.1, 1.5), (0.42, 1.95), (0, 2.0)], 14), mat("hutfelt", "#fff6e6", 0.9)), (lathe([(1.53, 0.74), (1.56, 0.98), (1.50, 1.04)], 14), mat("hutred", "#c4373a", 0.9)), (bar(-0.36, 0.36, -1.62, -1.40, 0, 0.95), glow)], 1.0
    if kind == "cone":
        r = q.uniform(0.85, 1.25)
        return [(lathe([(1.9 * r, -0.8), (1.45 * r, 1.4), (0.85 * r, 3.4), (0.62 * r, 4.1)], 11), mat("huttuff", "#e3b48e", 0.95)), (lathe([(0.60 * r, 4.05), (1.0 * r, 4.2), (0.72 * r, 4.9), (0, 5.9)], 11), mat("hutcap", "#8f6156", 0.95)), (bar(-0.26, 0.26, -1.52 * r, -1.0 * r, 0.7, 1.3), glow), (bar(-0.2, 0.2, -1.12 * r, -0.7 * r, 2.2, 2.7), glow)], 2.0
    if kind == "dome":
        t = np.linspace(0, math.pi / 2, 6)
        return [(bar(-1.25, 1.25, -1.1, 1.1, -0.4, 1.5), mat("hutsand", "#ecd3a2", 0.9)), (lathe([(0.98, 1.5), (0.98, 1.9)] + [(0.98 * math.cos(a), 1.9 + 1.0 * math.sin(a)) for a in t], 14), mat("huttile", "#2aa7a9", 0.3)), (bar(-0.4, 0.4, -1.18, -1.05, 0, 1.0), glow)], 1.0
    if kind == "minaret":
        return [(lathe([(0.75, -0.4), (0.62, 3.8), (0.92, 4.1), (0.92, 4.5), (0.5, 4.55), (0.5, 5.1)], 12), mat("hutsand", "#ecd3a2", 0.9)), (lathe([(0.62, 5.1), (0.6, 5.5), (0.3, 6.0), (0, 6.3)], 12), mat("huttile", "#2aa7a9", 0.3)), (lathe([(0.52, 4.6), (0.52, 5.0)], 8), glow)], 4.8
    if kind == "boat":
        return [((np.array([(-0.5, -1.1, 0.55), (0.5, -1.1, 0.55), (0.55, 0.6, 0.55), (0, 1.7, 0.75), (-0.55, 0.6, 0.55), (0, -0.9, -0.2), (0, 1.0, -0.2)]), np.array([(0, 5, 1), (1, 5, 6), (1, 6, 2), (2, 6, 3), (3, 6, 4), (4, 6, 5), (4, 5, 0), (0, 1, 2), (0, 2, 4), (4, 2, 3)])), mat("huthull", "#fff4e2", 0.6)),
                ((np.array([(0.04, 0.45, 0.8), (0.04, 0.45, 4.3), (0.04, -1.5, 0.9), (0.04, 0.62, 0.8), (0.04, 0.62, 3.7), (0.04, 1.6, 0.8)]), np.array([(0, 1, 2), (0, 2, 1), (3, 5, 4), (3, 4, 5)])), mat("hutsail", "#ffffff", 0.8))], 1.2
    if kind == "mill":
        b = [move(bar(-0.10, 0.10, -1.5, -1.42, 0.3, 2.5), place(0, 0, 3.6) @ np.array(Matrix.Rotation(a, 4, "Y"))) for a in (0.4, 0.4 + math.pi / 2, 0.4 + math.pi, 0.4 + 1.5 * math.pi)]
        return [(lathe([(1.2, -0.4), (0.82, 3.2), (0.86, 3.4), (0.5, 4.2), (0, 4.5)], 12), mat("hutwhite", "#fff4e2", 0.9)), (join(*b), mat("hutwood", "#a8623a", 0.9)), (bar(-0.3, 0.3, -1.22, -1.0, 0, 0.9), glow)], 1.0
    wall, roof = {"en": ("#e2c999", "#7a5a44"), "ru": ("#c58a4e", "#3f8f74"), "ru2": ("#d6a56a", "#c4443f")}.get(kind, ("#fff1da", q.choice(["#d4684e", "#5f86b8", "#c9576d"])))
    v = np.array([(-1.4, -1.2, 1.25), (1.4, -1.2, 1.25), (1.4, 1.2, 1.25), (-1.4, 1.2, 1.25), (-1.4, 0, 2.6), (1.4, 0, 2.6)]); w = np.array([(-1.15, -0.95, 1.2), (-1.15, 0.95, 1.2), (-1.15, 0, 2.35), (1.15, -0.95, 1.2), (1.15, 0.95, 1.2), (1.15, 0, 2.35)])
    return [(bar(-1.15, 1.15, -0.95, 0.95, -0.4, 1.3), mat("hutwall" + wall, wall, 0.9)), ((w, np.array([(0, 2, 1), (3, 4, 5)])), mat("hutwall" + wall, wall, 0.9)), ((v, np.array([(0, 1, 5, 4), (2, 3, 4, 5)])), mat("hutroof" + roof, roof, 0.9)), (bar(0.5, 0.85, 0.25, 0.6, 1.6, 3.0), mat("hutwall" + wall, wall, 0.9)),
            (bar(-0.75, -0.25, -1.02, -0.9, 0.35, 0.95), glow), (bar(0.25, 0.75, -1.02, -0.9, 0.35, 0.95), glow), (bar(-0.3, 0.3, 0.9, 1.02, 0.35, 0.95), glow)], 0.7


FOLK = {"start": (3, ("home",)), "meadow": (3, ("home", "home", "mill")), "kg": (4, ("yurt",)), "ru": (4, ("ru", "ru2")), "kz": (4, ("yurt",)), "uz": (4, ("dome", "dome", "minaret")), "tr": (5, ("cone",)), "en": (3, ("en", "en", "mill")), "atelier": (3, ("en", "home")), "palace": (3, ("home",)), "sea": (0, ())}
WOODS = {"start": ("far_pink", "far_pink", "far_green"), "meadow": ("far_pink", "far_green", "far_green"), "kg": ("far_fir",), "ru": ("far_gold", "far_fir", "far_gold"), "kz": ("far_gold",), "uz": ("far_green", "far_cypress"), "tr": ("far_cypress",), "en": ("far_green", "far_green", "far_pink"), "atelier": ("far_green", "far_cypress"), "palace": ("far_pink", "far_green"), "sea": ("far_cypress",)}
MANY = {"kz": 60, "tr": 40, "sea": 70, "kg": 190, "ru": 190}


def settle(p, q):
    """Расставляет деревни и лес на боках участка."""
    parts, homes, p.yards = [], [], []; n, kinds = FOLK[p.name]
    def put(kind, y, x, turn, k):
        z = float(relief(p.s0 + y, x)) if kind != "boat" else WATER - 0.05
        list_, top = hut(kind, q)
        for g, m in list_: v, f = move(g, place(x, y, z, turn, k)); parts.append((v, tris(f), m))
        p.spark(x, y, z + top * k, 1.35 if kind != "boat" else 0.9); homes.append((y, x))
    for v in range(n):
        for _ in range(60):
            yc, xc = q.uniform(5, p.L - 5), (1 if v % 2 else -1) * (q.uniform(19, 31) if v < 2 else q.uniform(33, 56)); h = float(relief(p.s0 + yc, xc))
            if 0.35 < h < 3.4 and all(math.hypot(yc - a, xc - b) > 11 for a, b in homes): break
        else: continue
        m = int(q.integers(4, 7)); a0 = q.uniform(0, TAU)
        for k in range(m):
            a = a0 + k * TAU / m; r = q.uniform(2.6, 4.0); y, x = yc + r * math.sin(a), xc + r * math.cos(a)
            if 1 < y < p.L - 1 and float(relief(p.s0 + y, x)) > 0.2: put(kinds[k % len(kinds)], y, x, a + math.pi / 2 + q.normal() * 0.25, q.uniform(0.95, 1.25))
        p.yards.append((xc, yc)); p.lamp(xc, yc, float(relief(p.s0 + yc, xc)) + 3.2, 560, (1, 0.60, 0.31), 0.5); p.spark(xc, yc, float(relief(p.s0 + yc, xc)) + 1.6, 2.0)
    if p.name == "sea":
        k = 0
        while k < 13:
            y, x = q.uniform(8, p.L - 8), q.choice([-1, 1]) * q.uniform(9, 60)
            if float(relief(p.s0 + y, x)) < -0.8 and all(math.hypot(y - a, x - b) > 6 for a, b in homes): put("boat", y, x, q.uniform(0, TAU), q.uniform(1.0, 1.35)); k += 1
        for a, b, *_ in ISLES[:6]: put("home", a - p.s0, b, q.uniform(0, TAU), 1.0)
    trees, kinds, need = [], WOODS[p.name], MANY.get(p.name, 130) * p.L / 36
    for _ in range(9000):
        if len(trees) >= need: break
        y, x = q.uniform(0, p.L), q.choice([-1, 1]) * q.uniform(14, 93)
        if q.uniform() > math.cos(x / land.R): continue
        s = p.s0 + y; h = float(relief(s, x)); w = float(wood(s, x)); cold = abs(x) > 64
        if not (0.25 < h < (4.6 if not cold else 6)) or w < (0.10 if p.name not in ("kz", "tr", "sea") else -0.35) or any(math.hypot(y - a, x - b) < 2.6 for a, b in homes): continue
        trees.append(("far_fir" if cold else kinds[int(q.integers(len(kinds)))], x, y, h, q.uniform(0.62, 1.05)))
    return parts, trees


tris = lambda f: np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if np.asarray(f).shape[1] == 4 else np.asarray(f)


def solid_town(name, parts):
    """Одна сетка из многих частей со своими материалами."""
    V, F, M, mats, n = [], [], [], [], 0
    for v_, f_, m in parts:
        if m not in mats: mats.append(m)
        V.append(v_); F.append(f_ + n); M.append(np.full(len(f_), mats.index(m))); n += len(v_)
    o = obj(name, (np.concatenate(V), np.concatenate(F)), None, False)
    for m in mats: o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", np.concatenate(M).astype(np.int32)); o.data.update()
    return o


def made(name):
    """Участок со всеми огнями; одинаков при каждом вызове."""
    p = Place(name); q = np.random.default_rng(1000 + int(p.s0))
    p.mood = copy.deepcopy(NIGHT); p.night = 1.0
    reset(24)
    importlib.import_module("s_" + name).build(p)
    # Цепочка фонарей вдоль всей дороги.
    n = int(p.L // 6)
    for k in range(n):
        y = (k + 0.5) * p.L / n; sd = 1 if (k + round(p.s0 / 6)) % 2 else -1
        x = p.road(y) + sd * 3.0; z = p.z(y, x)
        p.lamp(x, y, z + 2.3, 90, (1, 0.66, 0.36), 0.3); p.spark(x, y, z + 2.4, 1.0)
    return p, *settle(p, q)


def lamps():
    """Огни всех участков: у границы свет соседа ложится и на эту сторону, шва не видно."""
    book = {}
    for m in land.MOODS:
        p, *_ = made(m["name"]); book[p.name] = [(p.s0 + at[1], land.bend(np.array(at, float), p.s0).tolist(), power, tuple(color), radius) for at, power, color, radius in p.lamps]
        print(p.name, len(p.lamps), flush=True)
    pickle.dump(book, open(f"{TMP}/lamps.pkl", "wb"))


def part(name):
    p, small, forest = made(name)
    for name_, k in (("dayglass", 3.2), ("lampday", 6.0)):
        m = bpy.data.materials.get(name_)
        if m:
            b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (*lin("#ffb45a"), 1); b.inputs["Emission Strength"].default_value = k
    for x0, x1, y0, y1, lv, *_ in p.waters:
        if x1 - x0 < 8:
            r = (x1 - x0) / 2; small.append((*move(join(lathe([(r, 0), (r * 0.5, 0.02), (0, 0.02)], 20)), place((x0 + x1) / 2, (y0 + y1) / 2, lv)), mat("globewater", "#3f9fd0", 0.5)))
    # Земля: до ±66 м; вода — гладкий лист на своём уровне.
    xs = np.concatenate([np.linspace(-FAR, -18, 31), np.linspace(-18, 18, 21)[1:-1], np.linspace(18, FAR, 31)])
    ny = int(round(p.L / 1.5)) + 1
    X, Y = np.meshgrid(xs, np.linspace(0, p.L, ny), indexing="ij"); H = relief(p.s0 + Y, X)
    v = np.stack([X, Y, np.maximum(H, level(p.s0 + Y, X))], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(xs) - 1), np.arange(ny - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
    f = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1)
    own = tint(p.s0 + Y.ravel(), X.ravel(), H.ravel()); u, w = X.ravel(), Y.ravel()
    for a, b in p.yards:
        k = (smooth(6.4, 3.4, np.hypot(u - a, w - b) + 2.6 * land.ring(p.s0 + w, u, 3.0, 2, 23)) * smooth(0.0, 0.2, H.ravel()) * 0.86)[:, None]; own = own * (1 - k) + lin("#e3c99c") * k
    earth = bent(obj("earth", (v, f), mat("ground", rough=1.0, attr=True), True, own), p.s0)
    # Постройки у дороги: мелочь выбрасываем, остальное упрощаем.
    big = [(v_, f_, m) for v_, f_, m, *_ in p.parts if np.sort(np.ptp(v_, 0))[1] >= 0.30 and not m.name.startswith("deck")]
    town = None
    if big:
        town = solid_town("town", big); d = town.modifiers.new("d", "DECIMATE"); town.data.calc_loop_triangles(); d.ratio = min(1.0, KEEP[name] / len(town.data.loop_triangles)); bake_mods(town)
        town.data.polygons.foreach_set("use_smooth", np.zeros(len(town.data.polygons), bool)); bent(town, p.s0)
    huts = bent(solid_town("huts", small), p.s0) if small else None
    sky(DIM, DIM, DIM, 1.0)
    book = pickle.load(open(f"{TMP}/lamps.pkl", "rb"))
    for rows in book.values():
        for s, at, power, color, radius in rows:
            if abs(float(land.gap(s, p.s0 + p.L / 2))) < p.L / 2 + 16: lamp(tuple(at), power, radius, color)
    things = [(k, o, n) for k, o, n in (("earth", earth, 90), ("town", town, 60), ("huts", huts, 48)) if o]
    night = {k: corner_bake(o, n) for k, o, n in things}
    # День: белое небо, лампы и окна погашены — остаётся собственный цвет с мягкими тенями в углах.
    for o in [o for o in bpy.data.objects if o.type == "LIGHT"]: bpy.data.objects.remove(o)
    for m in bpy.data.materials:
        for b in m.node_tree.nodes if m.use_nodes else ():
            if b.type == "BSDF_PRINCIPLED": b.inputs["Emission Strength"].default_value = 0; b.inputs["Metallic"].default_value *= 0.4
    sky((1, 1, 1), (1, 1, 1), (1, 1, 1), 1.0)
    out = {k: flat_mesh(o, night[k], corner_bake(o, 40), k == "earth") for k, o, n in things}
    LP, LE = np.array([a[0] for a in p.lamps], float).reshape(-1, 3), np.array([np.array(a[2]) * a[1] for a in p.lamps], float).reshape(-1, 3)
    rows = []
    near = [(FARS.get(kind[:6]) or FARS.get(kind[:3]), *m[:3, 3], np.cbrt(np.linalg.det(m[:3, :3]))) for kind, m, _ in p.plants]
    for to, x, y, z, k in [r for r in near if r[0]] + forest:
        d2 = ((LP - [x, y, z + 1.2]) ** 2).sum(1); glow = (LE / (4 * math.pi * np.maximum(d2, 0.5))[:, None]).sum(0) / math.pi
        rows.append((to, x, y, z, k, float(rng.uniform(0, TAU)), *np.sqrt(np.clip(glow / 2, 0, 1)), 1.0))
    out["trees"], out["glows"], out["s0"], out["L"] = rows, [(*land.bend(np.array(g[:3], float), p.s0), g[3]) for g in p.glows], p.s0, p.L
    pickle.dump(out, open(f"{TMP}/{name}.pkl", "wb"))
    print(name, {k: len(out[k][1]) for k in ("earth", "town", "huts") if k in out}, len(rows), len(out["glows"]), flush=True)


def caps():
    """Полюса: снег, ельник и горы за краем стран."""
    out = []
    for sd in (-1, 1):
        xs = sd * np.concatenate([np.linspace(FAR, 88, 15), np.linspace(88, land.R * math.pi / 2 - 0.05, 6)[1:]]); S = np.linspace(0, land.C, 169)
        X, Y = np.meshgrid(xs, S, indexing="ij"); H = relief(Y, X); Z = np.maximum(H, WATER)
        P = land.bend(np.stack([X, Y, Z], -1).reshape(-1, 3), 0.0).reshape(*X.shape, 3)
        n = P / np.linalg.norm(P, axis=-1, keepdims=True); dx, dy = np.gradient(P, axis=0), np.gradient(P, axis=1); nn = np.cross(dx, dy); nn /= np.linalg.norm(nn, axis=-1, keepdims=True) + 1e-9; nn *= np.sign((nn * n).sum(-1, keepdims=True)); nn[-1] = n[-1]
        own = tint(Y, X, H); q = (np.concatenate([tone(own * DIM * 0.97, NIGHT["gain"]), np.clip(own * 0.97, 0, 1) ** (1 / 2.2)], -1) * 255 + 0.5).astype(int).reshape(-1, 6)
        a, b = X.shape; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
        F = np.concatenate([np.stack([i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1], 1), np.stack([i * b + j, (i + 1) * b + j + 1, i * b + j + 1], 1)])
        out.append((P.reshape(-1, 3), F if sd > 0 else F[:, ::-1], q, nn.reshape(-1, 3)))
    return out


def join_all():
    out = Pack(); glows, trees = [], {}
    for m in land.MOODS:
        e = pickle.load(open(f"{TMP}/{m['name']}.pkl", "rb"))
        for k in ("earth", "town", "huts"):
            if k in e:
                v, f, c, *n = e[k]; out.mesh(f"{k}-{m['name']}", v, f, flat=True, c=(c[:, :3], "u8"), d=(c[:, 3:], "u8"), **({"n": (n8(n[0]), "u8")} if n else {}))
        glows += [(*g[:3], g[3]) for g in e["glows"]]
        for kind, x, y, z, k, turn, *lit in e["trees"]:
            trees.setdefault(kind, []).append((*land.bend(np.array([x, y, z]), e["s0"]), k, (e["s0"] + y) / land.C, x / 220 + 0.5, turn / TAU, *lit))
    for k, (v, f, c, n) in enumerate(caps()):
        out.mesh(f"cap{k}", v, f, flat=True, c=(c[:, :3], "u8"), d=(c[:, 3:], "u8"), n=(n8(n), "u8"))
    book = {}
    for kind, r in trees.items():
        r = np.array(r); lo, sz = r[:, :3].min(0), np.ptp(r[:, :3], 0) + 1e-6; top = r[:, 3].max()
        book[kind] = {"n": len(r), "lo": lo.round(3).tolist(), "size": sz.round(3).tolist(), "top": round(float(top), 3), "p": out.keep(np.round((r[:, :3] - lo) / sz * 65535).astype(int), "u16"), "k": out.keep(u8(r[:, 3:4] / top), "u8"), "y": out.keep(np.round(r[:, 4:5] * 65535).astype(int), "u16"), "x": out.keep(np.round(np.clip(r[:, 5:6], 0, 1) * 65535).astype(int), "u16"), "w": out.keep(u8(r[:, 6:7]), "u8"), "v": out.keep(u8(r[:, 7:11]), "u8")}
    out.book["trees"] = book
    g = np.array(glows, float); keep = np.argsort(-g[:, 3], kind="stable")[:1100]; g = g[np.sort(keep)]
    out.book["glows"] = [[round(float(c), 2) for c in r] for r in g]
    out.write(f"{OUT}/globe.bin")


if __name__ == "__main__":
    if sys.argv[1] == "join":
        join_all()
    elif sys.argv[1] == "lamps":
        lamps()
    else:
        for n in sys.argv[2:]:
            part(n)
