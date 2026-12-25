-- 01 Delivered orders, 16 weeks
SELECT count(*) AS delivered FROM orders;
-- 02 Net GMV (INR)
SELECT city, round(sum(gmv-refund),2) AS net_gmv
FROM launch GROUP BY city ORDER BY net_gmv DESC;
-- 03 Night share (%)
SELECT round(100*avg(band='Night'),4) AS night_pct FROM launch;
-- 04 AOV (INR)
SELECT band, round(avg(gmv),2) AS aov FROM launch GROUP BY band;
-- 05 On time (%)
SELECT band, round(100*avg(ontime),3) AS pct FROM launch GROUP BY band;
-- 06 Contribution per order (INR)
SELECT band, round(avg(cm),3) AS cm_per_order FROM launch GROUP BY band;
-- 07 Lowest night margin (INR)
SELECT city, round(avg(cm),3) AS cm_per_order FROM launch
WHERE band='Night' GROUP BY city ORDER BY avg(cm) LIMIT 1;
-- 08 Night repeat (%)
SELECT round(100*avg(n>=2),3) AS repeat_pct FROM
(SELECT customer_id,count(*) n FROM launch WHERE band='Night' GROUP BY customer_id);
-- 09 Refund share of GMV (%)
SELECT band,round(100*sum(refund)/sum(gmv),3) AS pct FROM launch GROUP BY band;
-- 10 Duplicate rows
SELECT count(*)-count(DISTINCT order_id) AS extra_rows FROM raw;
-- 11 UTC rows
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
-- 12 Night orders per assigned user and lift (%)
WITH users AS (
 SELECT a.customer_id,a.experiment_group arm,count(o.order_id) n
 FROM assignment a LEFT JOIN launch o
 ON o.customer_id=a.customer_id AND o.band='Night' GROUP BY a.customer_id,arm
), rates AS (
 SELECT avg(CASE WHEN arm='free_delivery' THEN n END) f,
 avg(CASE WHEN arm='control' THEN n END) c FROM users
)
SELECT round(f,6) free,round(c,6) control,round(100*(f/c-1),3) lift_pct FROM rates;
