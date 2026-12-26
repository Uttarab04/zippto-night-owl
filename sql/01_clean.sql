-- Raw tables (raw_orders, stores, customers, assignment, rider_cost, params) are loaded by src/build.py

-- Step 1: one timezone (IST) and one spelling per city
CREATE OR REPLACE TABLE std AS
SELECT * EXCLUDE (city, created_at),
  CASE lower(trim(city))
    WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
    WHEN 'mumbai' THEN 'Mumbai' WHEN 'bombay' THEN 'Mumbai'
    WHEN 'gurugram' THEN 'Gurugram' WHEN 'gurgaon' THEN 'Gurugram'
    WHEN 'hyderabad' THEN 'Hyderabad' WHEN 'hyd' THEN 'Hyderabad'
  END AS city,
  CASE WHEN created_at LIKE '%Z'
       THEN CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP) + INTERVAL 330 MINUTE
       ELSE CAST(created_at AS TIMESTAMP) END AS created_ist
FROM raw_orders;

-- Step 2: de-duplicate (after step 1, so UTC and IST copies of one order match)
CREATE OR REPLACE TABLE dedup AS
SELECT * FROM std
QUALIFY row_number() OVER (PARTITION BY order_id, status ORDER BY source_system) = 1;

-- Step 3: drop test orders
CREATE OR REPLACE TABLE real_rows AS SELECT * FROM dedup WHERE NOT is_test;

-- Step 4: delivered orders, with refunds attached to the ORIGINAL order's time and city
CREATE OR REPLACE TABLE refunds AS
SELECT regexp_replace(order_id,'-R$','') AS order_id, -SUM(gmv) AS refund
FROM real_rows WHERE status='REFUNDED' GROUP BY 1;

CREATE OR REPLACE TABLE orders_clean AS
SELECT o.order_id, o.customer_id, o.store_id, o.rider_id, o.city, o.created_ist, o.source_system,
  o.gmv, o.discount, o.delivery_fee, o.promo_code, o.promised_minutes, o.delivered_minutes,
  COALESCE(r.refund,0) AS refund,
  hour(o.created_ist) AS hr,
  CASE WHEN hour(o.created_ist) < 4 THEN 'night' ELSE 'day' END AS daypart,
  CASE WHEN hour(o.created_ist) < 4 THEN '00-04 night' WHEN hour(o.created_ist) < 12 THEN '04-12 morning'
       WHEN hour(o.created_ist) < 18 THEN '12-18 afternoon' ELSE '18-24 evening' END AS hour_band,
  CAST(o.created_ist AS DATE) AS order_date,
  date_trunc('week', o.created_ist)::DATE AS week,
  o.created_ist >= TIMESTAMP '2026-09-28' AS since_launch,
  a.experiment_group
FROM real_rows o
LEFT JOIN refunds r USING (order_id)
LEFT JOIN assignment a USING (customer_id)
WHERE o.status='DELIVERED';
