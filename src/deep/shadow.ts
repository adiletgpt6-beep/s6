/** Тень машины: силуэт снимается со стороны солнца и ложится на землю и стены. */
import * as T from "three";
import { light } from "./mood";
import { ground } from "./planet";

export function shadow(car: T.Object3D, size = 256) {
  const target = new T.WebGLRenderTarget(size, size, { depthBuffer: true, generateMipmaps: false }), eye = new T.OrthographicCamera(-3.4, 3.4, 3.4, -3.4, 0.1, 40), black = new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: "void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}", fragmentShader: "void main(){gl_FragColor=vec4(1.);}" }), scene = new T.Scene(), was = new T.Vector3(9), dir = new T.Vector3(), toCar = new T.Matrix4(), bias = new T.Matrix4().makeScale(0.5, 0.5, 1), at = new T.Vector3(), up = new T.Vector3();
  ground.mask.value = target.texture;
  return {
    /** Силуэт переснимается, только когда солнце заметно сместилось относительно машины. */
    cast(r: T.WebGLRenderer, dark: number) {
      ground.dark.value = dark; if (dark < 0.01) return; at.setFromMatrixPosition(car.matrixWorld); up.copy(at).normalize(); dir.copy(light.sun.value);
      eye.position.copy(at).addScaledVector(up, 0.7).addScaledVector(dir, 12); eye.up.copy(up); eye.lookAt(at.x + up.x * 0.7, at.y + up.y * 0.7, at.z + up.z * 0.7); eye.updateMatrixWorld();
      // Камера стоит в 12 м перед машиной: всё, что дальше её середины, — в тени.
      ground.car.value.multiplyMatrices(bias, eye.projectionMatrix).multiply(eye.matrixWorldInverse); { const e = ground.car.value.elements, w = eye.matrixWorldInverse.elements; e[2] = -w[2]; e[6] = -w[6]; e[10] = -w[10]; e[14] = -w[14] - 11.4; }
      const local = dir.clone().applyMatrix4(toCar.copy(car.matrixWorld).invert().setPosition(0, 0, 0)); if (local.distanceToSquared(was) < 0.0002) return; was.copy(local);
      const parent = car.parent, clear = r.getClearColor(new T.Color()).clone(), alpha = r.getClearAlpha(); scene.add(car); scene.overrideMaterial = black;
      const hide: T.Object3D[] = []; car.traverse((o) => { const m = (o as T.Mesh).material as T.Material | undefined; if (o.visible && m?.transparent) { o.visible = false; hide.push(o); } });
      r.setRenderTarget(target); r.setClearColor(0x000000, 1); r.clear(); r.render(scene, eye); r.setRenderTarget(null); r.setClearColor(clear, alpha); hide.forEach((o) => { o.visible = true; }); scene.overrideMaterial = null; parent?.add(car);
    },
    /** Видеопамять пришла пустой: силуэт нужно снять заново. */
    again() { was.setScalar(9); },
    dispose() { target.dispose(); black.dispose(); },
  };
}
