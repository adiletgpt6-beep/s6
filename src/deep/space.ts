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
  const pack = await unpack(o.base + "globe.bin", o.signal), group = new T.Group(), planet = new T.Group(), parts = new Map<string, T.Mesh[]>(), glowing = { value: 1 };
  const skin = new T.ShaderMaterial({ uniforms: { ...light, glowing }, vertexShader: "attribute vec3 c;varying vec3 C,W;void main(){C=c;vec4 w=modelMatrix*vec4(position,1.);W=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}", fragmentShader: `varying vec3 C,W;${GLSL}void main(){vec3 n=normalize(W),v=normalize(cameraPosition-W);float d=length(cameraPosition-W),rim=pow(1.-max(0.,dot(n,v)),3.);vec3 c=C*mix(1.,1.18,space);c+=vec3(.16,.22,.46)*rim*space;c=mix(c,dome(dot(-v,up)+.06),(1.-exp(-max(0.,d-9.)*.0125))*.72*(1.-space));gl_FragColor=vec4(c,1.);}` });
  for (const key of Object.keys(pack.book)) { const m = key.match(/^(earth|town|cap)-?(.+)$/); if (!m) continue; const mesh = new T.Mesh(pack.mesh(key, { c: "c" }), skin); planet.add(mesh); const name = m[1] === "cap" ? "cap" : m[2]; parts.set(name, [...(parts.get(name) ?? []), mesh]); }
  // Деревья стоят копиями лёгких моделей.
  const m4 = new T.Matrix4(), q = new T.Quaternion(), at = new T.Vector3(), size = new T.Vector3();
  for (const [kind, k] of Object.entries((pack.book.trees ?? {}) as Record<string, Trees>)) {
    const p = pack.read(k.p), s = pack.read(k.k), y = pack.read(k.y), x = pack.read(k.x), w = pack.read(k.w), v = pack.read(k.v), g = o.model(kind).clone(), tint = new Uint8Array(k.n * 4), lit = new Uint8Array(k.n * 4), mesh = new T.InstancedMesh(g, o.leaf, k.n);
    for (let i = 0; i < k.n; i++) { at.set((p[i * 3] / 65535) * k.size[0] + k.lo[0], (p[i * 3 + 1] / 65535) * k.size[1] + k.lo[1], (p[i * 3 + 2] / 65535) * k.size[2] + k.lo[2]); basis((y[i] / 65535) * ROUND, (x[i] / 65535 - 0.5) * 140, (w[i] / 255) * Math.PI * 2, m4); q.setFromRotationMatrix(m4); m4.compose(at, q, size.setScalar((s[i] / 255) * k.top)); mesh.setMatrixAt(i, m4); tint.set([128, 128, 128, v[i * 4 + 3]], i * 4); lit.set([v[i * 4], v[i * 4 + 1], v[i * 4 + 2], 255], i * 4); }
    g.setAttribute("tint", new T.InstancedBufferAttribute(tint, 4, true)); g.setAttribute("lit", new T.InstancedBufferAttribute(lit, 4, true)); mesh.frustumCulled = false; planet.add(mesh); parts.set("trees", [...(parts.get("trees") ?? []), mesh as unknown as T.Mesh]);
  }
  const fires = halos((pack.book.glows as number[][]).map(([x, y, z, k]) => [x, y, z, Math.max(1.2, k) * 1.9])); planet.add(fires); group.add(planet);

  // Воздух вокруг планеты: тонкое сияние по краю.
  const air = new T.Mesh(new T.SphereGeometry(72, 64, 40), new T.ShaderMaterial({ uniforms: light, side: T.BackSide, transparent: true, depthWrite: false, blending: T.AdditiveBlending, vertexShader: "varying vec3 N,V;void main(){vec4 w=modelMatrix*vec4(position,1.);N=normalize(position);V=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}", fragmentShader: "varying vec3 N,V;uniform float space;uniform vec3 sun;void main(){float d=max(0.,-dot(normalize(N),normalize(V)));float a=pow(d,2.6)*3.0*(.55+.45*dot(normalize(N),sun));gl_FragColor=vec4(vec3(.30,.42,.95)*a*space,1.);}" })); group.add(air);

  // ————— кольцо —————
  const ring = new T.Group(), gold = live({ gold: true }), band = new T.Mesh(o.props.mesh("ring", { n: "n", c: "c", m: "m" }), gold), stone = diamond(); stone.scale.setScalar(0.172); stone.position.set(0, 1.20, 0); ring.add(band, stone); ring.scale.setScalar(RING); group.add(ring);
  // Лучи от камня.
  const flare = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShaderMaterial({ uniforms: { ...light, power: { value: 0 } }, transparent: true, depthWrite: false, depthTest: false, blending: T.AdditiveBlending, vertexShader: "varying vec2 U;void main(){U=uv-.5;vec4 c=modelViewMatrix*vec4(0.,0.,0.,1.);c.xy+=position.xy*vec2(length(modelMatrix[0].xyz));gl_Position=projectionMatrix*c;}", fragmentShader: "varying vec2 U;uniform float power,time;void main(){vec2 p=U*2.;float r=length(p),a=time*.12;p=mat2(cos(a),-sin(a),sin(a),cos(a))*p;float s=max(0.,1.-r);float k=exp(-abs(p.x)*46.)*pow(s,3.)+exp(-abs(p.y)*46.)*pow(s,3.);vec2 d=mat2(.7071,-.7071,.7071,.7071)*p;k+=(exp(-abs(d.x)*70.)+exp(-abs(d.y)*70.))*pow(s,5.)*.6;k+=exp(-r*r*70.)*.9+pow(s,4.)*.16;gl_FragColor=vec4(vec3(1.,.96,.90)*k*power*(.8+.2*sin(time*2.3)),1.);}" })); flare.position.set(0, 1.26, 0); flare.renderOrder = 20; flare.frustumCulled = false; flare.scale.setScalar(0.9); ring.add(flare);

  return {
    group, planet, ring, stone, flare, parts, fires, pack,
    /** Кольцо надевается: on 0 — далеко за кадром, 1 — на месте. face — куда смотрит зритель, up — верх кадра. */
    wear(on: number, face: T.Vector3, up: T.Vector3, now: number) {
      const t = now / 1000, k = on * on * (3 - 2 * on), x = new T.Vector3().crossVectors(up, face).normalize(), y = new T.Vector3().crossVectors(face, x).normalize(), m = new T.Matrix4().makeBasis(x, y, face);
      ring.quaternion.setFromRotationMatrix(m).multiply(new T.Quaternion().setFromEuler(new T.Euler(0.30 + (1 - k) * 1.3 + 0.035 * Math.sin(t * 0.5), (1 - k) * 5.2 + 0.30 + 0.10 * Math.sin(t * 0.33), (1 - k) * 0.8 - 0.10)));
      ring.position.copy(face).multiplyScalar((1 - k) * 250).addScaledVector(y, (1 - k) * 170); ring.visible = on > 0.001;
      ((stone.material as T.ShaderMaterial).uniforms.time as T.IUniform).value = t; ((flare.material as T.ShaderMaterial).uniforms.power as T.IUniform).value = Math.max(0, (on - 0.55) / 0.45);
    },
    /** Подробные участки рисуются сами, грубая копия под ними не нужна. */
    show(space: number, detailed: Set<string>) { group.visible = space > 0.001; for (const [name, list] of parts) for (const m of list) m.visible = name === "cap" || name === "trees" ? space > 0.25 : !detailed.has(name); fires.visible = space > 0.2; air.visible = space > 0.05; },
  };
}
