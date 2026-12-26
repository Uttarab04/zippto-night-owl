"""Run from the repo root: python src/build.py  (raw CSVs and cost_sheet.json go in data/raw/)"""
import json, re
from pathlib import Path
import duckdb, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT, REP = ROOT/"data/raw", ROOT/"data", ROOT/"report"
con = duckdb.connect()
load = lambda name, f, extra="": con.execute(f"CREATE TABLE {name} AS SELECT * FROM read_csv_auto('{RAW/f}'{extra})")
load("raw_orders", "orders.csv", ", types={'created_at':'VARCHAR'}")
load("stores", "stores.csv"); load("customers", "customers.csv")
load("assignment", "experiment_assignment.csv"); load("rider_cost", "cost_rider_by_hour.csv")
params = json.loads((RAW/"cost_sheet.json").read_text()); params.pop("notes")
con.register("p_df", pd.DataFrame([params])); con.execute("CREATE TABLE params AS SELECT * FROM p_df")
for f in ["01_clean.sql", "02_economics.sql"]:
    con.execute((ROOT/"sql"/f).read_text())

def md(df):
    rows = [list(df.columns)] + [["---"]*len(df.columns)] + df.astype(str).values.tolist()
    return "\n".join("| " + " | ".join(r) + " |" for r in rows)

# Answer table
text = (ROOT/"sql/03_questions.sql").read_text()
blocks = re.split(r"^-- Q(\d+): (.*)$", text, flags=re.M)[1:]
out = ["# Answer table"]
for n, title, sql in zip(blocks[::3], blocks[1::3], blocks[2::3]):
    res = con.execute(sql).df()
    out.append(f"## Q{n}. {title}\n\n{md(res)}\n\n```sql\n{sql.strip()}\n```")
    print(n, res.to_dict("records"))
(REP/"answers.md").write_text("\n\n".join(out))

# Data quality log
q = lambda s: con.execute(s).fetchone()[0]
steps = pd.DataFrame([
 ("Raw rows", "-", q("select count(*) from raw_orders")),
 ("City spellings mapped to 4 cities", q("select count(*) from raw_orders where city not in ('Bengaluru','Mumbai','Gurugram','Hyderabad')"), q("select count(*) from std")),
 ("UTC timestamps converted to IST (+5:30)", q("select count(*) from raw_orders where created_at like '%Z'"), q("select count(*) from std")),
 ("Duplicates removed (order_id + status)", q("select (select count(*) from std)-(select count(*) from dedup)"), q("select count(*) from dedup")),
 ("Test orders removed (after de-dup)", q("select count(*) from dedup where is_test"), q("select count(*) from real_rows")),
 ("Refund rows moved onto their order", q("select count(*) from real_rows where status='REFUNDED'"), q("select count(*) from real_rows where status<>'REFUNDED'")),
 ("Cancelled orders excluded", q("select count(*) from real_rows where status='CANCELLED'"), q("select count(*) from orders_clean")),
], columns=["Step", "Rows affected", "Rows remaining"])
(REP/"data_quality.md").write_text("# Data quality log\n\n" + md(steps) + "\n")
print(steps.to_string(index=False))

for t, f in [("margin_city","margin_city"), ("margin_hour_band","margin_hour_band")]:
    d = con.execute(f"select * from {t} order by 1,2").df().round(2); d.to_csv(REP/f"{f}.csv", index=False); print(d.to_string(index=False))
con.execute(f"COPY order_econ TO '{OUT/'order_econ.parquet'}' (FORMAT parquet, COMPRESSION zstd)")
con.execute(f"COPY store_nights TO '{OUT/'store_nights.parquet'}' (FORMAT parquet)")
print("empty store-nights", q("select count(*) from store_nights s where not exists (select 1 from orders_clean o where o.store_id=s.store_id and o.order_date=s.night and o.daypart='night')"), "of", q("select count(*) from store_nights"), q("select max(order_date) from orders_clean"))
