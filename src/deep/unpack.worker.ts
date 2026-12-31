/** Распаковка моделей в стороне от главного потока: прокрутка не вздрагивает, когда приходит новый участок. */
import { decode } from "./decode";
self.onmessage = async (e: MessageEvent<{ id: number; url: string }>) => {
  const { id, url } = e.data, post = self.postMessage.bind(self) as (m: unknown, t?: Transferable[]) => void;
  try { const { book, planes } = await decode(url), move = [...planes.values()].map((a) => a.buffer as ArrayBuffer); post({ id, book, planes }, move); } catch (err) { post({ id, error: String(err) }); }
};
