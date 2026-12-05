-- ARIMA_PLUS forecast: monthly price per commodity (white maize example here).
CREATE OR REPLACE TABLE `your-project-id.cmr_food.monthly_commodity` AS
SELECT co.commodity, DATE_TRUNC(f.price_date, MONTH) AS month_start, AVG(f.price) AS avg_price
FROM `your-project-id.cmr_food.fact_prices` f
JOIN `your-project-id.cmr_food.dim_commodity` co USING (commodity_id, unit)
WHERE f.pricetype = 'retail' AND co.unit = 'KG'
GROUP BY commodity, month_start;

CREATE OR REPLACE MODEL `your-project-id.cmr_food.price_forecast`
OPTIONS(MODEL_TYPE='ARIMA_PLUS',
        TIME_SERIES_TIMESTAMP_COL='month_start',
        TIME_SERIES_DATA_COL='avg_price',
        TIME_SERIES_ID_COL='commodity',
        HOLIDAY_REGION='CM') AS
SELECT commodity, month_start, avg_price FROM `your-project-id.cmr_food.monthly_commodity`;

SELECT commodity, forecast_timestamp,
       ROUND(forecast_value,1) AS forecast_price,
       ROUND(prediction_interval_lower_bound,1) AS lo,
       ROUND(prediction_interval_upper_bound,1) AS hi
FROM ML.FORECAST(MODEL `your-project-id.cmr_food.price_forecast`,
                 STRUCT(12 AS horizon, 0.9 AS confidence_level))
ORDER BY commodity, forecast_timestamp;
