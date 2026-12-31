/** Планета: участки приходят по дороге, каждый со своей землёй, постройками, садом и водой. */
import * as T from "three";
import { basis, R } from "./globe";
import { glass } from "./car";
import { fog, live } from "./live";
import { GLSL, light, MOODS } from "./mood";
import { unpack, type Pack, type Plane } from "./pack";
import way from "./way.json";

const pick = (a: number[], s: number) => { const v = ((s % 402.1239) + 402.1239) % 402.1239, i = v | 0; return a[i] + ((a[i + 1] ?? a[0]) - a[i]) * (v - i); };
/** Ось дороги: сдвиг, высота, поворот носа. */
export const road = { x: (s: number) => pick(way.x, s), z: (s: number) => pick(way.z, s), turn: (s: number) => -Math.atan((pick(way.x, s + 0.6) - pick(way.x, s - 0.6)) / 1.2), slope: (s: number) => Math.atan((pick(way.z, s + 0.8) - pick(way.z, s - 0.8)) / 1.6) };

/** Тень машины и дымка: общие для земли и построек. */
export const ground = { car: { value: new T.Matrix4() }, mask: { value: null as T.Texture | null }, dark: { value: 0 }, fog };
const HAZE = `
uniform float fog;
vec3 haze(vec3 c,vec3 w){
 vec3 q=w-cameraPosition;float d=length(q);
 float a=(1.-exp(-max(0.,d-9.)*.0125))*.72*fog;
 return mix(c,dome(dot(q/d,up)+.06),a);
}`;
const SHADE = `
uniform mat4 car;uniform sampler2D mask;uniform float dark;
vec3 shade(vec3 c,vec3 w){
 vec3 p=(car*vec4(w,1.)).xyz;
 if(dark<.01||abs(p.x)>.5||abs(p.y)>.5||p.z<0.)return c;
 float a=0.;vec2 u=p.xy+.5;
 for(int i=0;i<8;i++){float t=float(i)*2.399;a+=texture2D(mask,u+vec2(cos(t),sin(t))*.0055*sqrt(float(i)+.5)).r;}
 vec2 e=smoothstep(.5,.42,abs(p.xy));
 return c*mix(vec3(1.),vec3(.50,.55,.68),a/8.*dark*e.x*e.y);
}`;

export type Sector = { name: string; from: number; to: number; group: T.Group; pack: Pack; parts: Record<string, T.Group>; garden: Bed[] };
/** Грядка: одна порода на куске дороги; издали — лёгкая модель, мелочь за горизонтом не рисуется. */
type Bed = { mesh: T.InstancedMesh; near: T.BufferGeometry; far: T.BufferGeometry | null; small: boolean; tree: boolean };
const SMALL = /^(tuft|steppe|daisy|poppy|corn|pink|tulip|tulipy|rose|peony)$/, TREE = /^(cherry|linden|birch|cypress|poplar|apple|pomegranate|fir)/;
type Kind = { n: number; lo: number[]; size: number[]; top: number; p: Plane; k: Plane; q: Plane; y: Plane; x: Plane; t: Plane; v: Plane };

const hue = (h: string) => { const n = parseInt(h.slice(1), 16); return new T.Vector3((n >> 16) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255); };
const picture = async (url: string, signal?: AbortSignal, repeat = false) => {
  const answer = await fetch(url, { signal }); if (!answer.ok) throw new Error(url + ": " + answer.status);
  const t = new T.Texture(await createImageBitmap(await answer.blob(), { imageOrientation: "flipY", premultiplyAlpha: "none", colorSpaceConversion: "none" }) as unknown as HTMLImageElement);
  t.flipY = false; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = 6;
  if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping;
  t.needsUpdate = true; return t;
};

/** Лента слоёв 512×512 превращается в массив текстур: узор повторяется без швов. */
const stack = async (url: string, signal?: AbortSignal) => {
  const answer = await fetch(url, { signal }); if (!answer.ok) throw new Error(url + ": " + answer.status);
  const im = await createImageBitmap(await answer.blob(), { premultiplyAlpha: "none", colorSpaceConversion: "none" }), n = im.width, k = im.height / n, c = document.createElement("canvas"); c.width = n; c.height = im.height;
  const g = c.getContext("2d", { willReadFrequently: true })!; g.drawImage(im, 0, 0); im.close();
  const t = new T.DataArrayTexture(new Uint8Array(g.getImageData(0, 0, n, n * k).data.buffer), n, n, k);
  t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = 6; t.needsUpdate = true; return t;
};

export type Planet = Awaited<ReturnType<typeof planet>>;
export async function planet(o: { base: string; half: boolean; plenty: number; signal?: AbortSignal }) {
  const [flora, detail, tiles] = await Promise.all([unpack(o.base + "flora.bin", o.signal), picture(o.base + "detail.webp", o.signal, true), stack(o.base + (o.half ? "tiles-m.webp" : "tiles.webp"), o.signal)]);
  const models = new Map<string, T.BufferGeometry>();
  const model = (kind: string) => { let g = models.get(kind); if (!g) models.set(kind, (g = flora.mesh(kind, { n: "n", c: "c", m: "m" }))); return g; };
  // Ветер: лист дрожит, крона качается; сила лежит в четвёртом байте цвета.
  const leaf = live({ copies: true, both: true, keep: true, sway: "float k_=c.a;vec3 o=(modelMatrix*instanceMatrix*vec4(0.,0.,0.,1.)).xyz;float t=time*1.5+dot(o,vec3(.7,.3,.9));p.x+=k_*(.045*sin(t+p.y*1.4)+.018*sin(t*3.7+p.z*9.+p.y*5.));p.z+=k_*(.04*cos(t*.83+p.y*1.2)+.018*sin(t*4.3+p.x*9.));" });
  const group = new T.Group(), sectors: Sector[] = [], palette = { value: ["#d99aa0", "#a9b98f", "#3f5f8f", "#17573f", "#e8cfa6"].map(hue) }, pane = glass();

  function groundOf(map: T.Texture) {
    const m = new T.ShaderMaterial({
      uniforms: { ...light, ...ground, map: { value: map }, detail: { value: detail }, len: { value: 1 } },
      vertexShader: `attribute vec2 t;attribute float d;varying vec2 U;varying vec3 W;varying float D;void main(){U=t;D=(d-.5)*80.;vec4 w=modelMatrix*vec4(position,1.);W=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
      fragmentShader: `varying vec2 U;varying vec3 W;varying float D;uniform sampler2D map,detail;uniform float len;${GLSL}${HAZE}${SHADE}
void main(){vec3 c=texture2D(map,U).rgb;float s=U.y*len,road=smoothstep(2.34,2.16,abs(D));
 float pave=texture2D(detail,vec2(D,s)/1.9).r*2.,green=texture2D(detail,vec2(D,s)/1.25).g*2.,sand=texture2D(detail,vec2(D,s)/1.7).b*2.;
 float leafy=smoothstep(-.02,.09,c.g-max(c.r,c.b)*.985+.02);
 float k=mix(mix(sand,green,leafy),pave,road);
 c*=mix(1.,k,mix(.5,.8,leafy)*(1.-road)+.42*road);
 gl_FragColor=vec4(haze(shade(c,W),W),1.);}`,
    });
    return m;
  }
  const solidOf = (map: T.Texture) => new T.ShaderMaterial({
    uniforms: { ...light, ...ground, map: { value: map }, tiles: { value: tiles }, palette }, side: T.DoubleSide,
    vertexShader: `attribute vec2 t;attribute vec3 e;varying vec2 U;varying vec3 W,E;void main(){U=t;E=vec3((e.xy-.5)*96.,e.z*65535.);vec4 w=modelMatrix*vec4(position,1.);W=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `precision highp sampler2DArray;varying vec2 U;varying vec3 W,E;uniform sampler2D map;uniform sampler2DArray tiles;uniform vec3 palette[5];${GLSL}${HAZE}${SHADE}
void main(){vec3 c=texture2D(map,U).rgb;float q=floor(E.z+.5);vec3 t=texture(tiles,vec3(E.xy,max(0.,q-1.))).rgb;
 // Слои до шестого — рельеф кладки, дальше — краска мозаики.
 c*=q<.5?vec3(1.):q<1.5?mix(vec3(1.),t*2.,.42):q<7.5?mix(vec3(1.),t*2.,.60):q<90.?t*1.09:palette[int(clamp(q-101.,0.,4.))]*1.06;
 gl_FragColor=vec4(haze(shade(c,W),W),1.);}`,
  });
  const farOf = new T.ShaderMaterial({
    uniforms: { ...light, ...ground, detail: { value: detail } },
    vertexShader: `attribute vec3 c;varying vec3 C,W;void main(){C=c;vec4 w=modelMatrix*vec4(position,1.);W=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
    fragmentShader: `varying vec3 C,W;uniform sampler2D detail;${GLSL}${HAZE}void main(){float k=texture2D(detail,W.xz*.31+W.y*.17).b;gl_FragColor=vec4(haze(C*mix(1.,k*2.,.35),W),1.);}`,
  });
  const waterOf = () => new T.ShaderMaterial({
    uniforms: { ...light, ...ground }, transparent: true,
    vertexShader: `attribute vec2 w,f;varying vec2 K,F;varying vec3 W;void main(){K=w;F=vec2((f.x-.5)*120.,f.y*120.);vec4 q=modelMatrix*vec4(position,1.);W=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}`,
    fragmentShader: `varying vec2 K,F;varying vec3 W;${GLSL}${HAZE}
float wave(vec2 p){float t=time;return sin(p.x*1.7+t*.9)*.5+sin(p.y*2.3-t*1.1+p.x*.7)*.5+sin(p.x*4.1-p.y*3.3+t*1.7)*.32+sin(p.y*6.7+p.x*2.9-t*2.3)*.2+sin(p.x*11.-t*3.1+p.y*7.)*.11+sin(p.y*17.+t*3.9-p.x*5.)*.07;}
void main(){
 vec2 p=F;float e=.04;float h0=wave(p);vec2 g=vec2(wave(p+vec2(e,0.))-h0,wave(p+vec2(0.,e))-h0)/e;
 vec3 u=normalize(W),b=normalize(cross(u,vec3(0.,W.z,-W.y))),a=cross(b,u);
 vec3 v=normalize(cameraPosition-W);float near=1./(1.+length(cameraPosition-W)*.05);
 vec3 n=normalize(u-(b*g.x+a*g.y)*.085*near);
 vec3 r=reflect(-v,n);float f=.03+.97*pow(1.-max(0.,dot(n,v)),4.);
 vec3 deep=mix(vec3(.02,.16,.24),vec3(.01,.02,.07),night),flat_=mix(vec3(.16,.62,.62),vec3(.04,.09,.2),night);
 vec3 c=mix(flat_,deep,smoothstep(.0,.9,K.x));
 c=film(c*(top*.7+low*.35+beam*seen*max(0.,dot(sun,u))*.8+lamp*.5));
 vec3 s=dome(dot(r,up)*.9+.04);
 c=mix(c,s,f*.9);
 float glint=pow(max(0.,dot(r,sun)),mix(300.,120.,night));c+=beam*seen/max(.4,max(beam.r,beam.b))*glint*mix(1.4,.8,night);
 // Пена у берега.
 float foam=smoothstep(.16,.02,K.x+.05*sin(time*1.3+F.y*3.)+.03*sin(F.x*7.+time))*step(.5,1.-K.y);
 c=mix(c,vec3(1.)*mix(1.,.4,night),foam*.75);
 float alpha=mix(.86,.97,f)*smoothstep(-.02,.10,K.x+K.y);
 gl_FragColor=vec4(haze(c,W),alpha);}`,
  });

  /** Загружает участок и возвращает его, когда всё готово к показу. */
  async function load(name: string): Promise<Sector> {
    const mood = MOODS.find((m) => m.name === name)!, tail = o.half ? "-m.webp" : ".webp";
    const [pack, g, s] = await Promise.all([unpack(o.base + name + ".bin", o.signal), picture(o.base + name + "-g" + tail, o.signal), picture(o.base + name + "-s" + tail, o.signal).catch(() => null)]);
    const box = new T.Group(); box.name = name;
    const gm = groundOf(g); gm.uniforms.len.value = mood.to - mood.from;
    const earth = new T.Mesh(pack.mesh("ground", { t: "t", d: "d" }), gm); earth.renderOrder = 0; box.add(earth);
    for (const k of [0, 1]) if (pack.book["far" + k]) box.add(new T.Mesh(pack.mesh("far" + k, { c: "c" }), farOf));
    const parts: Record<string, T.Group> = {};
    if (s) {
      const skin = solidOf(s), solid = new T.Mesh(pack.mesh("solid", { t: "t", e: "e" }), skin); solid.name = "solid"; box.add(solid);
      // Подвижные части вращаются вокруг своей оси.
      for (const key of Object.keys(pack.book).filter((k) => /^part\d+$/.test(k))) {
        const e = pack.book[key] as { pivot: number[]; name: string }, m = new T.Mesh(pack.mesh(key, { t: "t", e: "e" }), skin), g = new T.Group(); g.position.fromArray(e.pivot); m.position.copy(g.position).negate(); g.add(m); box.add(g); parts[e.name] = g;
      }
    }
    if (pack.book.live) box.add(new T.Mesh(pack.mesh("live", { n: "n", c: "c", m: "m" }), live()));
    if (pack.book.glass) { const w = new T.Mesh(pack.mesh("glass", { n: "n" }), pane); w.renderOrder = 4; box.add(w); }
    (pack.book.water as { level: number }[]).forEach((_, i) => { const w = new T.Mesh(pack.mesh("water" + i, { w: "w", a: "f" }), waterOf()); w.renderOrder = 1; w.name = "water"; box.add(w); });
    // Сад.
    const garden: Bed[] = [];
    const m4 = new T.Matrix4(), q0 = new T.Quaternion(), q1 = new T.Quaternion(), at = new T.Vector3(), size = new T.Vector3(), rot = new T.Matrix4();
    for (const [kind, k] of Object.entries(pack.book.plants as Record<string, Kind>)) {
      const share = /tuft|steppe|daisy|poppy|corn|pink|tulip|lavender/.test(kind) ? o.plenty : 1, kept = [...Array(k.n).keys()].filter((i) => ((i * 0.618) % 1) < share), p = pack.read(k.p), sc = pack.read(k.k), q = pack.read(k.q), y = pack.read(k.y), x = pack.read(k.x), t = pack.read(k.t), v = pack.read(k.v), pieces = kept.length < 5 ? 1 : 3;
      // Сад разбит на куски вдоль дороги: то, что осталось за спиной, не рисуется.
      for (let piece = 0; piece < pieces; piece++) {
      const all = kept.filter((i) => Math.min(pieces - 1, Math.floor((y[i] / 65536) * pieces)) === piece), n = all.length; if (!n) continue;
      const mesh = new T.InstancedMesh(model(kind), leaf, n), tint = new Uint8Array(n * 4), lit = new Uint8Array(n * 4);
      all.forEach((i, to) => {
        at.set((p[i * 3] / 65535) * k.size[0] + k.lo[0], (p[i * 3 + 1] / 65535) * k.size[1] + k.lo[1], (p[i * 3 + 2] / 65535) * k.size[2] + k.lo[2]);
        basis(mood.from + (y[i] / 65535) * (mood.to - mood.from), (x[i] / 65535 - 0.5) * 60, 0, rot); q0.setFromRotationMatrix(rot);
        q1.set((q[i * 4] - 128) / 127, (q[i * 4 + 2] - 128) / 127, -(q[i * 4 + 1] - 128) / 127, (q[i * 4 + 3] - 128) / 127).normalize();
        size.setScalar((sc[i] / 255) * k.top); mesh.setMatrixAt(to, m4.compose(at, q0.multiply(q1), size));
        for (let c = 0; c < 3; c++) { tint[to * 4 + c] = t[i * 3 + c]; lit[to * 4 + c] = v[i * 4 + 1 + c]; } tint[to * 4 + 3] = v[i * 4];
      });
      const a = new T.InstancedBufferAttribute(tint, 4, true), b = new T.InstancedBufferAttribute(lit, 4, true), dress = (g: T.BufferGeometry) => { const own = g.clone(); own.setAttribute("tint", a); own.setAttribute("lit", b); return own; };
      mesh.geometry = dress(model(kind)); mesh.computeBoundingSphere(); box.add(mesh);
      garden.push({ mesh, near: mesh.geometry, far: flora.book[kind + "~"] ? dress(model(kind + "~")) : null, small: SMALL.test(kind), tree: TREE.test(kind) });
      }
    }
    group.add(box);
    const sector: Sector = { name, from: mood.from, to: mood.to, group: box, pack, parts, garden };
    sectors.push(sector); return sector;
  }
  /** Каждый кадр: что далеко — проще, чего не видно за изгибом планеты — нет. */
  const spot = new T.Vector3();
  function trim(eye: T.Vector3, horizon = 27, detail = 1) {
    for (const s of sectors) if (s.group.visible) for (const b of s.garden) {
      const ball = b.mesh.boundingSphere!, d = spot.copy(ball.center).sub(eye).length() - ball.radius * 0.55;
      b.mesh.visible = !b.small || d < horizon;
      if (b.far) { const g = d > (b.tree ? 17 : 9) * detail ? b.far : b.near; if (b.mesh.geometry !== g) b.mesh.geometry = g; }
    }
  }
  const colours = (list: string[]) => { palette.value = list.map(hue); };
  return { group, load, sectors, model, leaf, trim, colours };
}
void R;
