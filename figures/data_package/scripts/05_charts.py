"""Print-ready charts: 300 dpi PNG, grayscale-safe (black/greys, line styles, hatching),
sized for a 6x9in trim (4.8in wide)."""
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import norm
from pipeline_common import *
plt.rcParams.update({"font.family":"DejaVu Serif","font.size":8,"axes.titlesize":9,"axes.labelsize":8,
  "legend.fontsize":7,"xtick.labelsize":7,"ytick.labelsize":7,"axes.spines.top":False,"axes.spines.right":False,
  "figure.dpi":100,"savefig.dpi":300,"lines.linewidth":0.9})
W,H = 4.8,3.0
def save(fig,name,src):
    fig.text(0.01,0.005,src,fontsize=5.5,color="0.35",ha="left",va="bottom")
    fig.tight_layout(rect=(0,0.03,1,1)); fig.savefig(C/name, dpi=300, facecolor="white"); plt.close(fig); print("saved",name)
SRC_SPY="Data: SPY daily OHLC, Yahoo Finance; VIX, Cboe. 1993-01-29 to 2026-10-30."
SRC_SPX="Data: S&P 500 (^GSPC), Yahoo Finance; VIX/VIX1D, Cboe Global Indices."
r = pd.read_csv(OUT/"spy_daily_derived.csv", index_col=0, parse_dates=True)
p = pd.read_csv(OUT/"spx_vol_panel.csv", index_col=0, parse_dates=True)

# Fig 5-1 intraday return histogram
fig,ax = plt.subplots(figsize=(W,H))
x = r.intraday.clip(-4,4)
ax.hist(x, bins=np.arange(-4,4.01,0.1), color="0.55", edgecolor="white", linewidth=0.3)
for q,ls in [(1,":"),(10,"--"),(50,"-"),(90,"--"),(99,":")]:
    v = np.percentile(r.intraday,q); ax.axvline(v,color="black",ls=ls,lw=0.7)
    ax.text(v, ax.get_ylim()[1]*0.97, f"P{q}\n{v:+.2f}%", fontsize=5.5, ha="center", va="top", backgroundcolor="white")
ax.set_xlabel("SPY open-to-close return (%), clipped at ±4%"); ax.set_ylabel("Number of days")
ax.set_title("SPY intraday (open-to-close) returns, 1993–2026 (n = %d)"%len(r))
save(fig,"fig5-01_spy_intraday_hist.png",SRC_SPY)

# Fig 5-2 share of days within VIX-implied 1-sigma by year vs normal 68.3% and fat-tail benchmark
y = pd.read_csv(OUT/"ch5_yearly.csv", index_col=0)
z = r.dropna(subset=["daily"]).copy(); z["yr"]=z.index.year
fat = z.groupby("yr").daily.apply(lambda d: ((d-d.mean()).abs()<d.std()).mean()*100)
fig,ax = plt.subplots(figsize=(W,H))
ax.plot(y.index, y.pct_days_daily_lt_em, color="black", marker="o", ms=2.5, label="|daily move| < VIX/√252 (book's test)")
ax.plot(fat.index, fat.values, color="0.5", ls="--", marker="s", ms=2, label="|daily move| < that year's own realized σ")
ax.axhline(68.27,color="black",ls=":",lw=0.8); ax.text(1993.3,69.3,"Normal distribution: 68.3%",fontsize=6)
ax.set_ylim(55,100); ax.set_ylabel("% of trading days"); ax.legend(loc="lower right",frameon=False)
ax.set_title("'Inside the expected move' 80% of the time is not overpricing")
save(fig,"fig5-02_within_1sigma_by_year.png",SRC_SPY)

# Fig 5-3 VIX vs subsequent 21d realized vol (monthly means)
m = p.dropna(subset=["vix","rv21_fwd"]).loc[:"2026-09-30"]
mm = m[["vix","rv21_fwd"]].resample("ME").mean()
fig,ax = plt.subplots(figsize=(W,H))
ax.plot(mm.index, mm.vix, color="black", label="VIX (implied, 30-day)")
ax.plot(mm.index, mm.rv21_fwd, color="0.55", ls="-", lw=0.8, label="Realized vol, next 21 trading days")
ax.set_ylabel("Annualized volatility (%)"); ax.legend(frameon=False, loc="upper left")
ax.set_title("S&P 500: implied vs subsequently realized vol (monthly)")
save(fig,"fig5-03_vix_vs_realized.png",SRC_SPX+" 1990-01 to 2026-09.")

# Fig 5-4 VRP in vol points, monthly mean bars (positive grey, negative black)
vrp = (m.vix - m.rv21_fwd).resample("ME").mean()
fig,ax = plt.subplots(figsize=(W,H))
ax.bar(vrp.index, vrp.clip(lower=0), width=25, color="0.6", label="Implied > realized (seller earns)")
ax.bar(vrp.index, vrp.clip(upper=0), width=25, color="black", label="Realized > implied (seller loses)")
ax.axhline(0,color="black",lw=0.5); ax.set_ylabel("VIX minus realized vol (vol points)")
ax.legend(frameon=False, loc="lower left"); ax.set_title("Volatility risk premium: usually positive, sometimes violent")
for d,t in [("2008-10-15","2008"),("2020-02-28","2020"),("2025-03-31","Apr 2025")]:
    v = vrp.loc[d[:7]].iloc[0]; ax.annotate(t,(pd.Timestamp(d),v),xytext=(pd.Timestamp(d)+pd.Timedelta(days=500),v+3),fontsize=6,arrowprops=dict(arrowstyle="-",lw=0.5))
save(fig,"fig5-04_vrp_monthly.png",SRC_SPX+" Monthly mean of daily VIX − forward 21-day RV.")

# Fig 5-5 scatter VIX vs forward RV
fig,ax = plt.subplots(figsize=(W,W*0.75))
ax.scatter(m.vix, m.rv21_fwd, s=1.2, color="0.45", alpha=0.5, rasterized=True)
lim=[5,90]; ax.plot(lim,lim,color="black",lw=0.8); ax.text(62,66,"implied = realized",fontsize=6,rotation=35)
ax.set_xlim(lim); ax.set_ylim(0,110); ax.set_xlabel("VIX at close (%)"); ax.set_ylabel("Realized vol, next 21 days (%)")
share = (m.vix**2>m.rv21_fwd**2).mean()*100
ax.set_title(f"Points below the line: implied variance > realized ({share:.0f}% of days)")
save(fig,"fig5-05_vix_rv_scatter.png",SRC_SPX+" 1990-01 to 2026-09.")

# Fig 5-6 VIX1D open vs realized open-to-close, monthly
v = pd.read_csv(OUT/"vix1d_monthly.csv", index_col=0); v.index = pd.PeriodIndex(v.index, freq="M").to_timestamp()
fig,ax = plt.subplots(figsize=(W,H))
ax.plot(v.index, v.implied_vix1d_open, color="black", marker="o", ms=2, label="VIX1D at the open (implied, RMS)")
ax.plot(v.index, v.realized_oc, color="0.5", ls="--", marker="s", ms=2, label="Realized SPX open-to-close vol")
ax.axvline(pd.Timestamp("2023-04-24"), color="0.3", ls=":", lw=0.7); ax.text(pd.Timestamp("2023-05-10"), 30, "VIX1D launch\n2023-04-24", fontsize=6)
ax.set_ylabel("Annualized vol, business-day basis (%)"); ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.5,1.0))
ax.set_title("One-day implied vs realized vol, monthly, 2022–2026")
save(fig,"fig5-06_vix1d_vs_realized.png",SRC_SPX+" Pre-launch VIX1D values are Cboe back-calcs.")

# Fig 5-7 standardized open-to-close moves vs normal
x = p.loc["2022-05-16":"2026-10-30"].dropna(subset=["sig_v1d_open","r_oc"]); zz = (x.r_oc/x.sig_v1d_open).clip(-5,5)
fig,ax = plt.subplots(figsize=(W,H))
ax.hist(zz, bins=np.arange(-5,5.01,0.2), density=True, color="0.65", edgecolor="white", lw=0.3, label="SPX open-to-close ÷ VIX1D-implied σ")
g = np.linspace(-5,5,400); ax.plot(g, norm.pdf(g), color="black", label="Standard normal (if VIX1D were exact)")
ax.set_xlabel("Move in units of the opening VIX1D 1-σ"); ax.set_ylabel("Density"); ax.legend(frameon=False, fontsize=6)
ax.set_title(f"Peaked middle, fat tails: {(zz.abs()<1).mean()*100:.0f}% inside 1σ, {(zz.abs()>2).mean()*100:.1f}% beyond 2σ")
save(fig,"fig5-07_standardized_moves.png",SRC_SPX+" 2022-05-16 to 2026-10-30, n=%d."%len(zz))

# Fig 5-8 median intraday swing by year
fig,ax = plt.subplots(figsize=(W,H))
ax.bar(y.index, y.median_swing_pct, color="0.6", edgecolor="black", lw=0.3, label="Median high-low swing")
ax.plot(y.index, y.median_abs_intraday_pct, color="black", marker="o", ms=2, label="Median |open-to-close|")
ax.set_ylabel("% of open"); ax.legend(frameon=False); ax.set_title("SPY: typical intraday range by year, 1993–2026")
save(fig,"fig5-08_swing_by_year.png",SRC_SPY+" 2026 = Jan–Oct.")

# Fig 7-1 Kelly growth curves
cur = np.load(OUT/"kelly_curves.npy", allow_pickle=True).item(); sk = json.load(open(OUT/"structures_kelly.json"))
fig,ax = plt.subplots(figsize=(W,H))
for name,ls,col,lab in [("IronFly_wings_1.5sd","-","black","Iron fly, wings ±1.5σ"),("IronCondor_short_1.28sd_long_1.8sd","--","0.45","Iron condor, shorts ±1.28σ (~10Δ), wings ±1.8σ")]:
    fs,gg = cur[name]; ok = np.isfinite(gg); ax.plot(fs[ok]*100, gg[ok]*100, ls=ls, color=col, label=lab)
    fk = sk[name]["kelly_fraction_of_bankroll_at_max_risk"]
    for f,mk in [(fk,"o"),(fk/2,"s"),(fk/4,"^")]:
        ax.plot(f*100, np.interp(f,fs[ok],gg[ok])*100, mk, color=col, ms=3.5)
ax.axhline(0,color="black",lw=0.5); ax.set_xlim(0,80); ax.set_ylim(-1.5,1.2)
ax.set_xlabel("Fraction of account put at max risk per trade (%)"); ax.set_ylabel("Expected log growth per trade (%)")
ax.set_title("Growth vs bet size (● full, ■ half, ▲ quarter Kelly)")
ax.legend(frameon=False, loc="lower left", fontsize=6)
save(fig,"fig7-01_kelly_growth.png","Model: Black-Scholes at VIX1D open, held to close, $0.10/leg cost. Illustration only, not real fills.")

# Fig 7-2 iron fly vs iron condor expiry payoff in sigma units
sd = np.linspace(-3,3,601)
def pay(ks,kl,cr): return cr - (np.clip(-ks-sd,0,kl-ks) + np.clip(sd-ks,0,kl-ks))
from scipy.stats import norm as N
def cr(ks,kl):  # credit in sigma units, Bachelier approx
    f=lambda k: N.pdf(k)-k*(1-N.cdf(k)); return 2*(f(ks)-f(kl))
fig,ax = plt.subplots(figsize=(W,H))
c1,c2 = cr(0,1.5), cr(1.28,1.8)
ax.plot(sd, pay(0,1.5,c1), color="black", label=f"Iron fly ±1.5σ wings: credit {c1:.2f}σ, BE ±{c1:.2f}σ")
ax.plot(sd, pay(1.28,1.8,c2), color="0.45", ls="--", label=f"Iron condor 1.28σ/1.8σ: credit {c2:.2f}σ, BE ±{1.28+c2:.2f}σ")
ax.fill_between(sd, -1.6, 0.8, where=np.abs(sd)<1, color="0.9", zorder=0); ax.text(0.55,-1.5,"±1σ band",ha="center",fontsize=6)
ax.axhline(0,color="black",lw=0.5); ax.set_xlabel("Underlying move at expiry (σ units)"); ax.set_ylabel("P/L (σ units)")
ax.set_ylim(-1.6,0.8); ax.legend(frameon=False, fontsize=6, loc="lower center")
ax.set_title("Expiry P/L: narrow, rich fly vs wide, thin condor")
save(fig,"fig7-02_fly_vs_condor_payoff.png","Fair-value credits under a normal model; real credits differ with skew and costs.")
