/** Читает public/deep/*.bin, собранные scripts/planet/pack.py. */
import * as T from "three";
export type Plane = [kind: "u8" | "u16" | "index", at: number, n: number, k: number];
export type Shape = { lo: number[]; size: number[]; p: Plane; i: Plane; [plane: string]: Plane | number[] };
export type Pack = { book: Record<string, unknown>; read(plane: Plane): Uint8Array | Uint16Array | Uint32Array; shape(name: string): Shape; mesh(name: string, planes?: Record<string, string>): T.BufferGeometry };

export async function unpack(url: string, signal?: AbortSignal): Promise<Pack> {
  const answer = await fetch(url, { signal });
  if (!answer.ok) throw new Error(url + ": " + answer.status);
  let data = await answer.arrayBuffer();
  const start = new Uint8Array(data, 0, 2);
  if (start[0] === 0x1f && start[1] === 0x8b) data = await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  const length = new DataView(data).getUint32(0, true), book = JSON.parse(new TextDecoder().decode(new Uint8Array(data, 4, length))), bytes = new Uint8Array(data, 4 + length);
  // Числа лежат разностями по байтам: так они сжимаются гораздо лучше.
  const read: Pack["read"] = ([kind, at, n, k]) => {
    const all = n * k;
    if (kind === "u8") {
      const out = new Uint8Array(all);
      for (let c = 0, from = at; c < k; c++) for (let i = 0, v = 0; i < n; i++) out[i * k + c] = v = (v + bytes[from++]) & 255;
      return out;
    }
    if (kind === "u16") {
      const out = new Uint16Array(all);
      for (let c = 0, from = at; c < k; c++) for (let i = 0, v = 0; i < n; i++, from++) out[i * k + c] = v = (v + bytes[from] + (bytes[from + all] << 8)) & 65535;
      return out;
    }
    const out = new Uint32Array(n);
    for (let i = 0, v = 0; i < n; i++) {
      const z = bytes[at + i] | (bytes[at + n + i] << 8) | (bytes[at + 2 * n + i] << 16) | (bytes[at + 3 * n + i] << 24);
      out[i] = v += (z >>> 1) ^ -(z & 1);
    }
    return out;
  };
  const shape = (name: string) => { const s = book[name] as Shape | undefined; if (!s) throw new Error("нет части " + name); return s; };
  return {
    book, read, shape,
    /** Точки остаются в 16 битах; масштаб и место хранит матрица position-атрибута в шейдере: lo + p * size. */
    mesh(name, planes = {}) {
      const s = shape(name), g = new T.BufferGeometry(), p = read(s.p) as Uint16Array, n = s.p[2], out = new Float32Array(n * 3), i = read(s.i) as Uint32Array;
      for (let v = 0; v < n * 3; v++) out[v] = (p[v] / 65535) * s.size[v % 3] + s.lo[v % 3];
      g.setAttribute("position", new T.BufferAttribute(out, 3));
      g.setIndex(new T.BufferAttribute(n < 65536 ? new Uint16Array(i) : i, 1));
      for (const [key, as] of Object.entries(planes)) { const q = s[key] as Plane | undefined; if (q) { const d = read(q); g.setAttribute(as, new T.BufferAttribute(d, q[3], true)); } }
      const lo = new T.Vector3().fromArray(s.lo), hi = lo.clone().add(new T.Vector3().fromArray(s.size));
      g.boundingBox = new T.Box3(lo, hi); g.boundingSphere = g.boundingBox.getBoundingSphere(new T.Sphere());
      return g;
    },
  };
}
