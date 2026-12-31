// Проверка объёмной версии в Chromium без видеокарты: npm run build && npm run preview, затем npm run e2e:deep [адрес]
// JOBS — сколько страниц сразу, ONLY=2/6 — вторая шестая часть проверок, SHOTS=папка — снимки каждой главы.
const { chromium } = require("playwright"), fs = require("fs");
const base = process.argv[2] || "http://localhost:4173", shots = process.env.SHOTS; if (shots) fs.mkdirSync(shots, { recursive: true });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
/** Главы и доля, на которой их читают. */
const LEGS = [["hero", 0], ["letter", 0.5], ["date", 0.5], ["count", 0.5], ["plan", 0.45], ["kg", 0.55], ["ru", 0.55], ["kz", 0.55], ["uz", 0.55], ["tr", 0.55], ["en", 0.55], ["dress", 0.55], ["place", 0.55]];
(async () => {
  const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }); let bad = 0;
  const ok = (v, name) => { if (!v) bad++; console.log(v ? "ok  " : "FAIL", name); };
  async function page(q, o = {}) {
    const c = await b.newContext({ viewport: { width: o.w || 390, height: o.h || 844 }, isMobile: true, hasTouch: true, reducedMotion: o.calm ? "reduce" : "no-preference" }), p = await c.newPage();
    if (o.init) await p.addInitScript(o.init);
    // Отказ сервера виден сразу: на поток запросов с одного адреса Vercel отвечает 403 «challenge».
    p.on("response", (r) => { if (r.status() >= 400) console.log("     сервер ответил", r.status(), r.headers()["x-vercel-mitigated"] ?? "", new URL(r.url()).pathname); }); p.on("console", (m) => { if (m.text().includes("рисованная версия:")) console.log("     " + m.text().slice(0, 200)); });
    p.errors = []; p.on("pageerror", (e) => p.errors.push(e.message)); if (o.block) await p.route(o.block, (r) => (o.hang ? undefined : r.abort())); if (o.once) { p.lost = new Set(); await p.route(o.once, (r) => { const u = r.request().url(); if (p.lost.has(u)) return r.continue(); p.lost.add(u); return p.lost.size % 2 ? r.abort() : r.fulfill({ status: 503 }); }); }
    // Рабочая админка подменена: проверка не оставляет следов в настоящей базе.
    p.sent = []; await p.route("**/api/invitation**", (r) => { if (r.request().method() === "POST") { p.sent.push(r.request().postDataJSON()); return r.fulfill({ status: 204 }); } return r.fulfill({ json: {} }); });
    await p.goto(`${base}/?${q}`, { waitUntil: "domcontentloaded" }); return p;
  }
  const has = (p, name) => p.evaluate((n) => document.documentElement.classList.contains(n), name);
  const live = (p) => p.waitForSelector("html.live", { timeout: 40000 });
  const enter = async (p, skip = true) => {
    await live(p); await p.click("#seal"); if (skip) { await p.waitForSelector("#cover.going, html.opened", { timeout: 40000 }); await p.evaluate(() => document.querySelector("#skip")?.click()); }
    await p.waitForSelector("html.opened", { timeout: 60000 }); await p.waitForTimeout(500);
  };
  const go = async (p, name, u, ms = 900) => { await p.evaluate(([n, u]) => { const r = document.querySelector(`[data-leg=${n}]`).getBoundingClientRect(); scrollTo({ top: r.top + scrollY + u * r.height, behavior: "instant" }); }, [name, u]); await p.waitForTimeout(ms); };
  /** Что видно в главе: текст целиком на экране, внутри своей карточки и не под кнопками сверху. */
  const look = (p, name) => p.evaluate((name) => {
    const out = [], leg = document.querySelector(`[data-leg=${name}]`), panel = leg.querySelector(".panel"), seen = (e) => { const s = getComputedStyle(e); return s.visibility !== "hidden" && +s.opacity > 0.5; };
    if (document.documentElement.scrollWidth > innerWidth) out.push("страница шире экрана"); if (!leg.classList.contains("up") || !panel || !seen(panel)) return [...out, "текст не показан"];
    const frame = panel.getBoundingClientRect(), box = (e) => e.getBoundingClientRect(), top = Math.max(...["#lang", "#sound"].map((s) => document.querySelector(s) ? box(document.querySelector(s)).bottom : 0));
    for (const e of panel.querySelectorAll("h1,h2,h3,p,a,button,time,small,span")) {
      const r = box(e); if (!r.width || !seen(e) || !e.textContent.trim()) continue; const t = e.textContent.trim().slice(0, 18);
      if (r.left < -1 || r.right > innerWidth + 1 || r.top < -1 || r.bottom > innerHeight + 1) out.push("за экраном: " + t); if (name !== "hero" && r.top < top - 1) out.push("под кнопками: " + t);
      if (e.scrollWidth > e.clientWidth + 2 && e.clientWidth && getComputedStyle(e).display !== "inline") out.push("не помещается: " + t); if (name !== "hero" && (r.left < frame.left - 2 || r.right > frame.right + 2)) out.push("шире карточки: " + t);
    }
    return out;
  }, name);

  /** Ждёт, пока условие на странице станет верным: без видеокарты кадры идут медленно. */
  const shown = (n) => { const e = document.querySelector(`[data-leg=${n}]`), s = e.querySelector(".panel"); return e.classList.contains("up") && +getComputedStyle(s).opacity > 0.98; };
  const until = (p, f, arg) => p.waitForFunction(f, arg, { timeout: 12000, polling: 250 }).then(() => true, () => false);
  const jobs = [], long = encodeURIComponent("Семья Абдыкадыровых-Токтогуловых"), seen = [[320, 568, ["ky", "ru", "uz"]], [390, 844, ["ru", "kk", "tr"]], [430, 932, ["en", "ky"]]];
  for (const [w, h, langs] of seen) for (const l of langs) jobs.push(async () => {
    const p = await page(`lang=${l}&guest=${long}&quality=high`, { w, h }), tag = `${w}x${h} ${l}`; await live(p);
    ok(await p.evaluate(() => { const r = (s) => document.querySelector(s).getBoundingClientRect(); return r("#seal").bottom <= innerHeight && r("#seal span").right <= innerWidth && r(".card").left >= 0 && r(".card").right <= innerWidth && r(".card").bottom < r("#seal").top; }), `${tag}: обложка, открытка и ключ на экране`);
    if (shots) await p.screenshot({ path: `${shots}/${w}-${l}-00.png` }); await enter(p); const found = []; let i = 1;
    for (const [n, u] of LEGS) { await go(p, n, u, shots ? 5000 : 900); await until(p, shown, n); found.push(...(await look(p, n)).map((x) => `${n}: ${x}`)); if (shots) await p.screenshot({ path: `${shots}/${w}-${l}-${String(i++).padStart(2, "0")}.png` }); }
    ok(!found.length, `${tag}: главы читаются ${found.slice(0, 6).join("; ")}`);
    ok(await p.evaluate(() => document.querySelectorAll("#passport .hit").length === 6 && document.querySelectorAll(".ticket .stamp.hit").length === 6), `${tag}: шесть печатей стоят`);
    ok(await p.evaluate(() => { const names = (s) => [...document.querySelectorAll(s)].map((e) => e.textContent).join(); return /Астана/.test(names(".ticket textPath")) && /Астана/.test(names("#passport textPath")) && !/Шарын/.test(document.body.textContent); }), `${tag}: печать Казахстана — Астана, как в сцене`);
    await go(p, "rsvp", 0.4); const card = await p.evaluate(() => { const r = document.querySelector("#letter-card").getBoundingClientRect(); return document.documentElement.scrollWidth <= innerWidth && r.left >= 0 && r.right <= innerWidth; });
    await go(p, "finale", 0, 1800); const bye = await until(p, () => [...document.querySelectorAll("#finale .bye > *")].every((e) => { const r = e.getBoundingClientRect(); return +getComputedStyle(e).opacity > 0.9 && r.left >= 0 && r.right <= innerWidth && r.top > 40 && r.bottom <= innerHeight; }));
    if (shots) await p.screenshot({ path: `${shots}/${w}-${l}-20.png` }); ok(card && bye, `${tag}: анкета и финал помещаются`); ok(!p.errors.length, `${tag}: без ошибок ${p.errors[0] || ""}`); await p.context().close();
  });
  // Вступление целиком: фильм идёт, щётка снимает открытку, живая сцена открывается сама.
  jobs.push(async () => {
    const p = await page("lang=ru&quality=high"); await live(p); await p.click("#seal"); await p.waitForSelector("#cover.rolling", { timeout: 40000 });
    ok(await p.evaluate(() => { const r = document.querySelector("#skip").getBoundingClientRect(); return r.right > innerWidth * 0.6 && r.top > innerHeight * 0.8 && r.bottom <= innerHeight; }), "«Пропустить» внизу справа во время вступления");
    const film = await p.evaluate(() => { const v = document.querySelector("#reel"), r = v.getBoundingClientRect(); return { w: v.videoWidth, h: v.videoHeight, long: v.duration, muted: v.muted, full: r.left <= 0 && r.right >= innerWidth && r.top <= 1 && Math.abs(r.bottom - innerHeight) < 2 }; });
    ok(film.w >= 700 && Math.abs(film.h / film.w - 2) < 0.02 && film.long > 4.6 && film.long < 5.4 && film.muted && film.full, `фильм ${film.w}×${film.h}, ${film.long.toFixed(2)} с, закрывает экран`);
    const swept = await until(p, () => document.querySelector("#cover.swept, #cover.lit")); await p.waitForSelector("#cover.through", { timeout: 40000 }); ok(swept, "щётка снимает открытку, после фильма виден живой мир");
    await p.waitForSelector("html.opened", { timeout: 60000 }); ok(await has(p, "deep") && await p.evaluate(() => !document.querySelector("#cover") && !document.querySelector("#reel")), "вступление доходит до первого кадра само"); ok(!p.errors.length, "вступление без ошибок " + (p.errors[0] || "")); await p.context().close();
  });
  // «Пропустить» во время посадки тоже работает.
  jobs.push(async () => { const p = await page("lang=ru&quality=high"); await live(p); await p.click("#seal"); await p.waitForSelector("#cover.through", { timeout: 60000 }); await p.click("#skip"); await p.waitForSelector("html.opened", { timeout: 30000 }); ok(await has(p, "deep") && !p.errors.length, "«Пропустить» во время посадки " + (p.errors[0] || "")); await p.context().close(); });
  // Фильм не скачался или завис: гость сразу попадает в живую сцену.
  for (const hang of [false, true]) jobs.push(async () => { const p = await page("lang=ru&quality=high", { block: "**/deep/reel*", hang }); await live(p); await p.click("#seal"); await p.waitForSelector("html.opened", { timeout: 60000 }); await p.waitForTimeout(500); ok(await has(p, "deep") && await p.evaluate(() => !document.querySelector("#cover")) && !(await look(p, "hero")).length && !p.errors.length, (hang ? "фильм завис" : "фильм не скачался") + ": живая сцена открылась " + (p.errors[0] || "")); await p.context().close(); });
  // Прокрутка назад и смена языка посреди рассказа.
  jobs.push(async () => {
    const p = await page("lang=ru&quality=high"); await enter(p); await go(p, "tr", 0.55, 1500); const hits = () => p.evaluate(() => document.querySelectorAll("#passport .hit").length); const a = await hits(); await go(p, "ru", 0.55, 1500); const c = await hits();
    ok(a === 5 && c === 2 && !(await look(p, "ru")).length, `назад по дороге: печатей ${a} → ${c}, билет читается`); const y = await p.evaluate(() => document.querySelector("[data-leg=ru]").getBoundingClientRect().top);
    await p.click("#lang"); await p.click("#langs [data-lang=kk]"); await p.waitForTimeout(900); const d = await p.evaluate(() => [document.documentElement.lang, document.querySelector("[data-leg=ru]").getBoundingClientRect().top]); ok(d[0] === "kk" && Math.abs(d[1] - y) < 4 && !(await look(p, "ru")).length, "язык сменился на той же сцене"); ok(!p.errors.length, "без ошибок " + (p.errors[0] || "")); await p.context().close();
  });
  // Фильм: сам едет, останавливается от касания, продолжает с того же места.
  jobs.push(async () => {
    const p = await page("lang=ru&quality=high"); await enter(p); await p.click("#film-play"); await until(p, () => scrollY > 60); const y1 = await p.evaluate(() => scrollY); await p.touchscreen.tap(195, 300); const state = await until(p, () => document.documentElement.dataset.film === "pause"); await p.waitForTimeout(300); const y2 = await p.evaluate(() => scrollY); await p.waitForTimeout(1500); const y3 = await p.evaluate(() => scrollY);
    ok(y1 > 60 && state && Math.abs(y3 - y2) < 3, `фильм едет сам (${Math.round(y1)}) и встаёт от касания (${Math.round(y2)} → ${Math.round(y3)})`); await p.click("#film"); const on = await until(p, (y) => document.documentElement.dataset.film === "play" && scrollY > y + 10 && scrollY < y + 900, y3); ok(on, "фильм продолжается с того же места"); ok(!p.errors.length, "фильм без ошибок " + (p.errors[0] || "")); await p.context().close();
  });
  // Анкета над планетой.
  jobs.push(async () => {
    const p = await page("lang=ru&quality=high&guest=Асан&guest_greet_ru=" + encodeURIComponent("Дорогой Асан!")); await live(p); ok((await p.textContent("#cover .to")) === "Дорогой Асан!", "обращение на открытке"); await enter(p); ok((await p.textContent("#letter h2")) === "Дорогой Асан!", "то же обращение в письме");
    await go(p, "rsvp", 0.4, 1500); ok(await p.inputValue("#guest-name") === "Асан", "имя подставлено"); await p.click("[data-pick=yes]"); await p.click("#more"); await p.click("#send"); await p.waitForSelector("#thanks:not([hidden])", { timeout: 25000 }); const x = p.sent.find((v) => v.event === "reply");
    ok(x && x.name === "Асан" && x.attend === "yes" && x.people === 2 && p.sent.some((v) => v.event === "open"), "ответ и открытие уходят в админку"); ok(!p.errors.length, "анкета без ошибок " + (p.errors[0] || "")); await p.context().close();
  });
  jobs.push(async () => {
    const p = await page("lang=ky&quality=high"); await enter(p); await go(p, "rsvp", 0.45, 1500); await p.click("[data-pick=yes]"); await p.click("#note"); await p.waitForTimeout(500); const top = () => p.evaluate(() => Math.round(document.querySelector("#note").getBoundingClientRect().top)), tall = () => p.evaluate(() => document.documentElement.scrollHeight), h0 = await tall();
    await p.setViewportSize({ width: 390, height: 480 }); await p.waitForTimeout(900); const mid = await top(), h1 = await tall(); await p.keyboard.type("Кутуктайбыз"); ok(mid > -60 && mid < 480 && h1 === h0, `клавиатура открыта: поле на экране (${mid}), высота ${h0} → ${h1}`);
    await p.evaluate(() => document.activeElement.blur()); await p.setViewportSize({ width: 390, height: 844 }); await p.waitForTimeout(1100); const end = await top(); ok(end > -60 && end < 844 && await p.inputValue("#note") === "Кутуктайбыз", `клавиатура закрыта: анкета на месте (${end}), текст цел`); await p.context().close();
  });
  // Сбои: всегда остаётся рисованная версия с теми же данными.
  const painted = async (p, name) => { await p.click("#seal"); await p.waitForSelector("html.opened", { timeout: 40000 }); await p.waitForTimeout(600); ok(await has(p, "flat") && !(await has(p, "deep")) && !!(await p.$("#map-link")) && !!(await p.$("#send")) && (await p.textContent("#place h3")).length > 3 && !p.errors.length, `${name}: рисованная версия, карта и анкета на месте ${p.errors[0] || ""}`); await p.context().close(); };
  jobs.push(async () => { const p = await page("lang=ru&quality=high", { init: () => { delete window.WebGL2RenderingContext; } }); ok(await has(p, "flat"), "без WebGL сразу рисованная обложка"); await painted(p, "без WebGL"); });
  jobs.push(async () => { const p = await page("lang=ru&quality=high", { block: "**/deep/*.bin*" }); await p.waitForSelector("html.flat", { timeout: 20000 }); await painted(p, "сцена не скачалась"); });
  jobs.push(async () => { const p = await page("lang=ru&quality=high", { block: "**/deep/meadow*" }); await painted(p, "не скачался участок дороги"); });
  // Плохая связь: каждый файл сцены теряется с первого раза, гость всё равно видит 3D до самого финала.
  jobs.push(async () => { const p = await page("lang=ru&quality=high", { once: /\/deep\/|\/assets\/page-/ }); await enter(p); await go(p, "kg", 0.5, 6000); const road = await look(p, "kg"); await go(p, "finale", 0, 9000); ok(await has(p, "deep") && !road.length && await p.isVisible("#finale strong") && p.lost.size > 25 && [...p.lost].some((u) => u.includes("globe.bin")) && !p.errors.length, `каждый файл потерялся один раз (${p.lost.size}): 3D открылась и доехала до финала ` + (p.errors[0] || "")); if (shots) await p.screenshot({ path: `${shots}/lost.png` }); await p.context().close(); });
  jobs.push(async () => { const p = await page("lang=ru&quality=high", { block: "**/deep/start.bin*", hang: true }); await live(p); await painted(p, "сеть замерла"); });
  jobs.push(async () => { const p = await page("lang=ru&quality=high", { block: "**/deep/globe.bin*" }); await enter(p); await go(p, "finale", 0, 3500); ok(await p.isVisible("#finale strong") && await has(p, "deep") && !p.errors.length, "без планеты финал остаётся над дворцом " + (p.errors[0] || "")); await p.context().close(); });
  jobs.push(async () => { const p = await page("lang=ru", { calm: true }); ok(await has(p, "flat"), "просьба о спокойной картинке: рисованная версия"); await painted(p, "меньше движения"); });
  jobs.push(async () => { const p = await page("lang=ru&quality=light"); await painted(p, "лёгкий режим"); });
  // Среднее качество и ручной выбор.
  jobs.push(async () => { const p = await page("lang=ru&mode=manual&quality=medium"); await enter(p); await go(p, "kz", 0.55, 3000); ok(await has(p, "deep") && (await p.getAttribute("html", "data-level")) === "medium" && !(await look(p, "kz")).length && !p.errors.length, "среднее качество: сцена работает " + (p.errors[0] || "")); await p.context().close(); });
  // Основной адрес сам меряет телефон: здесь видеокарты нет, поэтому киноцвет снимается ещё на обложке.
  jobs.push(async () => { const p = await page("lang=ru"); await live(p); const plain = await until(p, () => document.querySelector("#deep").dataset.fx === "plain"); await enter(p); await go(p, "letter", 0.5, 2000); ok(plain && await has(p, "deep") && !(await look(p, "letter")).length && !p.errors.length, "пробные кадры на обложке: слабому видеочипу картина полегче " + (p.errors[0] || "")); await p.context().close(); });
  jobs.push(async () => { const p = await page("lang=ru&mode=manual"); await live(p); await p.click("#quality-now"); await p.waitForTimeout(400); ok((await p.$$("#quality button")).length >= 3 && await p.isVisible("#quality [data-level=light]"), "ручной режим: выбор качества"); await Promise.all([p.waitForNavigation({ timeout: 15000 }), p.click("#quality [data-level=light]")]); ok(await has(p, "flat"), "лёгкий режим по кнопке открывает рисованную версию"); await p.context().close(); });
  // Гость ушёл в другое приложение, и телефон отобрал видеопамять: картинка обязана вернуться той же, вместе с тенью машины.
  const tone = (p, shot) => p.evaluate(async (s) => { const m = await createImageBitmap(await (await fetch("data:image/png;base64," + s)).blob()), c = document.createElement("canvas"); c.width = 39; c.height = 84; const g = c.getContext("2d"); g.drawImage(m, 0, 0, 39, 84); const mean = (x, y, w, h) => { const d = g.getImageData(x, y, w, h).data; let n = 0; for (let i = 0; i < d.length; i += 4) n += d[i] * 0.3 + d[i + 1] * 0.59 + d[i + 2] * 0.11; return n / (d.length / 4); }; return { all: mean(0, 42, 39, 42), road: mean(0, 79, 20, 5) }; }, shot.toString("base64"));
  jobs.push(async () => {
    const p = await page("lang=ru&quality=high"); await enter(p); await go(p, "kg", 0.5, 5000); const see = async () => tone(p, await p.screenshot()), one = await see(), alike = (q) => Math.abs(q.all - one.all) < 12 && Math.abs(q.road - one.road) < 15, say = (q) => `${q.all.toFixed(0)}/${q.road.toFixed(0)}`, lose = () => p.evaluate(() => { window.__gl = document.querySelector("#deep").getContext("webgl2").getExtension("WEBGL_lose_context"); window.__gl.loseContext(); });
    await lose(); await p.waitForTimeout(900); const dark = await see(), text = await look(p, "kg"); await p.evaluate(() => window.__gl.restoreContext()); await p.waitForTimeout(4000); const back = await see(); ok(dark.all < 60 && !text.length && alike(back), `видеопамять вернулась: сцена и тень на месте (${say(one)} → ${say(dark)} → ${say(back)})`);
    await lose(); await p.waitForTimeout(8000); const anew = await see(); ok(alike(anew), `видеопамять не вернули: сцена продолжилась на новом холсте (${say(anew)})`); await go(p, "tr", 0.5, 5000); ok(!(await look(p, "tr")).length && !p.errors.length, "после этого дорога едет дальше " + (p.errors[0] || "")); await p.context().close();
  });
  // Что увидит гость в мессенджере вместо голой ссылки.
  jobs.push(async () => {
    const p = await page("lang=ru"), q = await p.evaluate(async () => { const m = (k) => document.querySelector(`meta[property="${k}"]`)?.content ?? "", r = await fetch(new URL(m("og:image")).pathname), blob = await r.blob(), im = await createImageBitmap(blob); return { title: m("og:title"), text: m("og:description"), type: blob.type, kb: Math.round(blob.size / 1024), w: im.width, h: im.height }; });
    ok(q.title.includes("&") && /\d\d:\d\d/.test(q.text) && q.type === "image/jpeg" && q.kb < 300 && q.w === 1200 && q.h === 630, `превью ссылки: ${q.title}, картинка ${q.w}×${q.h}, ${q.kb} КБ`); await p.context().close();
  });

  const n = +(process.env.JOBS || 2), only = process.env.ONLY ? process.env.ONLY.split("/").map(Number) : [1, 1], list = jobs.filter((_, i) => i % only[1] === only[0] - 1);
  await Promise.all(Array.from({ length: n }, async () => { while (list.length) { try { await list.shift()(); } catch (e) { ok(false, e.message.split("\n")[0]); } } }));
  await b.close(); console.log(bad ? `ошибок: ${bad}` : "всё прошло"); process.exit(bad ? 1 : 0);
})();
