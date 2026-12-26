# AI judgment log
- **Where AI helped:** profiling the raw files, writing the cleaning and margin SQL.
- **How it was checked:** all 3,702 duplicate pairs have identical IST times after conversion; delivered count, night share and margins were recomputed in pandas (`src/crosscheck.py`).
- **Where it was wrong:** an AI-written break-even check split night orders by experiment group but divided each group by ALL 896 store-nights. It showed about 15-18 orders per store-night, against about 33 in reality. Caught on reading the output; removed.
