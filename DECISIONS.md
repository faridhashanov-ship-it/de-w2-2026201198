# DECISIONS - Qərar jurnalı (ID 2026201198)

## 1. amount = "N/A" (185 sətir): silmək, doldurmaq yox
- **Qərar:** sətirləri sildim.
- **Rədd edilən alternativ:** median (33.23) və ya şəhər medianı ilə doldurmaq.
- **Səbəb:** Gəlir cədvəli real pul toplayır; uydurma məbləğ gəliri süni artırar. 185 sətir (0.3%) azdır, silmək nəticəni əhəmiyyətli dəyişmir.

## 2. Mənfi amount (296 sətir): silmək, abs() yox
- **Qərar:** sildim.
- **Rədd edilən alternativ:** `abs(amount)` ilə müsbətə çevirmək; "qaytarma" kimi ayrıca saxlamaq.
- **Səbəb:** Datada qaytarma statusu yoxdur (yalnız completed/cancelled/new). Mənfi işarənin səhv, yoxsa qaytarma olduğunu bilmirik; abs() fərziyyəni dəyərmiş kimi qəbul edərdi.

## 3. Outlier-lər (132 sətir): silmək, ÷500 düzəliş yox
- **Qərar:** log-miqyasda robust 5-sigma həddindən (1,852.94 AZN) yuxarı sətirləri sildim.
- **Rədd edilən alternativlər:** (a) saxlamaq - 132 sətir cəmi 3.17 mln AZN əlavə edərdi; (b) 500-ə bölmək - səbəbi sübut edə bilmirəm; (c) sabit hədd (məs. 1000) - təbii dəyərlər də (1,028) kəsilərdi.
- **Səbəb:** Median 33 AZN, qalan datanın maksimumu ≈ 1,029 AZN. Log-normal paylanmada ortalama/std həssasdır, ona görə median/MAD işlədim.

## 4. Tarix 15.03.2027 (117 sətir): silmək
- **Qərar:** 2026 xaricindəki tarixləri sildim.
- **Rədd edilən alternativ:** saxlamaq (ay üzrə pivotda 15.03.2027 martın 2026 ilə qarışardı); ili 2026-ya düzəltmək (təxmin).
- **Səbəb:** Data 2026 üçün yaradılıb, 2027 gələcək tarixdir. Ay üzrə pivotda 2027-3 yanlış xanaya düşərdi.

## 5. Müştərisi tapılmayan sifarişlər (765): saxlamaq, city="Naməlum"
- **Qərar:** left join, `city="Naməlum"`; ümumi gəlirdə saxladım, şəhər × ay pivotundan çıxardım.
- **Rədd edilən alternativ:** inner join (sətirləri silmək) - 17,925.50 AZN completed gəliri itərdi.
- **Səbəb:** Sifariş mövcuddur və məbləği düzgündür, yalnız müştəri məlumatı yoxdur. Şəhəri olmadığı üçün şəhər pivotuna qoymaq olmaz.

## 6. Müştəri dublikatı: birləşdirmədən əvvəl sil, `validate="m:1"` işlət
- **Qərar:** 33 təkrar sətir silindi, sonra birləşdirmə.
- **Rədd edilən alternativ:** `validate` olmadan birləşdirmək - 901 artıq sətir və +22,347.65 AZN (+1.59%) şişmiş gəlir.
- **Səbəb:** validate səhvi tez tutur.

## 7. Şəhər adları: lüğət ilə standartlaşdırmaq
- **Qərar:** `strip + NFC + casefold` sonra lüğət (11 variant → 4 şəhər).
- **Rədd edilən alternativ:** fuzzy matching (məs. rapidfuzz) - 11 variant az və məlumdur, lüğət izah olunan və yoxlanan həlldir.

## 8. (b) üçün sifariş seçimi
- **Qərar:** əsas cavab bütün təmiz sifarişlər üzrə (9 gün); completed-only (19 gün) əlavə göstərildi.
- **Səbəb:** Tapşırıq "1-ci və 2-ci sifariş" deyir, status məhdudiyyəti yalnız 4(a)-da var.
