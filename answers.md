# Answers | SQLite on the tables built in build.py

| Question | Answer | Query |
|---|---|---|
| 01 Delivered orders, 16 weeks | delivered = 316981 | <code>SELECT count(*) AS delivered FROM orders;</code> |
| 02 Net GMV (INR) | city = Bengaluru, net_gmv = 32123771.74<br>city = Mumbai, net_gmv = 29164027.49<br>city = Gurugram, net_gmv = 17017372.66<br>city = Hyderabad, net_gmv = 16815852.52 | <code>SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM launch GROUP BY city ORDER BY net_gmv DESC;</code> |
| 03 Night share (%) | night_pct = 16.8904 | <code>SELECT round(100*avg(band='Night'),4) AS night_pct FROM launch;</code> |
| 04 AOV (INR) | band = Day, aov = 575.3<br>band = Night, aov = 475.08 | <code>SELECT band, round(avg(gmv),2) AS aov FROM launch GROUP BY band;</code> |
| 05 On time (%) | band = Day, pct = 66.584<br>band = Night, pct = 80.312 | <code>SELECT band, round(100*avg(ontime),3) AS pct FROM launch GROUP BY band;</code> |
| 06 Contribution per order (INR) | band = Day, cm_per_order = 97.174<br>band = Night, cm_per_order = -21.522 | <code>SELECT band, round(avg(cm),3) AS cm_per_order FROM launch GROUP BY band;</code> |
| 07 Lowest night margin (INR) | city = Hyderabad, cm_per_order = -52.143 | <code>SELECT city, round(avg(cm),3) AS cm_per_order FROM launch WHERE band='Night' GROUP BY city ORDER BY avg(cm) LIMIT 1;</code> |
| 08 Night repeat (%) | repeat_pct = 85.716 | <code>SELECT round(100*avg(n>=2),3) AS repeat_pct FROM (SELECT customer_id,count(*) n FROM launch WHERE band='Night' GROUP BY customer_id);</code> |
| 09 Refund share of GMV (%) | band = Day, pct = 1.81<br>band = Night, pct = 2.719 | <code>SELECT band,round(100*sum(refund)/sum(gmv),3) AS pct FROM launch GROUP BY band;</code> |
| 10 Duplicate rows | extra_rows = 3702 | <code>SELECT count(*)-count(DISTINCT order_id) AS extra_rows FROM raw;</code> |
| 11 UTC rows | utc_rows = 102224 | <code>SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';</code> |
| 12 Night orders per assigned user and lift (%) | free = 0.746706, control = 0.650129, lift_pct = 14.855 | <code>WITH users AS (  SELECT a.customer_id,a.experiment_group arm,count(o.order_id) n  FROM assignment a LEFT JOIN launch o  ON o.customer_id=a.customer_id AND o.band='Night' GROUP BY a.customer_id,arm ), rates AS (  SELECT avg(CASE WHEN arm='free_delivery' THEN n END) f,  avg(CASE WHEN arm='control' THEN n END) c FROM users ) SELECT round(f,6) free,round(c,6) control,round(100*(f/c-1),3) lift_pct FROM rates;</code> |