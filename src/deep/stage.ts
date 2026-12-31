/** Живая сцена: обложка, планета, машина и камера. Страница сообщает только место в рассказе. */
import * as T from "three";
import type { Sound } from "../music";
import { car, type Car } from "./car";
import { cinema } from "./cinema";
import { clouds } from "./clouds";
import { basis } from "./globe";
import { flare } from "./flare";
import { fresh, stock } from "./fresh";
import { mist } from "./mist";
import { peaks } from "./peaks";
import { fog as haze, spring } from "./live";
import { light, MOODS, setMood } from "./mood";
import { unpack } from "./pack";
import { lens as film, photo, type Photo } from "./photo";
import { planet, road, type Planet } from "./planet";
import { props, type Props, type Texts } from "./props";
import { shadow } from "./shadow";
import { sky } from "./sky";
import { space, type Space } from "./space";
import { burst, drift, halos, petal, sparks } from "./sparks";
import { gables } from "./gables";
import { wonders, type Wonders } from "./wonders";
import { leg, LEGS, script, shoot, spot, type Key, type Pose } from "./story";

const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v)), span = (v: number, a: number, b: number) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); }, mix = (a: number, b: number, t: number) => a + (b - a) * t;
const NEAR = 0.12, WIDE = 0.462;
/** Высота, на которой камера внутри облака. */
const SWAP = 0.56;
/** Верхние кнопки страницы: имена начинаются под ними. */
const ROOF = 74;

export type Options = { canvas: HTMLCanvasElement; /** Полное качество: спрашиваем ещё раз, когда скорость сети уже измерена. */ high: () => boolean; /** Гость сам выбрал полное качество: мощность не меряем. */ sure?: () => boolean; base?: string; signal?: AbortSignal };
export type Steps = { fly(fast: boolean): void; land(fast: boolean): void; sound(kind: Sound): void };
export type Stage = Awaited<ReturnType<typeof stage>>;
export async function stage(o: Options) {
  const base = o.base ?? "/deep/", signal = o.signal; let shade: ReturnType<typeof shadow> | null = null, canvas = o.canvas, lost = 0, r = brush(canvas);
  /** Телефон может отобрать видеопамять, пока гость в другом приложении. Обычно она возвращается сама, пустой. */
  function brush(on: HTMLCanvasElement) {
    const r = new T.WebGLRenderer({ canvas: on, antialias: true, powerPreference: "high-performance", stencil: false }); r.autoClear = false; r.info.autoReset = false; r.setClearColor(0xf3d9d6, 1);
    on.addEventListener("webglcontextlost", () => { lost = -1; }); on.addEventListener("webglcontextrestored", () => { lost = 0; shade?.again(); }); return r;
  }
  /** Пустой холст браузер красит в белый: прячем его, под ним снимок салона или ночное небо. */
  let veiled = false; const veil = (on: boolean) => { veiled = on; document.documentElement.classList.toggle("lost", on); };
  /** Память не вернули: та же сцена продолжается на новом холсте. */
  function renew(now: number) {
    lost = now; const next = canvas.cloneNode(false) as HTMLCanvasElement;
    try { const old = r; r = brush(next); canvas.replaceWith(next); canvas = next; old.dispose(); lost = 0; shade?.again(); resize(); } catch (e) { console.warn("видеопамять", e); }
  }
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(58, 0.462, NEAR, 420), pose = script(), size = { w: 390, h: 844, dpr: 1, max: o.high() ? 2 : 1.5 }; let high = o.high();
  let cover: Photo | null = await photo(base, signal);
  high = o.high(); if (!high) size.max = 1.5;
  /** Плёнка — только в полном качестве; если телефон не успевает, сторож снимает её первой. */
  const cine = high ? cinema() : null, where = new T.Vector2(); let filmy = !!cine;
  /** Включён ли киноцвет — видно в data-fx у холста. */
  const dress = (on: boolean) => { filmy = on; if (!on) cine?.free(); canvas.dataset.fx = on ? "film" : "plain"; }; dress(filmy);

  // ————— мир приходит, пока гость читает обложку —————
  let world: Planet | null = null, auto: Car | null = null, things: Props | null = null, magic: Wonders | null = null, ends: ReturnType<typeof gables> | null = null, cosmos: Space | null = null, air: ReturnType<typeof drift> | null = null, puffs: ReturnType<typeof clouds> | null = null, texts = null as Texts | null, numbers = null as [string[], string[]] | null;
  const fire = sparks(high ? 1600 : 900), lamps = new Map<string, T.Points>(), busy = new Set<string>(), names = MOODS.map((m) => m.name); const fog = mist(), sunburst = flare(); let range: ReturnType<typeof peaks> | null = null; scene.add(sky(), fire.mesh, fog.mesh, sunburst.mesh);
  const pause = () => new Promise<void>((ok) => (document.hidden ? setTimeout(ok, 16) : requestAnimationFrame(() => ok())));
  async function add(name: string) {
    if (!world || busy.has(name) || world.sectors.some((s) => s.name === name)) return; busy.add(name);
    try {
      const s = await world.load(name); s.group.visible = false; const glows = (s.pack.book.glows as number[][] | undefined) ?? [];
      // Картинки уходят в видеопамять по одной за кадр, чтобы не было рывка.
      const maps = new Set<T.Texture>(); s.group.traverse((m) => { const t = ((m as T.Mesh).material as T.ShaderMaterial | undefined)?.uniforms?.map?.value as T.Texture | undefined; if (t?.isTexture) maps.add(t); }); const here = () => world!.sectors.includes(s); for (const t of maps) { await pause(); if (!here()) return; r.initTexture(t); }
      if (glows.length) { const h = halos(glows); lamps.set(name, h); s.group.add(h); }
      await pause(); if (here()) s.group.visible = true;
    } finally { busy.delete(name); }
  }
  /** Шейдеры и сетки финала готовятся по одной за кадр, пока гость ещё в дороге: у дворца прокрутка не вздрагивает. */
  async function warm(group: T.Object3D) {
    await r.compileAsync(group, cam, scene).catch(() => {}); const tiny = new T.WebGLRenderTarget(8, 8), parts: T.Mesh[] = []; group.traverse((o) => { if ((o as T.Mesh).geometry) parts.push(o as T.Mesh); });
    for (const m of parts) { await pause(); if (lost || signal?.aborted) break; const { visible, frustumCulled } = m; m.visible = true; m.frustumCulled = false; r.setRenderTarget(tiny); r.render(m, cam); r.setRenderTarget(null); m.visible = visible; m.frustumCulled = frustumCulled; }
    tiny.dispose();
  }
  /** Планета целиком нужна только в финале и весит 2 МБ: едет следом, когда гость уже в пути. */
  let retry = 0, bring: (() => void) | null = null, haul: (() => void) | null = null; const FAR = 128;
  const index = (s: number) => { const i = MOODS.findIndex((m) => s < m.to); return i < 0 ? names.length - 1 : i; };
  /** Держим участок под колёсами, два впереди и один позади; с середины участка готовим и третий, чтобы быстрый взмах пальца не упёрся в пустоту. */
  function feed(s: number, now: number, keep = false) {
    if (!world) return; if (s > FAR) bring?.(); const at = index(s), want = [at, ...(at > 0 && (s - MOODS[at].from < 20 || speed < -1) ? [at - 1] : []), at + 1, at + 2, ...(s > (MOODS[at].from + MOODS[at].to) / 2 - 6 ? [at + 3] : [])].filter((k) => k < names.length);
    if (now > retry) for (const k of want) if (!busy.has(names[k]) && !world.sectors.some((q) => q.name === names[k])) { if (busy.size < 2) add(names[k]).catch(() => { retry = now + 3000; }); break; }
    if (keep) return;
    for (const q of [...world.sectors]) { const k = names.indexOf(q.name); if (k < at - 1 || k > at + 3) { lamps.get(q.name)?.geometry.dispose(); lamps.delete(q.name); world.drop(q); } }
  }
  const has = (name: string) => !!world?.sectors.some((q) => q.name === name && q.group.visible);
  /** До какой отметки дорога уже построена (считая от места s). */
  function reach(s: number) { let i = index(s); if (!has(names[i])) return -1; while (i + 1 < names.length && has(names[i + 1])) i++; return i === names.length - 1 ? 1e9 : MOODS[i].to - 21; }

  /** Откуда дорога уже построена позади: камера едет за машиной, и под ней тоже должна быть земля. */
  function rear(s: number) { let i = index(s); while (i > 0 && has(names[i - 1])) i--; return i ? MOODS[i].from + 14 : -1e9; }

  const load = (async () => {
    world = await planet({ base, half: !high, plenty: high ? 1 : 0.5, signal });
    const [carPack, pp, cp] = await Promise.all([unpack(base + "car.bin", signal), unpack(base + "props.bin", signal), unpack(base + "clouds.bin", signal), add("start"), add("meadow")]);
    if (!has("start") || !has("meadow")) throw new Error("дорога не загрузилась");
    auto = car(carPack); things = props(pp, { half: !high }); magic = wonders({ high }); ends = gables(); shade = shadow(auto.group, high ? 256 : 128); air = drift(petal(), high ? 190 : 100);
    puffs = clouds(cp); range = peaks(high); scene.add(range.mesh, world.group, auto.group, things.group, magic.group, ends.group, puffs.group, air.mesh); if (texts) speak(texts); if (numbers) things.count(...numbers);
    light.up.value.set(0, 1, 0); setMood(17); resize(); await r.compileAsync(scene, cam).catch(() => {});
    // Первый кадр мира рисуем заранее в крошечную картинку: всё уходит в видеопамять ещё до взмаха щёток.
    const t = new T.WebGLRenderTarget(16, 32); place(pose(0), 17); world.sow(cam, 1, 27); r.setRenderTarget(t); r.clear(); r.render(scene, cam); cine?.render(r, scene, cam, 16, 32, { sun: where.set(0.5, 0.5), shine: 1, power: 1, night: 0 }, t); cine?.free(); r.setRenderTarget(null); t.dispose();
    void add("sea").catch(() => {}); void probe();
    // Остальная дорога тихо скачивается по порядку: дальше машина нигде не ждёт сеть.
    haul = () => { haul = null; const tail = high ? ".webp" : "-m.webp"; void stock([...names.slice(3).flatMap((n) => [n + ".bin", n + "-g" + tail, n + "-s" + tail]), "globe.bin"].map((f) => fresh(base + f)), signal); };
    const { model, leaf } = world, whole = () => { bring = null; space({ base, signal, props: pp, model, leaf }).then(async (s) => { s.group.visible = false; await warm(s.group); cosmos = s; scene.add(s.group); }).catch((e) => { console.warn("планета целиком", e); setTimeout(() => { bring = whole; }, 5000); }); }; bring = whole;
  })();
  load.catch(() => {});
  /** Пробные кадры в полный размер, пока гость читает открытку: телефон, который не успевает, сразу получает картину полегче, и посадка не дёргается. */
  async function probe() {
    if (rest || o.sure?.()) return; const dot = new Uint8Array(4), free = () => phase !== "cover" || lost || document.hidden;
    const time = async (n = 4) => {
      const w = Math.round(size.w * size.dpr), h = Math.round(size.h * size.dpr), t = new T.WebGLRenderTarget(w, h, { generateMipmaps: false }); let best = 1e9;
      for (let i = 0; i < n; i++) { await pause(); if (free()) { best = 0; break; } place(pose(0), 17); world!.sow(cam, 1, 27); const a = performance.now(); if (cine && filmy) cine.render(r, scene, cam, w, h, { sun: where.set(0.5, 0.5), shine: 1, power: 1, night: 0 }, t); else { r.setRenderTarget(t); r.clear(); r.render(scene, cam); } r.readRenderTargetPixels(t, 0, 0, 1, 1, dot); if (i) best = Math.min(best, performance.now() - a); }
      r.setRenderTarget(null); t.dispose(); return best;
    };
    // Видеочип просыпается не сразу: на границе меряем ещё раз, подольше.
    if (cine) { let ms = await time(); if (ms > 15 && ms < 28) ms = await time(10); if (ms > 15) dress(false); }
    if (!filmy) for (let i = 0; i < 2 && await time() > 17; i++) { if (free()) return; size.max = Math.max(high ? 1.25 : 1, size.dpr * 0.8); resize(); }
  }

  // ————— кадр —————
  const lens = { l: 0, r: 0, t: 0, b: 0 }, M = new T.Matrix4(), v = new T.Vector3(), key = new T.Vector3(0, 1, 0), heroUp = new T.Vector3(), heroFace = new T.Vector3();
  const tall = (fov: number) => Math.tan((fov * Math.PI) / 360) * Math.max(1, WIDE / (size.w / size.h));
  function frustum(c: T.PerspectiveCamera, n: number, f: number, q: { l: number; r: number; t: number; b: number }) { c.near = n; c.far = f; c.projectionMatrix.makePerspective(q.l * n, q.r * n, q.t * n, q.b * n, n, f); c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); }
  /** Обычный кадр рассказа. */
  function place(p: Pose, s: number) { shoot(cam, p, s); const t = tall(p.fov), a = t * (size.w / size.h), h = Math.max(0, p.eye[1]); lens.l = -a; lens.r = a; lens.t = t; lens.b = -t; frustum(cam, h > 20 ? 2 : NEAR, h > 20 ? 1400 : 420, lens); cam.updateMatrixWorld(); }
  function resize() {
    const w = canvas.clientWidth || innerWidth, h = canvas.clientHeight || innerHeight; size.w = w; size.h = h; size.dpr = Math.min(devicePixelRatio || 1, size.max); r.setPixelRatio(size.dpr); r.setSize(w, h, false);
    if (things) { layout(); } was = NaN;
  }
  /** Имена висят над машиной ровно поперёк взгляда и занимают почти всю ширину кадра. */
  function layout() {
    if (!things) return; const p = pose(0); place(p, p.s); const d = 7.6, wide = lens.r * d * 2, g = things.names, box = new T.Box3(); g.scale.setScalar(1); g.position.set(0, 0, 0); g.quaternion.identity(); g.updateMatrixWorld(true); if (g.children.length) box.setFromObject(g); const w = box.isEmpty() ? 3 : box.max.x - box.min.x, h = box.isEmpty() ? 2 : box.max.y - box.min.y, k = Math.min((wide * 0.84) / w, (lens.t * d * 0.58) / h), roof = (1 - 2 * ROOF / size.h) * lens.t * d;
    v.set(0, Math.min(lens.t * d * 0.565, roof - (h * k) / 2), -d).applyMatrix4(cam.matrixWorld); g.quaternion.copy(cam.quaternion); g.scale.setScalar(k); const mid = new T.Vector3().addVectors(box.min, box.max).multiplyScalar(0.5 * k).applyQuaternion(g.quaternion); g.position.copy(v).sub(mid); g.userData.q = g.quaternion.clone(); heroFace.set(0, 0, 1).applyQuaternion(cam.quaternion); heroUp.set(0, 1, 0).applyQuaternion(cam.quaternion);
    spot(88, 1, 5.05, things.date.position); basis(88, road.x(88), road.turn(88), M); things.date.quaternion.setFromRotationMatrix(M);
  }
  function speak(t: Texts) { texts = t; if (!things) return; things.write(t); layout(); auto?.label(t.date.join("·").replace(/[.]/g, "·").replace(/·?20(\d\d)$/, "·$1").split("·").join(" · ")); }
  function count(values: string[], units: string[]) { numbers = [values, units]; things?.count(values, units); }

  type Phase = "cover" | "film" | "fly" | "tale"; let phase: Phase = "cover", clock = 0, pace = 1, since = 0, prev = 0, told = 0, was = NaN, sNow = 17, speed = 0, spin = 0, spinV = 0, rush = 0, bank = 0, shot = 0, flash = 0, rung = false, hold = false, on: Partial<Steps> = {}, skipped = false;
  /** Посадка после вспышки, миллисекунды; QUICK — если гость нажал «Пропустить». */
  const LAND = 5200, QUICK = 1500, CUT_IN = 0.36;
  /** Тот же ракурс, что в конце фильма: машина впереди, цветочные ворота за ней. Камера обгоняет её справа и оборачивается к паре. */
  const PATH: Key[] = [
    { t: 0, s: 13.2, eye: [0.42, 2.5, -6.2], aim: [0.42, 2.5, 24], fov: 58 }, { t: 0.18, s: 14.5, eye: [0.55, 2.62, -5.6], aim: [0.3, 2.2, 12], fov: 60 }, { t: 0.36, s: 15.6, eye: [1.15, 3.25, -3.7], aim: [0.15, 1.6, 4.4], fov: 63 },
    { t: 0.58, s: 16.55, eye: [2.35, 3.75, 0.7], aim: [0, 0.95, 0.2], fov: 63 }, { t: 0.76, s: 16.9, eye: [2.3, 2.5, 4.9], aim: [-0.2, 1.75, -0.8], fov: 61 }, { t: 1, ...pose(0) },
  ], flight = script(PATH);
  const tale = { at: 0 };

  /** t — место в рассказе: номер главы и доля внутри неё. */
  function frame(now: number, dt: number, t: number) {
    if (lost) { if (lost < 0) { lost = now; veil(true); } else if (now - lost > 1600) renew(now); }
    draw(now, dt, t); if (veiled && !lost) veil(false);
  }
  function draw(now: number, dt: number, t: number) {
    tale.at = t; const sec = Math.min(0.05, dt / 60), time = now / 1000, step = Math.min(200, prev ? now - prev : 16); prev = now; light.time.value = time % 4000; r.info.reset();
    if (phase === "cover" || phase === "film") { cover?.draw(r, now, dt, size.w, size.h, phase === "cover"); return; }
    if (!world || !auto || !things) return;
    let p: Pose, off = 0, ahead = NaN, sure = 1; clock += step * pace; since += step;
    if (phase === "fly" && clock >= LAND) { phase = "tale"; told = t; on.land?.(skipped); }
    if (phase === "fly") { const e = clamp(clock / LAND), f = 1 - (1 - e) ** 2.1; p = flight(f); off = 1 - span(f, 0.02, 0.36); sure = span(f, 0.7, 1); }
    else {
      // Дорога строится по мере загрузки; далёкий прыжок показываем сразу на новом месте. Пока нет планеты, ждём над дворцом.
      const want = cosmos ? t : Math.min(t, leg("space") + 0.1), goal = pose(want).s, far = Math.abs(want - told) > 1.6;
      if (far && reach(goal) > 0 && goal >= rear(goal)) { told = want; was = NaN; }
      else if (far) ahead = goal;
      else {
        const top = reach(sNow), low = rear(sNow), out = (m: number) => { const q = pose(m).s; return m > told ? top > 0 && q > top : q < low; }; let to = want;
        if (out(to)) { let a = told, b = to; for (let i = 0; i < 18; i++) { const m = (a + b) / 2; if (out(m)) b = m; else a = m; } to = a; }
        // Догоняем палец не быстрее семи экранов в секунду: короткая глава не задерживает.
        const most = (0.115 * dt) / (LEGS[Math.floor(told)]?.[1] ?? 1.3); told += clamp(to - told, -most, most);
      }
      p = pose(told);
    }
    haul?.();
    const s = p.s; if (Number.isNaN(was)) was = s; speed += ((s - was) / Math.max(sec, 0.004) - speed) * 0.12; was = s; sNow = s; if (Number.isNaN(ahead)) feed(s, now); else feed(ahead, now, true);
    // Камера дышит, как в руках оператора.
    const calm = 1 - p.space, by = [0.05 * Math.sin(time * 0.7) + 0.02 * Math.sin(time * 1.9), 0.035 * Math.sin(time * 0.9 + 1) + 0.012 * Math.sin(time * 2.3), 0] as const; p = { ...p, eye: [p.eye[0] + by[0] * calm * sure, p.eye[1] + by[1] * calm * sure, p.eye[2]] };
    // На ходу кадр чуть раскрывается, на повороте — кренится.
    { const go = phase === "tale" ? 1 - p.space : 0, k = 1 - Math.exp(-4 * sec), fast = span(Math.abs(speed), 5, 42); rush += (8 * fast * go - rush) * k; bank += (clamp((road.turn(s + 5) - road.turn(s - 5)) * 0.55, -0.075, 0.075) * (0.25 + 0.75 * fast) * go * span(told, 0.75, 1.2) - bank) * k; }
    place(rush > 0.05 ? { ...p, fov: p.fov + rush } : p, s); if (Math.abs(bank) > 0.0005) { cam.rotateZ(bank); cam.updateMatrixWorld(); }
    const inFinale = p.space > 0.5; if (inFinale) { spin += spinV * dt; spinV *= Math.exp(-0.03 * dt); spin += 0.0006 * dt * span(p.space, 0.9, 1); const a = (spin * span(p.space, 0.75, 1)) as number, ax = v.set(0.34, 0, 0).add(heroUp.clone().multiplyScalar(0)).set(1, 0, 0); cam.position.applyAxisAngle(ax, a); cam.up.applyAxisAngle(ax, a); cam.lookAt(0, 0, 0); cam.updateMatrixWorld(); } else { spin *= 0.9; }
    light.up.value.copy(cam.position).normalize(); if (p.space > 0.3) light.up.value.lerp(v.set(0, 1, 0).applyQuaternion(cam.quaternion), span(p.space, 0.3, 0.9)).normalize();
    if (off > 0) { const c = film(size.w, size.h); lens.l = mix(lens.l, c.l, off); lens.r = mix(lens.r, c.r, off); lens.t = mix(lens.t, c.t, off); lens.b = mix(lens.b, c.b, off); }
    if (p.space > 0.5) { const q = span(p.space, 0.6, 1) * lens.t * 0.05; lens.t += q; lens.b += q; frustum(cam, 2, 1400, lens); }
    if (phase !== "tale") { frustum(cam, NEAR, 420, lens); }
    setMood(clamp(s, 0, 402)); const night = light.night.value; light.space.value = p.space; light.dawn.value = span(told, leg("space") + 0.62, leg("space") + 1.04); light.lamp.value.set(0.5, 0.33, 0.16).multiplyScalar(night * (0.82 + 0.18 * Math.sin(s * 1.05))); flash *= Math.exp(-3.2 * sec); light.flash.value.set(1, 0.82, 0.62).multiplyScalar(flash);
    // В космосе светит луна, и всегда слева сверху от зрителя.
    if (p.space > SWAP) { key.set(-0.62, 0.58, 0.62).normalize().applyQuaternion(cam.quaternion); const L = light, q = light.dawn.value; L.sun.value.copy(key); L.beam.value.set(0.72, 0.78, 1.05).lerp(v.set(1.9, 1.58, 1.16), q); L.top.value.set(0.26, 0.32, 0.66).lerp(v.set(0.36, 0.46, 0.72), q); L.low.value.set(0.17, 0.2, 0.42).lerp(v.set(0.3, 0.3, 0.42), q); L.soil.value.set(0.1, 0.11, 0.2).lerp(v.set(0.2, 0.18, 0.2), q); }
    // Машина.
    const x = road.x(s), nose = road.turn(s); basis(s, x, nose, M); auto.group.quaternion.setFromRotationMatrix(M); spot(s, 0, 0, auto.group.position); auto.group.rotateX(road.slope(s)); auto.update(s, clamp((road.turn(s + 2.2) - nose) * 1.5, -0.5, 0.5), clamp(Math.abs(speed) / 7), now); auto.beam.value = night; auto.group.visible = p.space < SWAP; auto.group.updateMatrixWorld(true);
    if (Math.abs(speed) > 1.5 && night > 0.35 && Math.random() < 0.5) { spot(s - 2.2, (Math.random() - 0.5) * 1.6, 0.15 + Math.random() * 0.3, v); fire.add({ x: v.x, y: v.y, z: v.z, life: 0.8 + Math.random() * 0.8, s: 0.035, vx: (Math.random() - 0.5) * 0.6, vy: (Math.random() - 0.5) * 0.6, vz: (Math.random() - 0.5) * 0.6, drag: 1.2, r: 1.2, g: 0.8, b: 0.4 }); }
    range?.update(s, cam.position, p.space); puffs?.update(p.space); things.update(now, s, p.space); magic?.update(now, s, p.space, fire); ends?.update((q) => p.space < 0.56 && q - s > -6 && q - s < 60 && has(names[index(q)])); if (magic?.pass(phase === "tale" ? told : 0, now)) on.sound?.("pop"); if (clock < WROTE) gild(clock); if (things.date.visible) mark(phase === "tale" ? told : 0); spring.wave.value = phase === "fly" ? Math.max(0, clock - 90) * 0.021 : 1e5; spring.heart.value.copy(auto.group.position); { const g = things.names, q = g.userData.q as T.Quaternion | undefined; if (q) { g.quaternion.copy(q); g.rotateY(0.05 * Math.sin(time * 0.6)); g.rotateX(0.025 * Math.sin(time * 0.8 + 1)); } }
    if (air) { M.lookAt(cam.position, v.set(0, 0, 0), heroUp); basis(s, 0, 0, M); M.setPosition(cam.position); air.u.frame.value.copy(M); air.u.shift.value.set(p.eye[0], p.eye[1], -(s + p.eye[2])); air.u.many.value = (1 - 0.72 * night) * (1 - span(p.space, 0.05, 0.2)); air.mesh.visible = air.u.many.value > 0.02; }
    // Внутри облака подробная дорога сменяется планетой целиком.
    fog.set(span(p.space, 0.2, 0.44) * (1 - span(p.space, 0.6, 0.8)), clamp((p.space - 0.2) / 0.6), size.w / size.h);
    const whole = p.space > SWAP && !!cosmos; world.group.visible = !whole; haze.value = whole ? 0 : 1; if (!whole) world.sow(cam, high ? 1 : 0.7, p.eye[1] > 12 ? 60 : 27);
    if (cosmos) {
      cosmos.show(whole ? p.space : 0, key); const worn = span(told, leg("space") + 0.44, leg("space") + 0.88); v.copy(cam.position).normalize(); cosmos.wear(worn, v, new T.Vector3(0, 1, 0).applyQuaternion(cam.quaternion), now);
      if (worn > 0.96 && !rung) { rung = true; flash = 1.2; celebrate(); on.sound?.("ring"); } if (worn < 0.7) rung = false; if (worn > 0.98 && Math.random() < 0.012 * dt) celebrate(0.5);
    }
    // Салют над дворцом.
    if (s > 368 && p.space < 0.45 && now > shot) { shot = now + 900 + Math.random() * 1100; const kind = Math.random() < 0.28 ? "heart" : Math.random() < 0.4 ? "ring" : "ball"; spot(398 + Math.random() * 14, (Math.random() - 0.5) * 15, 15 + Math.random() * 9, v); burst(fire, v.x, v.y, v.z, 3.4 + Math.random() * 1.8, kind, high ? 120 : 70, new T.Vector3().subVectors(cam.position, v).normalize(), light.up.value); flash = Math.max(flash, 0.32); }
    fire.update(sec, now);
    const scale = (size.h * size.dpr) / (2 * lens.t); (fire.mesh.material as T.ShaderMaterial).uniforms.scale.value = scale; for (const h of lamps.values()) { (h.material as T.ShaderMaterial).uniforms.scale.value = scale; h.visible = night > 0.03 && !whole; } if (cosmos) (cosmos.fires.material as T.ShaderMaterial).uniforms.scale.value = scale; things.scale(scale);
    shade!.cast(r, (1 - night) * 0.9);
    const glare = since < 1300 ? Math.exp(-Math.max(0, since - 60) / (skipped ? 190 : 270)) * (1 - span(since, 900, 1300)) : 0; sunburst.set(glare, size.w / size.h);
    if (cine && filmy) {
      // Солнце на экране: лучи тем заметнее, чем ближе оно к кадру.
      v.copy(light.sun.value).multiplyScalar(200).add(cam.position).applyMatrix4(cam.matrixWorldInverse); const front = v.z < -1; v.applyMatrix4(cam.projectionMatrix); where.set(v.x * 0.5 + 0.5, v.y * 0.5 + 0.5); const far = Math.max(Math.abs(v.x), Math.abs(v.y));
      cine.render(r, scene, cam, Math.round(size.w * size.dpr), Math.round(size.h * size.dpr), { sun: where, shine: front ? (1 - span(far, 0.9, 1.9)) * (1 - night) * (1 - span(p.space, 0.05, 0.3)) : 0, power: 1 - span(glare, 0.02, 0.6), night });
    } else { r.setRenderTarget(null); r.clear(); r.render(scene, cam); }
    if (first) { first = false; on.fly?.(skipped); }
    guard(now);
  }
  /** Искра пишет имена золотом: начало и длительность каждого слова, миллисекунды от начала посадки. */
  const WRITE = [[2350, 1100], [3330, 360], [3580, 1200]], WROTE = 4850, wrote = [0, 0, 0, 0, 0]; let first = false;
  /** Перо слова i стоит на доле k; искры летят, только когда оно идёт вперёд. size — рост букв, метры. */
  function ink(i: number, m: T.Object3D | undefined, k: number, size: number) {
    const w = things!.trails()[i], { pen } = things!.inks[i]; if (!w || !m || k >= 1) { pen.value = 1e3; if (w && k >= 1) wrote[i] = w.key.length; return; } if (k <= 0) { pen.value = -1e3; wrote[i] = 0; return; }
    const to = w.lo + (w.hi - w.lo) * (k * 0.55 + span(k, 0, 1) * 0.45), from = wrote[i]; let end = from; while (end < w.key.length && w.key[end] < to) end++; while (end > 0 && w.key[end - 1] > to) end--;
    if (!from && end) on.sound?.("gold"); pen.value = to; wrote[i] = end; if (end <= from) return; m.updateWorldMatrix(true, false);
    const put = (j: number, o: Partial<Parameters<typeof fire.add>[0]>) => { v.fromArray(w.at, j * 3).applyMatrix4(m.matrixWorld); fire.add({ x: v.x, y: v.y, z: v.z, life: 0.5, ...o }); }, near = Math.max(from, end - 14);
    for (let j = 0; j < (high ? 3 : 2); j++) put(near + Math.floor(Math.random() * (end - near)), { life: 0.13, s: size * (0.34 + Math.random() * 0.2), r: 1.5, g: 0.95, b: 0.42 });
    for (let j = 0; j < (high ? 11 : 6); j++) { const d = new T.Vector3().randomDirection().multiplyScalar(size * (0.25 + Math.random() ** 2 * 1.7)).addScaledVector(light.up.value, 0.25 * size); put(from + Math.floor(Math.random() * (end - from)), { vx: d.x, vy: d.y, vz: d.z, drag: 1.5, pull: 0.7 * size, life: 0.5 + Math.random() * 1.3, s: size * (0.025 + Math.random() * 0.045), r: 1.6, g: 1.05, b: 0.5, twinkle: 0.8 }); }
  }
  function gild(ms: number) { const g = things!.names; if (ms < WRITE[0][0]) g.visible = false; WRITE.forEach(([from, long], i) => ink(i, g.children[i], clamp((ms - from) / long), 1)); }
  /** Дата проступает над мостом, пока гость к ней подъезжает; назад — стирается. */
  function mark(at: number) { const u = (at - leg("date") - 0.02) / 0.36; [0, 1].forEach((i) => ink(3 + i, things!.date.children[i], clamp(u * 1.7 - i * 0.7), 2.4)); }
  function celebrate(k = 1) { if (!cosmos) return; cosmos.stone.getWorldPosition(v); const n = Math.round((high ? 260 : 140) * k); for (let i = 0; i < n; i++) { const d = new T.Vector3().randomDirection(), q = 14 + Math.random() * 34, w = Math.random(); fire.add({ x: v.x + d.x * 9, y: v.y + d.y * 9, z: v.z + d.z * 9, vx: d.x * q, vy: d.y * q, vz: d.z * q, drag: 0.7, life: 1.2 + Math.random() * 1.8, s: 1.1 + Math.random() * 1.6, r: 1.4, g: 1 + w * 0.3, b: 0.55 + w * 0.8, twinkle: 0.7 }); } }

  // ————— сторож плавности: если телефон не успевает, картинка становится чуть мягче, но не дёргается —————
  let from = 0, frames = 0, slow = 0, trial = 0, undo: (() => void) | null = null, rest = false;
  function guard(now: number) {
    if (rest || hold) { from = 0; return; } frames++; if (!from || now - from > 4000) { from = now; frames = 0; return; } if (now - from < 1000) return; const fps = (frames * 1000) / (now - from); from = now; frames = 0;
    // Легче не стало — значит, телефон сам держит 30 кадров (режим экономии): возвращаем красоту и больше не трогаем.
    if (trial) { if (trial < 0) { trial = -trial; return; } if (fps < trial * 1.12) { undo?.(); hold = true; } trial = 0; return; }
    slow = fps < 43 ? slow + 1 : 0; const low = high ? 1.1 : 0.9; if (slow < 3 || (!filmy && size.dpr <= low)) return; slow = 0; trial = -fps;
    // Сначала снимаем плёнку, затем понемногу убавляем чёткость.
    if (filmy) { dress(false); undo = () => dress(true); return; }
    const was = size.dpr; size.max = Math.max(low, was * 0.75); undo = () => { size.max = was; resize(); }; resize();
  }

  resize();
  return {
    get renderer() { return r; }, scene, cam, load, frame, resize, speak, count, tale, fire,
    /** Все нужные рядом участки уже на месте. */
    get whole() { const at = index(sNow); return !busy.size && sNow >= rear(sNow) && [at, at + 1, at + 2].every((k) => k >= names.length || has(names[k])); },
    get phase() { return phase; }, get ready() { return !!things; }, get info() { return { ...r.info.render, dpr: size.dpr, filmy, s: sNow, told, sectors: world?.sectors.map((q) => q.name) }; },
    /** Куда смещён взгляд на обложке, в долях рисунка. */
    get look() { return cover?.look ?? null; },
    /** Ключ повернули: обложка замирает точно на первом кадре фильма. */
    play(steps: Partial<Steps>) { on = steps; phase = "film"; },
    /** Фильм уже закрыл холст: обложка больше не нужна. */
    roll() { cover?.dispose(); cover = null; },
    /** Экран залит светом: начинаем посадку. fly — первый живой кадр нарисован, land — рассказ открыт. */
    arrive(fast: boolean) { cover?.dispose(); cover = null; phase = "fly"; skipped = fast; clock = fast ? LAND * CUT_IN : 0; pace = fast ? (LAND * (1 - CUT_IN)) / QUICK : 1; since = 0; prev = 0; was = NaN; first = true; },
    skip() { if (phase === "fly" && !skipped) { skipped = true; pace = 3; } },
    /** Сразу в рассказ, без вступления (для проверок и возвращения). */
    jump(t: number) { if (t > leg("dress")) magic?.glow(1); phase = "tale"; cover?.dispose(); cover = null; told = t; was = NaN; clock = WROTE; since = 9999; things?.inks.forEach((q, i) => { if (i < 3) q.pen.value = 1e3; }); },
    colours: (list: string[]) => world?.colours(list), spin(d: number) { spin += d; spinV = d; }, /** Кадры намеренно идут реже: сторож не вмешивается. */ steady(v2: boolean) { rest = v2; },
    get twirl() { return pose(tale.at).space > 0.9; },
    dispose() { cover?.dispose(); shade?.dispose(); cine?.dispose(); r.dispose(); },
  };
}
