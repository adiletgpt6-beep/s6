/** Живой свет: машина, люди, цветы, шары, буквы. Один шейдер, свойства материала лежат в вершинах. */
import * as T from "three";
import { GLSL, light } from "./mood";

export const fog = { value: 1 };
export type LiveOptions = { sway?: string; copies?: boolean; both?: boolean; keep?: boolean; clear?: boolean; uniforms?: Record<string, T.IUniform>; tint?: boolean; extra?: string; end?: string };
/**
 * n — нормаль и мягкость, c — цвет, m — металл, гладкость, свечение, затенение.
 * sway — GLSL, который двигает точку p (в своей системе); copies — копии с собственным цветом и светом.
 */
export function live(o: LiveOptions = {}) {
  return new T.ShaderMaterial({
    uniforms: { ...light, fog, ...o.uniforms }, side: o.both ? T.DoubleSide : T.FrontSide, transparent: !!o.clear, depthWrite: !o.clear,
    vertexShader: `
attribute vec4 n,c,m;${o.copies ? "attribute vec4 tint,lit;varying vec4 L;" : ""}
varying vec3 N,V,C,W;varying vec4 M;varying float S${o.tint ? ",G" : ""};uniform float time;${o.extra ?? ""}
void main(){
 vec3 p=position;vec3 q=(n.xyz*255.-128.)/127.;
 ${o.sway ?? ""}
 mat4 world=modelMatrix${o.copies ? "*instanceMatrix" : ""};
 vec4 w=world*vec4(p,1.);W=w.xyz;N=mat3(world)*q;V=cameraPosition-w.xyz;C=c.rgb;M=m;S=n.w;
 ${o.copies ? "C*=sqrt(tint.rgb*tint.rgb*4.);L=vec4(lit.rgb*lit.rgb*2.,tint.a);" : ""}${o.tint ? "G=c.a;" : ""}
 gl_Position=projectionMatrix*viewMatrix*w;
}`,
    fragmentShader: `
varying vec3 N,V,C,W;varying vec4 M;varying float S${o.tint ? ",G" : ""};${o.copies ? "varying vec4 L;uniform float fog;" : ""}${o.extra ?? ""}
${GLSL}
vec3 around(vec3 r,float blur){
 float h=dot(r,up);
 vec3 s=unfilm(dome(h*.92+.02));
 // Насыщенное небо в отражении красит хром в синий: оставляем половину цвета.
 s=mix(vec3(dot(s,vec3(.3,.6,.1))*1.06),s,.42);
 vec3 g=soil*.7+beam*seen*.16*vec3(.95,.82,.6)+lamp*.25;
 // Край земли в отражении: тонкая тёмная полоса, без неё хром похож на пластик.
 float edge=mix(.035,.5,blur);
 vec3 e=mix(g,s,smoothstep(-.12-edge,-.12+edge,h));
 e*=1.-.42*(1.-blur)*smoothstep(.16,0.,abs(h+.05));
 e+=beam*seen*pow(max(0.,dot(r,sun)),mix(420.,9.,blur))*mix(9.,.55,blur);
 // Ночью лампы бегут бликами по кузову.
 e+=lamp*pow(max(0.,h*.5+.5),5.)*.9;
 return e;
}
void main(){
 vec3 n=normalize(N),v=normalize(V);${o.both && !o.keep ? "if(!gl_FrontFacing)n=-n;" : ""}
 vec3 base=pow(C,vec3(2.2));float ao=M.a,h=dot(n,up),d=dot(n,sun);
 // Снизу подсвечивает освещённая солнцем дорога.
 vec3 bounce=soil*.75+beam*seen*max(0.,dot(sun,up))*vec3(.34,.29,.2);
 vec3 sky=mix(bounce,mix(low,top,smoothstep(0.,1.,h*.5+.35)),smoothstep(-.8,.6,h));
 float soft=mix(max(0.,d),max(0.,(d+.45)/1.45),S*.75);
 ${o.copies ? "float seen=L.a;" : ""}
 vec3 l=sky*ao+beam*seen*soft*mix(1.,ao,.55)+lamp*(.35+.65*max(0.,h*.5+.5))*ao;
 ${o.copies ? "l+=L.rgb*(.55+.45*h)*mix(1.,ao,.7);" : ""}
 // Мягкое просвечивание кожи, лепестков и ткани.
 l+=beam*seen*S*.16*max(0.,-d)*vec3(1.,.72,.55)*ao;
 vec3 c=base*l*(1.+.25*S*(1.-ao)*vec3(1.,.4,.3));
 vec3 r=reflect(-v,n);float blur=1.-M.g,f=pow(1.-max(0.,dot(n,v)),5.);
 vec3 e=around(r,blur)*mix(.45,1.,ao);
 c+=e*(.035+.75*f*M.g)*M.g*(1.-M.r);
 c=mix(c,e*mix(vec3(1.),base*1.25,.82)*(1.+.2*f),M.r);
 c+=base*M.b*(.8+2.2*night)+flash*base*(.4+.6*max(0.,h));
 ${o.end ?? ""}
 c=film(c);
 ${o.copies ? "{vec3 q=W-cameraPosition;float d=length(q);c=mix(c,dome(dot(q/d,up)+.06),(1.-exp(-max(0.,d-9.)*.0125))*.72*fog);}" : ""}
 gl_FragColor=vec4(c,1.);
}`,
  });
}
