-- Clean + normalise. In this dataset no rows are actually invalid (all `actual`,
-- no nulls, no duplicates), so this step mostly standardises text, keeps retail
-- vs wholesale, and removes any exact duplicate defensively.
-- Replace `your-project-id` everywhere.

CREATE OR REPLACE TABLE `your-project-id.cmr_food.clean_prices` AS
SELECT DISTINCT
  date                                  AS price_date,
  TRIM(admin1)                          AS region,
  TRIM(admin2)                          AS department,
  TRIM(market)                          AS market,
  market_id,
  latitude, longitude,
  TRIM(category)                        AS category,
  TRIM(commodity)                       AS commodity,
  commodity_id,
  TRIM(unit)                            AS unit,
  LOWER(TRIM(pricetype))                AS pricetype,
  UPPER(TRIM(currency))                 AS currency,
  price,
  usdprice                              AS usd_price
FROM `your-project-id.cmr_food.raw_prices`
WHERE LOWER(priceflag) = 'actual'
  AND price IS NOT NULL AND price > 0
  AND commodity IS NOT NULL AND market IS NOT NULL;

-- Quality report:
--   SELECT COUNT(*) AS rows_clean,
--          COUNT(DISTINCT market)    AS markets,
--          COUNT(DISTINCT commodity) AS commodities,
--          MIN(price_date) AS from_date, MAX(price_date) AS to_date
--   FROM `your-project-id.cmr_food.clean_prices`;
