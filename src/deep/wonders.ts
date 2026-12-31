/** Маленькие чудеса по дороге: лепестки с ворот, хлопушки на въезде в каждую страну, бабочки над лугом, дельфины у моста, небесные фонарики над дворцом. */
import * as T from "three";
import { basis } from "./globe";
import { live } from "./live";
import { GLSL, light } from "./mood";
import { road } from "./planet";
import { petal, type Sparks } from "./sparks";
import { leg, script, spot, type Leg } from "./story";

const TAU = Math.PI * 2, m4 = new T.Matrix4(), v = new T.Vector3(), w = new T.Vector3();

/** Сетка со свойствами живого материала: цвет задаёт paint по точке и нормали. */
function dress(g: T.BufferGeometry, paint: (p: T.Vector3, n: T.Vector3) => [number[], gloss: number]) {
  if (!g.attributes.normal) g.computeVertexNormals(); const p = g.attributes.position, q = g.attributes.normal, n = new Uint8Array(p.count * 4), c = new Uint8Array(p.count * 4), m = new Uint8Array(p.count * 4), a = new T.Vector3(), b = new T.Vector3();
  for (let i = 0; i < p.count; i++) { a.fromBufferAttribute(p, i); b.fromBufferAttribute(q, i); const [rgb, gloss] = paint(a, b); n.set([b.x * 127 + 128, b.y * 127 + 128, b.z * 127 + 128, 60], i * 4); c.set([...rgb.map((x) => x * 255), 255], i * 4); m.set([0, gloss * 255, 0, 255], i * 4); }
  g.deleteAttribute("normal"); for (const [k, d] of [["n", n], ["c", c], ["m", m]] as const) g.setAttribute(k, new T.BufferAttribute(d, 4, true)); return g;
}

/** Дельфин длиной два метра: носом в −z, брюхо светлое. */
function dolphin() {
  const at: number[] = [], id: number[] = [], N = 22, M = 12;
  // Вдоль тела: [место, высота, ширина, подъём оси] — клюв, лоб, туловище, хвостовой стебель.
  const body: [number, number, number, number][] = [[-1, 0.012, 0.012, -0.045], [-0.97, 0.030, 0.034, -0.045], [-0.88, 0.042, 0.048, -0.040], [-0.80, 0.060, 0.066, -0.030], [-0.74, 0.115, 0.105, -0.008], [-0.62, 0.158, 0.142, 0.005], [-0.42, 0.190, 0.172, 0.008], [-0.15, 0.200, 0.180, 0.004], [0.15, 0.176, 0.156, 0.004], [0.45, 0.122, 0.102, 0.012], [0.70, 0.070, 0.046, 0.020], [0.88, 0.040, 0.022, 0.024], [0.96, 0.020, 0.010, 0.024]];
  const pick = (z: number, k: 1 | 2 | 3) => { let i = 0; while (i < body.length - 2 && z > body[i + 1][0]) i++; const a = body[i], b = body[i + 1], t = Math.min(1, Math.max(0, (z - a[0]) / (b[0] - a[0]))), s = t * t * (3 - 2 * t); return a[k] + (b[k] - a[k]) * s; };
  for (let i = 0; i <= N; i++) { const z = -1 + 1.96 * (i / N) ** 1.0, h = pick(z, 1), x = pick(z, 2), y = pick(z, 3); for (let j = 0; j < M; j++) { const a = (j / M) * TAU; at.push(Math.sin(a) * x, y + Math.cos(a) * h, z); } }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * M + j, b = i * M + ((j + 1) % M); id.push(a, a + M, b, b, a + M, b + M); }
  /** Плавник: треугольный лист с толщиной. */
  const fin = (root: number[], span: number[], sweep: number[], root2: number[]) => { const k = at.length / 3; const tip = [root[0] + span[0], root[1] + span[1], root[2] + span[2]], back = [tip[0] + sweep[0], tip[1] + sweep[1], tip[2] + sweep[2]], mid = [(root[0] + root2[0]) / 2, (root[1] + root2[1]) / 2, (root[2] + root2[2]) / 2], fat = [span[1] * 0.10 + 0.012, Math.abs(span[0]) * 0.07 + 0.004, 0]; at.push(...root, ...tip, ...back, ...root2, mid[0] + fat[0], mid[1] + fat[1], mid[2], mid[0] - fat[0], mid[1] - fat[1], mid[2]); id.push(k, k + 1, k + 4, k + 1, k + 2, k + 4, k + 2, k + 3, k + 4, k, k + 5, k + 1, k + 1, k + 5, k + 2, k + 2, k + 5, k + 3); };
  fin([0, 0.17, -0.12], [0, 0.22, 0.24], [0, -0.02, 0.07], [0, 0.15, 0.20]);
  for (const s of [-1, 1]) { fin([s * 0.12, -0.10, -0.46], [s * 0.24, -0.13, 0.20], [-s * 0.02, 0, 0.07], [s * 0.12, -0.11, -0.24]); fin([0, 0.024, 0.86], [s * 0.27, 0.0, 0.16], [-s * 0.04, 0, 0.06], [0, 0.024, 1.0]); }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(at, 3)); g.setIndex(id);
  return dress(g, (p, n) => { const k = Math.min(1, Math.max(0, (n.y + 0.45 - p.z * 0.12) / 0.75)), s = k * k * (3 - 2 * k), eye = Math.hypot(Math.abs(p.x) - 0.1, p.y - 0.02, p.z + 0.7) < 0.03; return [eye ? [0.05, 0.05, 0.07] : [0.95 - 0.55 * s, 0.95 - 0.46 * s, 0.95 - 0.36 * s], 0.84]; });
}

export type Wonders = ReturnType<typeof wonders>;
export function wonders(o: { high: boolean }) {
  const group = new T.Group();

  // ————— дельфины: прыгают дугой, вода вскипает там, где они выходят и входят —————
  const skin = live({ both: true, sway: "p.y+=.10*p.z*p.z*sin(time*5.+modelMatrix[3].x*3.)-.05*p.z*p.z;" }), shape = dolphin();
  // s и вбок — середина прыжка, даль, высота, период, сдвиг, размер, куда плывут.
  const pod = ([[100.6, 5.3, 3.9, 2.35, 4.6, 0, 1.12, 1], [99.2, 6.1, 3.4, 1.95, 4.6, 0.42, 0.92, 1], [98.4, 4.7, 3.0, 1.6, 4.6, 0.95, 0.72, 1], [101.8, -5.6, 3.3, 1.7, 6.1, 1.8, 1.0, -1], [103.2, -6.4, 3.0, 1.4, 6.1, 2.3, 0.85, -1], [84.5, -8.0, 3.6, 2.0, 5.3, 0.6, 1.1, 1], [83.0, -9.2, 3.2, 1.7, 5.3, 1.1, 0.95, 1], [113.5, 6.6, 3.6, 2.0, 5.7, 2.0, 1.1, 1]] as const).map(([s, x, far, tall, every, shift, size, way]) => { const m = new T.Mesh(shape, skin); m.scale.setScalar(size); m.visible = false; group.add(m); return { m, s, x, far, tall, every, shift, way, size, was: 0 }; });
  const SEA = -0.66;
  function splash(fire: Sparks, s: number, x: number, k: number) {
    const n = o.high ? 26 : 14; for (let i = 0; i < n; i++) { const a = Math.random() * TAU, q = 0.3 + Math.random() * 1.1; spot(s + Math.sin(a) * 0.25, x + Math.cos(a) * 0.25, SEA + 0.05, v); spot(s + Math.sin(a) * (0.25 + q), x + Math.cos(a) * (0.25 + q), SEA + 1.2 + Math.random() * 2.2, w).sub(v); fire.add({ x: v.x, y: v.y, z: v.z, vx: w.x * k, vy: w.y * k, vz: w.z * k, pull: 5.2, drag: 0.5, life: 0.5 + Math.random() * 0.45, s: 0.05 + Math.random() * 0.09, r: 0.55, g: 0.72, b: 0.80 }); }
  }

  // ————— бабочки: две пары крыльев, порхают вокруг своей точки —————
  const MANY = o.high ? 26 : 14, wing = new T.BufferGeometry();
  { // Верхнее крыло больше нижнего; x от тела к краю, по нему крыло складывается.
    const half = [[0, 0.03], [0.34, 0.34], [0.56, 0.36], [0.60, 0.16], [0.40, 0.0], [0.46, -0.20], [0.30, -0.36], [0.10, -0.24], [0, -0.05]], p: number[] = [], t: number[] = [], id: number[] = [];
    for (const s of [-1, 1]) { const k = p.length / 3; p.push(s * 0.02, 0, 0); t.push(0, 0); half.forEach(([x, z]) => { p.push(s * x, 0, -z); t.push(Math.hypot(x, z) / 0.64, x * 6 + z * 9); }); for (let i = 1; i < half.length; i++) id.push(k, k + i, k + i + 1); }
    wing.setAttribute("position", new T.Float32BufferAttribute(p, 3)); wing.setAttribute("t", new T.Float32BufferAttribute(t, 2)); wing.setIndex(id); const a = new Float32Array(MANY * 4); for (let i = 0; i < MANY * 4; i++) a[i] = Math.random(); wing.setAttribute("a", new T.InstancedBufferAttribute(a, 4));
  }
  const flutter = new T.InstancedMesh(wing, new T.ShaderMaterial({
    uniforms: { ...light }, side: T.DoubleSide,
    vertexShader: "attribute vec4 a;attribute vec2 t;uniform float time;varying vec2 K;varying vec4 A;varying float F;void main(){K=t;A=a;vec3 p=position;float f=sin(time*(9.+6.*a.y)+a.x*50.)*.62+.42;float c=cos(f*1.35),s=sin(f*1.35);p=vec3(p.x*c,abs(p.x)*s,p.z);F=s;float q=time*(.35+.35*a.z)+a.w*40.,y=cos(q*1.3),z=sin(q*1.3);p.xz=vec2(p.x*y-p.z*z,p.x*z+p.z*y);p=p*(.15+.09*a.x)+vec3(.55*sin(q)+.25*sin(q*2.7),.28*sin(q*1.9+a.x*9.)+.07*f,.55*cos(q*.8)+.2*cos(q*3.1));gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(p,1.);}",
    fragmentShader: `varying vec2 K;varying vec4 A;varying float F;${GLSL}void main(){vec3 c=A.w<.35?vec3(1.,.62,.20):A.w<.62?vec3(.42,.62,1.):A.w<.82?vec3(1.,.93,.72):vec3(1.,.55,.72);c=mix(c*.95,c*vec3(.30,.22,.26),smoothstep(.72,.93,K.x));c=mix(c,vec3(1.),smoothstep(.10,.04,abs(K.x-.86))*step(.5,fract(K.y*1.7))*.8);gl_FragColor=vec4(film(c*c*(low*.7+top*.4+beam*seen*(.42+.25*F)+lamp)),1.);}`,
  }), MANY); flutter.frustumCulled = false; group.add(flutter);
  for (let i = 0; i < MANY; i++) { const s = 37 + (i / MANY) * 33 + Math.random() * 2, side = i % 2 ? 1 : -1; basis(s, 0, 0, m4); m4.setPosition(spot(s, side * (1.7 + Math.random() * 2.6), 0.9 + Math.random() * 2.0, v)); flutter.setMatrixAt(i, m4); }

  // ————— небесные фонарики: поднимаются от дворца, камера взлетает сквозь них —————
  const LIT = o.high ? 170 : 80, paper = new T.LatheGeometry([[0, 0.40], [0.13, 0.385], [0.235, 0.33], [0.285, 0.22], [0.29, 0.06], [0.265, -0.14], [0.225, -0.32], [0.215, -0.36]].map(([x, y]) => new T.Vector2(x, y)).reverse(), 9), seed = new Float32Array(LIT * 4), base = new Float32Array(LIT * 3);
  for (let i = 0; i < LIT; i++) { const a = Math.random() * TAU, d = 5 + 24 * Math.sqrt(Math.random()); spot(391 + Math.sin(a) * d * 0.95, Math.cos(a) * d, 0, v); base.set([v.x, v.y, v.z], i * 3); seed.set([Math.random(), Math.random(), Math.random(), Math.random()], i * 4); }
  paper.setAttribute("a", new T.InstancedBufferAttribute(seed, 4)); paper.setAttribute("o", new T.InstancedBufferAttribute(base, 3));
  const lit = { value: 0 }, sky = new T.InstancedMesh(paper, new T.ShaderMaterial({
    uniforms: { ...light, lit }, side: T.DoubleSide,
    vertexShader: "attribute vec4 a;attribute vec3 o;uniform float time,lit;varying vec3 P,N,V;varying float L;void main(){P=position;L=.86+.14*sin(time*(3.+4.*a.w)+a.x*60.);vec3 u=normalize(o),x=normalize(cross(u,vec3(.2,.3,.93))),z=cross(x,u);float r=fract(a.x+time*(.010+.008*a.y)),h=1.5+74.*r,k=(.95+.75*a.z)*smoothstep(0.,.05,r)*smoothstep(1.,.93,r)*smoothstep(a.w*.7,a.w*.7+.3,lit);float q=time*(.2+.2*a.w)+a.y*30.;vec3 p=position*k;p.xy+=vec2(-.12,0.)*sin(q*1.7)*p.y;vec3 w=o+u*(h+p.y)+x*(p.x+1.6*sin(q)+h*.05*(a.z-.5))+z*(p.z+1.6*cos(q*.8));N=mat3(x,u,z)*normal;V=cameraPosition-w;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}",
    fragmentShader: "varying vec3 P,N,V;varying float L;void main(){float y=P.y/.76+.5,f=abs(dot(normalize(N),normalize(V)));float rib=.90+.10*smoothstep(.0,.35,abs(sin(atan(P.x,P.z)*4.5)));vec3 c=mix(vec3(1.,.93,.66),vec3(1.,.56,.20),smoothstep(.02,.85,y));c=mix(c,vec3(.93,.36,.12),smoothstep(.55,1.05,y)*.7);c*=mix(.72,1.06,f)*rib*L;if(!gl_FrontFacing)c=vec3(1.,.90,.62)*L;gl_FragColor=vec4(c,1.);}",
  }), LIT); sky.frustumCulled = false; const one = new T.Matrix4(); for (let i = 0; i < LIT; i++) sky.setMatrixAt(i, one); group.add(sky);

  // ————— хлопушки: с цветочных ворот сыплются лепестки, на въезде в страну с обочин взлетает конфетти её цветов —————
  const BITS = o.high ? 280 : 140, bit = petal(), ra = new Float32Array(BITS * 4), rb = new Float32Array(BITS * 4); for (let i = 0; i < BITS * 4; i++) { ra[i] = Math.random(); rb[i] = Math.random(); }
  bit.setAttribute("a", new T.InstancedBufferAttribute(ra, 4)); bit.setAttribute("b", new T.InstancedBufferAttribute(rb, 4));
  const pu = { ...light, frame: { value: new T.Matrix4() }, age: { value: 99 }, rain: { value: 0 }, tint: { value: [0, 1, 2, 3].map(() => new T.Color()) } };
  const paperMesh = new T.InstancedMesh(bit, new T.ShaderMaterial({
    uniforms: pu, side: T.DoubleSide,
    vertexShader: `attribute vec4 a,b,n;attribute vec2 t;uniform mat4 frame;uniform float age,rain;uniform vec3 tint[4];varying vec2 U;varying vec3 N,C;
mat3 rot(vec3 k,float a){k=normalize(k);float c=cos(a),s=sin(a),o=1.-c;return mat3(o*k.x*k.x+c,o*k.x*k.y+k.z*s,o*k.z*k.x-k.y*s,o*k.x*k.y-k.z*s,o*k.y*k.y+c,o*k.y*k.z+k.x*s,o*k.z*k.x+k.y*s,o*k.y*k.z-k.x*s,o*k.z*k.z+c);}
void main(){
 U=t;C=tint[int(b.x*3.999)];float side=a.x<.5?-1.:1.;
 vec3 from=mix(vec3(side*3.1,.5,-1.6*a.w),vec3((a.x-.5)*6.4,2.9+2.6*a.y,(a.w-.5)*8.),rain),v=mix(vec3(-side*(.4+4.8*a.y),5.2+6.4*a.z,(b.y-.30)*8.),vec3((b.x-.5)*1.8,-.6-3.4*a.z,(b.y-.5)*1.6),rain);
 float T=max(0.,age-b.w*mix(.16,1.9,rain)),e=(1.-exp(-2.1*T))/2.1,w=.70+.60*b.z;
 vec3 p=from+v*e-vec3(0.,w*(T-e),0.)+vec3(sin(T*2.3+a.w*30.),0.,cos(T*1.9+b.y*30.))*.24*smoothstep(0.,1.3,T);
 float life=step(.0001,T)*smoothstep(5.6,4.4,T)*smoothstep(-.02,.14,p.y);mat3 r=rot(a.xyz-.5+vec3(.01),T*(2.4+4.*b.z)+a.w*50.);
 N=mat3(frame)*(r*((n.xyz*255.-128.)/127.));
 // У самого объектива бумажка не вырастает в пятно.
 life*=min(1.,distance((frame*vec4(p,1.)).xyz,cameraPosition)*.3);
 gl_Position=projectionMatrix*viewMatrix*frame*vec4(p+r*position*(.095+.085*b.y)*(1.+.25*rain)*life,1.);}`,
    fragmentShader: `varying vec2 U;varying vec3 N,C;${GLSL}void main(){float d=abs(dot(normalize(N),sun));vec3 c=C*mix(1.10,.88,U.y);gl_FragColor=vec4(film(c*(low*.75+top*.4+beam*(.16+.42*d)+lamp*1.3+vec3(.05)*night)),1.);}`,
  }), BITS); paperMesh.frustumCulled = false; paperMesh.visible = false; { const id = new T.Matrix4(); for (let i = 0; i < BITS; i++) paperMesh.setMatrixAt(i, id); } group.add(paperMesh);
  type Shot = { at: number; s: number; rain: number; tint: string[] }; const pose = script(), shots: Shot[] = [{ at: leg("hero") + 0.24, s: 22.6, rain: 1, tint: ["#ffd3dc", "#f59ab4", "#fff3ee", "#cba8f0"] }];
  for (const [name, ...tint] of [["kg", "#e8323c", "#ffc94a", "#ffffff", "#6fc3ff"], ["ru", "#ffffff", "#3c6fe0", "#e33b44", "#ffe1a0"], ["kz", "#19b5c9", "#ffcc3d", "#ffffff", "#a9e8ef"], ["uz", "#2f8fe0", "#3fbf6d", "#ffffff", "#f06a5a"], ["tr", "#e2343f", "#ffffff", "#ffb3ba", "#ffd36b"], ["en", "#f7a8bd", "#fff3dc", "#a9d39a", "#e0667f"], ["place", "#ffffff", "#ffd3dc", "#ffd36b", "#f28ba6"]] as [Leg, ...string[]][]) shots.push({ at: leg(name) + 0.21, s: pose(leg(name) + 0.27).s + (name === "kg" ? 1.6 : 4.2), rain: 0, tint });
  let start = -1e9, was = 0;

  return {
    group,
    /** Гость проехал черту — хлопушка сработала; назад и при далёком прыжке молчит. Правда — хлопнуло прямо сейчас. */
    pass(told: number, now: number) {
      let bang = false; for (const h of shots) if (told >= h.at && was < h.at && told - was < 0.4) { start = now; bang = !h.rain; pu.rain.value = h.rain; h.tint.forEach((c, i) => pu.tint.value[i].set(c)); basis(h.s, road.x(h.s), road.turn(h.s), m4); m4.setPosition(spot(h.s, 0, 0, v)); pu.frame.value.copy(m4); }
      was = told; pu.age.value = (now - start) / 1000; paperMesh.visible = pu.age.value < 7.5; return bang;
    },
    /** s — место машины; фонарики зажигаются один за другим, когда гость подъезжает к дворцу. */
    update(now: number, s: number, space: number, fire: Sparks) {
      const t = now / 1000; flutter.visible = s > 18 && s < 88 && space < 0.1; const sea = s > 70 && s < 128;
      for (const d of pod) {
        const p = ((t + d.shift) % d.every) / d.every, u = p / 0.40, up = sea && u < 1.06; d.m.visible = up; if (!up) { d.was = 1; continue; }
        const e = Math.min(1.06, u), along = d.s + d.way * d.far * (e - 0.5), h = SEA - 0.45 + (d.tall + 0.45) * 4 * e * (1 - e), rise = ((d.tall + 0.45) * 4 * (1 - 2 * e)) / d.far;
        spot(along, d.x, h, d.m.position); basis(along, d.x, d.way > 0 ? 0 : Math.PI, m4); d.m.quaternion.setFromRotationMatrix(m4); d.m.rotateX(Math.atan(rise));
        if (d.was > 0.5 && u > 0.08 && u < 0.6) { d.was = 0.4; splash(fire, along, d.x, d.size); } if (d.was < 0.5 && d.was > 0.2 && u > 0.94) { d.was = 0.1; splash(fire, along, d.x, d.size * 1.15); } if (u < 0.05) d.was = 1;
      }
      const goal = s > 352 && space < 0.6 ? 1 : 0; lit.value += (goal - lit.value) * 0.02; sky.visible = lit.value > 0.01 && space < 0.56;
    },
    /** Сразу зажечь фонарики (для снимков). */
    glow(k: number) { lit.value = k; },
  };
}
