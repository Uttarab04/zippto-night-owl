"""Recompute headline numbers in pandas, independently of the SQL."""
import numpy as np, pandas as pd
o = pd.read_csv("data/raw/orders.csv")
utc = o.created_at.str.endswith("Z")
o["ist"] = pd.to_datetime(o.created_at.str.replace("T"," ").str.rstrip("Z")) + pd.to_timedelta(np.where(utc,330,0), unit="m")
o = o.drop_duplicates(["order_id","status"])
o = o[~o.is_test]
d = o[(o.status=="DELIVERED")].copy()
print("delivered", len(d))
d = d[d.ist >= "2026-09-28"]
night = d.ist.dt.hour < 4
rider = d.ist.dt.hour.map(pd.read_csv("data/raw/cost_rider_by_hour.csv").set_index("hour").rider_cost_per_order)
var = .22*(d.gmv-d.discount) + d.delivery_fee - rider - 7
stores = pd.read_csv("data/raw/stores.csv").night_enabled.sum()
nights = d.ist.dt.date.nunique()
print("night share", round(100*night.mean(),2))
print("cm night", round((var[night].sum()-2300*stores*nights)/night.sum(),2), "cm day", round(var[~night].mean(),2))
