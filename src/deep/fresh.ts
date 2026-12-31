declare const __DEEP__: string;
/** К файлам сцены добавляется отпечаток папки public/deep: после обновления сайта старая модель из кеша не смешается с новой картой света. */
export const fresh = (url: string) => `${url}?v=${__DEEP__}`;
