/** Раскадровка: где машина и где камера в каждую долю прокрутки. Все места — в развёрнутых координатах дороги. */
import * as T from "three";
import { at as place, ROUND } from "./globe";
import { road } from "./planet";

/** Главы и их длина в экранах; анкета и финал — обычной высоты, у них свои точки. Один взмах пальца — одна сцена. */
export const LEGS = [["hero", 1.1], ["letter", 1.15], ["date", 1.1], ["count", 1.15], ["plan", 0.55], ["kg", 1.1], ["ru", 1.1], ["kz", 1.1], ["uz", 1.1], ["tr", 1.1], ["en", 1.1], ["dress", 1.15], ["place", 1.25], ["space", 1.2]] as const;
export type Leg = (typeof LEGS)[number][0] | "rsvp" | "finale";
export const ORDER: Leg[] = [...LEGS.map((l) => l[0]), "rsvp", "finale"];
export const leg = (name: Leg) => ORDER.indexOf(name);

type V = [number, number, number];
/** eye и aim: вправо от оси, над дорогой, вперёд от машины. tip — насколько «верх» кадра наклонён вдоль дороги (для вида из космоса). */
export type Key = { t: number; s: number; eye: V; aim: V; fov: number; tip?: number; space?: number };
const k = (name: Leg, u: number, s: number, eye: V, aim: V, fov = 58, tip = 0, space = 0): Key => ({ t: leg(name) + u, s, eye, aim, fov, tip, space });
/** Камера не замирает и во время чтения: машина едет медленнее, но кадр меняется с каждым движением пальца. */
export const KEYS: Key[] = [
  k("hero", 0, 17, [1.75, 1.35, 6.9], [-0.62, 2.75, -2], 58),
  k("hero", 0.34, 20.4, [2.9, 1.9, 3.1], [-0.4, 1.7, -0.9], 60),
  k("hero", 0.64, 25.4, [2.9, 2.8, -3.9], [-0.2, 1.6, 1.0], 60),
  k("hero", 1, 34, [0.8, 3.1, -7.8], [0, 2.7, 5], 58),
  k("letter", 0.24, 41, [0.2, 3.2, -8.4], [0.1, 4.7, 6], 58),
  k("letter", 0.8, 56, [0.2, 3.2, -8.4], [0.1, 4.7, 6], 58),
  k("letter", 1, 63, [0.3, 3.1, -8.2], [0, 4.0, 6], 58),
  k("date", 0.2, 71, [0.4, 3.0, -8.0], [0, 4.6, 7], 58),
  k("date", 0.78, 80.2, [0.1, 2.4, -7.2], [0, 5.4, 6], 62),
  k("date", 1, 90, [2.6, 3.5, -6.5], [-0.8, 2.4, 3], 60),
  k("count", 0.24, 98.5, [11.6, 6.1, 1.0], [-7, 1.6, 2.1], 60),
  k("count", 0.76, 102.7, [11.1, 6.7, -3.2], [-7, 1.6, -1.9], 60),
  k("count", 1, 113, [2.4, 3.9, -7.4], [-0.3, 2.5, 4], 58),
  k("plan", 0.5, 120, [0.6, 3.3, -8.2], [0, 3.9, 6], 58),
  k("kg", 0, 126.5, [0.4, 2.8, -8.2], [0, 4.2, 6], 58),
  k("kg", 0.26, 140, [-3.2, 2.7, -7.2], [3.5, 3.6, 4], 60),
  k("kg", 0.78, 151, [-3.8, 2.8, -6.4], [3.7, 3.5, 4], 62),
  k("ru", 0, 160.5, [-0.4, 3.1, -8.0], [0.2, 3.6, 6], 58),
  k("ru", 0.26, 173, [2.0, 3.0, -8.2], [-1.9, 5.0, 8], 62),
  k("ru", 0.78, 187, [-2.3, 3.0, -8.2], [2.8, 5.2, 8], 64),
  k("kz", 0, 197.5, [-0.6, 3.2, -8.2], [0.4, 3.7, 6], 58),
  k("kz", 0.26, 212, [-1.6, 2.6, -8.0], [3.6, 5.2, 8], 62),
  k("kz", 0.78, 220.4, [-2.7, 2.7, -7.6], [6.0, 5.9, 8], 64),
  k("uz", 0, 233, [0.2, 3.2, -8.2], [0, 3.8, 6], 58),
  k("uz", 0.26, 243.5, [0.6, 3.0, -8.6], [0, 4.7, 8], 60),
  k("uz", 0.78, 253.4, [-0.2, 2.7, -8.4], [0, 5.3, 8], 63),
  k("tr", 0, 269, [0.3, 3.2, -8.2], [0, 4.0, 6], 58),
  k("tr", 0.26, 282.5, [0.6, 3.0, -8.4], [-0.8, 5.6, 7], 61),
  k("tr", 0.78, 294, [-0.2, 2.7, -8.4], [-0.3, 6.0, 7], 63),
  k("en", 0, 305, [0.5, 3.1, -8.2], [0, 4.0, 6], 58),
  k("en", 0.26, 313.5, [0.5, 3.0, -8.4], [0.2, 4.5, 7], 60),
  k("en", 0.8, 326.5, [0.2, 2.6, -7.6], [0, 3.4, 6], 60),
  k("dress", 0, 338, [0.4, 2.7, -7.8], [0.4, 4.0, 6], 60),
  k("dress", 0.26, 353.5, [5.7, 2.9, 1.5], [-6, 2.0, 1.7], 62),
  k("dress", 0.78, 357.6, [5.4, 3.2, -2.2], [-6, 2.0, -1.8], 62),
  k("place", 0, 369, [1.4, 3.2, -8.0], [0, 3.6, 6], 58),
  k("place", 0.3, 379, [1.6, 2.7, -8.0], [0, 4.7, 6], 60),
  k("place", 0.8, 381, [-1.5, 5.0, -10.4], [0, 4.6, 6], 60),
  k("space", 0, 381, [-1.9, 7.6, -12.4], [0, 3.5, 6], 58, 0, 0.05),
  k("space", 0.35, 381, [-6, 70, -34], [0, 0, 6], 52, 0.35, 0.7),
  k("space", 0.8, 381, [0, 350, 0], [0, -64, 0], 52, 1, 1),
  k("rsvp", 0.5, 381, [0, 372, 0], [0, -64, 0], 52, 1, 1),
  k("finale", 0.2, 381, [0, 372, 0], [0, -64, 0], 52, 1, 1),
  k("finale", 1, 381, [0, 372, 0], [0, -64, 0], 52, 1, 1),
];

/** Фильм: место, сколько секунд до него ехать, какой текст успеть прочесть. */
type Stop = [name: Leg, u: number, seconds: number, read?: string];
export const CUT: Stop[] = [
  ["hero", 0, 0], ["hero", 0.1, 2.6], ["hero", 0.6, 4.4], ["letter", 0.2, 4.6], ["letter", 0.76, 5, "#letter"], ["date", 0.24, 3.4], ["date", 0.74, 4.2], ["count", 0.24, 4.2], ["count", 0.76, 5], ["plan", 0.5, 3.6],
  ["kg", 0.26, 4], ["kg", 0.78, 4, ".ticket"], ["ru", 0.26, 3.6], ["ru", 0.78, 4.2, ".ticket"], ["kz", 0.26, 3.6], ["kz", 0.78, 3.8, ".ticket"], ["uz", 0.26, 3.6], ["uz", 0.78, 4, ".ticket"], ["tr", 0.26, 3.6], ["tr", 0.78, 4.4, ".ticket"], ["en", 0.26, 3.6], ["en", 0.8, 4.4, ".ticket"],
  ["dress", 0.26, 4.2], ["dress", 0.78, 4.6, ".text"], ["place", 0.28, 4.4], ["place", 0.8, 6, ".text"], ["space", 0.4, 4.6], ["space", 0.9, 5.4], ["rsvp", 0.04, 3.4], ["rsvp", 0.6, 4.6], ["finale", 0, 4], ["finale", 0.0001, 5],
];

/** Гладкая кривая через точки без перелётов (Fritsch–Carlson): машина не катится назад, камера не проскакивает. */
export function line(x: number[], y: number[]) {
  const n = x.length, d: number[] = [], m: number[] = []; for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (x[i + 1] - x[i]));
  for (let i = 0; i < n; i++) m.push(i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (() => { const a = x[i] - x[i - 1], b = x[i + 1] - x[i], w1 = 2 * b + a, w2 = b + 2 * a; return (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]); })());
  return (v: number) => {
    if (v <= x[0]) return y[0]; if (v >= x[n - 1]) return y[n - 1]; let i = 0; while (v > x[i + 1]) i++;
    const h = x[i + 1] - x[i], t = (v - x[i]) / h, t2 = t * t, t3 = t2 * t; return y[i] * (2 * t3 - 3 * t2 + 1) + m[i] * h * (t3 - 2 * t2 + t) + y[i + 1] * (3 * t2 - 2 * t3) + m[i + 1] * h * (t3 - t2);
  };
}
export type Pose = { s: number; eye: V; aim: V; fov: number; tip: number; space: number };
export function script(keys = KEYS): (t: number) => Pose {
  const x = keys.map((q) => q.t), f = (g: (q: Key) => number) => line(x, keys.map(g)), s = f((q) => q.s), e = [0, 1, 2].map((i) => f((q) => q.eye[i])), a = [0, 1, 2].map((i) => f((q) => q.aim[i])), v = f((q) => q.fov), tip = f((q) => q.tip ?? 0), sp = f((q) => q.space ?? 0);
  return (t) => ({ s: s(t), eye: e.map((g) => g(t)) as V, aim: a.map((g) => g(t)) as V, fov: v(t), tip: tip(t), space: sp(t) });
}
export const mixPose = (p: Pose, q: Pose, t: number): Pose => { const m = (a: number, b: number) => a + (b - a) * t; return { s: m(p.s, q.s), eye: p.eye.map((v, i) => m(v, q.eye[i])) as V, aim: p.aim.map((v, i) => m(v, q.aim[i])) as V, fov: m(p.fov, q.fov), tip: m(p.tip, q.tip), space: m(p.space, q.space) }; };

/** Точка у дороги в пространстве планеты. */
export function spot(s: number, x: number, h: number, out = new T.Vector3()) { const c = ((s % ROUND) + ROUND) % ROUND, far = Math.min(1, Math.max(0, (h - 30) / 60)); return place(c, x + road.x(c) * (1 - far), h + road.z(c) * (1 - far), out); }
const E = new T.Vector3(), A = new T.Vector3(), U = new T.Vector3(), F = new T.Vector3();
/** Ставит камеру. */
export function shoot(cam: T.PerspectiveCamera, p: Pose, s = p.s) {
  // На поворотах взгляд держится за машину, а не за дальнюю дорогу: пара не уходит из кадра.
  const e = p.eye[2], a = p.aim[2], hold = Math.min(1, Math.max(0, (-e - 2) / 3)) * (1 - p.space), bend = hold > 0 && a > 0 ? road.x(s + a) - road.x(s) - ((road.x(s) - road.x(s + e)) * a) / -e : 0;
  spot(s + e, p.eye[0], p.eye[1], E); spot(s + a, p.aim[0] - bend * hold * 0.85, p.aim[1], A);
  U.copy(E).normalize(); if (p.tip > 0) { const a = (s + p.eye[2]) / 64; F.set(0, -Math.sin(a), -Math.cos(a)); U.lerp(F, p.tip).normalize(); }
  cam.position.copy(E); cam.up.copy(U); cam.lookAt(A); cam.fov = p.fov;
}
