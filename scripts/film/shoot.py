"""Съёмка вступления. python shoot.py ПАПКА КАДРЫ [ширина] [проб] — кадры в линейном свете: 000.exr…
КАДРЫ: 0-104, 0-104/8 или 12,40. Свечение, лучи и вспышку добавляет grade.py. Готовые кадры пропускаются.
LAYER=depth|charm|behind — слои для живой обложки, CROP=x0,x1,y0,y1 — часть кадра."""
from world import *
from scipy.interpolate import PchipInterpolator
import json, time

OUT, WHICH = sys.argv[1], sys.argv[2]; W, SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 720, int(sys.argv[4]) if len(sys.argv) > 4 else 48
FINE = "--fine" in sys.argv                                              # обложка: лепестки подробнее
os.makedirs(OUT, exist_ok=True)
SUN = (-9.5, 15.0)                                                         # азимут и высота солнца: слева вверху за стеклом


def frames(w):
    out = []
    for p in w.split(","):
        a, _, s = p.partition("/"); a, _, b = a.partition("-"); out += list(range(int(a), int(b or a) + 1, int(s or 1)))
    return out


s = bpy.context.scene; s.cycles.samples = SPP; s.cycles.seed = 3; s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces, s.cycles.transmission_bounces, s.cycles.transparent_max_bounces = (int(c) for c in os.environ.get("BOUNCES", "9,4,4,9,12").split(","))
s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold, s.cycles.adaptive_min_samples = float(os.environ.get("NOISE", "0.02")), 8
s.cycles.sample_clamp_indirect = 8; s.render.fps = FPS; s.render.use_persistent_data = True; s.cycles.use_light_tree = False

# ————— свет: низкое солнце прямо в стекло, розово-голубое небо —————
sky((0.30, 0.46, 1.0), (1.0, 0.74, 0.52), (0.30, 0.20, 0.13), 0.9)
SKY = os.environ.get("FILM_SKY", "/tmp/s6-film-sky.exr")
if not os.path.exists(SKY):
    from grade import save_sky
    save_sky(SUN, SKY)
nt = s.world.node_tree; N, L = nt.nodes, nt.links; out = next(n for n in N if n.type == "OUTPUT_WORLD"); old = out.inputs[0].links[0].from_socket
pic, bg, lp, mx = N.new("ShaderNodeTexEnvironment"), N.new("ShaderNodeBackground"), N.new("ShaderNodeLightPath"), N.new("ShaderNodeMixShader"); pic.image = bpy.data.images.load(SKY); pic.image.colorspace_settings.name = "Linear Rec.709"; L.new(pic.outputs[0], bg.inputs[0]); L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(old, mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])      # небо с облаками видит только камера
key = sun(*SUN, 6.0, (1.0, 0.70, 0.42), 1.2); high = sun(-24, 36, 7.0, (1.0, 0.74, 0.46), 1.0)      # второе солнце выше: его пятна лежат на панели


def area(pos, aim, w, h, power, color):
    l = bpy.data.lights.new("area", "AREA"); l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", w, h, power, color
    o = bpy.data.objects.new("area", l); o.matrix_world = Matrix.Translation(pos) @ (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_matrix().to_4x4(); s.collection.objects.link(o); o.visible_camera = o.visible_glossy = False
    return o


fill = area((0.5, -2.1, 2.1), (0, -0.2, 0.6), 1.3, 0.8, 14.0, (1.0, 0.84, 0.74)); glow = area((0, -0.06, 1.36), (0, -0.62, 0.55), 1.1, 0.8, 7.0, (1.0, 0.62, 0.52))      # второй — свет, который льётся от самого стекла

storm = Storm(S=15 if FINE else 9); skin = hang_petals(storm); rig = wipers(); FRAME = (WIDE, TALL); cam = film_camera(*FRAME)      # обложка и фильм в одном кадре: переход между ними не виден
if "--bare" not in sys.argv:
    ground(); bonnet(); grove(); arch_(ARCH); pair, arm, hubs = couple(); tulle = veil(); tulle.parent = pair; air = Drift(); flock = Doves()
else:
    pair = None
for o in outside:
    o.cycles.use_motion_blur = bool(o.get("moves"))
if "--clear" in sys.argv:                                                  # взгляд на мир без лепестков на стекле
    skin.hide_render = True


# ————— движение —————
def life(t):
    """Мотор: 0 — тишина, 1 — работает."""
    return float(smooth(0.18, 0.55, t))


def rock(t):
    """Дрожь мотора и толчок при запуске."""
    k = life(t); j = math.exp(-((t - 0.34) / 0.10) ** 2); return np.array([0.0009 * k * math.sin(t * 71) + 0.004 * j * math.sin(t * 38), 0, 0.0012 * k * math.sin(t * 83 + 1) + 0.006 * j * math.sin(t * 44 + 0.6)])


PUSH, LAST = 1.32, 150                                                      # с этого мига камера идёт вперёд; последний кадр
_t = [0, 1.0, PUSH, 1.85, 2.32, 2.9, 3.5, 4.2, 5.0, 5.2]
WAY = PchipInterpolator(_t, np.array([(-1.5, 0, 1.30), (-1.5, 0, 1.30), (-1.49, 0, 1.30), (-1.12, 0.0, 1.32), (0.02, -0.01, 1.37), (3.1, 0.06, 1.58), (6.4, 0.24, 1.98), (10.1, 0.40, 2.36), (14.0, 0.42, 2.50), (15.0, 0.42, 2.52)]))


def eye(t):
    """Камера: стоит, затем всё быстрее — сквозь стекло, над капотом, вслед за машиной пары."""
    y, x, z = WAY(t); return np.array([x, y, z]) + rock(t)


for f in range(-1, LAST + 3):
    t = f / FPS; pose_wipers(rig, float(blade(t)), f + 1)
    if pair:
        pose_car(pair, arm, hubs, t, f + 1)
    cam.location = eye(max(t, 0)); cam.keyframe_insert("location", frame=f + 1); u = float(smooth(1.6, 3.6, t)); cam.rotation_euler = (math.pi / 2 + 0.018 * math.sin(math.pi * float(np.clip((t - 1.5) / 2.2, 0, 1))), 0.022 * math.sin(max(t - 1.5, 0) * 1.7) * u, 0.105 * u); cam.keyframe_insert("rotation_euler", frame=f + 1)
    c = cam.data; c.dof.use_dof = True; c.dof.aperture_fstop = 4.0; far = float(smooth(1.05, 2.0, t)); c.dof.focus_distance = float(1.42 ** (1 - far) * max(drive(t) - float(WAY(max(t, 0))[0]) - 1.2, 2) ** far); c.dof.keyframe_insert("focus_distance", frame=f + 1)
    s_ = life(t)
    for m, power in LIT:
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]; b.default_value = power * (s_ + 0.35 * math.exp(-((t - 0.32) / 0.07) ** 2)); b.keyframe_insert("default_value", frame=f + 1)
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.55
for o in stay:
    o.cycles.use_motion_blur = False


def group(name, m):
    for o in rigs[name]:
        o.matrix_world = Matrix(m)


AXM = AXIS / np.linalg.norm(AXIS)


def turn(piv, axis, ang):
    m = np.array(Matrix.Translation(piv) @ Matrix.Rotation(ang, 4, Vector(axis)) @ Matrix.Translation(-Vector(piv))); return m


def act(t):
    """Ключ, стрелки, подвеска."""
    k = float(smooth(0.06, 0.24, t) - 0.55 * smooth(0.40, 0.62, t)); group("key", turn(pivots["key"], AXM, -1.15 * k)); l = life(t)
    for i, (n, w) in enumerate((("needle0", 1.5), ("needle1", 0.9))):
        group(n, turn(pivots[n], (0, 1, 0), (l * w + 0.05 * l * math.sin(t * (17 + i * 5)))))
    if pair:
        air.pose(t); flock.pose(t); v, _ = veil_geo(t); tulle.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); tulle.data.update()
    push = float(smooth(PUSH + 0.2, PUSH + 0.9, t)); group("charm", turn(pivots["charm"], (0, 1, 0), 0.05 * math.sin(t * 1.9 + 0.4) + l * 0.09 * math.sin(t * 7.3)) @ turn(pivots["charm"], (1, 0, 0), 0.05 * math.sin(t * 1.5) - 0.35 * push))


def book(path):
    """Камера каждого кадра — небо и солнце рисует grade.py."""
    out = []
    for f in range(LAST + 1):
        s.frame_set(f + 1); m = cam.matrix_world; out.append([[round(float(m[i][j]), 6) for j in range(4)] for i in range(3)])
    json.dump({"fps": FPS, "sun": SUN, "k": K, "low": LOW, "wide": FRAME[0], "tall": FRAME[1], "cam": out}, open(path, "w"))


def layer(kind):
    """Слои живой обложки: depth — близость каждой точки (1 / метры), charm — подвеска без фона, behind — кадр без подвески."""
    hang = set(rigs["charm"])
    if kind == "behind":
        for o in hang:
            o.hide_render = True
    if kind == "charm":
        s.render.film_transparent = True; s.render.image_settings.color_mode = "RGBA"
        for o in s.objects:
            if o.type == "MESH" and o not in hang:
                o.visible_camera = False
    if kind == "depth":
        m = bpy.data.materials.new("depth"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); e, c, d, out = n.new("ShaderNodeEmission"), n.new("ShaderNodeCameraData"), n.new("ShaderNodeMath"), n.new("ShaderNodeOutputMaterial"); d.operation = "DIVIDE"; d.inputs[0].default_value = 1.0
        l.new(c.outputs["View Z Depth"], d.inputs[1]); l.new(d.outputs[0], e.inputs["Strength"]); l.new(e.outputs[0], out.inputs[0]); s.view_layers[0].material_override = m; s.cycles.use_denoising = False; cam.data.dof.use_dof = False; s.render.use_motion_blur = False; s.cycles.max_bounces = 0


def main():
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, 2 * round(W * FRAME[1] / FRAME[0] / 2), 100; s.render.film_transparent = False
    im = s.render.image_settings; im.file_format, im.color_depth, im.color_mode, im.exr_codec = "OPEN_EXR", "16", "RGB", "DWAA"
    if os.environ.get("CROP"):                                              # проба: только часть кадра, доли x0,x1,y0,y1
        s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = map(float, os.environ["CROP"].split(","))
    if os.environ.get("LAYER"):
        layer(os.environ["LAYER"])
    book(f"{OUT}/camera.json")
    for f in frames(WHICH):
        path = f"{OUT}/{f:03d}.exr"
        if os.path.exists(path):
            continue
        t0 = time.time(); t = f / FPS; storm.run(t); update_petals(skin, storm); act(t); s.frame_set(f + 1); s.render.filepath = path; bpy.ops.render.render(write_still=True)
        print(f"кадр {f} · {time.time() - t0:.1f} с", flush=True)


if __name__ == "__main__":
    main()
