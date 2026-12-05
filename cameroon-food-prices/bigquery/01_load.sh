#!/usr/bin/env bash
# Load the raw CSV into a staging table (schema matches the WFP file exactly).
set -euo pipefail
PROJECT_ID="your-project-id"
BUCKET="gs://${PROJECT_ID}-cmr-food"

bq load --source_format=CSV --skip_leading_rows=1 --replace --field_delimiter=',' \
  "${PROJECT_ID}:cmr_food.raw_prices" \
  "${BUCKET}/raw/wfp_food_prices_cmr.csv" \
  date:DATE,admin1:STRING,admin2:STRING,market:STRING,market_id:INT64,latitude:FLOAT64,longitude:FLOAT64,category:STRING,commodity:STRING,commodity_id:INT64,unit:STRING,priceflag:STRING,pricetype:STRING,currency:STRING,price:FLOAT64,usdprice:FLOAT64
