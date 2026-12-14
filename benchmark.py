"""pandas vs Polars: nəticə müqayisəsi + icra müddəti (3 ölçmənin ortası = median)."""
import time, statistics, json
import numpy as np, pandas as pd
import cleaning_pandas as P
import cleaning_polars as L

def timeit(fn, n=3):
    ts = []
    for _ in range(n):
        t = time.perf_counter(); fn(); ts.append(time.perf_counter() - t)
    return ts

pd_res = P.run()[1]
pl_res = L.run()
long_pd = pd_res.stack().reset_index(); long_pd.columns = ["city", "ay", "gəlir"]
long_pd = long_pd.sort_values(["city", "ay"]).reset_index(drop=True)
long_pl = pd.DataFrame(pl_res.to_dict(as_series=False)).sort_values(["city", "ay"]).reset_index(drop=True)
same = (len(long_pd) == len(long_pl) and (long_pd.city == long_pl.city).all() and (long_pd.ay == long_pl.ay).all()
        and np.allclose(long_pd["gəlir"], long_pl["gəlir"], atol=0.011))
print("Nəticələr eynidir:", same, "| hüceyrə sayı:", len(long_pd), "| max fərq:", float((long_pd["gəlir"] - long_pl["gəlir"]).abs().max()))
tp, tl = timeit(P.run), timeit(L.run)
out = {"pandas_s": [round(x, 3) for x in tp], "polars_s": [round(x, 3) for x in tl],
       "pandas_median_s": round(statistics.median(tp), 3), "polars_median_s": round(statistics.median(tl), 3),
       "speedup_x": round(statistics.median(tp) / statistics.median(tl), 1)}
print(json.dumps(out, indent=1))
json.dump(out, open("benchmark_result.json", "w"), indent=1)
