/** Живой реквизит вдоль дороги: парусники с отсчётом, воздушные шары, птицы, столбы с приветствием, золотые буквы, фонтан. */
import * as T from "three";
import { basis } from "./globe";
import { live } from "./live";
import { GLSL, light } from "./mood";
import { GOLD, word, type Word } from "./letters";
import type { Pack } from "./pack";
import { spot } from "./story";

const PLANES = { n: "n", c: "c", m: "m" }, m4 = new T.Matrix4(), TAU = Math.PI * 2;
/** Ставит предмет у дороги: −z смотрит вперёд по пути, turn > 0 — влево. */
export function stand(o: T.Object3D, s: number, x: number, h: number, turn = 0) { spot(s, x, h, o.position); basis(s, x, turn, m4); o.quaternion.setFromRotationMatrix(m4); }

export type Texts = { names: [string, string]; date: [string, string]; font: string; left: string[]; places: [string, string][] };
export type Props = ReturnType<typeof props>;
export function props(pack: Pack, o: { half: boolean }) {
  const group = new T.Group(), body = live({ both: true }), gold = live({ both: true, gold: true }), glow = live({ both: true, tint: true, end: "c+=base*G*vec3(1.35,.86,.42)*night*(.85+.15*sin(time*3.1+W.x));" });
  const shape = (name: string) => pack.mesh(name, PLANES);

  // ————— парусники: на парусах сколько осталось до свадьбы —————
  const boat = shape("boat"), sailG = pack.mesh("sail", { n: "n", t: "t" }), fleet = new T.Group(); group.add(fleet);
  const sailOf = (map: T.Texture | null) => new T.ShaderMaterial({
    uniforms: { ...light, map: { value: map } }, side: T.DoubleSide,
    vertexShader: "attribute vec4 n;attribute vec2 t;varying vec2 U;varying vec3 N;uniform float time;void main(){U=t;vec3 p=position;p.x+=.05*sin(time*1.7+t.y*3.+p.y)*(1.-abs(t.x*2.-1.));vec4 w=modelMatrix*vec4(p,1.);N=mat3(modelMatrix)*((n.xyz*255.-128.)/127.);gl_Position=projectionMatrix*viewMatrix*w;}",
    fragmentShader: `varying vec2 U;varying vec3 N;uniform sampler2D map;${GLSL}void main(){vec3 n=normalize(N);vec4 t=texture2D(map,gl_FrontFacing?vec2(1.-U.x,U.y):U);float seam=smoothstep(.012,.0,abs(fract(U.y*5.+U.x*.25)-.5)-.49);vec3 base=mix(vec3(1.,.965,.89)*(1.-.10*seam),pow(t.rgb,vec3(2.2)),t.a);float d=dot(n,sun);vec3 l=mix(low,top,.45)*.98+beam*seen*(.26+.34*abs(d))+soil*.25+lamp;gl_FragColor=vec4(film(base*l),1.);}`,
  });
  const NUM = 384, boats = [0, 1, 2, 3].map((i) => {
    const c = document.createElement("canvas"); c.width = NUM; c.height = Math.round(NUM * 1.27); const map = new T.CanvasTexture(c); map.anisotropy = 4; map.generateMipmaps = true; map.minFilter = T.LinearMipmapLinearFilter;
    const g = new T.Group(), hull = new T.Group(); hull.add(new T.Mesh(boat, body), new T.Mesh(sailG, sailOf(map))); g.add(hull); fleet.add(g); return { g, hull, c, map, i, was: "", x: 0, s: 0 };
  });
  // Правее и ближе — дни, за ними часы, минуты, секунды.
  ([[97.9, -13.7, 2.05], [103.1, -13.7, 2.05], [99.1, -7.8, 1.0], [102.7, -7.7, 1.0]] as const).forEach(([s, x, k], i) => { boats[i].s = s; boats[i].x = x; boats[i].g.scale.setScalar(k); });
  const far = [[86, -19, 1.2], [112, -21, 1.3], [92, 17, 1.2], [108, 20, 1.3]].map(([s, x, k]) => { const g = new T.Group(), hull = new T.Group(); hull.add(new T.Mesh(boat, body), new T.Mesh(sailG, sailOf(new T.DataTexture(new Uint8Array(4), 1, 1)))); g.add(hull); g.scale.setScalar(k); fleet.add(g); return { g, hull, s, x, i: s }; });
  far.forEach((b) => { const m = (b.hull.children[1] as T.Mesh).material as T.ShaderMaterial; (m.uniforms.map.value as T.Texture).needsUpdate = true; });

  // ————— воздушные шары —————
  const shapes = [0, 1, 2].map((i) => shape("balloon" + i)), sky = new T.Group(); group.add(sky);
  // s, вбок, высота, рост: днём над лугом и морем, вечером — целая стая над Каппадокией.
  const AIR: [number, number, number, number][] = [[7, -9.5, 13, 0.9], [2, 10.5, 16, 0.8], [58, -13, 9, 1], [70, 12, 11, 0.9], [118, -15, 12, 1], [154, 14, 13, 0.9], [226, -16, 14, 1],
    [283, -9, 9.5, 1], [288, 8.5, 12, 0.95], [292, -14, 6.5, 1.1], [294, 3.5, 17, 0.8], [297, 15, 7.5, 1.1], [300, -6.5, 14, 0.9], [303, 7.5, 7, 1], [305, -17, 12, 1.1], [308, 13, 13, 1], [311, -10, 7, 1], [314, 2.5, 19, 0.75], [279, 16, 15, 1], [276, -18, 16, 1], [317, -15, 17, 0.9], [319, 11, 18, 0.8]];
  const air = AIR.map(([s, x, h, k], i) => { const m = new T.Mesh(shapes[i % 3], glow); stand(m, s, x, h, i * 2.1); m.scale.setScalar(k); sky.add(m); return { m, s, x, h, i }; });

  // ————— птицы: крыло машет тем сильнее, чем дальше от тела —————
  const flock = (name: string, speed: number, deep: number, spots: { s: number; x: number; h: number; r: number; k: number; v: number }[], end = "") => {
    const geo = shape(name), mat = live({ both: true, tint: true, end, uniforms: {}, extra: "attribute float id;", sway: `float wg=c.a,fl=sin(time*${speed.toFixed(1)}+id*7.),gd=smoothstep(-.6,.5,sin(time*.55+id*3.));p.y+=wg*wg*fl*${deep.toFixed(2)}*gd+wg*.05;p.x*=1.-wg*.16*abs(fl)*gd;` });
    mat.fragmentShader = mat.fragmentShader.replace("attribute float id;", ""); 
    return spots.map((b, i) => { const g = geo.clone(); g.setAttribute("id", new T.BufferAttribute(new Float32Array(g.attributes.position.count).fill(i), 1)); const m = new T.Mesh(g, mat); m.scale.setScalar(b.k); group.add(m); return { m, ...b, i }; });
  };
  const doves = flock("dove", 13, 0.42, [0, 1, 2, 3, 4, 5, 6].map((i) => ({ s: 12 + (i * 5) % 11, x: Math.sin(i * 2.4) * 3.2, h: 4.4 + (i % 3) * 1.1, r: 2.2 + (i % 4) * 0.8, k: 0.95, v: (i % 2 ? 1 : -1) * (0.42 + 0.06 * i) })),
    "c=mix(c,(vec3(dot(c,vec3(.3,.5,.2)))+.09*dot(beam*seen,vec3(.33)))*vec3(1.2,1.24,1.32),.85);");
  const eagles = flock("eagle", 3.2, 0.16, [{ s: 157, x: -7, h: 11.5, r: 5, k: 2.3, v: 0.24 }, { s: 162, x: 7, h: 14, r: 6, k: 2.1, v: -0.2 }]);

  // ————— столбы с приветствием на языке страны —————
  const post = shape("sign"), face = pack.book.sign as unknown as { face: number[] }, signs = [[128.6, 3.75], [168.4, -3.7], [203.6, 3.75], [242.2, -3.75], [277.4, 3.8], [313.6, -3.75]].map(([s, x]) => {
    const g = new T.Group(), c = document.createElement("canvas"); c.width = 512; c.height = 240; const map = new T.CanvasTexture(c); map.anisotropy = 6;
    const [fx, fy, fz, fw, fh] = face.face, board = new T.Mesh(new T.PlaneGeometry(fw, fh), new T.ShaderMaterial({ uniforms: { ...light, map: { value: map } }, vertexShader: "varying vec2 U;void main(){U=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: `varying vec2 U;uniform sampler2D map;${GLSL}void main(){vec3 t=pow(texture2D(map,U).rgb,vec3(2.2));gl_FragColor=vec4(film(t*(low*.55+top*.35+beam*seen*.42+lamp*1.2+.25*night)),1.);}` }));
    board.position.set(fx, fy, fz); g.add(new T.Mesh(post, body), board); stand(g, s, x, 0, x > 0 ? 0.24 : -0.24); g.scale.setScalar(1.12); group.add(g); return { g, c, map, s };
  });

  // ————— золотые имена и дата —————
  const names = new T.Group(), date = new T.Group(); group.add(names, date); let words: Word[] = [];
  const clear = (g: T.Group) => { for (const m of g.children as T.Mesh[]) m.geometry.dispose(); g.clear(); };
  const look = { face: GOLD, edge: GOLD, faceMetal: 1, edgeMetal: 1, gloss: 0.9 };
  // Имена пишет искра: золото появляется вслед за косым пером, у самого пера оно раскалено.
  const LEAN = 0.24, inks = [0, 1, 2, 3, 4].map(() => { const pen = { value: 1e3 }; return { pen, mat: live({ both: true, gold: true, uniforms: { pen }, extra: "varying vec2 I;uniform float pen;", sway: "I=p.xy;", end: `float ink=pen-(I.x+I.y*${LEAN});if(ink<0.)discard;c+=vec3(5.2,2.7,.85)*exp(-ink*13.)+vec3(1.1,.62,.2)*exp(-ink*3.2);` }) }; });
  /** Первые три слова — имена, четвёртое и пятое — день и год над дорогой. */
  /** Точки контура слева направо: по ним бежит перо. */
  type Trail = { key: Float32Array; at: Float32Array; lo: number; hi: number }; let trails: Trail[] = [];
  function trail(w: Word): Trail {
    const p = w.geometry.attributes.position, n: number[] = []; for (let i = 0; i < p.count; i += 2) if (p.getZ(i) > 0) n.push(i); const k = (i: number) => p.getX(i) + p.getY(i) * LEAN; n.sort((a, b) => k(a) - k(b));
    const key = new Float32Array(n.length), at = new Float32Array(n.length * 3); n.forEach((i, j) => { key[j] = k(i); at.set([p.getX(i), p.getY(i), p.getZ(i)], j * 3); }); return { key, at, lo: key[0] - 0.02, hi: key[key.length - 1] + 0.02 };
  }
  function write(t: Texts) {
    clear(names); clear(date); const fine = o.half ? 0.75 : 1;
    // Имена: два слова и знак между ними; ширина держится в кадре даже у длинных имён.
    const pair = [word(t.names[0], t.font, 1.25, 0.15, 0.019, look, fine), word("&", "400 % 'Great Vibes'", 0.72, 0.12, 0.014, look, fine), word(t.names[1], t.font, 1.25, 0.15, 0.019, look, fine)], W = 3.05, k = Math.min(1.12, W / Math.max(pair[0].width, pair[2].width));
    [[0, 1.14, k], [1, 0.36, Math.min(0.95, k)], [2, -0.56, k]].forEach(([i, y, q]) => { const m = new T.Mesh(pair[i].geometry, inks[i].mat); m.scale.setScalar(q); m.position.y = y * (0.55 + 0.45 * k); names.add(m); });
    const d = [word(t.date[0], "400 % Forum", 2.35, 0.34, 0.034, look, fine), word(t.date[1], "400 % Forum", 2.35, 0.34, 0.034, look, fine)];
    d.forEach((w, i) => { const m = new T.Mesh(w.geometry, inks[3 + i].mat); m.scale.setScalar(7 / w.width * (i ? 0.92 : 1)); m.position.y = i ? 0 : 2.74; date.add(m); }); words = [...pair, ...d]; trails = words.map(trail);
    t.places.forEach(([hello, where], i) => {
      const { c, map } = signs[i], g = c.getContext("2d")!; g.fillStyle = "#fff8e6"; g.fillRect(0, 0, 512, 240); g.strokeStyle = "#c79a45"; g.lineWidth = 4; g.strokeRect(12, 12, 488, 216); g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#17573f"; const f = (px: number) => `400 ${px}px Forum, Georgia, serif`;
      g.font = f(92); g.fillText(where, 256, 92, 452); g.fillStyle = "#b5566a"; g.font = f(62); g.fillText(hello, 256, 176, 440); map.needsUpdate = true;
    });
  }
  /** Число и подпись на парусе. */
  function count(values: string[], units: string[]) {
    boats.forEach((b, i) => {
      const key = values[i] + units[i]; if (b.was === key) return; b.was = key; const g = b.c.getContext("2d")!, w = b.c.width, h = b.c.height; g.clearRect(0, 0, w, h); g.textAlign = "center"; g.textBaseline = "alphabetic"; g.fillStyle = "#17573f"; g.font = `400 ${values[i].length > 2 ? 200 : 236}px Forum, Georgia, serif`; const up = i < 2 ? 0.2 : 0; g.fillText(values[i], w * 0.5, h * (0.60 - up), w * 0.86); g.fillStyle = "#a94a60"; g.font = "400 60px Forum, Georgia, serif"; g.fillText(units[i], w * 0.5, h * (0.77 - up), w * 0.80); b.map.needsUpdate = true;
    });
  }

  // ————— фонтан у дворца: струи летят по дугам —————
  const DROPS = o.half ? 900 : 1700, a = new Float32Array(DROPS * 4), jet = new T.BufferGeometry(); for (let i = 0; i < DROPS; i++) { const tier = i % 7 === 0 ? 2 : i % 3 === 0 ? 1 : 0; a.set([(Math.floor(Math.random() * (tier === 2 ? 1 : tier === 1 ? 10 : 18)) / (tier === 2 ? 1 : tier === 1 ? 10 : 18)) * TAU, Math.random(), tier, Math.random()], i * 4); }
  jet.setAttribute("position", new T.BufferAttribute(new Float32Array(DROPS * 3), 3)); jet.setAttribute("a", new T.BufferAttribute(a, 4));
  const water = new T.Points(jet, new T.ShaderMaterial({
    uniforms: { ...light, scale: { value: 800 }, on: { value: 1 } }, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
    vertexShader: "attribute vec4 a;uniform float time,scale,on;varying float L;void main(){float w=a.z,T=w>1.5?1.35:w>.5?.85:1.05,t=fract(a.y+time/T)*T;float v=(w>1.5?.18:w>.5?1.15:-1.9),u=(w>1.5?4.4:w>.5?2.5:3.9),h=(w>1.5?2.75:w>.5?1.95:.55),r0=(w>1.5?.02:w>.5?.25:2.75);vec2 d=vec2(cos(a.x),sin(a.x));vec2 j=(vec2(fract(a.w*17.),fract(a.w*57.))-.5)*(.06+.12*t);vec3 p=vec3(d.x*(r0+v*t)+j.x,h+u*t-4.9*t*t,d.y*(r0+v*t)+j.y);L=smoothstep(T,T*.7,t)*smoothstep(0.,.05,t)*on;vec4 q=modelViewMatrix*vec4(p,1.);gl_PointSize=clamp(scale*(.035+.05*a.w)/max(1.,-q.z),1.5,26.);gl_Position=projectionMatrix*q;}",
    fragmentShader: "varying float L;uniform float night;uniform vec3 lamp;void main(){float d=length(gl_PointCoord-.5)*2.;float k=pow(max(0.,1.-d),1.5)*L;gl_FragColor=vec4((vec3(.55,.68,.95)+lamp*1.4)*k*.42,1.);}",
  }));
  water.frustumCulled = false; water.renderOrder = 7; stand(water, 388.6, 0, 0); group.add(water);

  /** near — место машины: далёкий реквизит не рисуется. */
  function update(now: number, near: number, space: number) {
    const t = now / 1000, show = space < 0.56, by = (s: number, r: number) => { const d = Math.abs(((s - near + 603.2) % 402.12) - 201.06); return d > 201.06 - 1e-3 ? false : d < r; };
    fleet.visible = show && by(100, 52);
    if (fleet.visible) for (const b of [...boats, ...far]) { const drift = "c" in b ? 0 : ((t * 0.35 + b.i) % 24) - 12; stand(b.g, b.s + drift, b.x + 0.18 * Math.sin(t * 0.5 + b.i), -0.62 + 0.05 * Math.sin(t * 1.1 + b.i * 2), 0.10 * Math.sin(t * 0.23 + b.i)); b.g.rotateX(0.035 * Math.sin(t * 0.9 + b.i * 1.7)); b.hull.rotation.z = 0.05 * Math.sin(t * 0.8 + b.i * 2.3); }
    for (const b of air) { b.m.visible = show && by(b.s, 46); if (b.m.visible) { stand(b.m, b.s + 0.7 * Math.sin(t * 0.11 + b.i), b.x + 0.6 * Math.sin(t * 0.09 + b.i * 2), b.h + 0.6 * Math.sin(t * 0.21 + b.i * 1.3), b.i * 2.1 + t * 0.05); } }
    for (const b of [...doves, ...eagles]) { b.m.visible = show && by(b.s, 30); if (!b.m.visible) continue; const q = t * b.v + b.i * 1.9, s = b.s + Math.cos(q) * b.r, x = b.x + Math.sin(q) * b.r; stand(b.m, s, x, b.h + 0.5 * Math.sin(t * 0.7 + b.i), -q - (b.v > 0 ? Math.PI / 2 : -Math.PI / 2) + Math.PI); b.m.rotateZ(b.v > 0 ? 0.3 : -0.3); }
    for (const b of signs) b.g.visible = show && by(b.s, 30);
    names.visible = show && by(17, 26); date.visible = show && by(88, 40); water.visible = show && by(388, 40);
  }
  return { group, write, count, update, inks, trails: () => trails, names, date, boats, air, doves, gold, body, water, words: () => words, scale(px: number) { (water.material as T.ShaderMaterial).uniforms.scale.value = px; } };
}
