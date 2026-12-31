/** Торцы домов: машина подъезжает к ним в упор, а в запечённой модели там гладкая стена. Окна и пилястры стоят на ней в живом свете. */
import * as T from "three";
import { live } from "./live";
import { road } from "./planet";
import { stand } from "./props";

/** Торец на отметке s; дом: середина вдоль дороги, сторона, отступ фасада, глубина, высота (scripts/planet: mansion). */
type Wall = { s: number; mid: number; side: 1 | -1; front: number; deep: number; h: number; arch?: boolean; lit?: boolean };
const WALLS: Wall[] = [
  { s: 166.8, mid: 169.6, side: -1, front: 4.9, deep: 5, h: 5.2 },
  { s: 166.6, mid: 169.2, side: 1, front: 4.9, deep: 5, h: 4.8, arch: true },
  { s: 199, mid: 201.3, side: -1, front: 5.4, deep: 4.5, h: 4.4, arch: true },
  { s: 342.6, mid: 346.9, side: -1, front: 5.75, deep: 4.5, h: 7.2, arch: true, lit: true },
  { s: 342.4, mid: 345.9, side: 1, front: 7.4, deep: 4.5, h: 7.4, arch: true, lit: true },
  { s: 358.9, mid: 362.75, side: 1, front: 5.6, deep: 4.5, h: 7.5, arch: true, lit: true },
];
type P = [number, number, number]; type Look = [metal: number, gloss: number, glow: number, ao: number];
const TRIM = 0xfffaf0, DAY = 0x33506a, WARM = 0xffc26e, DARK = 0x3a3f5e;

/** Одна стена: x вправо, y вверх, +z к гостю; ноль — середина стены на земле. */
function wall(w: Wall) {
  const p: number[] = [], n: number[] = [], c: number[] = [], m: number[] = [], f: number[] = [], a = new T.Vector3(), b = new T.Vector3();
  const face = (q: P[], color: number, look: Look) => {
    a.set(q[1][0] - q[0][0], q[1][1] - q[0][1], q[1][2] - q[0][2]); b.set(q[2][0] - q[0][0], q[2][1] - q[0][1], q[2][2] - q[0][2]); a.cross(b).normalize(); const o = p.length / 3;
    for (const v of q) { p.push(...v); n.push(a.x * 127 + 128, a.y * 127 + 128, a.z * 127 + 128, 0); c.push((color >> 16) & 255, (color >> 8) & 255, color & 255, 255); m.push(...look.map((k) => k * 255)); }
    for (let i = 2; i < q.length; i++) f.push(o, o + i - 1, o + i);
  };
  const stone: Look = [0, 0.1, 0, 1], side: Look = [0, 0.1, 0, 0.72];
  const box = (x0: number, x1: number, y0: number, y1: number, d: number, z = 0) => {
    face([[x0, y0, d], [x1, y0, d], [x1, y1, d], [x0, y1, d]], TRIM, stone); face([[x0, y1, d], [x1, y1, d], [x1, y1, z], [x0, y1, z]], TRIM, stone); face([[x0, y0, z], [x1, y0, z], [x1, y0, d], [x0, y0, d]], TRIM, [0, 0.1, 0, 0.55]);
    face([[x0, y0, z], [x0, y0, d], [x0, y1, d], [x0, y1, z]], TRIM, side); face([[x1, y0, d], [x1, y0, z], [x1, y1, z], [x1, y1, d]], TRIM, side);
  };
  /** Проём снизу вверх против часовой: прямой или с полукруглым верхом. */
  const edge = (r: number, h: number, base: number): [number, number][] => w.arch ? [[-r, base], [r, base], ...Array.from({ length: 11 }, (_, i): [number, number] => [r * Math.cos((i / 10) * Math.PI), h + r * Math.sin((i / 10) * Math.PI)])] : [[-r, base], [r, base], [r, h], [-r, h]];
  const pane = (x: number, y: number, h: number, on: boolean, top: boolean) => {
    const r = 0.34, t = 0.11, high = w.arch ? h - r : h, inn = edge(r, high, 0), out = edge(r + t, w.arch ? high : high + t, 0), at = (q: [number, number], z: number): P => [x + q[0], y + q[1], z];
    face(inn.map((q) => at(q, 0.02)), w.lit ? (on ? WARM : DARK) : DAY, [0, on ? 0.2 : 0.86, on ? 0.5 : 0, 1]);
    for (let i = 1; i < inn.length; i++) { const j = (i + 1) % inn.length; face([at(inn[i], 0.09), at(out[i], 0.09), at(out[j], 0.09), at(inn[j], 0.09)], TRIM, stone); face([at(out[i], 0.09), at(out[i], 0), at(out[j], 0), at(out[j], 0.09)], TRIM, side); face([at(inn[i], 0.02), at(inn[i], 0.09), at(inn[j], 0.09), at(inn[j], 0.02)], TRIM, side); }
    box(x - 0.02, x + 0.02, y, y + (w.arch ? h - 0.02 : h), 0.05, 0.02); for (let k = 1; k < 4; k++) box(x - r, x + r, y + (high * k) / (w.arch ? 3 : 4) - 0.02, y + (high * k) / (w.arch ? 3 : 4) + 0.02, 0.048, 0.02);
    box(x - r - 0.2, x + r + 0.2, y - 0.09, y, 0.17);
    if (w.arch) return; const y1 = y + h + t;
    box(x - r - 0.2, x + r + 0.2, y1, y1 + 0.07, 0.17); if (!top) return;
    const l = x - r - 0.22, e = x + r + 0.22, u = y1 + 0.07, v = u + 0.24; face([[l, u, 0.15], [e, u, 0.15], [x, v, 0.15]], TRIM, stone); face([[l, u, 0.15], [x, v, 0.15], [x, v, 0], [l, u, 0]], TRIM, stone); face([[x, v, 0.15], [e, u, 0.15], [e, u, 0], [x, v, 0]], TRIM, stone);
  };
  const cols = 3, step = w.deep / cols, tall = (w.h - 0.7) / 2;
  for (let i = 0; i < cols; i++) for (let k = 0; k < 2; k++) pane(-w.deep / 2 + (i + 0.5) * step, 0.7 + tall * (k + 0.2), tall * 0.56, !!w.lit && (i * 2 + k * 3 + Math.round(w.s)) % 5 !== 0, k === 1);
  for (let i = 0; i <= cols; i++) { const x = Math.max(-w.deep / 2 + 0.1, Math.min(w.deep / 2 - 0.1, -w.deep / 2 + i * step)); box(x - 0.1, x + 0.1, 0.7, w.h, 0.08); }
  box(-w.deep / 2, w.deep / 2, 0.7 + tall - 0.07, 0.7 + tall + 0.07, 0.11);
  const g = new T.BufferGeometry(), u8 = (d: number[]) => new T.BufferAttribute(new Uint8Array(d), 4, true);
  g.setAttribute("position", new T.BufferAttribute(new Float32Array(p), 3)); g.setAttribute("n", u8(n)); g.setAttribute("c", u8(c)); g.setAttribute("m", u8(m)); g.setIndex(f); return g;
}

export function gables() {
  const group = new T.Group(), mat = live({ both: true, far: true });
  const all = WALLS.map((w) => { const m = new T.Mesh(wall(w), mat); stand(m, w.s - 0.01, road.x(w.mid) - road.x(w.s) + w.side * (w.front + w.deep / 2), -road.z(w.s)); group.add(m); return { m, s: w.s }; });
  return { group, /** near — видна ли стена на этой отметке: дом рядом и уже загружен. */ update(near: (s: number) => boolean) { for (const { m, s } of all) m.visible = near(s); } };
}
