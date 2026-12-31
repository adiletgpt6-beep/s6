/** Обложка — живая фотография салона: первый кадр фильма вместе с картой глубины. Взгляд чуть покачивается, качается подвеска, сквозь лепестки дышит солнце, в луче плывут пылинки, на ключе вспыхивает искра. */
import * as T from "three";
import { fresh, get } from "./fresh";
import { picture } from "./image";

/** Кадр обложки и фильма: доли рисунка в ширину и высоту, наклон луча на одну долю, луч у нижнего края. Те же числа — в scripts/film. */
export const FRAME = { wide: 118, tall: 236, k: 0.006134, low: -0.83 };
/** Сколько пикселей в одной доле: салон закрывает экран и стоит на нижнем крае. То же правило — в styles.css (--px). */
export const fit = (w: number, h: number) => Math.max(w / FRAME.wide, h / FRAME.tall, Math.min(w / 100, h / 205));
/** Перспектива кадра фильма: горизонт живой сцены в миг посадки стоит там же. */
export function lens(w: number, h: number) { const px = fit(w, h), a = (w / 2 / px) * FRAME.k; return { l: -a, r: a, b: FRAME.low, t: FRAME.low + (h / px) * FRAME.k }; }

/** Снимок уже скачан страницей: берём его из памяти браузера. */
async function poster(url: string) {
  const im = new Image(); im.src = url; try { await im.decode(); } catch { im.src = URL.createObjectURL(await get(fresh(url), (a) => a.blob())); await im.decode(); }
  const t = new T.Texture(im); t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = 2; t.needsUpdate = true; return t;
}

export type Photo = Awaited<ReturnType<typeof photo>>;
export async function photo(base: string, signal?: AbortSignal) {
  const [map, relief, bits] = await Promise.all([poster(base + "cover.webp"), picture(base + "relief.webp", signal, 1), picture(base + "charm.webp", signal, 1)]);
  const u = { map: { value: map }, relief: { value: relief }, bits: { value: bits }, look: { value: new T.Vector2() }, view: { value: new T.Vector2(100, 216) }, time: { value: 0 }, life: { value: 0 }, swing: { value: 0 } };
  const scene = new T.Scene(), cam = new T.Camera(), mesh = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({
    uniforms: u, depthTest: false, depthWrite: false,
    vertexShader: "varying vec2 Q;uniform vec2 view;void main(){Q=vec2(position.x*.5*view.x,(position.y*.5+.5)*view.y);gl_Position=vec4(position.xy,0.,1.);}",
    fragmentShader: `precision highp float;varying vec2 Q;uniform sampler2D map,relief,bits;uniform vec2 look;uniform float time,life,swing;
const vec2 SUN=vec2(-27.3,179.6),KEY=vec2(33.5,46.),HOOK=vec2(0.,182.6);const vec4 BOX=vec4(.40,.60,.20,.22);
float h(vec2 p){p=fract(p*vec2(.1031,.1137));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}
vec2 at(vec2 q){return vec2(q.x/118.+.5,q.y/236.);}
// Пылинки: в каждой клетке одна, она бродит и мерцает.
float mote(vec2 q,float size,float k){vec2 g=q/size,i=floor(g),f=fract(g)-.5;float a=h(i+k),b=h(i*1.7+k+4.1);vec2 o=.36*vec2(sin(time*(.17+.21*a)+a*40.),cos(time*(.13+.19*b)+b*50.));float r=mix(.010,.030,b*b),d=length(f-o);
 return (smoothstep(r,r*.15,d)+.22*smoothstep(r*3.2,0.,d))*(.30+.70*pow(.5+.5*sin(time*(.7+a)+b*30.),2.));}
void main(){
 vec2 s=look/vec2(118.,236.),u=at(Q),p=u;
 for(int i=0;i<5;i++)p=u+s*(texture2D(relief,p).r*1.5-.72);
 vec3 c=texture2D(map,p).rgb;
 // Подвеска вырезана отдельно и качается на своём крючке, под ней — тот же снимок без неё.
 vec2 b=(p-BOX.xy)/BOX.zw;if(b.x>0.&&b.x<1.&&b.y>0.&&b.y<1.){vec4 t=texture2D(bits,vec2(.5+b.x*.5,b.y));c=mix(c,t.rgb,t.a);}
 {vec2 q=Q+look*.12-HOOK;float a=swing,x=cos(a),y=sin(a);q=vec2(x*q.x+y*q.y,x*q.y-y*q.x)+HOOK;vec2 r=(at(q)-BOX.xy)/BOX.zw;if(r.x>.01&&r.x<.99&&r.y>0.&&r.y<1.){vec4 t=texture2D(bits,vec2(r.x*.5,r.y));c=mix(c,t.rgb,t.a);}}
 if(life>.001){
  // Солнце за лепестками дышит, светлые пятна медленно ползут по стеклу.
  vec2 e=(Q-SUN)*vec2(1.,.92);float d=length(e),pane=smoothstep(82.,96.,Q.y)*smoothstep(224.,200.,Q.y);
  float spots=n(Q*.050+vec2(time*.11,-time*.07))*.62+n(Q*.14-vec2(time*.09,time*.13))*.38;
  c*=1.+life*pane*(spots-.5)*.42;
  c+=life*vec3(1.,.70,.40)*exp(-d/21.)*(.10+.05*sin(time*.9));
  // Лучи тянутся от солнца в салон.
  float a=atan(e.y,e.x),ray=n(vec2(a*6.,time*.10))*n(vec2(a*15.+3.,-time*.16));
  c+=life*vec3(1.,.78,.52)*ray*ray*smoothstep(3.,26.,d)*exp(-d/62.)*.95;
  float dust=mote(Q,13.,1.)+mote(Q*1.03+5.,21.,9.)*1.2+mote(Q*.97-3.,8.,23.)*.7;
  c+=life*vec3(1.,.86,.62)*dust*(.35+.65*exp(-d/75.));
  // Искра на ключе зовёт повернуть его.
  vec2 k=Q-KEY-look*.10;float g=pow(max(0.,sin(time*1.75)),18.),halo=.5+.5*sin(time*1.75-.5);
  c+=life*vec3(1.,.80,.46)*(exp(-dot(k,k)/90.)*.16*halo+g*(exp(-length(k)*.9)+exp(-abs(k.x)*2.4-abs(k.y)*.24)+exp(-abs(k.y)*2.4-abs(k.x)*.24)));
 }
 gl_FragColor=vec4(c,1.);
}`,
  }));
  mesh.frustumCulled = false; scene.add(mesh);
  let sway = 0; const aim = new T.Vector2(), hand = new T.Vector2(), tilt = new T.Vector2();
  // Взгляд идёт за пальцем или мышью, а на Android — и за наклоном телефона.
  const move = (e: PointerEvent) => hand.set(e.clientX / innerWidth - 0.5, 0.5 - e.clientY / innerHeight);
  let first: [number, number] | null = null;
  const lean = (e: DeviceOrientationEvent) => { if (e.gamma === null || e.beta === null) return; first ??= [e.gamma, e.beta]; const f = (v: number) => Math.max(-1, Math.min(1, v / 22)); tilt.set(f(e.gamma - first[0]), f(e.beta - first[1])); };
  addEventListener("pointermove", move, { passive: true }); addEventListener("deviceorientation", lean);
  return {
    /** Сдвиг взгляда в долях рисунка: по нему же плывёт открытка. */
    look: u.look.value,
    /** living — обложка живёт; иначе за долю секунды успокаивается до первого кадра фильма. */
    draw(r: T.WebGLRenderer, now: number, dt: number, w: number, h: number, living: boolean) {
      const t = now / 1000, px = fit(w, h), k = 1 - Math.exp(-(living ? 0.045 : 0.30) * dt); u.time.value = t % 3600; u.view.value.set(w / px, h / px);
      sway += ((living ? 1 : 0) - sway) * k; u.life.value = sway;
      aim.set(4.2 * Math.sin(t * 0.43) + hand.x * 7 + tilt.x * 8, 2.6 * Math.sin(t * 0.31 + 1) + hand.y * 5 - tilt.y * 6).multiplyScalar(living ? 1 : 0); u.look.value.lerp(aim, k);
      u.swing.value = sway * (0.055 * Math.sin(t * 1.35) + 0.022 * Math.sin(t * 2.3 + 1));
      r.setRenderTarget(null); r.render(scene, cam);
    },
    dispose() { removeEventListener("pointermove", move); removeEventListener("deviceorientation", lean); mesh.geometry.dispose(); mesh.material.dispose(); for (const t of [map, relief, bits]) { t.dispose(); (t.image as ImageBitmap | undefined)?.close?.(); } },
  };
}
