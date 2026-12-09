# Sinov uchun PDF hujjatlar

Ilovani tekshirish uchun tayyor to'plam: shu 4 faylni yuklang va quyidagi so'rovlarni yozib ko'ring.
Fayllar ochiq manbalardan olingan (davlat va universitet saytlari), mualliflik huquqi egalariga tegishli;
repozitoriyda faqat qidiruv sifatini sinash maqsadida saqlanadi.

| Daraja | Fayl | Sahifa | Yozuv | Nimani sinaydi | Manba |
|---|---|---|---|---|---|
| 🟢 Oddiy | [`stat_ilova.pdf`](stat_ilova.pdf) | 7 | lotin | O'zbekiston statistika agentligi: tashkilotlarda ishchi kuchi harakati statistikasi uslubiy nizomi. OCR qilingan skan — ba'zi harflar xato tanilgan (`ulaming`, `to.g.risidagi`). | [havola](https://lib.stat.uz/images/ilova_p87236.pdf) |
| 🟡 O'rtacha | [`ziyonet_1468.pdf`](ziyonet_1468.pdf) | 83 | **kirill** | Ziyonet: o'zbek tilini davlat tili sifatida o'qitish bo'yicha ma'ruzalar matni. Eski shrift: `ё` o'rniga `ѐ`, `ғ` o'rniga `Қ` (`тўҚри`), cp1251 mojibake (`Êåëèøèê`). Lotin so'rov bilan kirill matnni topish shu yerda tekshiriladi. | [havola](https://api.ziyonet.uz/api/uzc/library/download?book_id=1468) |
| 🔴 Murakkab | [`tsue_moliyaviy.pdf`](tsue_moliyaviy.pdf) | 286 | lotin (+kirill iqtiboslar) | TDIU darsligi «Moliyaviy va boshqaruv hisobi». Topshiriqdagi chegaradan (100 sahifa) katta; jadvallar, formulalar, aralash apostroflar (`’ ‘`), lotin so'zlar ichida kirill harflar (`buxgaltеriya`) — 1223 ta. | [havola](https://ebook.tsue.uz/public/ebooks/moliyaviy-va-boshqaruv-hisobi-AJp8VPXj/download/4f444579) |
| ⚫ Stress-test | [`stat_77.pdf`](stat_77.pdf) | 12 | lotin (sifatsiz OCR) | Statistika agentligi: ish haqi tabaqalanishini hisoblash uslubiyoti. Juda sifatsiz OCR: `Вiгiпсhi` (=Birinchi), `Ьuпdа` (=bunda), formulalar axlatga aylangan. | [havola](https://lib.stat.uz/images/metodika/77-buyruq--ilova_compressed.pdf) |

## Sinov so'rovlari va natijalar

Ilovadagi konfiguratsiya (UTE-1 + BM25 + reranker) natijalari: **22/22** so'rovda to'g'ri sahifa top-10 ichida, **16/22** so'rovda birinchi o'rinda (MRR 0.845).
So'rovlar ataylab hujjatdagi so'zlardan **boshqacha** yozilgan — hujjatda qanday yozilgani [queries.yaml](../../src/evaluation/queries.yaml) da `note` maydonida.

| # | So'rov | Kutilgan joy | Natija | 1-natija (hujjat, sahifa, o'xshashlik) |
|---|---|---|---|---|
| 1 | ish haqi qanday hisoblanadi | tsue_moliyaviy.pdf, 131,132,133,134,135,136,137,138,139,140 | ✅ 1-o'rin | tsue_moliyaviy.pdf, 137-bet, 89% |
| 2 | maosh xodimning ishlagan soatlariga qarab beriladi | tsue_moliyaviy.pdf, 137,138,139 | ✅ 1-o'rin | tsue_moliyaviy.pdf, 137-bet, 64% |
| 3 | bajarilgan ish hajmiga qarab haq to'lash tizimi | tsue_moliyaviy.pdf, 134,135,136 | 🟡 2-o'rin | tsue_moliyaviy.pdf, 137-bet, 95% |
| 4 | dam olish davri uchun pul qanday hisoblanadi | tsue_moliyaviy.pdf, 140,141 | ✅ 1-o'rin | tsue_moliyaviy.pdf, 141-bet, 14% |
| 5 | kasal bo'lib ishga chiqmagan xodimga qancha to'lanadi | tsue_moliyaviy.pdf, 141,142 | ✅ 1-o'rin | tsue_moliyaviy.pdf, 141-bet, 53% |
| 6 | maoshdan qanday pullar ushlab qolinadi | tsue_moliyaviy.pdf, 142,143,144,145 | ✅ 1-o'rin | tsue_moliyaviy.pdf, 144-bet, 16% |
| 7 | uskuna va binolarning eskirishini hisoblash yo'llari | tsue_moliyaviy.pdf, 109,110,111,112,113 | 🟡 2-o'rin | tsue_moliyaviy.pdf, 114-bet, 50% |
| 8 | ombordagi mollarni sanab tekshirish tartibi | tsue_moliyaviy.pdf, 98,99 | ✅ 1-o'rin | tsue_moliyaviy.pdf, 98-bet, 62% |
| 9 | naqd pullar bilan bog'liq amallarni hisobga olish | tsue_moliyaviy.pdf, 58,59,60 | ✅ 1-o'rin | tsue_moliyaviy.pdf, 58-bet, 68% |
| 10 | foyda ham, zarar ham bo'lmaydigan sotuv hajmi | tsue_moliyaviy.pdf, 196,197 | 🟡 4-o'rin | tsue_moliyaviy.pdf, 190-bet, 85% |
| 11 | o'quvchilar yozadigan insho turlari | ziyonet_1468.pdf, 39,41,42,44,45 | ✅ 1-o'rin | ziyonet_1468.pdf, 42-bet, 100% |
| 12 | darsda o'quvchilar erkin fikr aytadigan faol usul | ziyonet_1468.pdf, 59,60 | 🟡 3-o'rin | ziyonet_1468.pdf, 12-bet, 98% |
| 13 | davlat tili to'g'risidagi qonun qachon qabul qilingan | ziyonet_1468.pdf, 17,18 | ✅ 1-o'rin | ziyonet_1468.pdf, 18-bet, 100% |
| 14 | yangi imlo qoidalari qachon tasdiqlandi | ziyonet_1468.pdf, 18 | ✅ 1-o'rin | ziyonet_1468.pdf, 18-bet, 98% |
| 15 | to'g'ri va chiroyli gapirish madaniyati nima | ziyonet_1468.pdf, 38 | 🟡 2-o'rin | ziyonet_1468.pdf, 7-bet, 33% |
| 16 | ўқувчиларнинг ёзма нутқини ўстириш | ziyonet_1468.pdf, 42,43 | 🟡 2-o'rin | ziyonet_1468.pdf, 74-bet, 100% |
| 17 | nazorat uchun yozdiriladigan matn | ziyonet_1468.pdf, 20,21,42,43 | ✅ 1-o'rin | ziyonet_1468.pdf, 43-bet, 36% |
| 18 | ishga olingan va ishdan ketgan xodimlar nisbati ko'rsatkichlari | stat_ilova.pdf, 4 | ✅ 1-o'rin | stat_ilova.pdf, 4-bet, 98% |
| 19 | tashkilotlardagi ish joylari haqidagi ma'lumotlar qaysi hisobotlardan olinadi | stat_ilova.pdf, 3 | ✅ 1-o'rin | stat_ilova.pdf, 3-bet, 97% |
| 20 | xodimlarni maosh bo'yicha teng ikkiga ajratadigan qiymatni topish | stat_77.pdf, 2,3,4 | ✅ 1-o'rin | stat_77.pdf, 2-bet, 85% |
| 21 | eng ko'p va eng kam maosh oluvchilar o'rtasidagi tafovut koeffitsiyenti | stat_77.pdf, 4,5,6,7 | ✅ 1-o'rin | stat_77.pdf, 6-bet, 74% |
| 22 | xodimlarni maoshiga ko'ra to'rt teng guruhga bo'lish | stat_77.pdf, 2,4,6,7 | ✅ 1-o'rin | stat_77.pdf, 2-bet, 31% |

**Aloqasiz mavzular** (hujjatlarda yo'q): «futbol bo'yicha jahon chempionati natijalari», «palov tayyorlash retsepti»,
«kosmosga uchgan birinchi odam» — eng yuqori o'xshashlik mos ravishda 0%, 0%, 12%.

To'liq tahlil (har bir so'rovning top-3 natijasi, modellar solishtiruvi, kalibrlash):
[docs/evaluation/](../evaluation/README.md).
