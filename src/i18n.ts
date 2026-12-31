import { LANGS, wedding, type Lang } from "./config";

// Порядок значений: ky, ru, kk, uz, tr, en.
const table = {
  title: ["Үйлөнүү тоюна чакыруу", "Приглашение на свадьбу", "Үйлену тойына шақыру", "To‘yga taklifnoma", "Düğün davetiyesi", "Wedding invitation"],
  coverLine: ["Үйлөнүү тоюбузга чакырабыз!", "Приглашаем вас на нашу свадьбу!", "Үйлену тойымызға шақырамыз!", "Nikoh to‘yimizga taklif qilamiz!", "Düğünümüze davet ediyoruz!", "You’re invited to our wedding!"],
  tap: ["Ачкычты бураңыз", "Поверните ключ", "Кілтті бұраңыз", "Kalitni burang", "Anahtarı çevirin", "Turn the key"],
  skip: ["Өткөрүп жиберүү", "Пропустить", "Өткізіп жіберу", "O‘tkazib yuborish", "Atla", "Skip"],
  music: ["Музыка", "Музыка", "Әуен", "Musiqa", "Müzik", "Music"],
  language: ["Тил", "Язык", "Тіл", "Til", "Dil", "Language"],
  scroll: ["Ылдый жылдырыңыз", "Листайте вниз", "Төмен сырғытыңыз", "Pastga suring", "Aşağı kaydırın", "Scroll down"],
  hello: ["Урматтуу коноктор!", "Дорогие гости!", "Құрметті қонақтар!", "Aziz mehmonlar!", "Sevgili misafirlerimiz!", "Dear guests,"],
  invite: ["Бирге болсок, дүйнөнү кыдырууга даярбыз. Эми алдыда эң башкы сапарыбыз турат: биз үй-бүлө болобуз. Ушул жолдо биз менен бирге болуңуздар!", "Вместе мы готовы объехать весь свет. А теперь у нас впереди главное путешествие: мы становимся семьёй. Поедемте с нами!", "Бірге болсақ, дүниені шарлауға дайынбыз. Енді алда ең басты сапарымыз тұр: біз отбасы боламыз. Осы жолда бізбен бірге болыңыздар!", "Birga butun dunyoni kezishga tayyormiz. Endi oldinda eng muhim safarimiz: biz oila bo‘lamiz. Bu yo‘lda biz bilan birga bo‘ling!", "Birlikte dünyayı dolaşmaya hazırız. Şimdi en önemli yolculuğumuz başlıyor: aile oluyoruz. Bu yolda siz de yanımızda olun!", "Together we would travel the whole world. Now our greatest journey begins: we are becoming a family. Come along with us!"],
  left: ["Тойго чейин", "До нашей свадьбы", "Тойға дейін", "To‘ygacha", "Düğünümüze", "Until our wedding"],
  units: ["күн|саат|мүнөт|секунд", "дней|часов|минут|секунд", "күн|сағат|минут|секунд", "kun|soat|daqiqa|soniya", "gün|saat|dakika|saniye", "days|hours|minutes|seconds"],
  save: ["Календарга кошуу", "Добавить в календарь", "Күнтізбеге қосу", "Taqvimga qo‘shish", "Takvime ekle", "Add to calendar"],
  plan: ["Тойдун маршруту", "Маршрут праздника", "Той маршруты", "To‘y marshruti", "Düğünün rotası", "The route of the day"],
  events: [
    "Конокторду тосуу|Тойдун ачылышы|Майрамдык дасторкон|Каалоо-тилектер жана концерт|Той торту",
    "Сбор гостей|Начало торжества|Праздничный ужин|Поздравления и концерт|Свадебный торт",
    "Қонақтарды қарсы алу|Тойдың ашылуы|Мерекелік дастарқан|Құттықтаулар мен концерт|Той торты",
    "Mehmonlarni kutib olish|To‘y boshlanishi|Bayram dasturxoni|Tabriklar va konsert|To‘y torti",
    "Karşılama|Düğün başlangıcı|Akşam yemeği|Tebrikler ve konser|Düğün pastası",
    "Guests arrive|Celebration begins|Festive dinner|Good wishes and live music|Wedding cake",
  ],
  hall: ["Тойкана", "Ресторан", "Тойхана", "To‘yxona", "Düğün salonu", "Banquet hall"],
  address: ["Бишкек, Малдыбаев көчөсү, 54/1", "Бишкек, ул. Малдыбаева, 54/1", "Бішкек, Малдыбаев көшесі, 54/1", "Bishkek, Maldibayev ko‘chasi, 54/1", "Bişkek, Maldıbayev Caddesi, 54/1", "54/1 Maldybaev St, Bishkek"],
  map: ["Картадан көрүү", "Открыть карту", "Картадан көру", "Xaritada ko‘rish", "Haritada aç", "Open map"],
  rsvp: ["Тойго келесизби?", "Вы придёте на свадьбу?", "Тойға келесіз бе?", "To‘yga kelasizmi?", "Düğünümüze gelecek misiniz?", "Will you join us?"],
  lead: ["Сураныч, жообуңузду {d} чейин билдириңиз.", "Пожалуйста, ответьте до {d}.", "Жауабыңызды {d} дейін хабарлауыңызды сұраймыз.", "Iltimos, javobingizni {d} gacha bildiring.", "Lütfen {d} tarihine kadar yanıtlayın.", "Please reply by {d}."],
  name: ["Атыңыз-жөнүңүз", "Ваше имя и фамилия", "Аты-жөніңіз", "Ism-familiyangiz", "Adınız ve soyadınız", "Your full name"],
  yes: ["Ооба, келем", "Да, приду", "Иә, келемін", "Ha, kelaman", "Evet, geleceğim", "Yes, I’ll be there"],
  no: ["Келе албайм", "Не смогу", "Келе алмаймын", "Kela olmayman", "Gelemeyeceğim", "I can’t make it"],
  count: ["Коноктордун саны", "Количество гостей", "Қонақтар саны", "Mehmonlar soni", "Kişi sayısı", "Number of guests"],
  wish: ["Каалооңуз (милдеттүү эмес)", "Пожелание (необязательно)", "Тілегіңіз (міндетті емес)", "Tilagingiz (ixtiyoriy)", "Dileğiniz (isteğe bağlı)", "Your wishes (optional)"],
  reason: ["Себеби (милдеттүү эмес)", "Причина (необязательно)", "Себебі (міндетті емес)", "Sababi (ixtiyoriy)", "Nedeni (isteğe bağlı)", "Reason (optional)"],
  send: ["Жооп жөнөтүү", "Отправить ответ", "Жауап жіберу", "Javob yuborish", "Yanıtı gönder", "Send reply"],
  needName: ["Атыңызды жазыңыз — жооп кимден экени билинсин.", "Впишите своё имя, чтобы было понятно, от кого ответ.", "Атыңызды жазыңыз — жауап кімнен екені белгілі болсын.", "Ismingizni yozing — javob kimdan ekani bilinsin.", "Yanıtın kimden geldiğini bilmemiz için adınızı yazın.", "Please enter your name so we know who is replying."],
  failed: ["Жооп сакталган жок. Кайра аракет кылыңыз.", "Ответ не сохранился. Попробуйте ещё раз.", "Жауап сақталмады. Қайта көріңіз.", "Javob saqlanmadi. Qayta urinib ko‘ring.", "Yanıt kaydedilemedi. Tekrar deneyin.", "We couldn’t save your reply. Please try again."],
  lost: ["Жеке чакыруу ачылган жок. Шилтемени текшериңиз.", "Не удалось открыть личное приглашение. Проверьте ссылку.", "Жеке шақыру ашылмады. Сілтемені тексеріңіз.", "Shaxsiy taklifnoma ochilmadi. Havolani tekshiring.", "Kişisel davetiye açılamadı. Bağlantıyı kontrol edin.", "We couldn’t open your personal invitation. Please check the link."],
  demo: ["Үлгү чакыруу: жооп эч кайда жөнөтүлбөйт.", "Это образец приглашения: ответ никуда не отправляется.", "Үлгі шақыру: жауап ешқайда жіберілмейді.", "Namuna taklifnoma: javob hech qayerga yuborilmaydi.", "Örnek davetiye: yanıt hiçbir yere gönderilmez.", "This is a sample invitation: replies are not sent anywhere."],
  thanks: ["Рахмат!", "Спасибо!", "Рақмет!", "Rahmat!", "Teşekkürler!", "Thank you!"],
  seeYou: ["Сиз менен көрүшкөнчө чыдамсыздана күтөбүз.", "С нетерпением ждём встречи с вами.", "Сізбен кездесуді асыға күтеміз.", "Siz bilan ko‘rishishni intiqlik bilan kutamiz.", "Sizinle buluşmayı sabırsızlıkla bekliyoruz.", "We can’t wait to see you."],
  sorry: ["Билдиргениңиз үчүн рахмат. Сизди сагынабыз.", "Спасибо, что сообщили. Нам будет вас не хватать.", "Хабарлағаныңызға рақмет. Сізді сағынамыз.", "Xabar berganingiz uchun rahmat. Sizni sog‘inamiz.", "Haber verdiğiniz için teşekkürler. Sizi özleyeceğiz.", "Thank you for letting us know. We’ll miss you."],
  edit: ["Жоопту өзгөртүү", "Изменить ответ", "Жауапты өзгерту", "Javobni o‘zgartirish", "Yanıtı değiştir", "Change reply"],
  love: ["Сүйүү менен", "С любовью", "Сүйіспеншілікпен", "Sevgi bilan", "Sevgiyle", "With love"],
  waiting: ["Сизди күтөбүз!", "Ждём вас!", "Сізді күтеміз!", "Sizni kutamiz!", "Sizi bekliyoruz!", "See you there!"],
  templates: ["Шаблондор", "Шаблоны", "Үлгілер", "Shablonlar", "Şablonlar", "Templates"],
  order: ["Буйрутма берүү", "Заказать", "Тапсырыс беру", "Buyurtma berish", "Sipariş ver", "Order"],
  wanted: ["Саламатсызбы! S6 «Той саякаты» чакыруу шаблонуна буйрутма бергим келет.", "Здравствуйте! Хочу заказать шаблон приглашения S6 «Свадебная кругосветка».", "Сәлеметсіз бе! S6 «Той саяхаты» шақыру үлгісіне тапсырыс бергім келеді.", "Assalomu alaykum! S6 «To‘y sayohati» taklifnoma shablonini buyurtma qilmoqchiman.", "Merhaba! S6 «Düğün yolculuğu» davetiye şablonunu sipariş etmek istiyorum.", "Hello! I’d like to order the S6 Wedding Journey invitation template."],
  quality: ["Сапат", "Качество", "Сапа", "Sifat", "Kalite", "Quality"],
  levels: ["Начар|Орточо|Жакшы", "Слабое|Среднее|Хорошее", "Нашар|Орташа|Жақсы", "Past|O‘rta|Yaxshi", "Düşük|Orta|İyi", "Low|Medium|Good"],
  ride: ["Биз менен сапарга чыгыңыз", "Отправляйтесь с нами в путь", "Бізбен бірге сапарға шығыңыз", "Biz bilan safarga chiqing", "Bizimle yola çıkın", "Come along for the ride"],
  six: ["Алты өлкө, бир той", "Шесть стран, одна свадьба", "Алты ел, бір той", "Olti mamlakat, bitta to‘y", "Altı ülke, tek düğün", "Six countries, one wedding"],
  dress: ["Дресс-код", "Дресс-код", "Дресс-код", "Dress-kod", "Kıyafet kodu", "Dress code"],
  dressText: ["Сапарыбыздын назик түстөрүндөгү кечки кийим", "Вечерние наряды в мягких оттенках нашего путешествия", "Сапарымыздың нәзік реңктеріндегі кешкі киім", "Safarimizning mayin ranglaridagi oqshom liboslari", "Yolculuğumuzun yumuşak tonlarında gece kıyafetleri", "Evening wear in the soft shades of our journey"],
  movie: ["Кино катары көрүү", "Смотреть как фильм", "Фильм ретінде көру", "Film kabi ko‘rish", "Film gibi izle", "Watch as a film"],
  pause: ["Кинону токтотуу же улантуу", "Остановить или продолжить фильм", "Фильмді тоқтату немесе жалғастыру", "Filmni to‘xtatish yoki davom ettirish", "Filmi durdur veya devam et", "Pause or continue the film"],
  warm: ["Жолго камданып жатабыз…", "Готовимся к дороге…", "Жолға дайындалып жатырмыз…", "Yo‘lga hozirlanyapmiz…", "Yola hazırlanıyoruz…", "Getting ready for the road…"],
  spin: ["Планетаны айландырыңыз", "Покрутите планету", "Планетаны айналдырыңыз", "Sayyorani aylantiring", "Gezegeni döndürün", "Spin the planet"],
  arrived: ["Биз келдик!", "Мы приехали!", "Біз жеттік!", "Yetib keldik!", "İşte geldik!", "We have arrived!"],
} satisfies Record<string, [string, string, string, string, string, string]>;

export type Key = keyof typeof table;
export const t = (lang: Lang, key: Key): string => table[key][LANGS.indexOf(lang)];
export const keys = Object.keys(table) as Key[];


const months: Record<Lang, string> = {
  ky: "январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь",
  ru: "января февраля марта апреля мая июня июля августа сентября октября ноября декабря",
  kk: "қаңтар ақпан наурыз сәуір мамыр маусым шілде тамыз қыркүйек қазан қараша желтоқсан",
  uz: "yanvar fevral mart aprel may iyun iyul avgust sentabr oktabr noyabr dekabr",
  tr: "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık",
  en: "January February March April May June July August September October November December",
};
const days: Record<Lang, string> = {
  ky: "жекшемби дүйшөмбү шейшемби шаршемби бейшемби жума ишемби",
  ru: "воскресенье понедельник вторник среда четверг пятница суббота",
  kk: "жексенбі дүйсенбі сейсенбі сәрсенбі бейсенбі жұма сенбі",
  uz: "yakshanba dushanba seshanba chorshanba payshanba juma shanba",
  tr: "Pazar Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi",
  en: "Sunday Monday Tuesday Wednesday Thursday Friday Saturday",
};
/** Местная дата мероприятия, сдвинутая на days дней. */
export function local(shift = 0) {
  return new Date(+new Date(wedding.date) + wedding.offsetHours * 36e5 + shift * 864e5);
}
export function dayMonth(lang: Lang, d = local()) {
  const m = months[lang].split(" ")[d.getUTCMonth()], n = d.getUTCDate();
  if (lang === "ky") return `${n}-${m}`;
  if (lang === "uz") return `${n}-${m}`;
  return `${n} ${m}`;
}
export const weekday = (lang: Lang, d = local()) => days[lang].split(" ")[d.getUTCDay()];
/** Просим ответить за десять дней до свадьбы. */
export const deadline = (lang: Lang) => t(lang, "lead").replace("{d}", dayMonth(lang, local(-10)) + (lang === "ky" ? " күнүнө" : lang === "kk" ? " күніне" : ""));
