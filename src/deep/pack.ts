/** Читает public/deep/*.bin, собранные scripts/planet/pack.py. */
import * as T from "three";
import { decode, type Data, type Plane } from "./decode";
import { claim, fresh } from "./fresh";
export type { Plane } from "./decode";
export type Shape = { lo: number[]; size: number[]; p: Plane; i: Plane; [plane: string]: Plane | number[] };
export type Pack = { book: Record<string, unknown>; read(plane: Plane): Data; shape(name: string): Shape; mesh(name: string, planes?: Record<string, string>): T.BufferGeometry };

type Answer = { id: number; book?: Record<string, unknown>; planes?: Map<number, Data>; error?: string };
let worker: Worker | null | undefined, next = 0; const waiting = new Map<number, { ok: (a: Answer) => void; bad: (e: Error) => void }>();
/** Рабочий поток один на все файлы; если браузер его не даёт, распаковываем на месте. */
function helper() {
  if (worker !== undefined) return worker;
  try { worker = new Worker(new URL("./unpack.worker.ts", import.meta.url), { type: "module" }); worker.onmessage = (e: MessageEvent<Answer>) => { const w = waiting.get(e.data.id); waiting.delete(e.data.id); if (e.data.error) w?.bad(new Error(e.data.error)); else w?.ok(e.data); }; worker.onerror = () => { worker = null; for (const w of waiting.values()) w.bad(new Error("worker")); waiting.clear(); }; } catch { worker = null; }
  return worker;
}
async function open(url: string, signal?: AbortSignal) {
  const w = helper(), file = await claim(url)?.catch(() => undefined); if (!w) return decode(url, signal, file);
  try { const id = next++, full = new URL(url, location.href).href, a = await new Promise<Answer>((ok, bad) => { waiting.set(id, { ok, bad }); w.postMessage({ id, url: full, file }); }); return { book: a.book!, planes: a.planes! }; } catch (e) { if (worker) throw e; return decode(url, signal, file); }
}
export async function unpack(url: string, signal?: AbortSignal): Promise<Pack> {
  const { book, planes } = await open(fresh(url), signal); signal?.throwIfAborted();
  const read: Pack["read"] = (p) => planes.get(p[1])!;
  const shape = (name: string) => { const s = book[name] as Shape | undefined; if (!s) throw new Error("нет части " + name); return s; };
  return {
    book, read, shape,
    /** Точки лежат в 16 битах: lo + p · size. */
    mesh(name, wanted = {}) {
      const s = shape(name), g = new T.BufferGeometry(), p = read(s.p) as Uint16Array, n = s.p[2], out = new Float32Array(n * 3), i = read(s.i) as Uint32Array;
      for (let v = 0; v < n * 3; v++) out[v] = (p[v] / 65535) * s.size[v % 3] + s.lo[v % 3];
      g.setAttribute("position", new T.BufferAttribute(out, 3));
      g.setIndex(new T.BufferAttribute(n < 65536 ? new Uint16Array(i) : i, 1));
      for (const [key, as] of Object.entries(wanted)) { const q = s[key] as Plane | undefined; if (q) g.setAttribute(as, new T.BufferAttribute(read(q), q[3], true)); }
      const lo = new T.Vector3().fromArray(s.lo), hi = lo.clone().add(new T.Vector3().fromArray(s.size));
      g.boundingBox = new T.Box3(lo, hi); g.boundingSphere = g.boundingBox.getBoundingSphere(new T.Sphere());
      return g;
    },
  };
}
