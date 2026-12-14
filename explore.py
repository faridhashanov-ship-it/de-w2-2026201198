import pandas as pd
ID=2026201198
o=pd.read_csv(f"orders_{ID}.csv"); c=pd.read_json(f"customers_{ID}.jsonl",lines=True)
for n,d in [("orders",o),("customers",c)]:
    print("=====",n,d.shape); d.info(); print(d.isna().sum())
print(o.status.value_counts()); print(c.city.value_counts())
print(o.amount.map(type).value_counts())
a=pd.to_numeric(o.amount,errors="coerce")
print("NA str:",(a.isna()&o.amount.notna()).sum(),"neg:",(a<0).sum(),"max",a.max(), a.describe())
print("dup order rows:",o.duplicated().sum(),"dup order_id:",o.order_id.duplicated().sum())
print("dup cust rows:",c.duplicated().sum(),"dup cust id:",c.customer_id.duplicated().sum(), "n_cust",c.customer_id.nunique())
d=pd.to_datetime(o.order_date,format="%d.%m.%Y"); print("future:",(d>"2026-12-14").sum(), d.max())
print("orphan:",(~o.customer_id.isin(c.customer_id)).sum(), o.customer_id.max())
print(o.sample(15,random_state=1))
