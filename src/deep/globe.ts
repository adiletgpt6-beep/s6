/** Планета: метры вдоль дороги ↔ точки в пространстве. Дорога идёт по экватору, вверх — от центра. */
import * as T from "three";
export const R = 64, ROUND = Math.PI * 2 * R, SECTORS = 10, STEP = ROUND / SECTORS;

/** Точка: s — метры по дороге, x — вправо от оси, z — над уровнем моря. */
export function at(s: number, x: number, z: number, out = new T.Vector3()) {
  const a = s / R, b = x / R, r = R + z, c = Math.cos(b);
  return out.set(r * Math.sin(b), r * c * Math.cos(a), -r * c * Math.sin(a));
}
const X = new T.Vector3(), Y = new T.Vector3(), Z = new T.Vector3();
/** Оси в точке дороги: x вправо, y вверх, −z вперёд. turn > 0 — нос влево. */
export function basis(s: number, x: number, turn: number, out: T.Matrix4) {
  const a = s / R, b = x / R;
  Y.set(Math.sin(b), Math.cos(b) * Math.cos(a), -Math.cos(b) * Math.sin(a));
  Z.set(0, Math.sin(a), Math.cos(a));                 // назад вдоль дороги
  X.crossVectors(Y, Z).normalize();
  const c = Math.cos(turn), n = Math.sin(turn);
  const fx = X.clone().multiplyScalar(c).addScaledVector(Z, -n), fz = Z.clone().multiplyScalar(c).addScaledVector(X, n);
  return out.makeBasis(fx, Y, fz);
}
/** Направление «азимут от движения по часовой, высота» в точке s — в пространстве планеты. */
export function heading(s: number, azimuth: number, elevation: number, out = new T.Vector3()) {
  const a = (azimuth * Math.PI) / 180, e = (elevation * Math.PI) / 180, m = basis(s, 0, 0, new T.Matrix4());
  return out.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)).transformDirection(m);
}
