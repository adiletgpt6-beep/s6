export type Plane = [kind: "u8" | "u16" | "index", at: number, n: number, k: number];
export type Data = Uint8Array | Uint16Array | Uint32Array;
const isPlane = (v: unknown): v is Plane => Array.isArray(v) && v.length === 4 && (v[0] === "u8" || v[0] === "u16" || v[0] === "index");

/** Скачивает файл и раскладывает по массивам. Числа лежат разностями по байтам: так они сжимаются гораздо лучше. */
export async function decode(url: string, signal?: AbortSignal): Promise<{ book: Record<string, unknown>; planes: Map<number, Data> }> {
  const answer = await fetch(url, { signal }); if (!answer.ok) throw new Error(url + ": " + answer.status);
  let data = await answer.arrayBuffer(); const start = new Uint8Array(data, 0, 2);
  if (start[0] === 0x1f && start[1] === 0x8b) data = await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  const length = new DataView(data).getUint32(0, true), book = JSON.parse(new TextDecoder().decode(new Uint8Array(data, 4, length))) as Record<string, unknown>, bytes = new Uint8Array(data, 4 + length), planes = new Map<number, Data>();
  const read = ([kind, at, n, k]: Plane): Data => {
    const all = n * k;
    if (kind === "u8") { const out = new Uint8Array(all); for (let c = 0, from = at; c < k; c++) for (let i = 0, v = 0; i < n; i++) out[i * k + c] = v = (v + bytes[from++]) & 255; return out; }
    if (kind === "u16") { const out = new Uint16Array(all); for (let c = 0, from = at; c < k; c++) for (let i = 0, v = 0; i < n; i++, from++) out[i * k + c] = v = (v + bytes[from] + (bytes[from + all] << 8)) & 65535; return out; }
    const out = new Uint32Array(n); for (let i = 0, v = 0; i < n; i++) { const z = bytes[at + i] | (bytes[at + n + i] << 8) | (bytes[at + 2 * n + i] << 16) | (bytes[at + 3 * n + i] << 24); out[i] = v += (z >>> 1) ^ -(z & 1); } return out;
  };
  const walk = (v: unknown): void => { if (isPlane(v)) { if (!planes.has(v[1])) planes.set(v[1], read(v)); } else if (Array.isArray(v)) { if (typeof v[0] === "object") v.forEach(walk); } else if (v && typeof v === "object") Object.values(v).forEach(walk); };
  walk(book); return { book, planes };
}
