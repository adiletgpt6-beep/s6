/** Облако, сквозь которое камера поднимается к планете: внутри него подробная дорога сменяется всей планетой. */
import * as T from "three";
import { light } from "./mood";

export function mist() {
  const u = { much: { value: 0 }, rise: { value: 0 }, wide: { value: 0.46 } };
  const mesh = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({
    uniforms: { ...u, time: light.time, lamp: light.lamp }, transparent: true, depthTest: false, depthWrite: false,
    vertexShader: "varying vec2 U;void main(){U=position.xy;gl_Position=vec4(position.xy,0.,1.);}",
    fragmentShader: `varying vec2 U;uniform float much,rise,wide,time;uniform vec3 lamp;
float h(vec2 p){p=fract(p*vec2(.1031,.1137));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}
float puff(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*n(p);p=p*2.03+vec2(7.1,3.7);a*=.5;}return s;}
void main(){
 vec2 p=vec2(U.x*wide,U.y)*1.25;
 // Клубы уходят вниз и мельчают: видно, что камера летит вверх.
 vec2 q=p*(.55+1.5*rise)+vec2(.13*sin(time*.2),rise*1.6);float a=puff(q*2.1+4.),b=puff(q*4.3+rise*1.4+11.);
 float d=a*.72+b*.36,k=smoothstep(1.02-much*1.12,1.30-much*1.12,d+.10*(1.-dot(U,U)*.5));
 vec3 c=mix(vec3(.34,.32,.60),vec3(.86,.85,.98),smoothstep(.30,.78,a*.6+b*.5+U.y*.10));c+=lamp*.35*smoothstep(.4,-1.,U.y)*(1.-rise);
 gl_FragColor=vec4(c,k*smoothstep(0.,.05,much));
}`,
  }));
  mesh.frustumCulled = false; mesh.renderOrder = 30; mesh.visible = false;
  return { mesh, /** much — густота 0…1, rise — путь сквозь облако 0…1. */ set(much: number, rise: number, wide: number) { mesh.visible = much > 0.005; u.much.value = much; u.rise.value = rise; u.wide.value = wide; } };
}
