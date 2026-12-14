"""Həftə 2 - Polars lazy API: təmizləmə + 4(a) pivot. İstifadə: python cleaning_polars.py"""
import math
import polars as pl

ID = 2026201198
CITY_MAP = {"baki": "Bakı", "bakı": "Bakı", "baku": "Bakı", "gence": "Gəncə", "gəncə": "Gəncə", "ganja": "Gəncə",
            "sumgait": "Sumqayıt", "sumqayıt": "Sumqayıt", "lankaran": "Lənkəran", "lənkəran": "Lənkəran"}
K = 5 * 1.4826


def build():
    cust = (pl.scan_ndjson(f"customers_{ID}.jsonl").unique(maintain_order=True)
            .with_columns(pl.col("city").str.strip_chars().str.to_lowercase().replace_strict(CITY_MAP).alias("city"))
            .select("customer_id", "city"))
    orders = (pl.scan_csv(f"orders_{ID}.csv", null_values=["N/A"])
              .unique(maintain_order=True)
              .filter(pl.col("amount").is_not_null())
              .filter(pl.col("amount") > 0)
              .with_columns(pl.col("order_date").str.to_date("%d.%m.%Y"))
              .filter(pl.col("order_date").dt.year() == 2026)
              .with_columns(pl.col("amount").log().alias("la"))
              .with_columns((pl.col("la") - pl.col("la").median()).abs().median().alias("mad"),
                            pl.col("la").median().alias("med"))
              .filter(pl.col("la") <= pl.col("med") + K * pl.col("mad"))
              .with_columns(pl.col("status").str.to_lowercase())
              .select("order_id", "customer_id", "order_date", "status", "amount"))
    merged = orders.join(cust, on="customer_id", how="left", validate="m:1").with_columns(pl.col("city").fill_null("Naməlum"))
    pivot = (merged.filter((pl.col("status") == "completed") & (pl.col("city") != "Naməlum"))
             .with_columns(pl.col("order_date").dt.month().alias("ay"))
             .group_by("city", "ay").agg(pl.col("amount").sum().round(2).alias("gəlir"))
             .sort("city", "ay"))
    return merged, pivot


def run():
    merged, pivot = build()
    return pivot.collect()


if __name__ == "__main__":
    merged, pivot = build()
    print("=== explain(optimized=True) ===")
    print(pivot.explain(optimized=True))
    p = pivot.collect()
    print("clean rows:", merged.select(pl.len()).collect().item())
    wide = p.pivot(on="ay", index="city", values="gəlir").select("city", *[str(i) for i in range(1, 13)]).sort("city")
    print(wide)
    wide.write_csv("pivot_city_month_polars.csv")
