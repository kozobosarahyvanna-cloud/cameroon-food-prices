-- Star schema: fact_prices + dim_market / dim_commodity / dim_date.

CREATE OR REPLACE TABLE `your-project-id.cmr_food.dim_market` AS
SELECT DISTINCT market_id, market, department, region, latitude, longitude
FROM `your-project-id.cmr_food.clean_prices`;

CREATE OR REPLACE TABLE `your-project-id.cmr_food.dim_commodity` AS
SELECT DISTINCT commodity_id, commodity, category, unit
FROM `your-project-id.cmr_food.clean_prices`;

CREATE OR REPLACE TABLE `your-project-id.cmr_food.dim_date` AS
SELECT DISTINCT price_date AS date_key,
       EXTRACT(YEAR FROM price_date)  AS year,
       EXTRACT(MONTH FROM price_date) AS month,
       DATE_TRUNC(price_date, MONTH)  AS month_start
FROM `your-project-id.cmr_food.clean_prices`;

CREATE OR REPLACE TABLE `your-project-id.cmr_food.fact_prices`
PARTITION BY DATE_TRUNC(price_date, MONTH)
CLUSTER BY commodity_id, market_id AS
SELECT price_date, market_id, commodity_id, unit, pricetype, price, usd_price, currency
FROM `your-project-id.cmr_food.clean_prices`;
