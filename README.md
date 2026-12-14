# de-w2-2026201198 — Həftə 2: Çirkli datanın təmizlənməsi

Tələbə: Fərid Həsənov · ID: 2026201198 · Qrup: M656a

```bash
pip install pandas polars
python gen_w2.py 2026201198      # xam data (Git-ə yüklənmir)
python explore.py                # 1. Tanıma
python quality_check.py          # 6 keyfiyyət ölçüsü -> quality_dimensions.csv
python cleaning_pandas.py        # təmizləmə + birləşdirmə + analitika -> cleaning_log.csv, pivot_city_month_pandas.csv
python cleaning_polars.py        # Polars lazy: təmizləmə + 4(a), explain()
python benchmark.py              # nəticə müqayisəsi + 3 ölçmənin ortası
```
Hesabat: `REPORT.md` · Qərarlar: `DECISIONS.md` · AI: `AI_USAGE.md`
