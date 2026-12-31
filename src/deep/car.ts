/** Кабриолет: кузов с парой, колёса, машущая рука, фата, жестянки на лентах, фары. */
import * as T from "three";
import { live } from "./live";
import { GLSL, light } from "./mood";
import type { Pack, Plane } from "./pack";

const PLANES = { n: "n", c: "c", m: "m" };
/** Стекло: почти невидимо спереди, ловит небо под углом. */
export const glass = () => new T.ShaderMaterial({
  uniforms: light, transparent: true, depthWrite: false, side: T.DoubleSide,
  vertexShader: `attribute vec4 n;varying vec3 N,V;void main(){vec4 w=modelMatrix*vec4(position,1.);N=mat3(modelMatrix)*((n.xyz*255.-128.)/127.);V=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader: `varying vec3 N,V;${GLSL}
void main(){vec3 n=normalize(N),v=normalize(V);if(dot(n,v)<0.)n=-n;vec3 r=reflect(-v,n);float f=pow(1.-dot(n,v),3.),h=dot(r,up);vec3 c=dome(h);float s=pow(max(0.,dot(r,sun)),260.)*(1.-night);
 float streak=smoothstep(.02,.0,abs(fract(h*2.3+r.x*.8)-.5)-.09)*.16;gl_FragColor=vec4(c+s,clamp(.03+.30*f*f+streak*.6+s,0.,.85));}`,
  });

export type Car = ReturnType<typeof car>;
export function car(pack: Pack) {
  const group = new T.Group(), body = new T.Group(), beam = { value: 0 }, going = { value: 0 }, shared = { beam_: beam, going };
  const paint = live(), petals = live({ both: true }), shell = new T.Mesh(pack.mesh("car", PLANES), petals), arm = new T.Mesh(pack.mesh("arm", PLANES), paint);
  arm.position.fromArray(pack.shape("arm").pivot as number[]);
  const tins = new T.Mesh(pack.mesh("tins", PLANES), live({ both: true, uniforms: shared, extra: "uniform float going;", sway: "float k=smoothstep(-2.3,-2.8,-p.z),id=floor(p.x*4.+9.);p.y+=k*going*(.05+.045*sin(time*21.+id*2.1)+.03*sin(time*33.+id*5.));p.x+=k*going*.05*sin(time*13.+id*1.7);" }));
  body.add(shell, arm, tins);
  const tyre = pack.mesh("wheel", PLANES), axles = (pack.book.wheels as number[][]).map(([x, y, z, side]) => {
    const axle = new T.Group(), spin = new T.Mesh(tyre, paint); axle.position.set(x, y, z); if (side < 0) axle.rotation.y = Math.PI; axle.add(spin); group.add(axle); return { axle, spin, side, front: z < 0 };
  });
  const pane = new T.Mesh(pack.mesh("glass", { n: "n" }), glass());
  pane.renderOrder = 4; body.add(pane);
  // Фата летит за невестой.
  const [vx, vy, vz] = pack.book.veil as number[], NU = 13, NV = 26, veilG = new T.BufferGeometry(), at: number[] = [], id: number[] = [];
  for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) at.push(i / (NU - 1) - 0.5, j / (NV - 1), 0);
  for (let i = 0; i < NU - 1; i++) for (let j = 0; j < NV - 1; j++) { const a = i * NV + j; id.push(a, a + NV, a + NV + 1, a, a + NV + 1, a + 1); }
  veilG.setAttribute("position", new T.Float32BufferAttribute(at, 3)); veilG.setIndex(id);
  const veil = new T.Mesh(veilG, new T.ShaderMaterial({
    uniforms: { ...light, going }, transparent: true, depthWrite: false, side: T.DoubleSide,
    vertexShader: `uniform float time,going;varying vec3 P,V;varying vec2 U;
vec3 cloth(vec2 u){float t=u.y,g=mix(.25,1.,going);
 float w=.10+.34*sqrt(t)+.10*t,fold=sin(u.x*19.)*.022*(1.-t*.4);
 vec3 p=vec3(u.x*w*2.*(1.-.15*t),0.,0.);
 float len=1.5*t;
 p.z+=mix(.16*sin(t*1.5),len*.96,g)+.02;p.y+=mix(-len*.62,.06-.20*t*t,g)+.10*sin(t*3.1)*g+fold;
 float k=t*t*g;p.y+=k*(.10*sin(time*6.-t*7.+u.x*3.)+.05*sin(time*10.3-t*13.-u.x*5.));p.x+=k*(.10*sin(time*4.4-t*5.)+.05*sin(time*8.1-t*9.+u.x*4.));
 return p;}
void main(){vec2 u=position.xy;U=u;vec4 w=modelMatrix*vec4(cloth(u),1.);P=w.xyz;V=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `varying vec3 P,V;varying vec2 U;${GLSL}
void main(){vec3 n=normalize(cross(dFdx(P),dFdy(P))),v=normalize(V);if(dot(n,v)<0.)n=-n;float d=dot(n,sun),rim=1.-abs(dot(n,v));
 vec3 l=mix(low,top,.4)*.95+beam*seen*(.25+.55*abs(d))+lamp*.8;float hem=smoothstep(.43,.5,abs(U.x))+smoothstep(.955,1.,U.y);
 float lace=hem*(.6+.4*sin(U.y*150.)*sin(U.x*90.));
 float a=mix(.62,.30,U.y)+.42*rim*rim+.3*lace;gl_FragColor=vec4(film(l*vec3(1.,.985,.96)),clamp(a,0.,.92));}`,
  }));
  veil.position.set(vx, vy, vz); veil.renderOrder = 3; veil.frustumCulled = false; body.add(veil);

  // Номера: дата свадьбы.
  const sign = document.createElement("canvas"); sign.width = 256; sign.height = 64; const print = new T.CanvasTexture(sign); print.anisotropy = 4;
  const plateMat = new T.ShaderMaterial({ uniforms: { ...light, map: { value: print } }, vertexShader: `varying vec2 U;void main(){U=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`, fragmentShader: `varying vec2 U;uniform sampler2D map;${GLSL}void main(){vec4 t=texture2D(map,U);gl_FragColor=vec4(film(pow(t.rgb,vec3(2.2))*(low*.8+beam*seen*.35+lamp+.12*night)),1.);}` });
  for (const [x, y, z, back] of Object.values(pack.book.plates as Record<string, number[]>)) { const p = new T.Mesh(new T.PlaneGeometry(0.44, 0.11), plateMat); p.position.set(x, y, z); if (!back) p.rotation.y = Math.PI; body.add(p); }
  group.add(body);

  // Мягкая тень под днищем.
  const spot = pack.book.spot as { w: number; h: number; x: number; y: number; a: Plane }, ao = pack.read(spot.a) as Uint8Array, px = new Uint8Array(spot.w * spot.h * 4);
  for (let i = 0; i < ao.length; i++) px[i * 4 + 3] = 255 - ao[i];
  const dark = new T.DataTexture(px, spot.w, spot.h); dark.magFilter = dark.minFilter = T.LinearFilter; dark.needsUpdate = true;
  const shade = new T.Mesh(new T.PlaneGeometry(spot.x, spot.y).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ map: dark, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
  shade.position.y = 0.025; shade.renderOrder = 1; group.add(shade);

  // Свет фар.
  const cone = new T.ShaderMaterial({ uniforms: { beam_: beam }, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, vertexShader: `varying float d,s;void main(){d=clamp(-position.z/7.,0.,1.);vec4 p=modelViewMatrix*vec4(position,1.);s=abs(dot(normalize(normalMatrix*normal),normalize(-p.xyz)));gl_Position=projectionMatrix*p;}`, fragmentShader: `varying float d,s;uniform float beam_;void main(){float a=beam_*pow(1.-d,2.)*smoothstep(0.,.7,s)*.30;gl_FragColor=vec4(vec3(1.,.87,.6)*a,1.);}` });
  for (const x of [-0.665, 0.665]) { const c = new T.Mesh(new T.ConeGeometry(1.25, 7, 24, 1, true).translate(0, -3.5, 0).rotateX(Math.PI / 2 + 0.07), cone); c.position.set(x, 0.66, -2.05); c.renderOrder = 5; body.add(c); }

  return {
    group, body, shell, beam, going, sign,
    label(text: string, font = "600 44px Forum, Georgia, serif") {
      const g = sign.getContext("2d")!; g.fillStyle = "#fffdf6"; g.fillRect(0, 0, 256, 64); g.strokeStyle = "#0d4a33"; g.lineWidth = 4; g.strokeRect(5, 5, 246, 54); g.fillStyle = "#0d4a33"; g.font = font; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, 128, 35, 226); print.needsUpdate = true;
    },
    /** way — пройденный путь в метрах, steer — поворот руля, speed — 0…1. */
    update(way: number, steer: number, speed: number, now: number) {
      for (const { axle, spin, side, front } of axles) { spin.rotation.x = (-way / 0.345) * side; if (front) axle.rotation.y = (side < 0 ? Math.PI : 0) + steer; }
      going.value += (Math.min(1, speed) - going.value) * 0.06;
      const t = now / 1000, g = going.value;
      body.position.y = 0.006 * Math.sin(t * 17) * g + 0.004 * Math.sin(t * 2.1);
      body.rotation.z = -steer * 0.10 * g + 0.004 * Math.sin(t * 7.3) * g; body.rotation.x = 0.004 * Math.sin(t * 11) * g;
      arm.rotation.z = 0.16 * Math.sin(t * 5.2) - 0.06; arm.rotation.x = 0.05 * Math.sin(t * 2.6);
    },
  };
}
