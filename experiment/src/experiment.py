"""Free delivery vs control. Run after src/build.py:  python src/experiment.py"""
import numpy as np, pandas as pd
from scipy import stats

o = pd.read_parquet("data/order_econ.parquet")
a = pd.read_csv("data/raw/experiment_assignment.csv")
c = pd.read_csv("data/raw/customers.csv")
u = a.merge(c, on="customer_id").set_index("customer_id")
T = (u.experiment_group == "free_delivery").values
o["var_margin"] = o.net_revenue - o.rider_cost - o.packaging          # excludes fixed store cost
o["cm_ref"] = o.var_margin - o.refund
night = o.since_launch & (o.daypart == "night")
day = o.since_launch & (o.daypart == "day")

def per_user(mask, col=None):
    g = o[mask].groupby("customer_id")
    s = g[col].sum() if col else g.size()
    return s.reindex(u.index, fill_value=0).astype(float).values

def diff(x):
    t, k = x[T], x[~T]
    d = t.mean() - k.mean()
    se = np.sqrt(t.var(ddof=1)/len(t) + k.var(ddof=1)/len(k))
    return t.mean(), k.mean(), d, d-1.96*se, d+1.96*se, 2*stats.norm.sf(abs(d/se))

def ratio(num, den):
    """Per-order metric when users are randomised: delta method."""
    out = []
    for m in (T, ~T):
        x, y = num[m], den[m]; r = x.sum()/y.sum()
        out.append((r, np.var(x-r*y, ddof=1)/len(x)/y.mean()**2))
    (t, vt), (k, vk) = out; d = t-k; se = np.sqrt(vt+vk)
    return t, k, d, d-1.96*se, d+1.96*se, 2*stats.norm.sf(abs(d/se))

n = per_user(night)
rows = {
 "Night conversion (% of users with 1+ night order)": diff(100*(n > 0)),
 "Night orders per user": diff(n),
 "Night AOV (Rs)": ratio(per_user(night, "gmv"), n),
 "Night margin per order, before store cost (Rs)": ratio(per_user(night, "var_margin"), n),
 "Night margin per order, store cost allocated (Rs)": ratio(per_user(night, "var_margin")-per_user(night, "store_cost"), n),
 "Night margin per user, before store cost (Rs)": diff(per_user(night, "var_margin")),
 "Day orders per user": diff(per_user(day)),
 "Total margin per user, before store cost (Rs)": diff(per_user(o.since_launch, "var_margin")),
 "Total margin per user, after refunds (Rs)": diff(per_user(o.since_launch, "cm_ref")),
}
res = pd.DataFrame(rows, index=["free", "control", "diff", "ci_low", "ci_high", "p"]).T

pre = ~o.since_launch
bal = pd.DataFrame({
 "Pre-launch orders per user": diff(per_user(pre)),
 "Pre-launch GMV per user": diff(per_user(pre, "gmv")),
 "Pre-launch margin per user": diff(per_user(pre, "var_margin")),
 **{f"Share in {x}": diff((u.city == x).values.astype(float)) for x in sorted(u.city.unique())},
}, index=["free", "control", "diff", "ci_low", "ci_high", "p"]).T
srm_p = stats.chisquare([T.sum(), (~T).sum()]).pvalue

weekly = []
for i, w in enumerate(sorted(o[o.since_launch].week.unique()), 1):
    t, k, d, lo, hi, p = diff(per_user(night & (o.week == w)))
    weekly.append((i, t, k, 100*d/k, 100*lo/k, 100*hi/k))
weekly = pd.DataFrame(weekly, columns=["week", "free", "control", "lift_pct", "ci_low", "ci_high"])
# novelty test: per-user slope of weekly night orders, free vs control
wk = o[night].groupby(["customer_id", "week"]).size().unstack(fill_value=0).reindex(u.index, fill_value=0)
x = np.arange(wk.shape[1]) - (wk.shape[1]-1)/2
slope = diff(wk.values @ x / (x @ x))

def md(df):
    df = df.reset_index()
    rows = [list(df.columns), ["---"]*df.shape[1]] + df.astype(str).values.tolist()
    return "\n".join("| " + " | ".join(r) + " |" for r in rows)
txt = f"""# Experiment readout: free night delivery vs control
Users: free {T.sum()}, control {(~T).sum()}. Sample-ratio check p = {srm_p:.3f}.
All assigned users are included, also those who never ordered. Intervals are 95%.

## Randomisation balance
{md(bal.round(4))}

## Effects since launch
{md(res.round(4))}

## Novelty: weekly lift in night orders per user
{md(weekly.round(2).set_index("week"))}

Difference in weekly slope (free minus control): {slope[2]:.5f} orders per user per week, 95% CI {slope[3]:.5f} to {slope[4]:.5f}, p = {slope[5]:.3f}.
"""
open("report/experiment.md", "w").write(txt)
weekly.round(3).to_csv("report/experiment_weekly.csv", index=False)
print(txt)
o2 = o[night]; print(o2.groupby("experiment_group").var_margin.sum(), o2.store_cost.sum())
