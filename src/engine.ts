import { calm } from "./quality";
export const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const span = (v: number, a: number, b: number) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
export const $ = <T extends HTMLElement = HTMLElement>(s: string, root: ParentNode = document) => root.querySelector(s) as T;
export const $$ = <T extends HTMLElement = HTMLElement>(s: string, root: ParentNode = document) => [...root.querySelectorAll(s)] as T[];

type Track = { el: HTMLElement; top: number; size: number; near: boolean; update: (u: number, end: number) => void };
/** Сцены закреплены через sticky; положение предметов ведёт сглаженная прокрутка. */
export const view = { w: 390, h: 800, big: 844, y: 0, speed: 0, rem: 3.9, still: calm() };
const tracks: Track[] = [];
const ticks: ((now: number, dt: number) => void)[] = [];
const measures: (() => void)[] = [];
let dirty = true, running = false, last = 0, raf = 0;

export function track(target: string | HTMLElement, update: Track["update"]) {
  tracks.push({ el: typeof target === "string" ? $(target) : target, top: 0, size: 1, near: false, update });
}
export const untrack = () => { tracks.length = 0; };
export const onTick = (f: (now: number, dt: number) => void) => void ticks.push(f);
export const onMeasure = (f: () => void) => void measures.push(f);
/**
 * Высота экрана хранится в пикселях и не реагирует на клавиатуру: иначе во встроенных браузерах
 * все сцены сжимаются вместе с окном и гостя уносит от анкеты.
 */
const root = document.documentElement, typing = () => !!document.activeElement?.matches("input,textarea");
let fixedW = 0, fixedH = 0, keyboard = false;
function screen() {
  const w = innerWidth, set = (k: string, v: string) => v ? root.style.setProperty(k, v) : root.style.removeProperty(k);
  if (w === fixedW) {
    if (innerHeight < fixedH * 0.85 && (keyboard || typing())) {
      if (!keyboard) { keyboard = true; setTimeout(() => { const e = document.activeElement, r = e?.getBoundingClientRect(); if (keyboard && typing() && r && (r.top < 0 || r.bottom > innerHeight)) e!.scrollIntoView({ block: "center" }); }, 250); }
      return;
    }
    keyboard = false;
    if (innerHeight === fixedH) return;
  } else keyboard = false;
  // Поворот или другая высота окна: гость остаётся на том же месте той же сцены.
  const card = $("#letter-card").getBoundingClientRect(), inCard = card.top < fixedH && card.bottom > 0;
  // Браузер мог уже сдвинуть прокрутку под новую вёрстку, поэтому место берём из последнего кадра.
  const middle = view.y + fixedH / 2, at = running && !inCard ? tracks.find((t) => t.top <= middle && t.top + t.size > middle) : undefined, u = at ? (middle - at.top) / at.size : 0;
  fixedW = w; fixedH = innerHeight; set("--vh", ""); set("--big", "");
  const small = $("#probe").clientHeight || innerHeight, big = Math.max($("#probe-big").clientHeight, small);
  set("--vh", small / 100 + "px"); set("--big", big / 100 + "px");
  if (!running) return;
  if (inCard) scrollBy(0, $("#letter-card").getBoundingClientRect().top - card.top);
  else if (at) { const r = at.el.getBoundingClientRect(); scrollTo(0, r.top + scrollY + u * r.height - innerHeight / 2); }
  view.y = scrollY;
}

export function measure() {
  screen();
  const probe = $("#probe");
  view.h = probe.clientHeight || innerHeight;
  view.big = Math.max($("#probe-big").clientHeight, view.h);
  view.w = Math.min(innerWidth, 480);
  view.rem = view.w / 100;
  for (const t of tracks) { t.top = t.el.getBoundingClientRect().top + scrollY; t.size = t.el.offsetHeight; }
  measures.forEach((f) => f());
  dirty = true;
}
function frame(now: number) {
  raf = requestAnimationFrame(frame);
  const dt = Math.min(50, now - last) / 16.67; last = now;
  const gap = scrollY - view.y, before = view.y;
  view.y = Math.abs(gap) < 0.3 || Math.abs(gap) > view.h * 2.5 || view.still ? scrollY : view.y + gap * (1 - Math.exp(-0.2 * dt));
  view.speed = view.y - before;
  if (view.speed || dirty) {
    for (const t of tracks) {
      const u = (view.y - t.top) / view.h, end = t.size / view.h, near = u > -1.3 && u < end + 0.3;
      // Последнее обновление за краем оставляет сцену в крайнем положении.
      if (near || t.near || dirty) t.update(view.still ? 0 : u, end);
      t.near = near;
    }
    dirty = false;
  }
  for (const f of ticks) f(now, dt);
}
export function start() {
  if (running) return;
  running = true; measure(); view.y = scrollY; last = performance.now(); raf = requestAnimationFrame(frame);
  addEventListener("resize", measure);
  new ResizeObserver(() => measure()).observe($("main"));
  document.addEventListener("visibilitychange", () => {
    cancelAnimationFrame(raf);
    if (!document.hidden) { last = performance.now(); raf = requestAnimationFrame(frame); }
  });
}
export const refresh = () => { dirty = true; };
/** Длинное слово не рвётся посередине: буквы уменьшаются, пока самое длинное не поместится в строку. */
export function fitWords(selector: string) {
  const unit = parseFloat(getComputedStyle(root).fontSize) || 16;
  for (const e of $$(selector)) {
    e.style.fontSize = ""; const wide = e.clientWidth; if (!wide) continue;
    Object.assign(e.style, { overflowWrap: "normal", width: "min-content" }); const own = e.offsetWidth; Object.assign(e.style, { overflowWrap: "", width: "" });
    if (own > wide) e.style.fontSize = `${((parseFloat(getComputedStyle(e).fontSize) / unit) * (wide / own) * 0.985).toFixed(3)}rem`;
  }
}
