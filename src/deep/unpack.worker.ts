/** Распаковка моделей в стороне от главного потока: прокрутка не вздрагивает, когда приходит новый участок. */
import { decode } from "./decode";
self.onmessage = async (e: MessageEvent<{ id: number; url: string; file?: Blob }>) => {
  const { id, url, file } = e.data, post = self.postMessage.bind(self) as (m: unknown, t?: Transferable[]) => void;
  try { const { book, planes } = await decode(url, undefined, file), move = [...planes.values()].map((a) => a.buffer as ArrayBuffer); post({ id, book, planes }, move); } catch (err) { post({ id, error: String(err) }); }
};
