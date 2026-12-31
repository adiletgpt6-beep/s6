import "@fontsource/great-vibes/400.css";
import "@fontsource/forum/400.css";
import "@fontsource/literata/400.css";
import "@fontsource/literata/400-italic.css";
import "./styles.css";
import "./deep/deep.css";
import { LANGS, LANG_NAMES, isLang, latin, wedding, worlds, type Lang } from "./config";
import { dayMonth, deadline, local, t, weekday, type Key } from "./i18n";
import { $, $$, fitWords, measure, onMeasure, start, track, view } from "./engine";
import { calm, device, isLevel, pick, type Level } from "./quality";
import { greeting, readGuest } from "./guest";
import * as admin from "./admin";
import * as air from "./air";
import * as journey from "./journey";
import * as music from "./music";
import * as opening from "./opening";
import { reel, type Reel } from "./reel";
import * as rsvp from "./rsvp";
import * as shop from "./order";
import type { Deep } from "./deep/page";

const params = new URLSearchParams(location.search), manual = params.get("mode") === "manual", guest = readGuest(params);
const store = (k: string, v?: string) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch { /* приватный режим */ } return null; };
let lang: Lang = "ky", chosen = false, custom: Record<string, unknown> = {}, order: Lang[] = [...LANGS], level: Level = "medium", forced: Level | null = null, stage: "cover" | "opening" | "open" = "cover";
/** Объёмная версия (deep) или рисованная (flat): выбирает строка в начале index.html, а при любом сбое остаётся рисованная. */
const root = document.documentElement, flat = () => root.classList.contains("flat"), HAND = /[өүңқғұһәіӘІӨҮҢҚҒҰҺ]/, two = (n: number) => String(n).padStart(2, "0");
let deep: Deep | null = null, coming: Promise<Deep> | null = null, halt: AbortController | null = null, intro: Reel | null = null;
const pause = (ms: number) => new Promise<void>((ok) => setTimeout(ok, ms));
/** Звук сцены и лёгкий отклик телефона вместе с ним: печать, хлопушка, кольцо. */
const BUZZ: Partial<Record<music.Sound, number[]>> = { stamp: [16], pop: [8, 40, 10], ring: [18, 50, 40], dawn: [10, 60, 14, 60, 22] };
const hear = (kind: music.Sound) => { music.sound(kind); const b = BUZZ[kind]; if (b && !document.hidden) navigator.vibrate?.(b); };

{
  const q = params.get("lang"), saved = store("s6-lang");
  if (isLang(q)) { lang = q; chosen = true; } else if (isLang(saved)) { lang = saved; chosen = true; }
  const ql = params.get("quality"); if (isLevel(ql)) forced = ql;
}
journey.build();
$("#passport").innerHTML = [0, 1, 2, 3, 4, 5].map((i) => `<i>${journey.stamp(i, "p" + i)}</i>`).join("");
$<HTMLAnchorElement>("#map-link").href = wedding.map;

function speak() {
  const names = wedding.names[lang], venue = latin(lang) ? wedding.venueLatin : wedding.venue, d = local();
  document.documentElement.lang = lang; document.title = `${names.join(" & ")} · ${t(lang, "title")}`;
  $$("[data-t]").forEach((e) => { e.textContent = t(lang, e.dataset.t as Key); });
  $$("[data-aria]").forEach((e) => e.setAttribute("aria-label", t(lang, e.dataset.aria as Key)));
  $$("[data-names]").forEach((e) => { e.textContent = names.join(" & "); });
  // Буквы имени не рвём на части: у рукописного шрифта соединения идут внутри слова.
  $$("[data-name]").forEach((e) => { e.textContent = names[+e.dataset.name!]; });
  // В рукописном шрифте нет ө, ү, ң, қ и других: такие слова целиком идут шрифтом заголовков.
  $$(".pair").forEach((e) => e.classList.toggle("plain", HAND.test(e.textContent!)));
  $$("[data-greet]").forEach((e) => { e.textContent = greeting(guest, lang); });
  $$("[data-venue]").forEach((e) => { e.textContent = `«${venue}»`; });
  $$("[data-date]").forEach((e) => { e.textContent = `${dayMonth(lang)} ${d.getUTCFullYear()}`; });
  $$("[data-weekday]").forEach((e) => { e.textContent = `${weekday(lang)}, ${wedding.schedule[0]}`; });
  $$("[data-short]").forEach((e) => { e.textContent = `${String(d.getUTCDate()).padStart(2, "0")} · ${String(d.getUTCMonth() + 1).padStart(2, "0")} · ${d.getUTCFullYear()}`; });
  $("#lead").textContent = deadline(lang);
  const own = custom[lang], text = typeof own === "string" && own.trim() ? own : t(lang, "invite"); $("#invite").textContent = text; $("#letter").classList.toggle("long", text.length > 190);
  const units = t(lang, "units").split("|"); $$("[data-unit]").forEach((e) => { e.textContent = units[+e.dataset.unit!]; });
  const events = t(lang, "events").split("|"); $$("[data-event]").forEach((e) => { e.textContent = events[+e.dataset.event!]; });
  const stamp = (x: Date) => x.toISOString().replace(/[-:]/g, "").split(".")[0] + "Z", from = new Date(wedding.date);
  $<HTMLAnchorElement>("#save").href = "https://calendar.google.com/calendar/render?" + new URLSearchParams({ action: "TEMPLATE", text: `${names.join(" & ")} · ${t(lang, "title")}`, dates: `${stamp(from)}/${stamp(new Date(+from + wedding.hours * 36e5))}`, location: `${venue}, ${t(lang, "address")}` });
  $("#lang-now").textContent = lang.toUpperCase();
  $$("#langs button").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.lang === lang)));
  paintQuality(); rsvp.speak(lang); if (document.querySelector("#shop")) shop.speak(lang);
  void deep?.words({ names, date: [`${two(d.getUTCDate())}.${two(d.getUTCMonth() + 1)}`, String(d.getUTCFullYear())], script: !HAND.test(names.join("")), places: worlds.map((w) => [w.hello, w.deep ?? w.place]) }); tick(); fitWords("[data-greet]");
}
function tick() {
  const s = Math.max(0, Math.floor((+new Date(wedding.date) - Date.now()) / 1000)), v = [Math.floor(s / 86400), Math.floor(s / 3600) % 24, Math.floor(s / 60) % 60, s % 60];
  const shown = v.map((n, i) => (i ? two(n) : String(n))); $$("[data-n]").forEach((e) => { const x = shown[+e.dataset.n!]; if (e.textContent !== x) e.textContent = x; });
  deep?.count(shown, t(lang, "units").split("|"));
}
function paintQuality() {
  if (!manual) return;
  const names = t(lang, "levels").split("|"), now = stage === "cover" ? forced ?? (flat() ? "light" : pick(device())) : level;
  $$("#quality button").forEach((b, i) => { const mine = b.dataset.level === now; b.textContent = names[i]; b.setAttribute("aria-checked", String(mine)); if (mine) $("#quality-now").textContent = `${t(lang, "quality")}: ${names[i]}`; });
}
function menu() {
  const box = $("#langs"), btn = $("#lang"), show = (v: boolean) => { box.classList.toggle("on", v); box.inert = !v; btn.setAttribute("aria-expanded", String(v)); };
  box.replaceChildren(...order.map((l, i) => {
    const b = document.createElement("button"); b.type = "button"; b.dataset.lang = l; b.lang = l; b.setAttribute("role", "menuitemradio"); b.style.setProperty("--i", String(i)); b.textContent = LANG_NAMES[l];
    b.addEventListener("click", () => {
      show(false); if (l === lang) return;
      // Гость остаётся на той же сцене, даже если текст стал длиннее.
      const near = $$("main > section, #route article, #route .sign").find((s) => s.getBoundingClientRect().bottom > view.h * 0.4), y = near?.getBoundingClientRect().top ?? 0;
      lang = l; chosen = true; store("s6-lang", l); document.body.classList.add("swap");
      setTimeout(() => { speak(); if (near && stage === "open") scrollBy(0, near.getBoundingClientRect().top - y); document.body.classList.remove("swap"); }, 190);
    });
    return b;
  }));
  if (!btn.dataset.ready) {
    btn.dataset.ready = "1"; btn.addEventListener("click", () => show(!box.classList.contains("on")));
    document.addEventListener("pointerdown", (e) => { if (!(e.target as Element).closest("#lang, #langs")) show(false); });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") show(false); });
  }
}

/** Рисованная обложка: её картинки не тратят трафик, пока работает объёмная. */
function painted() { $$<HTMLImageElement>("img[data-now]").forEach((i) => { i.src = i.dataset.now!; i.removeAttribute("data-now"); }); air.mount(); if (!calm()) opening.fit(); }
/** Объёмная сцена не загрузилась или не по силам телефону: остаётся рисованная версия с теми же данными. */
function flatten(why: unknown) {
  if (flat()) return;
  console.warn("рисованная версия:", why); halt?.abort(); intro?.dispose(); intro = null; deep?.dispose(); deep = null;
  root.classList.remove("deep", "live"); root.classList.add("flat"); measure(); painted(); paintQuality();
}
function raise() {
  halt = new AbortController(); const signal = halt.signal;
  // Фильм вступления едет первым: пока он идёт, догружается дорога.
  const shot = new Image(); shot.src = "/deep/cover.webp";
  intro = reel({ url: () => shot.decode().catch(() => {}).then(() => `/deep/reel${(forced ?? pick(device())) === "high" ? "" : "-m"}.mp4`), signal }); $("#cover .card").before(intro.el);
  const scene = () => import("./deep/page");
  coming = scene().catch(() => new Promise((ok) => setTimeout(ok, 700)).then(scene)).then((m) => m.raise({ signal, high: () => (forced ?? pick(device())) === "high", sure: () => forced === "high" }));
  coming.then((d) => {
    // Скорость сети теперь измерена: по медленной лучше сразу показать лёгкую версию.
    if (stage === "cover" && !forced && pick(device()) === "light") return flatten("медленная сеть");
    deep = d; speak(); d.colours(); d.load.catch((e) => { if (stage === "cover") flatten(e); });
  }, (e) => { if (stage === "cover") flatten(e); });
}
/** Ключ повёрнут: фильм, золотая вспышка и посадка в живую сцену. Ложь — сцена не успела, открываемся рисованной. */
async function fly() {
  const box = $("#cover"), film = intro!, label = $("#seal span"), warm = setTimeout(() => { label.dataset.t = "warm"; label.textContent = t(lang, "warm"); box.classList.add("warm"); }, 900);
  const late = new Promise<never>((_, no) => setTimeout(() => no(new Error("сцена не успела")), 20000)); late.catch(() => {});
  let fast = false; $("#skip").addEventListener("click", () => { fast = true; film.skip(); deep?.skip(); });
  const cue = (name: string) => () => box.classList.add(name), say = (kind: music.Sound) => () => hear(kind);
  box.classList.add("turned"); film.bless(); if (!film.ready) await Promise.race([film.come.catch(() => {}), pause(3000)]);
  if (film.ready && !fast) {
    // Открытку снимает щётка; звуки идут по времени самого фильма.
    clearTimeout(warm); box.classList.remove("warm"); box.classList.add("going"); deep?.turn(hear);
    await film.play([[0.02, say("motor")], [0.56, say("wipe")], [0.80, cue("swept")], [1.55, say("wind")], [1.62, say("wipe")], [2.38, say("wings")], [4.0, say("dawn")]], () => { box.classList.add("rolling"); deep?.roll(); });
  }
  box.classList.add("going", "lit"); film.el.remove();
  try {
    const d = deep ?? await Promise.race([coming!, late]); await Promise.race([d.load, late]); if (flat()) throw new Error("сбой сцены");
    clearTimeout(warm); box.classList.remove("warm"); level = forced ?? pick(device()); if (level === "light") level = "medium"; root.dataset.level = level; paintQuality();
    d.turn(hear); d.assemble(); speak(); start();
    d.arrive({ fly: () => { box.classList.add("through"); film.dispose(); }, land: () => { reveal(); box.remove(); d.film(); air.mount(); air.setup(level); } }, fast);
    return true;
  } catch (e) {
    clearTimeout(warm); label.dataset.t = "tap"; box.classList.remove("warm"); flatten(e); speak(); return false;
  }
}

/** Рисунки на пути загружаются, пока гость ещё за рулём; на слабом телефоне — уменьшенные. */
function pictures() { $$<HTMLImageElement>("img[data-src]").forEach((i) => { i.decoding = "async"; i.src = level === "light" ? i.dataset.src!.replace(/(kg|ru|kz|uz|tr|en|shop|palace|night|bridge)\.webp$/, "$1-s.webp") : i.dataset.src!; i.removeAttribute("data-src"); }); }
async function open() {
  if (stage !== "cover") return;
  stage = "opening"; admin.track("open"); music.begin(); navigator.vibrate?.([14, 60, 30]);
  if (!flat() && await fly()) return;
  level = forced ?? pick(device()); root.dataset.level = level; paintQuality();
  air.setup(level); start(); pictures();
  const box = $("#cover");
  const inside = (fast: boolean) => {
    box.classList.add("through"); box.classList.toggle("fast", fast); reveal();
    setTimeout(() => box.remove(), view.still ? 0 : fast ? 700 : 1700);
  };
  if (view.still) { air.clear(); inside(true); return; }
  // Фильм уже показан, а объёмная сцена не пришла: под золотым светом открываем рисованную, без второго вступления.
  if (box.classList.contains("lit")) { air.clear(); await Promise.race([Promise.all($$<HTMLImageElement>("#hero img[src]").map((i) => i.decode().catch(() => {}))), pause(2500)]); inside(true); return; }
  opening.play(inside);
}
function reveal() {
  stage = "open"; root.classList.remove("locked"); root.classList.add("opened"); scrollTo(0, 0);
  $("#app").inert = false; if (flat()) { journey.mount(level); air.awake(); } measure(); $("#hero h1").focus({ preventScroll: true });
}

root.classList.add("locked"); if (calm()) root.classList.add("calm");
history.scrollRestoration = "manual";
for (const id of ["hero", "route", "rsvp", "finale"]) track("#" + id, () => {});
onMeasure(() => fitWords("[data-greet]")); void document.fonts.ready.then(() => fitWords("[data-greet]"));
measure(); if (flat()) painted(); else raise();
addEventListener("resize", () => { if (stage === "cover") { measure(); if (flat() && !calm()) opening.fit(); } });
rsvp.mount(guest.name); shop.mount(); menu(); speak(); admin.track("view"); tick(); setInterval(tick, 1000);
$("#seal").addEventListener("click", () => void open());
addEventListener("load", () => setTimeout(() => void music.prepare().catch(() => {}), 500), { once: true });
{ const b = $("#sound"); music.bind((on) => b.setAttribute("aria-pressed", String(on))); b.addEventListener("click", music.toggle); }
if (manual) {
  const btn = $("#quality-now"), box = $("#quality"), show = (v: boolean) => { box.classList.toggle("on", v); box.inert = !v; btn.setAttribute("aria-expanded", String(v)); paintQuality(); };
  btn.hidden = false; btn.addEventListener("click", () => show(!box.classList.contains("on"))); addEventListener("load", paintQuality);
  document.addEventListener("pointerdown", (e) => { if (!(e.target as Element).closest("#quality-now, #quality")) show(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") show(false); });
  $$("#quality button").forEach((b) => b.addEventListener("click", () => {
    const same = b.getAttribute("aria-checked") === "true"; forced = b.dataset.level as Level; show(false); params.set("quality", forced);
    // У каждого режима свои модели и картинки, поэтому другой режим начинается с обложки.
    if (same) history.replaceState(history.state, "", "?" + params); else location.replace("?" + params);
  }));
}
admin.settings().then((s) => {
  if (!s) return; if (s.invitationText) custom = s.invitationText;
  if (Array.isArray(s.languages) && s.languages.length === LANGS.length && LANGS.every((l) => (s.languages as unknown[]).includes(l))) { order = s.languages as Lang[]; if (!chosen) lang = order[0]; menu(); }
  speak();
}).catch(() => {});
