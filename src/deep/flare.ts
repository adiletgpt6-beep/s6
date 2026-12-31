/** Золотая вспышка: ею кончается фильм, из неё проступает живая сцена. Свет отступает к солнцу, лучи гаснут последними. */
import * as T from "three";
import { light } from "./mood";

/** Тот же цвет у последнего кадра фильма (scripts/film/grade.py) и у #flash в styles.css. */
const TONE = "vec3(1.,.958,.868)";
export function flare() {
  const u = { k: { value: 0 }, wide: { value: 0.46 }, at: { value: new T.Vector2(-0.3, 0.42) }, time: light.time };
  const mesh = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({
    uniforms: u, transparent: true, depthTest: false, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcColorFactor,
    vertexShader: "varying vec2 U;void main(){U=position.xy;gl_Position=vec4(position.xy,0.,1.);}",
    fragmentShader: `varying vec2 U;uniform float k,wide,time;uniform vec2 at;
float h(float p){return fract(sin(p*91.7)*4373.1);}float n(float p){float i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(h(i),h(i+1.),f);}
void main(){
 vec2 p=(U-at)*vec2(wide,1.);float d=length(p),a=atan(p.y,p.x),r=n(a*7.+time*.4)*n(a*17.-time*.7+40.);
 float s=smoothstep(0.,1.,k*3.1-d*1.05);
 s=max(s,k*(1.-k)*1.9*r*exp(-d*.9))+k*(1.-k)*.55*exp(-d*2.2);
 gl_FragColor=vec4(${TONE}*min(1.,s),1.);
}`,
  }));
  mesh.frustumCulled = false; mesh.renderOrder = 40; mesh.visible = false;
  return { mesh, /** k: 1 — экран залит светом, 0 — вспышки нет. */ set(k: number, wide: number) { mesh.visible = k > 0.003; u.k.value = k; u.wide.value = wide; } };
}
