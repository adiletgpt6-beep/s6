/**
 * «Смотреть как фильм»: страница листает себя сама, от имён до планеты с кольцом.
 * Режиссёр двигает только прокрутку, поэтому сцены идут так же, как под пальцем. Любое касание останавливает
 * фильм, а продолжается он с того места, где гость оставил страницу.
 */
import { $, $$, view } from "../engine";
import { leg, line, type Leg } from "./story";

/** Сколько букв в секунду спокойно читает каждый. */
const READING = 17;
type Stop = [name: Leg, u: number, seconds: number, read?: string];
/** Монтажный лист: место, сколько секунд до него ехать, какой текст успеть прочесть. */
const CUT: Stop[] = [
  ["hero", 0, 0], ["hero", 0.1, 3.4], ["hero", 0.55, 4.2], ["letter", 0.24, 5], ["letter", 0.74, 5, "#letter"], ["date", 0.3, 3.4], ["date", 0.72, 4.2], ["count", 0.26, 4.4], ["count", 0.74, 5], ["plan", 0.5, 3.8],
  ["kg", 0.3, 4.4], ["kg", 0.74, 4, ".ticket"], ["ru", 0.3, 3.8], ["ru", 0.76, 4.2, ".ticket"], ["kz", 0.3, 3.6], ["kz", 0.74, 3.8, ".ticket"], ["uz", 0.3, 3.8], ["uz", 0.74, 4, ".ticket"], ["tr", 0.3, 3.8], ["tr", 0.76, 4.4, ".ticket"], ["en", 0.34, 4], ["en", 0.8, 4.4, ".ticket"],
  ["dress", 0.32, 4.4], ["dress", 0.76, 4.6, ".text"], ["place", 0.3, 4.6], ["place", 0.76, 6, ".text"], ["space", 0.4, 4.6], ["space", 0.92, 5.4], ["rsvp", 0.04, 3.4], ["rsvp", 0.6, 4.6], ["finale", 0, 4], ["finale", 0.0001, 5],
];
export type Show = "" | "play" | "pause" | "end";
export function film(o: { spot(v: number): number; where(y: number): number; now(): number }) {
  const mini = $("#film"), root = document.documentElement, buttons = () => $$<HTMLButtonElement>("[data-film]");
  let show: Show = "", raf = 0, last = 0, clock = 0, pace = 0, want = 0, foreign = 0, lock: Promise<WakeLockSentinel | null> | undefined, x: number[] = [], place: (v: number) => number = () => 0, shape = "";
  const paint = (s: Show) => { show = s; root.dataset.film = s; mini.hidden = s !== "play" && s !== "pause"; mini.setAttribute("aria-pressed", String(s === "play")); };
  const outline = () => [root.scrollHeight, innerHeight, innerWidth, root.lang].join();
  function survey() {
    let sec = 0; x = []; const y: number[] = [], end = root.scrollHeight - innerHeight;
    CUT.forEach(([name, u, s, read], i) => { const text = read ? (document.querySelector(`[data-leg=${name}] ${read}`)?.textContent?.trim().length ?? 0) / READING : 0; sec += i ? Math.max(s, text) : 0; x.push(sec); y.push(Math.max(y[i - 1] ?? 0, Math.min(end, o.spot(leg(name) + u)))); });
    place = line(x, y); shape = outline();
  }
  const go = (y: number) => { want = y; scrollTo({ top: y, behavior: "instant" }); };
  function seek() { let a = 0, b = x[x.length - 1]; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (place(m) < scrollY - 0.5) a = m; else b = m; } clock = b; }
  function frame(now: number) {
    raf = requestAnimationFrame(frame); const dt = Math.min(0.1, (now - last) / 1000); last = now; pace = Math.min(1, pace + dt / 0.8);
    if (shape !== outline()) { const part = clock; survey(); clock = Math.min(part, x[x.length - 1]); }
    else if (Math.abs(scrollY - want) > Math.max(24, view.h * 0.05)) { if (++foreign > 2) return pause(); } else foreign = 0;
    clock += dt * pace; go(place(clock)); if (clock >= x[x.length - 1]) { halt(); paint("end"); }
  }
  function roll() { last = performance.now(); pace = 0; foreign = 0; want = scrollY; raf = requestAnimationFrame(frame); lock ??= navigator.wakeLock?.request("screen").catch(() => null); }
  function halt() { cancelAnimationFrame(raf); void lock?.then((l) => l?.release()).catch(() => {}); lock = undefined; }
  function pause() { if (show !== "play") return; halt(); paint("pause"); }
  function play(again: boolean) { halt(); survey(); if (again) { clock = 0; go(0); } else seek(); paint("play"); roll(); }
  // Касание принадлежит гостю: страница останавливается под пальцем, кнопки на карточках работают как всегда.
  const own = (e: Event) => !!(e.target as Element | null)?.closest?.("[data-film],#film"), touch = (e: Event) => { if (!own(e)) pause(); };
  for (const n of ["touchstart", "pointerdown", "wheel"]) addEventListener(n, touch, { passive: true });
  addEventListener("keydown", (e) => { if (show !== "play" || own(e) || ["Tab", "Shift", "Control", "Alt", "Meta"].includes(e.key)) return; if ([" ", "Enter"].includes(e.key)) e.preventDefault(); pause(); });
  document.addEventListener("visibilitychange", () => { if (show !== "play") return; if (document.hidden) halt(); else roll(); });
  buttons().forEach((b) => b.addEventListener("click", () => play(b.id === "film-again" || scrollY < view.h)));
  mini.addEventListener("click", () => (show === "play" ? pause() : play(false)));
  paint(""); return { pause, get show() { return show; } };
}
