/** Пухлые облака над дорогой и над всей планетой: четыре модели копиями, свет — от того же солнца. */
import * as T from "three";
import { basis, at, R } from "./globe";
import { GLSL, light } from "./mood";
import type { Pack } from "./pack";

/** Место по дороге, вбок, высота, рост, вид, поворот. Впереди горизонт близко: облака всплывают из-за него и уходят над головой. */
type Spot = [number, number, number, number, number, number];
const ROAD: Spot[] = [
  // Над дворцом и лугом: утро.
  [384, -17, 15, 1.7, 0, 0.3], [380, 15, 18, 1.9, 2, -0.2], [391, 27, 13, 1.3, 1, 0.5], [366, -3, 23, 1.6, 0, 0.1],
  [38, -9, 13, 1.35, 0, 0.2], [45, 10, 17, 1.7, 2, -0.15], [51, -14, 15, 1.5, 1, 0.4], [57, 3, 20.5, 1.3, 3, 0], [62, 12, 12, 1.2, 0, 0.3], [68, -8, 16.5, 1.7, 2, 0.15], [75, 7, 18, 1.5, 0, -0.3], [81, -14, 12.5, 1.2, 1, 0.2], [86, -2, 21, 1.6, 2, 0.1],
  // Над морем.
  [94, 13, 13.5, 1.6, 2, 0.1], [101, -8, 17, 1.6, 0, -0.1], [107, 6, 14.5, 1.2, 1, 0.3], [113, -16, 13, 1.8, 2, 0.1], [118, 10, 19, 1.5, 0, 0.5], [125, -4, 15.5, 1.3, 3, -0.2], [131, 14, 14, 1.6, 2, -0.2],
  // Горы, поля, степь.
  [139, -9, 19, 1.6, 2, 0.2], [148, 8, 16, 1.4, 0, -0.3], [156, -15, 14, 1.7, 1, 0.1], [163, 3, 20, 1.6, 2, 0.4], [172, 12, 14.5, 1.3, 1, 0], [179, -9, 16.5, 1.7, 0, 0.2], [186, 5, 19.5, 1.3, 3, -0.2], [193, 15, 14, 1.7, 2, 0.1], [201, -11, 15.5, 1.6, 0, 0.3], [209, 8, 17.5, 1.5, 1, -0.1], [217, -6, 20, 1.4, 2, 0.1], [225, 13, 14, 1.7, 2, 0.2], [234, -13, 15, 1.7, 0, 0.1], [243, 6, 19, 1.4, 1, -0.4], [254, -8, 17, 1.6, 2, 0.2],
  // Сумерки и ночь: редкие, чтобы небо осталось звёздам, шарам и салюту.
  [266, 15, 14, 1.6, 2, 0.2], [287, -20, 13, 1.7, 0, 0.1], [309, 19, 14, 1.5, 2, -0.1], [327, -15, 15, 1.4, 1, 0.3], [338, 13, 17, 1.5, 2, 0], [356, -20, 15, 1.5, 2, 0.2],
];
/** Бока планеты видны только из космоса. */
const SIDES: Spot[] = Array.from({ length: 34 }, (_, i) => { const q = (n: number) => { const v = Math.sin(i * 127.1 + n * 311.7) * 43758.5453; return v - Math.floor(v); }; return [(i * 402.12) / 17 + q(1) * 16, (i % 2 ? 1 : -1) * (31 + q(2) * 38), 9 + q(3) * 6, 1.3 + q(4) * 1.1, Math.floor(q(5) * 4), q(6) * 6]; });

export function clouds(pack: Pack) {
  const group = new T.Group(), list = [...ROAD, ...SIDES], m4 = new T.Matrix4(), q = new T.Quaternion(), p = new T.Vector3(), k = new T.Vector3();
  const skin = new T.ShaderMaterial({
    uniforms: { ...light },
    vertexShader: `
attribute vec4 n,m;varying vec3 N,W;varying float A,Y;uniform float time,space;
void main(){
 float id=float(gl_InstanceID)*1.7+instanceMatrix[3].x;vec3 q=(n.xyz*255.-128.)/127.,p=position;
 // Облако дышит и чуть плывёт вбок.
 p*=1.+.022*sin(time*.45+id+p.x*.9);p.x+=.5*sin(time*.05+id);
 vec4 w=instanceMatrix*vec4(p,1.);
 // Из космоса облака ложатся ниже, чтобы кольцо прошло над ними.
 float r=length(w.xyz);w.xyz*=(${R}.+(r-${R}.)*mix(1.,.60,space))/r;
 W=w.xyz;N=mat3(instanceMatrix)*q;A=m.a;Y=clamp(position.y/2.4,0.,1.);gl_Position=projectionMatrix*viewMatrix*w;
}`,
    fragmentShader: `
varying vec3 N,W;varying float A,Y;uniform vec3 moon;
${GLSL}
void main(){
 vec3 n=normalize(N),o=normalize(W),v=cameraPosition-W;float D=length(v),d=dot(n,sun),h=dot(n,o);v/=D;
 // Краски берём прямо из неба этого часа: днём белые с голубой тенью, на закате золотые, ночью сиреневые.
 float dusk=smoothstep(.55,.12,dot(sun,o)),dark=smoothstep(.2,.95,night);
 vec3 shade=mix(mix(v1,v2,.66-.34*dark),vec3(1.),mix(.42,.16,dusk)*(1.-dark)),bright=mix(mix(v3,vec3(1.),mix(.90,.42,dusk)),mix(v2,v3,.35)*1.06,dark);
 // Ночью облако подсвечено луной: серебристый верх и светлый край рядом с ней.
 float by=smoothstep(.45,1.,dot(-v,moon))*dark*(1.-space);shade=mix(shade,vec3(.29,.27,.56),dark*.55);bright=mix(bright,vec3(.60,.57,.88),dark*(.35+.35*by));
 float side=smoothstep(-.25,.35,dot(o,sun));shade=mix(shade,mix(vec3(.34,.41,.74),mix(vec3(.24,.28,.55),vec3(.62,.66,.86),side),dawn),space);bright=mix(bright,mix(vec3(.93,.95,1.),mix(vec3(.50,.52,.80),mix(vec3(1.,.80,.66),vec3(1.,.985,.96),smoothstep(.0,.6,dot(o,sun))),side),dawn),space);
 float lit=mix(smoothstep(-.72,.50,d*.60+h*.46),smoothstep(-.45,.75,d),space)*mix(.45,1.,A);
 vec3 c=mix(shade*mix(.90,1.,A),bright,lit);
 float rim=pow(1.-max(0.,dot(n,v)),3.);c+=bright*rim*mix(.10,.26,dusk)*smoothstep(-.4,.9,dot(-v,sun))*(1.-.6*dark)+vec3(.66,.64,.80)*pow(rim,.7)*by*.75;
 // Даль и низ тают в небе.
 vec3 s=dome(dot(-v,up)+.05);c=mix(c,s,clamp(.0062*D-.06,0.,.42)*(1.-space));c=mix(c,s,.30*smoothstep(.30,0.,Y)*(1.-space));
 c=min(c,vec3(1.));
 gl_FragColor=vec4(c,1.);
}`,
  });
  const kinds = [0, 1, 2, 3].map((i) => {
    const mine = list.map((s, j) => ({ s, side: j >= ROAD.length })).filter((e) => e.s[4] === i), mesh = new T.InstancedMesh(pack.mesh("cloud" + i, { n: "n", m: "m" }), skin, mine.length), near = mine.filter((e) => !e.side).length;
    mine.forEach(({ s: [s, x, h, size, , turn] }, j) => { at(s, x, h, p); basis(s, x, turn, m4); q.setFromRotationMatrix(m4); m4.compose(p, q, k.set(size, size * 0.86, size)); mesh.setMatrixAt(j, m4); }); mesh.frustumCulled = false; group.add(mesh); return { mesh, near, all: mine.length };
  });
  return { group, update(space: number) { for (const c of kinds) c.mesh.count = space > 0.1 ? c.all : c.near; } };
}
