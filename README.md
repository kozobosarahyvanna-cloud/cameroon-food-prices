# Cameroon Food Prices — a data pipeline on 20 years of market data

Tracking and explaining food prices (maize, rice, palm oil, cassava…) across
Cameroonian markets, from **2005 to 2026**, using World Food Programme data.

> I grew up in Cameroon, where the price of a kilo of maize can change a family's
> week. This project turns 20 years of market records into something you can
> actually read: which foods got more expensive, where prices are most unstable,
> and when the big jumps happened.

**Main question:** which commodities and which markets saw the sharpest price
increases, and when?

## What the data looks like

- Source: **WFP Food Prices, Cameroon** (via HDX), monthly records.
  License: *Creative Commons Attribution for Intergovernmental Organisations*.
  https://data.humdata.org/dataset/wfp-food-prices-for-cameroon
- **77,711 price records**, Jan 2005 → Sep 2026, in **XAF**.
- **83 markets**, **55 commodities**, **8 categories**, **16 different units**
  (KG, 90 KG, L, 1 piece, 400 G…), two price types (Retail / Wholesale).

### An honest note on "cleaning"

I expected to spend the project removing bad rows. In reality the WFP file was
**already clean**: every row is an `actual` price, there are **no nulls, no
duplicates, no invalid dates** (0% of rows dropped). So the real work was not
deletion but **normalisation and modelling**: reconciling 16 different units,
separating retail from wholesale, and turning a flat file into a queryable star
schema. Saying "I removed X% of bad records" would have been false, so I don't.

## Architecture

```
WFP CSV (HDX)
   │  (manual download / gsutil upload)
   ▼
Cloud Storage  ──►  BigQuery raw  ──►  clean & normalise  ──►  star schema
                                                                   │
                                      ┌────────────────────────────┼─────────────┐
                                      ▼                            ▼              ▼
                               Analysis (SQL)            ARIMA_PLUS forecast   Looker Studio
```

Two interchangeable implementations of the same pipeline:
- **`python/`** — runs locally on the CSV (pandas); this is what produced the
  figures below. Reproducible with `pip install -r requirements.txt`.
- **`bigquery/` + `dataform/`** — the same steps as the Google Cloud version
  (Cloud Storage → BigQuery → star schema → `ARIMA_PLUS` forecast).

## Results (real numbers from the data)

**Biggest retail price increases** (first vs last year, commodities with ≥5 years
of history):

| Commodity | Increase |
|---|---|
| Fish (mackerel, fresh), kg | **+115%** |
| Oil (palm), L | **+71%** |
| Plantains, kg | **+62%** |
| Wheat flour, kg | **+53%** |
| Rice (long grain, imported), kg | **+52%** |

**Where prices are most unstable** — for white maize (kg), the most volatile
markets are **Salak, Mokolo, Kousseri, Tibati**, all in the **Far North and
Adamawa**. That matches reality on the ground: these are remote, drought- and
conflict-affected areas where supply is fragile.

**When the big jumps happened** — year-on-year national spikes line up with real
events: groundnuts **+43% in 2022**, palm oil **+40% in 2021**, white maize
**+34% in 2009** (the 2008–09 global food crisis), beans **+33% in 2024**. The
white-maize chart shows the 2008–09 crisis and the 2022–24 inflation clearly.

![Top increases](dashboard/01_top_increases.png)
![Maize trend](dashboard/02_maize_trend.png)
![Market volatility](dashboard/03_market_volatility.png)

## How to run (local)

```bash
pip install -r requirements.txt
# put wfp_food_prices_cmr.csv in data/
python python/01_clean_explore.py      # inspect + clean + quality report
python python/03_analysis.py           # the price-increase / volatility analysis
python python/04_star_and_charts.py    # star-schema CSVs + the 3 charts
```

## Limitations (what I would not over-claim)

- The WFP panel covers **83 selected markets**, not the whole country; coverage
  is uneven and thinner in the conflict-affected Far North, so volatility there
  is partly a **data-collection** effect, not only a market effect.
- Comparing across the **16 units** is only fair **within** a commodity+unit; I
  never compare a price in "90 KG" to a price in "KG".
- Forecasting a price series driven by weather, conflict and global markets is
  inherently uncertain; the ARIMA_PLUS model is a baseline, not a promise.

## What I would improve next

- Normalise every price to a common **XAF per kg** where a conversion is
  defensible, to compare commodities directly.
- Add a second source (national statistics institute) to cross-check the WFP
  series, and backtest the forecast on the last 12 months.
