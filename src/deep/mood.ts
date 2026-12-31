/** Время дня вдоль дороги: солнце, небо, лампы. Те же числа читает Blender, поэтому живой свет совпадает с запечённым. */
import * as T from "three";
import data from "./moods.json";
import { heading, ROUND } from "./globe";

type Mood = { name: string; from: number; to: number; sun: [number, number, number, number[]]; sky: [number[], number[], number[], number]; view: string[]; night: number; gain: number };
export const MOODS = data as unknown as Mood[];
export const from = (name: string) => MOODS.find((m) => m.name === name)!.from;

const lin = (h: string) => new T.Color(h).convertSRGBToLinear(), raw = (h: string) => { const n = parseInt(h.slice(1), 16); return new T.Vector3((n >> 16) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255); };
void lin;
/** Общие для всех живых материалов значения. */
export const light = {
  sun: { value: new T.Vector3(0, 1, 0) }, beam: { value: new T.Vector3() }, seen: { value: 1 },
  top: { value: new T.Vector3() }, low: { value: new T.Vector3() }, soil: { value: new T.Vector3() },
  v0: { value: new T.Vector3() }, v1: { value: new T.Vector3() }, v2: { value: new T.Vector3() }, v3: { value: new T.Vector3() },
  up: { value: new T.Vector3(0, 1, 0) }, lamp: { value: new T.Vector3() }, night: { value: 0 }, gain: { value: 1 }, time: { value: 0 }, flash: { value: new T.Vector3() }, space: { value: 0 }, /** Рассвет над планетой в финале. */ dawn: { value: 0 }, moon: { value: new T.Vector3(0, 1, 0) },
};
const vec = (a: number[], k = 1) => new T.Vector3(a[0] * k, a[1] * k, a[2] * k), keys = MOODS.map((m) => ({ ...m, mid: (m.from + m.to) / 2, beam: vec(m.sun[3], m.sun[2] / Math.PI), t: vec(m.sky[0], m.sky[3]), l: vec(m.sky[1], m.sky[3]), g: vec(m.sky[2], m.sky[3]), v: m.view.map(raw) }));
const a = new T.Vector3(), b = new T.Vector3();

/** Ставит время дня для места s. */
export function setMood(s: number) {
  const n = keys.length;
  let i = 0; while (i < n - 1 && s > keys[i + 1].mid) i++;
  const p = keys[i], q = keys[Math.min(n - 1, i + 1)], w = q === p ? 0 : Math.min(1, Math.max(0, (s - p.mid) / (q.mid - p.mid))), k = w * w * (3 - 2 * w);
  const u = Math.min(1, Math.max(0, (w - 0.28) / 0.44)), f = u * u * (3 - 2 * u);
  const L = light, to = (o: T.Vector3, x: T.Vector3, y: T.Vector3, t: number) => o.copy(x).lerp(y, t);
  // Азимут считаем каждый от своего участка: так солнце стоит там же, где в запечённых тенях.
  heading(s, p.sun[0], p.sun[1], a); heading(s, q.sun[0], q.sun[1], b);
  L.sun.value.copy(a).lerp(b, f).normalize();
  to(L.beam.value, p.beam, q.beam, f); to(L.top.value, p.t, q.t, f); to(L.low.value, p.l, q.l, f); to(L.soil.value, p.g, q.g, f);
  to(L.v0.value, p.v[0], q.v[0], k); to(L.v1.value, p.v[1], q.v[1], k); to(L.v2.value, p.v[2], q.v[2], k); to(L.v3.value, p.v[3], q.v[3], k);
  // Луна висит слева впереди; у дворца уходит за край кадра, чтобы не спорить с салютом.
  const o = Math.min(1, Math.max(0, (s - 336) / 40)); heading(s, -9 - 26 * o * o, 13 + 8 * o, L.moon.value);
  L.night.value = p.night + (q.night - p.night) * k; L.gain.value = p.gain + (q.gain - p.gain) * f;
  return i;
}
export const wrap = (s: number) => ((s % ROUND) + ROUND) % ROUND;

/** GLSL: небо по направлению, живой свет и «плёнка» — та же кривая, что в bl.tone(). */
export const GLSL = `
uniform vec3 sun,beam,top,low,soil,v0,v1,v2,v3,up,lamp,flash;uniform float night,gain,time,seen,space,dawn;
vec3 film(vec3 x){
 x=max(x,0.)*gain;float y=dot(x,vec3(.25,.65,.1));x=max(y+(x-y)*1.08,0.);
 x=clamp(x*(1.+x/9.)/(1.+.62*x),0.,1.);
 return mix(x*12.92,1.055*pow(x,vec3(1./2.4))-.055,step(.0031308,x));
}
vec3 dome(float h){
 vec3 c=mix(v3,v2,smoothstep(-.34,-.02,h));c=mix(c,v1,smoothstep(-.04,.34,h));return mix(c,v0,smoothstep(.26,.95,h));
}
vec3 unfilm(vec3 c){c=pow(clamp(c,0.,.985),vec3(2.2));return c/(1.02-.62*c)/gain*1.02;}
`;
