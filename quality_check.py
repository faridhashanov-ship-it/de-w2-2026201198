"""6 keyfiyyət ölçüsü üzrə XAM datada problem sayları -> quality_dimensions.csv"""
import unicodedata, pandas as pd, numpy as np
ID = 2026201198
o = pd.read_csv(f"orders_{ID}.csv"); c = pd.read_json(f"customers_{ID}.jsonl", lines=True)
a = o.amount; la = np.log(a[a > 0]); med = la.median(); mad = (la - med).abs().median()
thr = np.exp(med + 5 * 1.4826 * mad)
d = pd.to_datetime(o.order_date, format="%d.%m.%Y")
nfc_diff = int((c.city != c.city.map(lambda s: unicodedata.normalize("NFC", s))).sum())
rows = [
 ("tamlıq", "orders.amount='N/A' (boş)", int(a.isna().sum()), "isna().sum()"),
 ("tamlıq", "customers.email boş", int(c.email.isna().sum()), "isna().sum()"),
 ("unikallıq", "orders tam təkrar sətir", int(o.duplicated().sum()), "duplicated().sum()"),
 ("unikallıq", "customers təkrar sətir (customer_id təkrarı)", int(c.duplicated().sum()), "duplicated().sum()"),
 ("düzgünlük", "amount mənfi", int((a < 0).sum()), "(amount<0).sum()"),
 ("ardıcıllıq", "status 'Completed' (böyük hərflə)", int((o.status == "Completed").sum()), "value_counts()"),
 ("ardıcıllıq", "city: standart olmayan yazılış (Bakı/Gəncə/Sumqayıt/Lənkəran xaricində)", int((~c.city.isin(["Bakı", "Gəncə", "Sumqayıt", "Lənkəran"])).sum()), "value_counts(): 11 variant"),
 ("ardıcıllıq", "phone: 3 fərqli format", int((~c.phone.str.startswith("+994")).sum()) , "str.startswith: +994 olmayan"),
 ("ardıcıllıq", "orders.customer_id customers-də yoxdur (referans bütövlüyü)", int((~o.customer_id.isin(c.customer_id)).sum()), "isin() / merge indicator"),
 ("vaxtında olma", "order_date 2026-dan kənar (15.03.2027, gələcək)", int((d.dt.year != 2026).sum()), "dt.year != 2026"),
 ("dəqiqlik", f"amount outlier (> {thr:.0f}, təxminən x500)", int((a > thr).sum()), "log-miqyas robust 5-sigma"),
 ("yoxlama", f"city NFC fərqi (unicode normalizasiya) - problem YOXDUR", nfc_diff, "unicodedata.normalize('NFC')"),
]
q = pd.DataFrame(rows, columns=["ölçü", "problem", "say_xam_datada", "necə_yoxlandı"])
q.to_csv("quality_dimensions.csv", index=False, encoding="utf-8-sig"); print(q.to_string())
print("unique cities raw:", c.city.nunique(), "| phone formats:", c.phone.str.extract(r"^(\+994 |050-|\(055\) )")[0].value_counts().to_dict())
