/** Все данные свадьбы. Пары и место — примерные, до брифа реальной пары. */
export const LANGS = ["ky", "ru", "kk", "uz", "tr", "en"] as const;
export type Lang = (typeof LANGS)[number];
export const LANG_NAMES: Record<Lang, string> = {
  ky: "Кыргызча", ru: "Русский", kk: "Қазақша", uz: "O‘zbekcha", tr: "Türkçe", en: "English",
};
export const isLang = (v: unknown): v is Lang => LANGS.includes(v as Lang);
export const latin = (l: Lang) => l === "uz" || l === "tr" || l === "en";

export const wedding = {
  /** В образце у каждого языка своя пара; у настоящей пары во всех строках одни имена: ky, ru, kk — кириллицей, uz, tr, en — латиницей. */
  names: {
    ky: ["Нурлан", "Айдай"], ru: ["Максим", "София"], kk: ["Алихан", "Аружан"],
    uz: ["Sardor", "Malika"], tr: ["Emre", "Defne"], en: ["Oliver", "Grace"],
  } as Record<Lang, [string, string]>,
  /** Местное время мероприятия вместе со смещением часового пояса. */
  date: "2027-06-12T17:00:00+06:00",
  offsetHours: 6,
  hours: 6,
  venue: "Ала-Тоо",
  venueLatin: "Ala-Too",
  map: "https://2gis.kg/bishkek/firm/70000001021696566",
  /** Пять пунктов программы: по одному на каждый из первых пяти миров дороги. */
  schedule: ["17:00", "17:30", "18:30", "20:00", "21:30"],
  /** Цвета дресс-кода. */
  palette: ["#d99aa0", "#a9b98f", "#3f5f8f", "#17573f", "#e8cfa6"],
};
/** Миры дороги: рисунок, приветствие и место на языке самой страны — как печать в паспорте. deep — место в 3D-версии, если постройка там другая: на рисунке каньон Шарын, в 3D стоит Байтерек. */
export const worlds: { art: string; hello: string; place: string; ink: string; deep?: string }[] = [
  { art: "kg", hello: "Салам!", place: "Ысык-Көл", ink: "#a2362c" },
  { art: "ru", hello: "Привет!", place: "Петербург", ink: "#5d4f8f" },
  { art: "kz", hello: "Сәлем!", place: "Шарын", ink: "#b0632a", deep: "Астана" },
  { art: "uz", hello: "Salom!", place: "Samarqand", ink: "#1f7480" },
  { art: "tr", hello: "Merhaba!", place: "Kapadokya", ink: "#b2475a" },
  { art: "en", hello: "Hello!", place: "Cotswolds", ink: "#2f6b45" },
];
