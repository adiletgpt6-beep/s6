/** Объёмные буквы из любого шрифта страницы: контур снимается с холста, поэтому лигатуры и языки работают сами. */
import * as T from "three";

type P = [number, number];
/** Контуры закрашенного: внутренность слева по ходу, оси — вправо и вверх. */
function trace(a: Uint8ClampedArray, W: number, H: number): P[][] {
  const f = (x: number, y: number) => a[(y * W + x) * 4 + 3] / 255 - 0.5, next = new Map<number, number>(), spot = new Map<number, P>();
  const top = (x: number, y: number) => 2 * (y * W + x), left = (x: number, y: number) => 2 * (y * W + x) + 1;
  for (let y = 0; y < H - 1; y++) for (let x = 0; x < W - 1; x++) {
    const p = f(x, y), q = f(x + 1, y), r = f(x + 1, y + 1), s = f(x, y + 1), k = (p > 0 ? 1 : 0) | (q > 0 ? 2 : 0) | (r > 0 ? 4 : 0) | (s > 0 ? 8 : 0); if (!k || k === 15) continue;
    const t = top(x, y), b = top(x, y + 1), l = left(x, y), e = left(x + 1, y);
    if ((k & 1) !== ((k >> 1) & 1)) spot.set(t, [x + p / (p - q), -y]); if (((k >> 3) & 1) !== ((k >> 2) & 1)) spot.set(b, [x + s / (s - r), -(y + 1)]);
    if ((k & 1) !== ((k >> 3) & 1)) spot.set(l, [x, -(y + p / (p - s))]); if (((k >> 1) & 1) !== ((k >> 2) & 1)) spot.set(e, [x + 1, -(y + q / (q - r))]);
    const go: [number, number][] = ({ 1: [[l, t]], 2: [[t, e]], 3: [[l, e]], 4: [[e, b]], 5: [[l, t], [e, b]], 6: [[t, b]], 7: [[l, b]], 8: [[b, l]], 9: [[b, t]], 10: [[t, e], [b, l]], 11: [[b, e]], 12: [[e, l]], 13: [[e, t]], 14: [[t, l]] } as Record<number, [number, number][]>)[k];
    for (const [i, j] of go) next.set(i, j);
  }
  const out: P[][] = [];
  while (next.size) { const start = next.keys().next().value!; let i = start; const loop: P[] = []; for (;;) { loop.push(spot.get(i)!); const j = next.get(i); next.delete(i); if (j === undefined || j === start) break; i = j; } if (loop.length > 8) out.push(loop); }
  return out;
}
const area = (l: P[]) => l.reduce((s, p, i) => { const q = l[(i + 1) % l.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;
const inside = (p: P, l: P[]) => { let k = false; for (let i = 0, j = l.length - 1; i < l.length; j = i++) if (l[i][1] > p[1] !== l[j][1] > p[1] && p[0] < ((l[j][0] - l[i][0]) * (p[1] - l[i][1])) / (l[j][1] - l[i][1]) + l[i][0]) k = !k; return k; };
/** Лесенка пикселей разглаживается, затем лишние точки выбрасываются. */
function tidy(l: P[], eps: number): P[] {
  const n = l.length; let q = l; for (let k = 0; k < 2; k++) q = q.map((p, i) => { const a = q[(i + n - 1) % n], b = q[(i + 1) % n]; return [p[0] * 0.5 + (a[0] + b[0]) * 0.25, p[1] * 0.5 + (a[1] + b[1]) * 0.25]; });
  const keep = new Uint8Array(n); let far = 0, best = -1; for (let i = 1; i < n; i++) { const d = Math.hypot(q[i][0] - q[0][0], q[i][1] - q[0][1]); if (d > best) { best = d; far = i; } } keep[0] = keep[far] = 1;
  const cut = (a: number, b: number) => { const p = q[a], r = q[b % n], dx = r[0] - p[0], dy = r[1] - p[1], m = Math.hypot(dx, dy) || 1; let w = 0, at = -1; for (let i = a + 1; i < b; i++) { const s = q[i % n], d = Math.abs((s[0] - p[0]) * dy - (s[1] - p[1]) * dx) / m; if (d > w) { w = d; at = i; } } if (w > eps) { keep[at % n] = 1; cut(a, at); cut(at, b); } };
  cut(0, far); cut(far, n); return q.filter((_, i) => keep[i]);
}

export type Look = { face: number[]; edge: number[]; faceMetal: number; edgeMetal: number; gloss?: number; glow?: number };
export const GOLD = [0.93, 0.68, 0.30], IVORY = [1, 0.965, 0.90];
export type Word = { geometry: T.BufferGeometry; width: number; top: number; bottom: number };
/**
 * Слово стоит на линии y = 0, середина в x = 0, лицо смотрит на +z. em — высота кегля в метрах.
 * plane — четыре плоскости под общий живой материал.
 */
export function word(text: string, font: string, em: number, depth: number, bevel: number, look: Look, detail = 1): Word {
  const E = Math.round(190 * detail), c = document.createElement("canvas"), g = c.getContext("2d", { willReadFrequently: true })!, set = (px: number) => { g.font = font.replace("%", px + "px"); };
  set(E); let m = g.measureText(text), k = 1; const wide = m.actualBoundingBoxLeft + m.actualBoundingBoxRight; if (wide > 1900) k = 1900 / wide;
  const px = E * k, L = m.actualBoundingBoxLeft * k + 6, A = m.actualBoundingBoxAscent * k + 6; c.width = Math.ceil(wide * k + 12); c.height = Math.ceil(A + m.actualBoundingBoxDescent * k + 6);
  set(px); m = g.measureText(text); g.fillText(text, L, A);
  const u = em / px, loops = trace(g.getImageData(0, 0, c.width, c.height).data, c.width, c.height).map((l) => tidy(l, 0.28 * detail)).filter((l) => l.length > 3 && Math.abs(area(l)) > 12), mid = c.width / 2;
  const at = loops.map((l) => l.map(([x, y]) => [(x - mid) * u, (y + A) * u] as P)), outer = at.filter((l) => area(l) > 0), holes = at.filter((l) => area(l) < 0);
  const pos: number[] = [], nor: number[] = [], col: number[] = [], mat: number[] = [], id: number[] = [];
  const push = (x: number, y: number, z: number, nx: number, ny: number, nz: number, front: boolean, ao: number) => { pos.push(x, y, z); nor.push(nx * 127 + 128, ny * 127 + 128, nz * 127 + 128, 0); const f = front ? look.face : look.edge; col.push(...f.map((v) => v * 255), 255); mat.push((front ? look.faceMetal : look.edgeMetal) * 255, (look.gloss ?? 0.86) * 255, (look.glow ?? 0) * 255, ao * 255); return pos.length / 3 - 1; };
  const d = depth / 2;
  for (const o of outer) {
    const mine = holes.filter((h) => inside(h[0], o) && !outer.some((q) => q !== o && area(q) < area(o) && inside(h[0], q)));
    const flat = [o, ...mine], tri = T.ShapeUtils.triangulateShape(o.map((p) => new T.Vector2(...p)), mine.map((h) => h.map((p) => new T.Vector2(...p)))), all = flat.flat();
    const base = pos.length / 3, puff = flat.flatMap((l) => l.map((_, i) => { const a = l[(i + l.length - 1) % l.length], b = l[(i + 1) % l.length], x = b[0] - a[0], y = b[1] - a[1], w = Math.hypot(x, y) || 1; return [(y / w) * 0.52, (-x / w) * 0.52]; })); all.forEach((p, i) => push(p[0], p[1], d, puff[i][0], puff[i][1], 0.85, true, 1)); for (const t of tri) id.push(base + t[0], base + t[1], base + t[2]);
    const back = pos.length / 3; for (const p of all) push(p[0], p[1], -d, 0, 0, -1, true, 0.8); for (const t of tri) id.push(back + t[0], back + t[2], back + t[1]);
  }
  // Кромка: от лица фаска выходит наружу, дальше стенка и такая же фаска сзади.
  const rings: [number, number, number][] = [[0, d, 1.25], [0.55, d - bevel * 0.12, 0.95], [0.9, d - bevel * 0.5, 0.45], [1, d - bevel, 0], [1, -d + bevel, 0], [0.75, -d + bevel * 0.3, -0.8], [0, -d, -1.3]];
  for (const l of at) {
    const n = l.length, edge = l.map((p, i) => { const q = l[(i + 1) % n], x = q[0] - p[0], y = q[1] - p[1], w = Math.hypot(x, y) || 1; return [y / w, -x / w] as P; }), list: { p: P; n: P; o: P }[] = [], first: number[] = [], last: number[] = [];
    for (let i = 0; i < n; i++) {
      const a = edge[(i + n - 1) % n], b = edge[i], dot = a[0] * b[0] + a[1] * b[1], sx = a[0] + b[0], sy = a[1] + b[1], w = Math.hypot(sx, sy) || 1, k2 = Math.min(1.6, 1 / Math.max(0.35, w / 2)), o: P = [(sx / w) * k2, (sy / w) * k2];
      last.push(list.length); if (dot > 0.78) list.push({ p: l[i], n: [sx / w, sy / w], o }); else { list.push({ p: l[i], n: a, o }); list.push({ p: l[i], n: b, o }); } first.push(list.length - 1);
    }
    const base = pos.length / 3; for (const [off, z, phi] of rings) for (const v of list) push(v.p[0] + v.o[0] * off * bevel, v.p[1] + v.o[1] * off * bevel, z, v.n[0] * Math.cos(phi), v.n[1] * Math.cos(phi), Math.sin(phi), false, z > 0 ? 1 : 0.86);
    for (let r = 0; r < rings.length - 1; r++) for (let i = 0; i < n; i++) { const p = base + r * list.length + first[i], q = base + r * list.length + last[(i + 1) % n], p2 = p + list.length, q2 = q + list.length; id.push(p, p2, q2, p, q2, q); }
  }
  const G = new T.BufferGeometry(); G.setAttribute("position", new T.Float32BufferAttribute(pos, 3));
  for (const [name, v] of [["n", nor], ["c", col], ["m", mat]] as [string, number[]][]) G.setAttribute(name, new T.BufferAttribute(new Uint8Array(v), 4, true));
  G.setIndex(id); G.computeBoundingBox(); G.computeBoundingSphere(); return { geometry: G, width: G.boundingBox!.max.x - G.boundingBox!.min.x, top: G.boundingBox!.max.y, bottom: G.boundingBox!.min.y };
}
