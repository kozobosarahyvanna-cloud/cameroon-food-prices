import pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
os.makedirs("out/out", exist_ok=True)
os.makedirs("out/star", exist_ok=True)
clean=pd.read_pickle("out/clean.pkl")
clean["month"]=clean.d.dt.to_period("M").dt.to_timestamp()

# ---------- STAR SCHEMA (CSV réels) ----------
dim_market=clean[["market_id","market","admin2","admin1","latitude","longitude"]].drop_duplicates("market_id").rename(columns={"admin1":"region","admin2":"department"})
dim_commodity=clean[["commodity_id","commodity","category","unit"]].drop_duplicates(["commodity_id","unit"])
dim_date=clean[["d"]].drop_duplicates().rename(columns={"d":"date_key"})
dim_date["year"]=dim_date.date_key.dt.year; dim_date["month"]=dim_date.date_key.dt.month
fact=clean[["d","market_id","commodity_id","unit","pricetype","price_num","usdprice","currency"]].rename(columns={"d":"price_date","price_num":"price","usdprice":"usd_price"})
dim_market.to_csv("out/star/dim_market.csv",index=False)
dim_commodity.to_csv("out/star/dim_commodity.csv",index=False)
dim_date.to_csv("out/star/dim_date.csv",index=False)
fact.to_csv("out/star/fact_prices.csv",index=False)
print("star schema:",len(dim_market),"marchés,",len(dim_commodity),"produits-unités,",len(fact),"faits")

BLU="#2356C2"; OR="#E0A23A"; OK="#1E8757"; RED="#C0392B"
plt.rcParams.update({"font.size":11,"axes.splines.top":False} if False else {"font.size":11})

# ---------- CHART 1 : top hausses ----------
A=pd.read_csv("out/top_increases.csv").head(8).iloc[::-1]
fig,ax=plt.subplots(figsize=(9,5))
lab=[f"{c} ({u})" for c,u in zip(A.commodity,A.unit)]
ax.barh(lab,A.pct,color=BLU)
for y,v in enumerate(A.pct): ax.text(v+1,y,f"+{v:.0f}%",va="center",fontsize=10)
ax.set_xlabel("Hausse du prix (%) — première vs dernière année")
ax.set_title("Produits dont le prix a le plus augmenté (retail)",fontweight="bold")
ax.margins(x=0.12); fig.tight_layout(); fig.savefig("out/out/01_top_increases.png",dpi=150); plt.close()

# ---------- CHART 2 : maïs blanc, tendance nationale + marchés volatils ----------
r=clean[clean.pricetype=="Retail"]
maize=r[(r.commodity=="Maize (white)")&(r.unit=="KG")]
nat=maize.groupby("month").price_num.mean()
fig,ax=plt.subplots(figsize=(9,5))
ax.plot(nat.index,nat.values,color=BLU,lw=2,label="Moyenne nationale")
ax.set_title("Prix du maïs blanc (XAF/kg) — moyenne nationale, 2005–2026",fontweight="bold")
ax.set_ylabel("XAF / kg"); ax.axvspan(pd.Timestamp("2008-01-01"),pd.Timestamp("2009-12-31"),color=OR,alpha=.15)
ax.text(pd.Timestamp("2008-06-01"),nat.max()*0.95,"crise 2008-09",fontsize=9,color="#9A6B16")
ax.axvspan(pd.Timestamp("2022-01-01"),pd.Timestamp("2024-12-31"),color=RED,alpha=.10)
ax.text(pd.Timestamp("2022-02-01"),nat.max()*0.95,"inflation 2022-24",fontsize=9,color=RED)
fig.tight_layout(); fig.savefig("out/out/02_maize_trend.png",dpi=150); plt.close()

# ---------- CHART 3 : volatilité par marché (CV) top 12 ----------
b=maize.groupby("market").price_num.agg(["mean","std","count"])
b=b[b["count"]>50]; b["cv"]=b["std"]/b["mean"]; b=b.sort_values("cv",ascending=False).head(12).iloc[::-1]
reg=dim_market.set_index("market")["region"]
fig,ax=plt.subplots(figsize=(9,5))
cols=[RED if reg.get(m,"")in("Extrême-Nord","Nord","Adamaoua") else BLU for m in b.index]
ax.barh(b.index,b.cv,color=cols)
ax.set_xlabel("Coefficient de variation (volatilité du prix)")
ax.set_title("Marchés où le prix du maïs est le plus instable",fontweight="bold")
ax.text(0.98,0.04,"rouge = Grand Nord",transform=ax.transAxes,ha="right",color=RED,fontsize=9)
fig.tight_layout(); fig.savefig("out/out/03_market_volatility.png",dpi=150); plt.close()
print("3 graphiques générés dans p1/out/")
