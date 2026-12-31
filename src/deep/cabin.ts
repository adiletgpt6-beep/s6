/** Салон: снимок из Blender натянут на ту же геометрию из той же точки глаза, поэтому при движении он остаётся объёмным. */
import * as T from "three";
import { glass } from "./car";
import type { Pack, Plane } from "./pack";

type Cut = [number, number, number, number, number, number, number, number];
type View = { eye: number[]; k: number; low: number; wide: number; tall: number };
const TAU = Math.PI * 2, clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ease = (v: number, a: number, b: number) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
/** Одинаковая россыпь на каждом телефоне: снимок обложки совпадает с живой сценой. */
const dice = (seed: number) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

/** Сколько пикселей в одной доле рисунка: салон закрывает экран и стоит на нижнем крае. */
export const fit = (w: number, h: number, v: { wide: number }) => Math.max(w / v.wide, Math.min(w / 100, h / 205));

export type Cabin = ReturnType<typeof cabin>;
export function cabin(pack: Pack, still: T.Texture, moving: T.Texture, count: number) {
  const view = pack.book.view as View, cut = pack.book.cut as Record<string, Cut>, g = pack.book.glass as { w0: number; w1: number; z0: number; z1: number; bend: number[] };
  const scene = new T.Scene(), eye = new T.Vector3().fromArray(view.eye), light = { value: 1 };
  const skin = (map: T.Texture, c: Cut, at: number[]) => new T.ShaderMaterial({
    uniforms: { map: { value: map }, light, eye: { value: eye }, rest: { value: new T.Vector3().fromArray(at) }, a: { value: new T.Vector4(c[0], c[1], c[2], c[3]) }, b: { value: new T.Vector4(c[4], c[5], c[6], c[7]) }, view: { value: new T.Vector3(view.k, view.low, view.wide) } }, side: T.DoubleSide,
    vertexShader: "uniform vec3 rest,eye;varying vec3 D;void main(){D=position+rest-eye;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
    fragmentShader: "varying vec3 D;uniform sampler2D map;uniform vec4 a,b;uniform vec3 view;uniform float light;void main(){vec2 q=vec2(D.x/-D.z/view.x+view.z*.5,(D.y/-D.z-view.y)/view.x);vec3 c=texture2D(map,b.xy+(q-a.xy)/a.zw*b.zw).rgb;gl_FragColor=vec4(1.-(1.-c)*(1.-c*(light-1.)),1.);}",
  });
  scene.add(new T.Mesh(pack.mesh("shell"), skin(still, [0, 0, view.wide, view.tall, 0, 0, 1, 1], [0, 0, 0])));
  const part = (name: string) => { const e = pack.shape(name) as unknown as { pivot: number[] }, m = new T.Mesh(pack.mesh(name), skin(moving, cut[name], e.pivot)); m.position.fromArray(e.pivot); scene.add(m); return m; };
  const key = part("key"), charm = part("charm"), needles = [part("needle0"), part("needle1")], axis = new T.Vector3().fromArray(pack.book.axis as number[]).normalize(), face = new T.Vector3(0, 0.12, 1).normalize();

  // Стекло слегка выгнуто: по нему скользят щётки и лежат лепестки. h — высота, out — насколько снаружи.
  const skinAt = (x: number, h: number) => -(g.bend[0] + g.bend[1] * x * x + g.bend[2] * (h - g.bend[3]));
  const half = (h: number) => g.w0 + (g.w1 - g.w0) * clamp((h - g.z0) / (g.z1 - g.z0));
  const gp: number[] = [], gn: number[] = [], gi: number[] = [], NX = 12, NY = 12;
  for (let j = 0; j <= NY; j++) for (let i = 0; i <= NX; i++) { const h = g.z0 + (g.z1 - g.z0) * (j / NY), x = (i / NX * 2 - 1) * (half(h) + 0.01); gp.push(x, h, skinAt(x, h) - 0.002); const n = new T.Vector3(-0.84 * x, 0.2, 1).normalize(); gn.push(n.x * 127 + 128, n.y * 127 + 128, n.z * 127 + 128, 0); }
  for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) { const a = j * (NX + 1) + i; gi.push(a, a + 1, a + NX + 2, a, a + NX + 2, a + NX + 1); }
  const paneG = new T.BufferGeometry(); paneG.setAttribute("position", new T.Float32BufferAttribute(gp, 3)); paneG.setAttribute("n", new T.BufferAttribute(new Uint8Array(gn), 4, true)); paneG.setIndex(gi);
  const shine = glass(), pane = new T.Mesh(paneG, shine); shine.blending = T.AdditiveBlending; shine.fragmentShader = shine.fragmentShader.replace("clamp(.05+.55*f+streak+s,0.,.9)", ".05+.10*f+streak*.35+s*.5"); pane.renderOrder = 6; pane.visible = false; scene.add(pane);

  // Щётки: рычаг и резинка, оси в нижних углах.
  const WIPE = [-0.352, 0.352], PIVOT = g.z0 + 0.026, LONG = 0.70, SHORT = 0.10, steel = new T.ShaderMaterial({ vertexShader: "attribute vec3 k;varying vec3 K;void main(){K=k;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "varying vec3 K;void main(){gl_FragColor=vec4(K,1.);}", side: T.DoubleSide });
  const arms = WIPE.map((px, side) => {
    const geo = new T.BufferGeometry(), N = 15, at = new Float32Array((N * 4 + N * 4) * 3), k = new Float32Array(at.length), id: number[] = [];
    for (let s = 0; s < 2; s++) for (let i = 0; i < N; i++) for (let j = 0; j < 4; j++) { const v = (s * N * 4 + i * 4 + j) * 3, c = s ? [[0.07, 0.06, 0.06], [0.16, 0.15, 0.15], [0.10, 0.09, 0.09], [0.05, 0.05, 0.05]][j] : [[0.44, 0.42, 0.40], [0.93, 0.92, 0.90], [0.62, 0.60, 0.58], [0.30, 0.28, 0.27]][j]; k.set(c, v); }
    for (let s = 0; s < 2; s++) for (let i = 0; i < N - 1; i++) for (let j = 0; j < 4; j++) { const a = s * N * 4 + i * 4 + j, b = s * N * 4 + i * 4 + (j + 1) % 4; id.push(a, b, b + 4, a, b + 4, a + 4); }
    geo.setAttribute("position", new T.BufferAttribute(at, 3)); geo.setAttribute("k", new T.BufferAttribute(k, 3)); geo.setIndex(id);
    const m = new T.Mesh(geo, steel); m.frustumCulled = false; scene.add(m);
    /** a — угол от горизонтали внутрь. */
    const pose = (a: number) => {
      const dir = side ? Math.PI - a : a, c = Math.cos(dir), n = Math.sin(dir);
      for (let s = 0; s < 2; s++) for (let i = 0; i < N; i++) {
        const t = i / (N - 1), r = s ? 0.17 + t * (LONG - 0.17) : t * 0.44, w = s ? 0.0055 : 0.0095 * (1 - 0.35 * t), lift = s ? 0.006 : 0.020 + 0.010 * Math.sin(t * Math.PI), x = px + c * r, h = PIVOT + n * r;
        [[-1, 0], [0, -1], [1, 0], [0, 1]].forEach(([u, d], j) => { const X = x - n * u * w, H = h + c * u * w, v = (s * N * 4 + i * 4 + j) * 3; at[v] = X; at[v + 1] = H; at[v + 2] = skinAt(X, H) - 0.004 - lift - side * 0.008 - d * w * 0.8; });
      }
      geo.attributes.position.needsUpdate = true;
    };
    pose(0); return { pose, x: px };
  });

  // Лепестки: лежат снаружи слоями; ближние к стеклу темнее — сквозь верхние проходит меньше света.
  const rnd = dice(7), N = count, forms = [0, 1, 2].map((i) => pack.mesh("petal" + i, { n: "n", t: "t" })), each = Math.ceil(N / 3);
  type Bit = { x: number; y: number; z: number; h: number; vx: number; vy: number; vz: number; q: T.Quaternion; spin: T.Vector3; s: number; free: number; hold: number; m: T.InstancedMesh; i: number; age: number };
  const bits: Bit[] = [], meshes: T.InstancedMesh[] = [], petal = new T.ShaderMaterial({
    side: T.DoubleSide, uniforms: { sun: { value: new T.Vector3(0.16, 1.62, -0.4) }, open: { value: 0 } },
    vertexShader: "attribute vec4 n,k;attribute vec2 t;varying vec2 U;varying vec4 K;varying vec3 N,P;void main(){U=t;K=k;mat4 w=modelMatrix*instanceMatrix;vec4 p=w*vec4(position,1.);P=p.xyz;N=mat3(w)*((n.xyz*255.-128.)/127.);gl_Position=projectionMatrix*viewMatrix*p;}",
    fragmentShader: `varying vec2 U;varying vec4 K;varying vec3 N,P;uniform vec3 sun;uniform float open;
void main(){
 vec3 n=normalize(N),v=normalize(cameraPosition-P);float side=dot(n,v);
 float y=U.y,x=U.x-.5;
 // Жилки едва видны, край светлее, у основания лепесток почти белый.
 float a=atan(x,y+.35);float vein=.5+.5*sin(a*64.+sin(y*7.)*.8);vein=1.-.055*vein*smoothstep(.1,.5,y);
 vec3 rose=mix(vec3(.93,.44,.55),vec3(1.,.74,.76),K.r),pale=mix(vec3(1.,.90,.86),vec3(1.,.97,.94),K.g);
 rose=mix(rose,vec3(1.,.93,.90),step(.80,K.b));rose=mix(rose,vec3(.86,.27,.40),step(K.b,.10));
 float rim=smoothstep(.30,.52,length(vec2(x*1.02,(y-.52)*.98)));
 vec3 c=mix(pale,rose,smoothstep(-.05,.60,y));c=mix(c,pale,rim*.42)*vein;
 float through=exp(-K.a*1.35*(1.-open));
 float glow=exp(-dot(P.xy-sun.xy,P.xy-sun.xy)*3.0);
 vec3 l=mix(vec3(.66,.45,.50),vec3(1.12,1.05,1.0),through)+glow*vec3(.40,.30,.20)*through;
 l*=.84+.22*abs(side);l*=1.-.16*smoothstep(.45,-.1,y);
 // Снаружи, на свету, лепесток белее.
 l=mix(l,vec3(1.08,1.03,1.)*(.72+.34*abs(n.y)+.1*side),open);
 c*=l;gl_FragColor=vec4(c/(.92+.12*c),1.);}`,
  });
  const tints = forms.map((f) => { const geo = f.clone(), k = new T.InstancedBufferAttribute(new Uint8Array(each * 4), 4, true); geo.setAttribute("k", k); const m = new T.InstancedMesh(geo, petal, each); m.frustumCulled = false; m.count = 0; scene.add(m); meshes.push(m); return k; });
  {
    // Сначала ровная сетка, чтобы не было дыр, затем случайная верхняя россыпь.
    const spots: [number, number, number][] = [], S = Math.sqrt((0.92 * 1.14) / (N * 0.52)), rows = Math.ceil(1.14 / (S * 0.87)), cols = Math.ceil(0.92 / S);
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) spots.push([(c + (r % 2) / 2 + 0.25) * S - 0.46 + (rnd() - 0.5) * S * 0.5, g.z0 - 0.06 + (r + 0.5) * S * 0.87 + (rnd() - 0.5) * S * 0.5, 0]);
    while (spots.length < N) spots.push([(rnd() - 0.5) * 0.92, g.z0 - 0.06 + rnd() * 1.14, 1]);
    const e = new T.Euler(), up = new T.Vector3(0, 0, 1);
    spots.slice(0, N).forEach(([x, h, top], j) => {
      const m = meshes[j % 3], i = m.count++, deep = top ? 0.25 + rnd() * 0.75 : rnd() * 0.35, s = 0.052 + rnd() * 0.026, q = new T.Quaternion();
      // Лепесток лежит вдоль стекла: чуть приподнят, повёрнут как попало.
      e.set((rnd() - 0.5) * 0.55 + Math.PI / 2 * 0, (rnd() - 0.5) * 0.55, rnd() * TAU); q.setFromUnitVectors(up, new T.Vector3(-0.84 * x, 0.2, 1).normalize()).multiply(new T.Quaternion().setFromEuler(e)).multiply(new T.Quaternion().setFromEuler(new T.Euler(rnd() < 0.5 ? Math.PI / 2 : -Math.PI / 2, 0, 0)));
      bits.push({ x, y: h, h, z: skinAt(x, h) - 0.010 - deep * 0.028, vx: 0, vy: 0, vz: 0, q, spin: new T.Vector3(), s, free: 0, hold: rnd(), m, i, age: 0 });
      tints[j % 3].setXYZW(i, rnd(), rnd(), rnd(), clamp(1 - deep * 0.8 + (rnd() - 0.5) * 0.5));
    });
  }
  const m4 = new T.Matrix4(), at = new T.Vector3(), size = new T.Vector3(), dq = new T.Quaternion();
  const put = (b: Bit) => { m4.compose(at.set(b.x, b.y, b.z), b.q, size.setScalar(b.s)); b.m.setMatrixAt(b.i, m4); };
  bits.forEach(put); meshes.forEach((m) => { m.instanceMatrix.needsUpdate = true; });

  const release = (b: Bit, vx: number, vy: number, vz: number) => { b.free = 1; b.vx = vx; b.vy = vy; b.vz = vz; b.spin.set((Math.random() - 0.5) * 16, (Math.random() - 0.5) * 16, (Math.random() - 0.5) * 16); };
  const swept = [0, 0]; let wind = 0;
  return {
    scene, eye, view, key, pane, bits, petal,
    get cleared() { return bits.filter((b) => b.free).length / bits.length; },
    /** Перспектива салона: горизонт стоит там же, где в снимке. */
    lens(w: number, h: number) { const px = fit(w, h, view), a = (w / 2 / px) * view.k; return { left: -a, right: a, bottom: view.low, top: view.low + (h / px) * view.k, px }; },
    /** Где на экране замок зажигания — туда встаёт подпись. */
    keyhole(w: number, h: number) { const p = pack.book.keyhole as number[], d = eye.z - p[2], px = fit(w, h, view); return { x: w / 2 + ((p[0] - eye.x) / d / view.k) * px, y: h - (((p[1] - eye.y) / d - view.low) / view.k) * px, px }; },
    /** Щётки на долю s (0 — лежат, 1 — стоят). Сметают то, что держится слабее grip. */
    wipe(s: number, grip: number) {
      const a = s * 1.52;
      arms.forEach((arm, side) => {
        const lo = Math.min(swept[side], a) - 0.02, hi = Math.max(swept[side], a) + 0.02, dir = Math.sign(a - swept[side]);
        if (dir) for (const b of bits) {
          if (b.free || b.hold > grip) continue;
          const dx = side ? arm.x - b.x : b.x - arm.x, dy = b.y - PIVOT, r = Math.hypot(dx, dy); if (r < SHORT || r > LONG + 0.02) continue;
          const t = Math.atan2(dy, dx); if (t < lo || t > hi) continue;
          const v = 1.5 + r * 2.2; release(b, (side ? 1 : -1) * Math.sin(t) * dir * v * 0.55 + (Math.random() - 0.5) * 0.7, Math.cos(t) * dir * v * 0.8 + 0.5 + Math.random() * 0.8, -0.35 - Math.random() * 0.9);
        }
        swept[side] = a; arm.pose(a);
      });
    },
    /** Встречный ветер уносит остальное на зрителя и через крышу. */
    gale(force = 1) { wind = force; for (const b of bits) if (!b.free && Math.random() < 0.05 * force) release(b, b.x * 2.4 + (Math.random() - 0.5), 1.2 + Math.random() * 1.6, -0.2 - Math.random() * 0.4); },
    blow() { wind = 1; for (const b of bits) if (!b.free) release(b, b.x * 2.2 + (Math.random() - 0.5), 0.8 + Math.random() * 1.6, -0.25 - Math.random() * 0.5); },
    /** turn — поворот ключа 0…1, life — мотор работает, open — сквозь стекло светит солнце. */
    update(now: number, dt: number, turn: number, life: number, open: number, inside: boolean) {
      const t = now / 1000, rock = life * Math.sin(t * 41) * 0.0011;
      key.quaternion.setFromAxisAngle(axis, -turn * 1.15); charm.rotation.set(0.05 * Math.sin(t * 1.5) + life * 0.05 * Math.sin(t * 9), 0, 0.075 * Math.sin(t * 1.9) + life * 0.12 * Math.sin(t * 6.3));
      needles.forEach((n, i) => n.quaternion.setFromAxisAngle(face, -(ease(life, 0, 1) * (i ? 0.9 : 1.5) + life * 0.05 * Math.sin(t * (17 + i * 5)))));
      scene.position.y = rock; light.value = 1 + 0.10 * open; petal.uniforms.open.value = 0; pane.visible = open > 0.02;
      const step = Math.min(3, dt) / 60; let moved = false;
      for (const b of bits) {
        if (!b.free) continue; moved = true; b.age += step;
        // За стеклом сильный встречный поток прижимает к крыше; дальше — свободный полёт с вихрями.
        const over = b.z > -0.04 && b.y < 1.95 && inside; b.vx += (Math.sin(t * 3 + b.i) * 0.9 + b.x * 1.2) * step; b.vy += (over ? 9 : -0.9 + wind * 2.6) * step; b.vz += (wind * 5.2 - (over ? 9 : 0)) * step; const k = Math.exp(-0.9 * step); b.vx *= k; b.vy *= k; b.vz *= k;
        b.x += b.vx * step; b.y += b.vy * step; b.z += b.vz * step; const w = b.spin; dq.set(w.x * step * 0.5, w.y * step * 0.5, w.z * step * 0.5, 1).normalize(); b.q.premultiply(dq); put(b);
      }
      if (moved) meshes.forEach((m) => { m.instanceMatrix.needsUpdate = true; });
    },
    dispose() { scene.traverse((o) => { const m = o as T.Mesh; if (m.isMesh) { m.geometry.dispose(); (m.material as T.Material).dispose(); } }); for (const q of [still, moving]) { q.dispose(); (q.image as ImageBitmap | undefined)?.close?.(); } },
  };
}
void ({} as Plane);
