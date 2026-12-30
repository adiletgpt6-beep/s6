import { $, onTick, view } from "./engine";
import type { Level } from "./quality";

// Один холст поверх страницы: лепестки на стекле, ветер, шлейф за машиной, праздничные залпы и золотая пыль ночью.
type Bit = { x: number; y: number; vx: number; vy: number; a: number; va: number; s: number; k: number; o: number; stuck: boolean; hold: number; fade?: number };
export const sheet = new Image(); sheet.src = "/media/petals.webp";
let canvas: HTMLCanvasElement, g: CanvasRenderingContext2D, bits: Bit[] = [], W = 0, H = 0, D = 1, calm = 0, level: Level = "medium", night = 0;
const rnd = (a: number, b: number) => a + Math.random() * (b - a);
const limit = () => (level === "light" ? 60 : level === "medium" ? 130 : 220);

export function mount() {
  canvas = $<HTMLCanvasElement>("#air"); g = canvas.getContext("2d")!; size(); addEventListener("resize", size);
}
export const setup = (l: Level) => { level = l; size(); };
function size() { const w = canvas.clientWidth, h = canvas.clientHeight, d = Math.min(devicePixelRatio || 1, level === "light" ? 1 : 2); if (w === W && h === H && d === D && canvas.width > 1) return; const sx = W ? w / W : 1, sy = H ? h / H : 1; for (const b of bits) { b.x *= sx; b.y *= sy; } W = w; H = h; D = d; canvas.width = w * d; canvas.height = h * d; if (glass.on) paint(); }

/** Стекло машины в пикселях; лепестки лежат только на нём. */
export const glass = { on: false, x0: 0, y0: 0, x1: 0, y1: 0 };
export function cover(x0: number, y0: number, x1: number, y1: number, many: boolean) {
  Object.assign(glass, { on: true, x0, y0, x1, y1 }); bits = [];
  const s = W * 0.15, step = s * (many ? 0.36 : 0.46), rows = Math.ceil((y1 - y0) / step) + 1, cols = Math.ceil((x1 - x0) / step) + 1;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const n = Math.random(); bits.push({ x: x0 + (c + (r % 2) / 2) * step + rnd(-6, 6), y: y0 + r * step + rnd(-6, 6), vx: 0, vy: 0, a: rnd(0, 6.3), va: 0, s: s * rnd(0.72, 1.12), k: n < 0.72 ? Math.floor(rnd(0, 8)) : n < 0.93 ? Math.floor(rnd(8, 12)) : Math.floor(rnd(12, 16)), o: 1, stuck: true, hold: rnd(0, 1) }); }
  bits.sort(() => Math.random() - 0.5); paint();
}
const free = (b: Bit, vx: number, vy: number) => { b.stuck = false; b.vx = vx; b.vy = vy; b.va = rnd(-0.16, 0.16); };
/** Щётка с осью (px, py) прошла угол от a0 до a1 (0 — вверх, плюс — вправо) и сметает всё на пути. */
export function sweep(px: number, py: number, r0: number, r1: number, a0: number, a1: number, grip: number) {
  const lo = Math.min(a0, a1) - 0.03, hi = Math.max(a0, a1) + 0.03, dir = Math.sign(a1 - a0) || 1;
  for (const b of bits) {
    if (!b.stuck || b.hold > grip) continue; const dx = b.x - px, dy = b.y - py, r = Math.hypot(dx, dy); if (r < r0 || r > r1) continue; const a = Math.atan2(dx, -dy); if (a < lo || a > hi) continue;
    free(b, (Math.cos(a) * dir * W) / 46 + rnd(-1, 1), (Math.sin(a) * dir * W) / 60 - rnd(1, 4));
  }
}
/** Встречный ветер: оставшиеся лепестки летят прямо на зрителя и мимо него. */
export function gale() { for (const b of bits) if (b.stuck || Math.random() < 0.6) { const dx = b.x - W / 2, dy = b.y - H * 0.32, d = Math.hypot(dx, dy) + 1; free(b, (dx / d) * rnd(5, 13), (dy / d) * rnd(4, 11) - 3); b.s *= 1.25; } for (const b of bits) b.fade = 0.011; glass.on = false; }
export function clear() { glass.on = false; bits = []; paint(); }
export function burst(x: number, y: number, n: number, power = 7) {
  for (let i = 0; i < (level === "light" ? n / 2 : n) && bits.length < limit() * 1.6; i++) { const a = rnd(0, 6.3), v = rnd(0.25, 1) * power; bits.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - power * 0.45, a, va: rnd(-0.2, 0.2), s: W * rnd(0.03, 0.07), k: Math.floor(rnd(0, 13)), o: 1, stuck: false, hold: 0, fade: 0.008 }); }
}
export function trail(x: number, y: number, v: number) { if (bits.length < limit() && Math.random() < Math.min(0.3, v / 40)) bits.push({ x: x + rnd(-W, W) * 0.08, y, vx: rnd(-1, 1), vy: -rnd(0.6, 2.2), a: rnd(0, 6), va: rnd(-0.1, 0.1), s: W * rnd(0.02, 0.038), k: Math.floor(rnd(0, 12)), o: 1, stuck: false, hold: 0, fade: 0.014 }); }
export const dusk = (v: number) => { night = v; };
/** Во время открытия всё едет сквозь стекло вместе с камерой. */
let live = false; export const awake = () => { live = true; };

function put(b: Bit) { if (!sheet.naturalWidth) return; const c = Math.cos(b.a) * D, s = Math.sin(b.a) * D; g.setTransform(c, s, -s, c, b.x * D, b.y * D); g.globalAlpha = b.o; g.drawImage(sheet, (b.k % 4) * 128, Math.floor(b.k / 4) * 128, 128, 128, -b.s / 2, -b.s / 2, b.s, b.s); }
function paint() { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, canvas.width, canvas.height); for (const b of bits) put(b); g.globalAlpha = 1; }
sheet.addEventListener("load", () => { if (canvas && glass.on) paint(); });

let empty = true;
onTick((now, dt) => {
  if (view.still) return;
  if (live && night < 0.7 && now > calm && bits.length < limit() * 0.3) { calm = now + (level === "light" ? 1700 : 800); bits.push({ x: rnd(-0.1, 1) * W, y: -20, vx: rnd(0.1, 0.8), vy: rnd(0.5, 1.2), a: rnd(0, 6), va: rnd(-0.03, 0.03), s: W * rnd(0.025, 0.05), k: Math.floor(rnd(0, 12)), o: 0.95, stuck: false, hold: 0 }); }
  if (!bits.length && night < 0.05) { if (!empty) { paint(); empty = true; } return; }
  empty = false;
  for (const b of bits) { if (b.stuck) continue; b.vx += Math.sin(now * 0.001 + b.s) * 0.02 * dt; b.vx *= 0.986 ** dt; b.vy += (b.vy < 1.4 ? 0.05 : -0.02) * dt; b.x += b.vx * dt; b.y += b.vy * dt - view.speed * 0.55; b.a += b.va * dt; if (b.fade) b.o = Math.max(0, b.o - b.fade * dt); }
  bits = bits.filter((b) => b.stuck || (b.o > 0 && b.y < H + 60 && b.y > -H * 0.4 && b.x > -90 && b.x < W + 90)); paint();
  if (night > 0.05) { // Светлячки
    g.setTransform(D, 0, 0, D, 0, 0); const n = level === "light" ? 12 : 30;
    for (let i = 0; i < n; i++) { const p = i * 2.399, x = ((Math.sin(p * 3.1 + now * 0.00009 * (1 + (i % 3))) + 1) / 2) * W, y = ((((i * 0.618 - now * 0.000012 * (1 + (i % 4)) - view.y * 0.00006) % 1) + 1) % 1) * H, o = night * (0.35 + 0.65 * Math.abs(Math.sin(now * 0.0011 + p))); g.globalAlpha = o * 0.3; g.fillStyle = "#ffd98a"; g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill(); g.globalAlpha = o; g.fillStyle = "#fff3cf"; g.beginPath(); g.arc(x, y, 1.4, 0, 7); g.fill(); }
    g.globalAlpha = 1;
  }
});
