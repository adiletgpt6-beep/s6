// Проверка собранного сайта в Chromium: npm run build && npm run preview, затем npm run e2e [адрес]
const { chromium } = require("playwright"), fs = require("fs");
const base = process.argv[2] || "http://localhost:4173", shots = process.env.SHOTS; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch(); let bad = 0;
  const ok = (v, name) => { if (!v) bad++; console.log(v ? "ok  " : "FAIL", name); };
  /** Эти проверки — о рисованной версии: объёмную выключаем, её проверяет e2e-deep. */
  async function page(q, o = {}) {
    const c = await b.newContext({ viewport: { width: o.w || 390, height: o.h || 844 }, isMobile: true, hasTouch: true, reducedMotion: o.calm ? "reduce" : "no-preference" }), p = await c.newPage();
    await p.addInitScript(() => { delete window.WebGL2RenderingContext; });
    p.errors = []; p.on("pageerror", (e) => p.errors.push(e.message)); if (o.block) await p.route(o.block, (r) => o.hang ? undefined : r.abort());
    // Рабочая админка подменена: проверка не оставляет следов в настоящей базе.
    p.sent = []; await p.route("**/api/invitation**", (r) => { if (r.request().method() === "POST") { p.sent.push(r.request().postDataJSON()); return r.fulfill({ status: 204 }); } const inv = r.request().url().includes("invitation="); return r.fulfill({ json: inv ? { name: "Айбек Маматов", reply: null } : {} }); });
    await p.goto(`${base}/?${q}`, { waitUntil: o.hang ? "domcontentloaded" : "load" }); await p.waitForTimeout(300); return p;
  }
  const enter = async (p) => { await p.click("#seal"); await p.click("#skip").catch(() => {}); await p.waitForSelector("html.opened", { timeout: 15000 }); await p.waitForTimeout(1500); };
  /** Прокручивает так, чтобы центр блока встал на середину экрана. */
  const go = async (p, sel) => { await p.evaluate(async (sel) => { const r = document.querySelector(sel).getBoundingClientRect(), y = r.top + r.height / 2 + scrollY - innerHeight / 2, a = scrollY; for (let i = 1; i <= 8; i++) { scrollTo(0, a + (y - a) * i / 8); await new Promise((r) => setTimeout(r, 20)); } }, sel); await p.waitForTimeout(1300); };
  // Текст, вылезший за экран или за свой блок.
  const spill = (p) => p.evaluate(() => { const out = []; if (document.documentElement.scrollWidth > innerWidth) out.push("page"); for (const e of document.querySelectorAll("main h1 span,main h2,main h3,main p,main strong,main a,main button,main small,main time,main .sign span,main #dress b")) { const r = e.getBoundingClientRect(); if (!r.width || getComputedStyle(e).visibility === "hidden" || r.bottom < 0 || r.top > innerHeight) continue; if (e.scrollWidth > e.clientWidth + 2 && e.clientWidth) out.push("wide " + e.textContent.slice(0, 20)); if (r.left < -2 || r.right > innerWidth + 2) out.push("off " + e.textContent.slice(0, 20)); } return out; });
  // Надписи внутри нарисованных табличек и вывесок не выходят за их края, блоки не налезают друг на друга.
  const fits = (p) => p.evaluate(() => {
    const out = [], box = (e) => e.getBoundingClientRect(), text = (e) => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); };
    for (const s of document.querySelectorAll(".sign")) { const a = box(s.querySelector("p")), t = text(s.querySelector("p")); if (t.top < a.top - 2 || t.bottom > a.bottom + 2 || t.left < a.left || t.right > a.right) out.push("табличка: " + s.textContent.trim().slice(0, 24)); }
    { const d = document.querySelector("#date p"), t = text(d), a = box(d); if (t.bottom > a.bottom + 2 || t.left < a.left - 2 || t.right > a.right + 2) out.push("дата"); }
    { const d = document.querySelector("#dress .pop b"), t = text(d), a = box(d); if (t.left < a.left - 1 || t.right > a.right + 1) out.push("вывеска"); }
    const pairs = [["#letter", "#date"], ["#date p", "#count"], ["#count", "#plan-title"], ["#dress .text", "#place .pop"], ["#place .text", "#letter-card"]];
    for (const [x, y] of pairs) if (box(document.querySelector(x)).bottom > box(document.querySelector(y)).top + 2) out.push(`${x} на ${y}`);
    const h = box(document.querySelector("#hero .ride")), v = innerHeight; if (h.bottom - box(document.querySelector("#hero")).top > v * 0.62) out.push("имена низко");
    return out;
  });
  const STOPS = ["#letter", "#date", "#count", "#plan-title", ".sign:nth-of-type(1)", "#dress .pop", "#dress .text", "#place .text", "#letter-card", "#finale .bye"], long = encodeURIComponent("Семья Абдыкадыровых");
  const jobs = [], seen = [[320, 568, ["ky", "kk", "uz"]], [390, 844, ["ru", "uz"]], [430, 932, ["tr", "en"]], [320, 640, ["ru", "en", "tr"]]];
  for (const [w, h, langs] of seen) for (const l of langs) jobs.push(async () => {
    const p = await page(`lang=${l}&guest=${long}${w === 320 && h === 568 ? "&quality=light" : ""}`, { w, h }), tag = `${w}x${h} ${l}`; if (shots) await p.screenshot({ path: `${shots}/${w}x${h}-${l}-0.png` });
    ok(await p.evaluate(() => { const r = (s) => document.querySelector(s).getBoundingClientRect(); return r("#seal").top >= r(".card").bottom - 4 && r("#seal").bottom <= innerHeight && r("#skip").bottom <= innerHeight && r(".card").top >= 0; }), `${tag}: обложка помещается`);
    await enter(p); const found = [];
    let i = 1; for (const s of STOPS) { await go(p, s); let bad = await spill(p); if (bad.length) { await wait(1200); bad = await spill(p); } found.push(...bad.map((x) => `${s}: ${x}`)); if (shots) await p.screenshot({ path: `${shots}/${w}x${h}-${l}-${i++}.png` }); }
    found.push(...await fits(p)); ok(!found.length, `${tag}: вёрстка ${found.slice(0, 5)}`);
    const broken = await p.evaluate(() => [...document.querySelectorAll("main img")].filter((x) => x.loading !== "lazy" && !x.naturalWidth).map((x) => x.src)); ok(!broken.length && !p.errors.length, `${tag}: рисунки на месте, без ошибок ${broken[0] || p.errors[0] || ""}`); await p.context().close();
  });
  jobs.push(async () => { const p = await page("lang=ru"); await p.click("#seal"); await p.waitForTimeout(500); ok(await p.isVisible("#skip"), "«Пропустить» видно во время заставки"); const t = Date.now(); await p.waitForSelector("html.opened", { timeout: 25000 }); ok(await p.waitForFunction(() => !document.querySelector("#cover"), null, { timeout: 8000 }).then(() => true, () => false), `заставка сама доходит до дороги (${((Date.now() - t) / 1000).toFixed(1)} с)`);
    const car = () => p.evaluate(() => { const r = document.querySelector("#car img.on").getBoundingClientRect(); return { x: (r.left + r.right) / 2 / innerWidth, y: (r.top + r.bottom) / 2 / innerHeight }; });
    await go(p, "#letter"); const a = await car(); await go(p, ".sign:nth-of-type(2)"); await go(p, "#place .pop"); const c = await car(); ok(a.x < 0.35 && a.y > 0 && a.y < 1 && c.y > 0 && c.y < 1.05, "машина едет вместе с гостем и паркуется у дворца");
    ok(await p.evaluate(() => document.querySelectorAll(".stamp.hit").length === 6 && document.querySelectorAll("#passport .hit").length === 6), "шесть печатей в паспорте"); await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(900); ok(await p.evaluate(() => !document.querySelector(".stamp.hit") && !document.documentElement.classList.contains("night")) && !p.errors.length, "назад к воротам"); await p.context().close(); });
  // Отсчёт на мосту: машина не закрывает цифры, когда они посередине экрана.
  jobs.push(async () => { const p = await page("lang=ru"); await enter(p); await go(p, "#count"); ok(await p.evaluate(() => document.querySelector("#save").getBoundingClientRect().bottom < document.querySelector("#car img.on").getBoundingClientRect().top + 6), "машина не закрывает отсчёт"); ok((await p.getAttribute("#save", "href") || "").length > 10, "дата добавляется в календарь"); await p.context().close(); });
  jobs.push(async () => { const p = await page("lang=ky", { block: "**/media/*.webp", hang: true }); await p.click("#seal"); await p.waitForSelector("html.opened", { timeout: 20000 }); await p.waitForTimeout(500); ok((await p.textContent("#letter h2")).length > 3 && await p.isVisible("#map-link") && await p.isVisible("#send"), "зависшая сеть: сайт открывается, данные и форма доступны"); await p.context().close(); });
  jobs.push(async () => { const p = await page("lang=ru", { block: "**/media/*.webp" }); await enter(p); await go(p, "#place .text"); ok(await p.isVisible("#map-link") && await p.evaluate(() => document.querySelector("#ground").classList.contains("plain")) && !p.errors.length, "без рисунков остаются дорога, данные и карта " + (p.errors[0] || "")); await p.context().close(); });
  jobs.push(async () => { const p = await page("lang=ru"); await enter(p); const buy = await p.getAttribute("#shop .buy", "href"); ok(/^https:\/\/wa\.me\/996998083828\?text=/.test(buy) && decodeURIComponent(buy).includes("S6") && await p.isVisible("#shop .buy"), "кнопка «Заказать» ведёт в WhatsApp"); await go(p, "#letter"); await p.waitForTimeout(500); ok(await p.isHidden("#shop"), "при чтении кнопки прячутся"); await p.context().close(); });
  jobs.push(async () => {
    const p = await page("lang=ru&guest=Асан&guest_greet_ru=" + encodeURIComponent("Дорогой Асан!")); ok((await p.textContent("#cover .to")) === "Дорогой Асан!", "обращение на открытке"); await enter(p); ok((await p.textContent("#letter h2")) === "Дорогой Асан!", "то же обращение в письме");
    await go(p, "#letter-card"); ok(await p.inputValue("#guest-name") === "Асан", "имя подставлено"); await p.click("[data-pick=yes]"); await p.click("#more"); await p.click("#lang"); await p.click("#langs [data-lang=en]"); await p.waitForTimeout(500); ok(await p.inputValue("#guest-name") === "Асан" && (await p.textContent("#people output")) === "2", "смена языка сохраняет ответ");
    await p.click("#send"); for (const [i, ms] of [500, 500, 500, 700].entries()) { await wait(ms); if (shots) await p.screenshot({ path: `${shots}/visa${i}.png` }); }
    await p.waitForSelector("#thanks:not([hidden])", { timeout: 15000 }); await p.waitForTimeout(900); if (shots) await p.screenshot({ path: shots + "/thanks.png" }); { const x = p.sent.find((v) => v.event === "reply"); ok(x && x.name === "Асан" && x.attend === "yes" && x.people === 2 && p.sent.some((v) => v.event === "view") && p.sent.some((v) => v.event === "open"), "ответ, просмотр и открытие уходят в админку"); } await p.click("#edit"); ok(await p.isVisible("#send"), "ответ можно изменить"); ok(!p.errors.length, "анкета без ошибок " + (p.errors[0] || "")); await p.context().close();
  });
  jobs.push(async () => {
    const id = "3f2b8c1e-5d47-4a9b-8c6d-1e2f3a4b5c6d", p = await page("lang=ru&invitation=" + id); await enter(p); await go(p, "#letter-card"); ok(await p.inputValue("#guest-name") === "Айбек Маматов" && await p.evaluate(() => document.querySelector("#guest-name").readOnly), "личная ссылка: имя из карточки гостя");
    await p.click("[data-pick=no]"); await p.click("#send"); await p.waitForSelector("#thanks:not([hidden])", { timeout: 15000 }); const x = p.sent.find((v) => v.event === "reply"); ok(x.invitation === id && x.attend === "no", "личный ответ привязан к приглашению"); await p.context().close();
  });
  // Во встроенных браузерах (WhatsApp, Instagram) клавиатура сжимает само окно, а «Назад» её закрывает.
  jobs.push(async () => {
    const p = await page("lang=ky"); await enter(p); await go(p, "#letter-card"); await p.click("[data-pick=yes]"); await p.click("#note"); await p.waitForTimeout(500);
    const top = () => p.evaluate(() => Math.round(document.querySelector("#note").getBoundingClientRect().top)), tall = () => p.evaluate(() => document.documentElement.scrollHeight), h0 = await tall();
    await p.setViewportSize({ width: 390, height: 480 }); await p.waitForTimeout(700); const mid = await top(), h1 = await tall(); await p.keyboard.type("Кутуктайбыз");
    ok(mid > -60 && mid < 480 && h1 === h0, `клавиатура открыта: поле на экране (${mid}), высота страницы ${h0} → ${h1}`);
    await p.evaluate(() => document.activeElement.blur()); await p.setViewportSize({ width: 390, height: 600 }); await p.setViewportSize({ width: 390, height: 844 }); await p.waitForTimeout(900); const end = await top();
    ok(end > -60 && end < 844, `клавиатура закрыта: анкета на месте (${end})`);
    const url = p.url(); await p.goBack({ timeout: 3000 }).catch(() => {}); await p.waitForTimeout(900);
    ok(p.url() === url && await p.evaluate(() => { const r = document.querySelector("#send")?.getBoundingClientRect(); return !!r && r.top > 0 && r.bottom < innerHeight; }), "«Назад» при начатом ответе ведёт к кнопке отправки"); if (p.url() !== url) return p.context().close();
    ok(await p.inputValue("#note") === "Кутуктайбыз", "текст сохранился"); await p.click("#send"); await p.waitForTimeout(900); ok(await p.evaluate(() => { const r = document.querySelector("#need-name").getBoundingClientRect(); return r.height > 0 && r.top > 0 && r.bottom < innerHeight; }), "без имени: понятная подсказка на экране"); await p.fill("#guest-name", "Адис"); await p.click("#send"); await p.waitForSelector("#thanks:not([hidden])", { timeout: 15000 }); ok(!p.errors.length, "ответ отправляется после «Назад» " + (p.errors[0] || "")); await p.context().close();
  });
  jobs.push(async () => {
    const p = await page("lang=ky&guest=Асан"); await enter(p); await go(p, "#letter-card"); await p.click("[data-pick=yes]"); await p.evaluate(() => { Element.prototype.animate = () => { throw new Error("нет анимации"); }; }); await p.click("#send");
    ok(await p.waitForSelector("#thanks:not([hidden])", { timeout: 8000 }).then(() => true, () => false) && !(await p.textContent("#problem")), "сбой анимации не выдаётся за потерянный ответ"); await p.context().close();
  });
  jobs.push(async () => {
    const p = await page("lang=ky"); await enter(p); await go(p, ".sign:nth-of-type(3)"); const at = () => p.evaluate(() => { const s = document.querySelector("#route").getBoundingClientRect(); return (innerHeight * 0.5 - s.top) / s.height; }), a = await at();
    await p.setViewportSize({ width: 390, height: 640 }); await p.waitForTimeout(700); const c = await at(); await p.setViewportSize({ width: 844, height: 390 }); await p.waitForTimeout(700); const d = await at();
    ok(Math.abs(a - c) < 0.1 && Math.abs(a - d) < 0.1, `другая высота окна и поворот: то же место дороги ${a.toFixed(2)} ${c.toFixed(2)} ${d.toFixed(2)}`); await p.context().close();
  });
  jobs.push(async () => { const p = await page("lang=ru", { calm: true }); await p.click("#seal"); await p.waitForSelector("html.opened", { timeout: 8000 }); await p.waitForTimeout(900); ok((await p.isVisible("#send")) && (await p.isVisible("#map-link")) && (await p.isVisible("#invite")) && await p.evaluate(() => [...document.querySelectorAll(".pop,.text")].every((e) => +getComputedStyle(e).opacity > 0.9)), "уменьшенное движение: данные, карта и форма доступны"); if (shots) await p.screenshot({ path: shots + "/calm.png", fullPage: true }); ok(!p.errors.length, "уменьшенное движение без ошибок " + (p.errors[0] || "")); await p.context().close(); });
  jobs.push(async () => { const p = await page("lang=xx&mode=manual"); ok((await p.getAttribute("html", "lang")) === "ky", "неизвестный язык — кыргызский"); await p.click("#quality-now"); await p.waitForTimeout(300); if (shots) await p.screenshot({ path: shots + "/quality-menu.png" }); await p.click("#quality [data-level=light]"); await enter(p); ok((await p.getAttribute("html", "data-level")) === "light", "ручной выбор качества"); await p.click("#quality-now"); await p.click("#quality [data-level=high]"); await p.waitForSelector("#seal"); await enter(p); ok((await p.getAttribute("html", "data-level")) === "high", "смена качества внутри приглашения"); ok((await p.getAttribute("#map-link", "href")).startsWith("https://"), "ссылка на карту"); await p.context().close(); });
  jobs.push(async () => { const c = await b.newContext({ viewport: { width: 390, height: 844 } }), p = await c.newPage(); await p.goto(base + "/links/"); await p.click("[data-lang=tr]"); await p.fill("#guest", "Ayşe"); const u = new URL(await p.textContent("#url")); ok(u.searchParams.get("lang") === "tr" && u.searchParams.get("guest") === "Ayşe", "/links собирает личную ссылку"); if (shots) await p.screenshot({ path: shots + "/links.png" }); await c.close(); });
  const n = +(process.env.JOBS || 4), only = process.env.ONLY ? process.env.ONLY.split("/").map(Number) : [1, 1], list = jobs.filter((_, i) => i % only[1] === only[0] - 1);
  await Promise.all(Array.from({ length: n }, async () => { while (list.length) { try { await list.shift()(); } catch (e) { ok(false, e.message.split("\n")[0]); } } }));
  await b.close(); console.log(bad ? `ошибок: ${bad}` : "всё прошло"); process.exit(bad ? 1 : 0);
})();
