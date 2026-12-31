"""Blender как библиотека: сцена, материалы, модификаторы, свет, картинка. Файлы .blend не нужны."""
import math, os, warnings
import numpy as np
warnings.filterwarnings("ignore", category=DeprecationWarning)
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from kit import lin


def reset(samples=48, denoise=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = False
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces = 7, 4, 4
    s.cycles.transmission_bounces = s.cycles.transparent_max_bounces = 10
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.cycles.use_denoising = denoise
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.view_settings.view_transform = "Standard"
    return s


_mats = {}


def mat(name, color="#cccccc", rough=0.6, metal=0.0, coat=0.0, glow=None, power=1.0, clear=0.0, attr=False, sheen=0.0, sss=0.0, build=None):
    """Материал. attr — цвет из вершин, build(nodes, links, bsdf) — свой рисунок поверх."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(color), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.06
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.06, 0.025, 0.015)
    if clear:
        b.inputs["Transmission Weight"].default_value = clear
        b.inputs["IOR"].default_value = 1.45
    if glow:
        b.inputs["Emission Color"].default_value = (*lin(glow), 1)
        b.inputs["Emission Strength"].default_value = power
    if attr:
        c = nt.nodes.new("ShaderNodeVertexColor")
        c.layer_name = "albedo"
        nt.links.new(c.outputs[0], b.inputs["Base Color"])
    if build:
        build(nt.nodes, nt.links, b)
    m["color"] = color if isinstance(color, str) else "#ffffff"
    return m


def obj(name, geo, material=None, smooth=True, colors=None):
    v, f = geo[:2]
    v, f = np.asarray(v, np.float32).reshape(-1, 3), np.asarray(f)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    k = f.shape[1]
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, k, dtype=np.int32))
    me.update(calc_edges=True)
    me.validate()
    if colors is not None:
        c = np.concatenate([np.asarray(colors, float).reshape(-1, 3), np.ones((len(v), 1))], 1).astype(np.float32)
        me.color_attributes.new("albedo", "FLOAT_COLOR", "POINT").data.foreach_set("color", c.ravel())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if material:
        me.materials.append(material)
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    return o


def activate(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def bake_mods(o):
    """Применяет все модификаторы."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear()
    old = o.data
    o.data = me
    bpy.data.meshes.remove(old)
    return o


def subsurf(o, levels=2):
    m = o.modifiers.new("subsurf", "SUBSURF")
    m.levels = m.render_levels = levels
    m.boundary_smooth = "PRESERVE_CORNERS"
    return bake_mods(o)


def outward(o):
    """Поворачивает грани наружу: вырезы требуют правильного тела."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return o


def cut(o, cutter, op="DIFFERENCE"):
    outward(cutter)
    m = o.modifiers.new("cut", "BOOLEAN")
    m.operation, m.object, m.solver = op, cutter, "EXACT"
    bake_mods(o)
    bpy.data.objects.remove(cutter)
    return o


def bevel(o, width=0.01, segments=2, angle=35):
    m = o.modifiers.new("bevel", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit, m.harden_normals = width, segments, "ANGLE", math.radians(angle), True
    return bake_mods(o)


def normals_from(o, source):
    """Гладкие нормали после выреза берутся с целой поверхности."""
    m = o.modifiers.new("n", "DATA_TRANSFER")
    m.object, m.use_loop_data, m.data_types_loops, m.loop_mapping = source, True, {"CUSTOM_NORMAL"}, "POLYINTERP_NEAREST"
    return bake_mods(o)


def slim(o, target):
    """Меньше треугольников, но блики и тени остаются от подробной модели."""
    o.data.calc_loop_triangles()
    n = len(o.data.loop_triangles)
    if n <= target:
        return o
    full = o.copy(); full.data = o.data.copy(); bpy.context.scene.collection.objects.link(full)
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = target / n; d.use_collapse_triangulate = True
    bake_mods(o)
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    normals_from(o, full)
    old = full.data
    bpy.data.objects.remove(full); bpy.data.meshes.remove(old)
    return o


def geo_of(o, loops=None):
    """Треугольники, вершины и нормали углов (сварены по одинаковым нормалям). loops — ещё значения по углам граней."""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
    t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", t)
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv)
    nn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", nn)
    nn = nn.reshape(-1, 3) @ np.linalg.inv(np.array(o.matrix_world.to_3x3())).astype(np.float32)
    nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
    uv = None
    if me.uv_layers:
        uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    key = np.concatenate([lv[:, None], np.round(nn * 24).astype(int)] + ([np.round(uv * 8192).astype(int)] if uv is not None else []) + ([np.asarray(loops)] if loops is not None else []), 1)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    out = co[lv[first]], inv.reshape(-1)[t].reshape(-1, 3), nn[first], None if uv is None else uv[first], lv[first]
    return out if loops is None else (*out, first)


def tree(o):
    return BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())


def onto(bvh, points, direction, lift=0.0, far=3.0):
    """Кладёт точки на поверхность: луч из точки вдоль direction, lift — над поверхностью."""
    out, d = [], Vector(direction).normalized()
    for p in points:
        q = Vector(p)
        hit, n, _, _ = bvh.ray_cast(q - d * far, d, far * 2)
        if hit is None:
            hit, n, _, _ = bvh.find_nearest(q)
        out.append(tuple(hit + n * lift))
    return np.array(out)


def near(bvh, points, lift=0.0):
    out = []
    for p in points:
        hit, n, _, _ = bvh.find_nearest(Vector(p))
        out.append(tuple(hit + n * lift))
    return np.array(out)


def sky(top=(0.35, 0.55, 1.0), low=(1.0, 0.86, 0.72), ground=(0.35, 0.3, 0.2), strength=1.0):
    s = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out, bg, ramp, tc, sep = (nt.nodes.new(k) for k in ("ShaderNodeOutputWorld", "ShaderNodeBackground", "ShaderNodeValToRGB", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ"))
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.44, (*ground, 1)
    e[1].position, e[1].color = 0.98, (*top, 1)
    mid = e.new(0.52); mid.color = (*low, 1)
    mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs[1].default_value = -1
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs[2], mp.inputs[0]); nt.links.new(mp.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[1].default_value = strength


def sun(azimuth=-140, elevation=35, energy=4.0, color=(1, 0.86, 0.68), soft=1.6):
    """Азимут от +y по часовой стрелке: откуда светит."""
    a, e = math.radians(azimuth), math.radians(elevation)
    l = bpy.data.lights.new("sun", "SUN")
    l.energy, l.angle, l.color = energy, math.radians(soft), color
    o = bpy.data.objects.new("sun", l)
    o.rotation_euler = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def lamp(at, power, radius=0.1, color=(1, 0.6, 0.28)):
    l = bpy.data.lights.new("lamp", "POINT")
    l.energy, l.shadow_soft_size, l.color = power, radius, color
    o = bpy.data.objects.new("lamp", l)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    return o


def camera(pos, aim, fov=36, vertical=True, roll=0.0):
    c = bpy.data.cameras.new("c")
    c.sensor_fit = "VERTICAL" if vertical else "HORIZONTAL"
    c.angle = math.radians(fov)
    c.clip_start, c.clip_end = 0.01, 5000
    o = bpy.data.objects.new("c", c)
    o.matrix_world = Matrix.Translation(pos) @ (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, "Z")
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def tone(x, gain=1.0, sat=1.08):
    """Линейный свет → цвета экрана: мягкие блики, чистые тени."""
    x = np.clip(np.asarray(x, float), 0, None) * gain
    y = (x * [0.25, 0.65, 0.1]).sum(-1, keepdims=True)
    x = np.clip(y + (x - y) * sat, 0, None)
    x = np.clip(x * (1 + x / 9.0) / (1 + 0.62 * x), 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def render(w, h, alpha=False):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.film_transparent = alpha
    path = f"/tmp/planet-{os.getpid()}.exr"
    s.render.filepath = path
    s.render.image_settings.file_format, s.render.image_settings.color_depth, s.render.image_settings.color_mode = "OPEN_EXR", "16", "RGBA"
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path)
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    os.remove(path)
    return a.reshape(h, w, 4)[::-1]


def save(a, path, gain=1.0, sat=1.08):
    from PIL import Image
    rgb = (tone(a[..., :3], gain, sat) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(rgb).save(path, quality=92)


def traits(m):
    """Что материал значит для живого света: металл, гладкость, свечение, мягкость."""
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    g = lambda k: b.inputs[k].default_value
    coat = g("Coat Weight")
    gloss = max(1 - g("Roughness"), coat * 0.96)
    glow = min(1.0, g("Emission Strength")) if max(g("Emission Color")[:3]) > 0 and g("Emission Strength") > 0 else 0.0
    glow = 0.0 if not m.get("glows") and g("Emission Color")[0] == 1 and g("Emission Color")[1] == 1 and g("Emission Color")[2] == 1 else glow
    return np.array(g("Base Color")[:3]), g("Metallic"), gloss, glow, min(1.0, g("Subsurface Weight") * 2 + g("Sheen Weight"))


def gather(objects):
    """Склеивает объекты: точки, треугольники, нормали, цвет, свойства."""
    V, F, N, C, M, S, n = [], [], [], [], [], [], 0
    for o in objects:
        m = o.data.materials[0]
        v, f, nn, _, src = geo_of(o)
        base, metal, gloss, glow, soft = traits(m)
        a = o.data.color_attributes.get("albedo")
        if a is not None:
            c = np.empty(len(o.data.vertices) * 4, np.float32); a.data.foreach_get("color", c); c = c.reshape(-1, 4)[src, :3]
        else:
            c = np.tile(base, (len(v), 1))
        V.append(v); F.append(f + n); N.append(nn); C.append(c)
        M.append(np.tile([metal, gloss, glow], (len(v), 1))); S.append(np.full(len(v), soft)); n += len(v)
    return tuple(np.concatenate(a) for a in (V, F, N, C, M, S))


def vertex_ao(parts, floor=True, samples=48, distance=1.6):
    """AO в вершинах: parts — список (точки, треугольники). Лучи Cycles, всё затеняет всё."""
    s = bpy.context.scene
    hidden = [o for o in s.collection.all_objects if o.type == "MESH" and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    made = [obj(f"ao{k}", g, mat("white", "#ffffff", 1.0)) for k, g in enumerate(parts)]
    if floor:
        made.append(obj("aofloor", (np.array([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0.0)]), np.array([(0, 1, 2, 3)])), mat("white"), False))
    s.world = s.world or bpy.data.worlds.new("w")
    s.world.light_settings.distance = distance
    s.cycles.samples = samples
    s.render.bake.target = "VERTEX_COLORS"
    out = []
    for o in made[: len(parts)]:
        o.data.color_attributes.active_color = o.data.color_attributes.new("bake", "FLOAT_COLOR", "POINT")
        activate(o)
        bpy.ops.object.bake(type="AO")
        d = np.empty(len(o.data.vertices) * 4, np.float32)
        o.data.color_attributes["bake"].data.foreach_get("color", d)
        out.append(d.reshape(-1, 4)[:, 0].copy())
    for o in made:
        bpy.data.objects.remove(o)
    for o in hidden:
        o.hide_render = False
    return out
