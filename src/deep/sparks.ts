/** Точки света: ореолы ламп, лепестки в воздухе, светлячки, струи фонтана, салют, пыльца за машиной. */
import * as T from "three";
import { light } from "./mood";

const rnd = (a: number, b: number) => a + Math.random() * (b - a);
/** Мягкие ореолы вокруг фонарей: [x, y, z, сила]. */
export function halos(list: number[][], tone = [1, 0.62, 0.28]) {
  const g = new T.BufferGeometry(), n = list.length, p = new Float32Array(n * 3), k = new Float32Array(n * 2); list.forEach((v, i) => { p.set(v.slice(0, 3), i * 3); k[i * 2] = v[3]; k[i * 2 + 1] = Math.random(); });
  g.setAttribute("position", new T.BufferAttribute(p, 3)); g.setAttribute("k", new T.BufferAttribute(k, 2));
  const m = new T.ShaderMaterial({
    uniforms: { ...light, scale: { value: 800 }, tone: { value: new T.Vector3().fromArray(tone) }, power: { value: 1 } }, transparent: true, depthWrite: false, blending: T.AdditiveBlending,
    vertexShader: "attribute vec2 k;uniform float scale,time,dawn;uniform vec3 sun;varying float S;void main(){vec4 p=modelViewMatrix*vec4(position,1.);S=.86+.14*sin(time*(2.+k.y*3.)+k.y*40.);S*=1.-.86*dawn*smoothstep(-.12,.35,dot(normalize((modelMatrix*vec4(position,1.)).xyz),sun));float d=-p.z;S*=smoothstep(.6,2.6,d);gl_PointSize=min(240.,scale*k.x*.62/max(.5,d));p.xyz*=1.-.25/max(1.,d);gl_Position=projectionMatrix*p;}",
    fragmentShader: "varying float S;uniform vec3 tone;uniform float night,power;void main(){float d=length(gl_PointCoord-.5)*2.;float a=pow(max(0.,1.-d),2.4)*.42+exp(-d*d*42.)*.35;gl_FragColor=vec4(tone*a*S*power*night,1.);}",
  });
  const o = new T.Points(g, m); o.frustumCulled = false; o.renderOrder = 8; return o;
}

/** Лепесток вишни: чашечка с загнутыми краями и выемкой на конце. */
export function petal() {
  const NU = 6, NV = 7, at: number[] = [], tex: number[] = [], id: number[] = [];
  for (let j = 0; j <= NV; j++) for (let i = 0; i <= NU; i++) {
    const v = j / NV, x = (i / NU) * 2 - 1, w = 0.47 * Math.sin(Math.PI * (0.05 + 0.88 * v ** 0.78)) ** 0.62; at.push(x * w, v - 0.5 - 0.10 * Math.exp(-9 * x * x) * v ** 8, 0.17 * x * x + 0.34 * (v - 0.42) ** 2); tex.push(i / NU, v);
    if (i < NU && j < NV) { const k = j * (NU + 1) + i; id.push(k, k + 1, k + NU + 2, k, k + NU + 2, k + NU + 1); }
  }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(at, 3)); g.setIndex(id); g.computeVertexNormals(); const q = g.attributes.normal, n = new Uint8Array(q.count * 4); for (let i = 0; i < q.count; i++) n.set([q.getX(i) * 127 + 128, q.getY(i) * 127 + 128, q.getZ(i) * 127 + 128, 0], i * 4);
  g.deleteAttribute("normal"); g.setAttribute("n", new T.BufferAttribute(n, 4, true)); g.setAttribute("t", new T.Float32BufferAttribute(tex, 2)); return g;
}

/** Лепестки, которые ветер носит вокруг камеры. Поле следует за зрителем и заворачивается само в себя. */
export function drift(petal: T.BufferGeometry, n: number, box = 13) {
  const g = petal.clone(), a = new Float32Array(n * 4), c = new Float32Array(n * 4); for (let i = 0; i < n; i++) { a.set([Math.random(), Math.random(), Math.random(), Math.random()], i * 4); c.set([Math.random(), Math.random(), rnd(0.045, 0.085), Math.random()], i * 4); }
  g.setAttribute("a", new T.InstancedBufferAttribute(a, 4)); g.setAttribute("b", new T.InstancedBufferAttribute(c, 4));
  const u = { ...light, frame: { value: new T.Matrix4() }, shift: { value: new T.Vector3() }, many: { value: 1 }, box: { value: box } };
  const m = new T.ShaderMaterial({
    uniforms: u, side: T.DoubleSide,
    vertexShader: `attribute vec4 a,b,n;attribute vec2 t;uniform mat4 frame;uniform vec3 shift;uniform float time,box,many;varying vec2 U;varying vec3 N;varying vec4 B;
mat3 rot(vec3 k,float a){k=normalize(k);float c=cos(a),s=sin(a),o=1.-c;return mat3(o*k.x*k.x+c,o*k.x*k.y+k.z*s,o*k.z*k.x-k.y*s,o*k.x*k.y-k.z*s,o*k.y*k.y+c,o*k.y*k.z+k.x*s,o*k.z*k.x+k.y*s,o*k.y*k.z-k.x*s,o*k.z*k.z+c);}
void main(){
 U=t;B=b;float T=time;
 vec3 q=a.xyz*box+vec3(.35*sin(T*.7+a.w*40.),-T*(.32+.3*b.w),.25*T)-shift;
 q=mod(q,box)-box*.5;
 float edge=smoothstep(.5,.42,max(max(abs(q.x),abs(q.y)),abs(q.z))/box);
 mat3 r=rot(a.xyz-.5+vec3(.01),T*(1.2+2.*b.w)+a.w*50.);
 edge*=min(1.,length(q)*.6); // рядом с объективом лепесток не вырастает в пятно
 vec3 p=r*position*b.z*edge*step(a.w,many);N=mat3(frame)*(r*((n.xyz*255.-128.)/127.));
 gl_Position=projectionMatrix*viewMatrix*frame*vec4(q+p,1.);}`,
    fragmentShader: `varying vec2 U;varying vec3 N;varying vec4 B;uniform vec3 top,low,beam,sun,lamp;uniform float night;void main(){vec3 c=mix(vec3(1.,.95,.92),mix(vec3(.95,.52,.62),vec3(1.,.80,.80),B.x),smoothstep(0.,.6,U.y)*(.4+.6*B.y));vec3 l=mix(low,top,.4)*.75+beam*(.18+.30*abs(dot(normalize(N),sun)))+lamp*.9;l=l/(1.+l*.35);gl_FragColor=vec4(pow(clamp(c*c*l,0.,1.),vec3(1./2.2)),1.);}`,
  });
  const o = new T.InstancedMesh(g, m, n); o.frustumCulled = false; const id = new T.Matrix4(); for (let i = 0; i < n; i++) o.setMatrixAt(i, id);
  return { mesh: o, u };
}

type Spark = { life: number; max: number; x: number; y: number; z: number; vx: number; vy: number; vz: number; s: number; r: number; g: number; b: number; drag: number; pull: number; twinkle: number };
/** Общий запас искр: каждый кадр двигаются только живые. Работает в системе, которую задаёт matrix группы. */
export function sparks(max: number) {
  const g = new T.BufferGeometry(), p = new Float32Array(max * 3), c = new Float32Array(max * 4), list: Spark[] = [];
  g.setAttribute("position", new T.BufferAttribute(p, 3).setUsage(T.DynamicDrawUsage)); g.setAttribute("c", new T.BufferAttribute(c, 4).setUsage(T.DynamicDrawUsage));
  const m = new T.ShaderMaterial({ uniforms: { scale: { value: 800 } }, transparent: true, depthWrite: false, blending: T.AdditiveBlending, vertexShader: "attribute vec4 c;uniform float scale;varying vec3 C;void main(){C=c.rgb;vec4 q=modelViewMatrix*vec4(position,1.);gl_PointSize=clamp(scale*c.a/max(.3,-q.z),1.5,90.);gl_Position=projectionMatrix*q;}", fragmentShader: "varying vec3 C;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(C*(pow(max(0.,1.-d),2.)*.55+exp(-d*d*16.)),1.);}" });
  const o = new T.Points(g, m); o.frustumCulled = false; o.renderOrder = 9; g.setDrawRange(0, 0);
  return {
    mesh: o, list,
    add(s: Partial<Spark> & { x: number; y: number; z: number; life: number }) { if (list.length < max) list.push({ max: s.life, vx: 0, vy: 0, vz: 0, s: 0.05, r: 1, g: 0.8, b: 0.5, drag: 0, pull: 0, twinkle: 0, ...s }); },
    update(dt: number, now: number) {
      let n = 0;
      for (const s of list) {
        s.life -= dt; if (s.life <= 0) continue; const k = Math.exp(-s.drag * dt); s.vx *= k; s.vy = s.vy * k - s.pull * dt; s.vz *= k; s.x += s.vx * dt; s.y += s.vy * dt; s.z += s.vz * dt;
        const f = Math.min(1, s.life / s.max * 1.7) * (1 - s.twinkle * (0.5 + 0.5 * Math.sin(now * 0.03 + n * 7))), i = n * 3, j = n * 4; p[i] = s.x; p[i + 1] = s.y; p[i + 2] = s.z; c[j] = s.r * f; c[j + 1] = s.g * f; c[j + 2] = s.b * f; c[j + 3] = s.s; list[n++] = s;
      }
      list.length = n; g.setDrawRange(0, n); if (n) { g.attributes.position.needsUpdate = true; g.attributes.c.needsUpdate = true; } o.visible = n > 0;
    },
  };
}
export type Sparks = ReturnType<typeof sparks>;
const SHOW = [[1, 0.72, 0.34], [1, 0.42, 0.52], [0.55, 0.85, 1], [0.75, 1, 0.62], [1, 0.90, 0.72], [0.86, 0.62, 1]];
/** Залп: шар, кольцо или сердце; координаты — в системе искр. */
export function burst(k: Sparks, x: number, y: number, z: number, size: number, shape: "ball" | "ring" | "heart", n: number, facing: T.Vector3, up: T.Vector3) {
  const right = new T.Vector3().crossVectors(up, facing).normalize(), v = new T.Vector3(), tone = SHOW[Math.floor(Math.random() * SHOW.length)], second = SHOW[Math.floor(Math.random() * SHOW.length)];
  for (let i = 0; i < n; i++) {
    if (shape === "heart") { const t = (i / n) * Math.PI * 2, hx = Math.sin(t) ** 3, hy = (13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)) / 16; v.copy(right).multiplyScalar(hx).addScaledVector(up, hy).multiplyScalar(rnd(0.94, 1.04)); }
    else if (shape === "ring") { const t = (i / n) * Math.PI * 2; v.copy(right).multiplyScalar(Math.cos(t)).addScaledVector(up, Math.sin(t) * 0.9).addScaledVector(facing, Math.sin(t) * 0.35); }
    else v.randomDirection().multiplyScalar(rnd(0.75, 1.05));
    const c = shape === "ball" && i % 3 === 0 ? second : tone, life = rnd(1.5, 2.5); k.add({ x, y, z, vx: v.x * size * 2.1, vy: v.y * size * 2.1, vz: v.z * size * 2.1, life, drag: 2.0, pull: 0, s: size * 0.085, r: c[0] * 1.5, g: c[1] * 1.5, b: c[2] * 1.5, twinkle: i % 2 ? 0.75 : 0.1 });
  }
}
