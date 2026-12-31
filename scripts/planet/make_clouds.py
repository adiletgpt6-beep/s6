"""Пухлые облака: несколько шаров слиты в одно тело, снизу срезаны почти ровно. python make_clouds.py → public/deep/clouds.bin"""
from arch import *
from pack import *
import bmesh

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../public/deep")
reset(24)
out = Pack()
q = np.random.default_rng(5)
#           ширина, глубина, высота, комков, треугольников
KINDS = [(3.3, 1.25, 1.55, 26, 1500), (2.3, 1.15, 1.75, 20, 1200), (4.6, 1.35, 1.25, 32, 1700), (1.7, 0.9, 0.95, 12, 800)]
for k, (wx, wy, wz, n, tris) in enumerate(KINDS):
    # Комки: крупные в середине, мелкие по краям и сверху — как цветная капуста.
    balls = []
    for i in range(n):
        t = np.clip(q.normal() * 0.46, -1, 1) if i > 6 else (i / 6 * 2 - 1); top = 1 - abs(t) ** 1.6
        r = (0.40 + 0.50 * top) * q.uniform(0.72, 1.12); u = q.uniform(0, 1) ** 0.8 if i > 6 else 0.0
        balls.append((t * wx, q.normal() * wy * 0.36 * (0.45 + top), r * 0.55 + u * wz * top, r * (1 - 0.30 * u)))
    parts = [ball(x, y, z, r, seg=22, rows=14) for x, y, z, r in balls]; v0, f0 = parts[0][0], parts[0][1]
    ob = obj("s", join(*parts)); m = ob.modifiers.new("v", "REMESH"); m.mode = "VOXEL"; m.voxel_size = 0.085; m = ob.modifiers.new("s", "SMOOTH"); m.factor = 0.5; m.iterations = 5
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); ob = bpy.data.objects.new("s", me); bpy.context.scene.collection.objects.link(ob)
    # Оторвавшиеся комки убираем: остаётся одно тело.
    bm = bmesh.new(); bm.from_mesh(me); left, best = set(bm.verts), []
    while left:
        stack = [left.pop()]; body = list(stack)
        while stack:
            for e in stack.pop().link_edges:
                for w in e.verts:
                    if w in left: left.discard(w); stack.append(w); body.append(w)
        if len(body) > len(best): best = body
    keep = set(best); bmesh.ops.delete(bm, geom=[w for w in bm.verts if w not in keep], context="VERTS"); bm.to_mesh(me); bm.free()
    big = sum(len(p.vertices) - 2 for p in me.polygons); d = ob.modifiers.new("d", "DECIMATE"); d.ratio = min(1.0, tris / big)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); f = np.empty(len(me.polygons) * 3, np.int32); me.polygons.foreach_get("vertices", f); f = f.reshape(-1, 3)
    # Низ плоский, как у настоящих кучевых.
    low = 0.16; v[:, 2] = np.where(v[:, 2] < low, low + (v[:, 2] - low) * 0.22, v[:, 2]); v[:, 2] -= v[:, 2].min()
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; fn = np.cross(b - a, c - a); nn = np.zeros_like(v)
    for j in range(3): np.add.at(nn, f[:, j], fn)
    nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
    if (nn * (v - v.mean(0))).sum() < 0: f = f[:, ::-1]; nn = -nn
    shade = vertex_ao([(v, f)], False, 64, 0.9)[0]; one = np.ones((len(v), 1))
    out.mesh(f"cloud{k}", v, f, n=(np.concatenate([n8(yup(nn)), u8(one * 0.95)], 1), "u8"), c=(np.concatenate([u8(one), u8(one), u8(one), u8(one * 0)], 1), "u8"), m=(np.concatenate([u8(one * 0), u8(one * 0.06), u8(one * 0), u8(shade)[:, None]], 1), "u8"))
    print("cloud", k, len(v), len(f), v.min(0).round(2), v.max(0).round(2))
out.write(f"{OUT}/clouds.bin")
