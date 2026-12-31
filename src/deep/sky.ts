/** Купол неба, звёзды, солнце и луна. */
import * as T from "three";
import { GLSL, light } from "./mood";

export function sky() {
  const dome = new T.Mesh(new T.SphereGeometry(1, 48, 32), new T.ShaderMaterial({
    uniforms: light, side: T.BackSide, depthWrite: false, depthTest: false,
    vertexShader: `varying vec3 D;void main(){D=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`,
    fragmentShader: `varying vec3 D;${GLSL}
float hash(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
void main(){
 vec3 d=normalize(D);float h=dot(d,up);
 vec3 c=dome(h);
 vec3 deep=mix(vec3(.035,.045,.15),vec3(.10,.07,.25),smoothstep(-.6,.5,dot(d,vec3(.3,.5,.8))));
 c=mix(c,deep,space);
 float s=max(0.,dot(d,sun));
 vec3 b=beam/max(.001,max(beam.r,max(beam.g,beam.b)));
 c+=(b*(pow(s,900.)*.9+pow(s,60.)*.16+pow(s,7.)*.13))*(1.-night)*(1.-space);
 // Звёзды: клетки, в каждой своя точка и своё мерцание.
 float dark=max(smoothstep(.45,1.,night)*smoothstep(-.25,.35,h),space);
 if(dark>.01){
  vec3 q=d*92.,i=floor(q),f=fract(q)-.5;float r=hash(i);vec3 o=vec3(hash(i+7.),hash(i+13.),hash(i+29.))-.5;
  float star=smoothstep(.13+.1*r,0.,length(f-o*.55))*step(.86,r);
  c+=vec3(1.,.95,.85)*star*dark*(.45+.55*sin(time*(1.+r*3.)+r*60.))*(r*8.-6.6);
  float band=exp(-pow(dot(d,normalize(vec3(.55,.35,-.75)))*3.4,2.));
  c+=vec3(.16,.13,.27)*band*dark*(.55+.45*hash(floor(d*260.)))*.55;
 }
 gl_FragColor=vec4(c+(hash(d*911.)-.5)*.006,1.);
}`,
  }));
  dome.frustumCulled = false; dome.renderOrder = -10;
  return dome;
}
