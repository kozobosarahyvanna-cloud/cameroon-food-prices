#!/usr/bin/env bash
# One-time setup on Google Cloud. Edit PROJECT_ID, then run.
set -euo pipefail
PROJECT_ID="your-project-id"
BUCKET="gs://${PROJECT_ID}-cmr-food"
REGION="europe-west1"
CSV_LOCAL="data/wfp_food_prices_cmr.csv"

gcloud config set project "${PROJECT_ID}"
gsutil mb -l "${REGION}" "${BUCKET}" || echo "bucket exists"
gsutil cp "${CSV_LOCAL}" "${BUCKET}/raw/wfp_food_prices_cmr.csv"
bq --location="${REGION}" mk --dataset --description "Cameroon food prices" \
   "${PROJECT_ID}:cmr_food" || echo "dataset exists"
