/** Раскадровка: где машина и где камера в каждую долю прокрутки. Все места — в развёрнутых координатах дороги. */
import * as T from "three";
import { at as place, ROUND } from "./globe";
import { road } from "./planet";

/** Главы и их длина в экранах; анкета и финал — обычной высоты, у них свои точки. */
export const LEGS = [["hero", 2], ["letter", 2.4], ["date", 2.2], ["count", 2.3], ["plan", 1], ["kg", 1.9], ["ru", 1.9], ["kz", 1.8], ["uz", 1.9], ["tr", 1.9], ["en", 1.8], ["dress", 2.2], ["place", 2.7], ["space", 2]] as const;
export type Leg = (typeof LEGS)[number][0] | "rsvp" | "finale";
export const ORDER: Leg[] = [...LEGS.map((l) => l[0]), "rsvp", "finale"];
export const leg = (name: Leg) => ORDER.indexOf(name);

type V = [number, number, number];
/** eye и aim: вправо от оси, над дорогой, вперёд от машины. tip — насколько «верх» кадра наклонён вдоль дороги (для вида из космоса). */
export type Key = { t: number; s: number; eye: V; aim: V; fov: number; tip?: number; space?: number };
const k = (name: Leg, u: number, s: number, eye: V, aim: V, fov = 58, tip = 0, space = 0): Key => ({ t: leg(name) + u, s, eye, aim, fov, tip, space });
export const KEYS: Key[] = [
  k("hero", 0, 17, [1.75, 1.35, 6.9], [-0.62, 2.75, -2], 58),
  k("hero", 0.22, 17.3, [1.75, 1.35, 6.4], [-0.6, 2.6, -2], 58),
  k("hero", 0.5, 22, [2.1, 1.6, 1.6], [-0.3, 1.35, -0.6], 60),
  k("hero", 0.72, 27, [1.9, 2.3, -4.2], [-0.1, 1.5, 1.2], 60),
  k("hero", 1, 34, [0.8, 3.1, -7.8], [0, 2.7, 5], 58),
  k("letter", 0.3, 43, [0.2, 3.2, -8.4], [0.1, 4.7, 6], 58),
  k("letter", 0.75, 54, [0.2, 3.2, -8.4], [0.1, 4.7, 6], 58),
  k("letter", 1, 64, [0.3, 3.1, -8.2], [0, 4.0, 6], 58),
  k("date", 0.3, 73, [0.3, 2.8, -7.8], [0, 5.3, 7], 60),
  k("date", 0.7, 81, [0.2, 2.3, -7.2], [0, 6.4, 6], 62),
  k("date", 1, 92, [2.6, 3.6, -6.5], [-0.8, 2.4, 3], 60),
  k("count", 0.25, 99.6, [11.5, 6.4, 0.2], [-7, 1.6, 1.0], 60),
  k("count", 0.72, 101.4, [11.5, 6.4, -1.0], [-7, 1.6, -0.4], 60),
  k("count", 1, 113, [2.4, 3.9, -7.4], [-0.3, 2.5, 4], 58),
  k("plan", 0.5, 121, [0.6, 3.3, -8.2], [0, 3.9, 6], 58),
  k("kg", 0, 126, [0.4, 2.7, -8.2], [0, 4.2, 6], 58),
  k("kg", 0.32, 141, [3.6, 2.5, -6.2], [-2.6, 3.3, 4], 58),
  k("kg", 0.72, 148, [4.6, 2.5, -4.6], [-4.4, 3.1, 4], 60),
  k("ru", 0, 160, [1.4, 3.1, -8.0], [0, 3.6, 6], 58),
  k("ru", 0.34, 175, [2.4, 3.1, -8.0], [-1.6, 4.5, 8], 60),
  k("ru", 0.72, 180, [2.3, 3.0, -7.8], [-2.0, 4.6, 8], 62),
  k("kz", 0, 197, [-0.6, 3.2, -8.2], [0.4, 3.7, 6], 58),
  k("kz", 0.32, 210.5, [-1.7, 2.7, -7.8], [2.6, 5.4, 8], 62),
  k("kz", 0.72, 215, [-2.0, 2.6, -7.6], [3.4, 5.9, 8], 63),
  k("uz", 0, 233, [0.2, 3.2, -8.2], [0, 3.8, 6], 58),
  k("uz", 0.34, 246, [0.2, 3.0, -8.4], [0, 5.0, 8], 62),
  k("uz", 0.72, 250, [0.1, 2.9, -8.2], [0, 5.0, 8], 62),
  k("tr", 0, 270, [0.5, 3.2, -8.2], [0, 4.0, 6], 58),
  k("tr", 0.34, 284, [0.7, 2.9, -8.0], [-0.3, 6.2, 7], 62),
  k("tr", 0.72, 290, [0.7, 2.8, -8.0], [-0.2, 6.2, 7], 62),
  k("en", 0, 305, [0.5, 3.1, -8.2], [0, 4.0, 6], 58),
  k("en", 0.34, 315.5, [0.5, 2.9, -8.2], [0, 4.4, 7], 60),
  k("en", 0.8, 326, [0.3, 2.6, -7.6], [0, 3.4, 6], 60),
  k("dress", 0, 338, [0.4, 2.7, -7.8], [0.4, 4.0, 6], 60),
  k("dress", 0.3, 361, [4.4, 2.4, -5.0], [-6, 2.3, -5.6], 62),
  k("dress", 0.75, 362, [3.9, 2.3, -5.6], [-6, 2.3, -6.2], 62),
  k("place", 0, 371, [1.2, 3.2, -8.0], [0, 3.6, 6], 58),
  k("place", 0.32, 381, [1.0, 3.0, -8.4], [0, 4.9, 6], 60),
  k("place", 0.75, 381, [-1.6, 3.4, -9.2], [0, 5.0, 6], 60),
  k("space", 0, 381, [-2, 6, -12], [0, 3.5, 6], 58, 0, 0.05),
  k("space", 0.35, 381, [-6, 70, -34], [0, 0, 6], 52, 0.35, 0.7),
  k("space", 0.8, 381, [0, 330, 0], [0, -64, 0], 52, 1, 1),
  k("rsvp", 0.5, 381, [0, 350, 0], [0, -64, 0], 52, 1, 1),
  k("finale", 0.2, 381, [0, 350, 0], [0, -64, 0], 52, 1, 1),
  k("finale", 1, 381, [0, 350, 0], [0, -64, 0], 52, 1, 1),
];

/** Гладкая кривая через точки без перелётов (Fritsch–Carlson): машина не катится назад, камера не проскакивает. */
function line(x: number[], y: number[]) {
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
  spot(s + p.eye[2], p.eye[0], p.eye[1], E); spot(s + p.aim[2], p.aim[0], p.aim[1], A);
  U.copy(E).normalize(); if (p.tip > 0) { const a = (s + p.eye[2]) / 64; F.set(0, -Math.sin(a), -Math.cos(a)); U.lerp(F, p.tip).normalize(); }
  cam.position.copy(E); cam.up.copy(U); cam.lookAt(A); cam.fov = p.fov;
}
