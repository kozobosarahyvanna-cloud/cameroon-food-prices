-- Biggest retail price increase per commodity (first vs last yearly average).
WITH yearly AS (
  SELECT co.commodity, co.unit, EXTRACT(YEAR FROM f.price_date) AS year,
         AVG(f.price) AS avg_price
  FROM `your-project-id.cmr_food.fact_prices` f
  JOIN `your-project-id.cmr_food.dim_commodity` co USING (commodity_id, unit)
  WHERE f.pricetype = 'retail'
  GROUP BY commodity, unit, year
),
bounds AS (
  SELECT commodity, unit,
         ARRAY_AGG(avg_price ORDER BY year ASC  LIMIT 1)[OFFSET(0)] AS first_price,
         ARRAY_AGG(avg_price ORDER BY year DESC LIMIT 1)[OFFSET(0)] AS last_price,
         MIN(year) AS first_y, MAX(year) AS last_y
  FROM yearly GROUP BY commodity, unit
)
SELECT commodity, unit, first_y, last_y,
       ROUND(first_price,1) AS first_price, ROUND(last_price,1) AS last_price,
       ROUND(100*(last_price-first_price)/first_price,1) AS pct_increase
FROM bounds
WHERE last_y - first_y >= 5 AND first_price > 0
ORDER BY pct_increase DESC
LIMIT 15;
