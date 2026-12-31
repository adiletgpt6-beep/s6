/** Киноплёнка поверх живой сцены: яркие места светятся, от солнца тянутся лучи, тени чуть холоднее, света теплее, края кадра темнее. */
import * as T from "three";

const VERT = "varying vec2 U;void main(){U=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}", HEAD = "precision highp float;varying vec2 U;uniform sampler2D map;uniform vec2 px;";
export type Cinema = ReturnType<typeof cinema>;
export function cinema() {
  const scene = new T.Scene(), cam = new T.Camera(), quad = new T.Mesh(new T.PlaneGeometry(2, 2)); quad.frustumCulled = false; scene.add(quad);
  const pass = (fragmentShader: string, more: Record<string, T.IUniform> = {}, add = false) => new T.ShaderMaterial({ vertexShader: VERT, fragmentShader: HEAD + fragmentShader, uniforms: { map: { value: null }, px: { value: new T.Vector2() }, ...more }, depthTest: false, depthWrite: false, transparent: add, blending: add ? T.CustomBlending : T.NoBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor });
  // Светится то, что ярче бумаги; дальше четыре уменьшенные копии складываются в мягкий ореол.
  const pick = pass("void main(){vec3 c=.25*(texture2D(map,U+px*vec2(-1.,-1.)).rgb+texture2D(map,U+px*vec2(1.,-1.)).rgb+texture2D(map,U+px*vec2(-1.,1.)).rgb+texture2D(map,U+px).rgb);float m=max(c.r,max(c.g,c.b)),l=dot(c,vec3(.3,.59,.11));gl_FragColor=vec4(c*smoothstep(.70,1.,m*.55+l*.5),1.);}");
  const down = pass("void main(){vec3 c=texture2D(map,U).rgb*4.+texture2D(map,U+px*vec2(-1.,-1.)).rgb+texture2D(map,U+px*vec2(1.,-1.)).rgb+texture2D(map,U+px*vec2(-1.,1.)).rgb+texture2D(map,U+px).rgb;gl_FragColor=vec4(c*.125,1.);}");
  const up = pass("uniform float k;void main(){vec3 c=texture2D(map,U+px*vec2(-2.,0.)).rgb+texture2D(map,U+px*vec2(2.,0.)).rgb+texture2D(map,U+px*vec2(0.,2.)).rgb+texture2D(map,U+px*vec2(0.,-2.)).rgb+2.*(texture2D(map,U+px*vec2(-1.,1.)).rgb+texture2D(map,U+px).rgb+texture2D(map,U+px*vec2(1.,-1.)).rgb+texture2D(map,U-px).rgb);gl_FragColor=vec4(c*k/12.,1.);}", { k: { value: 1 } }, true);
  // Лучи: светлые места растягиваются от солнца.
  const rays = pass("uniform vec2 sun;void main(){vec2 d=(sun-U)/14.;vec3 c=vec3(0.);float w=1.,s=0.;vec2 p=U;for(int i=0;i<14;i++){c+=texture2D(map,p).rgb*w;s+=w;w*=.90;p+=d*.86;}gl_FragColor=vec4(c/s,1.);}", { sun: { value: new T.Vector2() } });
  const last = pass(`uniform sampler2D glow,beam;uniform vec2 sun;uniform float power,shine,night,wide;
void main(){
 vec3 c=texture2D(map,U).rgb,b=texture2D(glow,U).rgb;
 vec3 g=b*mix(vec3(.24,.205,.17),vec3(.62,.54,.46),night);
 if(shine>.001){float d=length((U-sun)*vec2(wide,1.));vec3 y=texture2D(beam,U).rgb;g+=y*y*vec3(1.,.82,.56)*shine*(.05+.40*exp(-d*2.1));g+=vec3(1.,.80,.52)*shine*(.10*exp(-d*3.));}
 vec3 q=1.-(1.-c)*(1.-min(g,vec3(1.)));
 float l=dot(q,vec3(.3,.59,.11));
 q=mix(q,q*q*(3.-2.*q),.16);
 q+=vec3(.014,.002,-.016)*smoothstep(.45,.95,l)+vec3(-.007,-.001,.012)*smoothstep(.5,.05,l);
 l=dot(q,vec3(.3,.59,.11));q=mix(vec3(l),q,1.075);
 vec2 e=(U-.5)*vec2(.92,1.);q*=1.-.20*smoothstep(.34,.86,length(e)*1.22);
 gl_FragColor=vec4(mix(c,q,power),1.);
}`, { glow: { value: null }, beam: { value: null }, sun: { value: new T.Vector2() }, power: { value: 1 }, shine: { value: 0 }, night: { value: 0 }, wide: { value: 0.46 } });
  const plain = { depthBuffer: false, generateMipmaps: false }; let main: T.WebGLRenderTarget | null = null, steps: T.WebGLRenderTarget[] = [], beam: T.WebGLRenderTarget | null = null, W = 0, H = 0;
  const free = () => { main?.dispose(); beam?.dispose(); steps.forEach((s) => s.dispose()); main = beam = null; steps = []; W = 0; };
  function size(w: number, h: number) {
    if (w === W && h === H) return; free(); W = w; H = h; main = new T.WebGLRenderTarget(w, h, { samples: 4, depthBuffer: true, resolveDepthBuffer: false, generateMipmaps: false });
    for (const k of [4, 8, 16, 32]) steps.push(new T.WebGLRenderTarget(Math.max(2, Math.round(w / k)), Math.max(2, Math.round(h / k)), plain)); beam = new T.WebGLRenderTarget(steps[1].width, steps[1].height, plain);
  }
  function draw(r: T.WebGLRenderer, m: T.ShaderMaterial, from: T.WebGLRenderTarget, to: T.WebGLRenderTarget | null) { m.uniforms.map.value = from.texture; m.uniforms.px.value.set(1 / from.width, 1 / from.height); quad.material = m; r.setRenderTarget(to); r.render(scene, cam); }
  return {
    /** sun — солнце на экране (0…1), shine — насколько оно в кадре, power — сила обработки: во вспышке её нет, чтобы цвет совпал с фильмом. */
    render(r: T.WebGLRenderer, world: T.Scene, eye: T.Camera, w: number, h: number, o: { sun: T.Vector2; shine: number; power: number; night: number }, to: T.WebGLRenderTarget | null = null) {
      size(w, h); r.setRenderTarget(main); r.clear(); r.render(world, eye);
      draw(r, pick, main!, steps[0]); for (let i = 1; i < 4; i++) draw(r, down, steps[i - 1], steps[i]);
      const lit = o.shine > 0.001 && o.power > 0.01; if (lit) { rays.uniforms.sun.value.copy(o.sun); draw(r, rays, steps[1], beam); }
      for (let i = 3; i > 0; i--) { up.uniforms.k.value = [0, 0.62, 0.80, 0.95][i]; draw(r, up, steps[i], steps[i - 1]); }
      const u = last.uniforms; u.glow.value = steps[0].texture; u.beam.value = beam!.texture; u.sun.value.copy(o.sun); u.shine.value = lit ? o.shine : 0; u.power.value = o.power; u.night.value = o.night; u.wide.value = w / h; draw(r, last, main!, to);
    },
    free, dispose() { free(); quad.geometry.dispose(); for (const m of [pick, down, up, rays, last]) m.dispose(); },
  };
}
