"""Лепестки вступления: форма, цвет и движение. Лежат на стекле, щётки сгребают их волной, ветер несёт на зрителя."""
from salon import *

VARIETY = [   # доля, основание, середина, край
    (0.36, "#fff4e6", "#fbc3c8", "#ffe2df"), (0.25, "#ffece0", "#f59ab0", "#fbc0c8"), (0.20, "#fffae8", "#fdeed8", "#fff7ea"),
    (0.12, "#fff4dc", "#fbb79a", "#fdd6bd"), (0.07, "#f9d3c6", "#dc4c6c", "#ea7d92"),
]


def shape(S, q):
    """Один лепесток: сетка S×S, точки длиной 1 вдоль x, цвет считается по (u, v)."""
    u, v = np.meshgrid(np.linspace(-1, 1, S), np.linspace(0, 1, S) ** 0.85, indexing="ij")
    wide, fat, notch = q.uniform(0.78, 1.08), q.uniform(2.4, 4.2), q.uniform(-0.05, 0.10)
    hw = wide * 0.62 * np.power(np.clip(v, 1e-4, 1), 0.62) * np.sqrt(np.clip(1 - v**fat, 0, 1)) + 0.03 * (1 - v)
    x = v - notch * (1 - np.abs(u)) * v**6 + 0.05 * np.sin(v * 3) * u * q.normal(0, 1)
    y = hw * u
    f1, f2 = q.uniform(0, TAU), q.uniform(0, TAU)
    cup, roll, tip = q.uniform(0.10, 0.34), q.uniform(0.10, 0.5), q.uniform(-0.05, 0.28)
    z = cup * 4 * (v - 0.5) ** 2 * 0.35 + roll * y * y - tip * smooth(0.62, 1.0, v) * 0.6 + 0.055 * np.sin(u * 4.2 + f1) * v**2.5 + 0.03 * np.sin(u * 9 + f2) * v**4 + 0.02 * noise(u * 2 + f1, v * 3 + f2)
    p = np.stack([x - 0.5, y, z - z.mean()], -1).reshape(-1, 3)
    return p, np.stack([u, v], -1).reshape(-1, 2)


def grid(S):
    i, j = np.meshgrid(np.arange(S - 1), np.arange(S - 1), indexing="ij"); i, j = i.ravel(), j.ravel()
    return np.stack([i * S + j, (i + 1) * S + j, (i + 1) * S + j + 1, i * S + j + 1], 1)


def hues(uv, n, q):
    """Цвет каждого лепестка: у основания светлый, к середине гуще, по краю снова светлее."""
    k = np.searchsorted(np.cumsum([a[0] for a in VARIETY]), q.uniform(0, 0.9999, n)); a, b, c = (np.array([lin(x[i]) for x in VARIETY])[k] for i in (1, 2, 3))
    u, v = uv[..., 0], uv[..., 1]
    m = smooth(0.0, 0.55, v)[..., None]; e = (smooth(0.55, 1.0, np.maximum(np.abs(u) ** 1.6, v**2.2)))[..., None]
    col = a[:, None] + (b - a)[:, None] * m; col = col + (c[:, None] - col) * e * 0.75
    return np.clip(col * q.uniform(0.82, 1.12, (n, 1, 1)), 0, 0.98)


def quat(axis, ang):
    axis = np.asarray(axis, float); axis = axis / (np.linalg.norm(axis, axis=-1, keepdims=True) + 1e-9); s = np.sin(np.asarray(ang) / 2)[..., None]
    return np.concatenate([np.cos(np.asarray(ang) / 2)[..., None], axis * s], -1)


def qmul(a, b):
    w, x, y, z = (a[..., i] for i in range(4)); W, X, Y, Z = (b[..., i] for i in range(4))
    return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)


def qmat(q):
    w, x, y, z = (q[..., i] for i in range(4))
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)


def facing(n):
    """Поворот, который кладёт ось z лепестка вдоль n."""
    z = np.array([0, 0, 1.0]); n = n / np.linalg.norm(n, axis=-1, keepdims=True); c = np.cross(np.broadcast_to(z, n.shape), n); d = n[..., 2]
    return quat(c + 1e-9, np.arccos(np.clip(d, -1, 1)))


def smoothstep(a, b, x):
    return smooth(a, b, x)


# ————— щётки: две параллельные, ходят вместе —————
PIV = np.array([[-0.40, Z0 + 0.012], [0.16, Z0 + 0.012]]); REACH = (0.17, 0.93); LIE, UP = math.radians(3.0), math.radians(163)
T0, T1, T2 = 0.55, 1.62, 2.55                 # мотор завёлся · первый взмах закончен · щётки вернулись
FPS = 30


def blade(t):
    """Угол щёток в момент t."""
    t = np.asarray(t, float)
    up, down = smooth(0, 1, (t - T0) / (T1 - T0)), smooth(0, 1, (t - T1 - 0.03) / (T2 - T1 - 0.03))
    return LIE + (UP - LIE) * (up - down)


class Storm:
    """Состояние всех лепестков. settle() раскладывает по стеклу, run(t) доводит до момента t."""

    def __init__(self, lying=1500, flying=760, S=9, seed=11):
        q = self.q = np.random.default_rng(seed); self.S = S; n = self.n = lying + flying; self.lying = lying
        forms = [shape(S, q) for _ in range(24)]; pick = q.integers(0, 24, n)
        self.local = np.stack([forms[k][0] for k in pick]); self.uv = np.stack([forms[k][1] for k in pick]); self.col = hues(self.uv, n, q)
        self.size = np.concatenate([q.uniform(0.058, 0.088, lying), q.uniform(0.050, 0.085, flying)])
        self.pos, self.rot, self.vel, self.spin = np.zeros((n, 3)), np.zeros((n, 4)), np.zeros((n, 3)), np.zeros((n, 3))
        self.mode = np.zeros(n, int); self.t = 0.0; self.lead, self.lift, self.rad, self.arm, self.left = (np.zeros(n) for _ in range(5)); self.phase = q.uniform(0, TAU, (n, 3))
        self.settle(); self.air()

    def settle(self):
        """Первый слой — ровная сетка без дыр, выше — случайная россыпь; внизу лепестков больше, у солнца — просветы."""
        q, m = self.q, self.lying; w, h = 1.36, Z1 - Z0 + 0.10; first = int(m * 0.58); s = math.sqrt(w * h / first); rows = math.ceil(h / (s * 0.87)); cols = math.ceil(w / s); pts = []
        for r in range(rows):
            for c in range(cols):
                pts.append(((c + (r % 2) / 2 + 0.25) * s - w / 2 + q.normal(0, s * 0.24), Z0 - 0.04 + (r + 0.5) * s * 0.87 + q.normal(0, s * 0.24)))
        pts = np.array(pts)[:first] if len(pts) > first else np.array(pts); k = m - len(pts)
        z = Z0 - 0.04 + h * q.beta(0.85, 1.25, k); top = np.stack([q.uniform(-w / 2, w / 2, k), z], 1); p = np.concatenate([pts, top])[:m]
        deep = np.concatenate([q.uniform(0, 0.35, len(pts)), q.uniform(0.2, 1.0, m)])[:m]
        x, z = p[:, 0], p[:, 1]; nrm = off_glass(x, z); self.pos[:m] = on_glass(x, z) + nrm * (0.007 + 0.030 * deep)[:, None]
        lean = q.normal(0, 0.16 + 0.24 * deep[:, None], (m, 3)); side = np.where(q.uniform(size=m) < 0.5, 1.0, -1.0)[:, None]
        self.rot[:m] = qmul(facing((nrm + lean) * side), quat(np.tile([0, 0, 1.0], (m, 1)), q.uniform(0, TAU, m))); self.deep = deep; self.grip = q.uniform(0, 1, m)

    def air(self):
        """Те, что уже летят над дорогой навстречу."""
        q, a, n = self.q, self.lying, self.n; k = n - a
        y = 0.35 + 5.5 * q.uniform(0, 1, k) ** 1.2; self.pos[a:] = np.stack([q.normal(0, 0.42, k) * (0.7 + y * 0.62), y, 1.42 + q.normal(0, 0.36, k) * (0.8 + y * 0.45) + 0.05 * y], 1)
        self.rot[a:] = quat(q.normal(0, 1, (k, 3)), q.uniform(0, TAU, k)); self.mode[a:] = 2; self.vel[a:] = q.normal(0, 0.12, (k, 3)); self.spin[a:] = q.normal(0, 2.6, (k, 3))

    def wind(self, p, t):
        """Поток: тихий рассвет, потом встречный ветер, у стекла он уходит вверх и по кругу."""
        go = smooth(0.95, 2.3, t); w = np.zeros_like(p); near = np.exp(-np.clip(p[:, 1], 0, None) * 2.2)
        w[:, 1] = -(0.10 + 3.6 * go) * (1 - 0.35 * near); w[:, 2] = 0.05 + 0.9 * go * near
        # Вихрь вокруг пути камеры.
        dx, dz = p[:, 0], p[:, 2] - 1.36; r = np.sqrt(dx**2 + dz**2) + 1e-6; s = 2.3 * go * np.exp(-((r - 0.42) / 0.45) ** 2); out = 2.1 * go * np.exp(-((r / 0.42) ** 2))
        w[:, 0] += -dz / r * s + dx / r * out; w[:, 2] += dx / r * s + dz / r * out
        f = 2.3; w[:, 0] += 0.34 * np.sin(p[:, 2] * f * 2 + t * 1.7 + 1) * np.cos(p[:, 1] * f + t); w[:, 2] += 0.30 * np.sin(p[:, 0] * f * 2.2 + t * 1.3) * np.cos(p[:, 1] * f * 1.3 - t); w[:, 1] += 0.22 * np.sin(p[:, 0] * f * 1.7 - t * 1.1) * np.sin(p[:, 2] * f * 1.9 + 2)
        return w

    def step(self, dt):
        q, t0, t1, m = self.q, self.t, self.t + dt, self.lying; a0, a1 = blade(t0), blade(t1); rate = (a1 - a0) / dt; P = self.pos
        # 1. Щётка догоняет лежащие.
        if abs(rate) > 1e-3:
            for b in (0, 1):
                idle = np.where(self.mode[:m] == 0)[0]; d = P[idle][:, [0, 2]] - PIV[b]; r = np.hypot(d[:, 0], d[:, 1]); th = np.arctan2(d[:, 1], d[:, 0]); lead = 0.030 / np.maximum(r, 0.05)
                lo, hi = (a0 - 0.02, a1 + lead) if rate > 0 else (a1 - lead, a0 + 0.02); hit = idle[(r > REACH[0]) & (r < REACH[1] + 0.02) & (th > lo) & (th < hi)]
                hit = hit[~((self.grip[hit] < 0.05) & (t0 < T1))]; k = len(hit)
                if k:
                    self.mode[hit] = 1; self.arm[hit] = b; self.rad[hit] = np.hypot(*(P[hit][:, [0, 2]] - PIV[b]).T); self.lead[hit] = np.sign(rate) * (0.018 + np.abs(q.normal(0, 0.085, k))) / np.maximum(self.rad[hit], 0.2)
                    self.lift[hit] = 0.010 + np.abs(q.normal(0, 0.034, k)); self.left[hit] = 0.05 + q.exponential(0.30, k); self.spin[hit] = q.normal(0, 7, (k, 3))
        # 2. Волна перед щёткой: катятся, поднимаются, срываются.
        c = np.where(self.mode == 1)[0]
        if len(c):
            b = self.arm[c].astype(int); self.rad[c] += dt * (0.10 + 0.55 * self.rad[c]) * abs(rate) * 0.42; self.lift[c] += dt * q.uniform(0.0, 0.42, len(c)); self.left[c] -= dt; th = a1 + self.lead[c]
            x, z = PIV[b, 0] + self.rad[c] * np.cos(th), PIV[b, 1] + self.rad[c] * np.sin(th); new = on_glass(x, z) + off_glass(x, z) * (0.010 + self.lift[c])[:, None]
            self.vel[c] = (new - P[c]) / dt * 0.35 + self.vel[c] * 0.65; P[c] = P[c] + (new - P[c]) * 0.55
            go = (self.left[c] < 0) | (self.rad[c] > REACH[1] + 0.03) | (np.abs(x) > HALF - 0.02) | (z > Z1 + 0.05) | (abs(rate) < 0.35); f = c[go]; k = len(f)
            if k:
                self.mode[f] = 2; out = off_glass(P[f][:, 0], P[f][:, 2]); self.vel[f] = self.vel[f] * q.uniform(0.45, 1.05, (k, 1)) + out * q.uniform(0.25, 1.5, (k, 1)) + q.normal(0, 0.22, (k, 3)); self.spin[f] = q.normal(0, 8, (k, 3))
        # 3. Ветер срывает оставшиеся.
        if t0 > T1:
            left = np.where(self.mode[:m] == 0)[0]; f = left[q.uniform(size=len(left)) < dt * (0.5 + 5.0 * smooth(T1, T2 + 0.3, t0))]; k = len(f)
            if k:
                self.mode[f] = 2; self.vel[f] = off_glass(P[f][:, 0], P[f][:, 2]) * q.uniform(0.3, 1.1, (k, 1)) + q.normal(0, 0.2, (k, 3)) + [0, 0, 0.5]; self.spin[f] = q.normal(0, 8, (k, 3))
        # 4. Полёт.
        f = np.where(self.mode == 2)[0]
        if len(f):
            w = self.wind(P[f], t0); drag = 2.6; v = self.vel[f]; v += (w - v) * (1 - math.exp(-drag * dt)); v[:, 2] -= 0.55 * dt; flutter = 0.35 * np.sin(self.phase[f] + t0 * np.array([5.1, 4.3, 6.2])); v += flutter * dt
            P[f] += v * dt; self.vel[f] = v; self.spin[f] *= math.exp(-0.25 * dt)
            # Стекло держит снаружи, пока камера внутри.
            x, z = P[f][:, 0], P[f][:, 2]; hold = (np.abs(x) < HALF) & (z > Z0) & (z < Z1) & (t0 < 2.45); gap = P[f][:, 1] - yg(x, z); bad = hold & (gap < 0.012) & (gap > -0.3)
            if bad.any():
                j = f[bad]; P[j, 1] = yg(P[j, 0], P[j, 2]) + 0.012; self.vel[j, 1] = np.maximum(self.vel[j, 1], 0.0)
        s = np.where(self.mode > 0)[0]; ang = np.linalg.norm(self.spin[s], axis=1); self.rot[s] = qmul(quat(self.spin[s] + 1e-9, ang * dt), self.rot[s]); self.rot[s] /= np.linalg.norm(self.rot[s], axis=1, keepdims=True); self.t = t1

    def run(self, t, dt=1 / 240):
        while self.t < t - 1e-6:
            self.step(min(dt, t - self.t))

    def mesh(self):
        """Точки и скорости всех вершин сейчас."""
        R = qmat(self.rot); l = self.local * self.size[:, None, None]; r = np.einsum("nij,nkj->nki", R, l); v = np.where(self.mode[:, None] > 0, self.vel, 0)
        w = np.where(self.mode[:, None] > 0, self.spin, 0); return r + self.pos[:, None], v[:, None] + np.cross(w[:, None], r)


def petal_material():
    """Лепесток на просвет: два слоя света, жилки, лёгкий шёлковый блеск."""
    m = bpy.data.materials.new("petal"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    k = lambda t: N.new("ShaderNode" + t); out, ad, mx, d, t, g, c, h, at_, sep = (k(x) for x in ("OutputMaterial", "MixShader", "MixShader", "BsdfDiffuse", "BsdfTranslucent", "BsdfGlossy", "VertexColor", "HueSaturation", "Attribute", "SeparateXYZ"))
    c.layer_name = "albedo"; at_.attribute_name = "leaf"; mx.inputs[0].default_value = 0.66; g.inputs["Roughness"].default_value = 0.36; h.inputs["Saturation"].default_value = 0.94; h.inputs["Value"].default_value = 1.10
    L.new(at_.outputs["Vector"], sep.inputs[0])
    # Жилки расходятся веером от основания.
    n = k("TexNoise"); n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = 3.0, 3; L.new(at_.outputs["Vector"], n.inputs["Vector"])
    a = k("Math"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 34; L.new(sep.outputs[0], a.inputs[0]); b = k("Math"); b.operation = "MULTIPLY"; b.inputs[1].default_value = 7; L.new(n.outputs[0], b.inputs[0]); L.new(b.outputs[0], a.inputs[2])
    s = k("Math"); s.operation = "SINE"; L.new(a.outputs[0], s.inputs[0]); p = k("Math"); p.operation = "MULTIPLY_ADD"; p.inputs[1].default_value, p.inputs[2].default_value = 0.09, 0.91; L.new(s.outputs[0], p.inputs[0])
    mu = k("VectorMath"); mu.operation = "SCALE"; L.new(c.outputs[0], h.inputs["Color"]); L.new(h.outputs[0], mu.inputs[0]); L.new(p.outputs[0], mu.inputs["Scale"]); L.new(mu.outputs[0], t.inputs[0]); L.new(c.outputs[0], d.inputs[0])
    u = k("Bump"); u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = 0.35, 0.0006; L.new(s.outputs[0], u.inputs["Height"])
    for x in (d, t, g):
        L.new(u.outputs[0], x.inputs["Normal"])
    f = k("LayerWeight"); f.inputs[0].default_value = 0.25; r = k("Math"); r.operation = "MULTIPLY_ADD"; r.inputs[1].default_value, r.inputs[2].default_value = 0.22, 0.02; L.new(f.outputs[1], r.inputs[0]); L.new(r.outputs[0], ad.inputs[0])
    L.new(d.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], ad.inputs[1]); L.new(g.outputs[0], ad.inputs[2]); L.new(ad.outputs[0], out.inputs[0])
    return m


def hang_petals(storm):
    """Одна сетка на все лепестки: в каждом кадре меняются только точки и скорости."""
    S, n = storm.S, storm.n; f = (grid(S)[None] + (np.arange(n) * S * S)[:, None, None]).reshape(-1, 4); p, v = storm.mesh()
    o = obj("petals", (p.reshape(-1, 3), f), petal_material(), True, storm.col.reshape(-1, 3)); me = o.data
    leaf = np.concatenate([storm.uv, np.repeat(storm.phase[:, None, :1], S * S, 1)], -1).reshape(-1, 3).astype(np.float32)
    me.attributes.new("leaf", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", leaf.ravel()); me.attributes.new("velocity", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", v.reshape(-1, 3).astype(np.float32).ravel())
    return o


def update_petals(o, storm):
    p, v = storm.mesh(); me = o.data; me.vertices.foreach_set("co", p.reshape(-1, 3).astype(np.float32).ravel()); me.attributes["velocity"].data.foreach_set("vector", v.reshape(-1, 3).astype(np.float32).ravel()); me.update()


def wipers():
    """Рычаг и щётка: лежат вдоль +x, вращаются вокруг точки опоры на стекле."""
    out = []
    for b, (px, pz) in enumerate(PIV):
        r = np.linspace(REACH[0] - 0.02, REACH[1], 60); mid = (REACH[0] + REACH[1]) / 2; arm = np.linspace(0, mid, 24)
        parts = [(tube(np.stack([arm, 0 * arm - 0.030 - 0.012 * np.sin(arm / mid * math.pi), 0 * arm], 1), np.linspace(0.0085, 0.0048, 24), 12), CHROME), (lathe([(0.018, -0.03), (0.018, 0.0), (0.012, 0.010), (0, 0.012)], 32), CHROME)]
        parts.append((move(b_box(REACH[1] - REACH[0], 0.0085, 0.0045), place(mid, -0.016, 0)), CHROME)); parts.append((move(b_box(REACH[1] - REACH[0] + 0.01, 0.011, 0.0032), place(mid, -0.007, 0)), DARK))
        for k in (-0.62, -0.3, 0.3, 0.62):
            parts.append((move(b_box(0.02, 0.012, 0.008), place(mid + k * (REACH[1] - REACH[0]) / 2, -0.018, 0)), CHROME))
        e = bpy.data.objects.new(f"wiper{b}", None); e.rotation_mode = "QUATERNION"; bpy.context.scene.collection.objects.link(e)
        for g, m in parts:
            if m is CHROME and len(g[0]) == 32 * 4:
                g = move(g, place(0, -0.02, 0, 0, 1, 0, math.pi / 2))
            o = obj("wiper", (g[0] * [1, -1, 1], g[1][:, ::-1]), m, True); o.parent = e
        out.append(e)
    return out


def b_box(x, y, z):
    v, f = box(0, 0, 0, x, y, z, 9, True)
    return v - [0, 0, z / 2], f


def pose_wipers(rig, a, key=None):
    """Щётка прижата к стеклу: опора и ось берутся из его изгиба."""
    for e, (px, pz) in zip(rig, PIV):
        p0 = on_glass(np.array(px), np.array(pz)); d = np.array([math.cos(a), 0, math.sin(a)]); p1 = on_glass(np.array(px + d[0] * 0.55), np.array(pz + d[2] * 0.55)); x = p1 - p0; x /= np.linalg.norm(x)
        n = off_glass(np.array(px + d[0] * 0.5), np.array(pz + d[2] * 0.5)); n = n - x * n.dot(x); n /= np.linalg.norm(n); z = np.cross(x, n)
        m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, n, z, p0 + n * 0.001; q = Matrix(m).to_quaternion()
        if q.dot(e.rotation_quaternion) < 0:
            q.negate()
        e.location, e.rotation_quaternion = p0 + n * 0.001, q
        if key is not None:
            e.keyframe_insert("location", frame=key); e.keyframe_insert("rotation_quaternion", frame=key)
