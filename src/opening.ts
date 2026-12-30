import { $, clamp, onTick, view } from "./engine";
import * as air from "./air";

/** Доли экрана, где стоит стекло: рамка приборной панели растянута между верхом и низом (см. .cabin в styles.css). */
export function fit() {
  const w = view.w, h = innerHeight, low = w * 0.847, bottom = h - low + w * 0.16;
  air.cover(w * 0.02, w * 0.015, w * 0.98, bottom, (navigator.hardwareConcurrency ?? 8) > 2);
  return bottom;
}
const wave = (t: number) => (1 - Math.cos(t * Math.PI)) / 2;
/** Щётки делают три взмаха, затем ветер уносит остаток и камера вылетает сквозь стекло. */
export function play(done: (fast: boolean) => void) {
  const bottom = fit(), a = $<HTMLElement>(".w1"), b = $<HTMLElement>(".w2"), w = view.w, box = $("#cover"), T = 820, from = performance.now() + 500;
  let was = 0, over = false, blew = false; const pose = (e: Element, x: number, d: number) => e.setAttribute("transform", `translate(${x} 58) rotate(${d})`), P1 = 27, P2 = 73, y = bottom;
  const finish = (fast: boolean) => { if (over) return; over = true; if (!blew) air.gale(); done(fast); };
  $("#skip").addEventListener("click", () => finish(true), { once: true });
  // Угол взмаха: от −84° (лежит) до +34° и зеркально у второй щётки.
  const angle = (s: number) => -84 + 122 * s;
  onTick((now) => {
    if (over) return; const t = (now - from) / T; if (t < 0) return;
    const n = Math.floor(t), f = clamp(t - n), s = t >= 6 ? 0 : n % 2 ? 1 - wave(f) : wave(f), grip = [0.72, 0.8, 0.9, 0.95, 1, 1][Math.min(n, 5)];
    const d = angle(s); pose(a, P1, d); pose(b, P2, -d);
    const r = Math.PI / 180; air.sweep((P1 / 100) * w, y, w * 0.05, w * 0.52, angle(was) * r, d * r, grip); air.sweep((P2 / 100) * w, y, w * 0.05, w * 0.52, -angle(was) * r, -d * r, grip); was = s;
    if (t > 3.6 && !blew) { blew = true; air.gale(); }
    if (t > 4.9) finish(false);
  });
  setTimeout(() => finish(true), 9000);
  box.classList.add("going");
}
