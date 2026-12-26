from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="Zippto Night Owl", layout="wide")

@st.cache_data
def load():
    cols = ["order_id","customer_id","store_id","city","created_ist","week","hr","hour_band","daypart",
            "experiment_group","gmv","refund","net_revenue","rider_cost","packaging","store_cost",
            "promised_minutes","delivered_minutes"]
    d = pd.read_parquet(ROOT/"data/order_econ.parquet", columns=cols)
    d["week"] = pd.to_datetime(d.week).dt.date
    d["on_time"] = (d.delivered_minutes <= d.promised_minutes).astype(int)
    d["margin"] = d.net_revenue - d.rider_cost - d.packaging - d.store_cost
    return d

d = load()
st.title("Are late-night orders making or losing money?")
st.caption("Cleaned, delivered orders. Times are IST. Night is 00:00 to 04:00; night delivery launched on 28 Sep 2026.")

with st.sidebar:
    st.header("Filters")
    weeks = sorted(d.week.unique())
    start, end = st.select_slider("Weeks (week starting)", weeks, value=(weeks[8], weeks[-1]))
    def pick(label, col):
        options = sorted(d[col].dropna().unique())
        return st.multiselect(label, options, placeholder="All")
    chosen = {c: pick(l, c) for l, c in [("City","city"), ("Hour band","hour_band"), ("Experiment group","experiment_group")]}

f = d[(d.week >= start) & (d.week <= end)]
for col, values in chosen.items():
    if values:
        f = f[f[col].isin(values)]
if f.empty:
    st.info("No orders match these filters. Widen the week range or clear a filter.")
    st.stop()

def summary(x, by):
    g = x.groupby(by)
    out = g.agg(orders=("order_id","size"), gmv=("gmv","sum"), aov=("gmv","mean"),
                margin_per_order=("margin","mean"), total_margin=("margin","sum"), on_time_pct=("on_time","mean"))
    n = x.groupby([by, "customer_id"]).size()
    out["repeat_rate_pct"] = (n >= 2).groupby(level=0).mean() * 100
    out["on_time_pct"] *= 100
    return out.round(2).reset_index()

k = st.columns(6)
per_customer = f.groupby("customer_id").size()
k[0].metric("Orders", f"{len(f):,}")
k[1].metric("GMV", f"₹{f.gmv.sum()/1e7:,.2f} cr")
k[2].metric("Average order value", f"₹{f.gmv.mean():,.0f}")
k[3].metric("Margin per order", f"₹{f.margin.mean():,.2f}")
k[4].metric("Repeat rate", f"{(per_customer >= 2).mean()*100:.1f}%")
k[5].metric("On time", f"{f.on_time.mean()*100:.1f}%")
st.caption("Margin is net revenue minus rider, packaging and night store cost, before refunds. "
           "Repeat rate is the share of customers with 2 or more orders in the selection. "
           "Night orders are promised in 15 minutes and day orders in 10.")

overview, drill, experiment = st.tabs(["Overview", "Drill down", "Experiment"])

with overview:
    st.subheader("Night against day")
    st.dataframe(summary(f, "daypart"), hide_index=True, width="stretch")
    st.subheader("Margin per order by hour of day (₹)")
    st.bar_chart(f.groupby("hr").margin.mean(), x_label="Hour (IST)", y_label="₹ per order")
    st.subheader("Weekly margin per order, night and day (₹)")
    st.line_chart(f.pivot_table(index="week", columns="daypart", values="margin", aggfunc="mean"))
    st.subheader("By city")
    st.dataframe(summary(f, "city"), hide_index=True, width="stretch")

with drill:
    st.write("Choose a city, then a store, then an hour to see the orders behind the numbers.")
    city = st.selectbox("City", sorted(f.city.unique()))
    c = f[f.city == city]
    st.dataframe(summary(c, "store_id"), hide_index=True, width="stretch")
    store = st.selectbox("Store", sorted(c.store_id.unique()))
    s = c[c.store_id == store]
    st.dataframe(summary(s, "hr"), hide_index=True, width="stretch")
    hour = st.selectbox("Hour (IST)", sorted(s.hr.unique()))
    rows = s[s.hr == hour].sort_values("created_ist", ascending=False)
    st.caption(f"Latest {min(len(rows), 500):,} of {len(rows):,} orders")
    st.dataframe(rows[["order_id","created_ist","gmv","refund","net_revenue","rider_cost","packaging",
                       "store_cost","margin","delivered_minutes","promised_minutes"]].head(500).round(2),
                 hide_index=True, width="stretch")

with experiment:
    st.write("Free night delivery against a ₹25 fee. This tab covers all assigned users since launch "
             "and does not change with the filters.")
    w = pd.read_csv(ROOT/"report/experiment_weekly.csv").set_index("week")
    st.subheader("Night orders per assigned user")
    st.line_chart(w[["free","control"]], x_label="Week since launch")
    st.subheader("Lift from free delivery, with 95% interval (%)")
    st.line_chart(w[["lift_pct","ci_low","ci_high"]], x_label="Week since launch")
    st.write("The lift was about 37% in week 1 and about 0% in week 8.")
