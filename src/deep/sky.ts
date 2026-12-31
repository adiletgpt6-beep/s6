/** Купол неба, звёзды, солнце и луна. */
import * as T from "three";
import { GLSL, light } from "./mood";

export function sky() {
  const dome = new T.Mesh(new T.SphereGeometry(1, 48, 32), new T.ShaderMaterial({
    uniforms: light, side: T.BackSide, depthWrite: false, depthTest: false,
    vertexShader: `varying vec3 D;void main(){D=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`,
    fragmentShader: `varying vec3 D;uniform vec3 moon;${GLSL}
float hash(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
void main(){
 vec3 d=normalize(D);float h=dot(d,up);
 vec3 c=dome(h);
 vec3 deep=mix(vec3(.035,.045,.15),vec3(.10,.07,.25),smoothstep(-.6,.5,dot(d,vec3(.3,.5,.8))));
 c=mix(c,deep,space);
 if(dawn>.01){vec3 q=mat3(viewMatrix)*d;vec2 e=q.xy/max(.05,-q.z)-vec2(-.40,.62);float g=length(e*vec2(1.,.82));c+=dawn*(vec3(1.,.56,.34)*exp(-g*3.1)*.62+vec3(.42,.20,.42)*exp(-g*1.35)*.34);}
 float s=max(0.,dot(d,sun));
 vec3 b=beam/max(.001,max(beam.r,max(beam.g,beam.b)));
 c+=(b*(pow(s,900.)*.9+pow(s,60.)*.16+pow(s,7.)*.13))*(1.-night)*(1.-space);
 // Звёзды: клетки, в каждой своя точка и своё мерцание.
 float dark=max(smoothstep(.45,1.,night)*smoothstep(-.25,.35,h),space);
 if(dark>.01){
  // Два слоя: редкие крупные и мелкая россыпь, гуще вдоль Млечного Пути.
  float band=exp(-pow(dot(d,normalize(vec3(.55,.35,-.75)))*3.2,2.));
  for(int l=0;l<2;l++){
   float big=float(1-l);vec3 q=d*mix(168.,86.,big),i=floor(q),f=fract(q)-.5;float r=hash(i+float(l)*41.),cut=mix(.93-.10*band,.90,big);vec3 o=vec3(hash(i+7.),hash(i+13.),hash(i+29.))-.5;
   float star=smoothstep(mix(.20,.12+.14*fract(r*91.),big),0.,length(f-o*.5))*step(cut,r);
   c+=mix(vec3(.80,.88,1.),vec3(1.,.93,.80),fract(r*37.))*star*dark*(.5+.5*sin(time*(.8+fract(r*53.)*2.4)+r*160.))*mix(.62,1.25,big);
  }
  c+=vec3(.10,.085,.19)*band*dark*(.6+.4*sin(d.x*9.+sin(d.y*13.)*1.7)*sin(d.z*11.+1.3));
 }
 // Полная луна с мягким сиянием.
 float full=smoothstep(.62,1.,night)*(1.-space);
 if(full>.02){
  float a=acos(clamp(dot(d,moon),-1.,1.)),R0=.055;vec3 x=normalize(cross(moon,vec3(1.,.02,.3))),y=cross(x,moon);vec2 u=vec2(dot(d,x),dot(d,y))/R0;
  c+=vec3(.42,.40,.62)*exp(-a*7.)*.34*full+vec3(.95,.85,.70)*exp(-max(0.,a-R0)*30.)*.26*full;
  float disc=smoothstep(R0,R0*.965,a);
  if(disc>0.){
   float sea=0.;for(int j=0;j<5;j++){float t=float(j)*2.4+.6;vec2 e=u-vec2(cos(t),sin(t))*(.22+.10*float(j));sea+=smoothstep(.46-.05*float(j),.05,length(e+.05*sin(u.yx*9.+t)))*.20;}
   float z=sqrt(max(0.,1.-dot(u,u)));vec3 m=mix(vec3(1.,.955,.86),vec3(.80,.76,.78),min(1.,sea))*(.80+.20*z);
   c=mix(c,m,disc*full);
  }
 }
 // Мелкий шум по точкам экрана: без него на плавном небе видны ступени.
 gl_FragColor=vec4(c+(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5)*.008,1.);
}`,
  }));
  dome.frustumCulled = false; dome.renderOrder = -10;
  return dome;
}
