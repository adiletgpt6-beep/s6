/** Ала-Тоо: снежный хребет за юртами. Стоит далеко за изгибом планеты, поднимается при въезде в Кыргызстан и уходит за горизонт на выезде. */
import * as T from "three";
import { basis, heading } from "./globe";
import { GLSL, light } from "./mood";
import { spot } from "./story";

/** Вершина: азимут от дороги (вправо), дальность, высота над подножием, ширина, поворот рёбер. */
const TOPS: [number, number, number, number, number][] = [
  [-58, 118, 30, 44, 0.4], [-40, 128, 37, 46, 1.3], [-24, 122, 33, 38, 2.2], [-9, 134, 42, 46, 0.2], [6, 126, 36, 36, 1.7], [19, 136, 46, 48, 2.9], [33, 124, 43, 42, 0.8], [47, 134, 51, 52, 2.0], [63, 122, 39, 42, 1.1], [80, 130, 45, 50, 0.5], [98, 122, 35, 44, 2.4],
  [-48, 96, 17, 27, 0.9], [-31, 92, 14, 25, 2.6], [-15, 98, 18, 28, 1.5], [1, 94, 13, 23, 0.3], [13, 99, 19, 28, 2.1], [27, 94, 16, 25, 1.0], [40, 99, 21, 30, 2.8], [55, 94, 17, 27, 0.6], [72, 98, 20, 30, 1.9], [90, 94, 16, 28, 2.5],
];
const A0 = -76, A1 = 112, R0 = 66, R1 = 140, FOOT = -34;

const hash = (x: number, y: number) => { const v = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return v - Math.floor(v); };
const noise = (x: number, y: number) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return (hash(i, j) * (1 - a) + hash(i + 1, j) * a) * (1 - b) + (hash(i, j + 1) * (1 - a) + hash(i + 1, j + 1) * a) * b; };
/** Гребни: острые хребты вместо мягких волн. */
const ridges = (x: number, y: number) => { let s = 0, k = 0.5, f = 1; for (let o = 0; o < 4; o++) { const n = 1 - Math.abs(2 * noise(x * f + o * 17.3, y * f - o * 9.1) - 1); s += k * n * n; k *= 0.5; f *= 2.13; } return s; };

const AT = TOPS.map(([a, r, top, wide, turn]) => { const q = (a * Math.PI) / 180; return [Math.sin(q) * r, Math.cos(q) * r, top, wide, turn]; });
function height(x: number, z: number) {
  let h = 0, soft = 0;
  for (const [ax, az, top, wide, turn] of AT) {
    const dx = x - ax, dz = z - az, d = Math.sqrt(dx * dx + dz * dz); if (d > wide * 1.27 || top * (1 - d / (wide * 1.27)) < soft) continue;
    const t = Math.atan2(dz, dx), star = 1 + 0.17 * Math.cos(4 * t + turn) + 0.10 * Math.cos(7 * t + turn * 2.3), k = Math.max(0, 1 - d / (wide * star)), c = top * (k * 0.62 + k * k * 0.38);
    if (c > h) { soft = h; h = c; } else soft = Math.max(soft, c);
  }
  h += 0.18 * soft; const rough = ridges(x * 0.055, z * 0.055);
  return h * (0.80 + 0.36 * rough) + rough * 2.6 * Math.min(1, h / 9);
}

export function peaks(fine: boolean) {
  const n = fine ? 300 : 190, m = fine ? 62 : 40, p = new Float32Array((n + 1) * (m + 1) * 3), ix = new Uint32Array(n * m * 6);
  for (let i = 0, o = 0; i <= n; i++) for (let j = 0; j <= m; j++) {
    const a = ((A0 + ((A1 - A0) * i) / n) * Math.PI) / 180, r = R0 + (R1 - R0) * Math.pow(j / m, 0.9), x = Math.sin(a) * r, z = Math.cos(a) * r, q = i * (m + 1) + j;
    // Края хребта сходят на нет, чтобы стена не обрывалась.
    const u = i / n, side = Math.min(1, u / 0.12, (1 - u) / 0.12); p[q * 3] = x; p[q * 3 + 1] = FOOT + height(x, z) * side * side * (3 - 2 * side); p[q * 3 + 2] = -z;
    if (i < n && j < m) { ix.set([q, q + m + 1, q + 1, q + 1, q + m + 1, q + m + 2], o); o += 6; }
  }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.BufferAttribute(p, 3)); g.setIndex(new T.BufferAttribute(ix, 1)); g.computeVertexNormals();
  const side = { value: new T.Vector3() }, veil = { value: 1 };
  const mesh = new T.Mesh(g, new T.ShaderMaterial({
    uniforms: { ...light, side, veil }, side: T.DoubleSide,
    // Хребет рисуется сразу за небом: всё, что стоит на планете, окажется перед ним.
    vertexShader: `varying vec3 N,W,P;void main(){P=position;N=mat3(modelMatrix)*normal;vec4 w=modelMatrix*vec4(position,1.);W=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;gl_Position.z=gl_Position.w*(.9992+.0007*clamp(length(position.xz)/${R1}.,0.,1.));}`,
    fragmentShader: `varying vec3 N,W,P;uniform vec3 side;uniform float veil;${GLSL}
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);}
void main(){
 vec3 n=normalize(N),q=normalize(W-cameraPosition);float tall=P.y+${-FOOT}.,flat_=dot(n,up);
 float a=noise(P.xz*.42)*.6+noise(P.xz*1.3+P.y)*.4;
 // Снег лежит выше и гуще на пологих склонах, скалы проступают на крутых, внизу луга.
 float b=noise(P.xz*.9+P.y*.35),snow=smoothstep(19.,23.5,tall+(a-.5)*10.+(flat_-.60)*34.+(b-.5)*5.),grass=smoothstep(19.,11.,tall+(a-.5)*8.-(flat_-.7)*10.);
 vec3 rock=mix(vec3(.105,.10,.135),vec3(.27,.23,.225),a*.6+b*.4),c=mix(rock,mix(vec3(.055,.135,.045),vec3(.15,.25,.06),a),grass);
 c=mix(c,vec3(.88,.92,.98),snow);
 float d=dot(n,side),lit=smoothstep(.02,.60,d);
 vec3 s=film(c*(beam*lit*1.25+top*(.40+.30*flat_)+low*.12+vec3(.01,.02,.05)));
 // Воздух между нами и горами: у подножия хребет тает в небе.
 float h=dot(q,up);vec3 air=dome(h+.02);
 s=mix(s,air,mix(.70,.08,smoothstep(-.24,.02,h))*veil);
 gl_FragColor=vec4(s,1.);
}`,
  }));
  mesh.renderOrder = -9; mesh.frustumCulled = false; mesh.visible = false;
  const M = new T.Matrix4(), at = new T.Vector3(), up = new T.Vector3(), clamp = (v: number) => Math.min(1, Math.max(0, v)), ease = (v: number) => { const t = clamp(v); return t * t * (3 - 2 * t); };
  return {
    mesh,
    /** s — место машины; space — камера уходит в космос. */
    update(s: number, eye: T.Vector3, space: number) {
      const k = ease((s - 104) / 24) * (1 - ease((s - 158) / 16)); mesh.visible = k > 0.01 && space < 0.01; if (!mesh.visible) return;
      basis(s, 0, 0, M); mesh.quaternion.setFromRotationMatrix(M); spot(s, 0, 0, at); up.copy(at).normalize();
      // Хребет держится почти на месте относительно едущей камеры: так ведут себя настоящие далёкие горы.
      const drift = (s - 143) * 0.35; mesh.position.copy(eye).addScaledVector(up, -26 * (1 - k)).add(at.set(0, 0, drift).applyQuaternion(mesh.quaternion)); heading(s, 112, 33, side.value); veil.value = 1;
    },
  };
}
