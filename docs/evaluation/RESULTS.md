# Qidiruv sifatini baholash natijalari

Korpus: 4 ta PDF, 1174 ta parcha. So'rovlar: 22 ta (parafraza), salbiy so'rovlar: 3 ta.

Hit@k — to'g'ri sahifa birinchi k natija ichida bo'lgan so'rovlar ulushi. MRR@10 — birinchi to'g'ri natija o'rniga teskari qiymatlarning o'rtachasi. Salbiy max% — hujjatlarda yo'q mavzu so'rovlarida ko'rsatilgan eng yuqori foiz (past bo'lishi kerak).

| Model | Konfiguratsiya | Hit@1 | Hit@3 | Hit@10 | MRR@10 | Kechikish (median) | Salbiy max% |
|---|---|---|---|---|---|---|---|
| UTE-1 (norm) | dense | 0.59 | 0.73 | 1.00 | 0.696 | 26 ms | 29% |
| UTE-1 (norm) | bm25 | 0.41 | 0.73 | 0.82 | 0.547 | 26 ms | — |
| UTE-1 (norm) | hybrid | 0.55 | 0.91 | 1.00 | 0.721 | 26 ms | 29% |
| UTE-1 (norm) | dense+rerank | 0.77 | 0.95 | 1.00 | 0.873 | 840 ms | 37% |
| UTE-1 (norm) | hybrid+rerank | 0.73 | 0.95 | 1.00 | 0.845 | 833 ms | 12% |
| bge-m3 (norm) | dense | 0.59 | 0.82 | 1.00 | 0.714 | 26 ms | 43% |
| bge-m3 (norm) | bm25 | 0.41 | 0.73 | 0.82 | 0.547 | 26 ms | — |
| bge-m3 (norm) | hybrid | 0.59 | 0.82 | 1.00 | 0.725 | 26 ms | 43% |
| bge-m3 (norm) | dense+rerank | 0.73 | 0.91 | 1.00 | 0.828 | 840 ms | 37% |
| bge-m3 (norm) | hybrid+rerank | 0.73 | 0.95 | 1.00 | 0.839 | 850 ms | 12% |
| multilingual-e5-base (norm) | dense | 0.32 | 0.59 | 0.77 | 0.477 | 15 ms | 82% |
| multilingual-e5-base (norm) | bm25 | 0.41 | 0.73 | 0.82 | 0.547 | 15 ms | — |
| multilingual-e5-base (norm) | hybrid | 0.55 | 0.73 | 0.91 | 0.649 | 15 ms | 82% |
| multilingual-e5-base (norm) | dense+rerank | 0.59 | 0.77 | 0.77 | 0.674 | 804 ms | 6% |
| multilingual-e5-base (norm) | hybrid+rerank | 0.64 | 0.82 | 0.91 | 0.738 | 818 ms | 6% |

## So'rovlar bo'yicha batafsil — eng yaxshi: UTE-1 (norm) / dense+rerank

### `ish haqi qanday hisoblanadi` — ✅ 1-o'rinda
*Kutilgan:* tsue_moliyaviy.pdf, sahifa [131, 132, 133, 134, 135, 136, 137, 138, 139, 140] — topshiriqdagi misol; mehnatga haq to'lash bobi

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | tsue_moliyaviy.pdf | 134 | 90.5% | Ishchiga ish haqini, mehnatga haq to’lashning ishbay-mukofot shaklida hisoblash. Mehnatga haq to’lashning ishbay-mukofot shakli, mehnatga is… |
| 2 | tsue_moliyaviy.pdf | 136 | 78.7% | Misol: Asosiy ishlab chiqarish ishchisi bir oyda 300 dona mahsulot tayyorladi. Bir dona mahsulot uchun ishbay baho: 250 donagacha - 525 so’m… |
| 3 | tsue_moliyaviy.pdf | 140 | 77.3% | O’rtacha ish haqini hisoblash va qo’llash tegishli normativ hujjatlar bilan belgilanadi. Vazirlar Mahkamasining 1997-yil 11-martdagi 133-son… |

### `maosh xodimning ishlagan soatlariga qarab beriladi` — ✅ 1-o'rinda
*Kutilgan:* tsue_moliyaviy.pdf, sahifa [137, 138, 139] — hujjatda: vaqtbay shakli, sarflangan vaqt va tarif stavkasi

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | tsue_moliyaviy.pdf | 137 | 63.5% | Vaqtbay-mukofot tizimida oddiy vaqtbay tizimi bo’yicha hisoblangan ish haqiga qo’shimcha qilib bajarilgan ishning sifati, material, yoqilg’i… |
| 2 | tsue_moliyaviy.pdf | 138 | 52.3% | Shunday ekan, fevral oyi uchun menejerning ish haqi 4750 x 15 = 71250 so’mga teng bo’ladi. Misol: Vaqtbay ishchi 2004 yil fevral oyida 135 s… |
| 3 | tsue_moliyaviy.pdf | 137 | 19.0% | Misol: Yordamchi ishlar bilan band bo’lgan xodimga asosiy ishlab chiqarish xodimlariga hisoblangan ish haqining 8 foizi hisoblanadi. Asosiy … |

### `bajarilgan ish hajmiga qarab haq to'lash tizimi` — ✅ 2-o'rinda
*Kutilgan:* tsue_moliyaviy.pdf, sahifa [134, 135, 136] — hujjatda: ishbay ish haqi shakli

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | tsue_moliyaviy.pdf | 137 | 94.8% | Bunda ishlarning umumiy qiymati, ishlab chiqarish me'yoriy vaqtlari va baholari asosida aniqlanadi. Brigadaga butun asosiy va yordamchi ishl… |
| 2 | tsue_moliyaviy.pdf | 135 | 90.4% | Bu tizim bo’yicha qo’shimcha haqlar har xil usullar bilan belgilanadi. Quyidagi usullar nisbatan universal bo’lib hisoblanadi: - ish haqinin… |
| 3 | tsue_moliyaviy.pdf | 134 | 88.3% | sharoitini hisobga olgan holda, sarflangan (haqiqiy ishlagan) vaqtning miqdoriga bog’liq. Ishbay ish haqi shakli ishchilarni, ilg’or tajriba… |

### `dam olish davri uchun pul qanday hisoblanadi` — ✅ 1-o'rinda
*Kutilgan:* tsue_moliyaviy.pdf, sahifa [140, 141] — hujjatda: ta'til haqi, o'rtacha oylik ish haqi

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | tsue_moliyaviy.pdf | 141 | 14.3% | −xodimlar mehnat ta’tilida, davlat yoki jamoat majburiyatlarini bajarishda, ikki oy ichida ish qidirish vaqtida, shuningdek kasalligi davrid… |
| 2 | tsue_moliyaviy.pdf | 149 | 10.8% | sharoitlariga ko’ra va transport tashkilotlarining aybi bilan yo’lda tutilib qolingan kunlar uchun tarif stavkasi, oklad miqdorida to’lanadi… |
| 3 | tsue_moliyaviy.pdf | 141 | 6.8% | Ta’til haqi aniqlash yoki foydalanilmagan ta’til uchun kompensatsiya hisoblashda olti kunlik ish haftasi bo’yicha o’rtacha oylik ish kuninin… |

### `kasal bo'lib ishga chiqmagan xodimga qancha to'lanadi` — ✅ 1-o'rinda
*Kutilgan:* tsue_moliyaviy.pdf, sahifa [141, 142] — hujjatda: vaqtinchalik ish qobiliyatini yo'qotganlik nafaqasi

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | tsue_moliyaviy.pdf | 141 | 52.8% | Nafaqa miqdori mehnat daftarchasi yoki uning o’rniga berilgan hujjatga binoan ish qobiliyatini yo’qotgan kuniga hisoblab topilgan umumiy ish… |
| 2 | tsue_moliyaviy.pdf | 141 | 38.1% | −xodimlar mehnat ta’tilida, davlat yoki jamoat majburiyatlarini bajarishda, ikki oy ichida ish qidirish vaqtida, shuningdek kasalligi davrid… |
| 3 | tsue_moliyaviy.pdf | 137 | 6.4% | Misol: Yordamchi ishlar bilan band bo’lgan xodimga asosiy ishlab chiqarish xodimlariga hisoblangan ish haqining 8 foizi hisoblanadi. Asosiy … |

### `maoshdan qanday pullar ushlab qolinadi` — ✅ 1-o'rinda
*Kutilgan:* tsue_moliyaviy.pdf, sahifa [142, 143, 144, 145] — hujjatda: ish haqidan ushlanmalar, aliment, ijro varaqalari

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | tsue_moliyaviy.pdf | 144 | 15.9% | x 13% / 100% = 21871.2 so’m 2) 6 baravaridan oshgan summa 112160 so’m x 18% /100% = 20188.8 so’m 3) 10 baravaridan oshgan summa 169600 so’m … |
| 2 | tsue_moliyaviy.pdf | 142 | 11.3% | Ish haqi summasiga ish joyida ijtimoiy sug’urta hisoblanadigan, mehnat haqiga kiritilmaydigan bir yo’la to’lovlardan tashqari, barcha turdag… |
| 3 | tsue_moliyaviy.pdf | 143 | 8.2% | Agar bu muddat o’tib ketgan bo’lsa yoki xo’jalik ehtiyojlariga, xizmat safarlariga yoxud boshqa joydagi ishga o’tganligi munosabati bilan be… |

### `uskuna va binolarning eskirishini hisoblash yo'llari` — ✅ 2-o'rinda
*Kutilgan:* tsue_moliyaviy.pdf, sahifa [109, 110, 111, 112, 113] — hujjatda: asosiy vositalarga amortizatsiya hisoblash usullari

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | tsue_moliyaviy.pdf | 114 | 49.7% | ajratib yig’ish yoki detallar qismlarini qayta tiklash yoki almashtirish amalga oshiriladi. Uskuna va transport vositalarini kapital tamirla… |
| 2 | tsue_moliyaviy.pdf | 109 | 35.6% | 5-son BHMS, aktivning foydali xizmat muddati davomida asosiy vositalarning amortizatsiyalanadigan qiymatini uning tayinlashidan kelib chiqib… |
| 3 | tsue_moliyaviy.pdf | 267 | 29.8% | obyektlarning hisobdan chiqarilishi; tabiiy ofatlar, avariya natijasida va boshqa sabablarga ko’ra obyektlarni hisobdan chiqarilishi. 7 va 1… |

### `ombordagi mollarni sanab tekshirish tartibi` — ✅ 1-o'rinda
*Kutilgan:* tsue_moliyaviy.pdf, sahifa [98, 99] — hujjatda: inventarizatsiya o'tkazish, komissiya

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | tsue_moliyaviy.pdf | 98 | 62.4% | Inventarizatsiya jarayonida quyidagilar tekshiriladi: tovar-material qiymatliklarning butligi; ularning to’g’ri saqlanishi, jo’natilishi, ta… |
| 2 | tsue_moliyaviy.pdf | 90 | 36.9% | Marketing bo’limi mol yuboruvchilar tomonidan shartnoma majburiyatlarini bajarilishini nazorat qilib boradi, materiallarning sifati va kamom… |
| 3 | tsue_moliyaviy.pdf | 97 | 27.3% | Shuningdek, moddiy-javobgar shaxslarning hisobotlari yordamida son-summa usulidan ham foydalanish mumkin. Operativ-saldo usulining asosiy pr… |

### `naqd pullar bilan bog'liq amallarni hisobga olish` — ✅ 1-o'rinda
*Kutilgan:* tsue_moliyaviy.pdf, sahifa [58, 59, 60] — hujjatda: kassa operatsiyalarini hisobga olish

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | tsue_moliyaviy.pdf | 58 | 67.5% | 3.2. Kassa operatsiyalarini hisobga olish Korxonaning kassasi buxgalteriya aparatining tarkibida bo’lib, unga naqd pul mablag’lari va boshqa… |
| 2 | tsue_moliyaviy.pdf | 61 | 46.4% | Kassada ortiqcha yoki kamomad aniqlansa, inventarizatsiya dalolatnomasining orqa tomonida sodir bo’lgan ortiqcha va kamomadning sabablarini … |
| 3 | tsue_moliyaviy.pdf | 61 | 22.8% | Bu daftarda xorijiy valuta operatsiyalarining hajmiga qarab taxminan bir necha betlar ajratiladi. Bankdan naqd xorijiy valutani olinishi quy… |

### `foyda ham, zarar ham bo'lmaydigan sotuv hajmi` — ✅ 2-o'rinda
*Kutilgan:* tsue_moliyaviy.pdf, sahifa [196, 197] — hujjatda: zararsizlik nuqtasi

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | tsue_moliyaviy.pdf | 192 | 31.5% | Mahsulot tizimini taqqoslashda yuqori marjinal daromad bilan mahsulot hissasining ko’tarilganligini ko’ramiz, shuning uchun sof foyda ko’tar… |
| 2 | tsue_moliyaviy.pdf | 197 | 4.5% | Doimiy xarajatlar ishlab chiqarish hajmining butun maydoni (diapazoni) uchun doimiy qiymat hisoblanadi. 40000000 so’mdagi doimiy xarajatlarn… |
| 3 | tsue_moliyaviy.pdf | 200 | 3.0% | Xarajatlarning ishlab chiqarish hajmiga bog’liqligi zararsizlikni tahlil qilishda o’rganib chiqilgan. Bu yerda asosiy e’tibor foydaning ishl… |

### `o'quvchilar yozadigan insho turlari` — ✅ 1-o'rinda
*Kutilgan:* ziyonet_1468.pdf, sahifa [39, 41, 42, 44, 45] — lotin so'rov -> kirill hujjat; иншо турлари

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | ziyonet_1468.pdf | 42 | 99.8% | ўзбек тили дарсларида ёзма ишларнинг ҳар хил турларидан фойдаланилади. ўқувчилар иншо-ижодий ишнинг оддий кўриниши, илмий, бадиий, эркин, ра… |
| 2 | ziyonet_1468.pdf | 39 | 99.7% | ўқувчиларнинг фикрлаш доирасини кенгайтиришда иншонинг аҳамияти беқиёсдир. Иншо ўзбек тили дарсларида қўлланилувчи муҳим ёзма иш турларидан … |
| 3 | ziyonet_1468.pdf | 39 | 99.6% | ўрта мактаб ўзбек тили курсида қуйидаги иншо турларидан фойдаланишни мақсадга мувофиқ деб биламиз: а) илмий иншо (тил, тарих, биология, геог… |

### `darsda o'quvchilar erkin fikr aytadigan faol usul` — ✅ 5-o'rinda
*Kutilgan:* ziyonet_1468.pdf, sahifa [59, 60] — hujjatda: ақлий ҳужум, интерфаол методлар

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | ziyonet_1468.pdf | 12 | 98.4% | Мамлакатимизнинг йирик услубшунос олимлари, кўплаб етук ўқитувчиларнинг тажрибалари ўқувчиларни ўзбек тили дарсларида мустақил фикрлашга ўрг… |
| 2 | ziyonet_1468.pdf | 52 | 96.7% | Бу тамойил ўқувчиларни мустақил фикрлашга ўргатиш, уларнинг оғзаки ва ёзма нутқини ривожлантириш, уларда мустақил тадқиқот малакаларини шакл… |
| 3 | ziyonet_1468.pdf | 70 | 89.2% | хусусиятлари, адабий тараққиёт қонунлари ва жамият аъзоларини юксак маънавий қадриятларимиз руҳида камол топтиришдаги имкониятлари, бадиий и… |

### `davlat tili to'g'risidagi qonun qachon qabul qilingan` — ✅ 1-o'rinda
*Kutilgan:* ziyonet_1468.pdf, sahifa [17, 18] — hujjatda: 1989 йил 21 октябрда «Давлат тили ҳақида»ги Қонун

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | ziyonet_1468.pdf | 18 | 99.5% | Чунки ўша давр ижтимоий ҳаётимиздаги вазият, тоталитор тузумнинг тилимиз тараққиётига ҳам салбий таъсир этаётганлиги аён бўлиб қолган эди. Б… |
| 2 | ziyonet_1468.pdf | 18 | 89.4% | Маълумки, ёзувнинг жамият тараққиётидаги ўрни катта. Республикамизда кирилл ёзувига асосланган ўзбек алифбоси ўрнига янги алифбони жорий эти… |
| 3 | ziyonet_1468.pdf | 17 | 84.0% | Она тили таълими мазмуни. – Т.: ўқитувчи, 1995. 5. А.ўуломов. Она тили ўқитиш жараёнида фаоллик принципини амалга оширишнинг назарий асослар… |

### `yangi imlo qoidalari qachon tasdiqlandi` — ✅ 1-o'rinda
*Kutilgan:* ziyonet_1468.pdf, sahifa [18] — hujjatda: 1995 йилнинг 24 августида ... имло қоидалари тасдиқланди

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | ziyonet_1468.pdf | 18 | 98.5% | Маълумки, ёзувнинг жамият тараққиётидаги ўрни катта. Республикамизда кирилл ёзувига асосланган ўзбек алифбоси ўрнига янги алифбони жорий эти… |
| 2 | ziyonet_1468.pdf | 19 | 97.8% | Ана шу сўнгги вариант ҳозирги амалдаги ёзувимизнинг имло меъёрларини белгилаб берувчи асосий ҳужжатдир. Юқорида айтганимиздек, лотин графика… |
| 3 | ziyonet_1468.pdf | 19 | 93.6% | 7. Таълим тизимини ислоҳ қилишга қаратилган Қонун, дастур, ДТС, Вазирлар Маҳкамасининг таълим тизимига алоқадор қарорлари ва бошқа меъёрий ҳ… |

### `to'g'ri va chiroyli gapirish madaniyati nima` — ✅ 1-o'rinda
*Kutilgan:* ziyonet_1468.pdf, sahifa [38] — hujjatda: нутқ маданияти – тил нормаларини эгалламоқ

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | ziyonet_1468.pdf | 38 | 7.3% | ўқувчиларни услубият билан таништириш уларда нутқ маданиятини шакллантириш мақсадига хизмат қилади. Нутқ маданияти – тил нормаларини эгаллам… |
| 2 | ziyonet_1468.pdf | 37 | 1.7% | ўқувчи тил ўрганиш жараёнида ижодий, мустақил фикрлаш, ижодий фикр маҳсулини нутқ шароитига мос равишда оғзаки ва ёзма шаклларда тўғри, қисқ… |
| 3 | ziyonet_1468.pdf | 37 | 0.9% | Бу услуб ўз хусусиятларига кўра икки турга: адабий сўзлашув услуби ва оддий сўзлашув услубига ажратилади. Адабий сўзлашув услуби умумхалқ ад… |

### `ўқувчиларнинг ёзма нутқини ўстириш` — ✅ 2-o'rinda
*Kutilgan:* ziyonet_1468.pdf, sahifa [42, 43] — kirill so'rov; hujjatda: ёзма нутқини шакллантириш, баён

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | ziyonet_1468.pdf | 74 | 99.8% | ўқувчиларнинг оғзаки ва ёзма нутқини ўстиришнинг дастлабки қадами уларнинг сўз заҳирасини оширишдан бошланади. Етарли сўз заҳирасига эга бўл… |
| 2 | ziyonet_1468.pdf | 42 | 99.6% | Ёзма машғулотлар ўқувчиларнинг ёши ва билим даражасига қараб соддадан мураккабга томон берилиши керак. Шунинг учун ҳам биз, аввало, ёзма нут… |
| 3 | ziyonet_1468.pdf | 42 | 99.2% | ОҚзаки нутқ ўстиришнинг энг самарали усуллари, бизнингча, қуйидагилар: 1. Бадиий матнни ифодали ўқиш. 2. Бадиий асарни ёки унинг парчасини ё… |

### `nazorat uchun yozdiriladigan matn` — ✅ 1-o'rinda
*Kutilgan:* ziyonet_1468.pdf, sahifa [20, 21, 42, 43] — hujjatda: назорат диктанти (амалий машғулот). 42-43 sahifalar birinchi baholashdan keyin qo'shildi: tizim 43-sahifani topgan, u yerda diktant matniga qo'yiladigan talablar yozilgan — bu so'rovga to'g'ri javob, dastlabki belgilashda o'tkazib yuborilgan

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | ziyonet_1468.pdf | 43 | 35.7% | Диктант ҳозирги ўзбек адабий тили меъёрлари талабларига жавоб бериши, унинг мазмуни муайян синф ўқувчилари учун тушунарли бўлиши ва боғланиш… |
| 2 | ziyonet_1468.pdf | 63 | 22.3% | ўқувчиларга уларни ўйлантирган, қийнаган ёки севинтирган туйғуларга ҳамоҳанг мавзуларда иншолар ёздириш керак. Масалан, маълум шахс ҳақидаги… |
| 3 | tsue_moliyaviy.pdf | 65 | 6.8% | jurnal-orderlarga yoziladi va undan tashqari, 2-qaydnomaga yozib nazorat qilinadi. Bu registrlar tekshirilgan va ishlab chiqilgan bank ko’ch… |

### `ishga olingan va ishdan ketgan xodimlar nisbati ko'rsatkichlari` — ✅ 1-o'rinda
*Kutilgan:* stat_ilova.pdf, sahifa [4] — hujjatda: ishga qabul qilish / ishdan bo'shash aylanmasi koeffisienti

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | stat_ilova.pdf | 4 | 98.4% | Ishchi kuchi harakati to'g'risidagi mavjud statistika ma'lumotlari asosida quyidagi nisbiy ko'rsatkichlar hisoblanadi: 1) ishga qabul qilish… |
| 2 | stat_ilova.pdf | 3 | 88.1% | 8. Ishga qabul qilingan xodimlar soni quyidagilami o'z ichiga olmaydi: davlat tashkilotlari tomonidan maxsus shartnomaiar asosida ishga yoll… |
| 3 | stat_ilova.pdf | 4 | 88.0% | ishlab chiqarishdan ajralgan holda ta'lim muassasasiga qabul qilinishi; pensiya yoshiga yetganligi sababli; kasal oila a'zolari yoki nogiron… |

### `tashkilotlardagi ish joylari haqidagi ma'lumotlar qaysi hisobotlardan olinadi` — ✅ 1-o'rinda
*Kutilgan:* stat_ilova.pdf, sahifa [3] — hujjatda: ish o'rinlari soni ... mehnat hisoboti asosida shakllantiriladi

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | stat_ilova.pdf | 3 | 97.3% | 4. Tashkilotlardagi ish o'rinlari soni to'g'risidagi ma'lumotlar yuridik shaxslar va ulaming alohida bo'linmalari (xususiy uy-joy egalari sh… |
| 2 | stat_ilova.pdf | 2 | 60.5% | kasbni egallash uchun o'qitish. 2-bob. Tashkilotlardagi ish o'rinlari to'g'risida ma'lumotlarni shaHlantirish tartibi 3. Statistika nuqtayi … |
| 3 | tsue_moliyaviy.pdf | 27 | 49.1% | xodimlarning malakasini oshirish va boshqalar ustidan nazorat qilish uchun zarurdir. Sexlar, omborlar va boshqa bo’linmalar xodimlari undan … |

### `xodimlarni maosh bo'yicha teng ikkiga ajratadigan qiymatni topish` — ✅ 1-o'rinda
*Kutilgan:* stat_77.pdf, sahifa [2, 3, 4] — hujjatda: ish haqi medianasini hisoblash

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | stat_77.pdf | 2 | 85.3% | xodimlar ýoni taqýimlanishining intervalli oбzgaruvchan qatorlari - hisoblangan islr haqi miqdorining intervallari va tegishli intervalga tu… |
| 2 | stat_77.pdf | 6 | 16.4% | Zlt. N1 = frlvr * iд, х =#* bunda: xry, - xodimlm sonining yigirmanchi foizini o'z ichiga olgan intervalning quyi chegarasi; iд, - xodimlar … |
| 3 | stat_77.pdf | 10 | 8.7% | Jadvalda keltirilgan ma'lumotlardan foydalangan holda statistik hisob_ kitoblar quyidagi tartibda amalga oshiriladi: 1. Ish haqi modasini hi… |

### `eng ko'p va eng kam maosh oluvchilar o'rtasidagi tafovut koeffitsiyenti` — ✅ 1-o'rinda
*Kutilgan:* stat_77.pdf, sahifa [4, 5, 6, 7] — hujjatda: tabaqalanish koeffitsiyenti (detsil, kvintil, kvartil)

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | stat_77.pdf | 6 | 74.4% | 10. Kvartil tabaqalanish koefflrtsiyenti nisbatan yuqori ish haqi oladigan xodimlarning 25 foiziga hisoblangan ish haqining eng kam miqdori … |
| 2 | stat_77.pdf | 5 | 67.9% | Soni); xodimlar sonining o'ninchi foizidan iborat bo.lgan intervalgacha Spr_r - to'plangan chastotalar yig'indisi (xodimlar soni yig'indisi)… |
| 3 | stat_77.pdf | 12 | 66.3% | kvintil tabaqalanish koeffitsiventini hisoblash: kNs=ЙNо. 6167749 KNs з,0 - 2 0 в 044 1 Kvintil tabaqalanish koeffitsiyentini hisoblash nati… |

### `xodimlarni maoshiga ko'ra to'rt teng guruhga bo'lish` — ✅ 1-o'rinda
*Kutilgan:* stat_77.pdf, sahifa [2, 4, 6, 7] — hujjatda: kvartil, kvartil tabaqalanish koeffitsiyenti

| # | Hujjat | Sahifa | Foiz | Parcha |
|---|---|---|---|---|
| 1 | stat_77.pdf | 2 | 30.9% | qatorlar taqsimlanishining beshdan bir kvintil (N) - intervalli o'zgaruvchan qismi; kvartil (R) - interчalli o'zgaruvchan qatorlar taqsimlan… |
| 2 | stat_77.pdf | 2 | 12.8% | xodimlar ýoni taqýimlanishining intervalli oбzgaruvchan qatorlari - hisoblangan islr haqi miqdorining intervallari va tegishli intervalga tu… |
| 3 | tsue_moliyaviy.pdf | 221 | 2.0% | Yalpi daromad- ja’mi (1-2) 250 240 -10 S Shundan: 1-guruh 80 28 -52 S 2-guruh 50 46 -4 S 3-guruh 25 28 3 I 4-guruh 30 49 19 I 5-guruh 35 52 … |
