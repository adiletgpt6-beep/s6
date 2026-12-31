/**
 * Подключение к общей клиентской админке Sakinah: постоянный ID карточки сайта из кабинета владельца.
 * Это не код клиента: шесть цифр сюда не вписывать.
 * "s6" — сам шаблон. В копии впишите ID её карточки. Пустая строка — демо: ответы никуда не отправляются.
 */
export const INVITATION_SITE_ID: string = "s6";
export const INVITATION_ADMIN_ENDPOINT = "https://priglasitelnuiadmin.vercel.app/api/invitation";

/** Из какого шаблона сделан сайт. В копиях не менять: по этой строке видно, что копия сделана из S6. */
export const TEMPLATE_SOURCE = { siteId: "s6", origin: "https://sakinah-s6.vercel.app" } as const;

/** Адрес сайта. По нему мессенджеры берут картинку для ссылки. В копии впишите её домен. */
export const SITE_URL = "https://sakinah-s6.vercel.app";
