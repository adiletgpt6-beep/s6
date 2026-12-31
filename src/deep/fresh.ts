declare const __DEEP__: string;
/** К файлам сцены добавляется отпечаток папки public/deep: после обновления сайта старая модель из кеша не смешается с новой картой света. */
export const fresh = (url: string) => `${url}?v=${__DEEP__}`;
const rest = (ms: number) => new Promise((ok) => setTimeout(ok, ms));
/** Мобильная сеть теряет отдельные запросы. Из-за одного файла гость не должен лишиться объёмной версии: пробуем трижды. */
export async function get<T>(url: string, read: (answer: Response) => Promise<T>, signal?: AbortSignal): Promise<T> {
  for (let i = 0; ; i++) {
    try { const answer = await fetch(url, { signal }); if (!answer.ok) throw new Error(`${url}: ${answer.status}`); return await read(answer); } catch (e) { if (i > 1 || signal?.aborted) throw e; }
    await rest(500 * 3 ** i); signal?.throwIfAborted();
  }
}
