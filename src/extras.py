"""Decision checks and bonus analysis. Run after src/build.py."""
import pandas as pd, numpy as np
from scipy import stats
o = pd.read_parquet("data/order_econ.parquet")
a = pd.read_csv("data/raw/experiment_assignment.csv")
o["vm"] = o.net_revenue - o.rider_cost - o.packaging
post = o[o.since_launch]; n = post[post.daypart=="night"]
out = []
def show(t, d):
    out.append(f"## {t}\n\n```\n{d.to_string()}\n```")

s = n.groupby(["city","store_id"]).agg(orders=("vm","size"), var=("vm","sum"), store=("store_cost","sum"))
s["cm_po"] = (s["var"]-s.store)/s.orders; s["orders_per_night"] = s.orders/56
show("Night margin by store", s.round(1))

g = n.groupby(["city","experiment_group"]).vm.agg(["mean","size"])
users = a.merge(pd.read_csv("data/raw/customers.csv"), on="customer_id").groupby(["city","experiment_group"]).size()
allu = users.groupby(level=0).sum()
sc = {}
for grp in ["control","free_delivery"]:
    x = g.xs(grp, level=1); vol = x["size"]/users.xs(grp, level=1)*allu
    cost = n.groupby("city").store_cost.sum()
    sc[grp] = pd.DataFrame({"orders": vol, "margin_total": x["mean"]*vol-cost, "margin_po": x["mean"]-cost/vol,
                            "extra_fee_to_break_even": (cost/vol-x["mean"]).clip(lower=0)})
    show(f"Scenario: every user on {grp} terms (8 weeks)", sc[grp].round(1))
    out.append(f"Total: orders {vol.sum():,.0f}, margin Rs {sc[grp].margin_total.sum():,.0f}")

w = n.groupby("week").agg(orders=("vm","size"), users=("customer_id","nunique"), margin_po=("vm","size"))
w["margin_po"] = (n.groupby("week").vm.sum()-n.groupby("week").store_cost.sum())/w.orders
show("Weekly night trend", w.round(1))
wg = n.groupby(["week","experiment_group"]).customer_id.nunique().unstack(); show("Weekly night customers by group", wg)
first = n.groupby("customer_id").week.min(); co = first[first==first.min()].index
ret = n[n.customer_id.isin(co)].groupby("week").customer_id.nunique()/len(co)*100
show(f"Week-1 night cohort ({len(co)} users): % ordering at night in each week", ret.round(1))

# Bonus: do night users order more in the day too? Difference-in-differences
u = a.set_index("customer_id")
night_users = u.index.isin(n.customer_id.unique())
d = o[o.daypart=="day"]
pre = d[~d.since_launch].groupby("customer_id").size().reindex(u.index, fill_value=0)/8
aft = d[d.since_launch].groupby("customer_id").size().reindex(u.index, fill_value=0)/8
ch = (aft-pre).values; t, c = ch[night_users], ch[~night_users]
diff = t.mean()-c.mean(); se = np.sqrt(t.var(ddof=1)/len(t)+c.var(ddof=1)/len(c))
tab = pd.DataFrame({"users":[len(t),len(c)], "day_orders_per_week_before":[pre[night_users].mean(), pre[~night_users].mean()],
                    "after":[aft[night_users].mean(), aft[~night_users].mean()]}, index=["night users","others"])
show("Bonus: day orders, night users vs others", tab.round(4))
out.append(f"Difference in change: {diff:.4f} day orders per user per week (95% CI {diff-1.96*se:.4f} to {diff+1.96*se:.4f}). Observational: users chose to order at night.")
txt = "# Decision checks and bonus\n\n" + "\n\n".join(out)
open("report/extras.md","w").write(txt); print(txt)
