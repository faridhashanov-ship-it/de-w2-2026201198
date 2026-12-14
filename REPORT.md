# REPORT - Həftə 2 (Tələbə ID: 2026201198, Qrup M656a)

Ad: Fərid Həsənov · Data: `python gen_w2.py 2026201198`

## 1. Sətir sayları
| | Başlanğıc | Son |
|---|---:|---:|
| orders | 61,567 | 60,468 |
| customers | 2,231 | 2,198 |

Orders-dən cəmi 1,099 sətir atıldı (təmizləmə sırası ilə; hər sətir yalnız bir addımda sayılır).

## 2. Atılan sətir qrupları və səbəbləri
| Addım | Atılan | Səbəb |
|---|---:|---|
| O1 tam təkrar sətir | 369 | Eyni sətir ikinci dəfə yazılıb, order_id təkrarlanır; sifariş iki dəfə sayılardı |
| O2 amount = "N/A" | 185 | Məbləği bilmirik; median ilə doldurmaq uydurma rəqəm olardı (DECISIONS.md #1) |
| O3 mənfi amount | 296 | Qaytarma statusu/sütunu yoxdur; işarəni düzəltmək fərziyyədir (DECISIONS.md #2) |
| O4 tarix 15.03.2027 | 117 | Datanın bütün tarixləri 2026-dır; 2027 gələcək tarixdir, vaxtında olma pozuntusu |
| O5 outlier | 132 | Həd 1,852.94 AZN-dən yuxarı (aşağıda bölmə 4) |

Customers: 33 təkrar sətir atıldı (2231 → 2198). Əlavə olaraq status (15,119 sətir), şəhər (1,344 sətir), telefon (2,198 sətir) standartlaşdırıldı - sətir atılmadı.

## 3. Tanıma - 3 şübhəli məqam
1. `status` 4 dəyər göstərir: completed 15,457 / Completed 15,393 / new 15,363 / cancelled 15,354 - eyni status iki cür yazılıb.
2. `amount` min = -375.42, max = 132,370.00, median = 33.23 - mənfi və median-dan minlərlə dəfə böyük dəyərlər var; 186 dəyər "N/A".
3. `customers`: 2,231 sətir, amma yalnız 2,198 unikal customer_id; `city` 4 şəhər əvəzinə 11 yazılışdadır; orders-də customer_id 2,228-ə qədər gedir (customers-də max 2,198).

## 4. Outlier qərarı - silindi
Məbləğlər log-miqyasda normal paylanma kimi davranır (median ≈ 33 AZN). Robust (median/MAD) 5-sigma həddi **1,852.94 AZN**. Həddin üstündə 132 sətir var, cəmi 3,169,915 AZN; qalan 60,468 sətirin cəmi isə 2,774,319 AZN-dir (bütün statuslar), yəni 0.2% sətir ümumi məbləği 2 dəfədən çox şişirdərdi. Paylanmada boşluq da var: təbii maksimum ≈ 1,029 AZN, ondan sonrakı dəyərlər 1,705, 2,565, 3,935 ... kimi sıçrayır. Saxlasaydıq, bir neçə sifariş şəhər × ay cədvəlini tamamilə dəyişərdi. Düzəltmə (÷500) etmədim, çünki bunun səbəbini sübut edə bilmirəm.

## 5. Birləşdirmə
- Əvvəlcə customers dublikatları silindi (33), sonra `merge(..., how="left", validate="m:1", indicator=True)`.
- Dublikat silinməsəydi `validate="m:1"` **MergeError** verir. Zorla birləşdirsək: +901 artıq sətir və completed gəlir 1,426,040.96 (doğru: 1,403,693.31), yəni **+22,347.65 AZN (+1.59%)** şişmə.
- Müştərisi tapılmayan sifarişlər: **765** (təmizləmədən sonra; xam datada 781), 30 müştəri ID-si (2199-2228). Sildim?  Xeyr: `city="Naməlum"` yazdım, ümumi gəlirdə saxladım (completed olanların gəliri 17,925.50 AZN), amma şəhər pivotuna salmadım (DECISIONS.md #5).

## 6. Analitik cədvəllər
**(a) Şəhər × ay gəliri (yalnız completed, AZN, şəhəri məlum)**

| Şəhər | Yan | Fev | Mar | Apr | May | İyn | İyl | Avq | Sen | Okt | Noy | Dek |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bakı | 29,941.42 | 30,527.16 | 30,215.65 | 27,207.51 | 27,832.00 | 31,263.82 | 30,247.27 | 26,082.78 | 31,875.29 | 30,666.00 | 31,586.00 | 26,797.32 |
| Gəncə | 25,326.43 | 31,089.82 | 28,159.73 | 28,128.24 | 26,622.87 | 28,221.41 | 29,024.73 | 30,268.25 | 29,523.14 | 29,325.08 | 28,303.91 | 28,233.13 |
| Lənkəran | 29,562.06 | 30,773.32 | 26,645.23 | 32,445.40 | 29,705.81 | 27,530.08 | 33,611.70 | 27,080.09 | 31,909.90 | 27,781.90 | 27,666.57 | 31,510.75 |
| Sumqayıt | 27,383.16 | 26,376.76 | 29,156.97 | 26,439.20 | 28,267.69 | 25,738.03 | 28,094.55 | 26,814.96 | 30,354.56 | 29,364.36 | 27,722.78 | 27,363.02 |
| **Cəmi** | **112,213.07** | **118,767.06** | **114,177.58** | **114,220.35** | **112,428.37** | **112,753.34** | **120,978.25** | **110,246.08** | **123,662.89** | **117,137.34** | **115,279.26** | **113,904.22** |

**(b) 1-ci və 2-ci sifariş arasındakı günlərin medianı:** **9 gün** (2,228 müştəri, bütün təmiz sifarişlər). Yalnız completed sifarişlərlə: 19 gün.

**(c) Ən çox gəlir:** ay - **Sentyabr** (123,662.89 AZN, 4 şəhər cəmi); şəhər - **Lənkəran** (356,222.81 AZN); ən böyük tək xana - Lənkəran, iyul (33,611.70 AZN).

## 7. pandas vs Polars (lazy)
Nəticələr eynidir (48 xana, max fərq 0.0; təmizlənmiş sətir sayı hər ikisində 60,468).

| | 1-ci | 2-ci | 3-cü | Ortası (median) |
|---|---:|---:|---:|---:|
| pandas | 0.122 s | 0.12 s | 0.117 s | **0.12 s** |
| Polars lazy | 0.021 s | 0.018 s | 0.018 s | **0.018 s** |

Polars ≈ **6.6x** sürətlidir (oxuma daxil, bütün pipeline). Ölçmə mühiti: 1 CPU, Linux; öz kompüterinizdə `python benchmark.py` ilə yenidən ölçüb bu cədvəli yeniləyin. `explain(optimized=True)` çıxışı `polars_out.txt` faylındadır. Optimizator `amount IS NOT NULL AND amount > 0` filtrini birbaşa CSV oxuyarkən (SELECTION) tətbiq etdi və təkrarlanan ifadələri (`CSER`) bir dəfə hesabladı; `city != "Naməlum"` filtri join-dan sonra qalır.

## 8. Sınadığım məsləhətlər
- `df.sample(15, random_state=1)`: head() yalnız sətirlərin başını göstərir, təsadüfi sətirlər isə 2027 tarixi və şəhər variantlarını daha tez göstərdi.
- `unicodedata.normalize("NFC")`: şəhər sütununda 0 sətir fərqləndi, yəni gizli unicode problemi yoxdur; problem yalnız hərf registri/yazılışdadır (Gence, BAKU, " Bakı ").
- `lf.explain(optimized=True)`: Polars filtri CSV oxumasına itələdi, sətir sayı dəyişmədi.
