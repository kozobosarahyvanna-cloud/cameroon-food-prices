import pandas as pd, numpy as np
P="data/wfp_food_prices_cmr.csv"
raw=pd.read_csv(P)
n0=len(raw)
print("=== BRUT ===")
print("lignes:", n0)
print("colonnes:", list(raw.columns))
print("\npriceflag:\n", raw.priceflag.value_counts(dropna=False))
print("\npricetype:\n", raw.pricetype.value_counts(dropna=False))
print("\ncurrency:\n", raw.currency.value_counts(dropna=False))
print("\nnulls par colonne:\n", raw.isna().sum())
raw["d"]=pd.to_datetime(raw.date, errors="coerce")
print("\nplage de dates:", raw.d.min(), "->", raw.d.max())
print("dates invalides:", raw.d.isna().sum())
print("nb marchés distincts:", raw.market.nunique())
print("nb produits distincts:", raw.commodity.nunique())
print("nb catégories:", raw.category.nunique())
print("\nunités:\n", raw.unit.value_counts(dropna=False).head(15))
raw["p"]=pd.to_numeric(raw.price, errors="coerce")
print("\nprix: min",raw.p.min(),"max",raw.p.max(),"nb<=0:",(raw.p<=0).sum(),"nb NaN:",raw.p.isna().sum())

# NETTOYAGE
df=raw.copy()
df["price_num"]=pd.to_numeric(df.price, errors="coerce")
clean=df[
  df.d.notna() & df.price_num.notna() & (df.price_num>0) &
  df.commodity.notna() & df.market.notna() &
  (df.priceflag.str.lower()=="actual")
].copy()
before_dedup=len(clean)
clean=clean.drop_duplicates(subset=["date","market","commodity","unit","pricetype","price"])
n1=len(clean)
print("\n=== NETTOYAGE ===")
print("après filtres (actual, prix>0, non-null):", before_dedup)
print("doublons retirés:", before_dedup-n1)
print("lignes propres finales:", n1)
print("lignes supprimées au total:", n0-n1, "soit %.2f%%"%(100*(n0-n1)/n0))
clean.to_pickle("out/clean.pkl")
print("sauvé clean.parquet")
