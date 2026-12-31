/** Вступление — фильм, снятый в Blender по той же модели салона: лепестки, щётки, полёт над капотом, цветочная арка и золотая вспышка. */
import { fresh, get } from "./deep/fresh";

/** Конец фильма: экран уже залит светом. Без новых кадров дольше STALL миллисекунд ждать не будем — вспыхиваем сразу. */
const END = 4.93, STALL = 1500;
/** Миг фильма и то, что в этот миг делает страница: звук, открытка, арка. */
export type Cue = [at: number, act: () => void];
export type Reel = ReturnType<typeof reel>;
export function reel(o: { /** Какой файл брать, решаем после обложки: по ней уже видна скорость сети. */ url: () => string | Promise<string>; signal: AbortSignal }) {
  const v = document.createElement("video"); v.id = "reel"; v.muted = v.defaultMuted = v.playsInline = true; v.preload = "auto"; v.disableRemotePlayback = true; v.setAttribute("aria-hidden", "true"); v.tabIndex = -1;
  let link = "", stop: ((ok: boolean) => void) | null = null;
  // Файл целиком ждёт в памяти: посреди полёта сеть уже не нужна.
  const come = Promise.resolve().then(o.url).then((url) => get(fresh(url), (a) => a.blob(), o.signal)).then((b) => { link = URL.createObjectURL(b.type.startsWith("video/") ? b : new Blob([b], { type: "video/mp4" })); v.src = link; v.load(); });
  come.catch(() => {});
  return {
    el: v, come,
    get ready() { return !!link; },
    /** Касание гостя разрешает видео играть, даже если сам файл ещё в пути. */
    bless() { if (!link) v.play().catch(() => {}); },
    /** Правда — фильм показан до вспышки, ложь — телефон не стал его играть. shown — первый кадр уже на экране. */
    play(cues: Cue[], shown: () => void) {
      return new Promise<boolean>((ok) => {
        let raf = 0, next = 0, seen = false, last = -1, moved = performance.now(), tick = moved;
        const show = () => { if (!seen) { seen = true; moved = performance.now(); shown(); } };
        const done = (fine: boolean) => { if (!stop) return; stop = null; cancelAnimationFrame(raf); v.pause(); ok(fine && seen); };
        stop = done;
        const step = (now: number) => {
          raf = requestAnimationFrame(step); const t = v.currentTime; if (now - tick > 600) moved = now; tick = now; // вкладку прятали: продолжаем с того же места
          if (t !== last || document.hidden) { last = t; moved = now; } if (v.paused && !v.ended && seen && !document.hidden) v.play().catch(() => done(true));
          if (t > ("requestVideoFrameCallback" in v ? 0.2 : 0.02)) show(); // часть браузеров молчит о кадрах прозрачного видео
          while (seen && next < cues.length && t >= cues[next][0]) cues[next++][1]();
          if (v.ended || t >= END) done(true); else if (now - moved > STALL) done(seen);
        };
        v.requestVideoFrameCallback?.(show); v.addEventListener("error", () => done(seen), { once: true }); v.currentTime = 0;
        v.play().then(() => { moved = performance.now(); }, () => done(seen)); raf = requestAnimationFrame(step);
      });
    },
    skip() { stop?.(true); },
    dispose() { stop?.(false); v.removeAttribute("src"); v.load(); v.remove(); if (link) URL.revokeObjectURL(link); },
  };
}
