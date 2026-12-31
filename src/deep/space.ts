/** Финал из космоса: ночная планета с огнями шести стран, обручальное кольцо вокруг неё и бриллиант. */
import * as T from "three";
import { basis, ROUND } from "./globe";
import { diamond } from "./diamond";
import { live } from "./live";
import { GLSL, light } from "./mood";
import { unpack, type Pack, type Plane } from "./pack";
import { halos } from "./sparks";

type Trees = { n: number; lo: number[]; size: number[]; top: number; p: Plane; k: Plane; y: Plane; x: Plane; w: Plane; v: Plane };
/** Кольцо в сто раз больше дома: планета проходит внутри. */
const RING = 86;

export type Space = Awaited<ReturnType<typeof space>>;
export async function space(o: { base: string; signal?: AbortSignal; props: Pack; model: (kind: string) => T.BufferGeometry; leaf: T.ShaderMaterial }) {
  const pack = await unpack(o.base + "globe.bin", o.signal), group = new T.Group(), planet = new T.Group(), key = { value: new T.Vector3(0, 1, 0) };
  // Цвет запечён с огнями и ровным ночным небом. Луну, а потом и рассвет добавляет этот шейдер: свет всегда слева сверху от зрителя, как планету ни крути.
  const skin = (smooth: boolean) => new T.ShaderMaterial({ uniforms: { ...light, key }, vertexShader: `attribute vec3 c,d;${smooth ? "attribute vec3 n;" : ""}varying vec3 C,O,W,N;void main(){C=c;O=d;N=${smooth ? "(n*255.-128.)/127." : "vec3(0.)"};vec4 w=modelMatrix*vec4(position,1.);W=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`, fragmentShader: `varying vec3 C,O,W,N;uniform vec3 key;${GLSL}
void main(){
 // Склоны гор гранёные, как и деревья; поля и море гладкие.
 vec3 o=normalize(W),v=normalize(cameraPosition-W),n=normalize(cross(dFdx(W),dFdy(W)));if(dot(n,v)<0.)n=-n;${smooth ? "vec3 even=normalize(N);n=normalize(mix(even,n,.8*smoothstep(.06,.26,1.-dot(even,o))));" : ""}
 vec3 c=pow(C,vec3(2.2));float ball=dot(o,key),lit=smoothstep(-.12,.95,dot(n,key))*smoothstep(-.35,.25,ball);
 // Дневной цвет запечён отдельно: в нём нет ни ночного неба, ни фонарей.
 vec3 own=pow(O,vec3(2.2));own=max(vec3(0.),mix(vec3(dot(own,vec3(.3,.59,.11))),own,1.12));
 // Тёплое — свет окон и фонарей: в тени планеты он остаётся ярким.
 float warm=clamp((c.r-c.b*1.35)*3.,0.,1.)*clamp(max(c.r,c.g)*2.2,0.,1.);
 vec3 k=mix(vec3(.50,.60,1.05)*.72,vec3(1.02,1.0,1.02)*3.1,lit);k=mix(k,max(k,vec3(1.45,1.3,1.1)),warm);c*=k;
 float day=smoothstep(-.16,.30,ball)*dawn,low_=smoothstep(.62,.0,ball);
 vec3 sunny=mix(vec3(2.05,1.78,1.40),vec3(2.5,1.12,.46),low_)*smoothstep(-.06,.86,dot(n,key))+vec3(.24,.33,.55)*(.6+.4*dot(n,o));
 c=mix(c,own*sunny,day);
 // Вода ловит лунную дорожку, а на рассвете — золотую.
 float wet=smoothstep(.02,.10,C.b-C.r)*smoothstep(.0,.10,C.b-C.g+.06)*${smooth ? "1." : "0."};vec3 h=normalize(key+v);c+=mix(vec3(.85,.92,1.),vec3(1.6,1.25,.8),dawn)*wet*(pow(max(0.,dot(o,h)),90.)*.42+pow(max(0.,dot(o,h)),14.)*.07);
 c=pow(max(vec3(0.),c/(1.+c*.42)*1.18),vec3(1./2.2));float rim=pow(1.-max(0.,dot(o,v)),3.2);c+=mix(vec3(.20,.32,.75),vec3(.34,.50,.80),dawn)*rim*(.25+.9*smoothstep(-.4,.7,ball));
 gl_FragColor=vec4(c,1.);
}` }), ground = skin(true), walls = skin(false);
  for (const name of Object.keys(pack.book)) { const m = name.match(/^(earth|town|huts|cap)-?(.+)$/); if (!m) continue; const soft = m[1] === "earth" || m[1] === "cap", mesh = new T.Mesh(pack.mesh(name, soft ? { c: "c", d: "d", n: "n" } : { c: "c", d: "d" }), soft ? ground : walls); planet.add(mesh); }
  // Деревья стоят копиями лёгких моделей.
  const m4 = new T.Matrix4(), q = new T.Quaternion(), at = new T.Vector3(), size = new T.Vector3();
  for (const [kind, k] of Object.entries((pack.book.trees ?? {}) as Record<string, Trees>)) {
    const p = pack.read(k.p), s = pack.read(k.k), y = pack.read(k.y), x = pack.read(k.x), w = pack.read(k.w), v = pack.read(k.v), g = o.model(kind).clone(), tint = new Uint8Array(k.n * 4), lit = new Uint8Array(k.n * 4), mesh = new T.InstancedMesh(g, o.leaf, k.n);
    for (let i = 0; i < k.n; i++) { at.set((p[i * 3] / 65535) * k.size[0] + k.lo[0], (p[i * 3 + 1] / 65535) * k.size[1] + k.lo[1], (p[i * 3 + 2] / 65535) * k.size[2] + k.lo[2]); basis((y[i] / 65535) * ROUND, (x[i] / 65535 - 0.5) * 220, (w[i] / 255) * Math.PI * 2, m4); q.setFromRotationMatrix(m4); m4.compose(at, q, size.setScalar((s[i] / 255) * k.top)); mesh.setMatrixAt(i, m4); tint.set([128, 128, 128, v[i * 4 + 3]], i * 4); lit.set([v[i * 4], v[i * 4 + 1], v[i * 4 + 2], 255], i * 4); }
    g.setAttribute("tint", new T.InstancedBufferAttribute(tint, 4, true)); g.setAttribute("lit", new T.InstancedBufferAttribute(lit, 4, true)); mesh.frustumCulled = false; planet.add(mesh);
  }
  const fires = halos((pack.book.glows as number[][]).map(([x, y, z, k]) => [x, y, z, Math.max(1.2, k) * 1.9])); planet.add(fires); group.add(planet);

  // Воздух вокруг планеты: тонкое сияние по краю.
  const air = new T.Mesh(new T.SphereGeometry(72, 64, 40), new T.ShaderMaterial({ uniforms: light, side: T.BackSide, transparent: true, depthWrite: false, blending: T.AdditiveBlending, vertexShader: "varying vec3 N,V;void main(){vec4 w=modelMatrix*vec4(position,1.);N=normalize(position);V=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}", fragmentShader: "varying vec3 N,V;uniform float space,dawn;uniform vec3 sun;void main(){float d=max(0.,-dot(normalize(N),normalize(V)));float b=dot(normalize(N),sun),a=pow(d,2.6)*3.0*(.55+.45*b);gl_FragColor=vec4(mix(vec3(.30,.42,.95),mix(vec3(.95,.48,.30),vec3(.52,.74,1.15),smoothstep(-.15,.45,b))*(1.+.5*b),dawn)*a*space,1.);}" })); group.add(air);

  // ————— кольцо —————
  const ring = new T.Group(), gold = live({ gold: true, still: true, end: `if(M.r<.3){float w=sin(dot(W,vec3(1.9,2.7,1.3))+time*2.6),z=pow(abs(w),10.);c=vec3(.62,.66,.80)*(.55+.6*max(0.,dot(n,v)))+vec3(2.6,2.7,3.1)*z;}` }), band = new T.Mesh(o.props.mesh("ring", { n: "n", c: "c", m: "m" }), gold), stone = diamond(); stone.scale.setScalar(0.172); stone.position.set(0, 1.20, 0); band.rotation.x = Math.PI / 2; ring.add(band, stone); ring.scale.setScalar(RING); group.add(ring);
  // Лучи от камня.
  const flare = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShaderMaterial({ uniforms: { ...light, power: { value: 0 } }, transparent: true, depthWrite: false, depthTest: false, blending: T.AdditiveBlending, vertexShader: "varying vec2 U;void main(){U=uv-.5;vec4 c=modelViewMatrix*vec4(0.,0.,0.,1.);c.xy+=position.xy*vec2(length(modelMatrix[0].xyz));gl_Position=projectionMatrix*c;}", fragmentShader: "varying vec2 U;uniform float power,time;void main(){vec2 p=U*2.;float r=length(p),a=time*.12;p=mat2(cos(a),-sin(a),sin(a),cos(a))*p;float s=max(0.,1.-r);float k=exp(-abs(p.x)*46.)*pow(s,3.)+exp(-abs(p.y)*46.)*pow(s,3.);vec2 d=mat2(.7071,-.7071,.7071,.7071)*p;k+=(exp(-abs(d.x)*70.)+exp(-abs(d.y)*70.))*pow(s,5.)*.6;k+=exp(-r*r*70.)*.9+pow(s,4.)*.16;gl_FragColor=vec4(vec3(1.,.96,.90)*k*power*(.8+.2*sin(time*2.3)),1.);}" })); flare.position.set(0, 1.26, 0); flare.renderOrder = 20; flare.frustumCulled = false; flare.scale.setScalar(0.9); ring.add(flare);

  return {
    group, planet, ring, stone, flare, fires, pack,
    /** Кольцо надевается: on 0 — далеко за кадром, 1 — на месте. face — куда смотрит зритель, up — верх кадра. */
    wear(on: number, face: T.Vector3, up: T.Vector3, now: number) {
      const t = now / 1000, k = on * on * (3 - 2 * on), x = new T.Vector3().crossVectors(up, face).normalize(), y = new T.Vector3().crossVectors(face, x).normalize(), m = new T.Matrix4().makeBasis(x, y, face);
      ring.quaternion.setFromRotationMatrix(m).multiply(new T.Quaternion().setFromEuler(new T.Euler(0.44 + (1 - k) * 1.3 + 0.035 * Math.sin(t * 0.5), (1 - k) * 5.2 + 0.30 + 0.10 * Math.sin(t * 0.33), (1 - k) * 0.8 - 0.10)));
      ring.position.copy(face).multiplyScalar((1 - k) * 250).addScaledVector(y, (1 - k) * 170); ring.visible = on > 0.001;
      ((stone.material as T.ShaderMaterial).uniforms.time as T.IUniform).value = t; ((flare.material as T.ShaderMaterial).uniforms.power as T.IUniform).value = Math.max(0, (on - 0.55) / 0.45);
    },
    /** Планета целиком сменяет подробную дорогу внутри облака. aim — откуда светит луна. */
    show(space: number, aim: T.Vector3) { group.visible = space > 0; key.value.copy(aim); },
  };
}
