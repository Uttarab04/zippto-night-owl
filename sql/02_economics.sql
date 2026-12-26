-- Every night-enabled store x every night since launch, INCLUDING nights with no orders
CREATE OR REPLACE TABLE store_nights AS
SELECT s.store_id, s.city, d.night::DATE AS night, p.night_store_cost_per_store_per_night_inr AS store_cost
FROM stores s, params p,
  generate_series(DATE '2026-09-28',
    (SELECT max(order_date) FROM orders_clean), INTERVAL 1 DAY) d(night)
WHERE s.night_enabled;

CREATE OR REPLACE TABLE order_econ AS
WITH n AS (SELECT store_id, order_date, count(*) AS n FROM orders_clean
           WHERE daypart='night' AND since_launch GROUP BY 1,2)
SELECT o.*,
  p.gross_margin_on_goods*(o.gmv-o.discount) + o.delivery_fee AS net_revenue,
  c.rider_cost_per_order AS rider_cost,
  p.packaging_cost_per_order AS packaging,
  CASE WHEN o.daypart='night' AND o.since_launch
       THEN p.night_store_cost_per_store_per_night_inr / n.n ELSE 0 END AS store_cost
FROM orders_clean o
CROSS JOIN params p
JOIN rider_cost c ON c.hour=o.hr
LEFT JOIN n ON n.store_id=o.store_id AND n.order_date=o.order_date;

-- City x daypart margin since launch. Store cost comes from the calendar, not from orders.
CREATE OR REPLACE VIEW margin_city AS
WITH a AS (
  SELECT city, daypart, count(*) orders, sum(net_revenue) net_revenue, sum(rider_cost) rider,
         sum(packaging) packaging, sum(refund) refunds
  FROM order_econ WHERE since_launch GROUP BY 1,2),
s AS (SELECT city, 'night' AS daypart, sum(store_cost) store_cost FROM store_nights GROUP BY 1)
SELECT a.city, a.daypart, orders,
  net_revenue/orders AS net_rev_po, rider/orders AS rider_po, packaging/orders AS packaging_po,
  coalesce(store_cost,0)/orders AS store_po,
  (net_revenue-rider-packaging-coalesce(store_cost,0))/orders AS cm_po,
  (net_revenue-rider-packaging-coalesce(store_cost,0)-refunds)/orders AS cm_po_after_refunds,
  net_revenue-rider-packaging-coalesce(store_cost,0) AS cm_total
FROM a LEFT JOIN s USING (city, daypart);

CREATE OR REPLACE VIEW margin_hour_band AS
SELECT city, hour_band, count(*) orders,
  avg(net_revenue) net_rev_po, avg(rider_cost) rider_po, avg(packaging) packaging_po, avg(store_cost) store_po,
  avg(net_revenue-rider_cost-packaging-store_cost) cm_po
FROM order_econ WHERE since_launch GROUP BY 1,2;
