import pandas as pd, numpy as np
P="data/wfp_food_prices_cmr.csv"
raw=pd.read_csv(P)
n0=len(raw)
df=raw.copy()
df["d"]=pd.to_datetime(df.date, errors="coerce")
df["price_num"]=pd.to_numeric(df.price, errors="coerce")
clean=df[df.d.notna()&df.price_num.notna()&(df.price_num>0)&df.commodity.notna()&df.market.notna()&(df.priceflag.str.lower()=="actual")].copy()
clean=clean.drop_duplicates(subset=["date","market","commodity","unit","pricetype","price"])
clean["year"]=clean.d.dt.year
n1=len(clean)
print("brut:",n0," propre:",n1," retiré: %.2f%%"%(100*(n0-n1)/n0))
print("période:",clean.d.min().date(),"->",clean.d.max().date())
print("marchés:",clean.market.nunique()," produits:",clean.commodity.nunique())

# ---- A. Plus fortes hausses par produit (retail, même unité, 1re vs derniere annee) ----
r=clean[clean.pricetype=="Retail"].copy()
g=r.groupby(["commodity","unit","year"]).price_num.mean().reset_index()
rows=[]
for (c,u),sub in g.groupby(["commodity","unit"]):
    sub=sub.sort_values("year")
    if sub.year.max()-sub.year.min()<5: continue   # au moins 5 ans d'historique
    if len(sub)<4: continue
    f=sub.iloc[0]; l=sub.iloc[-1]
    if f.price_num<=0: continue
    rows.append([c,u,int(f.year),int(l.year),round(f.price_num,1),round(l.price_num,1),
                 round(100*(l.price_num-f.price_num)/f.price_num,1)])
A=pd.DataFrame(rows,columns=["commodity","unit","first_y","last_y","first_price","last_price","pct"]).sort_values("pct",ascending=False)
print("\n=== A. TOP hausses (retail) ===")
print(A.head(12).to_string(index=False))

# ---- B. Marchés les plus volatils pour un staple (Maize white, KG, retail) ----
staple=r[(r.commodity=="Maize (white)")&(r.unit=="KG")]
if len(staple)==0:
    staple=r[r.unit=="KG"]
b=staple.groupby("market").price_num.agg(["mean","std","count"]).reset_index()
b=b[b["count"]>50]
b["cv"]=(b["std"]/b["mean"]).round(3)
B=b.sort_values("cv",ascending=False)
print("\n=== B. Marchés les plus volatils (Maize white KG retail) ===")
print(B.head(10)[["market","mean","cv","count"]].to_string(index=False))

# ---- C. Quand ? plus fortes hausses annuelles nationales pour staples ----
staples=["Maize (white)","Rice (imported)","Rice (local)","Oil (palm)","Cassava (flour)","Beans (niebe)","Groundnuts (shelled)"]
st=r[r.commodity.isin(staples)]
nat=st.groupby(["commodity","year"]).price_num.mean().reset_index()
nat["yoy"]=nat.groupby("commodity").price_num.pct_change()*100
C=nat.dropna().sort_values("yoy",ascending=False)
print("\n=== C. Plus fortes hausses annuelles (staples) ===")
print(C.head(12)[["commodity","year","price_num","yoy"]].round(1).to_string(index=False))

# save for later
clean.to_pickle("out/clean.pkl")
A.to_csv("out/top_increases.csv",index=False)
print("\nsauvegardé clean.pkl + top_increases.csv")
