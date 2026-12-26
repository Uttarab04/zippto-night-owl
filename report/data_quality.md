# Data quality log

| Step | Rows affected | Rows remaining |
| --- | --- | --- |
| Raw rows | - | 340249 |
| City spellings mapped to 4 cities | 102359 | 340249 |
| UTC timestamps converted to IST (+5:30) | 102224 | 340249 |
| Duplicates removed (order_id + status) | 3702 | 336547 |
| Test orders removed (after de-dup) | 900 | 335647 |
| Refund rows moved onto their order | 10005 | 325642 |
| Cancelled orders excluded | 8661 | 316981 |
