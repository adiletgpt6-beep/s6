/** Картинки для видеокарты: разворачиваются заранее, чтобы прокрутка не вздрагивала. */
import * as T from "three";
import { fresh } from "./fresh";

let tested: Promise<boolean> | undefined;
/** Старые Safari молча пропускают настройку «перевернуть»: проверяем на картинке из двух точек. */
const flips = () => tested ??= (async () => {
  try {
    const c = document.createElement("canvas"); c.width = 1; c.height = 2; const g = c.getContext("2d", { willReadFrequently: true })!; g.fillStyle = "#f00"; g.fillRect(0, 0, 1, 1); g.fillStyle = "#00f"; g.fillRect(0, 1, 1, 1);
    const blob = await new Promise<Blob | null>((ok) => c.toBlob(ok)); if (!blob) return false;
    const m = await createImageBitmap(blob, { imageOrientation: "flipY", premultiplyAlpha: "none", colorSpaceConversion: "none" }); g.clearRect(0, 0, 1, 2); g.drawImage(m, 0, 0); m.close(); return g.getImageData(0, 0, 1, 1).data[2] > 200;
  } catch { return false; }
})();
export async function picture(url: string, signal?: AbortSignal, sharp = 6) {
  const answer = await fetch(fresh(url), { signal }); if (!answer.ok) throw new Error(url + ": " + answer.status); const blob = await answer.blob(); let t: T.Texture;
  if (await flips()) { t = new T.Texture(await createImageBitmap(blob, { imageOrientation: "flipY", premultiplyAlpha: "none", colorSpaceConversion: "none" }) as unknown as HTMLImageElement); t.flipY = false; }
  else { const im = new Image(), src = URL.createObjectURL(blob); im.src = src; try { await im.decode(); } finally { URL.revokeObjectURL(src); } t = new T.Texture(im); }
  t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = sharp; t.needsUpdate = true; return t;
}
/** Точки картинки: для узоров, которые складываются в слои. */
export async function pixels(url: string, signal?: AbortSignal) {
  const answer = await fetch(fresh(url), { signal }); if (!answer.ok) throw new Error(url + ": " + answer.status); const blob = await answer.blob(), im = new Image(), src = URL.createObjectURL(blob); im.src = src;
  try { await im.decode(); } finally { URL.revokeObjectURL(src); }
  const c = document.createElement("canvas"); c.width = im.naturalWidth; c.height = im.naturalHeight; const g = c.getContext("2d", { willReadFrequently: true })!; g.drawImage(im, 0, 0); return g.getImageData(0, 0, c.width, c.height);
}
