import { $, $$, refresh, view } from "./engine";
import * as admin from "./admin";
import { burst } from "./air";
import type { Lang } from "./config";
import { t, type Key } from "./i18n";

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));
let lang: Lang = "ky", attend: "yes" | "no" | "" = "", people = 1, mine: admin.Personal | null = null, edit = false, problem: Key | "" = "", busy = false;
const form = () => $<HTMLFormElement>("#form"), nameBox = () => $<HTMLInputElement>("#guest-name"), note = () => $<HTMLTextAreaElement>("#note");

export function speak(l: Lang) { lang = l; paint(); }
function paint() {
  $$("[data-pick]").forEach((b) => b.setAttribute("aria-checked", String(b.dataset.pick === attend)));
  $("#people").hidden = attend !== "yes"; $("#note-field").hidden = !attend;
  $("#note-label").textContent = t(lang, attend === "no" ? "reason" : "wish");
  $("#people output").textContent = String(people);
  $<HTMLButtonElement>("#less").disabled = people <= 1; $<HTMLButtonElement>("#more").disabled = people >= 20;
  $<HTMLButtonElement>("#send").disabled = !attend || busy || problem === "lost";
  $("#problem").textContent = problem ? t(lang, problem) : "";
  $("#thanks-text").textContent = t(lang, attend === "no" ? "sorry" : "seeYou");
  $("#thanks-answer").textContent = attend ? t(lang, attend) + (attend === "yes" && people > 1 ? ` · ${people}` : "") : "";
}
function done() { form().hidden = true; $("#thanks").hidden = false; $("#letter-card h2").hidden = true; paint(); refresh(); }

/** Ответ принят: в приглашение ставят визу, голуби уносят весточку. */
async function seal() {
  const visa = $("#visa"), doves = $("#doves"), card = $("#letter-card");
  // Ответ уже сохранён: сбой украшения не должен помешать благодарности.
  const moving: Animation[] = [], play = (e: Element, k: Keyframe[], o: KeyframeAnimationOptions) => { const a = e.animate(k, o); moving.push(a); return a; };
  try {
    if (view.still) { done(); return; }
    const b = document.createElement("b"); b.textContent = t(lang, "waiting"); visa.replaceChildren(b); visa.classList.toggle("no", attend === "no"); if (attend === "no") b.textContent = t(lang, "thanks");
    $("#send").scrollIntoView({ block: "center", behavior: "smooth" }); await wait(420); visa.hidden = false;
    const spot = $("#send").getBoundingClientRect(), box = card.getBoundingClientRect(); visa.style.top = spot.top - box.top - 60 + "px";
    play(visa, [{ transform: "translate(18vw,-40vh) rotate(24deg) scale(2.6)", opacity: 0 }, { transform: "translate(0,0) rotate(-11deg) scale(1.7)", opacity: 1, offset: 0.6 }, { transform: "translate(0,0) rotate(-11deg) scale(.93)", opacity: 1, offset: 0.82 }, { transform: "translate(0,0) rotate(-11deg) scale(1)", opacity: 1 }], { duration: 720, easing: "cubic-bezier(.5,0,.7,1)", fill: "both" });
    await wait(600); navigator.vibrate?.(30); play(card, [{ transform: "none" }, { transform: "translateY(5px) rotate(.5deg)" }, { transform: "none" }], { duration: 240 });
    const left = $("#app").getBoundingClientRect().left, r = visa.getBoundingClientRect(); burst(r.left - left + r.width / 2, r.top + r.height / 2, 46, 9);
    await wait(500); doves.style.top = spot.top - $("#rsvp").getBoundingClientRect().top - 40 + "px"; doves.classList.add("fly");
    play(doves, [{ transform: "translate(0,30px) scale(.4)", opacity: 0 }, { transform: "translate(-6vw,-14vh) scale(1) rotate(-4deg)", opacity: 1, offset: 0.35 }, { transform: "translate(12vw,-85vh) scale(.5) rotate(6deg)", opacity: 1 }], { duration: 2300, easing: "cubic-bezier(.4,.1,.6,1)", fill: "forwards" });
    await wait(1500);
  } catch (err) { console.warn(err); }
  setTimeout(() => { moving.forEach((a) => a.cancel()); doves.classList.remove("fly"); }, 900); visa.hidden = true; done();
  try { $("#thanks").animate([{ opacity: 0, transform: "translateY(24px)" }, { opacity: 1, transform: "none" }], { duration: 700, easing: "ease-out" }); } catch { /* без украшения */ }
  $("#letter-card").scrollIntoView({ block: "center", behavior: view.still ? "auto" : "smooth" });
}
export function mount(guest: string) {
  nameBox().value = guest;
  $$("[data-pick]").forEach((b) => b.addEventListener("click", () => { attend = b.dataset.pick as "yes" | "no"; paint(); }));
  $("#less").addEventListener("click", () => { people = Math.max(1, people - 1); paint(); });
  $("#more").addEventListener("click", () => { people = Math.min(20, people + 1); paint(); });
  $("#demo").hidden = !admin.demo;
  nameBox().addEventListener("input", () => { $("#need-name").hidden = true; });
  form().addEventListener("submit", async (e) => {
    e.preventDefault(); if (!attend || busy) return;
    if (!nameBox().value.trim()) { $("#need-name").hidden = false; nameBox().focus({ preventScroll: true }); nameBox().scrollIntoView({ block: "center", behavior: view.still ? "auto" : "smooth" }); return; }
    (document.activeElement as HTMLElement | null)?.blur();
    busy = true; problem = ""; paint();
    try {
      const saved = await admin.send({ attend, people, note: note().value.trim() }, nameBox().value.trim(), edit);
      attend = saved.attend; people = saved.people || 1; edit = true;
    } catch (err) { console.warn(err); problem = "failed"; busy = false; paint(); return; }
    await seal(); busy = false; paint();
  });
  // Первое «Назад» во время ответа закрывает клавиатуру, лишнее — ведёт к кнопке отправки, а не с сайта.
  form().addEventListener("focusin", (e) => { if ((e.target as Element).matches("input,textarea") && !history.state?.reply) history.pushState({ reply: true }, ""); });
  addEventListener("popstate", () => { if (form().hidden || busy) return; (document.activeElement as HTMLElement | null)?.blur(); $("#send").scrollIntoView({ block: "center", behavior: view.still ? "auto" : "smooth" }); });
  $("#edit").addEventListener("click", () => { $("#thanks").hidden = true; $("#letter-card h2").hidden = false; form().hidden = false; paint(); refresh(); });
  admin.personal().then((p) => {
    if (!p) return; mine = p; nameBox().value = mine.name; nameBox().readOnly = true;
    if (p.reply) { attend = p.reply.attend; people = p.reply.people || 1; note().value = p.reply.note ?? ""; edit = true; done(); }
  }).catch(() => { problem = "lost"; paint(); });
  paint();
}
