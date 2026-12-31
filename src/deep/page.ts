/** Страница поверх живой сцены: те же тексты, что в рисованной версии, разложены по главам рассказа. */
import { $, $$, clamp, onMeasure, onTick, track, untrack, view } from "../engine";
import { wedding, worlds } from "../config";
import { stamp } from "../journey";
import { film } from "./film";
import { stage, type Steps } from "./stage";
import { LEGS, leg } from "./story";

const PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>';
/** Где в главе виден текст: доли её длины. */
const SHOW: Record<string, [number, number]> = { hero: [-1, 0.24], letter: [0.1, 0.88], date: [0.14, 0.86], count: [0.12, 0.88], plan: [0.04, 0.96], dress: [0.14, 0.88], place: [0.14, 0.9] }, WORLD: [number, number] = [0.13, 0.88];

export type Words = { names: [string, string]; date: [string, string]; script: boolean; places: [string, string][] };
export type Deep = Awaited<ReturnType<typeof raise>>;
export async function raise(o: { high: () => boolean; sure: () => boolean; signal: AbortSignal }) {
  const canvas = $<HTMLCanvasElement>("#deep"), live = await stage({ canvas, high: o.high, sure: o.sure, signal: o.signal, base: "/deep/" });
  let raf = 0, last = performance.now(), open = false, t = 0;
  // Открытка висит ближе стекла: она плывёт вслед за взглядом чуть сильнее лепестков.
  const card = $("#cover .card"), idle = (now: number) => { raf = requestAnimationFrame(idle); const dt = Math.min(50, now - last) / 16.67; last = now; live.frame(now, dt, 0); const q = live.look; if (q) card.style.transform = `translate(calc(var(--px)*${(-q.x * 0.26).toFixed(3)}),calc(var(--px)*${(q.y * 0.26).toFixed(3)}))`; };
  raf = requestAnimationFrame(idle);
  const fit = () => live.resize(); addEventListener("resize", fit);
  // Первый живой кадр сменяет снимок обложки.
  requestAnimationFrame(() => requestAnimationFrame(() => document.documentElement.classList.add("live")));

  const words = async (w: Words) => {
    const text = w.names.join("") + "&", face = w.script ? "'Great Vibes'" : "Forum";
    await Promise.all([document.fonts.load(`100px ${face}`, text), document.fonts.load("100px Forum", w.places.flat().join("") + "0123456789.")]).catch(() => {});
    live.speak({ names: w.names, date: w.date, font: `400 % ${w.script ? face : "Forum"}`, left: [], places: w.places }); squeeze();
  };
  /** Длинные имена остаются в одной строке: буквы уменьшаются, пока строка не поместится. */
  function squeeze() {
    for (const e of $$("#finale strong, #letter .sig, .arrived")) {
      e.style.setProperty("--fs", ""); e.style.width = "max-content"; const own = e.offsetWidth, base = getComputedStyle(e).getPropertyValue("--fs"); e.style.width = "";
      const box = e.parentElement!, look = getComputedStyle(box), wide = Math.min(view.w * 0.9, box.clientWidth - parseFloat(look.paddingLeft) - parseFloat(look.paddingRight));
      if (wide > 0 && own > wide) e.style.setProperty("--fs", `calc(${base} * ${(wide / own).toFixed(3)})`);
    }
  }

  // ————— главы —————
  type Leg = { el: HTMLElement; name: string; top: number; size: number; up: boolean; show: [number, number] };
  const legs: Leg[] = [], tops: number[] = [], sizes: number[] = [];
  /** Переносит готовые тексты со страницы в главы: язык, гость и настройки кабинета продолжают работать с теми же узлами. */
  function assemble() {
    const main = $("main"), rsvp = $("#rsvp"), pick = (s: string) => $(s), signs = $$("#worlds .sign").map((s) => ({ p: s.querySelector("p")!, stamp: s.querySelector(".stamp")! }));
    const parts: Record<string, (Node | string)[]> = {
      hero: [pick("#hero .kicker"), pick("#hero h1"), button("film-play", "movie"), pick("#hero .cue")],
      letter: [pick("#letter")], date: [pick("#date p")], count: [pick("#count")], plan: [pick("#plan-title")],
      dress: [head("dress"), pick("#dress .text")], place: [pick("#place .text")], space: [],
    };
    // Печати называют то место, которое стоит в 3D.
    for (const w of worlds) if (w.deep) for (const e of $$("textPath")) if (e.textContent === w.place) e.textContent = w.deep;
    ["kg", "ru", "kz", "uz", "tr", "en"].forEach((n, i) => { const card = document.createElement("article"); card.className = "ticket"; card.append(signs[i].p, signs[i].stamp); parts[n] = [card]; });
    const made = LEGS.map(([name, size]) => {
      const s = document.createElement("section"), panel = document.createElement("div"); s.className = "leg"; s.dataset.leg = name; s.style.setProperty("--n", String(size)); panel.className = "panel"; panel.append(...parts[name]);
      if (parts[name].length) { const run = document.createElement("div"), hold = document.createElement("div"); run.className = "run"; hold.className = "hold"; hold.append(panel); run.append(hold); s.append(run); }
      return { s, name };
    });
    $("#hero").remove(); $("#route").remove(); $("#finale > img").remove(); $("#rsvp .stars").remove(); made[0].s.id = "hero"; made.forEach(({ s }) => main.insertBefore(s, rsvp));
    $("#finale .bye").append(button("film-again", "movie")); rsvp.dataset.leg = "rsvp"; $("#finale").dataset.leg = "finale";
    for (const { s, name } of made) legs.push({ el: s, name, top: 0, size: 1, up: false, show: SHOW[name] ?? WORLD });
    for (const name of ["rsvp", "finale"]) legs.push({ el: $("#" + name), name, top: 0, size: 1, up: false, show: name === "finale" ? [-0.09, 9] : [-9, 9] });
    untrack(); legs.forEach((l) => track(l.el, () => {}));
    onMeasure(() => { legs.forEach((l, i) => { l.top = tops[i] = l.el.getBoundingClientRect().top + scrollY; l.size = sizes[i] = l.el.offsetHeight; }); live.resize(); squeeze(); });
    onTick(step); twirl();
  }
  function head(key: string) { const h = document.createElement("h2"); h.dataset.t = key; return h; }
  function button(id: string, key: string) { const b = document.createElement("button"); b.type = "button"; b.id = id; b.className = "reel"; b.dataset.film = ""; b.innerHTML = `<i>${PLAY}</i><span data-t="${key}"></span>`; return b; }

  /** Место в рассказе по прокрутке и обратно. */
  const where = (y: number) => { let i = 0; while (i < tops.length - 1 && y >= tops[i + 1]) i++; return i + clamp((y - tops[i]) / sizes[i], 0, 0.9999); };
  const spot = (v: number) => { const i = Math.min(tops.length - 1, Math.floor(v)); return tops[i] + (v - i) * sizes[i]; };
  const pass = $$("#passport i"); let quiet = 0;
  function step(now: number, dt: number) {
    t = where(view.y);
    legs.forEach((l, i) => { const u = t - i, up = u >= l.show[0] && u <= l.show[1]; if (up !== l.up) { l.up = up; l.el.classList.toggle("up", up); } });
    for (let i = 0; i < worlds.length; i++) { const hit = t > leg("kg") + i + 0.3; if (pass[i].classList.contains("hit") !== hit) { pass[i].classList.toggle("hit", hit); $$(".ticket .stamp")[i]?.classList.toggle("hit", hit); if (hit) setTimeout(() => steps.sound?.("stamp"), 620); } }
    document.documentElement.classList.toggle("moved", view.y > 12); document.documentElement.classList.toggle("dusk", t > leg("uz") - 0.1);
    // За анкетой планета вращается сама: хватает половины кадров, телефон не греется.
    quiet = t > leg("rsvp") + 0.2 && t < leg("finale") - 0.2 && !view.speed ? quiet + 1 : 0; live.steady(quiet > 30); if (quiet > 30 && quiet % 2) return;
    live.frame(now, dt, t);
  }
  /** В финале планету можно покрутить пальцем. */
  function twirl() {
    const el = $("#finale"); let x = 0, id = -1;
    el.addEventListener("pointerdown", (e) => { if ((e.target as Element).closest("button,a")) return; id = e.pointerId; x = e.clientX; });
    addEventListener("pointermove", (e) => { if (e.pointerId !== id) return; live.spin((e.clientX - x) * 0.006); x = e.clientX; }, { passive: true });
    for (const n of ["pointerup", "pointercancel"]) addEventListener(n, () => { id = -1; });
  }

  return {
    live, load: live.load, words, assemble, where, spot,
    count: (v: string[], u: string[]) => live.count(v, u),
    colours: () => void live.load.then(() => live.colours(wedding.palette)).catch(() => {}),
    /** Ключ повёрнут: обложка замирает на первом кадре фильма. */
    turn(sound: Steps["sound"]) { steps = { sound }; live.play({ fly: (f) => steps.fly?.(f), land: (f) => steps.land?.(f), sound }); },
    roll: () => live.roll(),
    /** Экран залит светом: дальше кадры ведёт общий такт страницы. */
    arrive(s: Omit<Steps, "sound">, fast: boolean) { steps = { ...steps, ...s }; if (!open) { open = true; cancelAnimationFrame(raf); removeEventListener("resize", fit); } live.arrive(fast); },
    skip: () => live.skip(),
    film: () => film({ spot, where, now: () => t }),
    stamp, dispose() { cancelAnimationFrame(raf); removeEventListener("resize", fit); live.dispose(); },
  };
}
let steps: Partial<Steps> = {};
