"""Həftə 2 - pandas ilə təmizləmə, birləşdirmə, analitik cədvəllər. İstifadə: python cleaning_pandas.py"""
import json, re, unicodedata
import numpy as np
import pandas as pd

ID = 2026201198
CITY_MAP = {"baki": "Bakı", "bakı": "Bakı", "baku": "Bakı", "gence": "Gəncə", "gəncə": "Gəncə", "ganja": "Gəncə",
            "sumgait": "Sumqayıt", "sumqayıt": "Sumqayıt", "lankaran": "Lənkəran", "lənkəran": "Lənkəran"}
OUTLIER_K = 5  # log-miqyasda robust (median/MAD) 5 sigma


def norm_phone(p: str) -> str:
    d = re.sub(r"\D", "", p)
    return "+" + (d if d.startswith("994") else "994" + d[1:])


def run(log=None, verbose=False):
    log = [] if log is None else log

    def step(name, before, after, affected, reason):
        log.append({"addım": name, "əvvəl_sətir": before, "sonra_sətir": after,
                    "təsir_edən_sətir": affected, "səbəb": reason})

    o = pd.read_csv(f"orders_{ID}.csv")            # "N/A" avtomatik NaN olur
    c = pd.read_json(f"customers_{ID}.jsonl", lines=True)
    stats = {"orders_raw": len(o), "customers_raw": len(c)}

    # ---------- MÜŞTƏRİLƏR ----------
    n = len(c); c = c.drop_duplicates()
    step("C1_müştəri_dublikat_sil", n, len(c), n - len(c), "Eyni customer_id və eyni məzmunlu təkrar sətirlər; birləşdirmədə sətir artımı yaradardı")
    n = len(c)
    key = c.city.map(lambda s: unicodedata.normalize("NFC", s).strip().casefold())
    new_city = key.map(CITY_MAP)
    assert new_city.notna().all()
    changed = (new_city != c.city).sum()
    c = c.assign(city=new_city)
    step("C2_şəhər_standartlaşdır", n, len(c), int(changed), "11 yazılış variantı 4 şəhərə gətirildi (strip + NFC + casefold + lüğət)")
    new_phone = c.phone.map(norm_phone)
    changed = (new_phone != c.phone).sum()
    c = c.assign(phone=new_phone)
    step("C3_telefon_standartlaşdır", n, len(c), int(changed), "3 format (+994 50 / 050- / (055)) vahid +994XXXXXXXXX formatına")
    step("C4_email_boş_saxla", n, len(c), int(c.email.isna().sum()), "Email analizdə istifadə olunmur; uydurma doldurmaq əvəzinə NULL saxlanıldı")
    stats["customers_clean"] = len(c)

    # ---------- SİFARİŞLƏR ----------
    n = len(o); o = o.drop_duplicates()
    step("O1_sifariş_dublikat_sil", n, len(o), n - len(o), "Tam eyni sətirlər (order_id təkrarlanır)")
    n = len(o); o = o[o.amount.notna()]
    step("O2_amount_boş_sil", n, len(o), n - len(o), "amount='N/A' - məbləği bilmədən gəliri hesablamaq olmaz; doldurmaq uydurma olardı")
    n = len(o); o = o[o.amount > 0]
    step("O3_mənfi_məbləğ_sil", n, len(o), n - len(o), "Mənfi məbləğ düzgün deyil (qaytarma statusu və ya sütunu yoxdur)")
    n = len(o)
    o = o.assign(order_date=pd.to_datetime(o.order_date, format="%d.%m.%Y"))
    o = o[o.order_date.dt.year == 2026]
    step("O4_tarix_2027_sil", n, len(o), n - len(o), "Sifariş tarixi data dövrünün (2026) xaricində - 15.03.2027 gələcək tarix")
    n = len(o)
    la = np.log(o.amount); med = la.median(); mad = (la - med).abs().median()
    thr = float(np.exp(med + OUTLIER_K * 1.4826 * mad))
    o = o[la <= med + OUTLIER_K * 1.4826 * mad]
    stats["outlier_threshold"] = thr
    step("O5_outlier_sil", n, len(o), n - len(o), f"Log-miqyasda robust 5-sigma həddi ({thr:.2f}) üzərindəki məbləğlər (təxminən x500 səhvi)")
    n = len(o); cnt = int((o.status != o.status.str.lower()).sum())
    o = o.assign(status=o.status.str.lower())
    step("O6_status_kiçik_hərf", n, len(o), cnt, "'Completed' və 'completed' eyni statusdur")
    stats["orders_clean"] = len(o)

    # ---------- BİRLƏŞDİRMƏ ----------
    n = len(o)
    m = o.merge(c[["customer_id", "city"]], on="customer_id", how="left", validate="m:1", indicator=True)
    orphan = int((m._merge == "left_only").sum())
    stats["orphan_orders"] = orphan; stats["orphan_customer_ids"] = int(m.loc[m._merge == "left_only", "customer_id"].nunique())
    m["city"] = m.city.fillna("Naməlum")
    step("M1_birləşdir_left_validate_m:1", n, len(m), orphan, "Müştərisi tapılmayan sifarişlər silinmədi, city='Naməlum' qeyd olundu (gəlir itməsin)")

    # ---------- ANALİTİKA ----------
    comp = m[(m.status == "completed")]
    comp_known = comp[comp.city != "Naməlum"]
    pivot = (comp_known.assign(ay=comp_known.order_date.dt.month)
             .pivot_table(index="city", columns="ay", values="amount", aggfunc="sum", fill_value=0).round(2))
    stats["completed_orders"] = len(comp); stats["completed_unknown_city_revenue"] = round(float(comp[comp.city == "Naməlum"].amount.sum()), 2)

    def gap(df):
        s = df.sort_values(["customer_id", "order_date", "order_id"])
        s["rn"] = s.groupby("customer_id").cumcount()
        a = s[s.rn == 0].set_index("customer_id").order_date; b = s[s.rn == 1].set_index("customer_id").order_date
        return (b - a.reindex(b.index)).dt.days
    g_all, g_comp = gap(m), gap(comp)
    stats["median_gap_all"] = float(g_all.median()); stats["customers_with_2plus_all"] = int(len(g_all))
    stats["median_gap_completed"] = float(g_comp.median()); stats["customers_with_2plus_completed"] = int(len(g_comp))
    month_tot = pivot.sum(); city_tot = pivot.sum(axis=1)
    stats["top_month"] = [int(month_tot.idxmax()), round(float(month_tot.max()), 2)]
    stats["top_city"] = [city_tot.idxmax(), round(float(city_tot.max()), 2)]
    stk = pivot.stack(); stats["top_cell"] = [stk.idxmax()[0], int(stk.idxmax()[1]), round(float(stk.max()), 2)]
    stats["total_revenue_known_city"] = round(float(pivot.values.sum()), 2)

    # "Maraqlı sual": müştəri dublikatı təmizlənməsəydi
    c_raw = pd.read_json(f"customers_{ID}.jsonl", lines=True)
    try:
        o.merge(c_raw[["customer_id", "city"]], on="customer_id", how="left", validate="m:1")
        stats["dup_validate"] = "keçdi"
    except Exception as e:
        stats["dup_validate"] = f"MergeError: {str(e)[:70]}"
    bad = o.merge(c_raw[["customer_id", "city"]], on="customer_id", how="left")
    bad_comp = bad[bad.status == "completed"]
    stats["dup_merge_rows"] = len(bad); stats["dup_merge_extra_rows"] = len(bad) - len(o)
    stats["dup_merge_completed_revenue"] = round(float(bad_comp.amount.sum()), 2)
    stats["true_completed_revenue_all_cities"] = round(float(comp.amount.sum()), 2)
    return stats, pivot, m, log


if __name__ == "__main__":
    stats, pivot, merged, log = run()
    pd.DataFrame(log).to_csv("cleaning_log.csv", index=False, encoding="utf-8-sig")
    pivot.to_csv("pivot_city_month_pandas.csv", encoding="utf-8-sig")
    merged.drop(columns="_merge").to_csv("orders_clean_merged.csv", index=False)
    print(pd.DataFrame(log).to_string()); print(pivot.to_string())
    print(json.dumps(stats, ensure_ascii=False, indent=1))
