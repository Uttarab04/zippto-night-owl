# Answer table

## Q1. Delivered orders after cleaning (16 weeks)

| delivered_orders |
| --- |
| 316981 |

```sql
SELECT count(*) AS delivered_orders FROM orders_clean;
```

## Q2. Net GMV by city since launch, ranked

| city | net_gmv |
| --- | --- |
| Bengaluru | 32123771.74 |
| Mumbai | 29164027.49 |
| Gurugram | 17017372.66 |
| Hyderabad | 16815852.52 |

```sql
SELECT city, round(sum(gmv)-sum(refund),2) AS net_gmv FROM orders_clean WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
```

## Q3. Night share of orders since launch (%)

| night_share_pct |
| --- |
| 16.89 |

```sql
SELECT round(100.0*avg((daypart='night')::INT),2) AS night_share_pct FROM orders_clean WHERE since_launch;
```

## Q4. AOV (GMV), night vs day, since launch

| daypart | aov |
| --- | --- |
| night | 475.08 |
| day | 575.3 |

```sql
SELECT daypart, round(avg(gmv),2) AS aov FROM orders_clean WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q5. On-time %, night vs day, since launch

| daypart | on_time_pct |
| --- | --- |
| night | 80.31 |
| day | 66.58 |

```sql
SELECT daypart, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) AS on_time_pct FROM orders_clean WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q6. Contribution margin per order, night vs day, since launch

| daypart | cm_per_order |
| --- | --- |
| night | -21.52 |
| day | 97.17 |

```sql
SELECT daypart, round(sum(cm_total)/sum(orders),2) AS cm_per_order FROM margin_city GROUP BY 1 ORDER BY 1 DESC;
```

## Q7. City with the most negative contribution margin per night order

| city | night_cm_per_order |
| --- | --- |
| Hyderabad | -52.14 |
| Gurugram | -50.65 |
| Mumbai | -9.41 |
| Bengaluru | -1.77 |

```sql
SELECT city, round(cm_po,2) AS night_cm_per_order FROM margin_city WHERE daypart='night' ORDER BY cm_po;
```

## Q8. Night repeat rate (%)

| repeat_pct |
| --- |
| 85.72 |

```sql
SELECT round(100.0*avg((n>=2)::INT),2) AS repeat_pct FROM (SELECT customer_id, count(*) n FROM orders_clean WHERE since_launch AND daypart='night' GROUP BY 1);
```

## Q9. Refund rate (% of GMV), night vs day, since launch

| daypart | refund_rate_pct |
| --- | --- |
| night | 2.719 |
| day | 1.81 |

```sql
SELECT daypart, round(100.0*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM orders_clean WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q10. Duplicate rows removed

| duplicate_rows_removed |
| --- |
| 3702 |

```sql
SELECT (SELECT count(*) FROM std)-(SELECT count(*) FROM dedup) AS duplicate_rows_removed;
```

## Q11. Raw rows stamped in UTC

| utc_rows |
| --- |
| 102224 |

```sql
SELECT count(*) AS utc_rows FROM raw_orders WHERE created_at LIKE '%Z';
```

## Q12. Night orders per assigned user since launch, and % lift

| free_delivery | control | lift_pct |
| --- | --- | --- |
| 0.7467 | 0.6501 | 14.85 |

```sql
WITH g AS (
  SELECT a.experiment_group AS grp, count(o.order_id)*1.0/count(DISTINCT a.customer_id) AS per_user
  FROM assignment a LEFT JOIN orders_clean o
    ON o.customer_id=a.customer_id AND o.since_launch AND o.daypart='night'
  GROUP BY 1)
SELECT round(f.per_user,4) AS free_delivery, round(c.per_user,4) AS control,
  round(100*(f.per_user/c.per_user-1),2) AS lift_pct
FROM g f, g c WHERE f.grp='free_delivery' AND c.grp='control';
```