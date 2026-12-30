import "@fontsource/great-vibes/400.css";
import "@fontsource/forum/400.css";
import "@fontsource/literata/400.css";
import "@fontsource/literata/400-italic.css";
import "./styles.css";
import { LANGS, LANG_NAMES, isLang, latin, wedding, type Lang } from "./config";
import { dayMonth, deadline, local, t, weekday, type Key } from "./i18n";
import { $, $$, measure, start, track, view } from "./engine";
import { calm, device, isLevel, pick, type Level } from "./quality";
import { greeting, readGuest } from "./guest";
import * as admin from "./admin";
import * as air from "./air";
import * as journey from "./journey";
import * as music from "./music";
import * as opening from "./opening";
import * as rsvp from "./rsvp";
import * as shop from "./order";

const params = new URLSearchParams(location.search), manual = params.get("mode") === "manual", guest = readGuest(params);
const store = (k: string, v?: string) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch { /* приватный режим */ } return null; };
let lang: Lang = "ky", chosen = false, custom: Record<string, unknown> = {}, order: Lang[] = [...LANGS], level: Level = "medium", forced: Level | null = null, stage: "cover" | "opening" | "open" = "cover";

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
  $$(".pair").forEach((e) => e.classList.toggle("plain", /[өүңқғұһәіӘІӨҮҢҚҒҰҺ]/.test(e.textContent!)));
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
}
function tick() {
  const s = Math.max(0, Math.floor((+new Date(wedding.date) - Date.now()) / 1000)), v = [Math.floor(s / 86400), Math.floor(s / 3600) % 24, Math.floor(s / 60) % 60, s % 60];
  $$("[data-n]").forEach((e, i) => { const x = i ? String(v[i]).padStart(2, "0") : String(v[i]); if (e.textContent !== x) e.textContent = x; });
}
function paintQuality() {
  if (!manual) return;
  const names = t(lang, "levels").split("|"), now = stage === "cover" ? forced ?? pick(device()) : level;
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

/** Рисунки на пути загружаются, пока гость ещё за рулём; на слабом телефоне — уменьшенные. */
function pictures() { $$<HTMLImageElement>("img[data-src]").forEach((i) => { i.decoding = "async"; i.src = level === "light" ? i.dataset.src!.replace(/(kg|ru|kz|uz|tr|en|shop|palace|night|bridge)\.webp$/, "$1-s.webp") : i.dataset.src!; i.removeAttribute("data-src"); }); }
function open() {
  if (stage !== "cover") return;
  stage = "opening"; level = forced ?? pick(device()); document.documentElement.dataset.level = level; paintQuality();
  admin.track("open"); music.begin(); navigator.vibrate?.([14, 60, 30]);
  air.setup(level); start(); pictures();
  const box = $("#cover");
  const inside = (fast: boolean) => {
    box.classList.add("through"); box.classList.toggle("fast", fast); reveal();
    setTimeout(() => box.remove(), view.still ? 0 : fast ? 700 : 1700);
  };
  if (view.still) { air.clear(); inside(true); return; }
  opening.play(inside);
}
function reveal() {
  stage = "open"; document.documentElement.classList.remove("locked"); document.documentElement.classList.add("opened"); scrollTo(0, 0);
  $("#app").inert = false; journey.mount(level); air.awake(); measure(); $("#hero h1").focus({ preventScroll: true });
}

document.documentElement.classList.add("locked"); if (calm()) document.documentElement.classList.add("calm");
history.scrollRestoration = "manual";
for (const id of ["hero", "route", "rsvp", "finale"]) track("#" + id, () => {});
measure(); air.mount(); if (!calm()) { opening.fit(); addEventListener("resize", () => { if (stage === "cover") { measure(); opening.fit(); } }); }
rsvp.mount(guest.name); shop.mount(); menu(); speak(); admin.track("view"); tick(); setInterval(tick, 1000);
$("#seal").addEventListener("click", open);
addEventListener("load", () => setTimeout(() => void music.prepare().catch(() => {}), 500), { once: true });
{ const b = $("#sound"); music.bind((on) => b.setAttribute("aria-pressed", String(on))); b.addEventListener("click", music.toggle); }
if (manual) {
  const btn = $("#quality-now"), box = $("#quality"), show = (v: boolean) => { box.classList.toggle("on", v); box.inert = !v; btn.setAttribute("aria-expanded", String(v)); paintQuality(); };
  btn.hidden = false; btn.addEventListener("click", () => show(!box.classList.contains("on"))); addEventListener("load", paintQuality);
  document.addEventListener("pointerdown", (e) => { if (!(e.target as Element).closest("#quality-now, #quality")) show(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") show(false); });
  $$("#quality button").forEach((b) => b.addEventListener("click", () => {
    forced = b.dataset.level as Level; show(false); params.set("quality", forced);
    // Внутри приглашения картинки уже загружены, поэтому другой режим начинается с обложки.
    if (stage === "cover") history.replaceState(history.state, "", "?" + params); else if (forced !== level) location.replace("?" + params);
  }));
}
admin.settings().then((s) => {
  if (!s) return; if (s.invitationText) custom = s.invitationText;
  if (Array.isArray(s.languages) && s.languages.length === LANGS.length && LANGS.every((l) => (s.languages as unknown[]).includes(l))) { order = s.languages as Lang[]; if (!chosen) lang = order[0]; menu(); }
  speak();
}).catch(() => {});
