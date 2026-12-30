import { clamp } from "./engine";

/** Дорога задана в rem (1rem = 1% ширины экрана) от начала маршрута: y, положение середины x, ширина. Между точками — плавные дуги. */
export const LETTER = 75, BRIDGE = 200, BRIDGE_H = 176.8, PLAN = 434, FIRST = 526, STEP = 134, ROAD = 28;
export const worldY = (i: number) => FIRST + STEP * i;
/** Дорога огибает рисунок с другой стороны: чётные миры справа, нечётные слева. */
export const onRight = (i: number) => i % 2 === 0;
const L = 12.5, R = 87.5, last = worldY(5);
export const DRESS = last + 74, PALACE = DRESS + 182, PLAZA = PALACE + 14, END = PLAZA + 100;
const POINTS: [number, number, number][] = [[-6, 50, 70], [13, 50, 98], [24, 50, 84], [48, 44, 40], [74, L, ROAD], [144, L, ROAD], [BRIDGE + 1, 50, 45], [BRIDGE + BRIDGE_H - 1, 50, 45], [PLAN - 4, L, ROAD]];
for (let i = 0; i < 6; i++) POINTS.push([worldY(i) - 34, onRight(i) ? L : R, ROAD], [worldY(i) + 44, onRight(i) ? L : R, ROAD]);
POINTS.push([DRESS + 24, L, ROAD], [PALACE - 78, L, ROAD], [PALACE - 30, 14, ROAD], [PLAZA - 6, 50, ROAD + 8], [PLAZA + 2, 50, ROAD]);

export function at(y: number) {
  let i = 0; while (i < POINTS.length - 2 && y > POINTS[i + 1][0]) i++;
  const [y0, x0, w0] = POINTS[i], [y1, x1, w1] = POINTS[i + 1], t = clamp((y - y0) / (y1 - y0)), s = t * t * (3 - 2 * t);
  return { x: x0 + (x1 - x0) * s, w: w0 + (w1 - w0) * s, slope: ((x1 - x0) * 6 * t * (1 - t)) / (y1 - y0) };
}

const TILE = 100;
/** Полотно нарезано на куски: рисуются только ближние к экрану, дальние освобождают память. */
export function mount(box: HTMLElement, rem: () => number, detail: number, sprites: HTMLImageElement) {
  const stone = new Image(); stone.src = "/media/stone.webp";
  const tiles = Array.from({ length: Math.ceil(END / TILE) }, (_, i) => { const c = document.createElement("canvas"); c.style.top = i * TILE + "rem"; box.append(c); return c; });
  const edge = (y: number, side: number, extra: number) => { const p = at(y), n = Math.hypot(1, p.slope), d = side * (p.w / 2 + extra); return [p.x + d / n, y - (d * p.slope) / n]; };
  const shape = (g: CanvasRenderingContext2D, a: number, b: number, extra: number) => {
    g.beginPath(); for (let y = a; y <= b; y += 1.5) { const [x, v] = edge(y, -1, extra); g.lineTo(x, v); }
    for (let y = b; y >= a; y -= 1.5) { const [x, v] = edge(y, 1, extra); g.lineTo(x, v); } g.closePath();
  };
  const noise = (n: number) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
  function draw(c: HTMLCanvasElement, i: number) {
    const k = rem() * Math.min(devicePixelRatio || 1, detail); c.width = Math.round(100 * k); c.height = Math.round(TILE * k);
    const g = c.getContext("2d")!; g.scale(k, k); g.translate(0, -i * TILE);
    const a = Math.max(-6, i * TILE - 45), b = Math.min(PLAZA, (i + 1) * TILE + 45), plaza = (e: number) => { g.beginPath(); g.ellipse(50, PLAZA + 3, 43 + e, 21 + e, 0, 0, 7); };
    if (b > a) {
      const near = (i + 1) * TILE > PLAZA - 40, lay = (extra: number, paint: () => void) => { if (near) { plaza(extra); paint(); } shape(g, a, b, extra); paint(); };
      for (const [e, o] of [[4.6, 0.07], [3.2, 0.1], [2, 0.14]]) { g.fillStyle = `rgba(128,146,96,${o})`; lay(e, () => g.fill()); }
      g.fillStyle = "#94795a"; lay(1.15, () => g.fill()); g.fillStyle = "#fff6e6"; lay(0.95, () => g.fill()); g.fillStyle = "#b79d7c"; lay(0.2, () => g.fill());
      const p = g.createPattern(stone, "repeat")!; p.setTransform(new DOMMatrix().scale(78 / stone.naturalWidth)); g.fillStyle = p; lay(0, () => g.fill());
      // Цветы и листья вдоль бордюра.
      for (let n = Math.ceil(a / 3.1); n * 3.1 < b; n++) for (const side of [-1, 1]) {
        const r = noise(n * 2 + side); if (r > 0.62) continue; const y = n * 3.1 + noise(n + 7 * side) * 2; if (y < 50 || (y > BRIDGE - 6 && y < BRIDGE + BRIDGE_H + 6) || y > PLAZA - 24) continue;
        const [x, v] = edge(y, side, 1.4 + noise(n * 3 + side) * 2.6), s = 2.6 + noise(n * 5 + side) * 2.6, f = r < 0.24 ? 12 + Math.floor(noise(n * 7 + side) * 4) : 8 + Math.floor(noise(n * 11 + side) * 4);
        g.save(); g.translate(x, v); g.rotate(r * 20); g.drawImage(sprites, (f % 4) * 128, Math.floor(f / 4) * 128, 128, 128, -s / 2, -s / 2, s, s); g.restore();
      }
    }
    c.dataset.done = "1";
  }
  let ready = false; const seen = new Set<number>();
  const refresh = (all = false) => tiles.forEach((c, i) => {
    if (seen.has(i)) { if (ready && (all || !c.dataset.done)) draw(c, i); } else if (c.dataset.done) { delete c.dataset.done; c.width = c.height = 1; }
  });
  void Promise.all([stone.decode(), sprites.decode()]).then(() => { ready = true; refresh(); }).catch(() => box.classList.add("plain"));
  const watch = new IntersectionObserver((list) => { for (const e of list) { const i = tiles.indexOf(e.target as HTMLCanvasElement); if (e.isIntersecting) seen.add(i); else seen.delete(i); } refresh(); }, { rootMargin: "90% 0px" });
  tiles.forEach((c) => watch.observe(c));
  return () => refresh(true);
}
