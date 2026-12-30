import { $, $$, clamp, mix, onMeasure, onTick, span, view } from "./engine";
import { worlds, wedding } from "./config";
import * as air from "./air";
import * as road from "./road";
import type { Level } from "./quality";

/** Печать в паспорте: одинаковая на дороге и в анкете. */
export const stamp = (i: number, id: string) => { const w = worlds[i]; return `<svg viewBox="0 0 100 100" style="color:${w.ink}"><defs><path id="${id}a" d="M50 50m-34 0a34 34 0 1 1 68 0"/><path id="${id}b" d="M50 50m-41 0a41 41 0 0 0 82 0"/></defs><g fill="none" stroke="currentColor"><circle cx="50" cy="50" r="47" stroke-width="2.4"/><circle cx="50" cy="50" r="43.500" stroke-width=".8"/><circle cx="50" cy="50" r="29" stroke-width="1" stroke-dasharray="2 2"/></g><g fill="currentColor" text-anchor="middle"><text font-size="${w.hello.length > 7 ? 10 : 11.500}" letter-spacing="1"><textPath href="#${id}a" startOffset="50%">${w.hello}</textPath></text><text font-size="${w.place.length > 8 ? 9 : 10.500}"><textPath href="#${id}b" startOffset="50%">${w.place}</textPath></text><path d="M50 31l5 13 15 5v4l-15-2-3 11 5 4v3l-7-2-7 2v-3l5-4-3-11-15 2v-4l15-5z"/></g></svg>`; };

// Растения каждого мира: рисунок, сдвиг от края со стороны рисунка, сдвиг по высоте, ширина.
const PLANTS: [string, number, number, number][][] = [
  [["fir", 2, 60, 17], ["lavender", 50, 61, 15]],
  [["birch", 1, 62, 18], ["hydrangea", 48, 61, 17]],
  [["tulips", 3, 60, 17], ["sakura", 48, 63, 20], ["tulips", 57, 3, 11]],
  [["pomegranate", 1, 62, 19], ["cypress", 57, 60, 6], ["lavender", 47, 62, 13]],
  [["olive", 2, 61, 20], ["tulips", 50, 60, 13]],
  [["hydrangea", 2, 60, 17], ["peony", 48, 61, 18]],
];
export function build() {
  $("#route").style.height = road.END + "rem"; $("#worlds").innerHTML = worlds.map((w, i) => {
    const side = road.onRight(i) ? "right" : "left", y = road.worldY(i);
    const plants = PLANTS[i].map(([n, x, dy, s], k) => `<img class="pop plant" data-src="/media/${n}.webp" alt="" style="${side}:${x}rem;top:${y + dy}rem;width:${s}rem;--d:${k * 0.12 + 0.15}s">`).join("");
    return `<img class="pop view ${side}" data-src="/media/${w.art}.webp" alt="" style="top:${y}rem">${plants}<div class="sign pop ${side}" style="top:${y + 1}rem;--d:.12s"><img data-src="/media/sign.webp" alt=""><p>${i < wedding.schedule.length ? `<time>${wedding.schedule[i]}</time><span data-event="${i}"></span>` : `<span data-t="six"></span>`}</p><i class="stamp">${stamp(i, "r" + i)}</i></div>`;
  }).join("");
  const put = (id: string, y: number) => { $(id).style.top = y + "rem"; };
  put("#letter", road.LETTER); put("#bridge", road.BRIDGE); put("#date", road.BRIDGE + 16); put("#count", road.BRIDGE + 74); put("#plan-title", road.PLAN); put("#dress", road.DRESS); put("#place", road.PALACE);
  $("#palette").innerHTML = wedding.palette.map((c, i) => `<li style="background:${c};--i:${i}"></li>`).join("");
  $("#route").insertAdjacentHTML("beforeend", [["cases", 74, road.LETTER + 102, 21], ["peony", 80, 58, 16], ["sakura", 75, 46, 24], ["hydrangea", 3, 52, 15], ["cypress", 88, road.PLAZA + 4, 7], ["cypress", 5, road.PLAZA + 4, 7], ["jacaranda", 2, road.BRIDGE - 8, 24]].map(([n, x, y, s]) => `<img class="pop plant" data-src="/media/${n}.webp" alt="" style="left:${x}rem;top:${y}rem;width:${s}rem">`).join("")
    + [["balloon1", 3, road.worldY(0) + 56, 15, -0.08], ["balloon2", 80, road.worldY(1) + 58, 14, -0.1], ["balloon1", 4, road.worldY(3) + 60, 13, -0.08]].map(([n, x, y, s, d]) => `<img class="float" data-drift="${d}" data-src="/media/${n}.webp" alt="" style="left:${x}rem;top:${y}rem;width:${s}rem">`).join(""));
}

export function mount(level: Level) {
  const route = $("#route"), car = $("#car"), faces = $$("#car img"), redraw = road.mount($("#ground"), () => view.rem, level === "light" ? 1 : level === "medium" ? 1.5 : 2, air.sheet);
  let top = 0, end = 1, width = view.w, x = 50, y = -30, turn = 0, face = 0; const floats = $$("[data-drift]").map((e) => ({ e, by: +e.dataset.drift!, mid: 0 }));
  onMeasure(() => {
    top = route.getBoundingClientRect().top + scrollY; end = $("#rsvp").getBoundingClientRect().top + scrollY; for (const f of floats) { f.mid = f.e.offsetTop + (f.e.closest("#route") ? top : 0); }
    if (width !== view.w) { width = view.w; redraw(); }
  });
  const steps = [0, 1, 2, 3, 4, 5].map((i) => road.worldY(i) + 14), marks = $$(".stamp"), pass = $$("#passport i");
  onTick((now, dt) => {
    const rem = view.rem, mid = (view.y - top + view.h * 0.5) / rem, start = -24;
    // На мосту машина чуть обгоняет гостя, чтобы не закрывать отсчёт.
    const ahead = 0.26 * span(mid, road.BRIDGE + 10, road.BRIDGE + 80) * (1 - span(mid, road.BRIDGE + 130, road.BRIDGE + 250)), want = (view.y - top + view.h * (0.6 + ahead)) / rem;
    // Машина ждёт в воротах, пока гость не начал листать, и останавливается у дворца.
    const goal = Math.min(road.PLAZA + 2, start + Math.log1p(Math.exp(Math.min(40, (want - start) / 9))) * 9 + Math.max(0, (want - start) / 9 - 40) * 9);
    y = goal; const p = road.at(Math.max(y, 0)), out = clamp((y + 24) / 50), v = Math.abs(view.speed);
    x = p.x; turn += ((y < 24 || y > road.PLAZA - 3 ? 0 : p.slope) - turn) * (1 - Math.exp(-0.25 * dt));
    const next = turn < -0.3 ? 1 : turn > 0.3 ? 2 : Math.abs(turn) < 0.2 ? 0 : face; if (next !== face) { face = next; faces.forEach((f, i) => f.classList.toggle("on", i === face)); }
    const shake = view.still ? 0 : Math.sin(now * 0.021) * Math.min(1, v / 5) * 0.32 + Math.sin(now * 0.006) * 0.08;
    car.style.transform = `translate3d(${x * rem}px,${(y + shake) * rem}px,0) scale(${mix(0.4, 1, out * out * (3 - 2 * out))}) rotate(${clamp(turn, -1, 1) * -3}deg)`;
    if (v > 1.2 && y > 6 && y < road.PLAZA) { const sy = top + (y - 9) * rem - view.y; if (sy > 0 && sy < view.h) air.trail(x * rem, sy, v); }
    if (!view.still) for (const f of floats) { const off = view.y + view.h / 2 - f.mid; if (Math.abs(off) < view.h * 1.4) f.e.style.transform = `translate3d(${Math.sin(now * 0.0005 + f.by * 40) * 1.6 * rem}px,${off * f.by + Math.sin(now * 0.0008 + f.mid) * 1.4 * rem}px,0)`; }
    marks.forEach((m, i) => { const hit = y > steps[i]; if (hit !== m.classList.contains("hit")) { m.classList.toggle("hit", hit); pass[i]?.classList.toggle("hit", hit); if (hit && v < 60 && !view.still) { const r = m.getBoundingClientRect(), left = $("#app").getBoundingClientRect().left; if (r.top > 0 && r.bottom < innerHeight) setTimeout(() => air.burst(r.left - left + r.width / 2, r.top + r.height / 2, 9, 3.5), 260); } } });
    document.documentElement.classList.toggle("moved", view.y > 12);
    const dark = span(view.y + view.h * 0.6, end - view.h * 0.5, end + view.h * 0.3); air.dusk(dark); document.documentElement.classList.toggle("night", dark > 0.5);
  });
  // Объёмная книга: рисунки встают со страницы, когда до них доехали.
  const pops = $$(".pop, .text"); if (view.still) { pops.forEach((e) => e.classList.add("up")); return; }
  const io = new IntersectionObserver((list) => { for (const e of list) { if (e.isIntersecting) e.target.classList.add("up"); else if (e.boundingClientRect.top > innerHeight * 0.9) e.target.classList.remove("up"); } }, { rootMargin: "0px 0px -9% 0px" });
  pops.forEach((e) => io.observe(e));
}
