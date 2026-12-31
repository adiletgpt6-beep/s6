declare const __DEEP__: string;
/** К файлам сцены добавляется отпечаток папки public/deep: после обновления сайта старая модель из кеша не смешается с новой картой света. */
export const fresh = (url: string) => `${url}?v=${__DEEP__}`;
const rest = (ms: number) => new Promise((ok) => setTimeout(ok, ms));
/** Дорога впереди: файлы ждут в памяти телефона, пока гость до них доедет. */
const ahead = new Map<string, Promise<Blob>>(), taken = new Set<string>();
/** Тихо скачивает файлы по порядку, в две полосы; то, что сцена уже попросила сама, пропускает. */
export async function stock(urls: string[], signal?: AbortSignal) {
  const queue = [...urls], lane = async () => {
    for (let url = queue.shift(); url; url = queue.shift()) {
      if (signal?.aborted) return; if (taken.has(url) || ahead.has(url)) continue; const at = url;
      const file = fetch(at, { signal, priority: "low" } as RequestInit).then((a) => { if (!a.ok) throw new Error(`${at}: ${a.status}`); return a.blob(); }); ahead.set(at, file); await file.catch(() => { if (ahead.get(at) === file) ahead.delete(at); });
    }
  };
  await Promise.all([lane(), lane()]);
}
/** Забирает заранее скачанный файл; дальше он живёт только в видеопамяти. */
export function claim(url: string) { taken.add(url); const file = ahead.get(url); ahead.delete(url); return file; }
/** Мобильная сеть теряет отдельные запросы. Из-за одного файла гость не должен лишиться объёмной версии: пробуем трижды. */
export async function get<T>(url: string, read: (answer: Response) => Promise<T>, signal?: AbortSignal): Promise<T> {
  const own = claim(url); if (own) try { return await read(new Response(await own)); } catch { signal?.throwIfAborted(); }
  for (let i = 0; ; i++) {
    try { const answer = await fetch(url, { signal }); if (!answer.ok) throw new Error(`${url}: ${answer.status}`); return await read(answer); } catch (e) { if (i > 1 || signal?.aborted) throw e; }
    await rest(500 * 3 ** i); signal?.throwIfAborted();
  }
}
