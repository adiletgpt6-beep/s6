// Песня запускается по касанию печати, затихает в фоне и повторяется без стыка.
const LOOP = 32.735, START = 0.4;
let song: Promise<ArrayBuffer> | null = null;
/** Песня скачивается ещё на обложке, чтобы зазвучать сразу после касания. */
export const prepare = () => song ??= fetch("/media/song.m4a").then((r) => { if (!r.ok) throw new Error("song " + r.status); return r.arrayBuffer(); }).catch((e) => { song = null; throw e; });
let ctx: AudioContext | null = null, gain: GainNode, on = false, wanted = true, timer = 0;
let paint: (on: boolean) => void = () => {};
export const bind = (f: (on: boolean) => void) => { paint = f; };
function fade(to: number, s: number) { const t = ctx!.currentTime; gain.gain.cancelScheduledValues(t); gain.gain.setValueAtTime(gain.gain.value, t); gain.gain.linearRampToValueAtTime(to, t + s); }
function create() {
  ctx = new AudioContext({ latencyHint: "playback" });
  const session = (navigator as Navigator & { audioSession?: { type: string } }).audioSession; if (session) session.type = "playback";
  gain = ctx.createGain(); gain.gain.value = 0; gain.connect(ctx.destination);
  void prepare().then((b) => ctx!.decodeAudioData(b.slice(0))).then((b) => {
    const s = ctx!.createBufferSource(); s.buffer = b; s.loop = true; s.loopStart = START; s.loopEnd = START + LOOP; s.connect(gain); s.start();
    if (on) fade(0.75, 1.4);
  }).catch(() => { void ctx?.close(); ctx = null; set(false); });
}
function set(v: boolean) {
  on = v; paint(v); clearTimeout(timer);
  if (v) { try { if (!ctx) create(); } catch { on = false; paint(false); return; } void ctx!.resume(); fade(0.75, 1.2); }
  else if (ctx) { fade(0, 0.35); timer = window.setTimeout(() => void ctx?.suspend(), 450); }
}
/** Перезвон колокольчиков в момент касания печати — звучит, даже если песня ещё грузится. */
function chime() {
  if (!ctx) return;
  const out = ctx.createGain(); out.gain.value = 0.16; out.connect(ctx.destination);
  [659.3, 830.6, 987.8, 1318.5, 1661.2].forEach((f, i) => {
    const at = ctx!.currentTime + 0.02 + i * 0.085;
    for (const [k, v] of [[1, 1], [2.76, 0.22]]) {
      const o = ctx!.createOscillator(), g = ctx!.createGain(); o.frequency.value = f * k;
      g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(v * 0.6, at + 0.008); g.gain.exponentialRampToValueAtTime(0.0008, at + 1.7 / k);
      o.connect(g).connect(out); o.start(at); o.stop(at + 1.8);
    }
  });
}
/** Короткий перелив шара; молчит, если гость выключил музыку. */
export function ring() {
  if (!ctx || !on) return;
  const out = ctx.createGain(), root = [523.3, 587.3, 659.3, 784][Math.floor(Math.random() * 4)]; out.gain.value = 0.11; out.connect(ctx.destination);
  [1, 1.25, 1.5, 2, 2.5, 3].forEach((k, i) => { const at = ctx!.currentTime + 0.02 + i * 0.07, o = ctx!.createOscillator(), g = ctx!.createGain(); o.frequency.value = root * k; g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(0.6, at + 0.008); g.gain.exponentialRampToValueAtTime(0.0008, at + 1.5); o.connect(g).connect(out); o.start(at); o.stop(at + 1.6); });
}
let hiss: AudioBuffer | null = null;
function noise(at: number, length: number, tone: [number, number, number], q: number, loud: number, out: AudioNode, type: BiquadFilterType = "bandpass") {
  if (!hiss) { hiss = ctx!.createBuffer(1, ctx!.sampleRate * 2, ctx!.sampleRate); const d = hiss.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
  const s = ctx!.createBufferSource(), f = ctx!.createBiquadFilter(), g = ctx!.createGain(); s.buffer = hiss; s.loop = true; f.type = type; f.Q.value = q;
  f.frequency.setValueAtTime(tone[0], at); f.frequency.linearRampToValueAtTime(tone[1], at + length * 0.45); f.frequency.linearRampToValueAtTime(tone[2], at + length);
  g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(loud, at + length * 0.4); g.gain.linearRampToValueAtTime(0, at + length);
  s.connect(f).connect(g).connect(out); s.start(at, Math.random()); s.stop(at + length + 0.05);
}
function hum(at: number, length: number, from: number, to: number, loud: number, out: AudioNode, type: OscillatorType = "sine") {
  const o = ctx!.createOscillator(), g = ctx!.createGain(); o.type = type; o.frequency.setValueAtTime(from, at); o.frequency.exponentialRampToValueAtTime(to, at + length);
  g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(loud, at + Math.min(0.03, length * 0.2)); g.gain.exponentialRampToValueAtTime(0.0006, at + length);
  o.connect(g).connect(out); o.start(at); o.stop(at + length + 0.02);
}
const bells = (at: number, notes: number[], step: number, loud: number, out: AudioNode) => notes.forEach((f, i) => { hum(at + i * step, 1.7, f, f * 0.999, loud, out); hum(at + i * step, 0.6, f * 2.76, f * 2.75, loud * 0.2, out); });
export type Sound = "motor" | "wipe" | "wind" | "wings" | "dawn" | "gold" | "stamp" | "pop" | "ring";
/** Звуки объёмной сцены собираются на месте, без файлов: мотор, щётки, ветер, звон золота, удар печати. Молчат вместе с музыкой. */
export function sound(kind: Sound) {
  if (!ctx || !on || document.hidden) return;
  const t = ctx.currentTime + 0.01, out = ctx.createGain(); out.connect(ctx.destination);
  if (kind === "motor") {
    // Стартёр трижды проворачивает мотор, и тот заводится.
    const low = ctx.createBiquadFilter(); low.type = "lowpass"; low.frequency.value = 340; low.connect(out);
    for (let i = 0; i < 3; i++) hum(t + i * 0.13, 0.12, 88, 62, 0.2, low, "sawtooth");
    const o = ctx.createOscillator(), beat = ctx.createOscillator(), depth = ctx.createGain(), g = ctx.createGain(), at = t + 0.4;
    o.type = "sawtooth"; o.frequency.setValueAtTime(74, at); o.frequency.exponentialRampToValueAtTime(43, at + 0.7); beat.frequency.value = 21; depth.gain.value = 0.1;
    g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(0.24, at + 0.08); g.gain.linearRampToValueAtTime(0.13, at + 0.8); g.gain.linearRampToValueAtTime(0, at + 3.4);
    beat.connect(depth).connect(g.gain); o.connect(g).connect(low); o.start(at); beat.start(at); beat.stop(at + 2.8); o.stop(at + 3.5);
  } else if (kind === "wipe") { noise(t, 1.05, [520, 1500, 800], 0.9, 0.06, out); noise(t + 0.15, 0.95, [3200, 6400, 3800], 0.6, 0.022, out); }
  else if (kind === "wings") for (let i = 0; i < 11; i++) noise(t + i * 0.078 + Math.random() * 0.02, 0.07, [900, 1700, 700], 0.8, 0.05 * (1 - i / 14), out);
  else if (kind === "dawn") { noise(t, 1.15, [300, 1400, 5200], 0.5, 0.05, out); bells(t, [392, 523.3, 659.3, 784, 987.8, 1174.7, 1318.5, 1568, 1975.5, 2349.3], 0.075, 0.034, out); hum(t + 0.62, 2.6, 98, 49, 0.26, out); }
  else if (kind === "wind") { noise(t, 2.9, [260, 1300, 420], 0.6, 0.13, out); noise(t + 0.2, 1.4, [2400, 5200, 2600], 0.5, 0.025, out); }
  else if (kind === "gold") bells(t, [784, 987.8, 1174.7, 1568, 1975.5], 0.055, 0.045, out);
  else if (kind === "stamp") { hum(t, 0.16, 170, 58, 0.34, out); noise(t, 0.05, [1500, 900, 500], 0.6, 0.12, out, "lowpass"); }
  else if (kind === "pop") { hum(t, 0.14, 260, 74, 0.26, out); noise(t, 0.06, [2400, 1500, 700], 0.5, 0.15, out, "lowpass"); noise(t + 0.05, 1.1, [5200, 3600, 2400], 0.5, 0.022, out); hum(t + 0.09, 0.12, 300, 80, 0.16, out); }
  else { hum(t, 1.6, 82, 40, 0.3, out); bells(t + 0.03, [523.3, 659.3, 784, 1046.5, 1318.5, 1568, 2093], 0.075, 0.05, out); }
}
export const begin = () => { if (wanted) { set(true); chime(); } };
export const toggle = () => { wanted = !on; set(!on); };
document.addEventListener("visibilitychange", () => {
  if (!on || !ctx) return;
  clearTimeout(timer);
  if (document.hidden) { fade(0, 0.2); timer = window.setTimeout(() => void ctx?.suspend(), 260); } else { void ctx.resume(); fade(0.75, 0.8); }
});
